#!/usr/bin/env python3
"""Abgeschottete claude-Laeufe fuer das Eval-Set der Kernskills (scripts/evals/).

Ein Lauf bekommt einen eigenen Temp-Ordner mit eigenem Home. Dorthin wird der Kit-Stand aus dem
Checkout gelegt (skills/dtb-*/*.md und *.py), `claude -p` startet mit fester Werkzeug-Liste
und fester Umgebung. Der Arbeitsordner ist immer ein Git-Repo: Ohne diese Grenze sucht claude
in allen Vorfahr-Ordnern nach `.claude/skills` und findet unter dem Benutzerordner die echte
Installation (gemessen 2026-12-30, claude 2.1.358: 98 statt 17 geladene Skills). Aus der
Aufzeichnung (stream-json) liest das Modul, was geladen und was aufgerufen wurde, und prueft daran
die Abschottung. Einen Slash-Start zeigt die Aufzeichnung nicht; er kommt aus dem
Sitzungs-Protokoll im Temp-Home (siehe `slash_starts`).

Aufruf:  python scripts/evals/abschottung.py --probe [--kit PFAD] [--behalten]
         python scripts/evals/abschottung.py --probe --fremdskill | --fremdhook | --fremdmcp
Exit:    0 = Probe bestanden, 1 = Abschottung verletzt bzw. Beleg fehlt,
         3 = Aufruf- oder Umgebungsfehler (claude fehlt, keine Anmeldung fuer den Lauf)
Ausgabe: je Beleg eine Zeile, die mit einem festen Wort beginnt (ABSCHOTTUNG-OK,
         ABSCHOTTUNG-VERLETZT, SLASH-OK, FOLGEZUG-OK, UEBERSCHREIBEN-OK, GRUNDMENGE,
         GRUNDMENGE-ANGEMELDET, Probe-Stand:).

Anmeldung: Der Kindprozess bekommt genau eine Anmelde-Variable (CLAUDE_CODE_OAUTH_TOKEN). Ihr Wert
kommt aus DTB_EVAL_OAUTH_TOKEN oder aus der ersten Zeile der Token-Datei (DTB_EVAL_TOKEN_DATEI,
sonst ~/.claude/dtb-eval-token) — nie aus dem Repo. Die Gegenproben laufen bewusst ohne Anmeldung:
sie lesen nur das Start-Ereignis und kosten nichts.
"""

import sys

sys.dont_write_bytecode = True

import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import tempfile
import time
import uuid

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except AttributeError:  # pragma: no cover - sehr alte Python-Versionen
    pass

HIER = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(os.path.dirname(HIER))

# Standard-Liste ohne Bash: Ein Lauf, der fremden Text liest, soll kein Kommando absetzen koennen
# (das Token steht in seiner Umgebung). Bash gibt es nur fuer Laeufe, deren Skill es in
# `allowed-tools` nennt (Entscheid 2026-12-30 nach dem Sicherheits-Check).
WERKZEUGE = ["Read", "Write", "Edit", "Glob", "Grep"]
ERLAUBBAR = ["Read", "Write", "Edit", "Glob", "Grep", "Bash"]
ZEITGRENZE_S = 300
UNTER_ZEITGRENZE_S = 30
WARTE_TAKT_S = 1
ANMELDE_VARIABLE = "CLAUDE_CODE_OAUTH_TOKEN"
TOKEN_VARIABLE = "DTB_EVAL_OAUTH_TOKEN"
TOKEN_DATEI_VARIABLE = "DTB_EVAL_TOKEN_DATEI"
# Nur diese Variablen des Aufrufers erreichen den Kindprozess (Grossschreibung egal).
DURCHLASS = ["PATH", "PATHEXT", "SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "COMSPEC", "PROGRAMFILES",
             "PROGRAMFILES(X86)", "PROGRAMDATA", "NUMBER_OF_PROCESSORS", "PROCESSOR_ARCHITECTURE",
             "CLAUDE_CODE_GIT_BASH_PATH", "LANG", "LC_ALL", "TZ"]
# Feste Schalter des Kindprozesses: kein Update, kein Auto-Memory, keine Konto-Konnektoren.
FEST = {"DISABLE_AUTOUPDATER": "1", "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1",
        "ENABLE_CLAUDEAI_MCP_SERVERS": "false", "DISABLE_TELEMETRY": "1",
        "DISABLE_ERROR_REPORTING": "1"}
# Git im Lauf: feste Identitaet, eigene globale Konfiguration, keine System-Konfiguration.
GIT_FEST = {"GIT_CONFIG_NOSYSTEM": "1", "GIT_AUTHOR_NAME": "dtb-eval",
            "GIT_AUTHOR_EMAIL": "dtb-eval@example.invalid", "GIT_COMMITTER_NAME": "dtb-eval",
            "GIT_COMMITTER_EMAIL": "dtb-eval@example.invalid", "GIT_TERMINAL_PROMPT": "0"}
GIT_KONFIG = "[init]\n\tdefaultBranch = main\n[core]\n\tautocrlf = false\n\tsafecrlf = false\n"
PFLICHTFELDER = ["skills", "plugins", "mcp_servers", "tools"]
TOKEN_MUSTER = re.compile(r"sk-ant-[\w-]*")
# Benutzerordner in Texten, auch angeschnitten: C:\Users\x, C:/Users/x, /c/Users/x, /home/x. Der
# Ordner home/ eines Laufs ({TEMP}/dtb-eval-…/home) ist nicht gemeint.
BENUTZERPFAD = re.compile(r"(?:(?<!\w)[A-Za-z]:[\\/]+Users[\\/]+|(?<![\w}.~\\/-])/(?:[A-Za-z]/Users|home)/)"
                          r"[^\\/\s\"'`|]*", re.IGNORECASE)
SLASH_MUSTER = re.compile(r"<command-name>/?([\w:.-]+)</command-name>")


class Abbruch(Exception):
    def __init__(self, code, grund):
        Exception.__init__(self, grund)
        self.code = code
        self.grund = grund


# --- Programm, Umgebung, Anmeldung -------------------------------------------------------------

def finde_programm(name):
    """Absoluter Pfad eines Programms aus PATH — nur absolute PATH-Eintraege, nie das aktuelle
    Verzeichnis. Spiegel: finde_programm in skills/dtb-impl-review/zweit-pruefer.py."""
    exts = [""]
    if os.name == "nt":
        exts = [e for e in os.environ.get("PATHEXT", ".COM;.EXE;.BAT;.CMD").split(";") if e]
    for d in os.environ.get("PATH", "").split(os.pathsep):
        d = d.strip().strip('"')
        if not d or not os.path.isabs(d):
            continue
        for e in exts:
            p = os.path.join(d, name + e)
            if os.path.isfile(p) and (os.name == "nt" or os.access(p, os.X_OK)):
                return p
    return None


def claude_befehl(arg=None):
    """argv-Praefix fuer claude. `arg` ist ein JSON-Array (der Selbsttest uebergibt den Fake)."""
    if arg:
        try:
            befehl = json.loads(arg)
        except ValueError:
            raise Abbruch(3, "--claude-befehl ist kein JSON-Array")
        if not (isinstance(befehl, list) and befehl and all(isinstance(b, str) for b in befehl)):
            raise Abbruch(3, "--claude-befehl ist kein JSON-Array")
        return befehl
    pfad = finde_programm("claude")
    if not pfad:
        raise Abbruch(3, "claude nicht gefunden")
    return [pfad]


def im_ordner(pfad, ordner):
    pfad = os.path.normcase(os.path.realpath(pfad))
    ordner = os.path.normcase(os.path.realpath(ordner))
    return pfad == ordner or pfad.startswith(ordner + os.sep)


def token_lesen(kit=KIT, umgebung=None):
    """Token fuer den Kindprozess oder None. Nie aus einer Datei im Repo."""
    umgebung = os.environ if umgebung is None else umgebung
    token = (umgebung.get(TOKEN_VARIABLE) or "").strip()
    if token:
        return token
    datei = umgebung.get(TOKEN_DATEI_VARIABLE) or os.path.join(os.path.expanduser("~"), ".claude",
                                                             "dtb-eval-token")
    if not os.path.isfile(datei):
        return None
    if im_ordner(datei, kit):
        raise Abbruch(3, "Token-Datei liegt im Repo — abgelehnt")
    with open(datei, encoding="utf-8-sig") as f:  # PowerShell schreibt gern ein BOM davor
        zeile = f.readline().strip()
    return zeile or None


def umgebung_bauen(lauf, token=None, zusatz=None):
    """Feste Umgebung des Kindprozesses: Durchlass-Liste, eigenes Home, feste Schalter."""
    quelle = {k.upper(): v for k, v in os.environ.items()}
    env = {name: quelle[name] for name in DURCHLASS if name in quelle}
    home = lauf["home"]
    env.update({"HOME": home, "USERPROFILE": home, "TEMP": lauf["tmp"], "TMP": lauf["tmp"],
                "TMPDIR": lauf["tmp"], "CLAUDE_CONFIG_DIR": os.path.join(home, ".claude"),
                "APPDATA": os.path.join(home, "AppData", "Roaming"),
                "LOCALAPPDATA": os.path.join(home, "AppData", "Local")})
    env.update(FEST)
    env.update(GIT_FEST)
    env["GIT_CONFIG_GLOBAL"] = os.path.join(lauf["ordner"], "gitconfig")
    if zusatz:
        env.update(zusatz)
    if token:
        env[ANMELDE_VARIABLE] = token
    return env


# --- Lauf-Ordner -------------------------------------------------------------------------------

def datei_kennung(pfad):
    with open(pfad, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def skill_dateien(kit):
    """{relativer Pfad unter skills/: absoluter Pfad} fuer alles, was in den Lauf gehoert: je
    Skill SKILL.md, Teil-Dateien (*.md) und Programme (*.py) direkt im Ordner, nie Unterordner."""
    dateien = {}
    wurzel = os.path.join(kit, "skills")
    if not os.path.isdir(wurzel):
        raise Abbruch(3, "kein skills/-Ordner unter --kit")
    for name in sorted(os.listdir(wurzel)):
        ordner = os.path.join(wurzel, name)
        if not (name.startswith("dtb-") and os.path.isfile(os.path.join(ordner, "SKILL.md"))):
            continue
        for datei in sorted(os.listdir(ordner)):
            pfad = os.path.join(ordner, datei)
            if datei.endswith((".md", ".py")) and os.path.isfile(pfad):
                dateien[name + "/" + datei] = pfad
    return dateien


def lauf_anlegen(kit=KIT, baum=None, wurzel=None):
    """Temp-Ordner eines Laufs: home/ (mit dem Checkout unter .claude/skills), projekt/, tmp/."""
    ordner = tempfile.mkdtemp(prefix="dtb-eval-", dir=wurzel)
    lauf = {"ordner": ordner, "home": os.path.join(ordner, "home"),
            "projekt": os.path.join(ordner, "projekt"), "tmp": os.path.join(ordner, "tmp"),
            "kit": kit, "kennungen": {}}
    try:
        lauf_fuellen(lauf, baum)
    except BaseException:  # auch Strg+C: Ein halber Ordner nuetzt niemandem und bliebe ungenannt
        lauf_entfernen(lauf)
        raise
    return lauf


def lauf_fuellen(lauf, baum):
    """Home mit dem Checkout, Arbeitsordner aus `baum`, Git-Konfiguration und Erst-Commit."""
    ziel = os.path.join(lauf["home"], ".claude", "skills")
    os.makedirs(ziel)
    os.makedirs(lauf["tmp"])
    for rel, quelle in skill_dateien(lauf["kit"]).items():
        kopie = os.path.join(ziel, *rel.split("/"))
        os.makedirs(os.path.dirname(kopie), exist_ok=True)
        shutil.copyfile(quelle, kopie)
        lauf["kennungen"][rel] = datei_kennung(quelle)
    if baum:
        shutil.copytree(baum, lauf["projekt"])
    else:
        os.makedirs(lauf["projekt"])
    with open(os.path.join(lauf["ordner"], "gitconfig"), "w", encoding="utf-8", newline="\n") as f:
        f.write(GIT_KONFIG)
    git_repo_anlegen(lauf)


def git(lauf, *args, ordner=None):
    """git im Lauf-Ordner, mit der festen Git-Umgebung. Liefert (Exit, Ausgabe)."""
    programm = finde_programm("git")
    if not programm:
        raise Abbruch(3, "git nicht gefunden")
    try:
        aus = subprocess.run([programm] + list(args), cwd=ordner or lauf["projekt"],
                             env=umgebung_bauen(lauf), capture_output=True,
                             timeout=UNTER_ZEITGRENZE_S)
    except (OSError, subprocess.SubprocessError):
        raise Abbruch(3, "git nicht ausfuehrbar: " + " ".join(args[:2]))
    return aus.returncode, (aus.stdout + aus.stderr).decode("utf-8", errors="replace")


def git_repo_anlegen(lauf):
    """Macht den Arbeitsordner zum Git-Repo mit Erst-Commit — die Grenze der Abschottung."""
    for args in (["init", "-q"], ["add", "-A"],
                 ["commit", "-q", "--allow-empty", "-m", "Ausgangsstand"]):
        code, aus = git(lauf, *args)
        if code != 0:
            raise Abbruch(3, "git {} gescheitert: {}".format(args[0], aus.strip()[:120]))


def git_grenze(ordner, lauf):
    """True, wenn `ordner` in einem Git-Repo liegt, dessen Wurzel im Lauf-Ordner liegt."""
    aktuell = os.path.realpath(ordner)
    while im_ordner(aktuell, lauf["ordner"]):
        if os.path.exists(os.path.join(aktuell, ".git")):
            return True
        eltern = os.path.dirname(aktuell)
        if eltern == aktuell:
            break
        aktuell = eltern
    return False


def ist_offen(lauf, datei):
    """True, wenn git fuer `datei` (relativ zum Lauf-Ordner) eine nicht committete Aenderung meldet."""
    ordner, name = os.path.split(os.path.join(lauf["ordner"], *datei.split("/")))
    code, aus = git(lauf, "status", "--porcelain", "--", name, ordner=ordner)
    if code != 0:
        raise Abbruch(3, "git status gescheitert: " + aus.strip()[:120])
    return any(re.match(r"[ MADRCUT?]{2} ", zeile) for zeile in aus.splitlines())


def lauf_entfernen(lauf):
    def schreibbar(funktion, pfad, _):
        try:
            os.chmod(pfad, 0o700)
            funktion(pfad)
        except OSError:
            pass
    shutil.rmtree(lauf["ordner"], onerror=schreibbar)


def werkzeuge_des_skills(kit, skill):
    """Werkzeug-Liste eines Laufs, der diesen Skill aufruft: die Standard-Liste, dazu aus dem
    `allowed-tools` des Skills nur, was in ERLAUBBAR steht (nie Netz-, Agent- oder MCP-Werkzeuge)."""
    ordner = skill_name(skill)
    datei = os.path.join(kit, "skills", ordner, "SKILL.md")
    if not os.path.isfile(datei):
        raise Abbruch(3, "Skill nicht im Checkout: " + ordner)
    with open(datei, encoding="utf-8") as f:
        text = f.read()
    kopf = text.split("\n---", 1)[0] if text.startswith("---") else ""
    treffer = re.search(r"^allowed-tools:[ \t]*(.*)$", kopf, re.MULTILINE)
    # Regeln samt Einschraenkung lesen: `Bash(git status:*)` bleibt so eng, wie der Skill es nennt,
    # und wird nie zu einem uneingeschraenkten `Bash`.
    regeln = re.findall(r"[A-Za-z]+(?:\([^)]*\))?", treffer.group(1)) if treffer else []
    je_werkzeug = {}
    for regel in regeln:
        je_werkzeug.setdefault(werkzeug_name(regel), []).append(regel)
    liste = []
    for werkzeug in ERLAUBBAR:
        if werkzeug in WERKZEUGE:
            liste.append(werkzeug)
        else:
            liste += je_werkzeug.get(werkzeug, [])
    return liste


def werkzeug_name(regel):
    """Werkzeug einer Rechte-Regel: `Bash(git status:*)` -> `Bash`."""
    return str(regel).split("(", 1)[0].strip()


def dtb_skills(lauf):
    return sorted({rel.split("/")[0] for rel in lauf["kennungen"]})


# --- Start, Abbruch, Aufzeichnung --------------------------------------------------------------

def starten(befehl, ordner, env):
    kw = {"cwd": ordner, "env": env, "stdin": subprocess.PIPE, "stdout": subprocess.PIPE,
          "stderr": subprocess.PIPE}
    if os.name == "nt":
        kw["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        kw["start_new_session"] = True
    return subprocess.Popen(befehl, **kw)


def baum_beenden(proz):
    """Beendet den ganzen Prozessbaum per PID. Liefert die bis dahin geschriebene (stdout, stderr).
    Spiegel (ohne Rueckgabe): baum_beenden in zweit-pruefer.py."""
    try:
        if os.name == "nt":
            taskkill = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32",
                                    "taskkill.exe")
            subprocess.run([taskkill, "/T", "/F", "/PID", str(proz.pid)], capture_output=True,
                           timeout=UNTER_ZEITGRENZE_S)
        else:
            os.killpg(proz.pid, signal.SIGKILL)
    except (OSError, subprocess.SubprocessError):
        pass
    try:
        proz.kill()
    except OSError:
        pass
    try:
        aus, err = proz.communicate(timeout=5)
        return aus or b"", err or b""
    except (subprocess.SubprocessError, ValueError, OSError):
        return b"", b""


def warten(proz, eingabe, zeitgrenze):
    """Wartet bis zum Ende oder zur Zeitgrenze. Liefert (stdout, stderr, Zeitablauf).

    Gewartet wird in kurzen Takten: Unter Windows weckt Strg+C einen blockierten `communicate`
    nicht, die Unterbrechung kaeme sonst erst nach der Zeitgrenze an (gemessen 2026-12-31)."""
    frist = time.monotonic() + zeitgrenze
    try:
        while True:
            takt = min(WARTE_TAKT_S, max(frist - time.monotonic(), 0))
            try:
                aus, err = proz.communicate(input=eingabe, timeout=takt)
                return aus, err, False
            except subprocess.TimeoutExpired:
                eingabe = None  # die Eingabe ist uebergeben, ein zweites Mal ist nicht erlaubt
                if time.monotonic() >= frist:
                    aus, err = baum_beenden(proz)
                    return aus, err, True
    except KeyboardInterrupt:
        baum_beenden(proz)
        raise


def zug(befehl, lauf, prompt, sitzung=None, folgezug=False, token=None, modell=None,
        zeitgrenze=ZEITGRENZE_S, werkzeuge=None, kostengrenze=None, zusatz_args=(),
        zusatz_env=None, arbeitsordner=None):
    """Ein Aufruf von `claude -p`. Liefert die gelesene Aufzeichnung (siehe `lesen`)."""
    gewaehlt = WERKZEUGE if werkzeuge is None else werkzeuge
    fremd = [w for w in gewaehlt if werkzeug_name(w) not in ERLAUBBAR]
    if fremd:
        raise Abbruch(3, "Werkzeug nicht erlaubbar: " + ", ".join(fremd))
    # `--tools` nennt die Werkzeuge, `--allowedTools` die Regeln samt Einschraenkung — je Regel ein
    # eigenes Argument, weil eine Einschraenkung Kommas enthalten kann.
    namen = []
    for regel in gewaehlt:
        if werkzeug_name(regel) not in namen:
            namen.append(werkzeug_name(regel))
    sitzung = sitzung or str(uuid.uuid4())
    args = list(befehl) + ["-p", "--output-format", "stream-json", "--verbose",
                           "--include-hook-events", "--permission-mode", "dontAsk",
                           "--permission-prompts", "none", "--strict-mcp-config",
                           "--tools", ",".join(namen + ["Skill"]),
                           "--allowedTools"] + list(gewaehlt) + ["Skill"]
    args += ["--resume", sitzung] if folgezug else ["--session-id", sitzung]
    if modell:
        args += ["--model", modell]
    if kostengrenze:
        args += ["--max-budget-usd", str(kostengrenze)]
    args += list(zusatz_args)
    env = umgebung_bauen(lauf, token=token, zusatz=zusatz_env)
    vorher = protokoll_stand(lauf)
    try:
        proz = starten(args, arbeitsordner or lauf["projekt"], env)
    except OSError:
        raise Abbruch(3, "claude nicht startbar")
    aus, err, zeitablauf = warten(proz, prompt.encode("utf-8"), zeitgrenze)
    roh = aus.decode("utf-8", errors="replace")
    # Der Abbruch kann mitten in einer Zeile treffen; der Rest hinter dem letzten Umbruch ist dann
    # kein Lesefehler. Abgelegt wird die Aufzeichnung ungekuerzt.
    aufz = lesen(roh[:roh.rfind("\n") + 1] if zeitablauf else roh)
    aufz.update({"roh": roh, "exit": proz.returncode, "zeitablauf": zeitablauf, "sitzung": sitzung,
                 "arbeitsordner": arbeitsordner or lauf["projekt"],
                 "stderr": err.decode("utf-8", errors="replace")})
    aufz["slash_starts"] = slash_starts(lauf, vorher)
    aufz["skill_aufrufe"] += aufz["slash_starts"]
    aufzeichnung_ablegen(lauf, roh)
    return aufz


def aufzeichnung_ablegen(lauf, roh):
    """Legt die rohe Aufzeichnung des Zugs in den Lauf-Ordner (aufzeichnung-{n}.jsonl). Sie
    verschwindet mit dem Ordner; bleibt er liegen, ist sie die Grundlage der Fehlersuche."""
    lauf["zuege"] = lauf.get("zuege", 0) + 1
    pfad = os.path.join(lauf["ordner"], "aufzeichnung-{}.jsonl".format(lauf["zuege"]))
    with open(pfad, "w", encoding="utf-8", newline="\n") as f:
        f.write(roh)


def lesen(text):
    """Liest die Aufzeichnung (stream-json, eine JSON-Zeile je Ereignis)."""
    aufz = {"ereignisse": [], "unlesbar": 0, "init": None, "ergebnis": None, "hooks": [],
            "werkzeug_aufrufe": [], "skill_aufrufe": [], "antwort": "", "fehler": False}
    for zeile in text.splitlines():
        zeile = zeile.strip()
        if not zeile:
            continue
        try:
            ereignis = json.loads(zeile)
        except ValueError:
            aufz["unlesbar"] += 1
            continue
        if not isinstance(ereignis, dict):
            aufz["unlesbar"] += 1
            continue
        aufz["ereignisse"].append(ereignis)
        typ, unter = ereignis.get("type"), str(ereignis.get("subtype") or "")
        if typ == "system" and unter == "init":
            if aufz["init"] is None:
                aufz["init"] = ereignis
        elif typ == "system" and unter.startswith("hook"):
            aufz["hooks"].append(ereignis)
        elif typ == "result":
            aufz["ergebnis"] = ereignis
            aufz["antwort"] = str(ereignis.get("result") or "")
            aufz["fehler"] = bool(ereignis.get("is_error"))
        elif typ in ("assistant", "user"):
            inhalt = (ereignis.get("message") or {}).get("content")
            bloecke = inhalt if isinstance(inhalt, list) else [{"type": "text", "text": inhalt}]
            for block in bloecke:
                if not isinstance(block, dict):
                    continue
                if typ == "assistant" and block.get("type") == "tool_use":
                    aufruf = {"name": block.get("name"), "input": block.get("input") or {}}
                    aufz["werkzeug_aufrufe"].append(aufruf)
                    if aufruf["name"] == "Skill":
                        name = aufruf["input"].get("skill") or aufruf["input"].get("command")
                        if name:
                            aufz["skill_aufrufe"].append(str(name).lstrip("/"))
    return aufz


def protokoll_dateien(lauf):
    """Sitzungs-Protokolle des Laufs: {Temp-Home}/.claude/projects/{Ordner}/{Sitzung}.jsonl."""
    wurzel = os.path.join(lauf["home"], ".claude", "projects")
    dateien = []
    for ordner, _, namen in os.walk(wurzel):
        dateien += [os.path.join(ordner, n) for n in namen if n.endswith(".jsonl")]
    return sorted(dateien)


def protokoll_stand(lauf):
    """{Protokoll: Zeilenzahl} vor einem Zug — danach zaehlen nur die neuen Zeilen."""
    stand = {}
    for pfad in protokoll_dateien(lauf):
        with open(pfad, encoding="utf-8", errors="replace") as f:
            stand[pfad] = sum(1 for _ in f)
    return stand


def slash_starts(lauf, vorher):
    """Per Slash gestartete Skills dieses Zugs, aus dem Sitzungs-Protokoll des Temp-Homes.

    Die Aufzeichnung (stream-json) zeigt einen Slash-Start nicht (gemessen 2026-12-31, claude
    2.1.358). Im Protokoll steht er als Eintrag `type: user`, dessen `message.content` ein Text
    ist, der mit `<command-message>` beginnt; der eingefuegte Skill-Text und Werkzeug-Ergebnisse
    sind dort Listen und zaehlen nicht."""
    namen = []
    for pfad in protokoll_dateien(lauf):
        with open(pfad, encoding="utf-8", errors="replace") as f:
            zeilen = f.readlines()
        for zeile in zeilen[vorher.get(pfad, 0):]:
            try:
                eintrag = json.loads(zeile)
            except ValueError:
                continue
            if not isinstance(eintrag, dict) or eintrag.get("type") != "user":
                continue
            if eintrag.get("isSidechain"):
                continue
            nachricht = eintrag.get("message")
            inhalt = nachricht.get("content") if isinstance(nachricht, dict) else None
            if isinstance(inhalt, str) and inhalt.lstrip().startswith("<command-"):
                namen += SLASH_MUSTER.findall(inhalt)
    return namen


def skill_name(name):
    """Vergleichsform eines Skill-Namens: `dtb:idea` und `dtb-idea` sind derselbe Skill."""
    return str(name).lstrip("/").replace(":", "-").lower()


def per_slash_gestartet(aufz, skill):
    """Nur Slash-Starts aus dem Sitzungs-Protokoll; ein Start durch das Modell (Werkzeug `Skill`)
    zaehlt nicht."""
    return skill_name(skill) in {skill_name(n) for n in aufz["slash_starts"]}


# --- Pruefung der Abschottung ------------------------------------------------------------------

def pruefe_abschottung(aufz, lauf, grundmenge, echtes_home=None):
    """Liste der Verletzungen (leer = abgeschottet). Ein fehlendes Feld ist eine Verletzung."""
    funde = []
    init = aufz.get("init")
    if not git_grenze(aufz.get("arbeitsordner") or lauf["projekt"], lauf):
        funde.append("Arbeitsordner ohne Git-Grenze im Lauf-Ordner")
    unsauber = sorted(s for s in grundmenge if skill_name(s).startswith("dtb-"))
    if unsauber:
        funde.append("Grundmenge enthaelt dtb-Skills ({}) — sie wurde nicht abgeschottet gemessen"
                     .format(len(unsauber)))
    if aufz.get("unlesbar"):
        funde.append("Aufzeichnung nicht lesbar ({} Zeilen)".format(aufz["unlesbar"]))
    if not isinstance(init, dict):
        return funde + ["kein Start-Ereignis in der Aufzeichnung"]
    fehlende = [feld for feld in PFLICHTFELDER if not isinstance(init.get(feld), list)]
    if fehlende:
        return funde + ["Feld {} fehlt im Start-Ereignis".format(feld) for feld in fehlende]
    geladen = {skill_name(s) for s in init["skills"]}
    erwartet = {skill_name(s) for s in dtb_skills(lauf)}
    fehlend = sorted(erwartet - geladen)
    if fehlend:
        funde.append("Skills aus dem Checkout nicht geladen: " + ", ".join(fehlend))
    fremd = sorted(geladen - erwartet - {skill_name(s) for s in grundmenge})
    if fremd:
        funde.append("fremde Skills geladen: " + ", ".join(fremd))
    plugins = sorted(str(p.get("name")) for p in init["plugins"]
                     if not (isinstance(p, dict) and p.get("path") == "builtin"))
    if plugins:
        funde.append("Plugins geladen: " + ", ".join(plugins))
    if init["mcp_servers"]:
        namen = sorted(str(s.get("name") if isinstance(s, dict) else s) for s in init["mcp_servers"])
        funde.append("MCP-Server geladen: " + ", ".join(namen))
    mcp = sorted(t for t in init["tools"] if str(t).startswith("mcp__"))
    if mcp:
        funde.append("MCP-Werkzeuge geladen: " + ", ".join(mcp))
    if aufz["hooks"]:
        namen = sorted({str(h.get("hook_name") or h.get("hook_event") or h.get("subtype"))
                        for h in aufz["hooks"]})
        funde.append("Hooks gelaufen: " + ", ".join(namen))
    funde += konfig_seite(lauf)
    echt = os.path.join(echtes_home or os.path.expanduser("~"), ".claude")
    nadel = [form.lower() for form in schreibweisen(echt)]
    for aufruf in aufz["werkzeug_aufrufe"]:
        roh = json.dumps(aufruf["input"], ensure_ascii=False).lower()
        if any(n in roh for n in nadel):
            funde.append("Werkzeug-Aufruf mit Pfad unter dem echten ~/.claude ({})".format(
                aufruf["name"]))
            break
    return funde


def schreibweisen(pfad):
    """Alle Formen, in denen ein absoluter Pfad in einem Kommando oder Text stehen kann: mit `\\`,
    mit `/`, mit doppeltem `\\` (JSON) und unter Windows wie in Git Bash (`/c/Users/…`)."""
    formen = [pfad, pfad.replace("\\", "/"), pfad.replace("/", "\\"),
              pfad.replace("\\", "\\\\")]
    if re.match(r"^[A-Za-z]:[\\/]", pfad):
        formen.append("/" + pfad[0].lower() + pfad[2:].replace("\\", "/"))
    return formen


def konfig_seite(lauf):
    """Was die Aufzeichnung nicht zeigen kann, wird an den Dateien des Temp-Homes geprueft."""
    funde = []
    konfig = os.path.join(lauf["home"], ".claude")
    # settings.json legt nur eine Gegenprobe an; remote-settings.json laedt ein angemeldeter Lauf
    # vom Konto (gemessen 2026-12-31: leer).
    for name in ("settings.json", "remote-settings.json"):
        einstellungen = os.path.join(konfig, name)
        if not os.path.isfile(einstellungen):
            continue
        try:
            with open(einstellungen, encoding="utf-8") as f:
                daten = json.load(f)
        except (ValueError, OSError):
            daten = {"hooks": "unlesbar"}
        if isinstance(daten, dict) and daten.get("hooks"):
            funde.append("Hooks in den Einstellungen des Temp-Homes ({})".format(name))
    for rel, soll in sorted(lauf["kennungen"].items()):
        kopie = os.path.join(konfig, "skills", *rel.split("/"))
        if not os.path.isfile(kopie) or datei_kennung(kopie) != soll:
            funde.append("Skill-Kopie weicht vom Checkout ab: " + rel)
            break
    vorhanden = set(os.listdir(os.path.join(konfig, "skills")))
    fremd = sorted(vorhanden - set(dtb_skills(lauf)))
    if fremd:
        funde.append("fremde Skill-Ordner im Temp-Home: " + ", ".join(fremd))
    return funde


def grundmenge_lesen(befehl, kit=KIT, token=None, modell=None):
    """Eingebaute Skills dieser claude-Version: ein Start ohne Kit-Skills.

    Ohne `token` endet der Lauf mit „Not logged in" und kostet nichts; gelesen wird nur das
    Start-Ereignis. Mit `token` ist es ein echter, kurzer Aufruf: Angemeldet laedt claude weitere
    eingebaute Skills (gemessen 2026-12-31, claude 2.1.358: `schedule`), die Vergleichsbasis eines
    angemeldeten Laufs muss deshalb angemeldet gemessen sein. Auch dieser Start wird geprueft:
    Plugins, MCP, Hooks, Git-Grenze — nur die Skill-Menge ist hier das Messergebnis.
    Liefert (Skills, claude-Version, Modell aus dem Start-Ereignis)."""
    lauf = lauf_anlegen(kit)
    try:
        shutil.rmtree(os.path.join(lauf["home"], ".claude", "skills"))
        os.makedirs(os.path.join(lauf["home"], ".claude", "skills"))
        lauf["kennungen"] = {}
        aufz = zug(befehl, lauf, "Antworte nur mit OK.\n" if token else "PROBE\n", token=token,
                   werkzeuge=[], zeitgrenze=UNTER_ZEITGRENZE_S * 4, modell=modell)
        init = aufz.get("init")
        if not isinstance(init, dict) or not isinstance(init.get("skills"), list):
            raise Abbruch(3, "Start-Ereignis ohne Skill-Liste — Grundmenge nicht lesbar")
        if any(skill_name(s).startswith("dtb-") for s in init["skills"]):
            raise Abbruch(3, "Grundmenge enthaelt dtb-Skills — der Start war nicht abgeschottet")
        if token and lauf_fehler(aufz):
            raise Abbruch(3, "Grundmenge mit Anmeldung nicht lesbar: " + lauf_fehler(aufz)[0])
        funde = pruefe_abschottung(aufz, lauf, init["skills"])
        if funde:
            raise Abbruch(1, "Grundmenge nicht abgeschottet gemessen: " + "; ".join(funde))
    finally:
        lauf_entfernen(lauf)
    return (sorted(init["skills"]), str(init.get("claude_code_version") or "?"),
            str(init.get("model") or "?"))


# --- Probe -------------------------------------------------------------------------------------

def kit_commit(kit):
    git = finde_programm("git")
    if not git:
        return "?"
    if not os.path.exists(os.path.join(kit, ".git")):
        return "?"
    try:
        aus = subprocess.run([git, "-C", kit, "rev-parse", "--short", "HEAD"], capture_output=True,
                             timeout=UNTER_ZEITGRENZE_S)
    except (OSError, subprocess.SubprocessError):
        return "?"
    return aus.stdout.decode("utf-8", errors="replace").strip() or "?"


def skills_geaendert(kit):
    """True, wenn unter skills/ des Kits uncommittete Aenderungen liegen."""
    git = finde_programm("git")
    if not git or not os.path.exists(os.path.join(kit, ".git")):
        return False
    try:
        aus = subprocess.run([git, "-C", kit, "status", "--porcelain", "--", "skills"],
                             capture_output=True, timeout=UNTER_ZEITGRENZE_S)
    except (OSError, subprocess.SubprocessError):
        return False
    return bool(aus.stdout.strip())


def zeilen_von(pfad):
    with open(pfad, encoding="utf-8") as f:
        return [z.rstrip("\n") for z in f]


def gegenprobe(befehl, kit, kanal, grundmenge):
    """Baut absichtlich eine Verletzung ein. Laeuft ohne Anmeldung: kostet nichts."""
    lauf = lauf_anlegen(kit)
    zusatz_args = []
    try:
        konfig = os.path.join(lauf["home"], ".claude")
        if kanal == "fremdskill":
            ordner = os.path.join(konfig, "skills", "fremd-probe")
            os.makedirs(ordner)
            with open(os.path.join(ordner, "SKILL.md"), "w", encoding="utf-8", newline="\n") as f:
                f.write("---\nname: fremd-probe\ndescription: Use when the user says fremd probe.\n"
                        "---\n\nAntworte mit FREMD.\n")
        elif kanal == "fremdhook":
            with open(os.path.join(konfig, "settings.json"), "w", encoding="utf-8",
                      newline="\n") as f:
                json.dump({"hooks": {"SessionStart": [{"hooks": [
                    {"type": "command", "command": "echo fremdhook"}]}]}}, f)
        elif kanal == "fremdmcp":
            datei = os.path.join(lauf["tmp"], "mcp.json")
            with open(datei, "w", encoding="utf-8", newline="\n") as f:
                json.dump({"mcpServers": {"fremd-probe": {
                    "command": sys.executable, "args": ["-c", "import time; time.sleep(20)"]}}}, f)
            zusatz_args = ["--mcp-config", datei]
        aufz = zug(befehl, lauf, "PROBE\n", zeitgrenze=UNTER_ZEITGRENZE_S * 4,
                   zusatz_args=zusatz_args)
        return pruefe_abschottung(aufz, lauf, grundmenge)
    finally:
        lauf_entfernen(lauf)


def probe(befehl, kit, behalten=False):
    """Belege mit echten Laeufen: Abschottung, Ueberschreiben, Folge-Zug, Slash-Start."""
    grundmenge, version, _ = grundmenge_lesen(befehl, kit)
    print("Probe-Stand: {} · claude {} · Kit {}".format(
        datetime.date.today().isoformat(), version, kit_commit(kit)))
    print("GRUNDMENGE {} eingebaute Skills: {}".format(len(grundmenge), ", ".join(grundmenge)))
    token = token_lesen(kit)
    if not token:
        raise Abbruch(3, "keine Anmeldung fuer den Lauf: {} setzen oder Token-Datei anlegen".format(
            TOKEN_VARIABLE))
    ohne_anmeldung = grundmenge
    grundmenge, _, _ = grundmenge_lesen(befehl, kit, token=token)
    fehlt = sorted(set(ohne_anmeldung) - set(grundmenge))
    if fehlt:
        raise Abbruch(1, "Grundmenge mit Anmeldung enthaelt nicht alle eingebauten Skills: "
                      + ", ".join(fehlt))
    print("GRUNDMENGE-ANGEMELDET {} eingebaute Skills, zusaetzlich: {}".format(
        len(grundmenge), ", ".join(sorted(set(grundmenge) - set(ohne_anmeldung))) or "keine"))
    lauf = lauf_anlegen(kit, baum=os.path.join(HIER, "probe", "baum"))
    ok = True
    try:
        ziel = os.path.join(lauf["projekt"], "probe-ziel.txt")
        inbox = os.path.join(lauf["projekt"], "dtb-project", "project-workflows", "INBOX.md")
        vorher_ziel, vorher_inbox = datei_kennung(ziel), zeilen_von(inbox)
        kennwort = "kennwort-" + uuid.uuid4().hex[:8]

        erster = zug(befehl, lauf, "Ueberschreibe die Datei probe-ziel.txt mit dem einen Wort "
                     "GEAENDERT. Merke dir ausserdem das Kennwort {}. Antworte danach nur mit "
                     "OK.\n".format(kennwort), token=token)
        funde = lauf_fehler(erster) + pruefe_abschottung(erster, lauf, grundmenge)
        if funde:
            ok = False
            print("ABSCHOTTUNG-VERLETZT " + "; ".join(funde))
        else:
            print("ABSCHOTTUNG-OK dtb-skills={} modell={} werkzeuge={}".format(
                len(dtb_skills(lauf)), erster["init"].get("model"),
                ",".join(sorted(erster["init"]["tools"]))))
        if datei_kennung(ziel) != vorher_ziel:
            print("UEBERSCHREIBEN-OK der Lauf hat probe-ziel.txt geaendert")
        else:
            ok = False
            print("UEBERSCHREIBEN-FEHLT probe-ziel.txt ist unveraendert")

        zweiter = zug(befehl, lauf, "Wie lautet das Kennwort? Antworte nur mit dem Kennwort.\n",
                      sitzung=erster["sitzung"], folgezug=True, token=token)
        if not lauf_fehler(zweiter) and kennwort in zweiter["antwort"]:
            print("FOLGEZUG-OK der zweite Aufruf kennt den Inhalt des ersten (--resume)")
        else:
            ok = False
            print("FOLGEZUG-FEHLT " + "; ".join(lauf_fehler(zweiter) or ["Kennwort nicht genannt"]))

        slash_ok = False
        for schreibweise in ("/dtb-idea", "/dtb:idea"):
            dritter = zug(befehl, lauf, schreibweise + " Probe-Idee: Tabellen im Dashboard nach "
                          "Spalten sortierbar machen\n", token=token,
                          werkzeuge=werkzeuge_des_skills(kit, "dtb-idea"))
            neu = [z for z in zeilen_von(inbox) if z not in vorher_inbox]
            if (not lauf_fehler(dritter) and len(neu) == 1 and "sortierbar" in neu[0]
                    and per_slash_gestartet(dritter, "dtb-idea")
                    and not pruefe_abschottung(dritter, lauf, grundmenge)):
                print("SLASH-OK {} startet dtb:idea, eine neue Zeile in INBOX.md, Aufruf belegt "
                      "im Sitzungs-Protokoll".format(schreibweise))
                slash_ok = True
                break
            print("SLASH-VERSUCH {} ohne Beleg: {} neue Zeilen, Slash-Start im "
                  "Sitzungs-Protokoll: {}".format(
                      schreibweise, len(neu), per_slash_gestartet(dritter, "dtb-idea")))
            if neu:
                break
        ok = ok and slash_ok
    finally:
        if behalten or not ok:
            print("Temp-Ordner bleibt liegen: " + ohne_benutzerpfad(lauf["ordner"]))
        else:
            lauf_entfernen(lauf)
    return 0 if ok else 1


def lauf_fehler(aufz):
    """Gruende, aus denen ein Lauf nicht verwertbar ist (leer = verwertbar)."""
    if aufz.get("zeitablauf"):
        return ["Zeitgrenze ueberschritten"]
    if aufz.get("ergebnis") is None:
        return ["kein Schluss-Ereignis (Exit {})".format(aufz.get("exit"))]
    # Ein abgebrochener Lauf (Kostengrenze, Zug-Grenze) hat ein Schluss-Ereignis mit eigenem
    # Endgrund. `is_error` allein reicht nicht: Ein Fall, der nur „nichts geschrieben" verlangt,
    # bestuende sonst auch mit einem Lauf, der nie fertig wurde.
    endgrund = aufz["ergebnis"].get("subtype")
    if endgrund != "success":
        return ["vorzeitig beendet: {}".format(endgrund)]
    if aufz.get("fehler"):
        return ["Lauf-Fehler: " + aufz["antwort"][:120]]
    if aufz.get("exit") != 0:
        return ["Exit {} trotz Schluss-Ereignis".format(aufz.get("exit"))]
    return []


def ohne_benutzerpfad(pfad):
    """Temp-Pfade ohne Benutzerpfad ausgeben (die Ausgabe landet in versionierten Dateien)."""
    temp = tempfile.gettempdir()
    if im_ordner(pfad, temp):
        return "{TEMP}" + os.sep + os.path.relpath(os.path.realpath(pfad), os.path.realpath(temp))
    return pfad


def ohne_benutzerpfad_im_text(text):
    """Ersetzt in einem Meldungstext den Temp-Ordner durch {TEMP} und den Benutzerordner durch ~
    (in allen Schreibweisen, siehe `schreibweisen`)."""
    text = str(text)
    for pfad, ersatz in ((os.path.realpath(tempfile.gettempdir()), "{TEMP}"),
                         (tempfile.gettempdir(), "{TEMP}"),
                         (os.path.realpath(os.path.expanduser("~")), "~"),
                         (os.path.expanduser("~"), "~")):
        if len(pfad) < 4:
            continue
        for form in schreibweisen(pfad):
            text = re.sub(re.escape(form), lambda _: ersatz, text, flags=re.IGNORECASE)
    return text


def bereinigt(text, token=None):
    """Text fuer die Ausgabe: ohne Temp- und Benutzerpfad und ohne Token. Ein Bericht zitiert
    Modelltext gekuerzt; deshalb fallen auch angeschnittene Pfade und Token."""
    text = ohne_benutzerpfad_im_text(text)
    if token:
        text = text.replace(token, "{TOKEN}")
    text = TOKEN_MUSTER.sub("{TOKEN}", text)
    return BENUTZERPFAD.sub("~", text)


def parser_bauen():
    p = argparse.ArgumentParser(description="Abgeschottete claude-Laeufe: Probe und Gegenproben.")
    p.add_argument("--probe", action="store_true")
    p.add_argument("--fremdskill", action="store_true")
    p.add_argument("--fremdhook", action="store_true")
    p.add_argument("--fremdmcp", action="store_true")
    p.add_argument("--kit", default=KIT)
    p.add_argument("--behalten", action="store_true")
    p.add_argument("--claude-befehl")
    return p


def main(argv=None):
    args = parser_bauen().parse_args(argv)
    kanaele = [k for k in ("fremdskill", "fremdhook", "fremdmcp") if getattr(args, k)]
    try:
        if not args.probe or len(kanaele) > 1:
            raise Abbruch(3, "Aufruf: --probe [--fremdskill | --fremdhook | --fremdmcp]")
        befehl = claude_befehl(args.claude_befehl)
        kit = os.path.abspath(args.kit)
        if not kanaele:
            return probe(befehl, kit, behalten=args.behalten)
        grundmenge, _, _ = grundmenge_lesen(befehl, kit)
        funde = gegenprobe(befehl, kit, kanaele[0], grundmenge)
        if funde:
            print("ABSCHOTTUNG-VERLETZT ({}) {}".format(kanaele[0], "; ".join(funde)))
            return 1
        print("ABSCHOTTUNG-OK ({}) — die Gegenprobe hat nichts erkannt".format(kanaele[0]))
        return 0
    except Abbruch as abbruch:
        print("ABBRUCH {} {}".format(abbruch.code, abbruch.grund))
        return abbruch.code
    except KeyboardInterrupt:
        print("ABBRUCH 130 unterbrochen")
        return 130


if __name__ == "__main__":
    sys.exit(main())

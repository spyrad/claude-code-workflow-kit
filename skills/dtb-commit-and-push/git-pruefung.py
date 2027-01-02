"""git-pruefung.py - Commit- und Push-Pruefung fuer dtb:commit-and-push, dtb:workflow-checkpoint, dtb:worker, dtb:implement.

Eine Quelle fuer alle Stopps vor einem Commit bzw. Push. Das Programm entscheidet
deterministisch und meldet jeden Stopp-Grund ueber einen eigenen Exit-Code.

Gegen-Hinweis (Kopplung): Dieses Programm gehoert `dtb:commit-and-push` und wird von
`dtb:workflow-checkpoint` Schritt 5b, `dtb:worker` („Abschluss") und `dtb:implement` (Ritual
Punkt 3) mitgenutzt - Pfad, Unterbefehle und Exit-Codes nur mit allen vier Seiten aendern.
Den Unterbefehl `pfade` nutzt nur `dtb:workflow-checkpoint`; EIGENE_PFADE folgt dessen `produces`.
`dtb:worker` ruft `pr` ueber `../dtb-worker/abschluss.py` auf, das dieses Programm als Modul laedt und
diese Namen nutzt: finde_programm, git, git_root, pfad_aufloesen, sonderzustaende, enthalten, commits,
abgenommen_pruefen, melde, Stopp, main (Selbsttest: test_namen_fuer_abschluss).

Aufruf
------
  python git-pruefung.py commit-check --root {root} [--pfad {p}]...
      Sonderzustaende des Roots, Red-Flags und Inhaltspruefung auf den genannten Pfaden.
      Ohne --pfad: alle geaenderten und untracked Pfade des Roots (wie commit-and-push).
      --pfad darf relativ zum Root oder absolut sein und darf ein Verzeichnis nennen.

  python git-pruefung.py push --root {root} [--deploy-on-push] [--ohne-sichtbarkeit]
                              [--bestaetigt 20|21|24|25]... [--bestaetigt-ziel {host/pfad}]
                              [--pull-request]
      Remote-, Tracking-, Sichtbarkeits- und Deploy-Pruefung, danach
      `git push origin HEAD:refs/heads/{ziel}` - genau der gepruefte Branch, nie --force.
      Eine Ablehnung wird klassifiziert. Sichtbarkeit: nur die tatsaechliche Push-URL zaehlt;
      GitHub -> gh, lokaler Pfad -> keine Veroeffentlichung, sonst Code 24.
      Mehr als eine Push-URL (zweite pushurl/url) -> Code 24: gepusht wuerde an alle,
      geprueft waere nur eine.
      --ohne-sichtbarkeit: oeffentlich (23) und „kein GitHub-Ziel" (24) sind kein Stopp -
      nur fuer einen vom Menschen veranlassten Push (dtb:commit-and-push; dtb:worker nach der
      Diff-Abnahme); der Auto-Push des Checkpoints setzt den Schalter nie. Auch mit Schalter bleibt Code 24, wenn die
      tatsaechliche Push-URL auf einen anderen Host oder ein anderes Repo zeigt als die
      eingetragene (insteadOf/pushInsteadOf - eine verdeckte Umleitung; https<->ssh auf
      dasselbe Repo ist keine) oder es mehrere Push-URLs gibt. Alle uebrigen Stopps gelten.
      --bestaetigt 20|21|24|25: der Mensch hat genau diesen Stopp (kein Tracking-Branch, fremdes
      Remote, umgeleitete Push-URL bzw. Live-Deploy) bestaetigt - nur er entfaellt, alle
      uebrigen Pruefungen und der explizite Refspec gelten weiter (dtb:commit-and-push nach `ja`;
      der Checkpoint setzt ihn nie). Bei 20 pusht das Programm mit -u auf einen Branch gleichen
      Namens am Push-Remote. 24 wirkt nur mit --ohne-sichtbarkeit und nur auf die Umleitung
      (stderr nennt eingetragenes und tatsaechliches Ziel); mehrere Push-URLs bleiben ein Stopp.
      --bestaetigt-ziel {host/pfad}: Pflicht zu --bestaetigt 24 (sonst Code 2) - die
      `tatsaechlich:`-Zeile, die der Mensch bestaetigt hat. Gepusht wird nur, wenn das
      tatsaechliche Ziel genau dieses ist; sonst Code 24. Ein Ziel `<nicht lesbar>` ist nicht
      bestaetigbar.
      --pull-request (Repos mit `pull_request: true`): vor dem Hochladen auf GitHub nachsehen, ob
      ein offener Pull Request dieses Branches zur Uebernahme vorgemerkt ist -> Code 27. Ein
      Push braechte sonst nicht abgenommene Commits bei Gruen auf den Standard-Branch.

  python git-pruefung.py pr --root {root} [--branch {branch} --stand {commit}]
                            [--deploy-on-push] [--ohne-sichtbarkeit] [--bestaetigt 21|24|25|46]...
                            [--bestaetigt-ziel {host/pfad}]
      --stand {commit}: Pflicht fuer jeden Arbeits-Branch (sonst Code 2) - die Kennung (7 bis
      40 Hex-Zeichen) des Commits, den der Mensch abgenommen hat. Steht der Branch woanders,
      wird nichts hochgeladen (Code 48): Nur Abgenommenes darf uebernommen werden, auch wenn
      seit dem ersten Aufruf Commits dazugekommen sind.
      Der Weg ueber den Pull Request (Repos mit `pull_request: true`): Vorpruefungen wie
      `push`, Voraussetzungen auf GitHub pruefen, hochladen, Pull Request anlegen oder
      weiterverwenden, Uebernahme vormerken (Auto-Merge als Merge-Commit), hoechstens 300 s
      warten, Standard-Branch lokal nachziehen. Ohne --branch: der ausgecheckte Branch. Der
      Standard-Branch (laut GitHub) geht ueber `upload/{standard}`, jeder andere ueber seinen
      eigenen Namen. Wiederholbar: nach 42 oder 45 holt ein zweiter Aufruf den Rest nach.
      Nie --force, nie `gh pr merge --admin`, keine Aenderung an Regeln oder Einstellungen.
      Ein fehlender Tracking-Branch ist hier kein Stopp. Bash-Zeitgrenze des Aufrufs: 600 s.

  python git-pruefung.py pfade --projekt {ordner} [--root {ordner}]...
                               [--changelog {pfad}] [--workflows {pfad}] [--rules {pfad}]
      Trennt die offenen Aenderungen je Root in eigene Pfade des Checkpoints (EIGENE_PFADE,
      relativ zum Projekt-Ordner) und fremde. Liest nur. Der Root des Projekts ist immer
      dabei, weitere Roots (Code-Repos aus der Config) nennt --root; doppelte fallen weg.
      --changelog/--workflows/--rules: Ordner aus der Config, relativ zum Projekt oder absolut;
      weggelassen gelten die Standardpfade unter dtb-project/. Leer, `.`, `..`, der
      Projekt-Ordner selbst oder ein Pfad ausserhalb -> Code 2: sonst zaehlte Fremdes als eigen.
      Ebenso, wenn der Changelog-Ordner den Workflow- oder Regel-Ordner enthaelt.
      stdout: `CODE 0 eigen={n} fremd={m} unklar={k}`. stderr: je Pfad eine Zeile, Felder durch
      Tabulator getrennt, Pfade relativ zum Root und unveraendert lesbar (Umlaute, Leerzeichen):
        EIGEN {root} {pfad} | FREMD {root} {pfad}
        UNKLAR {root} {maskierter Name}   Name mit Steuerzeichen oder kein UTF-8: nicht committen
        ROOT-FEHLER {root} {grund}        nur dieser Neben-Root ist nicht lesbar
      Reihenfolge: EIGEN zuerst, FREMD zuletzt.
      Eine Umbenennung liefert beide Pfade. Was selbst ein anderer Root ist oder darin liegt,
      zaehlt nur dort. Ist der Root des Projekts nicht lesbar -> Code 2.

Ausgabe
-------
  stdout: genau eine Zeile `CODE {n} {kurzgrund}`
  stderr: Details (Pfade, Datei:Zeile). Ein Musterwert wird nie ausgegeben.

Exit-Codes
----------
   0  ok (push: `CODE 0 {alt}..{neu} ({n} Commits) → {remote}/{branch}`, bei einem neuen
      Remote-Branch `CODE 0 {neu} ({n} Commits, neuer Branch) → {remote}/{branch}`)
   2  Aufruffehler (falsche Argumente, Root ist kein Git-Repo)
  10  Red-Flag (Dateiname, Datei > 1 MB, neu getracktes .claude/settings.local.json
      in jedem Ordner)
  11  Merge, Rebase, Cherry-Pick oder Revert laeuft
  12  detached HEAD
  13  Inhalts-Treffer (Schluesselmuster in hinzugefuegten Zeilen, auch Binaerinhalt;
      eine unlesbare Datei zaehlt als Treffer) - hat Vorrang vor 10; beide Pruefungen
      laufen immer ueber alle Pfade, stderr nennt die Treffer beider
  20  kein Tracking-Branch
  21  fremdes Remote (nicht genau ein Remote `origin`, oder Push-Ziel nicht `origin`)
  22  non-fast-forward (Push abgelehnt, Remote divergiert)
  23  oeffentliches Repo
  24  Sichtbarkeit nicht ermittelbar (Ziel weder GitHub noch lokal, kein gh, Fehler,
      Timeout 15 s)
  25  Live-Deploy (--deploy-on-push)
  26  Push aus anderem Grund abgelehnt
  27  Branch ist zur Uebernahme vorgemerkt (nur push --pull-request) - nichts hochgeladen
  30  nichts zu pushen (pr: der Branch hat nichts Eigenes; beim Standard-Branch ist auch
      lokal nichts nachzuziehen)

  Nur `pr` (dort heisst 0: uebernommen und lokal nachgezogen); 43 und 44 auch bei
  `push --pull-request`:
  40  Pflicht-Pruefung rot - nichts uebernommen, Uebernahme bleibt vorgemerkt
  41  Konflikt mit dem Standard-Branch (auch: offene Aenderungen verhindern das Einarbeiten)
  42  wartet noch - Uebernahme bleibt vorgemerkt, spaeter erneut aufrufen
  43  GitHub nicht erreichbar, nicht angemeldet oder Aufruf abgelehnt
  44  Voraussetzung fehlt (kein GitHub-Repo, Auto-Merge oder Merge-Commits aus, keine
      Pflicht-Pruefung per Ruleset) - ohne Pflicht-Pruefung kaeme alles ungeprueft hinein
  45  uebernommen, aber lokal nicht nachgezogen - Grund beheben, erneut aufrufen
  46  gestoppt, dieser Stand ist nicht uebernommen: Pull Request geschlossen oder mit einem
      anderen Stand uebernommen, Vormerkung waehrend des Wartens zurueckgenommen, oder (vor
      dem Hochladen) ein offener Pull Request ist nicht vorgemerkt - weiter nur mit
      --bestaetigt 46, das merkt wieder vor
  47  der Branch enthaelt Commits des lokalen Standard-Branches, die noch nicht auf GitHub
      sind (Notizen) - erst diese hochladen
  48  der Arbeits-Branch steht nicht auf dem abgenommenen Commit (--stand) - nichts
      hochgeladen, stderr nennt die Commits seit der Abnahme
  stderr nennt ab dem angelegten Pull Request Nummer und Link und, solange eine Vormerkung
  aktiv ist (40, 42, ggf. 41), den Befehl, der sie zuruecknimmt.

Unerwartete Fehler enden als Code 2 (Aufruffehler) mit Fehlertyp auf stderr - nie ohne
CODE-Zeile.

Plattform: setzt UTF-8 und LF auf stdout/stderr selbst, loest `~` und MSYS-Pfade
(`/c/...`) selbst auf, ruft git mit LC_ALL=C auf (englische Meldungen fuer die
Klassifizierung). git und gh werden nur aus absoluten PATH-Eintraegen gestartet, nie aus
dem aktuellen Verzeichnis.
"""

import argparse
import fnmatch
import json
import os
import re
import subprocess
import sys
import time
import unicodedata
import urllib.parse

# ---------------------------------------------------------------------------
# Muster (je eine benannte Liste - die eine Quelle fuer alle Skills)
# ---------------------------------------------------------------------------

# Red-Flags auf den Dateinamen (Basename, ohne Gross-/Kleinschreibung).
RED_FLAG_NAMEN = [
    ".env*", "secrets.*", "credentials.*", "*.pem", "*.key", "id_rsa*",
    "*.p12", "*.pfx", "*.keystore", ".npmrc",
]
# Red-Flag: Datei groesser als diese Grenze (Binaries, DB-Dumps).
RED_FLAG_GROESSE = 1024 * 1024
# Red-Flag: dieser Pfad darf nicht neu getrackt werden (gehoert in .gitignore).
RED_FLAG_NEU_GETRACKT = [".claude/settings.local.json"]

# Inhaltsmuster: nur hochpraezise Praefix-Muster mit Mindestlaenge, geprueft auf
# hinzugefuegte Zeilen. Name -> Regex. Der Treffer-Wert wird nie ausgegeben.
# Spiegel: INHALT_MUSTER in dtb-impl-review/zweit-pruefer.py - gleich halten (der Selbsttest vergleicht).
INHALT_MUSTER = {
    "privater Schluessel": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "Anthropic-Schluessel": r"sk-ant-[A-Za-z0-9_\-]{20,}",
    "OpenAI-Schluessel": r"(?<![A-Za-z0-9])sk-(?:(?:proj|svcacct|admin)-[A-Za-z0-9_\-]{40,}|[A-Za-z0-9]{32,})",
    # AIza… = alte, AQ.… = neue Schluesselform (seit 2026)
    "Google-Schluessel": r"(?<![A-Za-z0-9])(?:AIza[A-Za-z0-9_\-]{35}|AQ\.Ab[A-Za-z0-9_\-]{30,})",
    # ghs_ seit 2026 rund 520 Zeichen lang, mit Punkten, Binde- und Unterstrichen
    "GitHub-Token": r"gh(?:[opru]_[A-Za-z0-9]{36}|s_[A-Za-z0-9._\-]{36,})",
    "GitHub-PAT": r"github_pat_[A-Za-z0-9_]{22,}",
    "AWS-Zugangsschluessel": r"AKIA[0-9A-Z]{16}",
    "Slack-Token": r"xox[bp]-[A-Za-z0-9\-]{10,}",
    # schema://nutzer:passwort@host - ohne Platzhalter, Passwort = Nutzer, lokale und Beispiel-Hosts
    "Zugangsdaten in URL": (
        r"[A-Za-z][A-Za-z0-9+.\-]{0,19}://([^\s/:@\"'`<>?#]*):"
        r"(?!\1@|[${<*\[]|\.{3}|%(?![0-9A-Fa-f]{2})|[A-Z_]+@"
        r"|(?i:(?:(?:your|my|dein|mein)[_\-]?)?"
        r"(?:pass|password|passwort|passwd|pwd?|kennwort|secret|token|geheim|key|api[_\-]?key|x+)@))"
        r"[^\s/@\"'`<>?#]{4,}@"
        r"(?!(?i:localhost|127(?:\.\d+){3}|0\.0\.0\.0|\[::1\]"
        r"|(?:[a-z0-9\-]+\.)*(?:example(?:\.(?:com|org|net))?|invalid|test))(?![A-Za-z0-9.\-]))"
        r"[A-Za-z0-9\[]\S*"),
}

GH_TIMEOUT_S = 15
PUSH_TIMEOUT_S = 120
FETCH_TIMEOUT_S = 60
# pr: Warten auf die Uebernahme, Abstand der Abfragen und Grenze fuer den ganzen Lauf bis zum
# Ende des Wartens - danach bleibt Zeit zum Nachziehen, bevor die Bash-Zeitgrenze (600 s) greift
WARTE_S = 300
TAKT_S = 10
GESAMT_S = 480

# Ergebnisse, die eine Pflicht-Pruefung rot machen (CheckRun.conclusion bzw. StatusContext.state);
# alles andere ausser Erfolg gilt als noch offen
ROT = {"FAILURE", "ERROR", "TIMED_OUT", "CANCELLED", "ACTION_REQUIRED", "STARTUP_FAILURE"}
# Noch ohne Ergebnis: laufende Pruefung (leer) bzw. offener Commit-Status.
OFFEN = ("", "PENDING", "EXPECTED")

PR_TEXT = ("Angelegt von `git-pruefung.py pr` aus dem DTB-Workflow-Kit. GitHub übernimmt diesen "
           "Pull Request von selbst, sobald die Pflicht-Prüfung grün ist.")


# ---------------------------------------------------------------------------
# Ausgabe
# ---------------------------------------------------------------------------

class Stopp(Exception):
    def __init__(self, code, grund, details=None):
        super().__init__(grund)
        self.code = code
        self.grund = grund
        self.details = details or []


def melde(code, grund, details=None):
    for zeile in details or []:
        sys.stderr.write(zeile + "\n")
    sys.stdout.write(f"CODE {code} {grund}\n")
    sys.stdout.flush()
    sys.stderr.flush()
    return code


class Parser(argparse.ArgumentParser):
    def error(self, message):
        melde(2, "Aufruffehler", [message])
        sys.exit(2)


# ---------------------------------------------------------------------------
# Hilfen
# ---------------------------------------------------------------------------

def pfad_aufloesen(p):
    """`~` und MSYS-Form `/c/...` in einen Pfad wandeln, den Windows-Python oeffnet."""
    p = os.path.expanduser(p)
    if os.name == "nt":
        m = re.match(r"^/([a-zA-Z])(/.*)?$", p)
        if m:
            p = f"{m.group(1).upper()}:{m.group(2) or '/'}"
    return os.path.abspath(p)


def finde_programm(name):
    """Absoluter Pfad eines Programms aus PATH. Nur absolute PATH-Eintraege zaehlen, nie das
    aktuelle Verzeichnis: ein `git.exe`/`gh.cmd` im Projekt koennte sonst die Pruefung ersetzen
    (Windows-CreateProcess und shutil.which unter Windows suchen dort zuerst)."""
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


GIT = [None]


def git_env():
    env = dict(os.environ)
    env["LC_ALL"] = "C"
    env["LANG"] = "C"
    env["LANGUAGE"] = "C"
    env["GIT_TERMINAL_PROMPT"] = "0"
    # kein GUI-Dialog des Git Credential Manager: unter Windows haelt er die Pipes offen,
    # der Timeout greift dann nicht und der Checkpoint haengt
    env["GCM_INTERACTIVE"] = "never"
    return env


def git(root, *args, timeout=None, roh=False, env_extra=None):
    """roh=True: stdout als Bytes, ohne Zeilenende-Uebersetzung - der Textmodus machte aus
    einem einzelnen \r einen Zeilenumbruch und teilte so eine hinzugefuegte Zeile."""
    if GIT[0] is None:
        GIT[0] = finde_programm("git")
        if GIT[0] is None:
            raise Stopp(2, "Aufruffehler", ["git nicht gefunden (PATH)"])
    text = {} if roh else {"encoding": "utf-8", "errors": "replace"}
    env = git_env()
    env.update(env_extra or {})
    return subprocess.run(
        [GIT[0], "-C", root, *args],
        capture_output=True, env=env, stdin=subprocess.DEVNULL, timeout=timeout,
        **text,
    )


def git_root(root):
    r = git(root, "rev-parse", "--show-toplevel")
    if r.returncode != 0:
        raise Stopp(2, "Aufruffehler", [f"kein Git-Repo: {root}"])
    return pfad_aufloesen(r.stdout.strip())


def git_pfad(root, name):
    r = git(root, "rev-parse", "--git-path", name)
    p = r.stdout.strip()
    return p if os.path.isabs(p) else os.path.join(root, p)


def sonderzustaende(root):
    for name, art in (("MERGE_HEAD", "Merge"), ("rebase-merge", "Rebase"),
                      ("rebase-apply", "Rebase"), ("CHERRY_PICK_HEAD", "Cherry-Pick"),
                      ("REVERT_HEAD", "Revert"), ("sequencer", "Cherry-Pick/Revert")):
        if os.path.exists(git_pfad(root, name)):
            raise Stopp(11, f"{art} laeuft")
    if git(root, "symbolic-ref", "-q", "HEAD").returncode != 0:
        raise Stopp(12, "detached HEAD")


def hat_head(root):
    return git(root, "rev-parse", "--verify", "-q", "HEAD").returncode == 0


def geaenderte_pfade(root, pfade, mit_quelle=False):
    """Liste (status, pfad) aus `git status --porcelain -z`, eingeschraenkt auf pfade.
    mit_quelle (nur `pfade`): auch der alte Name einer Umbenennung. commit-check prueft ihn
    bewusst nicht - er bringt nichts in die Historie und loeste sonst Red-Flags aus."""
    args = ["status", "--porcelain=v1", "-z", "--untracked-files=all"]
    if pfade:
        args += ["--", *pfade]
    r = git(root, *args)
    if r.returncode != 0:
        raise Stopp(2, "Aufruffehler", [r.stderr.strip()])
    teile = r.stdout.split("\0")
    ergebnis = []
    i = 0
    while i < len(teile):
        eintrag = teile[i]
        i += 1
        if len(eintrag) < 4:
            continue
        status, pfad = eintrag[:2], eintrag[3:]
        ergebnis.append((status, pfad))
        if "R" in status or "C" in status:
            if mit_quelle and "R" in status and i < len(teile):
                ergebnis.append((status, teile[i]))
            i += 1  # Quellpfad: eigener Eintrag ohne Status
    return ergebnis


def pfadangabe(root, p):
    """--pfad relativ zum Root oder absolut -> Pfad relativ zum Root (Forward-Slashes)."""
    if os.path.isabs(p) or p.startswith("~") or re.match(r"^/[a-zA-Z]/", p):
        p = os.path.relpath(pfad_aufloesen(p), root)
    return p.replace("\\", "/")


# ---------------------------------------------------------------------------
# commit-check
# ---------------------------------------------------------------------------

def red_flags(root, eintraege):
    treffer = []
    for status, pfad in eintraege:
        if "D" in status and not os.path.lexists(os.path.join(root, pfad)):
            continue  # Loeschung bringt nichts in die Historie
        name = pfad.rsplit("/", 1)[-1].lower()
        if any(fnmatch.fnmatchcase(name, m.lower()) for m in RED_FLAG_NAMEN):
            treffer.append(f"{pfad}: Dateiname (Red-Flag-Muster)")
            continue
        voll = os.path.join(root, pfad)
        if os.path.isfile(voll) and os.path.getsize(voll) > RED_FLAG_GROESSE:
            treffer.append(f"{pfad}: Datei groesser als 1 MB")
            continue
        # neu im Baum: untracked, hinzugefuegt, oder per Umbenennen/Kopieren entstanden
        neu_getrackt = status == "??" or status[0] in "ARC"
        if neu_getrackt and any(pfad == m or pfad.endswith("/" + m) for m in RED_FLAG_NEU_GETRACKT):
            treffer.append(f"{pfad}: neu getrackt (gehoert in .gitignore)")
    return treffer


class NichtLesbar(Exception):
    pass


def hinzugefuegte_zeilen(root, status, pfad, mit_head):
    """(Zeilennummer, Text) aller Zeilen, die der Commit neu in die Historie bringt.
    Binaerinhalt und UTF-16 werden mitgeprueft (die Muster sind ASCII; NUL-Bytes entfernt
    inhalts_treffer vor dem Abgleich), nie uebersprungen; eine
    unlesbare Datei ist ein Treffer, kein Durchlass."""
    voll = os.path.join(root, pfad)
    if status == "??" or not mit_head or status.startswith("A"):
        try:
            with open(voll, "rb") as f:
                daten = f.read()
        except OSError as e:
            raise NichtLesbar(str(e))
        text = daten.decode("utf-8", errors="replace")
        return list(enumerate(text.split("\n"), start=1))
    # --no-textconv: gepruft werden die Bytes, die committet werden, nicht eine Umwandlung
    r = git(root, "diff", "--no-color", "--no-ext-diff", "--no-textconv", "--text", "-U0",
            "HEAD", "--", pfad, roh=True)
    if r.returncode != 0:  # ein git-Fehler ist kein "keine Zeilen" - fail-closed
        raise NichtLesbar(r.stderr.decode("utf-8", errors="replace").strip())
    zeilen = []
    neu = 0
    im_hunk = False
    # nur an \n teilen (git trennt Diff-Zeilen nur dort) - splitlines() teilte auch an \r,
    # \v, \f, \u2028 usw. und liess den Rest einer hinzugefuegten Zeile ungeprueft
    for zeile in r.stdout.decode("utf-8", errors="replace").split("\n"):
        m = re.match(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@", zeile)
        if m:
            neu = int(m.group(1))
            im_hunk = True
            continue
        if not im_hunk:
            continue  # Kopf (diff/index/---/+++) - nur vor dem ersten Hunk; danach ist
            # eine Zeile `+++…` eine hinzugefuegte Zeile, die mit `++` beginnt
        if zeile.startswith("+"):
            zeilen.append((neu, zeile[1:]))
            neu += 1
    return zeilen


def inhalts_treffer(root, eintraege):
    mit_head = hat_head(root)
    muster = {name: re.compile(rx) for name, rx in INHALT_MUSTER.items()}
    treffer = []
    for status, pfad in eintraege:
        if "D" in status and not os.path.lexists(os.path.join(root, pfad)):
            continue
        try:
            zeilen = hinzugefuegte_zeilen(root, status, pfad, mit_head)
        except NichtLesbar:
            treffer.append(f"{pfad}: nicht lesbar - Inhalt nicht pruefbar")
            continue
        for nr, text in zeilen:
            text = text.replace("\x00", "")  # UTF-16 (PowerShell 5.1 `>`/Out-File): NUL zwischen den Zeichen
            for name, rx in muster.items():
                if rx.search(text):
                    treffer.append(f"{pfad}:{nr}: {name}")
    return treffer


def commit_check(args):
    root = git_root(pfad_aufloesen(args.root))
    sonderzustaende(root)
    pfade = [pfadangabe(root, p) for p in (args.pfad or [])]
    eintraege = geaenderte_pfade(root, pfade)
    rf = red_flags(root, eintraege)
    it = inhalts_treffer(root, eintraege)  # immer - auch Red-Flag-Pfade (z.B. .env) auf Schluessel pruefen
    if it:
        raise Stopp(13, "Inhalts-Treffer (Schluesselmuster)", it + rf)
    if rf:
        raise Stopp(10, "Red-Flag", rf)
    return melde(0, f"ok ({len(eintraege)} Pfade geprueft)")


# ---------------------------------------------------------------------------
# pfade
# ---------------------------------------------------------------------------

# Schreibziele des Checkpoints (Frontmatter `produces` in dtb:workflow-checkpoint), relativ zum
# Projekt-Ordner; `/` am Ende = der ganze Ordner. Bewusst nicht dabei: project-dashboard.html
# (ignoriert, lokal), die Uebergabe-Notiz (Git-Verwaltungsordner) und Skill-Dateien; spec.md und
# task.md stuft der Checkpoint selbst ein.
EIGENE_PFADE = (
    "{changelog}/",
    "{workflows}/WORKFLOW_STATUS.md", "{workflows}/BACKLOG.md", "{workflows}/INBOX.md",
    "{workflows}/INBOX-BEFUNDE.md",
    "{rules}/lessons.md",
    "dtb-project/project-strategy/ROADMAP.md",
)
STANDARD_ORDNER = {"changelog": "dtb-project/project-changelog",
                   "workflows": "dtb-project/project-workflows",
                   "rules": "dtb-project/project-rules"}


def projekt_ordner(projekt, name, wert):
    """--changelog/--workflows/--rules -> Pfad relativ zum Projekt. Alles, was den Projekt-Ordner
    selbst oder etwas ausserhalb meint, ist ein Aufruffehler: Es machte Fremdes zu Eigenem."""
    def ablehnen(grund):
        raise Stopp(2, "Aufruffehler", [f"--{name} {grund}: '{wert}'"])
    roh = wert.strip()
    if not roh:
        ablehnen("ist leer")
    if ".." in re.split(r"[\\/]", roh):
        ablehnen("enthaelt ..")
    if os.path.isabs(roh) or roh.startswith("~") or re.match(r"^(/|[A-Za-z]:)", roh):
        try:
            roh = os.path.relpath(pfad_aufloesen(roh), projekt)
        except ValueError:  # anderes Laufwerk
            ablehnen("liegt ausserhalb des Projekts")
        if roh.split(os.sep)[0] == "..":
            ablehnen("liegt ausserhalb des Projekts")
    teile = [t for t in re.split(r"[\\/]", roh) if t not in ("", ".")]
    if not teile:
        ablehnen("ist der Projekt-Ordner selbst")
    return "/".join(teile)


def vergleichsform(pfad):
    """Absoluter Pfad mit `/`, unter Windows ohne Gross-/Kleinschreibung."""
    return os.path.normcase(os.path.normpath(pfad)).replace("\\", "/")


def liegt_in(pfad, ordner):
    return pfad == ordner or pfad.startswith(ordner.rstrip("/") + "/")


def maskiert(pfad):
    """Pfad mit sichtbar gemachten Steuerzeichen, oder None, wenn er keine hat. Ein Name, der kein
    UTF-8 ist, zaehlt dazu: git() hat seine Bytes ersetzt, er bezeichnet keine Datei mehr."""
    def stoert(z):
        return z == "\ufffd" or unicodedata.category(z) in ("Cc", "Zl", "Zp")
    if not any(stoert(z) for z in pfad):
        return None
    return "".join(z.encode("unicode_escape").decode("ascii") if stoert(z) else z for z in pfad)


def pfade(args):
    projekt = pfad_aufloesen(args.projekt)
    ordner = {name: projekt_ordner(projekt, name, standard if getattr(args, name) is None
                                   else getattr(args, name))
              for name, standard in STANDARD_ORDNER.items()}
    for name in ("workflows", "rules"):  # der Changelog-Ordner zaehlt ganz als eigen
        if liegt_in(vergleichsform(ordner[name]), vergleichsform(ordner["changelog"])):
            raise Stopp(2, "Aufruffehler", [f"--changelog enthaelt den Ordner von --{name}: '{ordner['changelog']}'"])
    eigener = git_root(projekt)
    vorsatz = git(projekt, "rev-parse", "--show-prefix").stdout.rstrip("\n")
    eigene = [vergleichsform(os.path.join(eigener, vorsatz + e.format(**ordner))) +
              ("/" if e.endswith("/") else "") for e in EIGENE_PFADE]

    roots, zeilen, alle = [eigener], [], {vergleichsform(eigener)}
    for angabe in args.root or []:
        genannt = pfad_aufloesen(angabe)
        try:
            root = git_root(genannt)
        except Stopp as s:
            # bleibt ein eigener Root: sein Ordner zaehlt auch dann nicht beim umgebenden Repo
            alle.add(vergleichsform(genannt))
            zeilen.append(f"ROOT-FEHLER\t{angabe}\t{'; '.join(s.details)}")
            continue
        if vergleichsform(root) not in alle:
            alle.add(vergleichsform(root))
            roots.append(root)

    zahl = {"EIGEN": 0, "FREMD": 0, "UNKLAR": 0}
    for root in roots:
        hier = vergleichsform(root)
        # nur Roots unterhalb: das umgebende Repo schliesst diesen hier nicht aus
        andere = [r for r in alle if r != hier and liegt_in(r, hier)]
        try:
            eintraege = geaenderte_pfade(root, [], mit_quelle=True)
        except Stopp as s:
            if root == eigener:
                raise
            zeilen.append(f"ROOT-FEHLER\t{root}\t{'; '.join(s.details)}")
            continue
        for pfad in dict.fromkeys(p for _, p in eintraege):
            voll = vergleichsform(os.path.join(root, pfad))
            if any(liegt_in(voll, r) for r in andere):
                continue
            name = maskiert(pfad)
            if name is not None:
                art = "UNKLAR"
            elif root == eigener and any(voll.startswith(e) if e.endswith("/") else voll == e
                                         for e in eigene):
                art = "EIGEN"
            else:
                art = "FREMD"
            zahl[art] += 1
            zeilen.append(f"{art}\t{root}\t{name or pfad}")
    # Eigenes zuerst, Fremdes zuletzt: Kuerzt ein Werkzeug die lange Ausgabe, bleibt der eigene
    # Commit trotzdem moeglich
    zeilen.sort(key=lambda z: ("EIGEN", "ROOT-FEHLER", "UNKLAR", "FREMD").index(z.split("\t", 1)[0]))
    return melde(0, f"eigen={zahl['EIGEN']} fremd={zahl['FREMD']} unklar={zahl['UNKLAR']}", zeilen)


# ---------------------------------------------------------------------------
# push
# ---------------------------------------------------------------------------

def github_repo(url):
    url = url.strip()
    for rx in (r"^https?://(?:[^@/]+@)?github\.com/([^/]+)/([^/]+?)(?:\.git)?/?$",
               r"^(?:ssh://)?git@github\.com[:/]([^/]+)/([^/]+?)(?:\.git)?/?$"):
        m = re.match(rx, url)
        if m:
            return f"{m.group(1)}/{m.group(2)}"
    return None


def lokaler_pfad(url):
    """Push-Ziel ist ein Pfad auf dieser Maschine (keine Veroeffentlichung). Netzwerkpfade
    (UNC `\\\\host`, `//host`) und jede Form mit Host zaehlen nicht dazu."""
    if url.startswith(("\\\\", "//")):
        return False
    if url.startswith("file:///"):
        rest = url[len("file:///"):]
        return not rest.startswith(("/", "\\"))  # file:////host/share ist ein Netzpfad
    if re.match(r"^[A-Za-z]:[\\/]", url) or url.startswith(("/", "./", "../")):
        return True
    return False


def push_urls(root, remote):
    """Tatsaechliche Push-URLs des Remotes (insteadOf/pushInsteadOf angewandt) und die
    eingetragenen Rohwerte (pushurl, sonst url). Mehr als eine tatsaechliche URL -> Code 24."""
    r = git(root, "remote", "get-url", "--push", "--all", remote)
    eff = [z.strip() for z in r.stdout.splitlines() if z.strip()] if r.returncode == 0 else []
    if len(eff) > 1:
        raise Stopp(24, "Sichtbarkeit nicht ermittelbar (mehrere Push-URLs)",
                    [f"{len(eff)} Push-URLs fuer origin"])
    def werte(schluessel):  # zeilenweise: lokale Pfade duerfen Leerzeichen enthalten
        out = git(root, "config", "--get-all", schluessel).stdout
        return [z.strip() for z in out.splitlines() if z.strip()]
    roh = werte(f"remote.{remote}.pushurl") or werte(f"remote.{remote}.url")
    return eff, roh


def ziel_kennung(url):
    """(Host, Pfad) eines Push-Ziels, Schreibweise egal: https://github.com/a/b.git und
    git@github.com:a/b bezeichnen dasselbe Repo. Lokale Pfade -> ("lokal", Pfad)."""
    url = url.strip()
    repo = github_repo(url)
    if repo:
        return ("github.com", repo.lower())
    if lokaler_pfad(url):
        pfad = url[len("file://"):] if url.startswith("file://") else url
        if re.match(r"^/[A-Za-z]:", pfad):  # file:///C:/… -> C:/…
            pfad = pfad[1:]
        return ("lokal", os.path.normcase(os.path.abspath(pfad)))
    m = re.match(r"^[a-z][a-z0-9+.-]*://(?:[^@/]+@)?([^/:]+)(?::\d+)?(?:/(.*))?$", url, re.I) \
        or (None if "://" in url else re.match(r"^(?:[^@/]+@)?([^/:]+):(.*)$", url))
    if m:
        pfad = re.sub(r"(\.git)?/*$", "", m.group(2) or "").strip("/")
        kennung = (m.group(1).lower(), pfad.lower())
        if not any("@" in teil for teil in kennung):
            return kennung
    return ("?", url)  # nur zum Vergleich - angezeigt wird es ueber anzeige()


def anzeige(kennung):
    """Kennung fuer stderr: nie Zugangsdaten (user:token@) - eine nicht lesbare URL wird
    geschwaerzt statt ausgegeben."""
    host, pfad = kennung
    if host == "?" or "@" in host or "@" in pfad:
        return "<nicht lesbar>"
    return f"{host}/{pfad}"


def umleitung(root, remote, bestaetigt_ziel=None):
    """Mit --ohne-sichtbarkeit: nur noch die verdeckte Umleitung (anderer Host oder anderes
    Repo als eingetragen) und mehrere Push-URLs stoppen; https<->ssh auf dasselbe Repo und
    ein normales Ziel ohne GitHub (z.B. GitLab) laufen durch. Die Umleitung ist mit
    --bestaetigt 24 --bestaetigt-ziel {host/pfad} bestaetigbar (z.B. ein eigener
    insteadOf-Kurzalias) - der Stopp nennt dafuer beide Ziele als Host/Pfad (nie Zugangsdaten).
    Die Bestaetigung gilt nur fuer genau das gezeigte Ziel: weicht das tatsaechliche Ziel beim
    zweiten Aufruf ab, bleibt es Code 24. Ein nicht lesbares Ziel und mehrere Push-URLs sind
    nicht bestaetigbar."""
    eff, roh = push_urls(root, remote)
    soll = {ziel_kennung(u) for u in roh}
    ist = [ziel_kennung(u) for u in eff]
    umgeleitet = [k for k in ist if k not in soll]
    if not umgeleitet:
        return
    if bestaetigt_ziel is None:
        raise Stopp(24, "Sichtbarkeit nicht ermittelbar (Push-URL umgeleitet)",
                    [f"eingetragen: {anzeige(k)}" for k in sorted(soll)]
                    + [f"tatsaechlich: {anzeige(k)}" for k in ist])
    falsch = [k for k in umgeleitet
              if anzeige(k) == "<nicht lesbar>" or anzeige(k) != bestaetigt_ziel.strip()]
    if falsch:
        gezeigt = "<nicht lesbar>" if "@" in bestaetigt_ziel else bestaetigt_ziel.strip()
        raise Stopp(24, "Push-URL umgeleitet, bestaetigtes Ziel stimmt nicht",
                    [f"bestaetigt: {gezeigt}"] + [f"tatsaechlich: {anzeige(k)}" for k in falsch])


class GhFehler(Exception):
    def __init__(self, grund, details=None):
        super().__init__(grund)
        self.grund = grund
        self.details = details or []


def gh(*args):
    """stdout eines gh-Aufrufs; jeder Fehlschlag wird zu GhFehler mit Kurzgrund."""
    programm = finde_programm("gh")
    if not programm:
        raise GhFehler("gh fehlt")
    env = dict(os.environ)
    env["GH_PROMPT_DISABLED"] = "1"
    for k in ("GH_HOST", "GH_REPO"):
        env.pop(k, None)  # Host steht explizit im Argument
    try:
        g = subprocess.run(
            [programm, *args], capture_output=True, encoding="utf-8", errors="replace",
            env=env, stdin=subprocess.DEVNULL, timeout=GH_TIMEOUT_S,
        )
    except subprocess.TimeoutExpired:
        raise GhFehler(f"gh Timeout {GH_TIMEOUT_S} s")
    except OSError as e:
        raise GhFehler("gh nicht startbar", [str(e)])
    if g.returncode != 0:
        erste = (g.stderr.strip().splitlines() or [""])[0]
        raise GhFehler(f"gh Exit {g.returncode}", [erste])
    return g.stdout


def sichtbarkeit(root, remote):
    """Geprueft wird nur die tatsaechliche Push-URL (`get-url --push`, insteadOf und
    pushInsteadOf angewandt) - nie die konfigurierte: deren Urteil darf ein anderes Ziel
    nicht erben. GitHub -> Sichtbarkeit per gh; lokaler Pfad -> keine Veroeffentlichung;
    alles andere -> nicht ermittelbar."""
    eff, _ = push_urls(root, remote)
    url = eff[0] if eff else ""
    repo = github_repo(url)
    if not repo:
        if url and lokaler_pfad(url):
            return
        raise Stopp(24, "Sichtbarkeit nicht ermittelbar (kein GitHub- oder lokales Ziel)")
    try:
        antwort = gh("repo", "view", f"github.com/{repo}", "--json", "visibility")
    except GhFehler as f:
        raise Stopp(24, f"Sichtbarkeit nicht ermittelbar ({f.grund})", f.details)
    try:
        wert = str(json.loads(antwort).get("visibility", "")).upper()
    except (ValueError, AttributeError):
        wert = ""
    if wert == "PUBLIC":
        raise Stopp(23, f"oeffentliches Repo ({repo})")
    if wert not in ("PRIVATE", "INTERNAL"):
        raise Stopp(24, "Sichtbarkeit nicht ermittelbar (unbekannte Antwort)")


def push_remote(root, branch):
    """Das Remote, an das `git push` diesen Branch schickt (pushRemote, pushDefault, remote)."""
    for schluessel in (f"branch.{branch}.pushRemote", "remote.pushDefault",
                       f"branch.{branch}.remote"):
        wert = git(root, "config", "--get", schluessel).stdout.strip()
        if wert:
            return wert
    return "origin"


def remotes_pruefen(root, bestaetigt):
    remotes = [z for z in git(root, "remote").stdout.split() if z]
    if remotes != ["origin"] and 21 not in bestaetigt:
        raise Stopp(21, "fremdes Remote", [f"Remotes: {', '.join(remotes) or '(keins)'}"])


def ziel_pruefen(root, remote, args):
    """Live-Deploy, dann Sichtbarkeit bzw. (--ohne-sichtbarkeit) nur die verdeckte Umleitung."""
    if args.deploy_on_push and 25 not in set(args.bestaetigt or []):
        raise Stopp(25, "Live-Deploy (deploy_on_push)")
    if args.ohne_sichtbarkeit:
        umleitung(root, remote, args.bestaetigt_ziel)
    else:
        sichtbarkeit(root, remote)


def bestaetigung_pruefen(args):
    bestaetigt = set(args.bestaetigt or [])
    if (24 in bestaetigt) != (args.bestaetigt_ziel is not None):
        raise Stopp(2, "Aufruffehler", ["--bestaetigt 24 und --bestaetigt-ziel nur zusammen"])
    return bestaetigt


def ssh_env(root):
    """Kein Passphrasen-Prompt von ssh - ausser der Nutzer hat ssh selbst konfiguriert."""
    if (os.environ.get("GIT_SSH_COMMAND") or os.environ.get("GIT_SSH")
            or git(root, "config", "--get", "core.sshCommand").stdout.strip()):
        return {}
    return {"GIT_SSH_COMMAND": "ssh -o BatchMode=yes"}


def hochladen(root, remote, quelle, ziel_branch, upstream_setzen=False):
    """`git push` mit explizitem Refspec: genau der gepruefte Stand geht zum geprueften Ziel -
    unabhaengig von push.default (bei `matching` schickte ein nacktes `git push` alle Branches
    mit). Nie --force. Eine Ablehnung wird klassifiziert (22 oder 26)."""
    try:
        p = git(root, "push", *(["-u"] if upstream_setzen else []), remote,
                f"{quelle}:refs/heads/{ziel_branch}", timeout=PUSH_TIMEOUT_S,
                env_extra=ssh_env(root))
    except subprocess.TimeoutExpired:
        raise Stopp(26, f"Push abgelehnt (Timeout {PUSH_TIMEOUT_S} s)")
    if p.returncode != 0:
        aus = p.stderr
        erste = [z for z in aus.splitlines() if z.strip()][:3]
        if "non-fast-forward" in aus or "fetch first" in aus:
            raise Stopp(22, "non-fast-forward", erste)
        raise Stopp(26, "Push abgelehnt", erste)


def push(args):
    root = git_root(pfad_aufloesen(args.root))
    bestaetigt = bestaetigung_pruefen(args)
    sonderzustaende(root)
    remotes_pruefen(root, bestaetigt)
    branch = git(root, "branch", "--show-current").stdout.strip()
    up = git(root, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
    remote = push_remote(root, branch)
    upstream_setzen = up.returncode != 0 or not up.stdout.strip()
    if upstream_setzen:
        if 20 not in bestaetigt:
            raise Stopp(20, "kein Tracking-Branch", [f"Branch: {branch}"])
        ziel_name = f"{remote}/{branch}"  # bestaetigt: Upstream gleichen Namens anlegen (-u)
    else:
        ziel = git(root, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{push}")
        ziel_name = ziel.stdout.strip() if ziel.returncode == 0 else up.stdout.strip()
        if not ziel_name.startswith(remote + "/"):
            raise Stopp(26, "Push abgelehnt (Push-Ziel nicht ermittelbar)", [f"Ziel: {ziel_name}"])
    if remote != "origin" and 21 not in bestaetigt:
        raise Stopp(21, "fremdes Remote", [f"Push-Ziel: {ziel_name}"])
    # "nichts zu pushen" vor Deploy und Sichtbarkeit: ohne neuen Commit ist keiner der beiden
    # Stopps ein Befund, und der gh-Aufruf entfaellt. Ein neuer Remote-Branch ist immer ein
    # Push (er legt den Branch an), auch ohne eigenen Commit.
    alt = git(root, "rev-parse", "--short", "--verify", "--quiet", ziel_name).stdout.strip()
    if alt:
        a = git(root, "rev-list", "--count", f"{ziel_name}..HEAD")
        if a.returncode != 0:
            a = git(root, "rev-list", "--count", "@{u}..HEAD")
        n = a.stdout.strip()
        if n in ("", "0"):
            raise Stopp(30, "nichts zu pushen")
    else:
        n = git(root, "rev-list", "--count", "HEAD", "--not", f"--remotes={remote}").stdout.strip() or "?"
    ziel_pruefen(root, remote, args)
    kopf = ziel_name[len(remote) + 1:]
    if args.pull_request:
        nicht_vorgemerkt(root, remote, kopf)
    hochladen(root, remote, "HEAD", kopf, upstream_setzen)
    sha = git(root, "rev-parse", "--short", "HEAD").stdout.strip()
    # Bereich statt nur HEAD: mitgeschickt werden alle lokal vorausliegenden Commits
    anzahl = f"{n} Commit" + ("" if n == "1" else "s")
    bereich = f"{alt}..{sha} ({anzahl})" if alt else f"{sha} ({anzahl}, neuer Branch)"
    return melde(0, f"{bereich} → {ziel_name}")


# ---------------------------------------------------------------------------
# pr
# ---------------------------------------------------------------------------

def gh_json(*args):
    aus = gh(*args)
    try:
        return json.loads(aus)
    except ValueError:
        raise GhFehler("Antwort nicht lesbar")


def pr_repo(root, remote):
    """Das GitHub-Repo, in dem der Pull Request entsteht: das tatsaechliche Push-Ziel. Ist es
    kein GitHub-Repo, zaehlt das eingetragene - so weit kommt nur eine Umleitung, die der
    Mensch mit --bestaetigt 24 fuer genau dieses Ziel bestaetigt hat (umleitung())."""
    eff, roh = push_urls(root, remote)
    for url in eff + roh:
        repo = github_repo(url)
        if repo:
            return repo
    raise Stopp(44, "Voraussetzung fehlt (Ziel ist kein GitHub-Repo)")


def repo_angaben(repo):
    info = gh_json("api", "--hostname", "github.com", f"repos/{repo}")
    if not info.get("default_branch"):
        raise GhFehler("Antwort ohne default_branch")
    return info


def voraussetzungen(repo):
    """(Standard-Branch, Namen der Pflicht-Pruefungen). Fail-closed: ohne Pflicht-Pruefung
    uebernaehme `gh pr merge --auto` sofort und ungeprueft."""
    info = repo_angaben(repo)
    standard = info["default_branch"]
    if info.get("allow_auto_merge") is not True:
        raise Stopp(44, "Voraussetzung fehlt (Auto-Merge ist aus)", [f"Repo: {repo}"])
    if info.get("allow_merge_commit") is not True:
        raise Stopp(44, "Voraussetzung fehlt (Merge-Commits sind aus)", [f"Repo: {repo}"])
    regeln = gh_json("api", "--hostname", "github.com",
                     f"repos/{repo}/rules/branches/{urllib.parse.quote(standard, safe='')}")
    pflicht = {c.get("context") for r in regeln if r.get("type") == "required_status_checks"
               for c in (r.get("parameters") or {}).get("required_status_checks") or []}
    pflicht.discard(None)
    if not pflicht:
        raise Stopp(44, f"Voraussetzung fehlt (keine Pflicht-Pruefung fuer {standard})",
                    [f"Repo: {repo}"])
    return standard, pflicht


def abrufen(root, remote):
    """`git fetch --prune`; None bei Erfolg, sonst die ersten Meldezeilen."""
    try:
        f = git(root, "fetch", "--prune", "--quiet", remote, timeout=FETCH_TIMEOUT_S,
                env_extra=ssh_env(root))
    except subprocess.TimeoutExpired:
        return [f"git fetch: Timeout {FETCH_TIMEOUT_S} s"]
    if f.returncode != 0:
        return [z for z in f.stderr.splitlines() if z.strip()][:3] or ["git fetch gescheitert"]
    return None


def enthalten(root, vorfahr, ref):
    return git(root, "merge-base", "--is-ancestor", vorfahr, ref).returncode == 0


def commits(root, *args):
    """Commit-Liste. Ein gescheiterter Aufruf ist nie "keine Commits" - daran haengt der
    Schutz vor ungewollt hochgeladenen Notizen (Code 47)."""
    r = git(root, "rev-list", *args)
    if r.returncode != 0:
        zeilen = [z for z in r.stderr.splitlines() if z.strip()]
        raise Stopp(2, "Aufruffehler", ["git rev-list: " + (zeilen[0] if zeilen else "gescheitert")])
    return r.stdout.split()


def abgenommen_pruefen(root, branch, sha, stand):
    """Ein Arbeits-Branch geht nur mit genau dem Commit hinein, den der Mensch abgenommen hat."""
    if not stand:
        raise Stopp(2, "Aufruffehler", [f"Arbeits-Branch {branch} verlangt --stand {{abgenommener Commit}}"])
    voll = ""
    if re.fullmatch(r"[0-9a-fA-F]{7,40}", stand):  # nie ein Branch-Name: der wandert mit
        voll = git(root, "rev-parse", "--verify", "-q", f"{stand}^{{commit}}").stdout.strip()
    if not voll:
        raise Stopp(2, "Aufruffehler", [f"--stand ist keine Kennung eines vorhandenen Commits: {stand}"])
    if voll == sha:
        return
    if not enthalten(root, voll, sha):
        raise Stopp(48, "Branch weicht vom abgenommenen Stand ab",
                    [f"{voll[:7]} ist nicht mehr Teil von {branch} ({sha[:7]})"])
    neu = commits(root, f"{voll}..{sha}")
    raise Stopp(48, f"{len(neu)} Commit(s) seit der Abnahme",
                [git(root, "log", "-1", "--format=%h %s", c).stdout.strip() for c in neu[:10]])


def einarbeiten(root, ref):
    """Merge von ref in den ausgecheckten Branch (Fast-Forward, wo moeglich). None bei Erfolg,
    sonst (Grund, Details) - der Arbeitsbaum steht danach wieder wie vorher. Abgebrochen wird
    nur der eigene Merge, nie einer, der schon lief."""
    kopf = git_pfad(root, "MERGE_HEAD")
    if os.path.exists(kopf):
        return "Merge laeuft", []
    m = git(root, "merge", "--ff", "--no-edit", "--no-autostash", ref)
    if m.returncode == 0:
        return None
    if not os.path.exists(kopf):
        return ("offene Aenderungen oder Merge abgelehnt",
                [z for z in m.stderr.splitlines() if z.strip()][:6])
    dateien = git(root, "diff", "--name-only", "--diff-filter=U").stdout.splitlines()
    details = [f"Konflikt: {d}" for d in dateien] or [z for z in m.stderr.splitlines() if z.strip()][:6]
    ab = git(root, "merge", "--abort")
    if ab.returncode != 0:
        return ("Merge laeuft noch, von Hand abbrechen: git merge --abort",
                details + [z for z in ab.stderr.splitlines() if z.strip()][:3])
    return ("Konflikt" if dateien else "Merge abgelehnt"), details


def nachziehen(root, remote, standard, link):
    """Lokalen Standard-Branch auf den uebernommenen Stand bringen. True, wenn es etwas zu holen
    gab; jeder Hinderungsgrund ist Code 45 - uebernommen ist dann schon."""
    def stopp(grund, details=()):
        raise Stopp(45, f"uebernommen, lokal nicht nachgezogen ({grund})", list(details) + link)
    ref = f"{remote}/{standard}"
    if enthalten(root, ref, f"refs/heads/{standard}"):
        return False
    if git(root, "branch", "--show-current").stdout.strip() != standard:
        stopp(f"{standard} ist nicht ausgecheckt")
    fehler = einarbeiten(root, ref)
    if fehler:
        stopp(*fehler)
    return True


PR_FELDER = ("number,url,state,isCrossRepository,baseRefName,headRefName,headRefOid,mergeable,"
             "autoMergeRequest,statusCheckRollup")


def pr_suchen(repo, kopf, standard, zustand):
    """Pull Requests aus dem eigenen Repo (kein Fork) von kopf nach standard."""
    treffer = gh_json("pr", "list", "-R", f"github.com/{repo}", "--head", kopf, "--base", standard,
                      "--state", zustand, "--limit", "100", "--json", PR_FELDER)
    return [p for p in treffer if p.get("isCrossRepository") is False
            and p.get("baseRefName") == standard and p.get("headRefName") == kopf]


def verweis(repo, nr, vorgemerkt=False):
    """Nummer und Link, bei einer Vormerkung dazu der Befehl, der sie zuruecknimmt."""
    zeilen = [f"Pull Request #{nr}: https://github.com/{repo}/pull/{nr}"]
    if vorgemerkt:
        zeilen.append(f"Vormerkung zuruecknehmen: gh pr merge {nr} --disable-auto -R {repo}")
    return zeilen


def nicht_vorgemerkt(root, remote, kopf):
    """Code 27, wenn ein offener Pull Request von kopf zur Uebernahme vorgemerkt ist (nach 40
    oder 42): GitHub uebernaehme den neuen Stand bei Gruen ohne weitere Abnahme."""
    try:
        repo = pr_repo(root, remote)
        offen = pr_suchen(repo, kopf, repo_angaben(repo)["default_branch"], "open")
    except GhFehler as f:
        raise Stopp(43, f"GitHub nicht erreichbar ({f.grund})", f.details)
    for p in offen:
        if p.get("autoMergeRequest"):
            nr = p["number"]
            raise Stopp(27, f"Branch ist zur Uebernahme vorgemerkt (Pull Request #{nr})",
                        verweis(repo, nr, True))


def pr_holen(root, repo, kopf, standard, remote, sha):
    """Nummer des offenen Pull Requests, sonst einen anlegen."""
    offen = pr_suchen(repo, kopf, standard, "open")
    if offen:
        return offen[0]["number"]
    titel = (git(root, "log", "-1", "--no-merges", "--format=%s", f"{remote}/{standard}..{sha}")
             .stdout.strip() or git(root, "log", "-1", "--format=%s", sha).stdout.strip())
    try:
        aus = gh("pr", "create", "-R", f"github.com/{repo}", "--base", standard, "--head", kopf,
                 "--title", titel[:200], "--body", PR_TEXT)
        m = re.search(r"/pull/(\d+)", aus)
        if m:
            return int(m.group(1))
        fehler = GhFehler("gh pr create: Antwort ohne Nummer")
    except GhFehler as f:
        fehler = f
    # inzwischen angelegt oder schon uebernommen (gleicher Stand)? Sonst gilt der Fehler.
    for p in pr_suchen(repo, kopf, standard, "all"):
        if p.get("state") == "OPEN" or (p.get("state") == "MERGED" and p.get("headRefOid") == sha):
            return p["number"]
    raise fehler


def rote_pruefungen(pr, pflicht):
    """Rote Ergebnisse der Pflicht-Pruefungen als (gueltig, ueberholt). Laeufe gleichen Namens stehen nebeneinander
    (gh-probe.md): je Workflow und Name zaehlt der zuletzt gestartete, bei gleicher Startzeit
    jeder rote; laeuft einer noch, ist das Ergebnis offen. Aeltere rote Laeufe sind ueberholt
    und werden nur genannt - ob GitHub ihretwegen sperrt, ist nicht belegt. Eine rote Pruefung ohne Pflicht
    haelt GitHub nicht auf und zaehlt hier nicht."""
    laeufe = {}
    for c in pr.get("statusCheckRollup") or []:
        name = c.get("name") or c.get("context")
        if name in pflicht:
            wert = (c.get("conclusion") or c.get("state") or "").upper()
            laeufe.setdefault((c.get("workflowName"), name), []).append((c.get("startedAt") or "", wert, c))
    rot, ueberholt = [], []
    for (_, name), gruppe in laeufe.items():
        offen = any(wert in OFFEN for _, wert, _ in gruppe)
        neueste = max(start for start, _, _ in gruppe)
        for start, wert, c in gruppe:
            if wert in ROT:
                zeile = f"{name} ({wert}) {c.get('detailsUrl') or c.get('targetUrl') or ''}".rstrip()
                if offen or start != neueste:
                    ueberholt.append(f"aelterer roter Lauf: {zeile}")
                else:
                    rot.append(f"rot: {zeile}")
    return rot, ueberholt


def auf_uebernahme_warten(repo, nr, sha, pflicht, ende, vorgemerkt):
    """Vormerken und warten, bis GitHub uebernommen hat. Einzelne gescheiterte Abfragen brechen
    das Warten nicht ab; bewertet wird nur, was zum gepushten Commit gehoert. vorgemerkt: Stand
    vor dem Hochladen. Vorgemerkt wird hoechstens einmal je Aufruf; ist die Vormerkung danach
    in zwei Abfragen nacheinander nicht da, hat sie jemand zurueckgenommen."""
    link = verweis(repo, nr)
    fehlt, ueberholt = 0, []
    while True:
        fehler = None
        try:
            pr = gh_json("pr", "view", str(nr), "-R", f"github.com/{repo}", "--json", PR_FELDER)
            if pr.get("state") == "MERGED":
                return
            if pr.get("state") == "CLOSED":
                raise Stopp(46, f"Pull Request #{nr} ohne Uebernahme geschlossen", link)
            if pr.get("headRefOid") == sha:  # sonst kennt GitHub den Push noch nicht
                if pr.get("mergeable") == "CONFLICTING":
                    raise Stopp(41, f"Konflikt in Pull Request #{nr}", verweis(repo, nr, vorgemerkt))
                if pr.get("autoMergeRequest"):
                    vorgemerkt, fehlt = True, 0
                elif vorgemerkt:
                    fehlt += 1
                    if fehlt == 2:
                        raise Stopp(46, f"Pull Request #{nr} ist nicht mehr vorgemerkt", link)
                else:
                    gh("pr", "merge", str(nr), "-R", f"github.com/{repo}", "--auto", "--merge",
                       "--match-head-commit", sha)
                    vorgemerkt = True
                rot, ueberholt = rote_pruefungen(pr, pflicht)
                if rot:
                    raise Stopp(40, f"Pruefung rot in Pull Request #{nr}", rot + verweis(repo, nr, True))
        except GhFehler as f:
            fehler = f
        if time.monotonic() + TAKT_S > ende:
            break
        time.sleep(TAKT_S)
    if vorgemerkt:
        raise Stopp(42, f"Pull Request #{nr} wartet noch, Uebernahme vorgemerkt",
                    ueberholt + verweis(repo, nr, True)
                    + ([f"letzte Abfrage gescheitert ({fehler.grund})"] if fehler else []))
    if fehler:
        raise Stopp(43, f"Uebernahme von Pull Request #{nr} nicht vorgemerkt ({fehler.grund})",
                    fehler.details + link)
    raise Stopp(43, f"GitHub zeigt den hochgeladenen Stand in Pull Request #{nr} noch nicht", link)


def pr(args):
    beginn = time.monotonic()
    root = git_root(pfad_aufloesen(args.root))
    bestaetigt = bestaetigung_pruefen(args)
    sonderzustaende(root)
    remotes_pruefen(root, bestaetigt)
    remote = "origin"
    ausgecheckt = git(root, "branch", "--show-current").stdout.strip()
    branch = args.branch or ausgecheckt
    if git(root, "rev-parse", "--verify", "-q", f"refs/heads/{branch}").returncode != 0:
        raise Stopp(2, "Aufruffehler", [f"kein lokaler Branch: {branch}"])
    ziel_pruefen(root, remote, args)
    try:
        repo = pr_repo(root, remote)
        standard, pflicht = voraussetzungen(repo)
    except GhFehler as f:
        raise Stopp(43, f"GitHub nicht erreichbar ({f.grund})", f.details)
    ref = f"{remote}/{standard}"
    fehler = abrufen(root, remote)
    if fehler:
        raise Stopp(43, "GitHub nicht erreichbar (git fetch)", fehler)
    if git(root, "rev-parse", "--verify", "-q", f"refs/remotes/{ref}").returncode != 0:
        raise Stopp(44, f"Voraussetzung fehlt ({ref} lokal nicht vorhanden)")
    quelle = f"refs/heads/{branch}"
    sha = git(root, "rev-parse", quelle).stdout.strip()
    if branch != standard:
        abgenommen_pruefen(root, branch, sha, args.stand)

    if enthalten(root, sha, ref):
        # Schon auf GitHub: frueher uebernommen (zweiter Aufruf) oder nie etwas Eigenes gehabt.
        # 0 gibt in dtb:worker den Abbau frei, deshalb zaehlt fuer einen Arbeits-Branch nur ein
        # uebernommener Pull Request mit genau diesem Stand - dass der Commit im
        # Standard-Branch steckt, gilt auch fuer einen leeren Branch.
        link = []
        if branch != standard:
            try:
                eigene = [p["number"] for p in pr_suchen(repo, branch, standard, "all")
                          if p.get("state") == "MERGED" and p.get("headRefOid") == sha]
            except GhFehler as f:
                raise Stopp(43, f"GitHub nicht erreichbar ({f.grund})", f.details)
            if not eigene:
                raise Stopp(30, "nichts zu pushen")
            link = verweis(repo, eigene[0])
        if not nachziehen(root, remote, standard, link) and branch == standard:
            raise Stopp(30, "nichts zu pushen")
        return melde(0, fertig(root, standard, f"{branch} bereits uebernommen"), link)

    kopf = f"upload/{standard}" if branch == standard else branch
    try:
        offen = pr_suchen(repo, kopf, standard, "open")
    except GhFehler as f:
        raise Stopp(43, f"GitHub nicht erreichbar ({f.grund})", f.details)
    vorgemerkt = bool(offen and offen[0].get("autoMergeRequest"))
    if offen and not vorgemerkt and 46 not in bestaetigt:
        # Zurueckgenommen oder nie zustande gekommen - das weiss nur der Mensch
        nr = offen[0]["number"]
        raise Stopp(46, f"Pull Request #{nr} ist offen, aber nicht vorgemerkt", verweis(repo, nr))
    if branch == standard:
        if ausgecheckt != standard:
            raise Stopp(2, "Aufruffehler", [f"{standard} ist nicht ausgecheckt"])
        if not enthalten(root, ref, quelle):
            hindernis = einarbeiten(root, ref)
            if hindernis:
                raise Stopp(41, f"{ref} nicht einzuarbeiten ({hindernis[0]})", hindernis[1]
                            + (verweis(repo, offen[0]["number"], True) if vorgemerkt else []))
            sha = git(root, "rev-parse", quelle).stdout.strip()
    else:
        eigen = set(commits(root, sha, "--not", ref))
        fremd = [c for c in commits(root, f"refs/heads/{standard}", "--not", ref) if c in eigen]
        if fremd:
            raise Stopp(47, f"{len(fremd)} Commit(s) aus {standard} noch nicht auf GitHub",
                        [git(root, "log", "-1", "--format=%h %s", c).stdout.strip()
                         for c in fremd[:10]])
    hochladen(root, remote, sha, kopf)
    try:
        nr = pr_holen(root, repo, kopf, standard, remote, sha)
    except GhFehler as f:
        if not offen:
            raise Stopp(43, f"hochgeladen, aber kein Pull Request angelegt ({f.grund})", f.details)
        nr = offen[0]["number"]
    if not offen or nr != offen[0]["number"]:
        vorgemerkt = False  # neuer Pull Request
    auf_uebernahme_warten(repo, nr, sha, pflicht,
                          min(time.monotonic() + WARTE_S, beginn + GESAMT_S), vorgemerkt)
    link = verweis(repo, nr)
    fehler = abrufen(root, remote)
    if fehler:
        raise Stopp(45, "uebernommen, lokal nicht nachgezogen (git fetch)", fehler + link)
    if not enthalten(root, sha, ref):
        raise Stopp(46, f"Pull Request #{nr} uebernahm nicht diesen Stand", link)
    nachziehen(root, remote, standard, link)
    return melde(0, fertig(root, standard, f"Pull Request #{nr} uebernommen"), link)


def fertig(root, standard, was):
    kurz = git(root, "rev-parse", "--short", f"refs/heads/{standard}").stdout.strip()
    return f"{was}, {standard} lokal auf {kurz}"


# ---------------------------------------------------------------------------

def schalter(p, codes):
    p.add_argument("--root", required=True)
    p.add_argument("--deploy-on-push", action="store_true")
    p.add_argument("--ohne-sichtbarkeit", action="store_true")
    p.add_argument("--bestaetigt", type=int, choices=codes, action="append")
    p.add_argument("--bestaetigt-ziel")


def main(argv=None):
    for strom in (sys.stdout, sys.stderr):
        strom.reconfigure(encoding="utf-8", newline="\n")
    parser = Parser(prog="git-pruefung.py")
    sub = parser.add_subparsers(dest="befehl", required=True, parser_class=Parser)
    cc = sub.add_parser("commit-check")
    cc.add_argument("--root", required=True)
    cc.add_argument("--pfad", action="append")
    pf = sub.add_parser("pfade")
    pf.add_argument("--projekt", required=True)
    pf.add_argument("--root", action="append")
    for name in STANDARD_ORDNER:
        pf.add_argument("--" + name)
    pu = sub.add_parser("push")
    schalter(pu, (20, 21, 24, 25))
    pu.add_argument("--pull-request", action="store_true")
    pr_ = sub.add_parser("pr")
    schalter(pr_, (21, 24, 25, 46))
    pr_.add_argument("--branch")
    pr_.add_argument("--stand")
    args = parser.parse_args(argv)
    try:
        return {"commit-check": commit_check, "pfade": pfade, "push": push, "pr": pr}[args.befehl](args)
    except Stopp as s:
        return melde(s.code, s.grund, s.details)
    except Exception as e:  # nie ohne CODE-Zeile enden (Vertrag mit allen vier Skills)
        return melde(2, "Aufruffehler", [f"{type(e).__name__}: {e}"])


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Mechanischer Lint fuer die Kit-Skills (skills/dtb-*/SKILL.md): Frontmatter und Kopplungen.

Prueft die eindeutigen Regeln aus skills/docs/frontmatter.md.
Einstufung wie dtb:project-health Check 8, ergaenzt um Praefix, Stage, Laenge,
Werkzeug-Pflicht und Gegenkante als FEHLER. Dazu die Kopplungen zwischen Skills:
ANCHORS (Textstellen, die ein Skill zur Laufzeit in einem anderen sucht) und BLOCKS
(wortgleiche Bloecke samt Guard-Vorlage in skills/docs/parallele-sessions.md). Geprueft werden Existenz und
Gleichheit, nicht ob der Text unter einem Anker inhaltlich noch zum Leser passt.
Teil-Dateien (weitere *.md neben SKILL.md, verwiesen als Markdown-Link [name.md](name.md))
zaehlen fuer die Bash-Pflicht und als Text des Lesers mit; Bloecke und $0-$9 nur in SKILL.md.
Dazu die Autoren-Anleitung selbst: Groesse des Einstiegs skills/CLAUDE.md, @-Einbindungen darin, Links zwischen Einstieg
und Seiten unter skills/docs/ (Ziel, Form), verwaiste Seiten und Seiten ohne Einstieg.

Aufruf:  python scripts/lint-skills.py [REPO-ROOT]
         (ohne -I: -I blendet die User-site-packages aus, PyYAML fehlt dann)
         --ohne-ausnahmen  nur fuer den Selbsttest: prueft ohne EDGE_EXCEPTIONS, ANCHORS und
                           BLOCKS (Fixture-Baeume kennen die Kit-Skills dieser Listen nicht)
Exit:    0 = kein FEHLER, 1 = mindestens ein FEHLER, 2 = Aufruf-/Umgebungsfehler
Ausgabe: je Befund eine Zeile "{FEHLER|WARNUNG} {skill}: {regel} — {detail}"
         (das Detail enthaelt selbst kein " — "), danach eine Schlusszeile mit Zaehlern.

Regel-Aenderungen in skills/docs/frontmatter.md ziehen dieses Skript im selben Zug mit.
"""

import sys

sys.dont_write_bytecode = True

import collections
import os
import re
import traceback

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except AttributeError:  # pragma: no cover - sehr alte Python-Versionen
    pass

try:
    import yaml
except ImportError:
    print(
        "lint-skills: PyYAML fehlt — installieren mit: pip install pyyaml "
        "(und ohne 'python -I' aufrufen)",
        file=sys.stderr,
    )
    sys.exit(2)


STAGES = (
    "idea", "capture", "planning", "implementation", "execution",
    "development", "session", "monitoring", "setup", "greenfield",
)
MAX_DESCRIPTION = 350
COUNTER_FIELD = {"next": "after", "after": "next"}

# Bewusst einseitige Pipeline-Kanten: (Quelle, Feld, Ziel, Grund).
# Jeder Eintrag braucht einen Grund; ein Eintrag, der keine einseitige Kante
# mehr deckt, wird als WARNUNG gemeldet und gehoert dann entfernt.
EDGE_EXCEPTIONS = (
    ("dtb:meeting-dump", "next", "dtb:workflow-next",
     "workflow-next ist eine jederzeit aufrufbare Lese-Sicht ohne Pipeline-Vorgaenger; "
     "die Kante heisst 'danach nachsehen', keine Station (entschieden 2026-11-26)"),
    ("dtb:open-question", "next", "dtb:workflow-next",
     "workflow-next ist eine jederzeit aufrufbare Lese-Sicht ohne Pipeline-Vorgaenger; "
     "die Kante heisst 'danach nachsehen', keine Station (entschieden 2026-11-26)"),
)

# Laufzeit-Kopplungen: (Leser, Ziel, Schaerfe, Anker, Grund). Der Leser sucht den Anker im
# Ziel-Skill, bevor er dessen Regeln per Referenz ausfuehrt (sein Struktur-Check).
# Anker im Klartext, ohne Backslash und ^. Schaerfe wie beim Leser (Ausnahme feature-fast: sucht
# ohne Zeilenanfang, sein Eintrag ist bewusst strenger):
#   zeile  = ganze Zeile, anfang = Zeilenanfang, text = irgendwo im Text
# Das Ziel ist die SKILL.md; "dtb:name/teil.md" nennt ausdruecklich eine Teil-Datei, dann gilt nur sie.
# Ein neuer Struktur-Check in einem Skill braucht hier je Anker einen Eintrag.
SHARPNESS = ("zeile", "anfang", "text")
ANCHORS = (
    ("dtb:feature-discover", "dtb:feature-plan", "anfang",
     "## Template fuer spec.md", "Schritt 9: Zielstruktur von spec.md"),
    ("dtb:feature-discover", "dtb:feature-plan", "anfang",
     "## Wichtig - Anweisungen fuer die Ausfuehrung", "Schritt 9: Ablauf des Durchlaufs"),
    ("dtb:feature-discover", "dtb:feature-plan", "anfang",
     "## Technical-Leak-Lint", "Schritt 9: Pruefung vor dem Speichern"),
    ("dtb:feature-discover", "dtb:feature-plan", "text",
     "Spec-Freigabe:", "Schritt 9: Uebernahme-Regel fuer freigegebene Punkte, steht dort eingerueckt"),

    ("dtb:feature-fast", "dtb:feature-discover", "anfang",
     "## Schritt 6", "Schritt 2: Vorlage fuer discovery.md"),
    ("dtb:feature-fast", "dtb:feature-plan", "anfang",
     "## Template fuer spec.md", "Schritt 2: Vorlage fuer spec.md"),
    ("dtb:feature-fast", "dtb:impl-plan", "anfang",
     "## Template fuer plan.md", "Schritt 2: Vorlage fuer plan.md"),

    ("dtb:feature-plan", "dtb:impl-plan", "anfang",
     "## Lektionen als Prior lesen", "Punkt 8a: Lektionen-Prior des Plans"),
    ("dtb:feature-plan", "dtb:impl-plan", "anfang",
     "## Codebase-Research (Ist-Analyse)", "Punkt 8a: Ist-Analyse"),
    ("dtb:feature-plan", "dtb:impl-plan", "anfang",
     "## Template fuer plan.md", "Punkt 8a: Zielstruktur von plan.md"),
    ("dtb:feature-plan", "dtb:impl-plan", "anfang",
     "## Wichtig - Anweisungen fuer die Ausfuehrung", "Punkt 8a: Regeln der Planerstellung"),
    ("dtb:feature-plan", "dtb:impl-plan", "anfang",
     "## Lektion-Kandidat erkennen (Vorschlager)", "Punkt 8a: Vormerkung von Lektion-Kandidaten"),

    ("dtb:idea-rank", "dtb:idea-review", "anfang",
     "**Ausarbeiten (2) — Dreier-Weiche (Groesseneinschaetzung):**", "4.5: Schienen-Wert"),
    ("dtb:idea-rank", "dtb:idea-review", "anfang",
     "| Operative Aufgabe |", "4.5: Zeile der Dreier-Weiche"),
    ("dtb:idea-rank", "dtb:idea-review", "anfang",
     "| Kleines Feature |", "4.5: Zeile der Dreier-Weiche"),
    ("dtb:idea-rank", "dtb:idea-review", "anfang",
     "| Sonst |", "4.5: Zeile der Dreier-Weiche"),
    ("dtb:idea-rank", "dtb:worker", "anfang",
     "### Schritt 2: Urteil je Eintrag (Bewertungsraster: Worker-Tauglichkeit)", "4.5: Worker-Zusatz bei Task"),
    ("dtb:idea-rank", "dtb:worker", "anfang",
     "**Urteil:**", "4.5: Urteils-Regel des Rasters"),

    ("dtb:idea-triage", "dtb:lesson", "zeile",
     "## Schritt 2: In 4 Felder strukturieren", "7f Punkt 1: Feld-Ableitung"),
    ("dtb:idea-triage", "dtb:lesson", "zeile",
     "## Schritt 3: Duplikat-Check", "4c: Duplikat-Bewertung Lektion"),
    ("dtb:idea-triage", "dtb:lesson", "zeile",
     "## Schritt 4: Append-only speichern", "7f Punkt 2: Schreibmechanik lessons.md"),
    ("dtb:idea-triage", "dtb:open-question", "zeile",
     "## Schritt 3: Ziel-Datei waehlen", "7g Punkt 2: Zielwahl der Fachfrage"),
    ("dtb:idea-triage", "dtb:open-question", "zeile",
     "## Schritt 4: Zeile formatieren, Duplikat pruefen, Ziel bestaetigen", "7g Punkt 2: Zeilenform und Duplikat"),
    ("dtb:idea-triage", "dtb:open-question", "zeile",
     "## Schritt 5: Schreiben + Abschluss", "7g Punkt 3: Schreibmechanik"),
    ("dtb:idea-triage", "dtb:idea", "zeile",
     "## Duplikat-Check", "7a Punkt 1: Duplikat-Bewertung Idee"),

    ("dtb:pane-start", "dtb:worker", "anfang",
     "### Pane-Ausfuehrung", "Struktur-Check: Start-Sequenz, Rueckweg, Abschluss"),
    ("dtb:pane-start", "dtb:worker", "anfang",
     "### Pane-Auftrag", "Struktur-Check: Vorlagen-Muster des zugestellten Texts"),
    ("dtb:pane-start", "dtb:worker", "anfang",
     "#### Rueckweg: Stand-Pruefung", "Struktur-Check: Pruefliste fuer 'Stand?'"),

    ("dtb:project-dashboard", "dtb:workflow-next", "anfang",
     "**Worktree-Stand (operative Kopie", "Karte Worktrees: Regeln des Worktree-Blocks"),

    ("dtb:pane-start", "dtb:workflow-checkpoint/worktree.md", "anfang",
     "### Hand-off-Block", "Regeln zur Vorlage: Format des Blocks aus dem Tab"),
    ("dtb:worker", "dtb:workflow-checkpoint/worktree.md", "anfang",
     "### Hand-off-Block", "Pane-Auftrag und Branch-Verifikation: Format und Feldnamen des Blocks"),
    ("dtb:worker", "dtb:workflow-checkpoint/worktree.md", "anfang",
     "### Lauf-Zeile", "Pane-Auftrag, Auftrag des Subagenten und Report: Bash-Block fuer die Lauf-Zeile"),
    ("dtb:workflow-resume", "dtb:workflow-checkpoint/worktree.md", "anfang",
     "### Uebergabe-Notiz", "Schritt 2a: Format der Notiz"),

    ("dtb:workflow-checkpoint", "dtb:lesson", "zeile",
     "## Schritt 2: In 4 Felder strukturieren", "Schritt 0: Feld-Ableitung"),
    ("dtb:workflow-checkpoint", "dtb:lesson", "zeile",
     "## Schritt 3: Duplikat-Check", "Schritt 0: Duplikat-Bewertung Lektion"),
    ("dtb:workflow-checkpoint", "dtb:lesson", "zeile",
     "## Schritt 4: Append-only speichern", "Schritt 0: Schreibmechanik lessons.md"),
    ("dtb:workflow-checkpoint", "dtb:idea", "zeile",
     "## Duplikat-Check", "Schritt 0: Duplikat-Bewertung Idee"),
    ("dtb:workflow-checkpoint", "dtb:idea-triage", "zeile",
     "## Schreibmechanik INBOX-BEFUNDE.md", "Schritt 0: Schreibmechanik Becken und Nummernkreis"),
    ("dtb:workflow-checkpoint", "dtb:project-dashboard", "anfang",
     "## Ablauf", "Schritt 4b: Regeln und Erzeugung der Seite"),
    ("dtb:workflow-checkpoint", "dtb:project-dashboard", "anfang",
     "## Seitengeruest", "Schritt 4b: Geruest und Bausteine"),
)

# Bloecke, die in mehreren Dateien gleich stehen muessen. Verglichen wird jeder Traeger mit
# der Referenz, Einrueckung zaehlt mit. Traeger = (Skill oder Datei, Anfang der Anker-Zeile).
#   art "bash"    = erster bash-Block nach dem Anker
#   art "meldung" = erster Code-Block mit dem Verbotszeichen, eigener Skill-Name = Platzhalter
#   art "bereich" = Anker-Zeile bis Ende des naechsten Code-Blocks
# Die Suche endet an der naechsten Ueberschrift (bei "bereich" jeder Ebene, sonst gleicher oder
# hoeherer), damit nie ein fremder Block verglichen wird. weitere_guards: auch ungelistete Skills
# mit Worktree-Guard vergleichen; die feste Liste dient dazu, einen verlorenen Guard zu bemerken.
Block = collections.namedtuple("Block", "name art referenz traeger weitere_guards")
BLOCK_KINDS = ("bash", "meldung", "bereich")
# Autoren-Anleitung: kurzer Einstieg, den Claude Code bei Arbeit unter skills/ immer laedt, und
# Seiten, die nur bei Bedarf gelesen werden. Ohne Grenze wuchs der Einstieg unbemerkt auf 91 KB.
GUIDE_ENTRY = "skills/CLAUDE.md"
GUIDE_PAGES = "skills/docs"
GUIDE_MAX_BYTES = 10240
# Seite mit der Guard-Vorlage
GUARD_TEMPLATE_PAGE = "skills/docs/parallele-sessions.md"
GUARD_ANCHOR = "## Worktree-Guard"
GUARD_REFERENCE = ("dtb:idea", GUARD_ANCHOR)
GUARD_SKILLS = tuple((skill, GUARD_ANCHOR) for skill in (
    "dtb:archive", "dtb:bug-report", "dtb:idea", "dtb:idea-review", "dtb:idea-triage", "dtb:lesson",
    "dtb:lesson-curate", "dtb:meeting-dump", "dtb:pane-start", "dtb:task", "dtb:workflow-checkpoint",
))
WORKTREE_ANCHOR = "**Worktree-Stand (operative Kopie"
BLOCKS = (
    Block("Guard-Bash", "bash", GUARD_REFERENCE, GUARD_SKILLS + (
        ("dtb:project-dashboard", "### Schritt 1: Worktree-Erkennung"),
        (GUARD_TEMPLATE_PAGE, "### Worktree-Guard (kanonische Vorlage)"),
    ), True),
    Block("Guard-Meldung", "meldung", GUARD_REFERENCE, GUARD_SKILLS, True),
    Block("In Worktrees", "bereich", ("dtb:workflow-next", WORKTREE_ANCHOR), (
        ("dtb:workflow-next", WORKTREE_ANCHOR),
        ("dtb:backlog-status", WORKTREE_ANCHOR),
        ("dtb:workflow-resume", WORKTREE_ANCHOR),
    ), False),
)

FRONTMATTER_RE = re.compile(r"\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|\Z)", re.S)
# Shell-Block, Voll-Guard und Teil-Guard verlangen Bash. Bewusst akzeptiertes
# Falsch-Positiv: ein Anker, der in einer aeusseren (Vier-Backtick-)Fence nur zitiert wird.
SHELL_FENCE_RE = re.compile(r"^[ \t]*(?:```|~~~)(?:bash|sh|shell)\b", re.M)
GUARD_RE = re.compile(r"^#{2,3} Worktree-Guard\b", re.M)
PART_GUARD_RE = re.compile(r"^[ \t]*\*\*Teil-Guard \(Worktree\):\*\*", re.M)
# Claude Code ersetzt $0 bis $9 im geladenen Skill-Text durch die Woerter des Arguments,
# auch in Code-Bloecken. Der Backslash der Doku schuetzt nur beim Laden, nicht beim Lesen
# der Datei per Referenz, und zaehlt deshalb ebenfalls als Befund.
DOLLAR_DIGIT_RE = re.compile(r"\$[0-9]")
# Code-Block-Grenze: Zeichenfolge und Infotext; hinter Backticks steht kein weiterer Backtick.
FENCE_RE = re.compile(r"^[ \t]*(`{3,}(?=[^`]*$)|~{3,})(.*)$")
HEADING_RE = re.compile(r"^(#{1,6}) ")
QUOTE_RE = re.compile(r"^[ \t]*>")
INLINE_CODE_RE = re.compile(r"`[^`]*`")
# Verweis auf eine Teil-Datei im selben Ordner. Dateinamen in Backticks bleiben frei fuer Artefakte.
PART_LINK_RE = re.compile(r"\]\(([\w.-]+\.md)\)")
# Jedes andere relative .md-Ziel (Anker, ./, Unterordner, Titel); Adressen mit Schema sind keine Teile.
RELATIVE_MD_RE = re.compile(r"\]\((?![A-Za-z][\w+.-]*:)([^)]*\.md\b[^)]*)\)")
# Claude Code laedt @pfad.md aus dem Einstieg immer mit, ausser in Code und Backticks
GUIDE_IMPORT_RE = re.compile(r"(?<!\w)@[^\s()]+\.md\b")


class UsageError(Exception):
    """Aufruf- oder Umgebungsfehler (Exit 2)."""


class Report:
    def __init__(self):
        self.lines = []
        self.errors = 0
        self.warnings = 0

    def _add(self, level, skill, rule, detail):
        # " — " trennt Regel und Detail, im Detail kommt es deshalb nie vor
        self.lines.append(f"{level} {skill}: {rule} — " + detail.replace(" — ", " - "))

    def error(self, skill, rule, detail):
        self.errors += 1
        self._add("FEHLER", skill, rule, detail)

    def warning(self, skill, rule, detail):
        self.warnings += 1
        self._add("WARNUNG", skill, rule, detail)


def read_skill(path):
    """Liefert (frontmatter-dict | None, body, fehlertext | None)."""
    with open(path, "rb") as handle:
        raw = handle.read()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        return None, "", f"Datei ist kein UTF-8 ({exc.reason})"
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    match = FRONTMATTER_RE.match(text)
    if not match:
        return None, text, "kein Frontmatter-Block (--- … ---) am Dateianfang"
    try:
        data = yaml.safe_load(match.group(1))
    except yaml.YAMLError as exc:
        first = str(exc).strip().splitlines()[0]
        return None, text[match.end():], f"Frontmatter ist kein gueltiges YAML ({first})"
    if not isinstance(data, dict):
        return None, text[match.end():], "Frontmatter ist kein YAML-Mapping"
    return data, text[match.end():], None


def read_plain(path):
    """Text einer Datei ohne Frontmatter-Pflicht; None, wenn sie fehlt."""
    if not os.path.isfile(path):
        return None
    with open(path, "rb") as handle:
        text = handle.read().decode("utf-8-sig", errors="replace")
    return text.replace("\r\n", "\n").replace("\r", "\n")


def read_parts(folder):
    """Teil-Dateien eines Skills oder Seiten der Anleitung: Dateiname -> Text (jede *.md im Ordner
    ausser SKILL.md, keine Unterordner)."""
    return {
        entry: read_plain(os.path.join(folder, entry)) for entry in sorted(os.listdir(folder))
        if entry.endswith(".md") and entry != "SKILL.md" and os.path.isfile(os.path.join(folder, entry))
    }


def prose(text):
    """Text ohne Code-Bloecke und Backticks."""
    lines = text.split("\n")
    fenced = fenced_lines(code_blocks(lines))
    return "\n".join(INLINE_CODE_RE.sub("", line) for index, line in enumerate(lines) if index not in fenced)


def part_links(text):
    """(Namen, falsche Ziele) der relativen .md-Links ausserhalb von Code-Bloecken und Backticks
    (dort stehen nur Beispiele)."""
    text = prose(text)
    names = set(PART_LINK_RE.findall(text))
    return names, set(RELATIVE_MD_RE.findall(text)) - names


def whole_text(bodies, skill):
    """SKILL.md und Teil-Dateien als ein Text; None, wenn SKILL.md einen Frontmatter-FEHLER hat."""
    if bodies[skill] is None:
        return None
    return "\n".join([bodies[skill]] + [bodies[key] for key in sorted(bodies)
                                        if key.startswith(skill + "/")])


def tool_list(value):
    """Werkzeugnamen ohne Muster-Zusatz: 'Bash(git:*)' zaehlt als 'Bash'."""
    if value is None:
        return []
    items = value if isinstance(value, (list, tuple)) else str(value).split(",")
    return [str(item).split("(")[0].strip() for item in items]


def folded(text):
    """Faltung laut skills/docs/frontmatter.md: Zeilenumbruch + Einrueckung = ein Leerzeichen."""
    return re.sub(r"\n[ \t]*", " ", text).strip()


def skill_dir_for(name):
    """dtb:foo -> dtb-foo; None, wenn der Name kein dtb:-Name ist."""
    if not isinstance(name, str) or not name.startswith("dtb:") or len(name) <= 4:
        return None
    return "dtb-" + name[4:]


def body_key(name):
    """Schluessel im Text-Woerterbuch: Skill-Verzeichnis oder, bei GUARD_TEMPLATE_PAGE, der Pfad."""
    return skill_dir_for(name) or name


def lint(root, exceptions=EDGE_EXCEPTIONS, anchors=ANCHORS, blocks=BLOCKS):
    report = Report()
    skills_dir = os.path.join(root, "skills")
    if not os.path.isdir(skills_dir):
        raise UsageError(f"kein Ordner skills/ unter {root}")

    dirs = sorted(
        entry for entry in os.listdir(skills_dir)
        if entry.startswith("dtb-") and os.path.isdir(os.path.join(skills_dir, entry))
    )
    existing = set()
    # Verzeichnis -> pipeline-Block: dict (fehlender Block = {}), None bei ungueltigem Block
    pipelines = {}
    # Verzeichnis -> Text ohne Frontmatter, None bei Frontmatter-FEHLER (keine Folgemeldung)
    bodies = {}
    # "Verzeichnis/teil.md" -> Text der Teil-Datei
    parts = {}

    for skill in dirs:
        path = os.path.join(skills_dir, skill, "SKILL.md")
        if not os.path.isfile(path):
            report.error(skill, "skill-md-fehlt", "Verzeichnis ohne SKILL.md")
            continue
        existing.add(skill)
        own_parts = read_parts(os.path.join(skills_dir, skill))
        parts.update({f"{skill}/{name}": text for name, text in own_parts.items()})
        data, body, problem = read_skill(path)
        if problem:
            report.error(skill, "frontmatter", problem)
            bodies[skill] = None
            continue
        bodies[skill] = body
        pipelines[skill] = check_skill(report, skill, data, body, "\n".join([body, *own_parts.values()]))
        check_parts(report, skill, body, own_parts)

    allowed = {(source, field, target) for source, field, target, _ in exceptions}
    for skill in sorted(pipelines):
        if pipelines[skill] is not None:
            check_edges(report, skill, pipelines, existing, allowed)
    check_exceptions(report, pipelines, exceptions)
    check_guide(report, root, GUIDE_MAX_BYTES)
    if anchors:
        check_anchors(report, {**bodies, **parts}, anchors)
    if blocks:
        guide = read_plain(os.path.join(root, *GUARD_TEMPLATE_PAGE.split("/")))
        # eigenes Woerterbuch: die Seite traegt nur die Guard-Vorlage und ist kein Leser von Ankern
        carriers = bodies if guide is None else {**bodies, GUARD_TEMPLATE_PAGE: guide}
        check_blocks(report, carriers, blocks)
    return len(dirs), report


def check_parts(report, skill, body, parts):
    """Teil-Dateien: Verweis und Datei gehoeren zusammen, und nur SKILL.md traegt Frontmatter."""
    links = {}
    for source, text in [("SKILL.md", body), *parts.items()]:
        links[source], malformed = part_links(text)
        for target in sorted(malformed):
            report.error(skill, "teil-form", f"{source} verlinkt ({target}), erlaubt ist nur (name.md) im selben Ordner")
    reached, pending = set(), ["SKILL.md"]
    while pending:
        source = pending.pop()
        if source in links and source not in reached:
            reached.add(source)
            pending += links[source]
    for source, names in links.items():
        for name in sorted(names - set(parts) - {"SKILL.md"}):
            report.error(skill, "teil-fehlt", f"{source} verweist auf {name}, die Datei fehlt")
    for name, text in parts.items():
        if name not in reached:
            report.error(skill, "teil-verwaist", f"von SKILL.md aus fuehrt kein Verweis zu {name} ([{name}]({name}))")
        if text.startswith("---"):
            report.error(skill, "teil-frontmatter", f"{name} beginnt mit ---, Frontmatter gehoert nur in SKILL.md")


def check_guide(report, root, limit):
    """Autoren-Anleitung: Der Einstieg bleibt klein, und jede Seite ist direkt von ihm aus erreichbar."""
    entry = read_plain(os.path.join(root, *GUIDE_ENTRY.split("/")))
    folder = os.path.join(root, *GUIDE_PAGES.split("/"))
    pages = read_parts(folder) if os.path.isdir(folder) else {}
    sources = [(f"{GUIDE_PAGES}/{name}", text, "") for name, text in pages.items()]
    if entry is not None:
        sources.insert(0, (GUIDE_ENTRY, entry, "docs/"))
        size = len(entry.encode("utf-8"))
        if size > limit:
            report.error(GUIDE_ENTRY, "einstieg-groesse",
                         f"{size} B, erlaubt sind {limit} B (ohne CR): Text auf eine Seite unter {GUIDE_PAGES}/ "
                         "legen, hier bleiben Regel, Grund und Link")
        for target in sorted(set(GUIDE_IMPORT_RE.findall(prose(entry)))):
            report.error(GUIDE_ENTRY, "einstieg-import",
                         f"{target} laedt die Datei immer mit, erlaubt ist nur ein Link (docs/name.md)")
    elif pages:
        report.error(GUIDE_ENTRY, "einstieg-fehlt", f"{len(pages)} Seiten unter {GUIDE_PAGES}/, aber kein Einstieg")
    linked = set()
    for source, text, prefix in sources:
        for target in sorted(set(RELATIVE_MD_RE.findall(prose(text)))):
            match = re.fullmatch(re.escape(prefix) + r"([\w.-]+\.md)", target)
            if not match:
                report.error(source, "seite-form", f"Link ({target}), erlaubt ist hier nur ({prefix}name.md)")
                continue
            if match.group(1) not in pages:
                report.error(source, "seite-fehlt", f"Link auf {target}, die Seite fehlt unter {GUIDE_PAGES}/")
            if source == GUIDE_ENTRY:
                linked.add(match.group(1))
    if entry is not None:
        for name in sorted(set(pages) - linked):
            report.error(f"{GUIDE_PAGES}/{name}", "seite-verwaist",
                         f"{GUIDE_ENTRY} verweist nicht direkt darauf ([{name}](docs/{name}))")


def check_skill(report, skill, data, body, whole):
    """Feld-Regeln eines Skills; liefert den pipeline-Block ({} wenn fehlend, None wenn ungueltig).

    whole = body samt Teil-Dateien: Auch ein Shell-Block dort braucht Bash in allowed-tools. $0-$9
    wird dagegen nur beim Laden von SKILL.md ersetzt, nicht beim Lesen einer Datei."""
    name = data.get("name")
    if name is None:
        report.error(skill, "name-fehlt", "Feld name fehlt")
    elif name != "dtb:" + skill[4:]:
        report.error(skill, "name-verzeichnis", f"name '{name}' passt nicht zu dtb:{skill[4:]}")

    description = data.get("description")
    if description is None:
        report.error(skill, "description-fehlt", "Feld description fehlt")
    elif not isinstance(description, str):
        report.error(skill, "use-when", "description ist kein Text")
        description = None
    elif not folded(description).startswith("Use when:"):
        report.error(skill, "use-when", "description beginnt nicht mit 'Use when:'")

    # Nur ein echtes `true` schaltet den Modell-Aufruf ab: fehlt das Feld oder ist es kein
    # Bool, laedt Claude Code die Beschreibung trotzdem in jede Session -> Laenge zaehlt.
    dmi = data.get("disable-model-invocation")
    if "disable-model-invocation" not in data:
        report.warning(skill, "feld-fehlt", "disable-model-invocation fehlt (gilt als false)")
    elif not isinstance(dmi, bool):
        report.error(skill, "dmi-typ", f"disable-model-invocation ist kein Bool ({dmi!r})")
    if dmi is not True and description is not None:
        length = len(folded(description))
        if length > MAX_DESCRIPTION:
            report.error(
                skill, "beschreibung-laenge",
                f"{length} Zeichen (gefaltet) > {MAX_DESCRIPTION} bei modellaufrufbarem Skill "
                "(disable-model-invocation nicht true)",
            )

    if "allowed-tools" not in data:
        report.warning(skill, "feld-fehlt", "allowed-tools fehlt")
    tools = tool_list(data.get("allowed-tools"))
    reasons = []
    if SHELL_FENCE_RE.search(whole):
        reasons.append("Shell-Block")
    if GUARD_RE.search(whole):
        reasons.append("Worktree-Guard")
    if PART_GUARD_RE.search(whole):
        reasons.append("**Teil-Guard (Worktree):**")
    if reasons and "Bash" not in tools:
        report.error(skill, "werkzeug-bash", f"Bash fehlt in allowed-tools ({', '.join(reasons)})")

    for line in body.split("\n"):
        hits = DOLLAR_DIGIT_RE.findall(line)
        if hits:
            excerpt = line.strip()[:80]
            report.error(
                skill, "dollar-ziffer",
                f"{', '.join(sorted(set(hits)))} wird beim Aufruf mit Argumenten ersetzt "
                f"(awk: $(2), Bash: ${{1}}) in: {excerpt}",
            )

    if "pipeline" not in data:
        report.warning(skill, "feld-fehlt", "pipeline fehlt")
        return {}
    pipeline = data["pipeline"]
    if not isinstance(pipeline, dict):
        report.error(skill, "pipeline", "pipeline ist kein Block")
        return None

    stage = pipeline.get("stage")
    if stage not in STAGES:
        report.error(skill, "stage", f"stage '{stage}' nicht im Wertebereich ({', '.join(STAGES)})")

    for field in COUNTER_FIELD:
        value = pipeline.get(field)
        if value is not None and not isinstance(value, list):
            report.error(skill, "listenform", f"{field} ist weder Liste noch null")
    return pipeline


def edge_list(pipeline, field):
    """Kanten eines Feldes; None, wenn das Feld weder Liste noch null ist (eigener FEHLER)."""
    value = pipeline.get(field)
    if value is None:
        return []
    return value if isinstance(value, list) else None


def check_edges(report, skill, pipelines, existing, allowed):
    own_name = "dtb:" + skill[4:]
    for field, counter in COUNTER_FIELD.items():
        for target in edge_list(pipelines[skill], field) or []:
            target_dir = skill_dir_for(target)
            if target_dir is None or target_dir not in existing:
                report.error(skill, "kanten-ziel", f"{field}: {target} (kein Skill skills/{target_dir or target}/SKILL.md)")
                continue
            target_pipeline = pipelines.get(target_dir)
            if target_pipeline is None:
                continue  # Ziel hat selbst einen Frontmatter- oder pipeline-FEHLER
            back = edge_list(target_pipeline, counter)
            if back is None:
                continue  # Gegenfeld ist keine Liste: Ziel traegt dafuer schon `listenform`
            if own_name in back or (own_name, field, target) in allowed:
                continue
            report.error(
                skill, "gegenkante",
                f"{field}: {target}, aber {target}.{counter} nennt {own_name} nicht "
                "(Gegenkante ergaenzen oder in EDGE_EXCEPTIONS mit Grund fuehren)",
            )


def check_exceptions(report, pipelines, exceptions):
    for source, field, target, reason in exceptions:
        label = f"EDGE_EXCEPTIONS {source}.{field} -> {target}"
        if not str(reason).strip():
            report.error("lint-skills", "ausnahme-grund", f"{label} ohne Grund")
        counter = COUNTER_FIELD.get(field)
        if counter is None:
            report.error("lint-skills", "ausnahme-feld", f"{label}: Feld muss next oder after sein")
            continue
        source_pipeline = pipelines.get(skill_dir_for(source))
        target_pipeline = pipelines.get(skill_dir_for(target))
        if source_pipeline is None or target_pipeline is None:
            report.warning("lint-skills", "ausnahme-ueberfluessig", f"{label}: Quelle oder Ziel fehlt")
        elif target not in (edge_list(source_pipeline, field) or []):
            report.warning("lint-skills", "ausnahme-ueberfluessig", f"{label}: deckt keine bestehende Kante")
        elif source in (edge_list(target_pipeline, counter) or []):
            report.warning("lint-skills", "ausnahme-ueberfluessig", f"{label}: Gegenkante existiert inzwischen")


def has_anchor(body, anchor, sharpness):
    if sharpness == "text":
        return anchor in body
    lines = body.split("\n")
    if sharpness == "zeile":
        return anchor in lines
    return any(line.startswith(anchor) for line in lines)


def names_anchor(body, anchor):
    """Nennt der Leser den Anker in Backticks? Zitat-Zeilen (Hinweise) zaehlen nicht."""
    text = "\n".join(line for line in body.split("\n") if not QUOTE_RE.match(line))
    text = text.replace("\\", "")  # Leser schreiben Anker teils als Suchmuster
    return f"`{anchor}`" in text or f"`^{anchor}`" in text


def check_anchors(report, bodies, anchors):
    """bodies: Verzeichnis -> Text; None = Frontmatter-FEHLER, fehlender Schluessel = kein Skill.
    Teil-Dateien stehen darin unter "Verzeichnis/teil.md"."""
    for reader, target, sharpness, anchor, reason in anchors:
        label = f'ANCHORS {reader} -> {target} "{anchor}"'
        if not str(reason).strip():
            report.error("lint-skills", "anker-grund", f"{label} ohne Grund")
        if sharpness not in SHARPNESS:
            report.error("lint-skills", "anker-schaerfe",
                         f"{label}: '{sharpness}' ist keine Schaerfe ({', '.join(SHARPNESS)})")
            continue
        reader_key, target_key = body_key(reader), body_key(target)
        wanted = f'{reader} sucht "{anchor}" in {target} ({sharpness})'
        if target_key not in bodies:
            missing = "Ziel-Datei" if "/" in target_key else "Ziel-Skill"
            report.error(target_key, "anker-fehlt", f"{wanted}, {missing} fehlt")
        elif bodies[target_key] is not None and not has_anchor(bodies[target_key], anchor, sharpness):
            report.error(target_key, "anker-fehlt", wanted)
        if reader_key not in bodies:
            report.warning(reader_key, "anker-verwaist", f"{label}: Leser fehlt")
        elif bodies[reader_key] is not None and not names_anchor(whole_text(bodies, reader_key), anchor):
            report.warning(reader_key, "anker-verwaist", f"{label}: Leser nennt den Anker nicht mehr")

    readers = {body_key(entry[0]) for entry in anchors}
    for skill in sorted(key for key in bodies if "/" not in key):
        if bodies[skill] is not None and "Anker fehlt" in whole_text(bodies, skill) and skill not in readers:
            report.error(skill, "anker-register",
                         "Struktur-Check ohne Eintrag in ANCHORS (je gesuchtem Anker einen ergaenzen)")


def code_blocks(lines):
    """Code-Bloecke als (erste Zeile, letzte Zeile, Infotext), Grenzen eingeschlossen."""
    found = []
    start = mark = info = None
    for index, line in enumerate(lines):
        match = FENCE_RE.match(line)
        if not match:
            continue
        if start is None:
            start, mark, info = index, match.group(1), match.group(2).strip()
        elif match.group(1).startswith(mark) and not match.group(2).strip():
            found.append((start, index, info))
            start = None
    if start is not None:
        found.append((start, len(lines) - 1, info))
    return found


def fenced_lines(fences):
    return {index for start, end, _ in fences for index in range(start, end + 1)}


def anchor_line(lines, fenced, anchor):
    """Erste Anker-Zeile ausserhalb der Code-Bloecke; anchor None = beliebiger Worktree-Guard."""
    for index, line in enumerate(lines):
        if index not in fenced and (GUARD_RE.match(line) if anchor is None else line.startswith(anchor)):
            return index
    return None


def has_guard(body):
    lines = body.split("\n")
    return anchor_line(lines, fenced_lines(code_blocks(lines)), None) is not None


def find_block(body, art, anchor):
    """(erste Zeile, letzte Zeile) des Blocks oder None."""
    lines = body.split("\n")
    fences = code_blocks(lines)
    fenced = fenced_lines(fences)
    begin = anchor_line(lines, fenced, anchor)
    if begin is None:
        return None
    heading = HEADING_RE.match(lines[begin])
    level = len(heading.group(1)) if heading and art != "bereich" else 6
    limit = len(lines)
    for index in range(begin + 1, len(lines)):
        match = None if index in fenced else HEADING_RE.match(lines[index])
        if match and len(match.group(1)) <= level:
            limit = index
            break
    for start, end, info in fences:
        if not begin < start < limit:
            continue
        if art == "bereich":
            return begin, end
        if art == "bash" and info == "bash":
            return start, end
        if art == "meldung" and any("⛔" in line for line in lines[start:end + 1]):
            return start, end
    return None


def block_lines(body, art, name, anchor):
    """Vergleichbare Zeilen des Blocks oder None."""
    found = find_block(body, art, anchor)
    if found is None:
        return None
    lines = body.split("\n")[found[0]:found[1] + 1]
    if art == "meldung":
        own = re.compile(re.escape(name) + r"(?![\w-])")
        # Platzhalter, der in keinem Skill steht: ein stehen gebliebenes "dtb:{skill}" bleibt so eine Abweichung
        lines = [own.sub("dtb:<eigener Name>", line) for line in lines]
    return lines


def quoted(lines, index):
    """Zeile als Zitat; der Gedankenstrich ausgeschrieben, weil Report ihn sonst ersetzt."""
    return '"' + lines[index].replace("—", "\\u2014") + '"' if index < len(lines) else "(keine Zeile)"


def first_difference(expected, actual):
    for index in range(max(len(expected), len(actual))):
        want, have = quoted(expected, index), quoted(actual, index)
        if want != have:
            return f"Zeile {index + 1} des Blocks: {have} statt {want}"
    return None


def check_blocks(report, bodies, blocks):
    """bodies wie bei check_anchors, dazu GUARD_TEMPLATE_PAGE unter seinem Pfad."""
    for block in blocks:
        if block.art not in BLOCK_KINDS:
            report.error("lint-skills", "block-art",
                         f"BLOCKS {block.name}: '{block.art}' ist keine Art ({', '.join(BLOCK_KINDS)})")
            continue
        ref_name, ref_anchor = block.referenz
        ref_key = body_key(ref_name)
        if ref_key in bodies and bodies[ref_key] is None:
            continue  # Referenz traegt schon einen Frontmatter-FEHLER
        expected = block_lines(bodies.get(ref_key, ""), block.art, ref_name, ref_anchor)
        if expected is None:
            report.error(ref_key, "block-referenz",
                         f"Referenz fuer {block.name} nicht gefunden (ab \"{ref_anchor}\"), Vergleich entfaellt")
            continue
        carriers = {body_key(name): (name, anchor) for name, anchor in block.traeger}
        if block.weitere_guards:
            for key in sorted(bodies):
                if (key not in carriers and key.startswith("dtb-") and bodies[key] is not None
                        and has_guard(bodies[key])):
                    carriers[key] = ("dtb:" + key[4:], None)
        for key, (name, anchor) in carriers.items():
            if key == ref_key or (key in bodies and bodies[key] is None):
                continue
            actual = block_lines(bodies.get(key, ""), block.art, name, anchor)
            if actual is None:
                report.error(key, "block-fehlt",
                             f"{block.name} fehlt (ab \"{anchor or GUARD_ANCHOR}\"), Referenz {ref_name}")
                continue
            difference = first_difference(expected, actual)
            if difference:
                report.error(key, "block-abweichung",
                             f"{block.name} in {name} weicht von {ref_name} ab, {difference}")


def main(argv):
    args = list(argv[1:])
    exceptions, anchors, blocks = EDGE_EXCEPTIONS, ANCHORS, BLOCKS
    if "--ohne-ausnahmen" in args:
        args.remove("--ohne-ausnahmen")
        exceptions = anchors = blocks = ()
    if len(args) > 1:
        print("Aufruf: python scripts/lint-skills.py [REPO-ROOT]", file=sys.stderr)
        return 2
    default_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    root = os.path.abspath(args[0]) if args else default_root
    try:
        count, report = lint(root, exceptions, anchors, blocks)
    except UsageError as exc:
        print(f"lint-skills: {exc}", file=sys.stderr)
        return 2
    except Exception:  # unerwartet: nie als Exit 1 (= "FEHLER gefunden") ausgeben
        traceback.print_exc()
        print("lint-skills: unerwarteter Fehler — Lauf abgebrochen", file=sys.stderr)
        return 2
    for line in report.lines:
        print(line)
    print(f"lint-skills: {count} Skills geprueft, {report.errors} FEHLER, {report.warnings} WARNUNG(EN)")
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

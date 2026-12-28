"""Count the choice questions of dtb:impl-review runs by source, from local session transcripts.

Usage:
  python -B auswertung.py messen [--seit YYYY-MM-DD] [--sonstiges]
  python -B auswertung.py datenschutz FILE [FILE ...]

messen       one row per run plus totals per source (Markdown). Prints numbers only: no question
             texts, no project names, because the result is committed to a public repository.
             --seit filters by the start of the run, not by file.
             --sonstiges lists the unclassified questions on stderr, for local viewing only.
datenschutz  counts names of other local projects in the given files and prints only the number.

A run starts with /dtb:impl-review (typed or via the Skill tool) and ends at the next dtb command,
the next impl-review start or the end of the session. Commands used within a triage (SIDE) do not end it. Runs started by "read this SKILL.md" are
not recognised. Reading logic follows mega.dev/scripts/chain-metrics.py.
"""

import glob
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime

CMD = re.compile(r"<command-name>/?dtb[-:]([\w-]+)</command-name>")
SOURCES = ["Dreiwahl", "Block", "Einzel, eine Fix-Option", "Einzel, zwei Fix-Optionen",
           "Sammelliste", "Lektion-Rückfrage", "Zweit-Prüfer-Freigabe", "Überschreib-Schutz",
           "Sonstiges"]
ECHO_S = 120
STANDARD = ("fix anwenden", "anders fixen", "skip", "als lektion")
CHAIN = {"idea", "idea-review", "task", "feature-fast", "feature-discover", "feature-plan",
         "impl-plan", "plan-review", "feature-start", "implement", "impl-review", "worker",
         "workflow-checkpoint", "archive"}
# Commands a person may type in the middle of a triage; they do not end the run.
SIDE = {"lesson", "open-question", "no-loss-check"}
# This repository and the measuring tool named in the plan are allowed in committed files.
ALLOWED = {"claude-code-workflow-kit", "mega-dev"}
GENERIC = {"", "desktop", "desktop-projekte", "projekte"}


def projects_dir():
    return os.path.join(os.path.expanduser("~"), ".claude", "projects")


def classify(question):
    labels = [str(o.get("label", "")).lower() for o in question.get("options") or []]
    text = str(question.get("question", "")).lower()

    def has(*needles):
        return any(n in label for label in labels for n in needles)

    if has("nur speichern"):
        return "Dreiwahl"
    if has("alle wie vorgeschlagen"):
        return "Block"
    if has("nummern streichen", "nummern dazunehmen", "alle übernehmen", "alle uebernehmen"):
        return "Sammelliste"
    if "trotzdem anwenden" in text:
        return "Lektion-Rückfrage"
    if has("ohne zweit"):
        return "Zweit-Prüfer-Freigabe"
    if has("überschreiben", "ueberschreiben"):
        return "Überschreib-Schutz"
    if has("skip", "als lektion"):
        own = [label for label in labels if not label.startswith(STANDARD)]
        return "Einzel, zwei Fix-Optionen" if own else "Einzel, eine Fix-Option"
    return "Sonstiges"


def is_deviation(question, answer):
    """Block answered with 'one by one' or per number, not with the proposal, 'later' or 'neu'."""
    answer = answer.strip().strip("„“”\"'.").lower()
    return answer != "neu" and not answer.startswith(("alle wie vorgeschlagen", "später", "spaeter"))


def is_echo(run, event):
    try:
        first, second = (datetime.fromisoformat(raw.replace("Z", "+00:00"))
                         for raw in (run["timestamp"], str(event.get("timestamp", ""))))
    except ValueError:
        return False
    return run["calls"] == 0 and (second - first).total_seconds() < ECHO_S


def read_runs(path, seen):
    runs, current, open_blocks = [], None, {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            if event.get("isSidechain"):
                continue
            uid = event.get("uuid")
            if uid:
                if uid in seen:  # resumed sessions copy earlier events into a new file
                    continue
                seen.add(uid)
            content = (event.get("message") or {}).get("content")
            started = None
            if event.get("type") == "user":
                if isinstance(content, str):
                    text = content
                else:
                    text = " ".join(c.get("text", "") for c in content or []
                                    if isinstance(c, dict) and c.get("type") == "text")
                match = CMD.search(text)
                started = match.group(1) if match and match.group(1) not in SIDE else None
                result = event.get("toolUseResult")
                if current and isinstance(result, dict) and isinstance(result.get("answers"), dict):
                    for asked, answer in result["answers"].items():
                        question = open_blocks.pop(asked, None)
                        if question and is_deviation(question, str(answer)):
                            current["deviations"] += 1
            elif event.get("type") == "assistant" and isinstance(content, list):
                for item in content:
                    if not isinstance(item, dict) or item.get("type") != "tool_use":
                        continue
                    data = item.get("input") or {}
                    if item.get("name") == "Skill":
                        name = str(data.get("skill", ""))
                        if name.startswith(("dtb:", "dtb-")) and name[4:] in CHAIN:
                            started = name[4:]
                    elif item.get("name") == "AskUserQuestion" and current:
                        current["calls"] += 1
                        for question in data.get("questions") or []:
                            source = classify(question)
                            current["questions"] += 1
                            current["sources"][source] += 1
                            if source == "Block":
                                open_blocks[question.get("question")] = question
                            if source == "Sonstiges":
                                current["other"].append(str(question.get("header", "")))
            if started:
                # A start via the Skill tool is echoed as a slash command seconds later.
                if started == "impl-review" and current and is_echo(current, event):
                    continue
                current = None
                if started == "impl-review":
                    current = {"start": str(event.get("timestamp", ""))[:10], "calls": 0,
                               "questions": 0, "sources": Counter(), "deviations": 0, "other": [],
                               "timestamp": str(event.get("timestamp", ""))}
                    runs.append(current)
    return runs


def number(value):
    return f"{value:.2f}".replace(".", ",")


def messen(args):
    since = args[args.index("--seit") + 1] if "--seit" in args else ""
    if since and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", since):
        sys.exit("FEHLER: --seit erwartet YYYY-MM-DD")
    files = sorted(glob.glob(os.path.join(projects_dir(), "*", "*.jsonl")), key=os.path.getmtime)
    folders = {os.path.dirname(f) for f in files}
    seen, runs, sessions = set(), [], 0
    for path in files:
        found = [r for r in read_runs(path, seen) if r["start"] >= since]
        sessions += bool(found)
        runs += found
    if not runs:
        sys.exit(f"FEHLER: 0 Läufe in {len(files)} Sitzungen gefunden (Werkzeug-Fehler oder leerer Zeitraum)")
    runs.sort(key=lambda r: r["start"])
    totals = Counter()
    for run in runs:
        totals.update(run["sources"])
    calls, questions = sum(r["calls"] for r in runs), sum(r["questions"] for r in runs)
    if sum(totals.values()) != questions:
        sys.exit("FEHLER: Summe der Quellen ungleich Zahl der Einzelfragen")

    count = len(runs)
    print(f"Gelesen: {len(folders)} Projektordner, {len(files)} Sitzungen; "
          f"{count} Läufe in {sessions} Sitzungen, {runs[0]['start']} bis {runs[-1]['start']}")
    print(f"Aufrufe je Lauf: {number(calls / count)} · Einzelfragen je Lauf: {number(questions / count)} · "
          f"Sonstiges: {totals['Sonstiges']} von {questions}")
    if totals["Block"]:
        print(f"Block abweichend beantwortet: {sum(r['deviations'] for r in runs)} von {totals['Block']}")
    print("\n| Quelle | Einzelfragen | je Lauf | Anteil |")
    print("|---|---|---|---|")
    for source in SOURCES:
        if totals[source]:
            print(f"| {source} | {totals[source]} | {number(totals[source] / count)} "
                  f"| {round(100 * totals[source] / questions)} % |")
    used = [s for s in SOURCES if totals[s]]
    print("\n| Lauf | Aufrufe | Einzelfragen | " + " | ".join(used) + " |")
    print("|---" * (3 + len(used)) + "|")
    for index, run in enumerate(runs, 1):
        print(f"| {index} | {run['calls']} | {run['questions']} | "
              + " | ".join(str(run["sources"][s]) for s in used) + " |")
    if "--sonstiges" in args:
        for index, run in enumerate(runs, 1):
            for header in run["other"]:
                print(f"Lauf {index}: {header}", file=sys.stderr)


def normalise(text):
    return re.sub(r"[^0-9a-zäöüß]+", "-", text.lower()).strip("-")


def other_projects():
    home = normalise(os.path.expanduser("~"))
    here = os.path.dirname(os.path.abspath(__file__))
    workflows = os.path.dirname(os.path.dirname(here))
    own = {normalise(os.path.basename(p)) for kind in ("features", "archive")
           for p in glob.glob(os.path.join(workflows, kind, "*"))}
    names = set()
    for folder in os.listdir(projects_dir()):
        name = normalise(folder)
        if name.startswith(home):
            name = name[len(home):].strip("-")
        name = re.sub(r"^desktop-projekte-", "", name)
        name = re.sub(r"^dtb-worktrees-(pane-|worker-)?", "", name)
        if name not in GENERIC and name not in ALLOWED and name not in own:
            names.add(name)
    return names


def datenschutz(files):
    names = other_projects()
    if not names or not files:
        sys.exit("FEHLER: keine Projektnamen gelesen oder keine Datei angegeben")
    hits = 0
    for path in files:
        with open(path, encoding="utf-8") as fh:
            text = "-" + normalise(fh.read()) + "-"
        hits += sum(text.count(f"-{name}-") for name in names)
    print(f"Geprüft gegen {len(names)} Projektnamen")
    print(f"Treffer: {hits}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    mode, args = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    if mode == "messen":
        messen(args)
    elif mode == "datenschutz":
        datenschutz(args)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()

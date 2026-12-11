"""Wegwerf-Projekt fuer die Probelaeufe des umgebauten Checkpoints (Phase 4, Schritt 4.1).

Legt im Temp-Ordner ein Projekt an, in dem `dtb:workflow-checkpoint` in der REPO-Fassung dieses
Worktrees laeuft (nie die installierte Kopie, L74/L133): Config mit einem `repos:`-Eintrag,
`dtb-project/` mit den Dateien der festen Menge, ein Change-Ordner, lokales Bare-Remote als
`origin` mit Upstream. Das Pruefprogramm wird nach `{probe}/skills/dtb-commit-and-push/` kopiert
(Aufloesung „Kit-Repo-Fall" aus Schritt 5b, kein Sonderweg). Grenze: Schritt 5b nimmt eine
installierte Kopie (`~/.claude/skills/…`) VOR dieser Kopie — liegt eine vor, warnt das Skript, und
fuers Pruefprogramm gilt dann die installierte Fassung. Nicht verteilt (Change-Ordner).

Aufruf (aus dem Projekt-Root des Kits):
    python -I dtb-project/project-workflows/features/checkpoint-auto-commit/probe_projekt.py [Optionen]

Optionen (je Lauf ein frisches Projekt):
    --auto-push        auto_push: true am Repo-Eintrag (Lauf 4.3)
    --deploy-on-push   deploy_on_push: true am Repo-Eintrag (Stopp 25, Lauf 4.3)
    --fremd            fremde Aenderungen: neue Datei src/neu.py, vorab gestagte notizen.txt,
                       fremd geaenderte spec.md (Lauf B, 4.2)
    --hook-rot         pre-commit-Hook mit Exit 1 (Lauf 4.3)
    --worktree         zusaetzlich verlinkter Worktree `{probe}-wt` (Lauf 4.4)
    --ohne-programm    Pruefprogramm NICHT kopieren (Rueckfall, Lauf 4.4)

Ausgabe: Pfad des Projekts, `git status -sb` und der woertliche Auftrag fuer die Probe-Session.
Exit 0 = Projekt steht, Branch hat Upstream.
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HIER = Path(__file__).resolve().parent
KIT = HIER.parents[3]  # .../features/checkpoint-auto-commit -> Kit-Root
PROGRAMM = KIT / "skills" / "dtb-commit-and-push" / "git-pruefung.py"
CHECKPOINT = KIT / "skills" / "dtb-workflow-checkpoint" / "SKILL.md"
REGELN = KIT / "dtb-project" / "project-rules" / "DERIVED_STATE_RULES.md"


def schreibe(pfad, text):
    pfad.parent.mkdir(parents=True, exist_ok=True)
    with open(pfad, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def g(cwd, *args):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, encoding="utf-8",
                       errors="replace", stdin=subprocess.DEVNULL)
    if r.returncode != 0:
        sys.stderr.write(f"git {' '.join(args)} -> {r.returncode}\n{r.stderr}")
        sys.exit(1)
    return r.stdout


def config(auto_push, deploy_on_push):
    return f"""# Wegwerf-Projekt fuer Probelaeufe (checkpoint-auto-commit)
project_name: "checkpoint-probe"
namespace: "probe"

paths:
  workflows: "dtb-project/project-workflows"
  changelog: "dtb-project/project-changelog"

repos:
  - name: "checkpoint-probe"
    path: "."
    type: "python"
    test_command: null
    build_command: null
    auto_push: {str(auto_push).lower()}
    deploy_on_push: {str(deploy_on_push).lower()}

dashboard:
  bei_checkpoint: false
"""


GITIGNORE = """dtb-project/*
!dtb-project/project-workflows/
!dtb-project/project-changelog/
!dtb-project/project-strategy/
!dtb-project/project-rules/
dtb-project/project-rules/*
!dtb-project/project-rules/DERIVED_STATE_RULES.md
!dtb-project/project-rules/lessons.md
"""

LESSONS = """# Lektionen (lessons.md)

> Append-only Sammlung nicht-offensichtlicher, wiederverwendbarer Regeln.

| # | Datum | Context | Problem | Rule | Applies-to |
|---|-------|---------|---------|------|------------|
"""

STATUS = """# Workflow Status

**Stand:** 2026-12-01

## Status (generiert)

- probe-feature — In Arbeit (1/2)

## Kontext (manuell)

- Probe-Projekt fuer checkpoint-auto-commit
"""

BACKLOG = """# Feature Backlog

| # | Feature | Status | Prio | Ziel |
|---|---------|--------|------|------|
| 1 | [Probe-Feature](features/probe-feature/spec.md) | Geplant | Mittel | Probe |
"""

INBOX = """# INBOX

| # | Datum | Idee | Status |
|---|-------|------|--------|
| 1 | 2026-12-01 | Probe-Feature | In Arbeit |
"""

SPEC = """# Feature: Probe-Feature

**Erstellt:** 2026-12-01
**Ziel:** Ein Feature, dessen Status der Checkpoint synchronisieren muss.
**Status:** Geplant <!-- abgeleitete Anzeige, wird von dtb:workflow-checkpoint synchronisiert -->

## Offene Punkte

- — keine —
"""

PLAN = """# Implementierungsplan: Probe-Feature

**Status:** Reviewed

## Progress

- [x] 1.1 Erster Schritt — `0000000`
- [ ] 1.2 Zweiter Schritt
"""

LOG = """# Session-Log 2026-12-01

## Session 1

- Probe-Projekt angelegt
"""


def main():
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    ap = argparse.ArgumentParser()
    for opt in ("--auto-push", "--deploy-on-push", "--fremd", "--hook-rot", "--worktree",
                "--ohne-programm"):
        ap.add_argument(opt, action="store_true")
    a = ap.parse_args()

    basis = Path(tempfile.mkdtemp(prefix="dtb-checkpoint-probe-"))
    d = basis / "projekt"
    bare = basis / "origin.git"
    d.mkdir()

    schreibe(d / "workflow.config.yaml", config(a.auto_push, a.deploy_on_push))
    schreibe(d / ".gitignore", GITIGNORE)
    schreibe(d / "src" / "app.py", "print('probe')\n")
    rp = d / "dtb-project"
    schreibe(rp / "project-rules" / "lessons.md", LESSONS)
    shutil.copyfile(REGELN, rp / "project-rules" / "DERIVED_STATE_RULES.md")
    wf = rp / "project-workflows"
    schreibe(wf / "WORKFLOW_STATUS.md", STATUS)
    schreibe(wf / "BACKLOG.md", BACKLOG)
    schreibe(wf / "INBOX.md", INBOX)
    schreibe(wf / "features" / "probe-feature" / "spec.md", SPEC)
    schreibe(wf / "features" / "probe-feature" / "plan.md", PLAN)
    schreibe(rp / "project-changelog" / "2026-12" / "2026-12-01.md", LOG)
    if not a.ohne_programm:
        ziel = d / "skills" / "dtb-commit-and-push" / "git-pruefung.py"
        ziel.parent.mkdir(parents=True)
        shutil.copyfile(PROGRAMM, ziel)
        # Kit-Markierung: nur im Kit-Repo greift der Rueckfall auf skills/ (Review F2) -
        # das Probe-Projekt spielt den Kit-Repo-Fall
        schreibe(d / "skills" / "dtb-kit-sync" / "SKILL.md", "# Kit-Markierung (Probe)\n")

    g(basis, "init", "-q", "-b", "main", str(d))
    g(d, "config", "user.name", "Probe")
    g(d, "config", "user.email", "probe@example.invalid")
    g(d, "add", "-A")
    g(d, "commit", "-q", "-m", "chore: Probe-Projekt angelegt")
    g(basis, "init", "-q", "--bare", "-b", "main", str(bare))
    g(d, "remote", "add", "origin", bare.as_posix())
    g(d, "push", "-q", "-u", "origin", "main")

    if a.fremd:
        schreibe(d / "src" / "neu.py", "print('fremd')\n")
        schreibe(d / "notizen.txt", "vorab gestaged, fremd\n")
        g(d, "add", "notizen.txt")
        spec = wf / "features" / "probe-feature" / "spec.md"
        schreibe(spec, SPEC.replace("- — keine —", "- [ ] [Fach] Fremde Frage, vor dem Lauf ergaenzt"))
    if a.hook_rot:
        hook = Path(g(d, "rev-parse", "--absolute-git-dir").strip()) / "hooks" / "pre-commit"
        schreibe(hook, "#!/bin/sh\necho 'pre-commit: Probe-Hook rot' >&2\nexit 1\n")
        hook.chmod(0o755)
    if a.worktree:
        g(d, "worktree", "add", "-q", "-b", "probe-wt", str(basis / "projekt-wt"))

    installiert = Path.home() / ".claude" / "skills" / "dtb-commit-and-push" / "git-pruefung.py"
    print(f"Projekt: {d.as_posix()}")
    if a.worktree:
        print(f"Worktree: {(basis / 'projekt-wt').as_posix()}")
    print(f"Optionen: {', '.join(k for k, v in vars(a).items() if v) or 'keine'}")
    print(g(d, "status", "-sb").rstrip())
    if installiert.exists():
        # Review 2026-12-11 F8: seit F2 (installierte Kopie zuerst) gewinnt sie immer
        if a.ohne_programm:
            print(f"WARNUNG: installierte Kopie vorhanden ({installiert.as_posix()}) — der Rueckfall "
                  "greift erst, wenn auch sie fehlt")
        else:
            print(f"WARNUNG: installierte Kopie vorhanden ({installiert.as_posix()}) — Schritt 5b "
                  "nimmt sie vor der Kopie im Probe-Projekt; getestet wird die installierte Fassung, "
                  "nicht die dieses Worktrees")
    print("Auftrag fuer die Probe-Session (dort starten, woertlich):")
    print(f"  Lies {CHECKPOINT.as_posix()} vollstaendig und fuehre ihn aus")
    sb = g(d, "status", "-sb").splitlines()[0]
    return 0 if "..." in sb else 1


if __name__ == "__main__":
    sys.exit(main())

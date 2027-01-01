"""Probe zu Schritt 2.1: Nennt jeder gekuerzte Anker-Hinweis noch alle Leser des alten?

Aufruf vom Repo-Root:  python {dieser Pfad}
Alt = Stand BASE aus Git, Neu = Arbeitsbaum. Zuordnung ueber Abschnitt und Platz des
Zitat-Blocks im Abschnitt, nie ueber Zeilennummern im neuen Stand.
Exit 0 = alle 26 Hinweise gefunden und kein Leser verloren, sonst 1.
"""

import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")

BASE = "d8ab8ed"
# Skill -> Zeilen, in denen ein Anker-Hinweis beginnt (Stand BASE)
HINTS = {
    "dtb-feature-discover": (215,),
    "dtb-feature-plan": (50, 126, 185, 401),
    "dtb-impl-plan": (30, 66, 100, 209, 281),
    "dtb-idea": (78,),
    "dtb-idea-review": (146,),
    "dtb-idea-triage": (806,),
    "dtb-lesson": (112, 155, 176),
    "dtb-open-question": (107, 132, 166),
    "dtb-project-dashboard": (30, 248),
    "dtb-worker": (73, 189, 274, 470),
    "dtb-workflow-next": (185,),
}
EXPECTED = 26


def quote_blocks(text):
    """Zitat-Bloecke als (Abschnitt, Platz im Abschnitt, erste Zeile, letzte Zeile, Text)."""
    lines = text.replace("\r\n", "\n").split("\n")
    blocks, section, seen, place, fence, start = [], "", {}, 0, False, None
    for number, line in enumerate(lines + [""], 1):
        quoted = bool(re.match(r"[ \t]*>", line)) and not fence
        if start is not None and not quoted:
            blocks.append((section, place, start, number - 1, "\n".join(lines[start - 1:number - 1])))
            place, start = place + 1, None
        if quoted and start is None:
            start = number
        if re.match(r"[ \t]*(```|~~~)", line):
            fence = not fence
        elif not fence and re.match(r"#{1,6} ", line):
            seen[line] = seen.get(line, 0) + 1
            section, place = (line, seen[line]), 0
    return blocks


def readers(text, skills):
    """Genannte Skills; ohne Praefix zaehlen nur Namen mit Bindestrich ('worker' ist auch ein Wort)."""
    found = set()
    for skill in skills:
        name = re.escape(skill[4:])
        prefix = r"(?:dtb[:-])?" if "-" in name else r"dtb[:-]"
        if re.search(rf"(?<![\w-]){prefix}{name}(?![\w-])", text):
            found.add(skill)
    return found


def main():
    skills = [entry for entry in os.listdir("skills") if entry.startswith("dtb-")]
    count, lost = 0, 0
    for skill, starts in HINTS.items():
        path = f"skills/{skill}/SKILL.md"
        old = subprocess.run(["git", "show", f"{BASE}:{path}"], capture_output=True, check=True).stdout.decode("utf-8")
        with open(path, "rb") as handle:
            new = {(block[0], block[1]): block[4] for block in quote_blocks(handle.read().decode("utf-8"))}
        for start in starts:
            hit = [block for block in quote_blocks(old) if block[2] == start]
            if not hit:
                print(f"NICHT GEFUNDEN {path}:{start} in {BASE}")
                continue
            count += 1
            section, place, _, _, text = hit[0]
            before = readers(text, skills)
            if not before:
                print(f"KEIN LESER {path}:{start} in {BASE}")
                lost += 1
            for name in sorted(before - readers(new.get((section, place), ""), skills)):
                print(f"VERLOREN {path} {section[0]}: {name}")
                lost += 1
    print(f"{count} Hinweise, {lost} verlorene Leser")
    return 0 if count == EXPECTED and lost == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

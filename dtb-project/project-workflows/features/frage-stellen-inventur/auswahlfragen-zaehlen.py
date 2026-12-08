"""Purpose: count how often a person just confirmed the proposal at a question point of the dtb chain.
Usage:   python auswahlfragen-zaehlen.py "<folder>[;<folder>...]" [dtb:skill ...]
         Each <folder> is a path or a folder name below ~/.claude/projects; skills listed after it
         get a per-question-header breakdown. Read-only, standard library only.
Counts:  per AskUserQuestion call whether the answer was the first option (= the proposal), another
         option, free text or missing, attributed to the dtb skill started last in that session;
         plus short text confirmations ("weiter", "ja", "ok", "passt") per skill.
"""
import collections
import glob
import json
import os
import re
import sys

if len(sys.argv) < 2:
    sys.exit(__doc__)
PROJECTS = os.path.expanduser(os.path.join("~", ".claude", "projects"))


def resolve(folder):
    """Accept a path, or a folder name below ~/.claude/projects."""
    return folder if os.path.isdir(folder) else os.path.join(PROJECTS, folder)


roots = [resolve(r) for r in sys.argv[1].split(";") if r]
missing = [r for r in roots if not os.path.isdir(r)]
if missing:
    sys.exit("Ordner nicht gefunden (Werkzeug-Fehlschlag, kein Befund): " + "; ".join(missing))
files = sorted(f for r in roots for f in glob.glob(os.path.join(r, "*.jsonl")))
if not files:
    sys.exit("Keine *.jsonl-Dateien gefunden (Werkzeug-Fehlschlag, kein Befund).")
CMD = re.compile(r"<command-name>/?(dtb[:\-][a-z\-]+)</command-name>")
SHORT = {"weiter", "ja", "ok", "passt", "j", "ja.", "weiter.", "ja, weiter", "ok, weiter"}

stats = collections.defaultdict(lambda: collections.Counter())
samples = collections.defaultdict(list)
short_text = collections.Counter()
ts_min, ts_max = None, None
n_files = 0


def norm_skill(s):
    return s.replace("dtb-", "dtb:")


for path in files:
    n_files += 1
    skill = "(kein dtb-Skill)"
    pending = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                rec = json.loads(line)
            except Exception:
                continue
            ts = rec.get("timestamp")
            if ts:
                ts_min = ts if ts_min is None or ts < ts_min else ts_min
                ts_max = ts if ts_max is None or ts > ts_max else ts_max
            msg = rec.get("message") or {}
            content = msg.get("content")
            if isinstance(content, str):
                m = CMD.search(content)
                if m:
                    skill = norm_skill(m.group(1))
                elif rec.get("type") == "user":
                    t = content.strip().lower()
                    if t in SHORT:
                        short_text[skill] += 1
                continue
            if not isinstance(content, list):
                continue
            for part in content:
                if not isinstance(part, dict):
                    continue
                ptype = part.get("type")
                if ptype == "text" and rec.get("type") == "user":
                    txt = part.get("text", "")
                    m = CMD.search(txt)
                    if m:
                        skill = norm_skill(m.group(1))
                    elif txt.strip().lower() in SHORT:
                        short_text[skill] += 1
                elif ptype == "tool_use":
                    if part.get("name") == "Skill":
                        s = (part.get("input") or {}).get("skill", "")
                        if s.startswith("dtb"):
                            skill = norm_skill(s)
                    elif part.get("name") == "AskUserQuestion":
                        pending[part.get("id")] = (skill, (part.get("input") or {}).get("questions") or [])
                elif ptype == "tool_result" and part.get("tool_use_id") in pending:
                    sk, questions = pending.pop(part["tool_use_id"])
                    res = rec.get("toolUseResult")
                    answers = res.get("answers") if isinstance(res, dict) else None
                    raw = part.get("content")
                    if isinstance(raw, list):
                        raw = " ".join(p.get("text", "") for p in raw if isinstance(p, dict))
                    raw = raw or ""
                    for q in questions:
                        qtext = q.get("question", "")
                        opts = [o.get("label", "") for o in (q.get("options") or [])]
                        ans = None
                        if isinstance(answers, dict):
                            ans = answers.get(qtext)
                        if ans is None:
                            m = re.search(re.escape(qtext) + r'"\s*=\s*"([^"]*)"', raw)
                            ans = m.group(1) if m else None
                        stats[sk]["fragen"] += 1
                        if ans is None:
                            stats[sk]["ohne_antwort"] += 1
                            kind = "?"
                        elif opts and ans.strip() == opts[0].strip():
                            stats[sk]["erste_option"] += 1
                            kind = "1"
                        elif ans.strip() in [o.strip() for o in opts]:
                            stats[sk]["andere_option"] += 1
                            kind = "n"
                        else:
                            stats[sk]["freitext"] += 1
                            kind = "f"
                        if len(samples[sk]) < 60:
                            samples[sk].append((kind, q.get("header", ""), qtext[:90], (opts[0] if opts else "")[:40], (ans or "")[:50]))

print(f"Dateien: {n_files}  Zeitraum: {ts_min} bis {ts_max}")
print("\nSkill | Fragen | erste Option | andere Option | Freitext | ohne Antwort | Kurz-Bestaetigung als Text")
for sk, c in sorted(stats.items(), key=lambda kv: -kv[1]["fragen"]):
    print(f"{sk} | {c['fragen']} | {c['erste_option']} | {c['andere_option']} | {c['freitext']} | {c['ohne_antwort']} | {short_text.get(sk, 0)}")
print("\nKurz-Bestaetigungen als Text je Skill:", dict(short_text))
if len(sys.argv) > 2:
    for sk in sys.argv[2:]:
        print(f"\n== {sk}")
        agg = collections.Counter()
        for kind, header, q, o, a in samples.get(sk, []):
            agg[(header, kind)] += 1
        for (header, kind), n in sorted(agg.items()):
            print(f"  {header!r} [{kind}] x{n}")

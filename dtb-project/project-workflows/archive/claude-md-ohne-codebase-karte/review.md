# Review-Snapshot: claude-md-ohne-codebase-karte
Scope: CLAUDE.md, skills/dtb-project-health/SKILL.md, skills/dtb-project-init/SKILL.md (+ plan.md, nicht bewertet) · Geprueft bis: `936a34a` · Datum: 2026-11-30
Gesamt-Verdikt: NEEDS ATTENTION

## Verdikt-Achsen

| Achse | Verdikt |
|-------|---------|
| Plan Adherence | PASS |
| Scope Discipline | PASS |
| Safety & Quality | WARNING |
| Architecture | WARNING |
| Pattern Consistency | WARNING |
| Rules | uebersprungen |

## Findings
### F1 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-project-health/SKILL.md:192 — Grenze mehrdeutig: zwischen 15 361 und 15 411 B zeigt Check 6 „15,0 KB", ✅/⚠️ offen; weicht ohne Grund vom KB-Kanon der Lektions-Skills ab (abgerundet, ≥)
Fix: Vergleich auf Bytes (bis 15 360 B → ✅, darueber → ⚠️), Anzeige KB mit einer Nachkommastelle; Halbsatz, dass dies bewusst keine Lektions-Schwelle ist
Decision: FIXED

### F2 — Safety & Quality — [S:Mittel × I:Niedrig]
skills/dtb-project-health/SKILL.md:339 — Report-Format hat keine Form fuer „Datei fehlt"
Fix: `- ✅/⚠️ Root: {{N} KB (Limit: 15) / keine Root-CLAUDE.md}`
Decision: FIXED

### F3 — Architecture — [S:Niedrig × I:Mittel]
skills/dtb-project-init/SKILL.md:251 — „Details gehoeren in Sub-CLAUDE.md" laedt ein, die Karte eine Ebene tiefer zu verschieben (Check 6 misst Sub-CLAUDE.md nicht)
Fix: „…, nicht hier — der Leitsatz gilt dort genauso"
Decision: FIXED

### F4 — Pattern Consistency — [S:Niedrig × I:Mittel]
CLAUDE.md:59 — Verweis-Satz zeigt nur auf die Frontmatter, die Fundorte liegen im Skill-Body
Fix: „Details je Skill stehen in `skills/dtb-<name>/SKILL.md`, Übersicht: `/dtb:pipeline-graph`."
Decision: FIXED

### F5 — Pattern Consistency — [S:Niedrig × I:Mittel]
skills/dtb-project-health/SKILL.md:189 — „die einzige Stelle, an der die Zahl steht", die Report-Zeile wiederholt `(Limit: 15)`
Fix: „die einzige Datei, in der die Zahl steht"
Decision: FIXED

### F6 — Architecture — [S:Niedrig × I:Niedrig]
CLAUDE.md:59 — Datums-Verbot gilt nur fuer Skill Categories, nicht fuer die ganze Datei
Fix: „kein Datum" → „kein Datum (gilt für die ganze Datei)"
Decision: FIXED

### F7 — Pattern Consistency — [S:Niedrig × I:Niedrig]
CLAUDE.md:64 — `task` unter „Bug workflow", laut description eine operative Aufgabe
Fix: Kategorie „Bug & task workflow"
Decision: FIXED

### F8 — Architecture — [S:Niedrig × I:Niedrig]
skills/dtb-project-init/SKILL.md:248 — Vorlage verweist per Nummer auf „Check 6"
Fix: „(Check 6)" streichen
Decision: FIXED

### F9 — Pattern Consistency — [S:Niedrig × I:Niedrig]
CLAUDE.md:59 — „Übersicht" (Umlaut) und „Erlaeuterung" (ASCII) im selben Satz
Fix: „Erläuterung"
Decision: FIXED

### F10 — Safety & Quality — [S:Niedrig × I:Niedrig]
CLAUDE.md:47 — Satzfragment „…never a copy); without asking — step 0…"
Fix: „…never a copy), without asking — step 0…"
Decision: FIXED

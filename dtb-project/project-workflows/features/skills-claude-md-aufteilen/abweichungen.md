# Abweichungen vom wörtlichen Umzug

Jede alte Zeile von `skills/CLAUDE.md` (Stand `aa2f9ef`), die auf den Seiten nicht wörtlich steht.
`vergleich.py` liest diese Datei; die Form `ALT:`, `NEU:`, `GRUND:` am Zeilenanfang ist fest.

## Bezüge über die Seitengrenze (Phase 1)

Alte Zeile 56

```
ALT: template below, "In Worktrees") and compares each with its reference. **A new structure check needs one
NEU: template in [parallele-sessions.md](parallele-sessions.md), "In Worktrees") and compares each with its reference. **A new structure check needs one
GRUND: die Vorlage liegt jetzt auf einer anderen Seite
```

Alte Zeile 60

```
ALT: still fits its reader stays manual work („Kopplungs-Hinweise" below).
NEU: still fits its reader stays manual work („Kopplungs-Hinweise" in [mechanik-regeln.md](mechanik-regeln.md)).
GRUND: der Abschnitt liegt jetzt auf einer anderen Seite
```

Alte Zeile 228

```
ALT: > Laufzeit-Regeln veralten — genau der Praxisfall 2026-07-30/31 weiter unten.
NEU: > Laufzeit-Regeln veralten — genau der Praxisfall 2026-07-30/31 in [mechanik-regeln.md](mechanik-regeln.md).
GRUND: der Praxisfall liegt jetzt auf einer anderen Seite
```

Alte Zeile 247

```
ALT: waeren Wartungsschuld (Kopplungs-Regel unten in den Mechanik-Regeln). Jeder Skill fuellt dieses
NEU: waeren Wartungsschuld (Kopplungs-Regel in [mechanik-regeln.md](mechanik-regeln.md)). Jeder Skill fuellt dieses
GRUND: die Regel liegt jetzt auf einer anderen Seite
```

Alte Zeile 375

```
ALT: Wer hier eine Zeile aendert, zieht `Heute` der F-Zeilen mit demselben Schluessel mit (unten:
NEU: Wer hier eine Zeile aendert, zieht `Heute` der F-Zeilen mit demselben Schluessel mit ([frage-stellen.md](frage-stellen.md):
GRUND: die Tabelle liegt jetzt auf einer anderen Seite
```

Alte Zeile 412

```
ALT: Laufzeit-Pfad. **Spiegel-Verifikation** (Kopplungsregel unten): Grep auf die festen Zeilen ueber
NEU: Laufzeit-Pfad. **Spiegel-Verifikation** (Kopplungsregel in [mechanik-regeln.md](mechanik-regeln.md)): Grep auf die festen Zeilen ueber
GRUND: die Regel liegt jetzt auf einer anderen Seite
```

Alte Zeile 417

```
ALT: Ergaenzt die Veto-Form um die Frage, **wer** an einer Frage-Stelle kuenftig antwortet. Wie oben:
NEU: Ergaenzt die Veto-Form um die Frage, **wer** an einer Frage-Stelle kuenftig antwortet. Wie in [rueckfragen-defaults.md](rueckfragen-defaults.md):
GRUND: der Bezug liegt jetzt auf einer anderen Seite
```

Alte Zeile 426

```
ALT: (3) Braucht er ein Urteil des Menschen ueber das „Was"? Das Abgrenzungskriterium oben gilt weiter
NEU: (3) Braucht er ein Urteil des Menschen ueber das „Was"? Das Abgrenzungskriterium in [rueckfragen-defaults.md](rueckfragen-defaults.md) gilt weiter
GRUND: das Kriterium liegt jetzt auf einer anderen Seite
```

Alte Zeile 436

```
ALT:   und `Sammelliste` wie oben in „Die vier Formen". `Ziel` nennt die Klasse.
NEU:   und `Sammelliste` wie in [rueckfragen-defaults.md](rueckfragen-defaults.md) → „Die vier Formen". `Ziel` nennt die Klasse.
GRUND: der Abschnitt liegt jetzt auf einer anderen Seite
```

Alte Zeile 446

```
ALT: - **Vorrang:** Fuer die Form heute gilt die „Verbindliche Zuordnung (v1)" oben (Schluessel in
NEU: - **Vorrang:** Fuer die Form heute gilt die „Verbindliche Zuordnung (v1)" in [rueckfragen-defaults.md](rueckfragen-defaults.md) (Schluessel in
GRUND: die Tabelle liegt jetzt auf einer anderen Seite
```

Alte Zeile 589

```
ALT: **Schreibgrenzen-Regel** (naechste Sektion) — dort ist sie kanonisch formuliert.
NEU: **Schreibgrenzen-Regel** ([parallele-sessions.md](parallele-sessions.md)) — dort ist sie kanonisch formuliert.
GRUND: der Abschnitt liegt jetzt auf einer anderen Seite
```

## Neue Lint-Regeln im Absatz „Machine check" (Phase 2)

Alte Zeile 46, aufgeteilt; dazwischen steht neuer Text

```
ALT: `Bash` rule reads `SKILL.md` and parts together, `$0`–`$9` only `SKILL.md` (see „Skill aufteilen"). Whoever changes a rule in this
NEU: `Bash` rule reads `SKILL.md` and parts together, `$0`–`$9` only `SKILL.md` (see „Skill aufteilen"). **Author guide**
NEU: on a page, a page the entry does not link directly, and pages without the entry are errors. Whoever changes a rule in this
GRUND: die fünf neuen Lint-Regeln sind im selben Absatz beschrieben
```

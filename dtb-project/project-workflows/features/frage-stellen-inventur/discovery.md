# Discovery: Frage-Stellen-Inventur
<!-- resume: done -->

**Erstellt:** 2026-12-03
**Idee-Referenz:** Inbox #239 — "Workflow-Kette Schritt für Schritt auf Automatisierbarkeit untersuchen — ein „Antwortgeber" für jede Frage-Stelle"
**Status:** Abgeschlossen

---

## Betroffene Module

| Pfad | Beschreibung |
|------|-------------|
| dtb-project/project-workflows/features/frage-stellen-inventur/inventur.md | Vorarbeit: 41 Frage-Stellen mit Klasse und Beleg, empfohlene Reihenfolge |
| dtb-project/project-workflows/features/frage-stellen-inventur/auswahlfragen-zaehlen.py | Zählskript (nur lesend), Belegquelle |
| skills/CLAUDE.md | Kanon „Rueckfragen-Defaults (Veto-Form)" (Z1–Z17): Ziel der Drei-Klassen-Einstufung; „Autonomie-Regel (dtb:worker)" berührt bei Reihenfolge-Schritt 4 |
| skills/dtb-idea/SKILL.md | Frage-Stellen 1–2 |
| skills/dtb-idea-review/SKILL.md | Frage-Stellen 3–5 |
| skills/dtb-feature-discover/SKILL.md | Frage-Stellen 6–11; Ort einer möglichen Spec-Freigabe |
| skills/dtb-feature-plan/SKILL.md | Frage-Stellen 11–13; Punkt 8a als Muster „per Referenz" |
| skills/dtb-impl-plan/SKILL.md | Frage-Stellen 13–15 |
| skills/dtb-plan-review/SKILL.md | Frage-Stellen 14, 16–18 |
| skills/dtb-implement/SKILL.md | Frage-Stellen 19–24; „Kein autonomer Durchlauf" |
| skills/dtb-impl-review/SKILL.md | Frage-Stellen 25–29 |
| skills/dtb-workflow-checkpoint/SKILL.md | Frage-Stellen 30, 35–37 |
| skills/dtb-kit-sync/SKILL.md | Frage-Stellen 32–34 |
| skills/dtb-commit-and-push/SKILL.md | Frage-Stellen 38–40 |
| skills/dtb-archive/SKILL.md | Frage-Stelle 41 |
| skills/dtb-worker/SKILL.md | Frage-Stelle 31 (Merge-Folge der Worker-Schiene) |
| dtb-project/project-workflows/archive/rueckfragen-erhebung/ | Vorläufer: Erhebung Discovery bis impl-review |
| dtb-project/project-workflows/archive/rueckfragen-defaults/ | Vorläufer: Veto-Form-Umbau |
| dtb-project/project-workflows/INBOX.md | Nachbar-Ideen #98, #180, #182, #199, #231, #232, #238; Ziel der neuen Einträge |

---

## Anforderungen

### Scope
**Enthalten:**
- **Einstufung in den Kanon:** Die Drei-Klassen-Einstufung (Code entscheidet / kleines Modell urteilt / wartet auf den Menschen) aus `inventur.md` wird als feste Regel in `skills/CLAUDE.md` aufgenommen (beim Kanon „Rueckfragen-Defaults"); jede Frage-Stelle der Kette trägt danach eine Klasse mit Grund — auch künftige Stellen in neuen Skills.
- **Lücken als neue INBOX-Einträge:** Die Schritte der empfohlenen Reihenfolge ohne eigenen Eintrag werden erfasst — (2) `implement`: Commit-Message und Staging als stille Anzeige; (4, Rest) Manual-Gate gebündelt am Ende samt Änderung der Autonomie-Regel (der Teil „prüfbare Kriterien zu Automated" liegt bei #232); (6) Spec-Freigabe als ein Ja am Ende der Discovery.

**Nicht enthalten:**
- Kein Umbau einzelner Frage-Stellen in den Skills — die Umsetzung läuft je Lücke als eigener Change.
- Keine Umsetzung der schon erfassten Schritte: #199, #238 (Abschluss in Code), #180 (`impl-review`), #232, #231/#99 (Eval-Set, kleines Modell).

### Gewuenschtes Verhalten
- **Eigener Abschnitt** „Drei Klassen je Frage-Stelle" in `skills/CLAUDE.md`, bei den „Rueckfragen-Defaults (Veto-Form)" und nach deren Muster (Autoren-Doku und Prüfgrundlage, kein Laufzeit-Pfad): die drei Prüffragen, die drei Klassen, die Tabelle Frage-Stelle → Klasse → Grund.
- **Stellen über Schritt-Namen benennen** (Skill · Schritt/Stelle), nicht über Zeilennummern — Zeilennummern verschieben sich bei jeder Skill-Änderung.
- **Autoren-Pflicht:** Jede neue Frage-Stelle in einem Skill bekommt eine Klasse mit Grund; ohne Klasse ist sie unvollständig.
- **Zwei Angaben je Stelle — „heute" und „Ziel (mit Bedingung)":** Die Klasse ist ein Ziel, kein Ist-Stand. Beispiel Kleinfall-Weiche (Fast-Track ja/nein): heute Mensch (Kanon Z5 „bewusst beim Menschen" bleibt gültig), Ziel kleines Modell, Bedingung: Eval-Set (#231) belegt das Urteil. Bis die Bedingung erfüllt ist, ändert sich am Verhalten nichts — so widersprechen sich Notiz und bestehender Kanon nicht.

### Randfaelle
- **Unsichere Einstufung:** Passt eine Stelle in keine Klasse eindeutig, gilt „wartet auf den Menschen" (Regel der Idee: alles Unsichere wartet).
- **Nicht untersuchte Skills:** Die Tabelle deckt die untersuchte Kette ab (`idea` bis `archive`, 12 Skills). `feature-fast`, `task`, `bug-report`, `debug-plan`, `worker`, `pane-start`, `lesson-curate` stehen ausdrücklich als „noch nicht eingestuft" im Abschnitt und bekommen ihre Klasse, wenn sie das nächste Mal geändert werden.
- **Stelle ändert sich später:** Der Change, der eine Frage-Stelle umbaut oder streicht, pflegt ihre Tabellenzeile mit (Beispiel: „Committen & pushen" entfällt mit #199).
- **INBOX-Einträge aus dem Worktree:** Diese Session beschreibt `INBOX.md` nicht (Teil-Guard). Der Wortlaut der drei neuen Einträge liegt im Change-Ordner; der Orchestrator trägt sie über den Hand-off ein.

### Einschraenkungen
- **Kein Skill ändert sich:** Der Abschnitt ist Autoren-Doku. Installierte Skills lesen `skills/CLAUDE.md` nicht (Laufzeit-Autarkie) — kein Verhalten ändert sich, nichts wird verteilt, `scripts/lint-skills.py` ist nicht betroffen.
- **Bestehende Regeln bleiben gültig:** Das Abgrenzungskriterium „Ruecknahmekosten der Folge" und die Liste „Bewusst beim Menschen" gelten als Stand „heute" weiter; die drei Prüffragen ergänzen sie, sie ersetzen nichts. Die Autonomie-Regel bleibt unverändert.
- **Tabelle bleibt knapp:** `skills/CLAUDE.md` hat bereits 684 Zeilen. Eine Zeile je Stelle, gleichartige Stellen zusammengefasst; Belege und Zählweise bleiben in `inventur.md`, der Abschnitt verweist darauf.
- **Klasse ist ein Urteil, keine Messung:** Das steht so im Abschnitt, mit Datum und Stand der Inventur (2026-12-02, Commit `563e353`).

### Integrationspunkte
- **Zwei Dateien ändern sich:** `skills/CLAUDE.md` (neuer Abschnitt) und die Haupt-`CLAUDE.md` des Kits (die Zeile „Rückfragen ohne Informationsgewinn …" unter „Conventions When Editing Skills" bekommt einen Halbsatz mit Verweis auf den neuen Abschnitt).
- **Verweis auf die Inventur zeigt auf den Archiv-Ort** (`archive/frage-stellen-inventur/inventur.md`), weil der Change-Ordner nach der Abnahme dorthin wandert.
- **Veralteten Pfad mitkorrigieren:** Der Kanon „Rueckfragen-Defaults" verweist noch auf `features/rueckfragen-erhebung/erhebung.md`; der Ordner liegt seit der Archivierung unter `archive/rueckfragen-erhebung/`. Die eine Zeile wird im selben Zug berichtigt.
- **Zählskript** `auswahlfragen-zaehlen.py` bleibt im Change-Ordner und wandert mit ins Archiv — kein Kit-Bestandteil, kein Umzug nach `scripts/`.
- **Nachbar-Ideen bleiben unverändert:** Die INBOX-Einträge #199, #238, #180, #232, #231 werden nicht angefasst; ihre späteren Changes lesen die Tabelle und pflegen ihre Zeile.
- **Externe Abhängigkeiten:** keine.

---

## Abhaengigkeiten

- Keine Konflikte oder Überschneidungen mit bestehenden Change-Ordnern (`features/` enthält nur diesen Change).
- Berührung mit INBOX-Ideen, ohne Abhängigkeit: #199, #238, #180, #232, #231 setzen die empfohlene Reihenfolge um; ihre Changes pflegen später die Tabellenzeile der Stelle, die sie umbauen. Dieser Change setzt keinen davon voraus.
- Vorläufer (archiviert): `rueckfragen-erhebung`, `rueckfragen-defaults` — der neue Abschnitt ergänzt deren Kanon.

---

## Offene Punkte

- **Nachtrag 2026-12-04 (Festlegung beim Schreiben der Spec):** Die Klasse heißt im Kanon „Modell urteilt" statt „kleines Modell urteilt" — die Größe des Modells bleibt offen und wird erst mit dem Eval-Set (#231) entschieden. Wo diese Discovery „kleines Modell" schreibt, ist diese Klasse gemeint.

- Wie wird die Angabe „heute" je Stelle hergeleitet? `inventur.md` trägt nur die Ziel-Klasse; die Spalte „heute" muss beim Übertragen je Zeile aus dem Kanon (Zuordnung Z1–J, Liste „Bewusst beim Menschen") und dem Skill-Wortlaut abgelesen werden.
- Gibt es neben der Kleinfall-Weiche (Z5) weitere Stellen, bei denen Ziel-Klasse und bestehender Kanon auseinanderliegen? Beim Übertragen alle 41 Zeilen gegen den Kanon abgleichen.
- Wo liegt der Wortlaut der drei neuen INBOX-Einträge im Change-Ordner — eigene Datei oder Abschnitt in `spec.md`?
- Wie wird die Autoren-Pflicht (jede neue Frage-Stelle trägt eine Klasse) geprüft — nur als Regel für `dtb:impl-review` (Dimension Regeln) oder zusätzlich als Punkt in `dtb:project-health`?

---

**Erstellt mit:** `/dtb:feature-discover`

# Discovery: Phasen-Commit mit stiller Anzeige
<!-- resume: done -->

**Erstellt:** 2026-12-27
**Idee-Referenz:** Inbox #242 — "`dtb:implement`: Commit-Message und Staging am Phasen-Ende nur noch als stille Anzeige"
**Status:** Abgeschlossen

---

## Betroffene Module

| Pfad | Beschreibung |
|------|-------------|
| `skills/dtb-implement/SKILL.md` | Phasen-Ende-Ritual (Schritt 4 Punkte 2 bis 7), Touched-Set (Schritt 3 Punkt 5), Multi-Repo (Schritt 5) |
| `skills/CLAUDE.md` | Kanon „Rueckfragen-Defaults (Veto-Form)": Bedienregel, Form-Auflage, Zeilen Z9, Z10, D; Klassentabelle F23, F24 |
| `skills/dtb-workflow-checkpoint/SKILL.md`, `skills/dtb-kit-sync/SKILL.md`, `CLAUDE.md` | nennen die Nutzer des Prüfprogramms `git-pruefung.py`; `dtb:implement` kommt dazu |
| `skills/dtb-commit-and-push/SKILL.md` | Schritt 4 Punkt 3 verweist auf das Bestätigungs-Muster „wie `dtb:implement`" |

---

## Anforderungen

### Scope
**Enthalten:**
- Am Phasen-Ende bleibt genau ein Knopf: das Manual-Gate. Es zeigt Commit-Message und Datei-Liste, das Ja gilt für beides
- Fremde Dateien werden nicht mehr abgefragt, sondern als Zeile angezeigt und nie mitcommittet
- Uncommittete Dateien des eigenen Change-Ordners kommen automatisch in den Phasen-Commit
- Kanon und Klassentabelle ziehen nach
- Prüfung der Dateien auf Zugangsdaten und Größe vor dem Gate (nachgetragen im plan-review 2026-12-27)

**Nicht enthalten:**
- Ein gemeinsames Gate für alle Phasen (Inbox #243)
- Der Bestätigungs-Knopf in `dtb:commit-and-push` (Klassentabelle F39)
- Das Abschluss-Skript nach der Abnahme (Inbox #238)

### Gewuenschtes Verhalten
- Vor dem Gate stehen Datei-Set und Message fest. Der Gate-Block zeigt beides vollständig
- Nach dem Ja wird genau das Gezeigte committet, ohne weitere Frage
- „Korrekturen" nimmt auch Message und Dateien an. Danach erscheint das Gate erneut; die Automated-Kriterien laufen nur neu, wenn sich an der Umsetzung etwas geändert hat
- „Abbrechen" bleibt als vierte Option am Gate: Stopp ohne Commit, mit Wiedereinstiegs-Zeile

### Randfaelle
- **Vorab gestagte fremde Datei:** Beim heutigen Ablauf (`git add` der eigenen Pfade, dann `git commit`) rutscht sie in den Phasen-Commit. Mit Pfadangabe am Commit bleibt sie draußen und gestagt (Probe im Wegwerf-Repo, 2026-12-27)
- **Datei entstand per Bash** (Skript, Verschieben, Löschen): Sie steht nicht im Touched-Set, weil dieses nur Edit/Write erfasst. Bisher fing die Staging-Frage das auf, künftig muss das Touched-Set sie mitführen
- **Geänderte, nicht nur ungetrackte Dateien** im eigenen Change-Ordner gehören ebenfalls ins Set
- **Phase ohne Diff:** Das Gate sagt, dass kein Commit entsteht
- **Nicht ausführbare Kriterien:** Ihre Pflichtzeile steht schon in der gezeigten Message
- **Mehrere Repos:** ein Gate je Phase, darin je eindeutigem Git-Root ein Commit-Block; zwei Config-Einträge können dasselbe Repo meinen

### Einschraenkungen
- Installierte Skills lesen `skills/CLAUDE.md` nicht; alles zur Laufzeit Nötige steht im Skill selbst
- Die Punktnummern 1 bis 11 des Rituals bleiben, weil Kanon und `dtb:commit-and-push` sie zitieren
- Die harten Commit-Regeln (Ritual Punkt 7) sind in `dtb:commit-and-push` Schritt 5 gespiegelt und bleiben inhaltlich unverändert

### Integrationspunkte
- `dtb:workflow-checkpoint` Schritt 5b committet bereits mit Pfadangabe und dient als Vorbild
- Die Klassentabelle nennt für F39 weiter die Form-Auflage „keiner loest einen Commit aus"; der Satz muss erhalten bleiben

---

## Abhaengigkeiten

- Keine Vorbedingung
- Inbox #243 baut auf dem neuen Gate auf und wird danach umgesetzt
- Becken #140 und #220 (eigene Change-Artefakte mitstagen) sind mit diesem Change erledigt; Becken #166 misst denselben Gegenstand

---

## Offene Punkte

- — keine —

---

**Erstellt mit:** /dtb:feature-fast (Fast-Track, Sammelvorlage bestaetigt 2026-12-27)

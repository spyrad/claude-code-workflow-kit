# Discovery: Git-Sperren im Settings-Seed
<!-- resume: done -->

**Erstellt:** 2026-12-23
**Idee-Referenz:** Inbox #229 — "Git-Sperren als `deny`/`ask` im Seed `settings.json` statt nur als Prosa"
**Status:** Abgeschlossen

---

## Betroffene Module

| Pfad | Beschreibung |
|------|-------------|
| `settings.json` | Seed für Zielprojekte; hat heute nur Read-Regeln, keine Git-Regel, kein `ask` |
| `skills/dtb-kit-sync/SKILL.md` | `check` Schritt 6 (Seed-Hinweis) und Report-Format; `settings.json` wird dort bewusst nicht verglichen (Zeile 83, 178, 384) |
| `skills/dtb-commit-and-push/SKILL.md` | Schritt 5 „Commit (harte Sicherheitsregeln)" (ab Zeile 176) und „Wichtig" (Zeile 245) |
| `skills/dtb-implement/SKILL.md` | Ritual Punkt 7 (Zeile 231), gekoppelte Fassung derselben Regeln |
| `skills/dtb-project-init/SKILL.md` | Schritt C beschreibt den Inhalt des Seeds (Zeile 396) |
| `skills/CLAUDE.md` | „Distribution (kit-sync)", Klasse B mit der bisher einzigen Ausnahme |
| `CLAUDE.md` | „Distribution model": `settings.json` „project-owned and not compared" |
| `README.md` | Verzeichnisübersicht nennt `settings.json` (Zeile 130) |

---

## Anforderungen

### Scope
**Enthalten:**
- Sperren (`deny`) für Force-Push, `--no-verify`, `--amend` und `reset --hard`
- Rückfrage (`ask`) für jeden direkten `git push`
- Beide Schreibweisen: `git …` und `git -C {pfad} …`; beide Werkzeuge: Bash und PowerShell
- Hinweis in `kit-sync check`, wenn dem Arbeitsprojekt Git-Sperren fehlen
- Ein Satz zur Sperre in `commit-and-push` und `implement`

**Nicht enthalten:**
- Hook, der den vollen Befehlstext prüft (#45)
- Rechte der Worker (#230)
- Schreibender Zugriff des Kits auf bestehende Settings, weder im Projekt noch im Benutzerordner
- Streichen der Verbote aus den Skill-Texten

### Gewünschtes Verhalten
- Ein gesperrter Befehl wird abgelehnt, bevor er läuft — in jedem Berechtigungsmodus
- Ein direkter `git push` löst eine Rückfrage aus, auch im Auto-Modus
- Push über `git-pruefung.py` (`commit-and-push`, Checkpoint mit `auto_push: true`) läuft ohne
  zusätzliche Rückfrage: Claude ruft das Python-Programm auf, dieses startet `git push` selbst
  (`skills/dtb-commit-and-push/git-pruefung.py:568`); eine Bash-Regel prüft laut Doku nur den
  Befehlstext, den Claude schreibt
- Bestandsprojekte erfahren von fehlenden Sperren über `kit-sync check`; empfohlen wird zuerst der
  einmalige Eintrag von Hand in `~/.claude/settings.json`, weil er alle Projekte abdeckt

### Randfälle
- `git -C {pfad} push` wird von `Bash(git push *)` laut Doku nicht erfasst; die Kit-Skills schreiben
  durchgehend `git -C {root}` → eigene Musterreihe
- Eine Commit-Nachricht, die `--amend` oder `--no-verify` erwähnt, löst die Sperre ebenfalls aus —
  hingenommen, Ausweg `git commit -F <datei>`
- Andere globale Git-Optionen (`git -c … push`), voller Programmpfad und `sh -c '…'` bleiben
  ungesperrt; Force über den Refspec (`+main`) trifft nur die Rückfrage, nicht die Sperre
- Ein Zielprojekt trägt die Regeln nur im Benutzerordner oder in `settings.local.json` → gilt als vorhanden

### Einschränkungen
- `deny` geht vor `ask` geht vor `allow`, über alle Settings-Ebenen; ein `allow` hebt eine Sperre nicht auf
- Laut Doku sind solche Regeln keine Sicherheitsgrenze; die Verbote in den Skills bleiben deshalb stehen
- Der Seed erreicht nur neue Projekte: `project-init` überschreibt eine vorhandene Datei nie

### Integrationspunkte
- `dtb:project-init` Schritt C kopiert den Seed
- `dtb:kit-sync check` Schritt 6 und Report
- `dtb:commit-and-push` Schritt 5 ↔ `dtb:implement` Ritual Punkt 7 (gekoppelte Texte)

---

## Abhängigkeiten

- Etappe 1 der Kit-Landkarte (#259), zusammen mit #232; keine Reihenfolge untereinander
- #199 nennt die `ask`-Regel für `git push` in seinen offenen Punkten — hier mit erledigt
- #238 (Abschluss-Skript): pusht es über das Prüfprogramm, entsteht kein Konflikt mit der Rückfrage

---

## Offene Punkte

- Greifen `Bash(…)`-Regeln für das PowerShell-Werkzeug nicht? Die Doku führt `PowerShell(…)` als eigene
  Form, sagt es aber nicht ausdrücklich → Praxisprobe im Plan
- Passt `*` in der Mitte eines Musters auch auf leeren Text (`git push *--force*` gegen
  `git push --force`)? Nicht ausdrücklich dokumentiert → Praxisprobe im Plan
- Der Push über das Prüfprogramm ist nur aus der Doku hergeleitet, nicht ausprobiert → Praxisprobe im Plan

**Doku-Quellen (gelesen 2026-12-23):** https://code.claude.com/docs/en/permissions ·
https://code.claude.com/docs/en/permission-modes

---

**Erstellt mit:** /dtb:feature-fast (Fast-Track, Sammelvorlage bestaetigt 2026-12-23)

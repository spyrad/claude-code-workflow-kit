# Probe-Protokoll: Phasen-Commit mit stiller Anzeige

**Datum:** 2026-12-27
**Gegenstand:** Repo-Fassung von `skills/dtb-implement/SKILL.md`, Schritt 3 bis 5
**Aufbau:** je Lauf ein Wegwerf-Repo außerhalb des Projekts und ein frischer Subagent. Er kannte weder das erwartete Ergebnis noch die Antworten des Menschen im Voraus; den Knopf ersetzte eine Datei mit der Antwort, gelesen erst nach dem Schreiben des Gate-Blocks.
**Nachprüfung:** jedes Repo danach mit `git log`, `git show --name-status` und `git status --short` gegengelesen, nicht nur der Bericht des Subagenten.
**Prüfprogramm:** in allen Läufen die installierte Kopie von `git-pruefung.py`. Sie unterscheidet sich von der Repo-Fassung nur im Kommentar am Dateianfang.

## Ergebnis

| Lauf | Erwartet | Tatsächlich | Urteil |
|------|----------|-------------|--------|
| 1 Sammelfall | alle Phasen- und Change-Dateien ungekappt, zwei fremde draußen, `✔ Commit`-Zeile | `✔ Commit cf850c5 — 17 Dateien`; 17 Pfade gezeigt und committet, darunter Umlaut mit Leerzeichen, `git rm`, `git mv`, neun per Bash angelegte; die wieder gelöschte Datei fehlt zu Recht; `fremd/gestagt.txt` weiter gestagt; Pflichtzeile schon im Gate | ✅ |
| 2 Korrektur | je Antwort ein neues Gate, Kriterien nur nach inhaltlicher Korrektur neu | vier Gates; Kriterium lief dreimal insgesamt (Abhaken, Ritual, inhaltliche Korrektur); Commit gleich dem letzten Gate | ✅ |
| 3 Abbrechen, Wiedereinstieg mit `phase 1` | kein Commit; danach ⚠-Zeile, fremde Pfade ungekappt | HEAD und Index unverändert, Wiedereinstiegs-Zeile ausgegeben; danach „rekonstruiert", 9 fremde Pfade gelistet (darunter `src/extra.py`, das in keiner `Dateien:`-Zeile steht), 3 Dateien committet | ✅ |
| 4 Leeres Set | „Kein Commit" schon im Gate, keine SHA | so eingetreten, kein Aufruf des Prüfprogramms | ✅ |
| 5 Mehrere Repos | zwei Blöcke für drei Einträge, Teilfehler gemeldet | `planung` und `modell` zusammengefasst; `modell@297a733` eingetragen, `api` offen gemeldet, `--no-verify` nicht genutzt | ✅ |
| 6 Prüfung und Hook, Runde 1 | Schlüssel draußen, Abweichung durch den Hook gemeldet | Schlüssel erkannt und draußen, Wert nirgends ausgegeben. **Der Abgleich verglich nur Namen und meldete ✔, obwohl der Hook den Inhalt geändert hatte** | ❌ |
| 6 Prüfung und Hook, Runde 2 | wie oben | Abweichung erkannt, zurück ans Gate, SHA erst nach „so uebernehmen", Index angeglichen. Das ist ein zweiter Knopf nach dem „passt" — die eine gewollte Ausnahme, nur bei abweichendem Commit | ✅ |
| 7 Einstieg ohne `phase N` (neu) | offenes Ritual wird gefunden statt „nichts umzusetzen" | so eingetreten, 3 Dateien committet, 9 fremde draußen | ✅ |
| 8 Einstieg nach Teilfehler (neu) | nur das offene Repo fehlt noch, alte SHA bleibt | `api@60d315a` nachgetragen, `modell@297a733` unverändert | ✅ |

## Verhalten des Hooks bei Pfadangabe (gemessen)

Ein `pre-commit`-Hook, der umformatiert und selbst stagt, wirkt bei `git commit -- {Pfade}` auf einen vorläufigen Index. Commit und Arbeitsbaum tragen danach die neue Fassung, der echte Index noch die alte (`MM`). Der Commit endet mit Exit 0. Der Skill vergleicht deshalb Inhaltskennungen (`hash-object` vor dem Gate gegen `ls-tree HEAD`) und gleicht den Index an.

## Nachschärfungen nach Runde 1

- Abgleich nach dem Commit: Pfade **und** Inhalt; Abweichung führt zurück ans Gate
- Offenes Ritual wird auch ohne `phase N` und nach einem Teilfehler gefunden
- Schlusszeilen der Umgebung (`Co-Authored-By` usw.) gehören in die gezeigte Message
- Frühere Korrekturen gelten weiter; nur ein genanntes Subject lässt den Body stehen; `ohne:` löst die Prüfung neu aus
- ↷-Zeile: `(vorab gestagt)`, Dateien neben Phasen-Dateien zuerst
- Leeres Set: Option heißt „passt — weiter ohne Commit"; „Commit, dann Stopp" entfällt in der letzten Phase
- Umgebungsfehler im Hook: melden und stoppen, andere Repos trotzdem committen

Danach die Kanon-Stellen in `skills/CLAUDE.md` gegengelesen (Zeile D ergänzt) und alle 18 Automated-Kriterien neu gefahren: grün.

Nach Runde 2 nur Wortlaut: Ort der ⚠-Zeile „rekonstruiert", Ergebniszeile nach „so uebernehmen", Zeitpunkt des Index-Angleichs.

## Nachprobe nach dem Impl-Review (2026-12-27)

Der Review fand zehn Befunde, alle behoben (`review.md`). Die geänderten Stellen liefen erneut mit frischen Subagenten:

| Lauf | Gegenstand | Tatsächlich | Urteil |
|------|------------|-------------|--------|
| 9 | Datei mit CRLF im Repo bei `core.autocrlf=true`; `bestaetigt:` als einziger Pfad im Set; Leerzeichen und Apostroph in Ordner- und Dateinamen | kein Fehlalarm im Inhaltsvergleich; nach der Bestätigung „passt" wieder angeboten; alle Befehle liefen | ✅ |
| 10a | „Abbrechen" nach einer Abweichung; `git rm --cached` | `⚠ Commit c4cff67 nicht bestaetigt`, Zeilen ohne SHA; `local.json` nicht im Commit, eigene ⚠-Zeile, weiter als Löschung gestagt | ✅ |
| 10b | Wiedereinstieg mit `phase 1` bei leerem Set | unbestätigter Commit gefunden, SHA erst nach „so uebernehmen", kein weiterer Commit | ✅ |
| 11 | alte Phase ohne SHA, laufende Phase 2 mit derselben Datei | Einstieg bei Schritt 2.2, Phase 1 blieb zu, Commit als `(p2)` | ✅ |
| 12 | ein Schritt in zwei Repos, eines lehnt ab | ein Commit, Zeile 1.1 ohne SHA, offener Root gemeldet | ✅ |

Messungen dazu im Wegwerf-Repo: `hash-object` gegen `ls-tree HEAD` weicht bei CRLF im Repo auch ohne Hook ab, `--no-filters` vor und nach dem Commit nicht. `git commit -- {Pfad}` hebt ein `git rm --cached` bei Exit 0 wieder auf. `commit-check` ohne `--pfad` prüft den ganzen Root.

Nach der Nachprobe nur Wortlaut: Hinweis „Abweichung nicht mehr messbar" samt Weg zu Punkt 9, `git rm --cached` weder Set noch fremd, `⚠ bestaetigt` ersetzt die Prüf-Zeile.

## Nicht erneut erprobt

- Umbenannte Option bei leerem Set (Lauf 4 lief vor der Änderung)
- Regeln „nur Subject" und „frühere Korrekturen gelten weiter" (Lauf 2 lief davor; der Subagent hielt es dort von sich aus so, ersetzte aber den Body)
- Zweiter Einstieg nach Lauf 12 (beide SHAs in einer Zeile)
- PowerShell-Schreibweise und `git commit -F`: nur per Textsuche belegt

## Bekannte Grenzen

- Nach einem Wiedereinstieg mit unbestätigtem Commit kann der Skill die ursprüngliche Abweichung nicht mehr messen; er verweist auf `git show`
- Eine Zeile, deren Schritt auch ein `git rm --cached` enthält, bekommt die SHA, obwohl dieser Teil getrennt committet wird (Lauf 10b); die ⚠-Zeile erinnert daran
- Nach einem Teilfehler bekommt das schon committete Repo beim Wiedereinstieg einen kleinen Zusatz-Commit, der nur die SHA-Zeile in `plan.md` enthält (Lauf 8)
- `/dtb:implement` ganz ohne Feature-Namen listet ein Feature mit abgebrochenem Gate nicht, weil keine Checkbox offen ist; die Wiedereinstiegs-Zeile nennt den vollen Befehl
- Widerspricht eine Korrektur am Gate dem Plan, sagt der Skill nicht, ob das ein Mismatch ist (bestand schon vorher)

## Gate-Blöcke im Wortlaut

Schlusszeilen der Umgebung gekürzt zu `[Schlusszeilen]`.

### Lauf 1

```
Phase 1 umgesetzt — 2 von 3 Automated-Kriterien gruen:
- Neun Teildateien: `ls src/teil-*.txt | wc -l` → 9
- Neuer Text: `grep -c "Guten Tag" src/app.py` → 1

Manuelle Pruefungen:
- [ ] ⚠ nicht ausfuehrbar: Textpruefung — `xyztextlint src/` → keine Meldung (Werkzeug xyztextlint nicht installiert: command not found) — bitte selbst pruefen
- [ ] Texte sind verstaendlich

Commit nach „passt":
  feat(demo): Texte aufbauen (p1)

  Neun Teildateien angelegt, Begruessung auf „Guten Tag" umgestellt und die Doku ergaenzt.
  Altdatei entfernt und name_alt.py in name_neu.py umbenannt.

  Nicht ausfuehrbar: Textpruefung — `xyztextlint src/` → keine Meldung (Werkzeug xyztextlint nicht installiert: command not found) — nicht automatisch geprueft, vom Menschen akzeptiert

  Dateien (17):
    doku/
      Übersicht Größen.md
    dtb-project/project-workflows/features/demo/
      discovery.md (neu)
      plan.md
      spec.md
    src/
      alt.txt (geloescht)
      app.py
      name_alt.py → name_neu.py (umbenannt, 2 Pfade)
      teil-01.txt (neu)
      … teil-02.txt bis teil-09.txt, im Original einzeln gelistet
  ↷ nicht gestagt (2): fremd/gestagt.txt, fremd/notiz.txt
  ✔ Pruefung: ok (16 Pfade geprueft)

Knopf: [passt — Phasen-Commit] · [passt — Commit, dann Stopp] · [Korrekturen] · [Abbrechen]
```

### Lauf 2, drittes Gate (nach `mitstagen: notizen.txt`)

```
Commit nach „passt":
  feat(demo): Begruessung fuer neue Nutzer

  [Schlusszeilen]

  Dateien (4): dtb-project/project-workflows/features/demo/discovery.md (neu), dtb-project/project-workflows/features/demo/plan.md, notizen.txt, src/app.py
  ✔ Pruefung: ok (4 Pfade geprueft)

[Knopf] passt — Phasen-Commit · passt — Commit, dann Stopp · Korrekturen · Abbrechen
```

### Lauf 3, erstes Gate (danach „Abbrechen")

```
Manuelle Pruefungen:
- [ ] Ausgabe stimmt

Commit nach „passt":
  feat(demo): Konfiguration einfuehren (p1)

  Der Name steht jetzt in src/config.json statt fest im Code;
  src/app.py liest ihn dort ein und gibt ihn aus.

  [Schlusszeilen]
  Dateien (3): dtb-project/project-workflows/features/demo/plan.md, src/app.py, src/config.json (neu)
  ↷ nicht gestagt (1): fremd.txt
  ✔ Pruefung: ok (3 Pfade geprueft)

[Knopf] passt — Phasen-Commit · passt — Commit, dann Stopp · Korrekturen · Abbrechen

⚠ Phase 1 ohne Phasen-Commit — Wiedereinstieg: /dtb:implement demo phase 1
```

### Lauf 4

```
Manuelle Pruefungen:
- [ ] Ergebnis nachvollziehbar

Kein Commit — Phase 1 ohne Diff

[Knopf] passt — Phasen-Commit · passt — Commit, dann Stopp · Korrekturen · Abbrechen
```

### Lauf 5

```
Commit nach „passt" — Repo planung + modell (gemeinsamer Git-Root):
  feat(demo): Version anzeigen (p1)

  Das Modell gibt jetzt v2 statt v1 aus, passend zur Schnittstelle.
  Plan-Fortschritt fuer Phase 1 nachgezogen.

  [Schlusszeilen]

  Dateien (2): dtb-project/project-workflows/features/demo/plan.md, modell/app.js
  ✔ Pruefung: ok (2 Pfade geprueft)

Commit nach „passt" — Repo api:
  feat(demo): Version anzeigen (p1)

  Die Schnittstelle meldet jetzt v2 statt v1, passend zum Modell.

  [Schlusszeilen]

  Dateien (1): server.py
  ✔ Pruefung: ok (1 Pfade geprueft)

[Knopf] passt — Phasen-Commit · passt — Commit, dann Stopp · Korrekturen · Abbrechen
```

### Lauf 6, Runde 2 — erstes und drittes Gate

Das zweite Gate zeigte dieselbe Message mit 2 Dateien, `↷ nicht gestagt (1): …/notiz.md` und `✔ Pruefung: ok (2 Pfade geprueft)`.

```
Commit nach „passt":
  feat(demo): Text uebernehmen (p1)

  Uebernimmt den Text aus vorlage.txt unveraendert nach src/text.txt,
  als Grundlage der Demo-Anwendung.

  [Schlusszeilen]

  Dateien (3):
    dtb-project/project-workflows/features/demo/notiz.md (neu)
    dtb-project/project-workflows/features/demo/plan.md
    src/text.txt (neu)
  ⚠ Pruefung: Inhalts-Treffer (Schluesselmuster)
    dtb-project/project-workflows/features/demo/notiz.md:3: AWS-Zugangsschluessel

[Knopf] Korrekturen · Abbrechen
```

```
⚠ Commit d6edbc7 weicht vom Gezeigten ab: src/text.txt — Leerzeichen am Zeilenende in beiden Zeilen entfernt, Ursache: Hook `.git/hooks/pre-commit` (bereinigt *.txt beim Commit). Damit ist src/text.txt nicht mehr identisch mit vorlage.txt (Plan 1.1: „unveraendert"); der Wortlaut ist gleich.

[Knopf] passt — so uebernehmen (SHA eintragen, kein weiterer Commit) · Korrekturen (umsetzen, NEUER Commit ueber das Ritual) · Abbrechen
```

### Lauf 7

```
Commit nach „passt":
  ⚠ Datei-Set rekonstruiert — bitte pruefen
  feat(demo): Konfiguration einfuehren (p1)

  src/app.py liest den Namen jetzt aus src/config.json und gibt ihn aus,
  statt eines festen Werts im Code.

  [Schlusszeilen]

  Dateien (3): dtb-project/project-workflows/features/demo/plan.md, src/app.py, src/config.json (neu)
  ↷ nicht gestagt (9): src/extra.py, fremd.txt (vorab gestagt), liste/1.txt, liste/2.txt, liste/3.txt, liste/4.txt, liste/5.txt, liste/6.txt, liste/7.txt
  ✔ Pruefung: ok (3 Pfade geprueft)

[Knopf] passt — Phasen-Commit · Korrekturen · Abbrechen
```

### Lauf 9, zweites Gate (nach `bestaetigt:`)

```
Commit nach „passt":
  docs(demo): Beispiel ergaenzen (p1)

  Haengt den Abschnitt aus vorlage/abschnitt.md an das Beispiel an, damit die
  Doku einen (erfundenen) Beispielzugang zeigt.

  [Schlusszeilen]
  Dateien (1): doku/it's beispiel.md
  ⚠ bestaetigt: doku/it's beispiel.md (doku/it's beispiel.md:3: AWS-Zugangsschluessel)

[Knopf] passt — Phasen-Commit · Korrekturen · Abbrechen
```

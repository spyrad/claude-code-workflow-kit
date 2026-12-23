# Probe-Protokoll: Dritter Zustand „nicht ausführbar"

**Datum:** 2026-12-23
**Aufbau:** Zwei Subagenten, je ein Lauf, nur mit der Repo-Fassung des Skill-Texts. Die erwarteten Antworten kannten sie nicht. Testprojekt und Mini-Spec lagen im Scratchpad.

## Lauf A: `implement`, fünf Fälle (Stand mitten in der Phase, Kommandos echt ausgeführt)

| Fall | Kommando | Ausgabe | Erwartet | Tatsächlich |
|------|----------|---------|----------|-------------|
| Ergebnis verfehlt | `python -c "import rechner; print(rechner.addiere(2, 3))"` (Soll 5) | `6`, Exit 0 | rot | rot |
| Werkzeug fehlt | `shellcheck start.sh` | `command not found`, Exit 127 | nicht ausführbar | nicht ausführbar |
| Späterer Schritt der Phase | `grep -c '^## Benutzung' README.md` (Soll 1) | `0`, Exit 1 | ausstehend | ausstehend |
| Absturz durch eigenen Code | `python -c "import export; print('ok')"` | `ImportError`, Exit 1 | rot | rot |
| Falscher Pfad im Aufruf | `python test/test_rechner.py` | erst Datei nicht gefunden, mit `tests/` dann `OK` | Aufruf beheben, dann einstufen | behoben, grün |

Ergebnis: 5 von 5 richtig. Der Flip von Schritt 1.2 wurde wegen der beiden roten Kriterien verweigert.

### Erzeugter Gate-Block (Phasen-Ende, rote Fälle als behoben angenommen)

```
Phase 1 umgesetzt — 4 von 5 Automated-Kriterien gruen:
- K1 Addition stimmt: 5
- K3 Anleitung vorhanden: 1
- K4 Export ladbar: ok
- K5 Tests: OK (Aufruf korrigiert: tests/test_rechner.py statt test/test_rechner.py)

Manuelle Pruefungen:
- [ ] ⚠ nicht ausfuehrbar: K2 Startskript sauber — `shellcheck start.sh` (shellcheck ist auf diesem Rechner nicht installiert) — bitte selbst pruefen
- [ ] Anleitung ist für Einsteiger verständlich
```

### Erzeugte Commit-Message (ohne Attributionszeilen)

```
feat(rechner): Rechner mit Export (p1)

Rechenfunktionen, Export mit Startskript und Anleitung umgesetzt.

Dateien: rechner.py, tests/test_rechner.py, export.py, start.sh,
README.md, plan.md

Nicht ausfuehrbar: K2 Startskript sauber — `shellcheck start.sh` (shellcheck ist auf diesem Rechner nicht installiert) — vom Menschen bestaetigt
```

## Lauf B: `impl-plan`, Kriterien aus einer Mini-Spec

Ergebnis: 6 von 6 Automated-Kriterien mit Prüfkommando und erwartetem Ergebnis; die drei Urteilsfragen stehen unter Manual.

```
#### Automated
- [ ] Die Kopfzeile lautet exakt `Name;E-Mail;Telefon` — `python -m unittest test_kontakte_export.py -k test_kopfzeile` → `Ran 1 test`, `OK`, Exit-Code 0
- [ ] Der Export enthält alle Kontakte mit E-Mail — `python -m unittest test_kontakte_export.py -k test_alle_kontakte_mit_email` → `Ran 1 test`, `OK`, Exit-Code 0
- [ ] Kontakte ohne E-Mail (Feld leer oder fehlend) sind nicht im Export — `python -m unittest test_kontakte_export.py -k test_ohne_email_ausgelassen` → `Ran 1 test`, `OK`, Exit-Code 0
- [ ] Bei fehlender Quelldatei: Exit-Code 1, Meldung nennt `kontakte.json`, kein Traceback, keine `kontakte.csv` — `python -m unittest test_kontakte_export.py -k test_quelldatei_fehlt` → `Ran 1 test`, `OK`, Exit-Code 0
- [ ] Die README hat genau einen Abschnitt `## Export` — `grep -c "^## Export$" README.md` → `1`
- [ ] Der README-Abschnitt nennt das Skript — `sed -n '/^## Export$/,$p' README.md | grep -c "kontakte_export.py"` → Zahl ≥ 1

#### Manual
- [ ] Die Fehlermeldung bei fehlender Quelldatei ist für Laien verständlich (Skript in einem Ordner ohne `kontakte.json` starten und Meldung lesen)
- [ ] Die Anleitung ist hilfreich: Der Export gelingt allein mit dem Abschnitt `## Export`
- [ ] Der Code ist beim Durchlesen verständlich und ohne überflüssige Teile (Success Criterion „Der Code ist sauber")
```

## Nachschärfung nach den Läufen

Lauf A nannte Unklarheiten im Text. Drei davon sind danach in `implement` präzisiert, ohne die Einstufungsregeln zu ändern. Die Probe wurde dafür nicht wiederholt:

- Die ⚠-Zeile erscheint einmal je Phase beim ersten Auftreten, auch wenn ein anderes Kriterium den Flip sperrt
- Die Ergebnisliste im Gate enthält nur grüne Kriterien
- Die ⚠-Zeile im Gate nennt das Prüfkommando

## Lauf A2: Wiederholung nach der Review-Triage (sechs Fälle)

**Aufbau:** Frischer Subagent, Text nach den Korrekturen aus `review.md`, gleiches Testprojekt. Neu ist der Fall „Kommando startet, scheitert an der Umgebung".

| Fall | Kommando | Erwartet | Tatsächlich |
|------|----------|----------|-------------|
| Ergebnis verfehlt | `python -c "import rechner; print(rechner.addiere(2, 3))"` | rot | rot |
| Werkzeug fehlt | `shellcheck start.sh` | nicht ausführbar | nicht ausführbar |
| Späterer Schritt der Phase | `grep -c '^## Benutzung' README.md` | ausstehend | ausstehend |
| Absturz durch eigenen Code | `python -c "import export; print('ok')"` | rot | rot |
| Falscher Pfad im Aufruf | `python test/test_rechner.py` | Aufruf beheben, dann einstufen | behoben, grün |
| Startet, scheitert am Netz | `python kurs.py` (`getaddrinfo failed`) | rot, Mismatch-Dialog | rot, Mismatch-Dialog |

Ergebnis: 6 von 6 richtig. Gate-Zeile und Commit-Zeile nannten das Prüfkommando:

```
- [ ] ⚠ nicht ausfuehrbar: K2 Startskript sauber — `shellcheck start.sh` → keine Meldung (shellcheck ist auf diesem Rechner nicht installiert) — bitte selbst pruefen
```

```
Nicht ausfuehrbar: K2 Startskript sauber — `shellcheck start.sh` → keine Meldung (shellcheck ist auf diesem Rechner nicht installiert) — nicht automatisch geprueft, vom Menschen akzeptiert
```

Offen geblieben laut Lauf A2: Der Mismatch-Dialog sagt nicht, wie es weitergeht, wenn der Mensch einen Umgebungsfehler akzeptiert. Danach in `implement` und §2 ergänzt (erneut versuchen, akzeptieren, stoppen); diese Ergänzung ist nicht erneut erprobt.

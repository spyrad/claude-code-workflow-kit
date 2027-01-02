## Zwei-Becken-Regel (wer schreibt wohin)

Ideen liegen in **zwei** Dateien, und welche es ist, entscheidet **der Schreiber** — nicht ein
Herkunftsfeld:

| Schreiber | Ziel | Warum eindeutig |
|-----------|------|-----------------|
| `dtb:idea` | `INBOX.md` | vom Menschen getippt oder ausdruecklich beauftragt — das Modell startet den Skill nur auf seine Bitte im Chat, nie aus gelesenem Text; fuer eigene Funde nur, wenn er auf genau diesen Fund zeigt |
| `dtb:workflow-checkpoint` (Schritt 0 schreibt ohne Rueckfrage; ein moegliches Duplikat erst nach `nein` im Kontrollpunkt) | `INBOX-BEFUNDE.md` | maschinelle Verlustfunde, nie von Hand erfasst |
| `dtb:idea-triage` (Befoerderung, Buendel-Traeger) | `INBOX.md` | ein Mensch hat den Fund bewusst zum Vorgang gemacht |
| `dtb:idea-triage` (Nachtrag) | bestehende Idee in `INBOX.md` (Textfeld ergaenzt, Status unveraendert) | bestaetigt; die Ausnahme von „nur neue Zeilen" ist bewusst (Discovery `triage-vorsortierung`) |
| `dtb:idea-triage` (Lektion, Fach-Frage) | `project-rules/lessons.md` bzw. `features/<slug>/` — per Referenz auf `dtb:lesson`/`dtb:open-question` | bestaetigt; der Fund war keine Idee, sondern eine Lektion bzw. eine Meeting-Frage |
| `dtb:idea-triage` (Verwerfen, gebuendelt, nachgetragen, erfasst) | `archive/INBOX-BEFUNDE-verworfen.md` | jeder Abgang aus dem Becken ausser der Befoerderung hinterlaesst dort eine Begruendung |

Daraus folgt, verbindlich fuer neue und geaenderte Skills:

- **Ein Becken-Eintrag wird nie gearbeitet.** Lese-Skills und Arbeits-Ansichten
  (`dtb:worker`, `dtb:workflow-next`, `dtb:idea-review`, `dtb:feature-*`) lesen ausschliesslich
  `INBOX.md`. Wer das Becken in eine Arbeits-Ansicht aufnimmt, hebt die Zulauf-Bremse auf —
  auch die Agenten der Voranalyse in `dtb:idea-triage` lesen nur, sie schreiben nichts
- **Abgleiche lesen beide Dateien — mit einer benannten Ausnahme.** Die Verlustpruefung
  (`dtb:no-loss-check`) und der Ideen-Duplikat-Check des Checkpoints vergleichen gegen
  `INBOX.md` UND `INBOX-BEFUNDE.md` — sonst wird ein bereits im Becken stehender Fund erneut
  erfasst. Fehlt eine Datei: nur die vorhandene zaehlen (fail-open).
  **Ausnahme:** die Befoerderung in `dtb:idea-triage` prueft absichtlich NUR `INBOX.md` — sie
  vergleicht einen Eintrag, der selbst im Becken steht; ein Treffer gegen die eigene Herkunft
  waere immer positiv. Faustregel: gegen beide Dateien vergleicht, wer pruefen will, ob etwas
  IRGENDWO schon erfasst ist; gegen eine, wer aus der einen in die andere schreibt
- **Nummernkreis ist gemeinsam.** Die naechste Nummer ist das Maximum ueber beide Dateien und
  die `#`-Spalte von `archive/INBOX-BEFUNDE-verworfen.md` plus eins (jeder Becken-Abgang ausser
  der Befoerderung landet dort, seine Nummer bleibt vergeben); die Nummer bleibt bei der
  Befoerderung erhalten (Logs referenzieren sie)
- **Beide Dateien legen ihre Schreiber selbst an**, nicht `dtb:project-init` — Seeds erreichen
  Bestandsprojekte nicht (INBOX #22)

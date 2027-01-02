## Mechanik-Regeln (aus Praxisfehlern)

Diese Regeln entstanden aus konkreten Defekten in diesem Kit und gelten fuer **alle** Skills, nicht
nur den anlassgebenden. Die Analysen liegen unter dem genannten Datum in
`dtb-project/project-changelog/`.

### Bash-Bloecke sind eigene Shells

Jeder Bash-Aufruf eines Skills laeuft in einer **eigenen Shell** — Variablen ueberleben den
Blockwechsel nicht.

- **Jeden Block selbststaendig halten:** gemeinsames Setup (Pfad-/Lock-Aufloesung) im Block
  wiederholen, statt es in einen Vor-Block zu ziehen. „Einmal aufloesen, mehrfach nutzen" ist hier
  der Fehler, nicht die Optimierung.
- Ein Vor-Block darf nur **Gate oder Diagnose** sein — nie Zustand aufbauen, den Folgebloecke brauchen.
- Wird Setup dennoch geteilt, die Wiederholung im Text **als Absicht kennzeichnen**, damit sie
  niemand als Redundanz wieder herauskuerzt.
- **Testen:** jeden Block **einzeln in frischer Shell** ausfuehren, nie gebuendelt. Wer die Bloecke
  extrahiert und zusammen ausfuehrt, laesst die **Naht zwischen** ihnen ungetestet — genau dort
  sitzt dieser Defekt.

Praxisfall 2026-07-29 (`project-init`, Seed-Mechanik): `$KIT` wurde in einen Vor-Block gezogen und
war in den Folgebloecken leer — beide Seeds meldeten „nicht gefunden" bei vorhandenem, korrektem
Kit. Der Testplan war 5/6 gruen, weil er die Bloecke gebuendelt ausfuehrte.

### Datei-Erzeugung: Nachbarschaft mitpruefen

Wird eine Datei-Erzeugung in einem Skill gehaertet (Zielpfad, `mkdir -p`, Hash-Verifikation), immer
**alle benachbarten Erzeugungs-Anweisungen im selben Abschnitt** mitpruefen — nie nur die
anlassgebende Zeile.

Praxisfall 2026-07-28 (`project-init`): eine Haertung am Seed-Absatz liess zwei Zeilen darueber
`WORKFLOW_STATUS.md`/`BACKLOG.md` ohne Zielpfad und ohne `mkdir` — 18 Tage lang landeten sie im
Projekt-Root. Dieselbe Klasse, im selben Blickfeld, nicht mitgeprueft.

### Kopplungs-Hinweise: Spiegel mitziehen und verifizieren

Traegt eine Stelle einen Kopplungs-/Wartungs-Hinweis („Aenderung hier → X mitziehen"), die
genannten Spiegel im **selben Zug** mitziehen — und die Spiegelung **mechanisch verifizieren**:
Grep auf den neuen Wortlaut ueber alle genannten Dateien, Zielzahl = Anzahl der Spiegel. Ein
Hinweis im Fliesstext ist keine Absicherung; beim fokussierten Einzelfix liest man ihn ueber.

**Was der Lint abnimmt und was nicht:** Umbenannte Anker und abweichende wortgleiche Bloecke meldet
`scripts/lint-skills.py` (Register `ANCHORS` und `BLOCKS`). Der Hinweis am Ziel-Abschnitt nennt deshalb nur noch
den Leser, sein abweichendes Verhalten und die Warnung vor inhaltlichem Umbau — keine Grep-Beschreibung und keine
Umbenennungs-Anweisung, ausser fuer Titel, die kein Register kennt. Handarbeit bleiben der Inhalt unter einem
Anker und angepasste Spiegel wie die operativen Kopien von `DERIVED_STATE_RULES.md`.

Verallgemeinert die Nachbarschafts-Regel darueber auf **explizite Verweise ueber Dateigrenzen**.

Praxisfall 2026-07-30/31 (`DERIVED_STATE_RULES.md` §7.3): Ein Triage-Fix schrieb den „Vorrang der
Still-Regel" nur in den Kanon; der Hinweis „Aenderung hier → beide Skills mitziehen" stand zwei
Zeilen darueber. `workflow-next`/`workflow-status` (2027-01-01 entfernt) blieben ungefixt — und weil der Kanon ein
Klasse-B-Seed ist, waere in Bestandsprojekten genau der Text weitergelaufen, gegen den die Spiegel
ueberhaupt angelegt wurden. Gefunden erst vom impl-review am Folgetag.

**Eval-Faelle sind Spiegel der Formate:** Die Faelle unter `scripts/evals/faelle/` bilden die Formate
aus `DERIVED_STATE_RULES.md` und die Tabellen von `INBOX.md`, `INBOX-BEFUNDE.md` und `lessons.md`
nach. Eine Format-Aenderung dort zieht die Faelle im selben Zug mit (Aufruf, Kosten und Grenzen:
`scripts/evals/README.md`). Der Seed selbst traegt diesen Hinweis nicht — in Zielprojekten gibt es
`scripts/evals/` nicht.

### Multi-Root: `git -C` in jeder Variante

In Skills, die ueber mehrere Git-Roots operieren, jedes git-Kommando explizit mit `git -C {root}`
schreiben — **inklusive aller alternativen Shell-Varianten** (Bash-heredoc *und*
PowerShell-Here-String), nie nur der primaeren.

Praxisfall 2026-07-16: eine Here-String-Variante ohne `git -C` haette im Multi-Root-Fall ins
falsche Repo committet; sie blieb unsichtbar, weil die primaere Variante korrekt war.

### Werkzeug-Fehlschlag ist kein Datenbefund

Bei Mehr-Punkte-Vergleichen (z.B. Repo ↔ Lock ↔ installierte Kopie) vor der Auswertung mechanisch
belegen, dass **jede Seite gefuellt ist** — Zeilenzahl > 0 als hartes Gate, sonst Abbruch mit
„Werkzeug-Fehlschlag, kein Datenbefund". Verbindliche Vergleichs-Sequenzen eines Skills nie durch
eigene Hash-/Grep-Methoden ersetzen.

Praxisfall 2026-07-29 (`kit-sync`): `grep -P` scheiterte am Locale, die Lock-Seite blieb dadurch
leer, und der Lauf meldete **41 Schein-Abweichungen** gegen den Leer-Hash — ein Werkzeug-Fehler
las sich wie „41 Artefakte kaputt".

### Negativ-Kriterien auf die Wirkstelle ankern

Ein Kriterium der Form „Begriff X kommt nicht mehr vor" nie ueber die **ganze Datei** formulieren
(`grep -c "X" = 0`), sondern auf die **Wirkstelle** ankern — die Zeile oder Sektion, die X
tatsaechlich loswerden soll. Sonst wird das Kriterium rot, obwohl die Umsetzung stimmt:
Abschaffungs-Notizen, Toleranz-Matrizen und Migrations-Hinweise **muessen** den abgeschafften
Begriff nennen.

Praxisfall 2026-07-30/31 (Feature plan-status-feld): `grep -c "In Umsetzung" … = 0` stand als
Checkpoint-Kriterium, waehrend derselbe Schritt die Altwert-Nennung in der Toleranz-Matrix
ausdruecklich forderte — das Kriterium widersprach dem eigenen Schritt-Output und war ab dem
Moment der korrekten Umsetzung dauerhaft rot.

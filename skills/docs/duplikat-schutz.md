## Duplikat-Schutz (Capture-Skills)

Ein **Capture-Skill** prueft VOR dem ersten Schreiben, ob der erfasste Inhalt bereits im
Zielbestand steht. Drei Skills bekamen diesen Schutz je einzeln in ihren Features (`lesson-loop`,
`fachfragen-erfassung`, `meeting-dump`), drei aus dem Grundbestand erbten die Luecke (INBOX #48) —
diese Konvention macht den Schutz zur Autoren-Pflicht, damit der naechste Capture-Skill ihn nicht
erneut vergisst.

### Einteilungsregel (welcher Skill ist Capture-Skill)

Mechanisch pruefen, nie schaetzen — ein Skill faellt unter diese Konvention, wenn ALLE drei
Merkmale zutreffen:

1. Er speichert einen **vom Menschen formulierten Freitext** als neuen Eintrag (nicht: vom Modell
   erzeugte Zusammenfassungen, aus Dokumenten extrahierte Fakten).
2. Das Ziel ist eine **Sammlung gleichartiger Eintraege** (Tabelle wie `INBOX.md`/`lessons.md`,
   Sektions-Liste wie `## Offene Punkte`, Datei-Familie wie `features/*/task.md`).
3. Der Eintrag bringt **keine von aussen vergebene Identitaet** mit (laufende Nummern, die der
   Skill selbst vergibt, zaehlen nicht als Identitaet).

Gegenprobe am Bestand — alle vier scheitern an **Merkmal 1**, keiner braucht einen Check:
`docs-extract` extrahiert aus Dokumenten (kein erfasster Freitext); `workflow-checkpoint` schreibt
eine Modell-Zusammenfassung; **`feature-discover`, `feature-plan` und `feature-fast`** speichern
**Entwuerfe des Modells** — es erarbeitet `discovery.md`/`spec.md` aus Idee, Repo und Antworten, es
speichert nicht die Formulierung des Menschen. Wichtig, weil Merkmal 2 sie NICHT ausschliesst:
`features/*/discovery.md` ist formgleich mit `features/*/task.md`. Die sechs Treffer stehen in der
Zuordnungstabelle unten. **Vierter Anwender per Referenz (2026-09-08):** `workflow-checkpoint`
bleibt kein Capture-Skill, fuehrt aber fuer dringende Verlustfunde den Duplikat-Check von
`lesson`/`idea` aus deren Anker-Sektionen aus (Struktur-Check in Schritt 0) — kein eigener
Tabelleneintrag, die Regeln leben dort. **Weiterer Anwender per Referenz (2026-10-16):**
`idea-triage` ist kein Capture-Skill (Merkmal 1: sie bewegt maschinell erfasste Funde, keinen vom
Menschen formulierten Freitext), fuehrt aber die Bewertung von `lesson` (Schritt 3 — in der
Vorsortierung, ihr Schritt 4c), `open-question` (Schritt 4, exakt) und `idea`
(`## Duplikat-Check`, beim Befoerdern) per Referenz aus; Struktur-Check in ihrem Schritt 4a.
Ihr Agenten-Auftrag traegt zusaetzlich eine Laufzeit-Kurzform der Probe (Kopplungs-Hinweis unten,
Stufe 2).

### Ersetzungsprobe (Kanon)

> **Eine Erfassung ist eine Dublette, wenn der VORHANDENE Eintrag sie ohne
> Informationsverlust ersetzen koennte** — gleicher Gegenstand **und** gleiche Aussage.
> Trifft der Bestand denselben Gegenstand, aber eine **andere** Aussage → keine Dublette.
> Die Richtung ist Teil der Regel: bringt die neue Erfassung mehr mit als der Bestand, ist sie
> **keine** Dublette (eine symmetrische Lesart wuerde hier abweichend entscheiden).

**Keine Prozent-Schwelle:** eine Quote („ab 60 % Stichwort-Ueberlappung") suggeriert eine
Messbarkeit, die es nicht gibt — zwei Laeufe zaehlen Inhaltswoerter unterschiedlich, und niemand
rechnet die Zahl nach. Die Ersetzungsprobe ist eine Frage, die bei jedem Lauf gleich gestellt und
vom Menschen nachvollzogen werden kann.

**Zweifelsregel (kontexteigen, am billigeren Fehler ausgerichtet):** Laesst sich die
Ersetzungsfrage nicht klar beantworten, gilt:

- `no-loss-check` (Report-Kontext): im Zweifel **melden** — eine zu strenge Unterdrueckung
  faellt niemandem auf, das ist dort der teurere Fehler.
- Capture-Skills (Flow-Kontext): im Zweifel **kein Duplikat**, still durchlassen — eine
  Rueckfrage bei jedem vage aehnlichen Eintrag erodiert das Vertrauen in den Check, bis er
  weggeklickt wird und nichts mehr schuetzt.

> **Kopplungs-Hinweis (Spiegel — ZWEI Stufen).** Installierte Skills laufen ohne diese Datei hier
> (Laufzeit-Autarkie unten), deshalb existiert diese Regel bewusst mehrfach. Aenderst du den Kanon,
> beide Stufen im selben Zug mitziehen und BEIDE Zielzahlen pruefen:
>
> 1. **Vollfassung** — `skills/dtb-no-loss-check/SKILL.md` („Die Unterdrueckungs-Regel:
>    Ersetzungsprobe") traegt die Probe **vollstaendig**: Schwelle, Begruendung gegen die
>    Prozent-Schwelle, Beispiele. **Vollstaendig mitziehen** — der Wortlaut darf kontextangepasst
>    sein (der Spiegel formuliert aus der Unterdrueckungs-Richtung: „unterdruecken"/„melden" statt
>    „Dublette"), die Aussage muss deckungsgleich bleiben. Keine Verkuerzung.
>    Verifikation: Grep `Informationsverlust ersetzen koennte` ueber `skills/` → **Zielzahl 4**
>    = Kanon-Regelsatz + diese Hinweiszeile + Spiegel-Regelsatz + Spiegel-Hinweiszeile. Die beiden
>    Hinweiszeilen nennen den Anker woertlich und zaehlen mit — es gibt genau **zwei**
>    Regel-Fassungen.
> 2. **Laufzeit-Kurzformen** — `idea`, `task`, `bug-report` und `idea-triage` (Agenten-Auftrag in
>    `## Schritt 3: Voranalyse`, seit 2026-10-16) tragen je eine **verkuerzte** Fassung
>    inline: nur die Entscheidungsfrage, ohne Begruendung und Beispiele, mit eigenem Wortlaut (wird
>    vom Vollfassungs-Grep daher NICHT erfasst; in Zielprojekten sind sie die einzig wirksamen
>    Fassungen). **Verkuerzt mitziehen** — die Entscheidung muss identisch ausfallen, der Umfang
>    bleibt bewusst kleiner als Stufe 1.
>    Verifikation: Grep `gleiche Aussage` ueber `skills/` → **Zielzahl 8** = 4 Kurzformen +
>    Kanon-Regelsatz + Spiegel + diese Hinweiszeile + die beilaeufige Nennung in
>    `### Laufzeit-Autarkie` (Prosa, keine Regel-Fassung — zaehlt mit, weil der Grep sie trifft).
>
> Ein Grep, der nur Stufe 1 prueft, meldet Vollstaendigkeit und laesst drei global verteilte
> Laufzeit-Regeln veralten — genau der Praxisfall 2026-07-30/31 in [mechanik-regeln.md](mechanik-regeln.md).

### Kopplungsregel: Meldeform folgt Vergleichsschaerfe

> Unscharfer Vergleich (Ersetzungsprobe) → Treffer **melden und fragen** (Ja/Abbrechen), nie
> selbst entscheiden. Exakter Vergleich (Textgleichheit nach Normalisierung) → **melden und
> ueberspringen** ist zulaessig, weil ein Falsch-Positiv ausgeschlossen ist.

Begruendung: ein unscharfer Vergleich hat Falsch-Positive per Konstruktion — ein Mechanismus, der
sich irren kann, darf nicht allein entscheiden. Ein exakter Vergleich hat keine; die Rueckfrage
waere Zeremonie. Der Bestand folgt dieser Regel bereits: `lesson` (unscharf) fragt,
`open-question` und `meeting-dump` (exakt) ueberspringen.

**Nie hart blocken. Wiederkehr ist legitim** — Housekeeping-Aufgaben und Regressions-Bugs
wiederholen sich naturgemaess; die Entscheidung liegt immer beim Menschen.

### Meldeform-Schema (Slots statt Wortlaut)

Kein byte-identischer Spiegel-Text: jedes Ziel hat einen eigenen Suchraum, woertliche Spiegel
waeren Wartungsschuld (Kopplungs-Regel in [mechanik-regeln.md](mechanik-regeln.md)). Jeder Skill fuellt dieses
Schema mit seinen Werten:

```
{Aehnlicher|Identischer} {Eintragstyp} steht schon in {Fundstelle}: "{Bestandstext, gekuerzt}"
Trotzdem speichern? (Ja / Abbrechen)
```

`Identischer` ist ein Vorgriff: heute fuellt kein Skill den Slot so (alle drei neuen vergleichen
unscharf → `Aehnlicher`); er greift, sobald `open-question`/`meeting-dump` auf das Schema gezogen
werden (siehe Zuordnungstabelle).

- **Fundstelle:** das natuerliche Zitier-Handle des Ziels (INBOX-Nummer, Ordnerpfad, L-Nummer) —
  plus den Status, wo er entscheidungsrelevant ist (`#{N}, Verworfen` sagt mehr als `#{N}`).
- **Kuerzung (Pflicht):** Bestandstext auf ~120 Zeichen + `…` (INBOX-Zeilen erreichen 5900+
  Zeichen; der Anker im Hinweis ist die Fundstelle, nicht der Text).
- **Kappung + Rendering:** max. 3 Treffer zeigen — **je Treffer eine Fundstellen-Zeile**, danach
  `+N weitere`, danach **genau EINE** Entscheidungsfrage (nie eine Frage pro Treffer).
- **Abbrechen:** genau eine Zeile `Nicht gespeichert — Bestand: {Fundstelle}`, dann endet der
  Skill; der erfasste Text wird nicht geechot (der Mensch hat ihn im Verlauf).
- Die Entscheidungsfrage-Zeile entfaellt bei exaktem Vergleich (dort wird uebersprungen statt
  gefragt — siehe Kopplungsregel oben).
- **Kein Treffer → keine Ausgabe.** Kein „Duplikat-Check: ok", keine Bestaetigungszeile — der
  Check ist im Normalfall unsichtbar (wie der Worktree-Guard) und laesst das
  Stoerungsfreiheits-Versprechen der Capture-Skills unangetastet.
- **Fail-open:** fehlendes/leeres Ziel (keine `INBOX.md`, leeres `features/`) → Check still
  ueberspringen, kein Fehler, kein Hinweis.

### Abgrenzung zur Slug-Kollision (§4)

`DERIVED_STATE_RULES.md` §4 regelt die **Namens**-Kollision (zwei Namen leiten denselben Slug ab:
Abbruch, kein Auto-Suffix). Diese Konvention regelt die **Inhalts**-Dublette (gleicher Sachverhalt,
beliebiger Name). Beide koennen gleichzeitig auftreten und bleiben getrennte Pruefungen; bei
`task`/`bug-report` laeuft der Inhalts-Check VOR der Slug-Vergabe — ein erkanntes Duplikat braucht
keinen Namen mehr.

### Laufzeit-Autarkie

Installierte Skills laufen in Zielprojekten, wo `skills/CLAUDE.md` **nicht existiert**. Jeder
Capture-Skill traegt deshalb alles zur Laufzeit Noetige **inline**: Suchraum, operative Kurzform
der Probe („gleicher Gegenstand + gleiche Aussage → Rueckfrage; gleicher Gegenstand, andere
Aussage → durchlassen"), Meldeform. Verweise auf diese Konvention sind Autoren-Doku, nie
Laufzeit-Pfad.

### Verbindliche Zuordnungstabelle (v1)

Ist-Stand verifiziert 2026-08-19. **Anker neuer und nachgezogener Skills:** Sektion
`## Duplikat-Check` — bewusst OHNE Schritt-Nummer (die Skills haben unterschiedlich viele
Schritte, eine feste Nummer waere ambig; gleiche Begruendung wie beim Worktree-Guard). Position:
nach der Erfassung, vor dem ersten Schreiben. Verifikation: Grep auf `^## Duplikat-Check` ueber
`skills/dtb-*/SKILL.md` — Zielzahl = Anzahl Tabellenzeilen mit diesem Anker (derzeit **3**).
Bestands-Skills behalten ihre gewachsene Form (kein Umbau); ihre Anker stehen daneben.
**Diese Form ist Alt-Bestand, nicht Alternative:** ein NEUER Capture-Skill folgt immer dem
Meldeform-Schema oben, und bei der naechsten inhaltlichen Beruehrung von `lesson`/`open-question`/
`meeting-dump` wird ihre Form aufs Schema gezogen (`lesson` fehlen heute Kuerzung, Kappung und
Fail-open).

| Skill | Vergleichsziel (Suchraum) | Schaerfe | Meldeform | Anker |
|-------|---------------------------|----------|-----------|-------|
| `idea` | `INBOX.md`, Spalte „Idee" (alle Status) | unscharf | fragen | `## Duplikat-Check` |
| `task` | `features/*/task.md` aktiv, `## Beschreibung`/`## Begruendung` | unscharf | fragen | `## Duplikat-Check` |
| `bug-report` | `features/*/bug.md` aktiv, nur `## Symptom` — das Symptom ist die Identitaet eines Bugs; `## Erwartetes Verhalten` folgt daraus und wuerde nur Rauschen beitragen | unscharf | fragen | `## Duplikat-Check` |
| `lesson` | `project-rules/lessons.md`, `Rule`-Spalte | unscharf (Stichwort-grep) | fragen („Trotzdem speichern?") | `## Schritt 3: Duplikat-Check` (Bestand) |
| `open-question` | `## Offene Punkte` in `spec.md` UND `discovery.md` des Ziel-Features | exakt (nach Normalisierung) | ueberspringen | Schritt 4 Punkt 2 (Bestand, eingefaltet) |
| `meeting-dump` | Tagesdatei (Dump-Text) + Frage-Block (§6.1 „je Meeting einer") | exakt | ueberspringen | „Doppel-Lauf-Schutz" (Bestand) |

`archive/` ist fuer ALLE Ziele ausgeschlossen (Kit-Konvention, wie `meeting-agenda`/
`meeting-dump`/`worker`). Die Wiedererfassung einer schon umgesetzten Sache ist damit bewusst
akzeptierte Restluecke — Regressions-Erkennung waere ein eigenes Feature, keine Dublette.

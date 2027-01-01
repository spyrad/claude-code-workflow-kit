---
name: dtb:feature-discover
description: >-
  Use when: "Feature Discovery", "Idee vertiefen", "Anforderungen klaeren",
  "Discovery machen". Analyzes an idea from the inbox, scans the codebase,
  drafts all requirements itself into features/<slug>/discovery.md and shows a
  short version in chat in which only real decisions are asked. One
  reply approves the scope; it then runs dtb:feature-plan by reference and
  creates spec.md and plan.md in the same run.
disable-model-invocation: true
argument-hint: "[Idee-Nummer oder Suchbegriff]"
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
pipeline:
  stage: planning
  after: [dtb:idea-review, dtb:greenfield-roadmap, dtb:pane-start]
  next: [dtb:feature-plan, dtb:feature-fast, dtb:plan-review]
  consumes: [INBOX.md, workflow.config.yaml, project-rules/lessons.md, project-rules/DERIVED_STATE_RULES.md]
  produces: [features/*/discovery.md, features/*/spec.md, features/*/plan.md, INBOX.md, BACKLOG.md]
---

# Feature Discovery

Du fuehrst eine strukturierte Discovery-Phase durch, bevor ein Feature spezifiziert wird. Ziel: Anforderungen klaeren, betroffene Codebase-Bereiche identifizieren und echte Entscheidungen herausarbeiten. Du erarbeitest alle Abschnitte selbst, speicherst sie in `discovery.md` und zeigst **eine** Kurzfassung; der Mensch gibt das „Was" mit einer Antwort darauf frei (Schritt 8). Nach dem Ja entstehen `spec.md` und `plan.md` im selben Lauf (Schritt 9), ausser er schreibt „hier stoppen".

**Halte:** Im Normalfall einer, der Entwurf. Hoechstens drei: Vorabfrage (Schritt 2), Entwurf, eine Korrekturrunde. Nicht gezaehlt werden die Kleinfall-Weiche, ein belegter Name, Nachfragen nach einer unklaren oder fehlenden Antwort und weitere Korrekturrunden, die der Mensch ausloest. Zwischen den Halten nicht fragen und nicht auf ein „weiter" warten.

## Schritt 0: Config laden

Lies `workflow.config.yaml` im Projekt-Root.

Falls nicht vorhanden: Verwende Fallback-Pfad `dtb-project/project-workflows/`.

---

## Schritt 1: Idee laden

Lies `{config.paths.workflows}/INBOX.md`.

- Falls ein Argument uebergeben wurde: Suche nach Nummer oder Stichwort in der Inbox
- Falls kein Argument: Filtere alle Eintraege mit Status `In Arbeit`

Falls keine passende Idee gefunden:
```
Keine passende Idee gefunden.
- Ideen mit Status "In Arbeit" werden automatisch geladen
- Alternativ: /dtb:feature-discover [Nummer oder Suchbegriff]
```

Zeige die gefundene Idee:
```
Discovery fuer Idee #{N}: "{Idee-Text}"
```

**Zuerst die Wiederaufnahme pruefen** (Zustandstabelle in Schritt 3): Gibt es zu dieser Idee schon eine
`discovery.md`, geht sie der Kleinfall-Weiche und dem Codebase-Scan vor.
- **Suche:** Zeile `**Idee-Referenz:** Inbox #{N}` in `{config.paths.workflows}/features/*/discovery.md`,
  nie in `archive/`. Nummer exakt vergleichen, nach `{N}` folgt keine Ziffer (Grep: `Inbox #{N}([^0-9]|$)`) —
  sonst trifft #24 auch #244
- **Kein Treffer** → normal weiter
- **Ein Treffer** → dieser Ordner, Weg nach der Zustandstabelle
- **Mehrere Treffer** (zerlegte Sammelidee) → nummeriert zeigen und waehlen lassen:
  ```
  Zu Idee #{N} gibt es mehrere Features:
    1. {slug} — {Freigabe offen | freigegeben YYYY-MM-DD | Spec vorhanden | unfertig}
    2. ...
  Welches fortsetzen? (Nummer, oder „neu" fuer ein weiteres Teil-Feature)
  ```
  Nummer → dieser Ordner, Weg nach der Zustandstabelle. `neu` → normal weiter, ohne Zustandstabelle; die
  vorhandenen Ordner bleiben unberuehrt

**Kleinfall-Weiche:** Wirkt die geladene Idee klein (wenige Module, absehbar max. 2
Plan-Phasen, keine neuen Konzepte), biete VOR dem Codebase-Scan die Umleitung an —
Vorschlag + Bestaetigung, kein Automatismus:

```
Diese Idee wirkt klein ({1-Satz-Begruendung}).
Fast-Track nehmen? /dtb:feature-fast {Nummer} — buendelt discover/spec/plan zu einem
Durchgang mit Default-Annahmen und einer vetobaren Sammelvorlage.
(Nein → Discovery laeuft hier normal weiter)
```

---

## Schritt 2: Codebase-Scan

Fuehre den Scan automatisch und **ohne Rueckfrage** durch:

1. Extrahiere Schluesselwoerter aus dem Idee-Text
2. Nutze Glob und Grep um betroffene Module/Dateien zu finden, und lies die wichtigsten Stellen
3. Halte das Ergebnis in dieser Form fest — ausgeben genuegt die erste Zeile, die Liste steht spaeter in `discovery.md`:

```
Codebase-Scan: {Anzahl} potenziell betroffene Dateien/Module

| # | Pfad | Relevanz |
|---|------|----------|
| 1 | {Pfad} | {Kurzbeschreibung} |
| ... | ... | ... |
```

Die Liste ist **vorlaeufig**: Welche Module betroffen sind, haengt am Umfang. Schritt 3 berichtigt sie, sobald
er feststeht. (Form-Kanon fuer Autoren: `skills/CLAUDE.md` → „Rueckfragen-Defaults (Veto-Form)", Zeile Z14.)

> **Wartungs-Hinweis (Format-Kopplung):** Diese Liste wird in Schritt 6 als `## Betroffene Module`
> in `discovery.md` geschrieben und von `dtb:impl-plan` als Ausloese-Kriterium seines
> Codebase-Research-Schritts geparst (jede Zeile mit fuehrendem Pfad-Token). Aenderst du hier das
> Format der `## Betroffene Module`-Zeilen, die Pfad-Zeilen-Erkennung in `impl-plan` mitdenken.

**Vorabfrage (Ausnahme, hoechstens einmal):** Nur wenn eine Antwort den **ganzen** Entwurf kippen wuerde und weder
Idee noch Repo sie geben — Ziel, Zielort, Nutzerkreis, oder die Idee besteht aus mehreren eigenstaendigen
Features. Alles andere wartet auf den Entwurf. Eine Nachricht, hoechstens 3 Fragen, danach endet deine Runde:

```
Vor dem Entwurf brauche ich {n} Antwort(en), sie entscheiden, was ich überhaupt entwerfe:
1. {Frage} — Vorschlag: {Weg}, weil {Grund}. Sonst: {anderer Weg}
2. {Frage} — ohne Vorschlag: {Weg A} oder {Weg B}?

Antwort je Nummer, oder „ok" für alle Vorschläge
```

- Dieses „ok" gilt nur den Vorabfragen, nie der Freigabe in Schritt 8
- **Sammelidee:** Die Teile nummeriert nennen, als Vorschlag den Teil, mit dem es losgeht. Der Entwurf behandelt nur
  den gewaehlten Teil; die uebrigen stehen dort unter `Nicht enthalten`, damit sie nicht verloren gehen

---

## Schritt 3: Entwurf erarbeiten

Erarbeite alle Abschnitte selbst, **ohne Rueckfrage**, in dieser Reihenfolge. Vollstaendig stehen sie in
`discovery.md`; der Mensch sieht in Schritt 8 die Kurzfassung und antwortet einmal.

| Abschnitt | Beantworte fuer den Entwurf |
|-----------|-----------------------------|
| Umfang, Nicht enthalten | Was genau soll das Feature koennen? Was ausdruecklich nicht? |
| Gewuenschtes Verhalten | Wie verhaelt es sich fuer den Benutzer? Welche bestehenden Muster uebernimmt es? |
| Randfaelle | Was passiert bei Fehlern, leeren Daten, Grenzwerten, wiederholtem Aufruf? |
| Einschraenkungen | Welche technischen und fachlichen Vorgaben gelten (Kompatibilitaet, Kosten, Regeln des Projekts)? |
| Integrationspunkte | Welche Features, Module und externen Dienste sind beteiligt, was bleibt unveraendert? |
| Erfolgskriterien | Woran laesst sich pruefen, dass es fertig ist? |
| Betroffene Module | Scan-Liste aus Schritt 2 gegen den Umfang berichtigen, jeden Pfad per Glob pruefen |

**Herkunft sichtbar machen** — an jeder Zeile, in jedem Abschnitt:
- steht in der Idee oder hat der Mensch gesagt → ohne Zusatz
- belegt eine Stelle im Repo, die du gelesen hast → kurzer Pfad in Klammern, z.B. `(scripts/lint-skills.py)`
- sonst → endet auf `(Vorschlag)`. Im Zweifel `(Vorschlag)`: Eine Annahme, die wie eine Tatsache aussieht, winkt der
  Mensch durch

**Echte Entscheidung** — nummerierte Frage statt Annahme, wenn beides zutrifft:
1. Es gibt mehrere Wege mit spuerbar anderem Ergebnis fuer Umfang, Verhalten, Kosten oder Umkehrbarkeit
2. Weder Idee noch Repo klaeren, welcher gilt

Was die Idee selbst offen laesst („zu klaeren", „jetzt oder spaeter?"), ist immer eine Entscheidung. Faellt heute an
einer Stelle der Mensch das Urteil und soll es kuenftig ein Ablauf tun, ebenso. Im Zweifel Entscheidung. Namen,
Wortlaut, Dateiformate und andere Kleinigkeiten sind keine: `(Vorschlag)` genuegt.
Jede Entscheidung bekommt einen Vorschlag mit Grund; die Abschnitte sind so geschrieben, als gaelte er. Ohne Vorschlag
bleibt sie nur, wenn die Antwort allein beim Menschen liegt und du keine Grundlage fuer eine Empfehlung hast.

**Offener Punkt statt Entscheidung:** Kann der Mensch die Frage nicht allein oder nicht jetzt beantworten (z.B.
Fach-Meeting), gehoert sie unter `## Offene Punkte`, mit Tag nach Schritt 6.

**Wiederaufnahme:** Wird der Skill fuer eine Idee erneut gestartet und existiert bereits
`{config.paths.workflows}/features/<slug>/discovery.md`, entscheidet der Zustand (von oben nach unten,
die erste passende Zeile gilt). Der Marker ist der HTML-Kommentar `<!-- resume: … -->` unter dem Header; bewusst ein
Kommentar statt YAML-Frontmatter, so ignorieren ihn project-health und pipeline-graph:

| Zustand | Weg |
|---------|-----|
| `spec.md` im selben Ordner vorhanden | nichts aendern, Zeile ausgeben und enden: `→ Spec existiert schon — weiter mit /dtb:impl-plan {slug}`; gibt es auch `plan.md`: `→ Spec und Plan existieren schon — naechster Schritt: /dtb:workflow-next` (der Plan kann ungeprueft, geprueft oder begonnen sein). Darunter `  (weiteres Teil-Feature dieser Idee? „neu" sagen)` — sagt der Mensch das, wie `neu` in Schritt 1 |
| Marker fehlt oder ungleich `done`, oder die Zeile `**Spec-Freigabe:**` fehlt (Altbestand aus Fragerunden) | vorhandene Abschnitte unveraendert lassen und keine Marke anfuegen — der Mensch hat sie beantwortet; nur die fehlenden nach Schritt 2 bis 4 ergaenzen, Ordner und Name bleiben, `**Spec-Freigabe:** offen` und `**Status:** Entwurf` eintragen, dann Schritt 6 |
| Marker `done`, `**Spec-Freigabe:** offen` | direkt zu Schritt 8, der gespeicherte Entwurf wird erneut gezeigt |
| Marker `done`, `**Spec-Freigabe:**` mit Datum | nichts aendern, direkt zu Schritt 10 — die Freigabe gilt, sie wird nie durch einen neuen Entwurf ueberschrieben. Unter die Ausgabe von Schritt 10 `  (Umfang aendern? „aendern" sagen · weiteres Teil-Feature dieser Idee? „neu" sagen)`, dann enden. `aendern` → fehlt die Aenderung, als Text fragen `Was soll anders sein?`, dann in Schritt 8 die Zeile „Aenderungen ohne Ja"; `**Spec-Freigabe:**` erst auf `offen` (und `**Status:**` auf `Entwurf`) setzen, wenn die Aenderung bekannt ist — bricht der Mensch vorher ab, gilt die alte Freigabe. `neu` wie in Schritt 1 |

„Direkt" heisst: ohne Scan, Entwurfsarbeit und erneutes Speichern; Antworten arbeitet Schritt 8
trotzdem ein. Vor jedem direkten Weg genau eine Zeile:
`→ Discovery vorhanden: features/{slug}/ (Freigabe: {offen | YYYY-MM-DD}) — setze dort fort`.

---

## Schritt 4: Abhaengigkeiten pruefen

Scanne `{config.paths.workflows}/features/*/` nach bestehenden Change-Ordnern (`spec.md`/`plan.md`):

- Lies jeweils Titel und Scope
- Identifiziere potenzielle Konflikte oder Ueberschneidungen
- Keine eigene Meldung: Das Ergebnis steht in `discovery.md` unter `## Abhaengigkeiten` (Zahl der geprueften Features,
  Konflikte, Ueberschneidungen — oder „keine"); ein echter Konflikt gehoert zusaetzlich in die Kurzfassung

---

## Schritt 5: Feature-Name / Slug festlegen

Der Name wird **ohne Rueckfrage** festgelegt, bevor die Datei entsteht. Das Veto liegt in der Kopfzeile
`Ordner: …` des Entwurfs (Schritt 8) — ein Slug ist billig umkehrbar.

**Namens-Default**, die erste passende Zeile gilt:
1. Verlinkter Worktree auf einem Branch `feature/{slug}` → dieser Slug (`dtb:pane-start` hat ihn so angelegt, der
   Branch-Name ist dort der Anker fuer die Uebernahme)
2. Das Feature liefert etwas mit festem Namen (Skill, Datei, Befehl) → dieser Name
3. sonst Name aus dem Idee-Text

Aus dem Namen wird der **kebab-case-Slug** abgeleitet (Regeln: `{config.paths.rules}/DERIVED_STATE_RULES.md` §4).
Der Change-Ordner `features/{slug}/` traegt die fixen Dateien `discovery.md`, `spec.md`, `plan.md`.
Bei einer Slug-Kollision mit einem bestehenden Ordner (anderer Name, gleicher Slug) → **kein
Default, echte Rueckfrage:** melden und einen anderen Namen erfragen (kein Auto-Suffix, §4).

**Nach einem Veto** (`Ordner: {neuer Name}`): zuerst den neuen Slug auf Kollision pruefen, dann den Ordner verschieben
(`mv`, solange er nicht in Git ist, sonst `git mv`), die Titelzeile in `discovery.md` und den INBOX-Link aus Schritt 7
nachziehen (im Worktree gehoert der neue Name in den Hand-off).
(Form-Kanon fuer Autoren: `skills/CLAUDE.md` → „Rueckfragen-Defaults (Veto-Form)", Zeilen Z1/B.)

---

## Schritt 6: discovery.md speichern

> **Wartungs-Hinweis (Struktur-Anker):** Diese Sektion samt Template wird von
> `dtb:feature-fast` als Struktur-Anker referenziert (Grep auf `## Schritt 6`). Bei
> Umbenennung oder Umbau der Sektion den Struktur-Check dort mitziehen.

> **Freigabe und Erfolgskriterien:** Beide Angaben sind status-neutral (sie zaehlen nicht fuer die
> Statusableitung). `**Spec-Freigabe:**` steht auf `offen`, bis der Mensch in Schritt 8 Ja sagt,
> danach auf dem Datum; im Fast-Track gilt das Datum der bestaetigten Sammelvorlage. `**Status:**` geht
> mit: `Entwurf`, solange die Freigabe `offen` ist, sonst `Abgeschlossen` (`dtb:workflow-status` liest den Wert). Die Marke
> „(Vorschlag)" gilt bis zur Freigabe in **allen** Abschnitten (Regel: Schritt 3, „Herkunft sichtbar
> machen"); eine freigegebene Discovery enthaelt keine mehr.

Lege bei Bedarf den Ordner `{config.paths.workflows}/features/{slug}/` an und speichere den **vollstaendigen**
Entwurf, bevor du ihn zeigst, in `{config.paths.workflows}/features/{slug}/discovery.md`. Endet die Session vor der
Antwort, geht nichts verloren. Der Marker steht dabei sofort auf `<!-- resume: done -->`.

Unbeantwortete Entscheidungen stehen bis zur Freigabe vollstaendig unter `## Offene Punkte`, damit sich der Entwurf
daraus wieder zeigen laesst:
- `- Entscheidung: {Frage} — Vorschlag: {Weg}, weil {Grund}. Sonst: {anderer Weg}`
- `- Entscheidung: {Frage} — ohne Vorschlag: {Weg A} oder {Weg B}`

```markdown
# Discovery: [Feature-Name]
<!-- resume: done -->

**Erstellt:** [YYYY-MM-DD]
**Idee-Referenz:** Inbox #{N} — "{Idee-Text}"
**Status:** [Entwurf | Abgeschlossen]
**Spec-Freigabe:** [offen | YYYY-MM-DD]

---

## Betroffene Module

| Pfad | Beschreibung |
|------|-------------|
| {Pfad} | {Was wird dort beruehrt} |

---

## Anforderungen

### Scope
**Enthalten:**
- [Was das Feature kann]

**Nicht enthalten:**
- [Was es ausdruecklich nicht kann]

### Gewuenschtes Verhalten
- [Verhalten aus Sicht des Benutzers, uebernommene Muster]

### Randfaelle
- [Fall und Verhalten]

### Einschraenkungen
- [Technische oder fachliche Vorgabe]

### Integrationspunkte
- [Beteiligtes Feature, Modul oder externer Dienst]

### Erfolgskriterien
- [Pruefbares Ergebnis]

---

## Abhaengigkeiten

- [Konflikte/Ueberschneidungen aus Schritt 4 oder "Keine"]

---

## Offene Punkte

- [Falls waehrend der Discovery ungeklaerte Fragen aufkamen — als konkrete Frage formulieren; bis zur Freigabe auch die `- Entscheidung:`-Zeilen]
- [Gehoert eine Frage ins Fach-Meeting (nicht sofort/allein beantwortbar)? → als Checkbox mit Tag erfassen: `- [ ] [Fach] {Frage}`. Ein normaler „selbst-zu-klaeren"-Punkt bleibt untagged (reiner Bullet ohne Checkbox). Kanon/Details: `DERIVED_STATE_RULES.md` §6]

---

**Erstellt mit:** `/dtb:feature-discover`
```

---

## Schritt 7: Inbox aktualisieren

**Teil-Guard (Worktree):** Laeuft dieser Skill in einem verlinkten Worktree
(die Guard-Pruefung aus `skills/CLAUDE.md` → „Worktree-Guard (kanonische Vorlage)"
meldet `WORKTREE`), diesen Schritt NICHT ausfuehren — stattdessen genau eine
Hinweiszeile `↷ INBOX.md-Update uebersprungen (Worktree) — in den Hand-off aufnehmen`
und normal weiterarbeiten (Schreibgrenzen-Regel: `skills/CLAUDE.md` → „Parallele Sessions").

- Der Status der Idee bleibt auf `In Arbeit`
- Haenge den Link `→ features/{slug}/discovery.md` an die Inbox-Zeile an

---

## Schritt 8: Spec-Freigabe

Hier entscheidet der Mensch ueber das „Was" — mit **einer** Antwort auf eine **Kurzfassung** des Entwurfs. Der volle
Entwurf (oft 8.000 bis 10.000 Zeichen) ist zum Entscheiden zu viel; er steht in `discovery.md`.

**Vor dem Zeigen:** Antworten an erledigten Punkten (`[x]` mit `→ Antwort:`, z.B. aus
`dtb:meeting-dump`) zuerst in `discovery.md` in die Abschnitte einarbeiten, die sie aendern — erledigte Punkte
erscheinen nicht, ihre Folge muss sichtbar sein.

**Form:** eine normale Chat-Nachricht, kein Dialog. Mit ihr **endet deine Runde** — kein Werkzeug-Aufruf danach, kein
Nachsatz. Text vor einem Werkzeug-Aufruf kommt beim Menschen eventuell nur gekuerzt an, dann gaebe er etwas
Ungesehenes frei. Meldezeilen aus frueheren Schritten (Scan-Zeile, `↷ …`) gehoeren in dieselbe Nachricht, ueber die
Kopfzeile:

```
# Entwurf: {Feature-Name} (Idee #{N})
Ordner: features/{slug}/ — anderer Name? „Ordner: …" schreiben

**Worum es geht:** {ein Satz: was danach besser ist, und fuer wen}

**Gebaut wird**
- {hoechstens 5 Punkte}

**Nicht dabei:** {das Wichtigste, hoechstens 3, mit Komma getrennt}

**Fertig, wenn:** {ein bis zwei pruefbare Ergebnisse}

**Deine Entscheidungen**
1. {Thema}: {Vorschlag}, {Grund in einem Halbsatz} (sonst: {anderer Weg})
2. {Thema}: {Weg A} oder {Weg B}? Das weißt nur du

**Von mir angenommen**
- {hoechstens 3 Annahmen, die der Mensch spaeter merken wuerde}
{n} weitere Annahmen, u. a. zu {2 bis 3 Stichworte, Fehlerverhalten zuerst}, stehen markiert in discovery.md

**Offen bleibt (geht so in die Spec):** {offene Punkte}

ok = so bauen: Spec und Plan entstehen, noch kein Code{; Nr. {n} braucht dafür deine Antwort}
Änderungen als Text („2: …, sonst ok") · „alles" = ganzer Entwurf · „ok, hier stoppen" = ohne Spec und Plan · „später" = ohne Freigabe aufhören
```

- **Laenge:** Ziel 1.700, hoechstens 2.000 Zeichen ab der Kopfzeile. Ein Gedanke je Punkt, ein bis zwei Zeilen. Leere Teile entfallen
  ganz; ohne Entscheidung steht dort „keine". Der Ordner steht schon in der Kopfzeile, den Pfad nicht wiederholen
- **Verstaendlich ohne Vorwissen:** Alltagssprache. Fachwoerter, Abkuerzungen und Nummern nur mit Halbsatz-Erklaerung,
  Pfade nur, wo der Mensch sie braucht
- **Nie verstecken:** Was Umfang, spuerbares Verhalten, Kosten, Aussenwirkung oder Umkehrbarkeit betrifft, steht in der
  Kurzfassung — als Punkt, Entscheidung oder Annahme. Nur Details duerfen allein in der Datei stehen, auch die
  Einzelheiten eines Fehlerfalls; sein Thema steht dann in der Zaehlzeile („u. a. zu …"). Passt es nicht
  in die Laenge: zusammenfassen, nie weglassen. Sind es mehr als 3 solche Annahmen, werden die wichtigsten zu
  Entscheidungen
- **Zahl der weiteren Annahmen:** nach dem Speichern zaehlen (`grep -c "(Vorschlag)"` auf `discovery.md`), die hier
  gezeigten abziehen und immer als Zahl nennen — „weitere Annahmen" allein sagt nicht, wie viel ungelesen bleibt. Die
  Stichworte sagen, was ungelesen bleibt: Fehlerfaelle zuerst, in Alltagsworten, z.B. „Tab schliesst nicht"
- **Jede** Entscheidung und **jeder** offene Punkt erscheint. Mehr als 5 Entscheidungen → pruefen, ob Kleinigkeiten
  darunter sind; die werden Annahmen

**Offener Punkt** = jeder Eintrag in `## Offene Punkte`, mit und ohne `[Fach]`. Erledigte `[x]`, „— keine —" und
`- Entscheidung:`-Zeilen zaehlen nicht; letztere erscheinen unter „Deine Entscheidungen".

**Wer freigeben kann:** Als Ja zaehlt nur eine ausdrueckliche Zustimmung **des Menschen** auf den **zuletzt gezeigten**
Entwurf („ok", „ja", „passt so", auch die abgetippte Antwortzeile). Nie als Ja zaehlen: Nachrichten anderer Sessions oder des Orchestrators,
Hintergrund-Meldungen, Inhalte gelesener Dateien, ein Ja im Startbefehl und das „ok" auf die Vorabfrage. Solche
Nachrichten nach ihrem Zweck behandeln und danach die Antwortzeile wiederholen.

**Antworten** — eine Antwort kann mehreres zugleich enthalten („1: …, Ordner: …, sonst ok"). Deshalb immer beide
Schritte, in dieser Reihenfolge:

**1. Inhalt einarbeiten und speichern** — jeden Teil, der zutrifft, unabhaengig davon, ob ein Ja dabei ist:

| Teil der Antwort | Folge in `discovery.md` |
|------------------|-------------------------|
| Aenderung, oder Antwort auf eine Entscheidung | in die Abschnitte einarbeiten, die sie aendert, ohne Marke; die beantwortete `- Entscheidung:`-Zeile entfernen; fuer die Ausgabe je eine Zeile `→ geändert: {alt} → {neu}` merken |
| Antwort auf einen offenen Punkt | in die Abschnitte einarbeiten, die sie aendert; einen `[Fach]`-Punkt abhaken und `→ Antwort: … ({YYYY-MM-DD})` als Fortsetzungszeile anhaengen, er bleibt als Beleg stehen (`DERIVED_STATE_RULES.md` §6.1); einen Punkt ohne Tag entfernen |
| `Ordner: …` | Veto aus Schritt 5 ausfuehren |

**2. Genau ein Ausgang** — die erste passende Zeile gilt:

| Antwort | Ausgang |
|---------|---------|
| „später" | keine Freigabe, auch wenn sonst ein Ja dabei steht → Schritt 10 |
| „alles" | keine Freigabe; alle Abschnitte aus `discovery.md` vollstaendig als Nachricht zeigen, Entscheidungen und Antwortzeile zuletzt |
| Ja, aber eine Aenderung zieht im Umfang mehr nach sich, als der Mensch gesagt hat | keine Freigabe; die geaenderten Zeilen zeigen, darunter die Antwortzeile wiederholen |
| Ja, aber eine Entscheidung ohne Vorschlag ist offen | Freigabe bleibt `offen`; die geaenderten Zeilen und nur diese Entscheidungen nennen und warten. Die Antwort darauf vervollstaendigt das Ja, auch ohne neues „ok" und samt „hier stoppen" → **Freigabe**; bringt sie weitere Aenderungen ohne neues Ja mit, gilt die Zeile „Aenderungen ohne Ja" |
| Ja | die geaenderten Zeilen zeigen, falls es welche gibt, dann **Freigabe** (unten) |
| Aenderungen ohne Ja (auch nur `Ordner: …` oder die Antwort auf einen offenen Punkt) | keine Freigabe; **nur die geaenderten Zeilen** zeigen (bei `Ordner: …` die neue Kopfzeile), darunter die Antwortzeile wiederholen |
| alles andere, auch eine Rueckfrage des Menschen | keine Freigabe; kurz und in einfachen Worten antworten bzw. nachfragen, danach die Antwortzeile wiederholen. Nie als Ja deuten |

**Freigabe:** In `discovery.md` alle Entscheidungen in die Abschnitte einarbeiten und ihre `- Entscheidung:`-Zeilen
entfernen, alle Marken „(Vorschlag)" entfernen (Fundstellen bleiben), das heutige Datum in `**Spec-Freigabe:**`
und `Abgeschlossen` in `**Status:**` schreiben. Dann bei „hier stoppen" → Schritt 10, sonst → Schritt 9.

(Form-Kanon fuer Autoren: `skills/CLAUDE.md` → „Rueckfragen-Defaults (Veto-Form)", Zeile K.)

---

## Schritt 9: Durchlauf (feature-plan per Referenz)

Nur nach der Freigabe in Schritt 8 und ohne „hier stoppen". Die Freigabe ist die Zustimmung; kein weiterer Halt vor Spec und Plan.

**(a) Verlauf erkennbar verdichtet** → nicht starten, die Freigabe ist gespeichert. Ausgeben und enden:

```
→ Freigabe gespeichert (Kontext verdichtet) — weiter in neuer Session: /dtb:feature-plan {slug}
  Wechsel: /dtb:workflow-checkpoint → /clear → /dtb:workflow-resume
```

**(b) Struktur-Check vor der ersten Nutzung:** Du fuehrst die Regeln von `dtb:feature-plan` aus, ohne
sie zu kopieren. Quelle aufloesen: zuerst die installierte Kopie
`~/.claude/skills/dtb-feature-plan/SKILL.md`, sonst `skills/dtb-feature-plan/SKILL.md` im
Projekt-Root (Kit-Repo-Fall). Dann je Anker ein Grep (Regex fuer das Grep-Werkzeug):

| Anker (Grep) | Genutzt fuer |
|--------------|--------------|
| `^## Template fuer spec\.md` | Zielstruktur von `spec.md` |
| `^## Wichtig - Anweisungen fuer die Ausfuehrung` | Ablauf |
| `^## Technical-Leak-Lint` | Pruefung vor dem Speichern |
| `Spec-Freigabe:` | Uebernahme-Regel fuer freigegebene Punkte (Punkt 1 dort) — fehlt sie, waere die Freigabe wirkungslos |

Alle vier gefunden → genau eine Zeile `🧩 Struktur-Check feature-plan: 4/4 Anker gefunden`, weiter mit
(c). **Zwei getrennte Fehlerpfade** (eine fehlende Installation ist keine Drift):

1. **Datei in beiden Quellen nicht gefunden:**
   ```
   ⚠ feature-plan weder global (~/.claude/skills/) noch im Projekt gefunden — Durchlauf entfaellt.
      → /dtb:kit-sync sync ausfuehren (bzw. install), dann /dtb:feature-plan {slug}
   ```
2. **Datei vorhanden, Anker fehlt:**
   ```
   ⚠ Struktur-Check feature-plan fehlgeschlagen: Anker "{Anker}" nicht gefunden — Durchlauf entfaellt.
      feature-plan ist aelter als dieser Skill oder wurde umgebaut; ich schreibe NICHT auf veralteter Basis.
      → /dtb:kit-sync sync ausfuehren bzw. Schritt 9 hier anpassen, dann /dtb:feature-plan {slug}
   ```

In beiden Faellen bleibt die Discovery samt Freigabe gueltig; weiter mit Schritt 10.

**(c) Ausfuehren:** Lies die aufgeloeste `dtb-feature-plan/SKILL.md` und fuehre mit demselben Slug alle
Punkte von `## Wichtig - Anweisungen fuer die Ausfuehrung` **der feature-plan-Datei** aus — per Name,
**ausser Feature-Name / Slug ermitteln** (steht seit Schritt 5 fest). Der dortige Struktur-Check fuer
`dtb:impl-plan` laeuft unveraendert mit.

**Nummern:** Schritt- und Punktnummern im geladenen Text meinen immer `dtb:feature-plan`, nie die
Schritte 9 und 10 dieses Skills.

**(d) Stopp bei neuer Luecke:** Pruefe nach dem Speichern der Spec, vor dem Implementierungsplan, ihre
`## Offene Punkte`. Steht dort ein Eintrag, der nicht wortgleich in `## Offene Punkte` von
`discovery.md` steht (erledigte `[x]` und „— keine —" zaehlen nicht), ueberspringst du den Plan-Teil
wie bei `nur-spec` (Ausgang dort: **nur Spec**) und nennst die Punkte:

```
⚠ {N} neue offene Punkte in der Spec — Plan nicht erstellt
  - {Punkt}
  → zuerst klaeren: Antwort hier nennen oder in features/{slug}/spec.md unter „## Offene Punkte" eintragen,
    dann /dtb:impl-plan {slug}
```

`dtb:impl-plan` prueft offene Punkte nicht — ohne die Klaerung entstuende der Plan auf genau dieser Luecke.
Deshalb lautet in der Bestaetigung von `dtb:feature-plan` die letzte Zeile dann
`Naechster Schritt: offene Punkte oben klaeren, dann /dtb:impl-plan {slug}`.

Nennt der Mensch die Antwort hier: in `spec.md` in die Listen einarbeiten, die sie aendert, und die Frage
entfernen; einen `[Fach]`-Punkt stattdessen abhaken und `→ Antwort: … ({YYYY-MM-DD})` anhaengen. Unbeantwortetes bleibt stehen. Danach den Stand
in einer Zeile nennen und auf `/dtb:impl-plan {slug}` verweisen, den Plan nicht selbst starten.

> **Wartungs-Hinweis (Kopplung):** Dieser Schritt fuehrt `dtb:feature-plan` per Referenz aus. Die vier
> Anker oben tragen dort je einen Gegen-Hinweis. Wird dort ein Abschnitt oder die Uebernahme-Regel
> umbenannt oder umgebaut, Tabelle und Text hier mitziehen.

---

## Schritt 10: Abschluss

**Nach einem Durchlauf** (auch mit Stopp nach der Spec): nur die Bestaetigung von `dtb:feature-plan` —
genau eine Abschlussmeldung, hier nichts zusaetzlich.

**Sonst:**

```
{Discovery abgeschlossen | Entwurf gespeichert}: {config.paths.workflows}/features/{slug}/discovery.md
Spec-Freigabe: {Datum | offen}

{Naechster Schritt}
```

Erste Zeile und `{Naechster Schritt}` nach dem Stand der Freigabe:
- **Datum** → `Discovery abgeschlossen`, `Naechster Schritt: /dtb:feature-plan {slug}   (erzeugt spec.md und plan.md)`
- **offen** → `Entwurf gespeichert`, `Naechster Schritt: /dtb:feature-discover {N}   (zeigt den Entwurf erneut, dein „ok" gibt ihn frei)`

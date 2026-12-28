---
name: dtb:feature-discover
description: >-
  Use when: "Feature Discovery", "Idee vertiefen", "Anforderungen klaeren",
  "Discovery machen". Analyzes an idea from the inbox, scans the codebase for
  affected modules, gathers requirements through structured questions, and
  produces a features/<slug>/discovery.md. Ends with one explicit approval of
  the scope; after a yes it runs dtb:feature-plan by reference and creates
  spec.md and plan.md in the same run.
disable-model-invocation: true
argument-hint: "[Idee-Nummer oder Suchbegriff]"
allowed-tools: Read, Write, Glob, Grep, Bash, AskUserQuestion
pipeline:
  stage: planning
  after: [dtb:idea-review, dtb:greenfield-roadmap, dtb:pane-start]
  next: [dtb:feature-plan, dtb:feature-fast, dtb:plan-review]
  consumes: [INBOX.md, workflow.config.yaml, project-rules/lessons.md, project-rules/DERIVED_STATE_RULES.md]
  produces: [features/*/discovery.md, features/*/spec.md, features/*/plan.md, INBOX.md, BACKLOG.md]
---

# Feature Discovery

Du fuehrst eine strukturierte Discovery-Phase durch, bevor ein Feature spezifiziert wird. Ziel: Anforderungen klaeren, betroffene Codebase-Bereiche identifizieren und offene Fragen abarbeiten. Am Ende gibt der Mensch das „Was" einmal ausdruecklich frei (Schritt 8); nach dem Ja entstehen `spec.md` und `plan.md` im selben Lauf (Schritt 9), ausser er waehlt „hier stoppen".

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

Fuehre einen automatischen Scan durch:

1. Extrahiere Schluesselwoerter aus dem Idee-Text
2. Nutze Glob und Grep um betroffene Module/Dateien zu finden
3. Zeige die Ergebnisse:

```
Codebase-Scan: {Anzahl} potenziell betroffene Dateien/Module

| # | Pfad | Relevanz |
|---|------|----------|
| 1 | {Pfad} | {Kurzbeschreibung} |
| ... | ... | ... |

→ weiter = Liste uebernehmen · oder Pfade nennen, die fehlen oder wegfallen
```

Die Liste ist ein **Vorschlag mit Veto** (Textzeile): „weiter" uebernimmt sie unveraendert,
genannte Pfade werden ergaenzt bzw. gestrichen (neue Pfade per Glob verifizieren). Erst danach
zu Schritt 3. (Form-Kanon fuer Autoren: `skills/CLAUDE.md` → „Rueckfragen-Defaults (Veto-Form)", Zeile Z14.)

> **Wartungs-Hinweis (Format-Kopplung):** Diese Liste wird in Schritt 6 als `## Betroffene Module`
> in `discovery.md` geschrieben und von `dtb:impl-plan` als Ausloese-Kriterium seines
> Codebase-Research-Schritts geparst (jede Zeile mit fuehrendem Pfad-Token). Aenderst du hier das
> Format der `## Betroffene Module`-Zeilen, die Pfad-Zeilen-Erkennung in `impl-plan` mitdenken.

---

## Schritt 3: Klaerungsfragen

Gehe Kategorie fuer Kategorie durch. Stelle pro Kategorie die Fragen und warte auf Antwort, bevor die naechste Kategorie kommt.

**Wiederaufnahme (leichtgewichtig):** Nach jeder beantworteten Kategorie speichere den
DISCOVERY-Entwurf (Schritt-6-Template, so weit befuellt) mit einem Resume-Marker als
**HTML-Kommentar** direkt unter dem Header: `<!-- resume: {zuletzt beantwortete Kategorie, z.B. 3c} -->`.
Bewusst ein Kommentar statt YAML-Frontmatter — so ignorieren project-health und pipeline-graph
den DISCOVERY-Konsum unveraendert.

Wird der Skill fuer eine Idee erneut gestartet und existiert bereits
`{config.paths.workflows}/features/<slug>/discovery.md`, entscheidet der Zustand (von oben nach unten,
die erste passende Zeile gilt):

| Zustand | Weg |
|---------|-----|
| `spec.md` im selben Ordner vorhanden | nichts aendern, Zeile ausgeben und enden: `→ Spec existiert schon — weiter mit /dtb:impl-plan {slug}`; gibt es auch `plan.md`: `→ Spec und Plan existieren schon — naechster Schritt: /dtb:workflow-next` (der Plan kann ungeprueft, geprueft oder begonnen sein). Darunter `  (weiteres Teil-Feature dieser Idee? „neu" sagen)` — sagt der Mensch das, wie `neu` in Schritt 1 |
| Marker ungleich `done` | anbieten, ab der naechsten Kategorie fortzusetzen (bereits beantwortete Kategorien nicht erneut fragen) |
| Marker `done`, `**Spec-Freigabe:** offen` | direkt zu Schritt 8 |
| Marker `done`, `**Spec-Freigabe:**` mit Datum | nichts aendern, direkt zu Schritt 10 — die Freigabe gilt, sie wird nie durch einen neuen Entwurf ueberschrieben. Unter die Ausgabe von Schritt 10 `  (Umfang aendern? „aendern" sagen · weiteres Teil-Feature dieser Idee? „neu" sagen)`, dann enden. `aendern` → Ausgang **Korrekturen** in Schritt 8; `**Spec-Freigabe:**` erst auf `offen` setzen, wenn die Aenderung bekannt ist — bricht der Mensch vorher ab, gilt die alte Freigabe. `neu` wie in Schritt 1 |
| sonst (Altbestand ohne Freigabe-Zeile) | normal weiter mit Kleinfall-Weiche und Scan |

„Direkt" heisst: ohne Fragerunden, Scan und erneutes Speichern des Entwurfs; Antworten arbeitet Schritt 8
trotzdem ein. Vor jedem direkten Weg genau eine Zeile:
`→ Discovery vorhanden: features/{slug}/ (Freigabe: {offen | YYYY-MM-DD}) — setze dort fort`.

### 3a: Scope

```
Scope-Klaerung:
1. Was genau soll das Feature koennen?
2. Was soll es explizit NICHT koennen?
```

### 3b: Gewuenschtes Verhalten

```
Gewuenschtes Verhalten:
1. Wie soll es sich fuer den Benutzer anfuehlen/verhalten?
2. Gibt es bestehende UX-Muster die uebernommen werden sollen?
```

### 3c: Randfaelle

```
Randfaelle:
1. Was passiert bei Fehlern?
2. Wie wird mit leeren Daten oder Grenzwerten umgegangen?
3. Gibt es bekannte Edge Cases?
```

### 3d: Einschraenkungen

```
Einschraenkungen:
1. Gibt es technische Constraints (Performance, Kompatibilitaet, etc.)?
2. Gibt es fachliche Constraints (Regulatorik, Business Rules, etc.)?
```

### 3e: Integrationspunkte

```
Integrationspunkte:
1. Welche bestehenden Features/Module sind betroffen?
2. Gibt es externe Abhaengigkeiten (APIs, Services, etc.)?
```

---

## Schritt 4: Abhaengigkeiten pruefen

Scanne `{config.paths.workflows}/features/*/` nach bestehenden Change-Ordnern (`spec.md`/`plan.md`):

- Lies jeweils Titel und Scope
- Identifiziere potenzielle Konflikte oder Ueberschneidungen
- Melde Ergebnisse:

```
Abhaengigkeits-Check:
  Bestehende Features: {N}
  Potenzielle Konflikte: {Liste oder "keine"}
  Ueberschneidungen: {Liste oder "keine"}
```

---

## Schritt 5: Feature-Name / Slug festlegen

Der Name ist ein **Vorschlag mit Veto** (Textzeile, keine Optionsliste) — ein Slug ist per
`git mv` billig umkehrbar, der Vorschlag wurde in 30 von 33 Laeufen unveraendert uebernommen:

```
Feature-Name: {Name}  →  Ordner: features/{slug}/  (Vorschlag)
→ weiter = uebernehmen · oder anderen Namen nennen
```

**Namens-Default:** Liefert das Feature etwas mit festem Namen (Skill, Datei, Befehl), uebernimmt
der Slug diesen Namen — im Vorschlag kurz begruenden, z.B. „(Vorschlag — Feature liefert den Skill
dtb:idea-rank)". Sonst: Name aus dem Idee-Text.

Aus dem Namen wird der **kebab-case-Slug** abgeleitet (Regeln: `{config.paths.rules}/DERIVED_STATE_RULES.md` §4).
Der Change-Ordner `features/{slug}/` traegt die fixen Dateien `discovery.md`, `spec.md`, `plan.md`.
Bei einer Slug-Kollision mit einem bestehenden Ordner (anderer Name, gleicher Slug) → **kein
Vorschlag, echte Rueckfrage:** melden und einen anderen Namen erfragen (kein Auto-Suffix, §4).

**„(Recommended)"-Muster:** Gilt nur noch fuer einen etwaigen Scope-Schnitt (wenn eine Sammelidee
in mehrere Features zerlegt wird) — die empfohlene Option als erste listen und mit `(Recommended)`
markieren. Die offenen Klaerungsfragen (3a-3e) bleiben Freitext ohne Optionsliste.
(Form-Kanon fuer Autoren: `skills/CLAUDE.md` → „Rueckfragen-Defaults (Veto-Form)", Zeilen Z1/B.)

---

## Schritt 6: discovery.md speichern

> **Wartungs-Hinweis (Struktur-Anker):** Diese Sektion samt Template wird von
> `dtb:feature-fast` als Struktur-Anker referenziert (Grep auf `## Schritt 6`). Bei
> Umbenennung oder Umbau der Sektion den Struktur-Check dort mitziehen.

> **Freigabe und Erfolgskriterien:** Beide Angaben sind status-neutral (sie zaehlen nicht fuer die
> Statusableitung). `**Spec-Freigabe:**` steht auf `offen`, bis der Mensch in Schritt 8 Ja sagt,
> danach auf dem Datum; im Fast-Track gilt das Datum der bestaetigten Sammelvorlage. Die
> Erfolgskriterien werden nicht eigens erfragt: Leite sie aus 3a–3e ab. Was der Mensch nicht selbst
> so gesagt hat, endet auf „(Vorschlag)".

Lege bei Bedarf den Ordner `{config.paths.workflows}/features/{slug}/` an und speichere in
`{config.paths.workflows}/features/{slug}/discovery.md` (setzt den Resume-Marker aus
Schritt 3 final auf `<!-- resume: done -->`):

```markdown
# Discovery: [Feature-Name]
<!-- resume: done -->

**Erstellt:** [YYYY-MM-DD]
**Idee-Referenz:** Inbox #{N} — "{Idee-Text}"
**Status:** Abgeschlossen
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
- [Zusammenfassung aus 3a]

**Nicht enthalten:**
- [Zusammenfassung aus 3a]

### Gewuenschtes Verhalten
- [Zusammenfassung aus 3b]

### Randfaelle
- [Zusammenfassung aus 3c]

### Einschraenkungen
- [Zusammenfassung aus 3d]

### Integrationspunkte
- [Zusammenfassung aus 3e]

### Erfolgskriterien
- [Pruefbares Ergebnis; abgeleitete Kriterien enden auf „(Vorschlag)"]

---

## Abhaengigkeiten

- [Konflikte/Ueberschneidungen aus Schritt 4 oder "Keine"]

---

## Offene Punkte

- [Falls waehrend der Discovery ungeklaerte Fragen aufkamen — als konkrete Frage formulieren]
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

Hier entscheidet der Mensch ueber das „Was" — mit **genau einer** Frage als Knopf (`AskUserQuestion`).
Die Kurzfassung steht **im Fragetext des Dialogs**, nicht davor im Chat: Text vor einem
Werkzeugaufruf kommt beim Menschen eventuell nur gekuerzt an, dann gaebe er etwas Ungesehenes frei.
Fragetext, mit Zeilenumbruechen, vollstaendig genug, dass niemand die Datei oeffnen muss:

```
{Feature-Name}: Soll es so gebaut werden?

Umfang:
- {Punkt aus **Enthalten**}
Nicht enthalten:
- {Punkt aus **Nicht enthalten**}
Erfolgskriterien:
- {Kriterium, ggf. mit „(Vorschlag)"}
Offene Punkte: {nummerierte Liste oder „keine"}

„Spec und Plan erstellen" erzeugt beide Dateien, noch keinen Code.
```

Jeder Punkt der drei Listen erscheint, keiner wird weggelassen oder zusammengezogen.

**Vor dem Dialog:** Antworten an erledigten Punkten (`[x]` mit `→ Antwort:`, z.B. aus
`dtb:meeting-dump`), die Umfang, Nicht-Umfang oder Erfolgskriterien aendern, zuerst in `discovery.md` in
diese Listen einarbeiten — erledigte Punkte erscheinen im Dialog nicht, ihre Folge muss sichtbar sein.

**Offener Punkt** = jeder Eintrag in `## Offene Punkte`, mit und ohne `[Fach]`. Erledigte `[x]` und
„— keine —" zaehlen nicht.

| Lage | Optionen (Reihenfolge fest) |
|------|-----------------------------|
| kein offener Punkt | `Ja — Spec und Plan erstellen (Vorschlag)` · `Ja — hier stoppen` · `Korrekturen` |
| mindestens ein offener Punkt | `Erst klären (Vorschlag)` · `Ja — trotzdem Spec und Plan erstellen` · `Korrekturen` |

`Ja — hier stoppen` fehlt bei offenen Punkten mit Absicht: Es setzte das Freigabe-Datum ohne das
ausdrueckliche „trotzdem". Wer aufhoeren will, waehlt `Erst klären`.

**Ausgaenge:**
- **Ja (jede Form)** → in `discovery.md` das heutige Datum in `**Spec-Freigabe:**` schreiben und die
  Marken „(Vorschlag)" an den Erfolgskriterien entfernen. Dann `Ja — hier stoppen` → Schritt 10,
  sonst → Schritt 9
- **Korrekturen** → hat der Mensch die Aenderung nicht schon mitgeschrieben, als Text fragen: `Was soll
  anders sein?` und warten. Dann `discovery.md` aendern, erneut fragen (der Dialog zeigt wieder die ganze
  Kurzfassung)
- **Erst klären** → die Freigabe bleibt `offen`. Hat der Mensch die Antworten (oder `später`) nicht schon mitgeschrieben, die
  offenen Punkte nummeriert zeigen, als Text fragen: `Antworten je Nummer — oder „später"` und warten.
  Antworten (auch nur zu einzelnen Punkten) in `discovery.md` eintragen, auch in die Listen, die sie
  aendern. `[Fach]`-Punkte dabei abhaken und `→ Antwort: … ({YYYY-MM-DD})` als Fortsetzungszeile anhaengen,
  sie bleiben als Beleg stehen (`DERIVED_STATE_RULES.md` §6.1); nur Punkte ohne Tag entfernen. Erneut fragen. Nur `später` → Schritt 10
- **Jede andere oder unklare Antwort** → keine Freigabe; nachfragen, nie als Ja deuten

(Form-Kanon fuer Autoren: `skills/CLAUDE.md` → „Rueckfragen-Defaults (Veto-Form)", Zeile K.)

---

## Schritt 9: Durchlauf (feature-plan per Referenz)

Nur nach `Ja — Spec und Plan erstellen` oder `Ja — trotzdem Spec und Plan erstellen`.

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
wie bei **Erst klären** (Schritt 8) entfernen bzw. abhaken; Unbeantwortetes bleibt stehen. Danach den Stand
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
Discovery abgeschlossen: {config.paths.workflows}/features/{slug}/discovery.md
Spec-Freigabe: {Datum | offen}

{Naechster Schritt}
```

`{Naechster Schritt}` nach dem Stand der Freigabe:
- **Datum** → `Naechster Schritt: /dtb:feature-plan {slug}   (erzeugt spec.md und plan.md)`
- **offen** →
  ```
  Naechster Schritt: /dtb:feature-discover {N}   (zurueck zur Freigabe)
    oder direkt:     /dtb:feature-plan {slug}   (gilt als Zustimmung)
  ```

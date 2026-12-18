# Discovery: Reviews durch eine fremde Modellfamilie
<!-- resume: done -->

**Erstellt:** 2026-12-14
**Idee-Referenz:** Inbox #248 — "Reviews durch eine fremde Modellfamilie (nicht Claude)"
**Status:** Abgeschlossen

---

## Betroffene Module

| Pfad | Beschreibung |
|------|-------------|
| skills/dtb-impl-review/SKILL.md | Erster Einsatzort: Zweit-Pruefer neben den drei Sub-Agenten, Abweichungen im Report |
| skills/dtb-plan-review/SKILL.md | Zweiter Einsatzort; hat bereits `plan_review.modelle` (nur Claude-Modelle) |
| workflow.config.yaml | Neuer Schalter je Projekt (an/aus, Modell), Standard aus |
| skills/dtb-project-init/SKILL.md | Traegt die Config-Vorlage in Zielprojekte |
| skills/dtb-worker/SKILL.md | Vorbild „Ergebnis als Datei" und Herdr-Mechanik |
| skills/dtb-pane-start/SKILL.md | Herdr-Gate, falls doch ein eigenes Pane noetig ist |
| skills/CLAUDE.md | Autoren-Kanon (Rueckfragen-Formen, Parallel-Regeln) |
| dtb-project/project-rules/DERIVED_STATE_RULES.md | Pruefen, ob eine neue Review-Datei statusneutral bleibt |
| CLAUDE.md | Beschreibung von impl-review/plan-review |

---

## Vorab-Befund (geprueft 2026-12-14 auf dem Arbeitsrechner)

- Pi 1.10.0 installiert; `~/.pi/agent/settings.json` nennt `defaultProvider: zai-coding-cn`, `defaultModel: glm-5.3`.
- `pi auth check --provider zai-coding-cn` → `not_ready` (keine Anmeldung); `pi --list-models glm` → keine Treffer.
- `pi auth check` fuer das interne Modell → `ready`: internes Modell (Qwen3.6-35B-A3B, Eintrag in models.json) — Code verlaesst das Haus nicht.
- `pi -p` (Print-Modus) arbeitet nicht-interaktiv und endet — Aufruf per Bash ohne Herdr-Pane moeglich.

---

## Anforderungen

### Scope
**Enthalten:**
- `dtb:impl-review` ruft bei eingeschaltetem Schalter einen Zweit-Pruefer per `pi -p` auf; Modell in der Config, Standard aus.
- Befunde des Zweit-Pruefers stehen neben denen von Claude, Abweichungen markiert.
- `dtb:plan-review` folgt danach im selben Change.

**Nicht enthalten:**
- Pi einrichten oder z.ai anmelden (Sache des Menschen).
- Kein eigenes Herdr-Pane.
- Keine fremde Pruefung bei reinen Textaenderungen.
- Kein automatisches Uebernehmen fremder Befunde.

### Gewuenschtes Verhalten
- Aufruf von `dtb:impl-review` wie bisher; bei eingeschaltetem Schalter laeuft der Zweit-Pruefer parallel zu den drei Claude-Sub-Agenten, mit demselben Diff-Scope und denselben Lektionen. Ziel: keine laengere Gesamtdauer als heute.
- Pi laeuft als kurzlebiger Prozess (`pi -p --no-session`, nur Lese-Werkzeuge `read,grep,find,ls`): kein Pane, nichts zu schliessen, keine Sitzungsdatei; Zeitgrenze beendet einen haengenden Lauf.
- Jeder Befund im Report traegt eine Marke: „beide" / „nur Claude" / „nur {Modell}". „nur {Modell}" ist der eigentliche Mehrwert und steht sichtbar oben. Triage danach wie heute.
- Uebernommene Muster: Config-Block analog `plan_review.modelle`, F-Befund-Format aus `review.md`, sichtbare Zeile, welches Modell geprueft hat.

**Testlauf 2026-12-14** (internes Modell Qwen3.6-35B-A3B, Pruefling `scripts/lint-skills.py`):
- Mit `/no_think` im Prompt: 13 s, 3 Befunde im verlangten Format, Exit 0, keine Sitzungsdatei, keine Repo-Aenderung, nur ein `read`-Aufruf.
- Ohne `/no_think`: zweimal nach 39 s abgebrochen — Denkphase verbraucht das Ausgabe-Limit (8192 Tokens, `stopReason: length`); `--thinking off/low` ignoriert der Server.
- Umlaute im Prompt-Argument kommen verstuemmelt an (Windows-Codepage) → Prompt als Datei uebergeben.
- Befund-Qualitaet ungeprueft.

### Randfaelle
- Pi fehlt oder Anbieter nicht angemeldet: vorab per `pi auth check` geprueft → eine Warnzeile, Claude-Review laeuft normal (kein Abbruch mitten im Lauf).
- Zeitgrenze, `stopReason: length` oder unlesbare Antwort: Report meldet „Zweit-Pruefer ohne Ergebnis ({Grund})", Rohausgabe bleibt als Datei liegen, nichts wird geraten.
- Leerer Diff: kein Aufruf.
- Diff groesser als das Kontextfenster des Modells (Qwen: 49'152 Tokens): kein Aufruf, Hinweiszeile im Report — kein gekuerzter Diff, der ein halbes Review vortaeuscht.
- Befund mit nicht existierender Datei/Zeile: Marke „nicht verortbar", nicht verworfen.

### Einschraenkungen
- Technisch: Pi wird eine *optionale* Abhaengigkeit — ohne Pi laeuft der Kit unveraendert, Pflicht-Abhaengigkeit bleibt nur Python 3. Aufruf muss unter Windows/Git Bash funktionieren (Prompt als Datei, `/no_think` bei Qwen).
- Datenschutz: Config nennt je Modell „intern" oder „extern"; bei „extern" zeigt jeder Lauf sichtbar, wohin der Code geht. Schalter standardmaessig aus.
- Oeffentliches Repo: keine internen Servernamen oder Modell-Endpunkte in Skills/Vorlagen — die stehen nur in der lokalen Pi-Konfiguration (gleiche Regel wie bei der Designsprache).

### Integrationspunkte
- `dtb:impl-review`: neuer Lauf parallel zu den drei Sub-Agenten (Schritte 4-6); Report (Schritt 7) und `review.md` (Schritt 8) tragen die Marken. `Bash` ist in `allowed-tools` bereits vorhanden.
- `dtb:plan-review`: `allowed-tools` (heute `Read, Glob, Grep, Write, Edit, Agent`) braucht `Bash` — nach der Lint-Regel des Kits Pflichtaenderung im Frontmatter.
- Config: ein gemeinsamer neuer Block (Arbeitsname `zweit_pruefer:` — an/aus, Pi-Modell, intern/extern, Zeitgrenze) fuer beide Skills; in die Config-Vorlage von `dtb:project-init` (dort steht heute `plan_review.modelle`).
- Extern: Pi (getestet 1.10.0) mit einem angemeldeten Anbieter. Sonst nichts.

---

## Abhaengigkeiten

- Keine aktiven Konflikte (einziger Change, kein weiterer Worktree; geprueft 2026-12-15).
- Baut auf dem archivierten Change `plan-review-subagenten` auf (parallele, isolierte Rollen-Laeufe); der hatte die zweite Modellfamilie ausdruecklich ausgeschlossen und auf #182 verschoben.
- #182 (autonome Kette) nennt „Review mit zweiter Modellfamilie" nur als Halbsatz — dieser Change liefert den Weg, #182 kann ihn spaeter nutzen.
- #98 (Autopilot, Pane-Transport per Herdr) nicht beruehrt — bewusst kein Pane.

---

## Offene Punkte

- [ ] [Fach] Darf USB-Code nach dem KI-Reglement (V1.0, 02.06.2025) an den in Pi eingetragenen Anbieter `zai-coding-cn` gehen? Der Name deutet auf einen Endpunkt in China (Vermutung, ungeprueft) — fuer Kit- und Kursarbeit unkritisch.
- Befund-Qualitaet des internen Qwen-Modells messen, bevor es als Default empfohlen wird — z.B. an einem Diff mit bekanntem, eingebautem Fehler.
- Reicht das Kontextfenster (49'152 Tokens) fuer typische Diffs des Kits? Schwelle fuer „Diff zu gross" in der Spec festlegen.
- Prompt des Zweit-Pruefers: eigene kurze Pruefanweisung oder die Craft-Linsen aus `dtb:impl-review` wiederverwenden? In der Spec entscheiden.
- z.ai in Pi anmelden, falls ein externer Zweit-Pruefer gewuenscht ist (Sache des Menschen, kein Teil des Change).

---

**Erstellt mit:** `/dtb:feature-discover`

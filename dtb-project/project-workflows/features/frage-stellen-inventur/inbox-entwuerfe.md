# INBOX-Entwürfe (zu Schritt 2.3)

**Erstellt:** 2026-12-04 · **Herkunft:** INBOX #239, Inventur 2026-12-02 (`inventur.md` → „Empfohlene Reihenfolge", Schritte 2, 4 (Rest) und 6)
**Eintrag durch den Orchestrator über den Hand-off.** Diese Session beschreibt `INBOX.md` nicht (Worktree). Die Nummern vergibt der Orchestrator; bis dahin heißen die Einträge „Entwurf 1" bis „Entwurf 3" — so nennt sie auch die Tabelle „Drei Klassen je Frage-Stelle" in `skills/CLAUDE.md`.

Je Entwurf steht der **Eintragstext** als ein Absatz für die Spalte „Idee" (ohne senkrechten Strich, im Stil der bestehenden Einträge). Fundstellen nennen Skill und Schritt-Namen statt Zeilennummern.

---

## Entwurf 1: `dtb:implement` — Commit-Message und Staging nur noch als stille Anzeige

**Eintragstext:**

**`dtb:implement`: Commit-Message und Staging am Phasen-Ende nur noch als stille Anzeige:** Am Phasen-Ende stehen drei Knöpfe hintereinander — Manual-Gate, Staging bei fremden Pfaden, Commit-Message (`skills/dtb-implement/SKILL.md` Schritt 4, Punkte 2, 3 und 6). Inventur 2026-12-02 (37 Sitzungs-Mitschnitte, 2026-10-31 bis 2026-12-02): Commit-Message 11 von 11 Mal der Vorschlag, Staging 3 von 3 Mal „nur geplantes Set"; von 26 festen Fragen in `implement` entfallen 14 auf diese zwei Stellen, keine Antwort wich ab. Das Ja zum Commit ist am Manual-Gate schon gegeben („passt — Phasen-Commit"). Vorschlag: (1) Commit-Message nach fester Regel bilden und schon im Manual-Gate zeigen — das eine Ja gilt dann auch für sie, der Knopf an Punkt 6 entfällt, Änderungswunsch über „Korrekturen"; (2) Staging: immer nur das geplante Set, fremde Pfade als Zeile anzeigen (`↷ nicht gestagt: …`) statt fragen; dazu ungetrackte Dateien des eigenen Change-Ordners mitstagen, sonst bleiben sie ohne jede Frage ungesichert (Becken #220, #140); (3) Kanon ändern: Form-Auflage „keiner loest einen Commit aus" und Bedienregel „Knopf bei allem, was zu einem Commit fuehrt" in `skills/CLAUDE.md` → „Rueckfragen-Defaults (Veto-Form)", Zeilen Z9 und Z10 — Begründung: den Commit löst das Manual-Gate aus, nicht der Default. Offen für die Discovery: ob „Abbrechen" als Ausgang erhalten bleibt (heute an Punkt 3 und 6); die harten Commit-Regeln sind in `dtb:commit-and-push` Schritt 5 gespiegelt (Kopplungs-Hinweis). Nutzen: zwei von drei Knöpfen je Phase entfallen, der Mensch bestätigt einmal. Abgrenzung: #199 (Checkpoint committet eigene Pfade — anderer Skill, dieselbe Kanon-Stelle; die Regel-Änderung gemeinsam formulieren), #238 (Abschluss nach der Abnahme), Becken #166 (Rückfragen in `dtb:implement` senken — derselbe Gegenstand als Messung ohne Lösungsweg; Zusammenlegung bei der Triage entscheiden), Becken #220 und #140 (eigene Change-Artefakte mitstagen — Voraussetzung für Teil 2), archivierter Change `rueckfragen-defaults` (hat beide Stellen 2026-09 bewusst als Knopf festgelegt — diese Idee öffnet die Entscheidung mit neuer Zählung wieder); sonst keine Dublette in INBOX oder Becken (geprüft 2026-12-04, Stichworte „Commit-Message", „Staging"). **Herkunft:** #239, Inventur 2026-12-02 (Schritt 2 der empfohlenen Reihenfolge, Stellen 23 und 24). Aufwand S.

Pflegt Tabellenzeile(n): F23, F24 — `Heute` wird „Stille Anzeige", `Bedingung` wird „erfuellt"; in beiden Zeilen ersetzt die INBOX-Nummer das Wort „Entwurf 1".

---

## Entwurf 2: Manual-Gate gebündelt am Ende statt je Phase

**Eintragstext:**

**`dtb:implement`: Manual-Gate gebündelt am Ende des Features statt je Phase:** Das manuelle Gate wird je Phase gestellt („Genau EINE Bestaetigung pro Phase … keine Buendelung ueber Phasen", `skills/dtb-implement/SKILL.md` Schritt 4 Punkt 2; „Kein autonomer Durchlauf" unter „Wichtig"). Inventur 2026-12-02: 12 von 12 Mal „passt — Phasen-Commit"; die Erhebung (`archive/rueckfragen-erhebung/erhebung.md`) zählte 6 Bestätigungen und 1 Korrektur. Das Urteil bleibt beim Menschen — geändert wird nur der Zeitpunkt. Vorschlag: (1) Phasen laufen durch, solange die Automated-Kriterien grün sind; jede Phase bekommt weiter ihren eigenen Commit; (2) die Manual-Kriterien aller Phasen werden gesammelt und am Ende in EINEM Gate gestellt, gegliedert je Phase, damit eine Korrektur einer Phase und ihrem Commit zuordenbar bleibt; (3) angehalten wird weiterhin bei rotem Automated-Kriterium, im Mismatch-Dialog, an der Schwelle „2 Phasen je Session oder Kontext verdichtet" und bei Manual-Kriterien, auf denen eine spätere Phase aufbaut (Kennzeichnung im Plan); (4) Regel-Änderungen: „Kein autonomer Durchlauf" in `dtb:implement`, Zeile D und der Eintrag Z8 der Liste „Bewusst beim Menschen" in `skills/CLAUDE.md` („je Phase"), `DERIVED_STATE_RULES.md` §2 (die Commit-SHA belegt dann nur die Automated-Kriterien — klären, wo der Beleg des Sammel-Gates steht), Autonomie-Regel („zwischen expliziter Freigabe und Abnahme") darauf prüfen, ob der Aufruf von `implement` als Freigabe gilt. Risiko: Ein Fehler einer frühen Phase fällt erst am Ende auf, spätere Phasen bauen darauf — deshalb erst nach #232. Nutzen: bei drei Phasen ein Gate statt drei; der Mensch prüft das fertige Ergebnis statt Zwischenstände. Abgrenzung: #232 (dritter Zustand „nicht ausführbar" und Prüfkommando je Automated-Kriterium — schärft, was Automated heißt, und geht dieser Idee voraus), #182 (autonome Kette vom geprüften Plan bis vor den Merge — nennt das Sammel-Tor als Ziel; dieser Eintrag ist der Baustein dafür in `implement`), #98 (Autopilot), Becken #166 (Rückfragen in `dtb:implement` senken, „Vorschläge bündeln" — derselbe Gegenstand als Messung; Zusammenlegung bei der Triage entscheiden), archivierter Change `verifikations-gate` (führte das Gate je Phase ein), `rueckfragen-defaults` (Z8: die Entscheidung bleibt beim Menschen — gilt weiter); sonst keine Dublette in INBOX oder Becken (geprüft 2026-12-04, Stichworte „Manual-Gate", „autonome Kette"). **Herkunft:** #239, Inventur 2026-12-02 (Schritt 4 der empfohlenen Reihenfolge, Stelle 22). Aufwand M.

Pflegt Tabellenzeile(n): F22 — Ziel bleibt `Mensch`; der Grund verliert den Hinweis auf die geplante Bündelung, die INBOX-Nummer ersetzt das Wort „Entwurf 2".

**Hinweis für den Orchestrator (Befund beim Stichwort-Abgleich):** Inventur und Spec ordnen den Teil „prüfbare Kriterien zu den Automated-Kriterien verschieben" der Idee #232 zu. Der Wortlaut von #232 nennt nur die Gegenrichtung (nicht ausführbare Kriterien wandern in die Manual-Liste) und das Prüfkommando je Automated-Kriterium. Das Verschieben prüfbarer Manual-Kriterien steht dort nicht ausdrücklich. Beim Eintragen entscheiden: Nachtrag zu #232 oder Teil (0) dieses Eintrags.

---

## Entwurf 3: Spec-Freigabe als ein Ja am Ende der Discovery

**Eintragstext:**

**Spec-Freigabe als ein Ja am Ende der Discovery:** Zwischen Discovery und Umsetzung gibt es keine Frage zur Spec. Die zwei „Ja" sind Befehle, die der Mensch tippt: `/dtb:feature-plan` nach der Discovery (`skills/dtb-feature-discover/SKILL.md` Schritt 8) und `/dtb:plan-review` nach dem Plan (`skills/dtb-feature-plan/SKILL.md` Punkt 11); `feature-plan` schreibt `spec.md` und `plan.md` in einem Lauf ohne Halt (Punkte 8 und 8a). Vorschlag: Die Discovery zeigt am Ende eine Kurzfassung (Umfang, Nicht-Umfang, Erfolgskriterien) und fragt einmal; nach dem Ja führt sie `feature-plan` per Referenz aus — das Muster samt Struktur-Check der Anker steht in `feature-plan` Punkt 8a. Bei offenen `[Fach]`-Fragen oder „nie erfinden"-Lücken hält der Lauf an. Offen für die Discovery: ob danach auch `plan-review` mitläuft; die Kontextfüllung nach einer langen Discovery (Schwelle → neue Session statt Durchlauf); der Teil-Guard im Worktree (INBOX und BACKLOG). Risiko (Einschätzung der Inventur): Fehler der Spec fallen erst im Plan-Review auf, denn dort wird der Plan gegen die Spec geprüft, nicht die Spec gegen die Discovery. Nutzen: ein getippter Befehl weniger je Feature; die Zustimmung zum „Was" fällt dort, wo der Mensch den Inhalt gerade vor Augen hat. Abgrenzung: archivierter Change `plan-in-einem-befehl` (hat Spec und Plan zu einem Befehl gemacht — diese Idee zieht denselben Schritt eine Stufe nach vorn), `dtb:feature-fast` (bündelt Discovery, Spec und Plan für kleine Features — hier geht es um die Voll-Schiene), #182 (die autonome Kette beginnt erst nach dem Plan-Review), #98 (Autopilot); keine Dublette in INBOX oder Becken (geprüft 2026-12-04, Stichwort „Spec-Freigabe": nur #239 selbst). **Herkunft:** #239, Inventur 2026-12-02 („Befund zur Spec-Freigabe", Schritt 6 der empfohlenen Reihenfolge). Aufwand S.

Pflegt Tabellenzeile(n): F12, F46 (Teil `feature-plan`) — beide Fragen entfallen im Durchlauf aus der Discovery; dazu kommt eine neue Zeile für die Freigabe-Frage selbst (Autoren-Pflicht, Ziel `Mensch`).

---

## Nachbar-Ideen und ihre Tabellenzeilen

Nur als Auskunft für den Orchestrator. Die INBOX-Einträge selbst bleiben unverändert; ob die Zeilen-Kennungen dort nachgetragen werden, entscheidet der Mensch.

| Idee | Tabellenzeilen | Was ihre Umsetzung in der Tabelle nachzieht |
|------|----------------|---------------------------------------------|
| #199 (Checkpoint committet eigene Pfade, Push per Opt-in) | `F39` | „Committen & pushen" entfällt oder wird stille Anzeige; die Stopps `F38`, `F40`, `F44`, `F45` bleiben `Mensch` (Punkt 4 der Idee) und wandern mit, falls sie in ein Skript umziehen |
| #238 (Abschluss nach der Abnahme als ein Skript) | `F31`, `F32`, `F41` | Handbefehle, Sammel-Bestätigung von `kit-sync` und „Alles archivieren?" laufen im Skript; `F31` verlangt zusätzlich die erweiterte Autonomie-Regel |
| #180 (Rückfragen in `dtb:impl-review` senken) | `F25`, `F29`, dazu `F26` und `F28` | Dreiwahl und Sammelliste ohne Frage; Vorschlag (c) der Idee berührt die Einzel-Findings mit einer Fix-Option (`F26`), ihre Quellenliste nennt „Fix trotzdem anwenden?" (`F28`); `F27` bleibt `Mensch` |
| #232 (dritter Zustand „nicht ausführbar" für Automated-Kriterien) | `F22` | Die Manual-Liste des Gates wächst um nicht ausführbare Kriterien; Voraussetzung für Entwurf 2 |
| #231 (Eval-Set für die Kernskills) | `F2`, `F5`, `F6`, `F16`, `F26`, `F37` | Alle sechs Zeilen mit Ziel `Modell` tragen die Bedingung „Eval-Set belegt das Urteil" |

Befunde im Becken, die eine Bedingung nennt: #209 (Weiche Wechsel/Ende, `F35`) und #205 (Orchestrator-Adresse, `F36`). Beide sind nicht befördert — die Bedingung ist erst erfüllbar, wenn die Triage sie aufnimmt.

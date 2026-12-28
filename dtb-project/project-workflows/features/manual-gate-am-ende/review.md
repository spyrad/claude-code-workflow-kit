# Review-Snapshot: manual-gate-am-ende
Scope: 14 Dateien aus 3 Commits (7 Skills, `skills/CLAUDE.md`, `DERIVED_STATE_RULES.md`, `CLAUDE.md`, `README.md`, `discovery.md`, `spec.md`, `probe-protokoll.md`) · Geprueft bis: `fd86d1e` · Datum: 2026-12-28
Gesamt-Verdikt: REJECTED

## Verdikt-Achsen

| Achse | Verdikt |
|-------|---------|
| Plan Adherence | WARNING |
| Scope Discipline | PASS |
| Safety & Quality | FAIL |
| Architecture | WARNING |
| Pattern Consistency | WARNING |
| Rules | uebersprungen |

## Findings
### F1 — Safety & Quality — [S:Hoch × I:Mittel]
skills/dtb-implement/SKILL.md:135-138, 473-475 · skills/dtb-workflow-checkpoint/SKILL.md (Schritt 5b Punkt 7) — Ein Commit, den der Mensch nicht bestätigt hat (Hook ändert den Inhalt, dann „Abbrechen" oder Session-Ende), hinterlässt nur Zeilen ohne SHA bei sauberem Arbeitsbaum. `/dtb:implement {slug}` ohne `phase N` hält das für eine Phase ohne Commit und läuft weiter. Der Checkpoint sucht nur SHAs aus `## Progress` und pusht bei `auto_push: true` einen Inhalt, den die Schlüssel-Prüfung nie gesehen hat. Dasselbe gilt für das schon committete Repo nach einem Teilfehler.
Fix: Die vorhandene Suche aus Ritual Punkt 3 (`log -1 -G'^- \[x\] {N}\.'`) an beiden Stellen nutzen: abgehakte Zeilen ohne SHA und ein Treffer → Einstieg ins Ritual bzw. kein Auto-Push. Commits des Checkpoints selbst (`docs(session)`) zählen beim Push nicht; in Repos ohne `plan.md` zählen Commits mit `({slug})` im Subject.
Decision: FIXED

### F2 — Safety & Quality — [S:Hoch × I:Mittel]
skills/dtb-implement/SKILL.md:709-713, gleich in workflow-checkpoint, workflow-next, pane-start — Außerhalb von `feature/{slug}` zählt ein späterer Commit nur mit `({slug})` im Subject. Eine uncommittete Änderung an einer Feature-Datei lässt die Abnahme verfallen, ein `git commit -m "fix: Tippfehler"` macht sie wieder gültig. Der Checkpoint setzt dann „Abgenommen" ohne Frage auf einen ungeprüften Stand. Auf `feature/{slug}` zählen dazu Merge-Commits nie (im Plan nicht vorgesehen, nirgends als Grenze genannt).
Fix: (A, Empfehlung) Zusätzlich jeden Commit zählen, der Dateien der Phasen-Commits berührt; Preis: bei gemeinsam genutzten Dateien wird gelegentlich einmal zu viel gefragt. (B) Subject-Regel behalten und beide Fälle als bekannte Grenze dokumentieren.
Gewählt: A, umgesetzt als Inhaltsvergleich mit `Stand` statt als weitere Commit-Suche.
Decision: FIXED

### F3 — Safety & Quality — [S:Mittel × I:Hoch]
skills/dtb-implement/SKILL.md:598, 614-628, 688, 711-713 — „passt" kann eine Abnahme schreiben, die sofort als verfallen gilt: Eine geänderte Datei der Phasen-Commits, die in der ↷-Zeile steht (unklare Zuordnung, `ohne:`, andere Session), verletzt Bedingung 3. Trotzdem erscheint `✔ Abgenommen`, und der nächste Aufruf öffnet das Gate wieder. Häufigster Auslöser: Fixes aus dem Neulauf der Kriterien („Rot → fixen") gehören zu keinem Commit-Block.
Fix: Ein Fix aus dem Neulauf bekommt vor dem Gate einen eigenen Commit nach den Regeln von „Korrekturen". Bleibt danach eine geänderte Datei der Phasen-Commits in der ↷-Zeile, ist „passt" gesperrt, bis sie per `mitstagen:` aufgenommen oder vom Menschen gesichert bzw. verworfen ist.
Decision: FIXED

### F4 — Pattern Consistency — [S:Mittel × I:Hoch]
skills/dtb-workflow-next/SKILL.md:99-108, skills/dtb-pane-start/SKILL.md:172-181, skills/dtb-workflow-checkpoint/SKILL.md:794-803, skills/dtb-impl-review/SKILL.md (`Geprueft bis`) — Mehrere Repos sind nur in `implement` geregelt. Die drei Kopien prüfen ohne `-C` und ohne Auflösung des Repo-Präfixes, beide Befehle enden mit Exit 128. `implement` sagt „abgenommen, weiter mit Checkpoint", `workflow-next` schickt zurück zu `implement`. `Geprueft bis` kennt nur eine SHA, das Review gilt dann nie als gelaufen. Liegt das Projekt in einem Unterordner des Git-Roots, scheitert auch `HEAD:{plan.md}`.
Fix: In den drei Kopien `git -C '{root}'` und Pfade relativ zum Root, dazu der Satz „mehrere Repos: Präfix auflösen, Bedingungen je Root". `Geprueft bis` bei mehreren Repos je Root mit Präfix.
Decision: FIXED

### F5 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-implement/SKILL.md:224-225, 239, 563-565 — „Schritt überspringen" führt in eine Sackgasse: Die Zeile bleibt offen, das Ritual startet aber erst, wenn alle Schritte abgehakt sind. Das Sammel-Gate verlangt überall Y/Y, also gibt es nach einem übersprungenen Schritt weder Gate noch Abnahme. Die Option ist alt, die Bindung des Gates an Y/Y ist neu.
Fix: Übersprungene Schritte abhaken und kennzeichnen: `- [x] N.M Kurzname (uebersprungen: {Grund})`, am Sammel-Gate mit ⚠ zeigen; Format in `DERIVED_STATE_RULES.md` §2 aufnehmen, Rest-Scan entsprechend.
Decision: FIXED

### F6 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-implement/SKILL.md:448-449, 703-707 — Zwei Teilfehler am Gate sind nicht zu Ende gedacht. (a) Scheitert der Commit der Review-Fixes, ist `## Abnahme` noch nicht geschrieben; „nicht gesichert" passt nicht, der Beleg des Menschen geht verloren. (b) Nach einem Verfall steht der alte Abschnitt in HEAD und der neue nur im Arbeitsbaum. Woher `Stand` gelesen wird, steht nirgends; der Aufruf kann „nichts umzusetzen" melden, statt den Commit nachzuholen.
Fix: (a) Scheitert Block a): keine `## Abnahme`, kein Abschluss-Commit, eigene Zeile `⚠ Review-Fixes nicht committet: {Grund} — Sammel-Gate bleibt offen: /dtb:implement {slug}`. (b) In allen Fassungen: `Stand` kommt aus der committeten Fassung, nur bei ignoriertem `plan.md` aus der Datei.
Decision: FIXED

### F7 — Plan Adherence — [S:Mittel × I:Mittel]
skills/dtb-impl-review/SKILL.md:451, 564-570 — Der Abschluss widerspricht dem Kernsatz neun Zeilen darunter: Ein Lauf mit `phase N` schickt auch dann zu `implement` („naechste Phase"), wenn alle Schritte abgehakt sind und das End-Review fehlt. Bei gültiger Abnahme ohne Code-Änderung nennt er das Gate statt des Checkpoints. Dazu fehlt `Teil-Scope:` in der Aufzählung für 0 Findings, und ein zweiter Lauf überschreibt `FIXED`-Einträge, aus denen das Gate die Review-Fixes zuordnet.
Fix: Abschluss nach Lage: offene Schritte → nächste Phase; alle abgehakt → Befehl nach dem Kernsatz. `Teil-Scope:` in die Aufzählung; `FIXED`-Findings beim Überschreiben übernehmen, solange ihre Dateien uncommittet sind.
Decision: FIXED

### F8 — Pattern Consistency — [S:Mittel × I:Niedrig]
skills/dtb-workflow-resume/SKILL.md (Fall C) · skills/dtb-workflow-status/SKILL.md:208 — Beide kennen das offene Gate nicht: Bei Y/Y meldet `workflow-resume` im Haupt-Checkout „Kein aktives Feature", `workflow-status` nennt keinen nächsten Skill. Der Plan (2.3) hielt sie für „voraussichtlich unverändert"; seit Y/Y einen Pflichtschritt hat, trägt das nicht mehr.
Fix: Je eine Zeile ohne eigene Ableitung: `{N} Feature(s) warten auf Review oder Abnahme — /dtb:workflow-next`.
Decision: FIXED

### F9 — Plan Adherence — [S:Niedrig × I:Mittel]
probe-protokoll.md (Beispiel-Gate, Lauf 9, Lauf 13, Endstand) — Lauf 9 belegt den Aufruf ohne Argument („Wartet auf Abnahme") nicht, Lauf 13 wurde nach der Änderung an `pane-start` nicht wiederholt; der Endstand zeigt beide ohne Einschränkung als ✅. Das Beispiel-Gate zeigt bei Block b) noch `✔ Prüfung` statt „Pruefung nach dem Eintrag".
Fix: Beide Teilläufe zusammen mit der Nachprobe der Review-Fixes fahren und eintragen, Beispiel-Gate nachziehen.
Decision: FIXED

### F10 — Plan Adherence — [S:Niedrig × I:Niedrig]
skills/dtb-implement/SKILL.md:642, 695-697 — Berührt eine Korrektur eine Datei der Review-Fixes, werden diese zuerst committet, obwohl der Mensch „Korrekturen" gewählt hat und der Block „Commits nach passt" heißt. Sachlich richtig (sonst vermischen sich beide), aber nicht angekündigt.
Fix: Bei „Korrekturen" vor dem Commit eine Zeile zeigen: `→ Review-Fixes zuerst committet, weil die Korrektur dieselbe Datei betrifft`; im Gate-Text denselben Halbsatz ergänzen.
Decision: FIXED

### F11 — Safety & Quality — [S:Hoch × I:Hoch]
skills/dtb-implement/SKILL.md, Ritual Punkt 2 und 11, Schritt 6 Punkt 4 — Vom Menschen während der Triage ergänzt: Halt-Gate und Sammel-Gate zeigen die Prüfliste nur im Chat vor dem Knopf. Dort kommt sie teils gekürzt an, der Mensch bestätigt dann etwas Ungesehenes (belegt im Probelauf von #244, `spec-freigabe`).
Fix: Wie in #244: nummerierte Prüfungen, ⚠-Zeilen und Commits mit Dateizahl stehen im Fragetext des Knopfs; lange Dateilisten, Message-Body und der Eintrag für `plan.md` bleiben im Chat.
Decision: FIXED

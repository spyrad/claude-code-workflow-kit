# Review-Snapshot: worker-laufzeile
Scope: 11 Dateien aus 2 Commits (`laufzeile.py`, Test, Worker-, Checkpoint- und Pane-Start-Skill, Lint-Register, Eval-Fall, Doku) · Geprueft bis: `faf838d` · Datum: 2027-01-02
Gesamt-Verdikt: NEEDS ATTENTION

## Verdikt-Achsen

| Achse | Verdikt |
|-------|---------|
| Plan Adherence | WARNING |
| Scope Discipline | PASS |
| Safety & Quality | WARNING |
| Architecture | WARNING |
| Pattern Consistency | WARNING |
| Rules | uebersprungen |

## Findings
### F1 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-worker/SKILL.md:1049 — Nach einem harten Stopp holt der Haupt-Agent die Lauf-Zeile selbst. Der Block nennt `{worktree-pfad}` „Git-Root dieses Worktrees"; der Haupt-Agent sitzt aber im Haupt-Checkout, setzt dessen Root ein und bekommt „Haupt-Checkout statt Arbeitsplatz", obwohl die Startdaten des Workers vorliegen.
Fix: In der Minimal-Notiz ergaenzen: `{worktree-pfad}` = Worktree des gestoppten Workers, nicht der Haupt-Checkout.
Decision: FIXED

### F2 — Plan Adherence — [S:Mittel × I:Mittel]
skills/dtb-worker/laufzeile.py:163 — Zugesagt ist ein Grund auf stderr zu jedem `unbekannt`. Basis und Host fallen ohne Hinweis aus, `zeile` nennt bei `Kit unbekannt` keinen Grund, und die Start-Texte sagen bei `LAUF-OK` „kein Output": Der Kit-Grund geht verloren.
Fix: `start` gibt auch fuer Basis und Host einen Hinweis aus, `zeile` nennt fuer jeden `unbekannt`-Startwert den festen Grund „beim Start nicht lesbar", und beide Startbloecke zeigen eine `Hinweis:`-Zeile als `⚠ {slug}: {Hinweis}` an. Tests anpassen.
Decision: FIXED

### F3 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-worker/SKILL.md:1007 — Im Auftrag des Subagenten steht auch bei fehlender `worktree.md` der Grund „Aufruf abgelehnt". Gesucht wird dann bei den Sperren statt bei `kit-sync`.
Fix: Trennen: Datei oder Abschnitt fehlt → `Lauf: nicht erfasst (worktree.md fehlt oder ist veraltet)`, Aufruf abgelehnt → wie bisher. Im Pane-Auftrag ebenso.
Decision: FIXED

### F4 — Pattern Consistency — [S:Mittel × I:Mittel]
skills/dtb-workflow-checkpoint/handoff-empfang.md:15 — Das Zeilenformat ist ein Vertrag zwischen Programm und Empfang, den nur ein Hinweis sichert. Wird ein Feld umbenannt, bleiben Tests und Lint gruen, und jeder Checkpoint schreibt „ungueltig im Hand-off".
Fix: Format als Konstante in `laufzeile.py`; ein Test prueft, dass die Feldfolge in `handoff-empfang.md` und im Eval-Fall steht. Gegen-Hinweis am Empfang.
Decision: FIXED

### F5 — Architecture — [S:Mittel × I:Niedrig]
skills/dtb-worker/SKILL.md:967 — Derselbe Startblock steht zweimal in der Datei (Pane-Traeger Zeile 427, Subagent Zeile 967). Eine Korrektur landet leicht nur in einer Kopie, und nichts prueft die Gleichheit. Der Plan verlangt die Wiederholung, sein Kriterium zaehlt zwei Kopien.
Fix: Option A (Empfehlung): Beide Bloecke behalten, ein Selbsttest prueft ihre Gleichheit. Option B: Schritt 6 verweist auf den Block der Start-Sequenz; das Plan-Kriterium „2 Treffer" gilt dann als ueberholt.
Decision: FIXED

### F6 — Safety & Quality — [S:Niedrig × I:Mittel]
skills/dtb-worker/laufzeile.py:159 — Der Kommentar verspricht, dass nach einem gescheiterten Start nichts Altes stehen bleibt. Haengt schon der erste Git-Aufruf, bleibt die alte Datei aber liegen, und am Ende steht eine gueltig aussehende Zeile des vorigen Laufs.
Fix: Kommentar auf den echten Umfang einschraenken und die Luecke nennen; ohne Git ist der Verwaltungsordner nicht bekannt.
Decision: FIXED

### F7 — Safety & Quality — [S:Niedrig × I:Mittel]
skills/dtb-workflow-checkpoint/handoff-empfang.md:15 — `Lauf: nicht erfasst (…)` laesst in der Klammer beliebigen Text zu. So kaeme eine Selbstauskunft wie „Modell war laut Nutzer Opus" woertlich ins Log.
Fix: Ergaenzen: in der Klammer nur ein kurzer Grund ohne Laufwerte und ohne Anweisung, sonst `ungueltig im Hand-off`.
Decision: FIXED

### F8 — Pattern Consistency — [S:Niedrig × I:Niedrig]
skills/dtb-worker/laufzeile.py:118 — Der Pfadvergleich nutzt `realpath` ohne `normcase`; `rechte.py` und `abschluss.py` loesen dasselbe mit `gleich()`. Unter Windows mit Python 3.7 greift die Haupt-Checkout-Erkennung bei `c:/` gegen `C:/` nicht.
Fix: `gleich()` wie in `rechte.py` verwenden.
Decision: FIXED

### F9 — Architecture — [S:Niedrig × I:Niedrig]
skills/dtb-workflow-checkpoint/worktree.md:86 — Der Satz „… genau eine Lauf-Zeile, die von jetzt" liest sich abgeschnitten, und die Zeile soll unter eine Kopfzeile, die erst im naechsten Punkt entsteht.
Fix: Umformulieren: zuerst holen, beim Erzeugen des Blocks unter die Kopfzeile setzen; auch ein kumulierter Block traegt nur diese eine, jetzt geholte Zeile.
Decision: FIXED

### F10 — Plan Adherence — [S:Niedrig × I:Niedrig]
scripts/tests/test_laufzeile.py:144 — Kleine Luecken gegen den Plan: Der Benutzername wird nur unter Windows geprueft, zwei Tests erben die Session-Kennung der Umgebung, und in Probe 4 fehlt die nach `/clear` geholte Zeile im Wortlaut.
Fix: Benutzername auf beiden Systemen pruefen, Session-Kennung auch in `direkt()` entfernen, Zeile in `probe.md` nachtragen.
Decision: FIXED

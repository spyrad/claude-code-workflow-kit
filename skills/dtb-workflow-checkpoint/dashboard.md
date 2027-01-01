# Schritt 4b: Dashboard aktualisieren (Punkte 2 und 3)

> Teil von `dtb:workflow-checkpoint`, gelesen aus dem Ordner seiner `SKILL.md`, wenn Punkt 1 in `ablauf.md` erfuellt ist.

Die Seite `dtb-project/project-dashboard.html` wird am Session-Ende neu erzeugt, sofern es sie schon gibt (Punkt 1 in `ablauf.md`) — nach Schritt 4,
damit sie den eben geschriebenen Stand zeigt. Die Erzeugung steht NICHT hier, sondern in
`dtb:project-dashboard` (die eine Quelle); dieser Schritt stoesst sie nur an (der gesperrte
Checkpoint darf einen ungesperrten Skill im Ablauf anstossen). **Fehler hier blockieren den
Checkpoint nie** — Log und Status sind schon geschrieben; jeder Ausfall wird genau eine Warnzeile
in Schritt 6, danach weiter mit Schritt 5.

2. **Struktur-Check (Kopplungs-Waechter, vor der ersten Nutzung):** Quelle aufloesen — Repo
   zuerst wie Schritt 0: `skills/dtb-project-dashboard/SKILL.md` im Projekt-Root, sonst die
   installierte Kopie `~/.claude/skills/dtb-project-dashboard/SKILL.md`. `dtb:project-dashboard`
   kopiert sein Geruest in derselben Reihenfolge — Check und Kopie sehen dieselbe Datei. Anker zeilenanfangs-verankert nach `tr -d '\r'`:
   `^## Ablauf` (Regeln, Randfaelle, Erzeugung) und `^## Seitengeruest` (Geruest + Bausteine).
   Zwei getrennte Fehlerpfade (eine fehlende Installation ist KEINE Drift):

   1. Datei in beiden Quellen nicht gefunden →
      `⚠ Dashboard nicht aktualisiert: dtb:project-dashboard weder global (~/.claude/skills/) noch im Projekt gefunden → /dtb:kit-sync sync`
   2. Datei vorhanden, Anker fehlt →
      `⚠ Dashboard nicht aktualisiert: {Quelle} — Anker "{Anker}" nicht gefunden (Struktur-Drift, dtb:project-dashboard umgebaut → diesen Schritt anpassen)`

3. **Ausfuehren:** `## Ablauf` der aufgeloesten Quelle befolgen, Modus **„ohne Browser"**
   (Argument `ohne-browser`) — Seite schreiben, nichts oeffnen. Bricht der Ablauf ab (z.B.
   Geruest nicht lesbar) → `⚠ Dashboard nicht aktualisiert: {Grund}`. Die Pfad-Zeile und die
   Hinweiszeilen des Laufs erscheinen nicht separat, sondern in der Bestaetigung (Schritt 6)

> **Kopplungs-Hinweis:** Die Anker `## Ablauf` und `## Seitengeruest` tragen in
> `skills/dtb-project-dashboard/SKILL.md` je einen Wartungs-Hinweis, der diesen Schritt als
> Leser nennt. Anker dort umbenannt → Check hier mitziehen.

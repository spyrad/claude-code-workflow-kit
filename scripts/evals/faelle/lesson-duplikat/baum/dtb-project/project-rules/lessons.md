# Lektionen (lessons.md)

> Append-only Sammlung nicht-offensichtlicher, wiederverwendbarer Regeln.
> Erfasst mit `/dtb:lesson`, gelesen als Prior von impl-plan, debug-plan, plan-review, impl-review, implement, feature-fast.
> Append-only gilt fuers Schreiben: **nicht** manuell editieren/loeschen. Die Entnahme laeuft nur ueber `/dtb:lesson-curate` (Archiv mit Grund, die Nummer bleibt vergeben).
> Kompakt halten — Soft-Limit `lessons.schwelle_kb` (Default 80 KB); darueber warnt `/dtb:lesson` und verweist auf `/dtb:lesson-curate`.

| # | Datum | Context | Problem | Rule | Applies-to |
|---|-------|---------|---------|------|------------|
| 1 | 2026-11-04 | Dateien für Excel schreiben | Excel liest UTF-8 ohne BOM als ANSI, Umlaute werden zerstört | CSV-Dateien für Excel mit BOM schreiben (`utf-8-sig`) | impl-plan, impl-review |
| 2 | 2026-11-12 | Tests mit Temp-Ordnern | Ein Virenscanner legt eigene Ordner an, der Vergleich des ganzen Ordners scheitert | In Tests nur eigene Dateinamen vergleichen, nie den ganzen Temp-Ordner | alle |
| 3 | 2026-11-20 | Textdateien lesen und schreiben (CSV-Import) | Ohne Angabe nimmt Python das Encoding des Systems, auf dem Server Latin-1, Umlaute waren kaputt | Dateien immer mit ausdrücklichem Encoding öffnen (`encoding='utf-8'`), nie mit dem System-Standard | alle |
| 4 | 2026-12-01 | Migration der Kundentabelle | Ein Skript ohne Probelauf hat 40 Zeilen doppelt angelegt | Migrationen immer erst gegen eine Kopie fahren und die Zeilenzahl vergleichen | impl-plan |

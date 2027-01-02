# Lektionen (lessons.md)

> Append-only Sammlung nicht-offensichtlicher, wiederverwendbarer Regeln.
> Erfasst mit `/dtb:lesson`, gelesen als Prior von impl-plan, debug-plan, plan-review, impl-review, implement, feature-fast.

| # | Datum | Context | Problem | Rule | Applies-to |
|---|-------|---------|---------|------|------------|
| 1 | 2026-11-04 | Dateien für Excel schreiben | Excel liest UTF-8 ohne BOM als ANSI, Umlaute werden zerstört | CSV-Dateien für Excel mit BOM schreiben (`utf-8-sig`) | impl-plan, impl-review |

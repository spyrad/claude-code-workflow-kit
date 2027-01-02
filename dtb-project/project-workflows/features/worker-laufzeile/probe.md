# Proben: Laufzeile in Worker-Report und Hand-off

Pfade, Benutzernamen und Session-Kennungen stehen als Platzhalter da, das Repo ist öffentlich.

## Vorprobe (Schritt 1.1, 2027-01-02)

Frage: Sieht ein Subagent in seiner Shell die Session-Kennung der startenden Session, und findet er damit sein
eigenes Protokoll?

Auftrag: Subagent (`general-purpose`) mit dem Kopf `Auftrag Worker vorprobe-laufzeile:`, ein einziger Bash-Aufruf.

```
SID={Kennung der startenden Session}
CFG=leer
agent-{id}.jsonl
```

- Die Kennung ist gleich der der startenden Session (Claude Code 2.1.358, Windows)
- Genau ein Protokoll unter `{session}/subagents/` trägt den Auftragskopf: das eigene
- Der Auftrag steht dort im ersten Eintrag vom Typ `user` als Text; die Antworten nennen das Modell
  (`claude-opus-5-6`)

Folge: Die Suche unter `subagents/` bleibt im Programm. Der Fall `/clear` folgt in Probe 4.

## Gegenprobe (Schritt 1.3, 2027-01-02)

Elf absichtlich eingebaute Fehler, je einer pro Lauf in einer Wegwerf-Kopie. Alle machen den Selbsttest rot, immer
als FAIL, nie als ERROR.

| Eingebauter Fehler | Rot in |
|--------------------|--------|
| Abweichung vom Lock nie melden | `test_kit_stand` |
| CR vor dem Hash nicht entfernen | `test_kit_stand` |
| defekten Lock nicht auffangen | `test_kit_unbekannt` |
| jeder Eintrag zählt als Auftrag, nicht nur der erste | `test_subagent_am_auftragskopf` |
| Subagent nimmt das Hauptprotokoll | `test_drei_traeger`, `test_subagent_am_auftragskopf` |
| ältestes statt jüngstes Protokoll | `test_subagent_am_auftragskopf` |
| `<synthetic>` zählt als Modell | `test_modell_unbekannt`, `test_modelle` |
| alte Startdaten bleiben nach einem gescheiterten Start | `test_gescheiterter_start_laesst_nichts_altes_stehen` |
| Haupt-Checkout erlaubt | `test_kein_arbeitsplatz` |
| Form der Startdaten ungeprüft | `test_ohne_brauchbare_startdaten` |
| `CLAUDE_CONFIG_DIR` ignoriert | sieben Tests |

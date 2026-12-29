"""Attrappe fuer `hc` und `herdr-app` in test_abschluss.py.

Antwortet nur auf die Aufrufe, die abschluss.py kennt, in der Form der echten Programme
(features/abschluss-als-skript/probelauf.md, „Werkzeug-Belege", 2026-12-29). Laeuft als Programm im
PATH; das erste Argument nennt die Rolle. Zustand und Protokoll liegen im Ordner HC_ZUSTAND:
zustand.json, protokoll.jsonl.

Szenarien (zustand["szenario"], leer = alles gelingt):
  muell          `hc ls` antwortet ohne JSON
  fehler         `hc ls` endet mit Exit 1
  haengt         `hc ls` antwortet lange nicht
  zu_scheitert   `tab.close` endet mit Exit 1
  laeuft_weiter  `tab.close` gelingt, das Terminal lebt weiter
"""

import json
import os
import sys
import time


def lesen(ordner):
    with open(os.path.join(ordner, "zustand.json"), encoding="utf-8") as f:
        return json.load(f)


def schreiben(ordner, z):
    with open(os.path.join(ordner, "zustand.json"), "w", encoding="utf-8") as f:
        json.dump(z, f)


def hc(z, argv):
    if argv == ["ls", "--all"]:
        if z["szenario"] == "fehler":
            return 1, "", "attrappe: kein Server"
        if z["szenario"] == "haengt":
            time.sleep(5)
        if z["szenario"] == "muell":
            return 0, "address  name", ""
        return 0, json.dumps({"hidden_finished": 0, "machines": [], "terminals": z["terminals"]}), ""
    if argv[0] == "rm" and len(argv) == 2:
        for t in z["terminals"]:
            if t["address"] == argv[1] and t["state"] == "finished":
                z["terminals"].remove(t)
                return 0, "{}", ""
        return 1, "", "attrappe: laeuft noch oder unbekannt"
    return 2, "", "attrappe: unbekannter Aufruf"


def herdr_app(z, argv):
    if argv == ["ls"]:
        return 0, json.dumps({"spaces": z["spaces"]}, indent=2), ""
    if argv[:3] == ["do", "tab.close", "--id"] and argv[4:] == ["--confirmed", "true"]:
        if z["szenario"] == "zu_scheitert":
            return 1, '{"error": "attrappe"}', ""
        for bereich in z["spaces"]:
            for tab in bereich["tabs"]:
                if tab["id"] == argv[3]:
                    bereich["tabs"].remove(tab)
                    weg = [t["terminal"] for t in tab["terminals"]]
                    for t in z["terminals"]:
                        if t["address"] in weg and z["szenario"] != "laeuft_weiter":
                            t["state"] = "finished"
                            t.pop("status", None)
                    return 0, "{}", ""
        return 1, '{"error": "no such tab"}', ""
    return 2, "", "attrappe: unbekannter Aufruf"


def main(argv):
    ordner = os.environ["HC_ZUSTAND"]
    with open(os.path.join(ordner, "protokoll.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(argv) + "\n")
    z = lesen(ordner)
    code, aus, err = {"hc": hc, "herdr-app": herdr_app}[argv[0]](z, argv[1:])
    schreiben(ordner, z)
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    sys.stdout.write(aus + "\n")
    sys.stderr.write(err)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

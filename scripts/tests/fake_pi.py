"""Nachgebautes Pi fuer den Selbsttest von zweit-pruefer.py (kein Netz, kein Modell).

Gesteuert ueber Umgebungsvariablen:
  FAKE_PI_VERSION   Ausgabe von --version (Default 1.10.0)
  FAKE_PI_AUTH      Exit-Code von `auth check` (Default 0)
  FAKE_PI_AUTH_TEXT Ausgabe von `auth check` statt ready/not_ready
  FAKE_PI_CONTEXT   Spalte context in --list-models (Default 49.2K; "fehlt" = keine Zeile)
  FAKE_PI_MODUS     ok | ok-exit1 | length | fremd | fremd-length | fehler | leer | schlaf (Default ok)
  FAKE_PI_TEXT      Antworttext im Modus ok
  FAKE_PI_PROTOKOLL Datei: erhaltene Argumente, Prompt-Pfad und Prompt-Inhalt als JSON
  FAKE_PI_KIND      Datei: PID des Kindprozesses im Modus schlaf
  FAKE_PI_ORTE      Datei: Arbeitsverzeichnis je Aufruf (eine Zeile je Aufruf)
"""
import json
import os
import subprocess
import sys
import time

ANBIETER = "probe"
MODELL = "probe-modell"


def turn_end(provider, model, stop, text, **mehr):
    return json.dumps({"type": "turn_end", "message": {**mehr,
        "role": "assistant", "provider": provider, "model": model, "stopReason": stop,
        "content": [{"type": "thinking", "thinking": "..."}, {"type": "text", "text": text}]}})


def main(args):
    if os.environ.get("FAKE_PI_ORTE"):
        with open(os.environ["FAKE_PI_ORTE"], "a", encoding="utf-8") as f:
            f.write(os.getcwd() + "\n")
    if args == ["--version"]:
        print(os.environ.get("FAKE_PI_VERSION", "1.10.0"))
        return 0
    if args[:2] == ["auth", "check"]:
        code = int(os.environ.get("FAKE_PI_AUTH", "0"))
        print(os.environ.get("FAKE_PI_AUTH_TEXT") or {0: "ready", 1: "not_ready"}.get(code, "invalid"))
        return code
    if args[:1] == ["--list-models"]:
        print("provider  model         context  max-out  thinking  images")
        if os.environ.get("FAKE_PI_CONTEXT", "49.2K") != "fehlt":
            print("{}     {}  {}    8.2K     yes       no".format(
                ANBIETER, MODELL, os.environ.get("FAKE_PI_CONTEXT", "49.2K")))
        return 0
    if "-p" in args:
        prompt_pfad = [a for a in args if a.startswith("@")][-1][1:]
        protokoll = os.environ.get("FAKE_PI_PROTOKOLL")
        if protokoll:
            with open(prompt_pfad, encoding="utf-8") as f:
                inhalt = f.read()
            with open(protokoll, "w", encoding="utf-8") as f:
                json.dump({"args": args, "prompt_pfad": prompt_pfad, "prompt": inhalt}, f)
        modus = os.environ.get("FAKE_PI_MODUS", "ok")
        print(json.dumps({"type": "agent_start"}))
        if modus == "ok":
            print(turn_end(ANBIETER, MODELL, "stop", os.environ.get("FAKE_PI_TEXT", "KEINE BEFUNDE")))
        elif modus == "length":
            print(turn_end(ANBIETER, MODELL, "length", ""))
        elif modus == "ok-exit1":
            print(turn_end(ANBIETER, MODELL, "stop", "KEINE BEFUNDE"))
            sys.stderr.write("Absturz nach der Antwort\n")
            return 1
        elif modus == "fremd-length":
            print(turn_end("anderer", "fremd-modell", "length", ""))
        elif modus == "fremd":
            print(turn_end("anderer", "fremd-modell", "stop", "KEINE BEFUNDE"))
        elif modus == "fehler":
            print(turn_end(ANBIETER, MODELL, "error", "", errorMessage="429 von https://intern.example.ch/v1\nzu viele Anfragen"))
        elif modus == "leer":
            sys.stderr.write("boom bei https://intern.example.ch/v1 auf 10.1.2.3:8000\n")
            return 1
        elif modus == "schlaf":
            kind = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
            with open(os.environ["FAKE_PI_KIND"], "w") as f:
                f.write(str(kind.pid))
            time.sleep(60)
        return 0
    sys.stderr.write("unbekannter Aufruf: {}\n".format(args))
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

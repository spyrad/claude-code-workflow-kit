"""Timer and "Beenden" block in skills/dtb-worker/SKILL.md, each run in a fresh shell.

Both blocks are read from the skill text, so the test checks what sessions execute. `sleep` and `hc`
are replaced by shell functions where a real call would wait or close a terminal.
"""

import os
import re
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2] / "skills" / "dtb-worker" / "SKILL.md"


def find_bash():
    if os.name != "nt":
        return shutil.which("bash")
    # `bash` in PATH may be the WSL launcher: take the one that belongs to Git.
    git = shutil.which("git")
    if not git:
        return None
    exec_path = subprocess.run([git, "--exec-path"], capture_output=True, text=True).stdout.strip()
    for folder in Path(exec_path).parents:
        if (folder / "bin" / "bash.exe").is_file():
            return str(folder / "bin" / "bash.exe")
    return None


BASH = find_bash()


def block(marker):
    """The one bash block of the skill that contains `marker`, without list indentation."""
    text = SKILL.read_text(encoding="utf-8")
    found = [m for m in re.finditer(r"^( *)```bash\n(.*?)^\1```$", text, re.M | re.S) if marker in m[2]]
    if len(found) != 1:
        raise AssertionError(f"{len(found)} blocks contain {marker!r}")
    indent = found[0][1]
    return "".join(line.removeprefix(indent) for line in found[0][2].splitlines(keepends=True))


def fill(script, **values):
    for name, value in values.items():
        placeholder = "{" + name.replace("_", "-") + "}"
        if placeholder not in script:
            raise AssertionError(f"{placeholder} missing")
        script = script.replace(placeholder, value)
    return script


def run(script, **env):
    with tempfile.TemporaryDirectory() as folder:
        file = Path(folder) / "block.sh"
        file.write_bytes(script.encode("utf-8"))
        result = subprocess.run([BASH, str(file)], capture_output=True, timeout=60, env={**os.environ, **env})
    return result.returncode, result.stdout.decode("utf-8")


@unittest.skipUnless(BASH, "bash not available")
class TimerTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.worktree = Path(folder.name) / "worker mit leer"
        self.worktree.mkdir()
        subprocess.run(["git", "init", "-q", str(self.worktree)], check=True)
        self.deadline = self.worktree / ".git" / "dtb-frist"

    def timer(self, minutes):
        return fill(
            block("ZEIT-UM $S"), worktree_pfad=self.worktree.as_posix(), slug="mein-change", adresse="t42",
            minuten=minutes,
        )

    def test_waits_and_prints_exactly_one_line(self):
        script = self.timer("1")
        self.assertEqual(script.count("* 60"), 1)
        start = time.monotonic()
        result = run(script.replace("* 60", "* 2"))
        self.assertGreaterEqual(time.monotonic() - start, 1.9)
        self.assertEqual(result, (0, "ZEIT-UM mein-change t42 1 → dtb:worker, Ausgang (c)\n"))

    def test_minutes_become_seconds(self):
        code, out = run('sleep() { echo "sleep $*"; }\n' + self.timer("30"))
        self.assertEqual((code, out.splitlines()[0]), (0, "sleep 1800"))

    def test_invalid_limit_is_no_alarm(self):
        for minutes in ("", "0", "08", "1.5", "null", "-1"):
            with self.subTest(minutes=minutes):
                self.assertEqual(run(self.timer(minutes)), (1, f"WECKER-FEHLT ungueltige Frist: {minutes}\n"))

    def test_deadline_file_holds_the_start_time(self):
        before = int(time.time())
        run("sleep() { :; }\n" + self.timer("1"))
        start, _, mark = self.deadline.read_text().partition(" ")
        self.assertTrue(before <= int(start) <= time.time(), start)
        self.assertTrue(mark.isdigit(), mark)

    def test_overtaken_timer_stays_quiet(self):
        cases = {"newer timer": 'printf "1 2" > "$G/dtb-frist"', "worktree gone": 'rm "$G/dtb-frist"'}
        for name, action in cases.items():
            with self.subTest(name):
                result = run("sleep() { " + action + "; }\n" + self.timer("1"))
                self.assertEqual(result, (3, "WECKER-UEBERHOLT mein-change\n"))

    def test_missing_worktree_is_no_alarm(self):
        script = self.timer("1").replace(self.worktree.as_posix(), self.worktree.as_posix() + "-weg")
        self.assertEqual(run(script), (1, "WECKER-FEHLT Git-Verwaltungsordner nicht aufloesbar\n"))

    def test_aborted_wait_is_no_alarm(self):
        self.assertEqual(run("sleep() { return 1; }\n" + self.timer("1")), (1, "WECKER-FEHLT Warten abgebrochen\n"))

    def test_description_carries_the_printed_line(self):
        text = SKILL.read_text(encoding="utf-8")
        self.assertEqual(text.count(": ZEIT-UM {slug} {adresse} {minuten} → dtb:worker, Ausgang (c) in ~/"), 1)


FAKE_HC = r"""
hc() {
  case "$1" in
    ls) [ -z "$LS_FAILS" ] || return 1
        if [ -f "$KILLED" ] && [ -z "$SURVIVES" ]; then printf '%s' "$ENTRY" | sed 's/"live"/"finished"/g'; else printf '%s' "$ENTRY"; fi;;
    kill) echo "$2" >> "$KILLED"; return ${KILL_CODE:-0};;
    *) return 99;;
  esac
}
sleep() { :; }
"""


@unittest.skipUnless(BASH, "bash not available")
class StopTests(unittest.TestCase):
    SLUG = "ein-sehr-langer-name-fuer-einen-change"

    def stop(self, name=None, parent="t1", state="live", folder="worker", address="t42", me="t1", **env):
        with tempfile.TemporaryDirectory() as base:
            base = os.path.realpath(base)
            worktree = Path(base) / "worker"
            worktree.mkdir()
            killed = Path(base) / "killed"
            cwd = str(Path(base) / folder).replace("\\", "\\\\")
            entry = (
                '{"terminals":[{"address":"t4","name":"anderer","parent":"t1","state":"live"},'
                f'{{"address":"{address}","agent":"claude-code","cwd":"{cwd}","name":"{name or self.SLUG[:32]}",'
                f'"parent":"{parent}","state":"{state}","status":"working"}}]}}'
            )
            script = fill(block("hc kill"), worktree_pfad=worktree.as_posix(), slug=self.SLUG, adresse="t42")
            code, out = run(FAKE_HC + script, HC_TERMINAL_ID=me, ENTRY=entry, KILLED=killed.as_posix(), **env)
            self.assertEqual(code, 0)
            return out.strip(), killed.read_text().split() if killed.exists() else []

    def test_own_terminal_is_closed(self):
        self.assertEqual(self.stop(), ("BEENDET t42", ["t42"]))

    def test_terminal_in_a_subfolder_is_closed(self):
        self.assertEqual(self.stop(folder="worker/src"), ("BEENDET t42", ["t42"]))

    def test_nothing_else_is_closed(self):
        cases = {
            "BEENDEN-FEHLT Terminal t42 heisst nicht": {"name": "anderer"},
            "BEENDEN-FEHLT Terminal t42 stammt nicht": {"parent": "t11"},
            "BEENDEN-FEHLT Terminal t42 gehoert zu": {"folder": "worker-2"},
            "BEENDEN-FEHLT Terminal t42 unbekannt": {"address": "t421"},
            "BEENDEN-FEHLT eigene Adresse": {"me": ""},
            "SCHON-BEENDET t42": {"state": "finished"},
            "HC-FEHLT": {"LS_FAILS": "1"},
        }
        for expected, case in cases.items():
            with self.subTest(expected):
                out, killed = self.stop(**case)
                self.assertTrue(out.startswith(expected), out)
                self.assertEqual(killed, [])

    def test_failed_kill_is_reported(self):
        self.assertEqual(self.stop(KILL_CODE="1")[0], "BEENDEN-FEHLT hc kill meldet einen Fehler")
        self.assertEqual(self.stop(SURVIVES="1")[0], "BEENDEN-FEHLT Terminal t42 laeuft weiter")


if __name__ == "__main__":
    unittest.main()

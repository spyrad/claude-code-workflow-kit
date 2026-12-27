"""Tab lookup in skills/dtb-worker/SKILL.md, run against a sample of `herdr-app ls`.

The awk programs are read from the skill text, so the test checks what sessions execute.
"""

import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2] / "skills" / "dtb-worker" / "SKILL.md"
AWK = shutil.which("awk")


def tab(tab_id, *terminals):
    return {
        "id": tab_id,
        "name": "1",
        "terminals": [
            {"terminal": name, "pane": f"p:{name}", "name": None, "sub_agents": ["t33"]}
            for name in terminals
        ],
    }


SAMPLE = json.dumps(
    {
        "spaces": [
            {"id": "sp1", "tabs": [tab("tbaaa", "t2"), tab("adopt:tb:t33", "t33")]},
            {"id": "sp2", "tabs": [tab("tbbbb", "t3", "t34"), tab("tbddd", "t35")]},
            {"id": "far/sp3", "tabs": [tab("far/tbccc", "far/t1")]},
        ]
    },
    indent=2,
)


@unittest.skipUnless(AWK, "awk not available")
class TabLookupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        text = SKILL.read_text(encoding="utf-8")
        cls.programs = re.findall(r"herdr-app ls 2>/dev/null \| awk -v t=\S+ '([^']+)'", text)

    def lookup(self, program, terminal):
        # Windows mangles double quotes in arguments: program as a file, quotes as awk escapes.
        with tempfile.TemporaryDirectory() as folder:
            script = Path(folder) / "lookup.awk"
            script.write_text(program, encoding="utf-8")
            result = subprocess.run(
                [AWK, "-v", rf"t=\042{terminal}\042", "-f", str(script)],
                input=SAMPLE, capture_output=True, text=True, check=True,
            )
        return result.stdout.strip()

    def test_both_lookups_are_found(self):
        self.assertEqual(len(self.programs), 2)

    def test_terminal_maps_to_its_own_tab(self):
        expected = {
            "t2": "tbaaa", "t33": "adopt:tb:t33", "t35": "tbddd",
            "far/t1": "far/tbccc", "t99": "",
        }
        for number, program in enumerate(self.programs):
            for terminal, tab_id in expected.items():
                with self.subTest(program=number, terminal=terminal):
                    self.assertEqual(self.lookup(program, terminal), tab_id)

    def test_close_skips_tab_shared_with_other_terminals(self):
        for terminal in ("t3", "t34"):
            with self.subTest(terminal=terminal):
                self.assertEqual(self.lookup(self.programs[1], terminal), "")


if __name__ == "__main__":
    unittest.main()

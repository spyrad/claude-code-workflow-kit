"""Selbsttest fuer scripts/lint-skills.py.

Die Fixture-Skills entstehen zur Laufzeit in einem Temp-Ordner (keine eingecheckten
dtb:-Dateien im Baum, CRLF exakt geschrieben). Aufruf vom Repo-Root:

    python -m unittest discover -s scripts/tests

Jeder Test prueft die EXAKTE Menge der Befundzeilen (Stufe, Skill, Regel) — eine
zusaetzliche Falschmeldung faellt so auf, nicht nur eine fehlende.
"""

import sys

sys.dont_write_bytecode = True

import collections
import importlib.util
import os
import re
import shutil
import subprocess
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lint-skills.py")
REPO = os.path.dirname(os.path.dirname(SCRIPT))
FINDING_RE = re.compile(r"^(FEHLER|WARNUNG) (\S+): (\S+) — ", re.M)

DEFAULT = {
    "name": "name: dtb:{short}",
    "description": 'description: >-\n  Use when: "probe". Checks a fixture skill.',
    "dmi": "disable-model-invocation: true",
    "tools": "allowed-tools: Read, Glob, Grep",
    "pipeline": "pipeline:\n  stage: planning\n  after: {after}\n  next: {next}\n  consumes: []\n  produces: []",
}
ORDER = ("name", "description", "dmi", "tools", "pipeline")


def skill_text(short, after="null", next_="null", body="# Fixture\n", **parts):
    """Baut eine SKILL.md; parts ueberschreibt Frontmatter-Teile, None laesst sie weg."""
    lines = []
    for key in ORDER:
        value = parts.get(key, DEFAULT[key])
        if value is not None:
            lines.append(value.format(short=short, after=after, next=next_))
    return "---\n" + "\n".join(lines) + "\n---\n" + body


def findings(text):
    return collections.Counter(FINDING_RE.findall(text))


def expect(*items):
    return collections.Counter(items)


def load_module():
    spec = importlib.util.spec_from_file_location("lint_skills", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class LintCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name
        os.mkdir(os.path.join(self.root, "skills"))

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, short, text, crlf=False):
        folder = os.path.join(self.root, "skills", "dtb-" + short)
        os.makedirs(folder, exist_ok=True)
        data = text.replace("\n", "\r\n") if crlf else text
        with open(os.path.join(folder, "SKILL.md"), "wb") as handle:
            handle.write(data.encode("utf-8"))

    def write_part(self, short, name, text, crlf=False):
        data = text.replace("\n", "\r\n") if crlf else text
        with open(os.path.join(self.root, "skills", "dtb-" + short, name), "wb") as handle:
            handle.write(data.encode("utf-8"))

    def pair(self, alpha=None, beta=None, crlf=False):
        """Zwei Skills mit sauberer Gegenkante alpha.next <-> beta.after."""
        self.write("alpha", alpha or skill_text("alpha", next_="[dtb:beta]"), crlf)
        self.write("beta", beta or skill_text("beta", after="[dtb:alpha]"), crlf)

    def run_lint(self, root=None):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
        result = subprocess.run(
            [sys.executable, SCRIPT, "--ohne-ausnahmen", root or self.root],
            capture_output=True, text=True, encoding="utf-8", env=env,
        )
        return result.returncode, result.stdout, result.stderr

    def assert_findings(self, expected, exit_code=None):
        """Exakte Befundmenge; Exit-Code 1 bei mindestens einem FEHLER, sonst 0."""
        code, out, err = self.run_lint()
        self.assertEqual(findings(out), expected, out + err)
        if exit_code is None:
            exit_code = 1 if any(level == "FEHLER" for level, _, _ in expected) else 0
        self.assertEqual(code, exit_code, out + err)
        return out


class GreenTests(LintCase):
    def test_clean_pair_is_green(self):
        self.pair()
        out = self.assert_findings(expect())
        self.assertIn("2 Skills geprueft, 0 FEHLER, 0 WARNUNG(EN)", out)

    def test_crlf_clean_pair_is_green(self):
        self.pair(crlf=True)
        self.assert_findings(expect())

    def test_crlf_does_not_hide_errors(self):
        self.pair(alpha=skill_text("alpha", next_="[dtb:beta]", name="name: dtb:wrong"), crlf=True)
        self.assert_findings(expect(("FEHLER", "dtb-alpha", "name-verzeichnis")))

    def test_missing_skills_dir_is_exit_2(self):
        with tempfile.TemporaryDirectory() as empty:
            code, _, err = self.run_lint(empty)
        self.assertEqual(code, 2)
        self.assertIn("kein Ordner skills/", err)

    def test_unexpected_error_is_exit_2(self):
        module = load_module()

        def broken(*_args, **_kwargs):
            raise RuntimeError("kaputt")

        module.lint = broken
        stderr = sys.stderr
        sys.stderr = open(os.devnull, "w", encoding="utf-8")
        try:
            self.assertEqual(module.main(["lint-skills.py", self.root]), 2)
        finally:
            sys.stderr.close()
            sys.stderr = stderr


class ErrorTests(LintCase):
    def test_directory_without_skill_md(self):
        self.pair()
        os.mkdir(os.path.join(self.root, "skills", "dtb-empty"))
        self.assert_findings(expect(("FEHLER", "dtb-empty", "skill-md-fehlt")))

    def test_no_frontmatter(self):
        self.pair()
        self.write("gamma", "# kein Frontmatter\n")
        self.assert_findings(expect(("FEHLER", "dtb-gamma", "frontmatter")))

    def test_invalid_yaml(self):
        self.pair()
        self.write("gamma", "---\nname: dtb:gamma\ndescription: [offen\n---\n")
        self.assert_findings(expect(("FEHLER", "dtb-gamma", "frontmatter")))

    def test_name_missing(self):
        self.pair(beta=skill_text("beta", after="[dtb:alpha]", name=None))
        self.assert_findings(expect(("FEHLER", "dtb-beta", "name-fehlt")))

    def test_description_missing(self):
        self.pair(beta=skill_text("beta", after="[dtb:alpha]", description=None))
        self.assert_findings(expect(("FEHLER", "dtb-beta", "description-fehlt")))

    def test_description_not_text(self):
        self.pair(beta=skill_text("beta", after="[dtb:alpha]", description="description: 42"))
        self.assert_findings(expect(("FEHLER", "dtb-beta", "use-when")))

    def test_name_does_not_match_directory(self):
        self.pair(beta=skill_text("beta", after="[dtb:alpha]", name="name: dtb:gamma"))
        self.assert_findings(expect(("FEHLER", "dtb-beta", "name-verzeichnis")))

    def test_use_when_prefix(self):
        self.pair(beta=skill_text("beta", after="[dtb:alpha]", description="description: Checks things."))
        self.assert_findings(expect(("FEHLER", "dtb-beta", "use-when")))

    def test_edge_not_a_list(self):
        # nur `listenform` beim Verursacher — keine Folge-Meldung `gegenkante` beim Ziel
        self.pair(alpha=skill_text("alpha", next_="dtb:beta"))
        self.assert_findings(expect(("FEHLER", "dtb-alpha", "listenform")))

    def test_edge_target_missing(self):
        self.pair(alpha=skill_text("alpha", next_="[dtb:beta, dtb:gamma]"))
        self.assert_findings(expect(("FEHLER", "dtb-alpha", "kanten-ziel")))

    def test_one_way_next_edge(self):
        self.pair(beta=skill_text("beta"))
        self.assert_findings(expect(("FEHLER", "dtb-alpha", "gegenkante")))

    def test_one_way_after_edge(self):
        self.pair(alpha=skill_text("alpha"))
        self.assert_findings(expect(("FEHLER", "dtb-beta", "gegenkante")))

    def test_stage_outside_enum(self):
        pipeline = DEFAULT["pipeline"].replace("planning", "deploy")
        self.pair(beta=skill_text("beta", after="[dtb:alpha]", pipeline=pipeline))
        self.assert_findings(expect(("FEHLER", "dtb-beta", "stage")))

    def test_pipeline_not_a_block(self):
        self.pair()
        self.write("gamma", skill_text("gamma", pipeline="pipeline: planning"))
        self.assert_findings(expect(("FEHLER", "dtb-gamma", "pipeline")))


class LengthTests(LintCase):
    @staticmethod
    def described(short, length, dmi="false", **kw):
        prefix = 'Use when: "probe". '
        filler = ("x" * 40 + " ") * 20
        text = (prefix + filler)[:length]
        # gefaltet ueber mehrere Zeilen: Umbruch + Einrueckung zaehlen als ein Leerzeichen
        words = text.split(" ")
        block = "description: >-\n  " + " ".join(words[:5]) + "\n  " + " ".join(words[5:])
        dmi_line = None if dmi is None else f"disable-model-invocation: {dmi}"
        return skill_text(short, description=block, dmi=dmi_line, **kw)

    def test_exactly_limit_is_green(self):
        self.pair(beta=self.described("beta", 350, after="[dtb:alpha]"))
        self.assert_findings(expect())

    def test_one_over_limit_is_error(self):
        self.pair(beta=self.described("beta", 351, after="[dtb:alpha]"))
        out = self.assert_findings(expect(("FEHLER", "dtb-beta", "beschreibung-laenge")))
        self.assertIn("351 Zeichen", out)

    def test_missing_dmi_counts_as_model_invocation(self):
        self.pair(beta=self.described("beta", 351, dmi=None, after="[dtb:alpha]"))
        self.assert_findings(expect(
            ("FEHLER", "dtb-beta", "beschreibung-laenge"),
            ("WARNUNG", "dtb-beta", "feld-fehlt"),
        ))

    def test_dmi_string_is_error_and_length_counts(self):
        self.pair(beta=self.described("beta", 351, dmi='"false"', after="[dtb:alpha]"))
        self.assert_findings(expect(
            ("FEHLER", "dtb-beta", "dmi-typ"),
            ("FEHLER", "dtb-beta", "beschreibung-laenge"),
        ))

    def test_limit_ignored_without_model_invocation(self):
        self.pair(beta=self.described("beta", 400, dmi="true", after="[dtb:alpha]"))
        self.assert_findings(expect())


class ToolTests(LintCase):
    def tool_case(self, body, tools=None):
        parts = {"tools": tools} if tools else {}
        self.pair(beta=skill_text("beta", after="[dtb:alpha]", body=body, **parts))

    def test_bash_fence_without_bash(self):
        self.tool_case("# Fixture\n\n```bash\ngit status\n```\n")
        self.assert_findings(expect(("FEHLER", "dtb-beta", "werkzeug-bash")))

    def test_sh_and_tilde_fences_without_bash(self):
        for fence in ("```sh", "```shell", "~~~bash"):
            with self.subTest(fence=fence):
                self.tool_case(f"# Fixture\n\n{fence}\ngit status\n{fence[:3]}\n")
                self.assert_findings(expect(("FEHLER", "dtb-beta", "werkzeug-bash")))

    def test_worktree_guard_without_bash(self):
        for heading in ("## Worktree-Guard", "### Worktree-Guard"):
            with self.subTest(heading=heading):
                self.tool_case(f"# Fixture\n\n{heading}\n\nSiehe Vorlage.\n")
                self.assert_findings(expect(("FEHLER", "dtb-beta", "werkzeug-bash")))

    def test_indented_part_guard_without_bash(self):
        # der #195-Fall: Teil-Guard eingerueckt in einer Liste, Body ohne das Wort "Bash"
        self.tool_case("# Fixture\n\n6. **Schritt**\n\n   **Teil-Guard (Worktree):** Siehe Vorlage.\n")
        self.assert_findings(expect(("FEHLER", "dtb-beta", "werkzeug-bash")))

    def test_guard_with_bash_variants_is_green(self):
        body = "# Fixture\n\n**Teil-Guard (Worktree):** Siehe Vorlage.\n"
        for tools in ("allowed-tools: Read, Bash", "allowed-tools: [Read, Bash]",
                      "allowed-tools: Read, Bash(git:*)"):
            with self.subTest(tools=tools):
                self.tool_case(body, tools=tools)
                self.assert_findings(expect())


class PartTests(LintCase):
    """Teil-Dateien neben SKILL.md: Verweis-Form [name.md](name.md), ohne Frontmatter."""
    LINK = "# Fixture\n\nLies [ablauf.md](ablauf.md).\n"

    def skill(self, body=LINK, tools=None, crlf=False):
        self.write("alpha", skill_text("alpha", body=body, **({"tools": tools} if tools else {})), crlf)

    def test_linked_parts_are_green(self):
        for crlf in (False, True):
            with self.subTest(crlf=crlf):
                self.skill(crlf=crlf)
                self.write_part("alpha", "ablauf.md", "# Ablauf\n\nDann [ende.md](ende.md).\n", crlf)
                self.write_part("alpha", "ende.md", "# Ende, siehe [SKILL.md](SKILL.md)\n", crlf)
                self.assert_findings(expect())

    def test_link_without_file_is_error(self):
        self.skill(self.LINK + "Auch [weg.md](weg.md).\n")
        self.write_part("alpha", "ablauf.md", "# Ablauf\n\n[fort.md](fort.md)\n")
        out = self.assert_findings(expect(*[("FEHLER", "dtb-alpha", "teil-fehlt")] * 2))
        self.assertIn("SKILL.md verweist auf weg.md", out)
        self.assertIn("ablauf.md verweist auf fort.md", out)

    def test_file_without_link_is_error(self):
        # weder der Name oder Link in Backticks noch ein Verweis auf sich selbst oder im Code-Block zaehlt
        self.skill("# Fixture\n\n`ablauf.md` `[ablauf.md](ablauf.md)`\n\n```\n[ablauf.md](ablauf.md)\n```\n")
        self.write_part("alpha", "ablauf.md", "# Ablauf\n\n[ablauf.md](ablauf.md)\n")
        self.assert_findings(expect(("FEHLER", "dtb-alpha", "teil-verwaist")))

    def test_names_in_backticks_other_files_and_subfolders_are_no_parts(self):
        self.skill("# Fixture\n\n`spec.md`, `[name.md](name.md)`, [Netz](https://example.org/a.md)\n")
        self.write_part("alpha", "hilfe.py", "pass\n")
        os.mkdir(os.path.join(self.root, "skills", "dtb-alpha", "tief"))
        self.write_part("alpha", os.path.join("tief", "x.md"), "---\n")
        self.assert_findings(expect())

    def test_relative_link_in_another_form_is_error(self):
        for target in ("docs/x.md", "./ablauf.md", "ablauf.md#schritt-1", "../beta/SKILL.md", 'ablauf.md "Titel"'):
            with self.subTest(target=target):
                self.skill(self.LINK + f"Auch [x]({target}).\n")
                self.write_part("alpha", "ablauf.md", "# Ablauf\n")
                out = self.assert_findings(expect(("FEHLER", "dtb-alpha", "teil-form")))
                self.assertIn(f"SKILL.md verlinkt ({target})", out)

    def test_parts_linking_only_each_other_are_orphans(self):
        self.skill("# Fixture\n")
        self.write_part("alpha", "ablauf.md", "# Ablauf\n\n[ende.md](ende.md)\n")
        self.write_part("alpha", "ende.md", "# Ende\n\n[ablauf.md](ablauf.md)\n")
        self.assert_findings(expect(*[("FEHLER", "dtb-alpha", "teil-verwaist")] * 2))

    def test_part_with_frontmatter_is_error(self):
        self.skill()
        self.write_part("alpha", "ablauf.md", "---\nname: x\n---\n# Ablauf\n")
        self.assert_findings(expect(("FEHLER", "dtb-alpha", "teil-frontmatter")))

    def test_bash_block_in_a_part_needs_bash(self):
        for text in ("```bash\nls\n```\n", "## Worktree-Guard\n", "**Teil-Guard (Worktree):** x\n"):
            with self.subTest(text=text):
                self.skill()
                self.write_part("alpha", "ablauf.md", "# Ablauf\n\n" + text)
                self.assert_findings(expect(("FEHLER", "dtb-alpha", "werkzeug-bash")))
                self.skill(tools="allowed-tools: Read, Bash")
                self.assert_findings(expect())

    def test_dollar_digit_in_a_part_is_green(self):
        self.skill()
        self.write_part("alpha", "ablauf.md", "# Ablauf\n\nawk $1\n")
        self.assert_findings(expect())


class GuideTests(LintCase):
    """Einstieg skills/CLAUDE.md und seine Seiten unter skills/docs/."""

    ENTRY = "skills/CLAUDE.md"

    def setUp(self):
        super().setUp()
        self.pair()

    def put(self, path, text, crlf=False):
        full = os.path.join(self.root, *path.split("/"))
        os.makedirs(os.path.dirname(full), exist_ok=True)
        data = text.replace("\n", "\r\n") if crlf else text
        with open(full, "wb") as handle:
            handle.write(data.encode("utf-8"))

    def guide(self, entry="# Einstieg\n\nLies [a.md](docs/a.md).\n", crlf=False, **pages):
        """Einstieg und Seiten; ohne Angabe eine verlinkte Seite a.md."""
        self.put(self.ENTRY, entry, crlf)
        for name, text in (pages or {"a": "## Seite\n"}).items():
            self.put(f"skills/docs/{name}.md", text, crlf)

    def test_tree_without_guide_has_no_finding(self):
        self.assert_findings(expect())

    def test_linked_pages_are_green(self):
        for crlf in (False, True):
            with self.subTest(crlf=crlf):
                self.guide("# Einstieg\n\n[a.md](docs/a.md), [`b.md`](docs/b.md), [Doku](https://example.org/x.md)\n",
                           crlf, a="Siehe [b.md](b.md).\n", b="Siehe [a.md](a.md).\n")
                self.assert_findings(expect())

    def test_size_limit_counts_bytes_without_carriage_returns(self):
        # Die Grenze steht hier fest als Zahl: Wer sie im Lint aendert, soll es am Test merken.
        head = "# Einstieg\n\nLies [a.md](docs/a.md).\n"
        lines = "ä\n" * 100
        fill = 10240 - len((head + lines).encode("utf-8")) - 1
        for extra, crlf, error in ((0, False, False), (1, False, True), (0, True, False), (1, True, True)):
            with self.subTest(extra=extra, crlf=crlf):
                text = head + lines + "x" * (fill + extra) + "\n"
                self.assertEqual(len(text.encode("utf-8")), 10240 + extra)
                self.guide(text, crlf)
                out = self.assert_findings(
                    expect(("FEHLER", self.ENTRY, "einstieg-groesse")) if error else expect())
                if error:
                    for part in ("10241", "10240", "skills/docs/"):
                        self.assertIn(part, out)

    def test_folder_named_like_a_page_is_ignored(self):
        self.guide()
        os.makedirs(os.path.join(self.root, "skills", "docs", "ordner.md"))
        self.assert_findings(expect())

    def test_pages_have_no_size_limit(self):
        self.guide(a="x" * 20000 + "\n")
        self.assert_findings(expect())

    def test_import_in_the_entry_is_error(self):
        for line in ("Siehe @docs/a.md", "@docs/a.md.", "(@./docs/a.md)"):
            with self.subTest(line=line):
                self.guide(f"[a.md](docs/a.md)\n\n{line}\n")
                self.assert_findings(expect(("FEHLER", self.ENTRY, "einstieg-import")))
        for line in ("`@docs/a.md`", "```\n@docs/a.md\n```", "name@example.md"):
            with self.subTest(line=line):
                self.guide(f"[a.md](docs/a.md)\n\n{line}\n")
                self.assert_findings(expect())

    def test_link_to_missing_page_is_error(self):
        self.guide("[a.md](docs/a.md) [weg.md](docs/weg.md)\n")
        self.assert_findings(expect(("FEHLER", self.ENTRY, "seite-fehlt")))
        self.guide(a="[weg.md](weg.md)\n")
        self.assert_findings(expect(("FEHLER", "skills/docs/a.md", "seite-fehlt")))

    def test_entry_without_docs_folder_reports_the_missing_page(self):
        self.put(self.ENTRY, "[a.md](docs/a.md)\n")
        self.assert_findings(expect(("FEHLER", self.ENTRY, "seite-fehlt")))

    def test_page_without_link_from_the_entry_is_error(self):
        orphan = expect(("FEHLER", "skills/docs/b.md", "seite-verwaist"))
        self.guide(a="## Seite\n", b="## Seite\n")
        self.assert_findings(orphan)
        self.guide(a="Nur hier: [b.md](b.md)\n", b="## Seite\n")
        self.assert_findings(orphan)

    def test_example_links_do_not_count(self):
        for example in ("`[b.md](docs/b.md)`", "```\n[b.md](docs/b.md)\n```"):
            with self.subTest(example=example):
                self.guide(f"[a.md](docs/a.md)\n\n{example}\n", a="## Seite\n", b="## Seite\n")
                self.assert_findings(expect(("FEHLER", "skills/docs/b.md", "seite-verwaist")))

    def test_wrong_link_form_is_error(self):
        for target in ("./docs/a.md", "docs/a.md#anker", "a.md", "../README.md", 'docs/a.md "Titel"'):
            with self.subTest(source="Einstieg", target=target):
                self.guide(f"[a.md](docs/a.md) [a.md]({target})\n")
                self.assert_findings(expect(("FEHLER", self.ENTRY, "seite-form")))
        for target in ("docs/a.md", "./a.md", "a.md#anker", "../CLAUDE.md"):
            with self.subTest(source="Seite", target=target):
                self.guide(a=f"[a.md]({target})\n")
                self.assert_findings(expect(("FEHLER", "skills/docs/a.md", "seite-form")))

    def test_pages_without_entry_are_one_error(self):
        self.put("skills/docs/a.md", "## Seite\n")
        self.put("skills/docs/b.md", "## Seite\n")
        self.assert_findings(expect(("FEHLER", self.ENTRY, "einstieg-fehlt")))


class DollarDigitTests(LintCase):
    def body_case(self, line):
        body = f"# Fixture\n\n```bash\n{line}\n```\n"
        self.pair(beta=skill_text("beta", after="[dtb:alpha]", body=body,
                                  tools="allowed-tools: Read, Bash"))

    def test_dollar_digit_is_error(self):
        for line in ("awk '{print $2}'", "awk 'index($0,t)'", 'f() { cat "$1"; }',
                     "awk '{print \\$2}'"):
            with self.subTest(line=line):
                self.body_case(line)
                self.assert_findings(expect(("FEHLER", "dtb-beta", "dollar-ziffer")))

    def test_one_finding_per_line(self):
        self.body_case("awk '{n=$2; print $3, $2}'\nawk '{print $1}'")
        out = self.assert_findings(expect(*[("FEHLER", "dtb-beta", "dollar-ziffer")] * 2))
        self.assertIn("$2, $3 wird", out)

    def test_bracket_forms_are_green(self):
        self.body_case("awk '{print $(2), $(0), $(NF-1)}'; f() { cat \"${1}\"; }; echo \"$HOME $?\"")
        self.assert_findings(expect())


class WarningTests(LintCase):
    def test_missing_optional_fields_warn_only(self):
        self.pair()
        self.write("gamma", skill_text("gamma", dmi=None, tools=None, pipeline=None))
        out = self.assert_findings(expect(*[("WARNUNG", "dtb-gamma", "feld-fehlt")] * 3))
        for field in ("disable-model-invocation", "allowed-tools", "pipeline"):
            self.assertIn(f"WARNUNG dtb-gamma: feld-fehlt — {field} fehlt", out)


class ExceptionTests(LintCase):
    def setUp(self):
        super().setUp()
        self.module = load_module()

    def lint_with(self, exceptions):
        _, report = self.module.lint(self.root, exceptions, anchors=(), blocks=())
        return findings("\n".join(report.lines)), report

    def test_exception_silences_one_way_next_edge(self):
        self.pair(beta=skill_text("beta"))
        got, report = self.lint_with((("dtb:alpha", "next", "dtb:beta", "Lese-Sicht"),))
        self.assertEqual(got, expect(), report.lines)

    def test_exception_silences_one_way_after_edge(self):
        self.pair(alpha=skill_text("alpha"))
        got, report = self.lint_with((("dtb:beta", "after", "dtb:alpha", "Lese-Sicht"),))
        self.assertEqual(got, expect(), report.lines)

    def test_exception_with_existing_counter_edge_warns(self):
        self.pair()
        got, report = self.lint_with((("dtb:alpha", "next", "dtb:beta", "Lese-Sicht"),))
        self.assertEqual(got, expect(("WARNUNG", "lint-skills", "ausnahme-ueberfluessig")), report.lines)
        self.assertIn("Gegenkante existiert inzwischen", "\n".join(report.lines))

    def test_exception_without_edge_warns(self):
        self.pair()
        got, report = self.lint_with((("dtb:beta", "next", "dtb:alpha", "Lese-Sicht"),))
        self.assertEqual(got, expect(("WARNUNG", "lint-skills", "ausnahme-ueberfluessig")), report.lines)
        self.assertIn("deckt keine bestehende Kante", "\n".join(report.lines))

    def test_exception_with_vanished_skill_warns(self):
        self.pair()
        got, report = self.lint_with((("dtb:gone", "next", "dtb:other", "Lese-Sicht"),))
        self.assertEqual(got, expect(("WARNUNG", "lint-skills", "ausnahme-ueberfluessig")), report.lines)
        self.assertIn("Quelle oder Ziel fehlt", "\n".join(report.lines))

    def test_exception_without_reason_is_error(self):
        self.pair(beta=skill_text("beta"))
        got, report = self.lint_with((("dtb:alpha", "next", "dtb:beta", " "),))
        self.assertEqual(got, expect(("FEHLER", "lint-skills", "ausnahme-grund")), report.lines)

    def test_exception_with_unknown_field_is_error(self):
        self.pair(beta=skill_text("beta"))
        got, report = self.lint_with((("dtb:alpha", "nxt", "dtb:beta", "Lese-Sicht"),))
        self.assertEqual(got, expect(
            ("FEHLER", "lint-skills", "ausnahme-feld"),
            ("FEHLER", "dtb-alpha", "gegenkante"),
        ), report.lines)


class CouplingCase(LintCase):
    """Anker- und Block-Pruefung im selben Prozess, mit eigenen Listen statt der Kit-Register."""

    @classmethod
    def setUpClass(cls):
        cls.module = load_module()

    def check(self, expected, anchors=(), blocks=()):
        _, report = self.module.lint(self.root, (), anchors, blocks)
        self.assertEqual(findings("\n".join(report.lines)), expected, report.lines)
        return report.lines

    def write_guide(self, text, crlf=False):
        """Seite mit der Guard-Vorlage, dazu der Einstieg, der auf sie verweist."""
        page = self.module.GUARD_TEMPLATE_PAGE
        name = page.rsplit("/", 1)[1]
        os.makedirs(os.path.join(self.root, *page.split("/")[:-1]), exist_ok=True)
        for path, content in ((page, text), ("skills/CLAUDE.md", f"# Einstieg\n\nLies [{name}](docs/{name}).\n")):
            data = content.replace("\n", "\r\n") if crlf else content
            with open(os.path.join(self.root, *path.split("/")), "wb") as handle:
                handle.write(data.encode("utf-8"))


BROKEN = "---\nname: dtb:broken\ndescription: [offen\n---\n"
READER = "# Leser\n\n| `^## Ziel \\(Regel\\)` | Ablauf |\n\nDatei vorhanden, Anker fehlt: STOPP\n"
TARGET = "# Quelle\n\n## Ziel (Regel)\n\nText.\n"


def entry(sharpness="anfang", anchor="## Ziel (Regel)", reason="Ablauf", reader="dtb:alpha", target="dtb:beta"):
    return (reader, target, sharpness, anchor, reason)


class AnchorTests(CouplingCase):
    MISSING = ("FEHLER", "dtb-beta", "anker-fehlt")
    ORPHANED = ("WARNUNG", "dtb-alpha", "anker-verwaist")

    def skills(self, reader=READER, target=TARGET, crlf=False):
        self.pair(alpha=skill_text("alpha", next_="[dtb:beta]", body=reader),
                  beta=skill_text("beta", after="[dtb:alpha]", body=target), crlf=crlf)

    def test_found_in_every_sharpness(self):
        for crlf in (False, True):
            self.skills(crlf=crlf)
            for sharpness in ("zeile", "anfang", "text"):
                with self.subTest(sharpness=sharpness, crlf=crlf):
                    self.check(expect(), [entry(sharpness)])

    def test_renamed_anchor_is_error_naming_reader_target_and_anchor(self):
        self.skills(target=TARGET.replace("Ziel", "Zweck"))
        lines = self.check(expect(self.MISSING), [entry()])
        self.assertEqual(lines, [
            'FEHLER dtb-beta: anker-fehlt — dtb:alpha sucht "## Ziel (Regel)" in dtb:beta (anfang)'])

    def test_appended_word_only_breaks_whole_line(self):
        self.skills(target=TARGET.replace("(Regel)", "(Regel) neu"))
        self.check(expect(), [entry("anfang")])
        self.check(expect(self.MISSING), [entry("zeile")])

    def test_indented_anchor_only_counts_as_text(self):
        self.skills(target=TARGET.replace("## Ziel", "   ## Ziel"))
        self.check(expect(), [entry("text")])
        self.check(expect(self.MISSING), [entry("anfang")])
        self.check(expect(self.MISSING), [entry("zeile")])

    def test_anchor_only_in_hint_is_error(self):
        self.skills(target="# Quelle\n\n> `## Ziel (Regel)` ist Anker von dtb:alpha.\n")
        for sharpness in ("zeile", "anfang"):
            with self.subTest(sharpness=sharpness):
                self.check(expect(self.MISSING), [entry(sharpness)])

    def test_repeated_anchor_is_green(self):
        self.skills(target=TARGET + TARGET)
        self.check(expect(), [entry()])

    def test_missing_target_is_one_error_per_entry(self):
        self.skills(reader=READER + "`## Zwei`\n")
        lines = self.check(expect(*[("FEHLER", "dtb-gone", "anker-fehlt")] * 2), [
            entry(target="dtb:gone"), entry(target="dtb:gone", anchor="## Zwei")])
        self.assertIn("Ziel-Skill fehlt", lines[0])

    def test_reader_without_the_anchor_warns(self):
        self.skills(reader="# Leser\n\n## Ziel (Regel)\n\n> `## Ziel (Regel)` nur im Hinweis\n")
        self.check(expect(self.ORPHANED), [entry()])

    def test_reader_with_a_longer_anchor_warns(self):
        self.skills(reader=READER.replace("Regel\\)`", "Regel\\) neu`"))
        self.check(expect(self.ORPHANED), [entry()])

    def test_missing_reader_warns(self):
        self.skills()
        lines = self.check(expect(("WARNUNG", "dtb-gone", "anker-verwaist")),
                           [entry(), entry(reader="dtb:gone")])
        self.assertIn("Leser fehlt", lines[0])

    def test_entry_without_reason_is_error(self):
        self.skills()
        self.check(expect(("FEHLER", "lint-skills", "anker-grund")), [entry(reason=" ")])

    def test_unknown_sharpness_is_error(self):
        self.skills()
        self.check(expect(("FEHLER", "lint-skills", "anker-schaerfe")), [entry("genau")])

    def test_structure_check_without_entry_is_error(self):
        self.skills()
        self.write("gamma", skill_text("gamma", body=READER))
        self.check(expect(("FEHLER", "dtb-gamma", "anker-register")), [entry()])
        self.check(expect(), [entry(), entry(reader="dtb:gamma")])

    def test_broken_frontmatter_has_no_follow_up(self):
        for short, others in (("alpha", "beta"), ("beta", "alpha")):
            with self.subTest(broken=short):
                self.write(others, skill_text(others, body=READER if others == "alpha" else TARGET))
                self.write(short, BROKEN + READER)
                self.check(expect(("FEHLER", "dtb-" + short, "frontmatter")), [entry()])

    def split(self, reader="# Leser\n\n[teil.md](teil.md)\n", target="# Quelle\n\n[teil.md](teil.md)\n"):
        """Beide Skills aufgeteilt: Leser-Text und Ziel-Anker stehen nur in teil.md."""
        self.skills(reader=reader, target=target)
        self.write_part("alpha", "teil.md", READER)
        self.write_part("beta", "teil.md", TARGET)

    def test_reader_text_in_a_part_counts(self):
        self.split()
        self.check(expect(), [entry(target="dtb:beta/teil.md")])
        self.write_part("alpha", "teil.md", "# Teil, Anker fehlt\n")
        self.check(expect(self.ORPHANED), [entry(target="dtb:beta/teil.md")])

    def test_structure_check_in_a_part_without_entry_is_error(self):
        self.split()
        self.check(expect(("FEHLER", "dtb-alpha", "anker-register"), ("WARNUNG", "dtb-gone", "anker-verwaist")),
                   [entry(reader="dtb:gone", target="dtb:beta/teil.md")])

    def test_target_counts_only_where_the_entry_says(self):
        self.split()
        self.check(expect(self.MISSING), [entry()])  # ohne Angabe nur SKILL.md
        self.split(target=TARGET + "\n[teil.md](teil.md)\n")
        self.write_part("beta", "teil.md", "# Teil\n")
        lines = self.check(expect(("FEHLER", "dtb-beta/teil.md", "anker-fehlt")), [entry(target="dtb:beta/teil.md")])
        self.assertEqual(lines, ['FEHLER dtb-beta/teil.md: anker-fehlt — dtb:alpha sucht "## Ziel (Regel)" '
                                 'in dtb:beta/teil.md (anfang)'])

    def test_missing_target_part_is_error(self):
        self.skills()
        lines = self.check(expect(("FEHLER", "dtb-beta/weg.md", "anker-fehlt")), [entry(target="dtb:beta/weg.md")])
        self.assertIn("Ziel-Datei fehlt", lines[0])

    def test_detail_never_contains_the_separator(self):
        anchor = "**Weiche (2) — Wahl:**"
        self.skills(reader=f"`{anchor}` Anker fehlt\n", target="# Quelle\n")
        lines = self.check(expect(self.MISSING), [entry(anchor=anchor)])
        self.assertEqual(lines, [
            'FEHLER dtb-beta: anker-fehlt — dtb:alpha sucht "**Weiche (2) - Wahl:**" in dtb:beta (anfang)'])


GUARD = """# Skill

## Worktree-Guard

Siehe Vorlage.

```bash
# kein Titel
G=$(git rev-parse --git-dir)
if [ "$G" ]; then echo ja; fi
```

- Abbruch:

  ```
  ⛔ dtb:{name} schreibt globale Dateien
     und laeuft nur dort.
  ```

## Schritt 1

```bash
echo fremd
```
"""
GUARD_BASH = GUARD[GUARD.index("```bash"):GUARD.index("- Abbruch")]
GUIDE = "# Guide\n\n### Worktree-Guard (kanonische Vorlage)\n\n" + GUARD_BASH + "\n### Danach\n"
VIEW = "# Sicht\n\n**Block (Kopie).**\n- Regel\n\n```\nIn Worktrees:\n  {slug}\n```\n\n> Hinweis\n"


class BlockTests(CouplingCase):
    """Referenz dtb:alpha, Traeger dtb:beta; Skills ohne Pipeline-Kanten."""

    def guard(self, short, text=GUARD, crlf=False):
        self.write(short, skill_text(short, body=text.replace("{name}", short),
                                     tools="allowed-tools: Read, Bash"), crlf)

    def blocks(self, *extra, kinds=("bash", "meldung"), others=False):
        anchor = self.module.GUARD_ANCHOR
        carriers = (("dtb:alpha", anchor), ("dtb:beta", anchor)) + extra
        return [self.module.Block("Guard-" + art, art, ("dtb:alpha", anchor), carriers, others) for art in kinds]

    def view_blocks(self):
        anchor = "**Block (Kopie)"
        return [self.module.Block("Sicht", "bereich", ("dtb:alpha", anchor),
                                  (("dtb:alpha", anchor), ("dtb:beta", anchor)), False)]

    def test_equal_blocks_are_green_despite_skill_name_and_line_ends(self):
        self.guard("alpha")
        for crlf in (False, True):
            with self.subTest(crlf=crlf):
                self.guard("beta", crlf=crlf)
                self.check(expect(), blocks=self.blocks())

    def test_changed_bash_block_names_skill_reference_and_line(self):
        self.guard("alpha")
        self.guard("beta", GUARD.replace("echo ja", "echo nein"))
        lines = self.check(expect(("FEHLER", "dtb-beta", "block-abweichung")), blocks=self.blocks())
        self.assertEqual(lines, [
            'FEHLER dtb-beta: block-abweichung — Guard-bash in dtb:beta weicht von dtb:alpha ab, Zeile 4 des '
            'Blocks: "if [ "$G" ]; then echo nein; fi" statt "if [ "$G" ]; then echo ja; fi"'])

    def test_changed_message_is_error(self):
        self.guard("alpha")
        for old, new in (("nur dort", "ueberall"), ("   und", "  und"), ("dtb:{name}", "dtb:alpha"),
                         ("dtb:{name}", "dtb:{name}-neu"), ("dtb:{name}", "dtb:{skill}"), ("     und laeuft nur dort.\n", "")):
            with self.subTest(old=old, new=new):
                self.guard("beta", GUARD.replace(old, new))
                self.check(expect(("FEHLER", "dtb-beta", "block-abweichung")), blocks=self.blocks())

    def test_difference_only_in_the_dash_stays_visible(self):
        self.guard("alpha", GUARD.replace("# kein Titel", "# a — b"))
        self.guard("beta", GUARD.replace("# kein Titel", "# a - b"))
        lines = self.check(expect(("FEHLER", "dtb-beta", "block-abweichung")), blocks=self.blocks())
        self.assertIn('"# a - b" statt "# a \\u2014 b"', lines[0])

    def test_deleted_block_never_compares_the_next_foreign_one(self):
        self.guard("alpha")
        self.guard("beta", GUARD.replace(GUARD_BASH, ""))
        self.check(expect(("FEHLER", "dtb-beta", "block-fehlt")), blocks=self.blocks())

    def test_lost_guard_section_is_error(self):
        self.guard("alpha")
        self.guard("beta", "# Skill\n\n```bash\necho fremd\n```\n")
        self.check(expect(*[("FEHLER", "dtb-beta", "block-fehlt")] * 2), blocks=self.blocks())

    def test_missing_carrier_is_error(self):
        self.guard("alpha")
        self.check(expect(("FEHLER", "dtb-beta", "block-fehlt")), blocks=self.blocks(kinds=("bash",)))

    def test_missing_reference_is_one_error_without_follow_up(self):
        self.guard("beta")
        for text in (None, GUARD.replace(GUARD_BASH, "")):
            with self.subTest(text=text):
                if text:
                    self.guard("alpha", text)
                self.check(expect(("FEHLER", "dtb-alpha", "block-referenz")), blocks=self.blocks(kinds=("bash",)))

    def test_broken_frontmatter_has_no_follow_up(self):
        for broken, other in (("alpha", "beta"), ("beta", "alpha")):
            with self.subTest(broken=broken):
                self.guard(other)
                self.write(broken, BROKEN)
                self.check(expect(("FEHLER", "dtb-" + broken, "frontmatter")), blocks=self.blocks())

    def test_unknown_kind_is_an_error_of_the_register(self):
        self.guard("alpha")
        self.guard("beta")
        self.check(expect(("FEHLER", "lint-skills", "block-art")), blocks=self.blocks(kinds=("text",)))

    def test_unlisted_guard_is_compared_too(self):
        self.guard("alpha")
        self.guard("beta")
        changed = GUARD.replace("## Worktree-Guard", "### Worktree-Guard").replace("echo ja", "echo nein")
        self.guard("gamma", changed)
        self.check(expect(), blocks=self.blocks())
        self.check(expect(("FEHLER", "dtb-gamma", "block-abweichung")), blocks=self.blocks(others=True))

    def test_guard_quoted_in_a_code_block_is_no_guard(self):
        self.guard("alpha")
        self.guard("beta")
        self.guard("gamma", "# Skill\n\n````\n## Worktree-Guard\n\n```bash\necho\n```\n````\n")
        self.check(expect(), blocks=self.blocks(others=True))

    def test_author_guide_is_a_carrier(self):
        self.guard("alpha")
        self.guard("beta")
        blocks = self.blocks((self.module.GUARD_TEMPLATE_PAGE, "### Worktree-Guard (kanonische Vorlage)"),
                             kinds=("bash",), others=True)
        self.check(expect(("FEHLER", self.module.GUARD_TEMPLATE_PAGE, "block-fehlt")), blocks=blocks)
        for crlf in (False, True):
            with self.subTest(crlf=crlf):
                self.write_guide(GUIDE, crlf)
                self.check(expect(), blocks=blocks)
        self.write_guide(GUIDE.replace("echo ja", "echo nein"))
        self.check(expect(("FEHLER", self.module.GUARD_TEMPLATE_PAGE, "block-abweichung")), blocks=blocks)

    def test_author_guide_describing_structure_checks_is_no_reader(self):
        self.guard("alpha", GUARD + READER)
        self.guard("beta", GUARD + TARGET)
        self.write_guide(GUIDE + READER)
        blocks = self.blocks((self.module.GUARD_TEMPLATE_PAGE, "### Worktree-Guard (kanonische Vorlage)"), kinds=("bash",))
        self.check(expect(), [entry()], blocks)

    def test_range_block_runs_from_anchor_to_the_end_of_its_code_block(self):
        self.write("alpha", skill_text("alpha", body=VIEW))
        for text, rule in ((VIEW.replace("Hinweis", "Anderer Hinweis"), None),
                           (VIEW.replace("- Regel", "- Andere Regel"), "block-abweichung"),
                           (VIEW.replace("  {slug}", "  {name}"), "block-abweichung"),
                           (VIEW.replace("\n\n```\nIn", "\n\n#### Neu\n\n```\nIn"), "block-fehlt")):
            with self.subTest(rule=rule):
                self.write("beta", skill_text("beta", body=text))
                expected = expect(("FEHLER", "dtb-beta", rule)) if rule else expect()
                self.check(expected, blocks=self.view_blocks())


def errors_only(lines):
    return [line for line in lines if line.startswith("FEHLER ")]


class RealTreeTests(unittest.TestCase):
    """Belegt am echten Bestand, dass jeder Register-Eintrag wirklich etwas bewacht."""

    @classmethod
    def setUpClass(cls):
        cls.module = load_module()
        _, report = cls.module.lint(REPO)
        if report.errors:
            # In der CI laeuft der Selbsttest vor dem Lint: hier rot zu werden, verdeckte dessen Meldung.
            # Nur bei FEHLERN: mit blossen Warnungen bliebe die CI gruen und der Nachweis fiele still aus.
            raise unittest.SkipTest("Bestand hat schon FEHLER, der Lint selbst meldet sie: "
                                    + errors_only(report.lines)[0])
        skills = os.path.join(REPO, "skills")
        names = [name for name in os.listdir(skills) if name.startswith("dtb-")]
        bodies = {name: cls.module.read_skill(os.path.join(skills, name, "SKILL.md"))[1] for name in names}
        guide = cls.module.read_plain(os.path.join(REPO, *cls.module.GUARD_TEMPLATE_PAGE.split("/")))
        cls.carriers = {**bodies, cls.module.GUARD_TEMPLATE_PAGE: guide}
        cls.bodies = {**bodies, **{f"{name}/{part}": text for name in names
                                   for part, text in cls.module.read_parts(os.path.join(skills, name)).items()}}

    def run_check(self, check, register, bodies):
        report = self.module.Report()
        check(report, bodies, register)
        lines = errors_only(report.lines)
        return findings("\n".join(lines)), lines

    def test_every_anchor_is_guarded(self):
        module = self.module
        for _, target, sharpness, anchor, _ in module.ANCHORS:
            with self.subTest(target=target, anchor=anchor):
                key = module.body_key(target)
                half = len(anchor) // 2
                renamed = anchor[:half] + "X" + anchor[half:]
                body = self.bodies[key]
                if sharpness == "text":
                    body = body.replace(anchor, renamed)
                else:
                    body = "\n".join(renamed + line[len(anchor):] if line.startswith(anchor) else line
                                     for line in body.split("\n"))
                text = anchor.replace(" — ", " - ")
                expected = [f'FEHLER {key}: anker-fehlt — {item[0]} sucht "{text}" in {target} ({item[2]})'
                            for item in module.ANCHORS if (item[1], item[3]) == (target, anchor)]
                _, lines = self.run_check(module.check_anchors, module.ANCHORS, {**self.bodies, key: body})
                self.assertEqual(sorted(lines), sorted(expected))

    def test_every_block_is_guarded(self):
        module = self.module
        for block in module.BLOCKS:
            keys = [module.body_key(name) for name, _ in block.traeger]
            reference = module.body_key(block.referenz[0])
            self.assertIn(reference, keys)
            for key, (_, anchor) in zip(keys, block.traeger):
                with self.subTest(block=block.name, carrier=key):
                    lines = self.carriers[key].split("\n")
                    start, _ = module.find_block(self.carriers[key], block.art, anchor)
                    lines[start + 1] = lines[start + 1][:-1] + "~"
                    changed = [other for other in keys if other != reference] if key == reference else [key]
                    got, out = self.run_check(module.check_blocks, module.BLOCKS,
                                              {**self.carriers, key: "\n".join(lines)})
                    self.assertEqual(got, expect(*[("FEHLER", item, "block-abweichung") for item in changed]), out)

    def test_script_run_reports_both_kinds(self):
        with tempfile.TemporaryDirectory() as root:
            shutil.copytree(os.path.join(REPO, "skills"), os.path.join(root, "skills"))
            for skill, old, new in (("dtb-lesson", b"\n## Schritt 3: Duplikat-Check", b"\n## Schritt 3: Abgleich"),
                                    ("dtb-task", b"then echo HAUPT-CHECKOUT;", b"then echo HAUPT;")):
                path = os.path.join(root, "skills", skill, "SKILL.md")
                with open(path, "rb") as handle:
                    data = handle.read()
                self.assertEqual(data.count(old), 1)
                with open(path, "wb") as handle:
                    handle.write(data.replace(old, new))
            result = subprocess.run(
                [sys.executable, SCRIPT, root], capture_output=True, text=True, encoding="utf-8",
                env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8"))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(findings("\n".join(errors_only(result.stdout.splitlines()))), expect(
            ("FEHLER", "dtb-lesson", "anker-fehlt"), ("FEHLER", "dtb-lesson", "anker-fehlt"),
            ("FEHLER", "dtb-task", "block-abweichung")), result.stdout)
        for reader in ("dtb:idea-triage", "dtb:workflow-checkpoint"):
            self.assertIn(f'{reader} sucht "## Schritt 3: Duplikat-Check" in dtb:lesson (zeile)', result.stdout)
        self.assertIn("Guard-Bash in dtb:task weicht von dtb:idea ab", result.stdout)


if __name__ == "__main__":
    unittest.main()

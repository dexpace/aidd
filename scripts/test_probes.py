#!/usr/bin/env python3.14
# /// script
# requires-python = ">=3.14"
# ///
"""Tests for probes.

Run: python3.14 -m unittest discover -s scripts
"""

import contextlib
import io
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import probes

PROBE = "git grep -l -E '^MARK' -- '*.txt'"
REFERENCE = "skills/noting/references/notes.md"


def write(root: Path, rel: str, text: str) -> Path:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)
    return p


def rule(probe_bullet: str | None, key: str = "no-marks") -> str:
    """Return a reference holding one rule with key, with probe_bullet as its Probe bullet, or
    with no Probe when it is None."""
    text = (f"# Notes\n\n## Keep marks out of notes\n`{key}`\n\n"
            "- **Rule.** No note opens a line with MARK.\n"
            "- **Why.** A mark shipped (dexpace/aidd#1).\n")
    return text + (f"{probe_bullet}\n" if probe_bullet is not None else "")


class ProbesTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.root = Path(self.dir.name)
        write(self.root, ".claude-plugin/plugin.json", "{}")
        # Only the first code span is the command: git status would print what no case expects.
        self.write_probe(f"- **Probe.** `{PROBE}` lists none, and `git status` agrees.")
        fixtures = "tests/probes/no-marks"
        write(self.root, f"{fixtures}/pass/note.txt", "fine\nno MARK at the start\n")
        write(self.root, f"{fixtures}/pass/README.md", "MARK, but not in a note\n")
        write(self.root, f"{fixtures}/pass.expected", "")
        write(self.root, f"{fixtures}/fail/a.txt", "MARK\n")
        write(self.root, f"{fixtures}/fail/sub dir/b.txt", "fine\nMARK here\n")
        write(self.root, f"{fixtures}/fail/c.txt", "fine\n")
        # Not in the order git grep prints them: any order matches.
        write(self.root, f"{fixtures}/fail.expected", "sub dir/b.txt\na.txt\n")

    def tearDown(self):
        self.dir.cleanup()

    def write_probe(self, bullet: str | None) -> None:
        write(self.root, REFERENCE, rule(bullet))

    def run_main(self, *args: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = probes.main(["--root", str(self.root), *args])
        return code, out.getvalue(), err.getvalue()

    def test_cases_whose_probe_prints_what_they_expect_pass(self):
        self.assertEqual(self.run_main(),
                         (0, "probes: 2 case(s) of 1 rule(s) print what they expect\n", ""))

    def test_a_probe_narrowed_in_its_reference_fails_the_case_it_misses(self):
        self.write_probe("- **Probe.** `git grep -l -E '^MARK$' -- '*.txt'` lists none.")
        code, out, err = self.run_main()
        self.assertEqual((code, err), (1, ""))
        self.assertEqual(out, (
            "tests/probes/no-marks/fail: the Probe of skills/noting/references/notes.md:8 "
            "printed otherwise than tests/probes/no-marks/fail.expected\n"
            "  probe: git grep -l -E '^MARK$' -- '*.txt'\n"
            "  missing: sub dir/b.txt\n"
            "probes: 1 of 2 case(s) failed\n"))

    def test_a_probe_widened_in_its_reference_fails_the_case_it_lists_too_much_of(self):
        self.write_probe("- **Probe.** `git grep -l -E 'MARK'` lists none.")
        code, out, _ = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn("tests/probes/no-marks/pass: the Probe of", out)
        self.assertIn("  unexpected: README.md\n  unexpected: note.txt\n", out)
        self.assertNotIn("tests/probes/no-marks/fail:", out)

    def test_a_line_printed_twice_is_one_more_than_expected(self):
        self.write_probe(f"- **Probe.** `{PROBE} | sed p` lists none.")
        code, out, _ = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn("  unexpected: a.txt\n  unexpected: sub dir/b.txt\n", out)

    def test_anything_on_stderr_fails_a_case_whose_stdout_matches(self):
        # git refuses the pathspec and prints nothing to stdout, as on a tree with no mark.
        self.write_probe("- **Probe.** `git grep -l -E '^MARK' -- ':(nosuchmagic)*.txt'` lists "
                         "none.")
        code, out, _ = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn("tests/probes/no-marks/pass: the Probe of", out)
        self.assertIn("  stderr: fatal: Invalid pathspec magic", out)

    def test_a_probe_is_read_across_lines_and_inside_a_longer_backtick_run(self):
        self.write_probe("- **Probe.** ``git grep -l -E '^MARK' --\n  '*.txt' | tr -d '`'``\n"
                         "  lists none.")
        self.assertEqual(self.run_main()[0], 0)

    def test_code_span_reads_a_span_as_commonmark_does(self):
        for text, want in [("- **Probe.** `a b` then `c`", "a b"),
                           ("`` a`b ``", "a`b"),
                           ("`  a  `", " a "),
                           ("` `", " "),
                           ("``a``", "a"),
                           ("no span", None)]:
            with self.subTest(text=text):
                self.assertEqual(probes.code_span(text), want)

    def test_keys_choose_the_rules_whose_fixtures_run(self):
        write(self.root, "skills/noting/references/other.md",
              rule("- **Probe.** `echo wrong` lists none.", key="other-rule"))
        write(self.root, "tests/probes/other-rule/pass/x.txt", "x\n")
        write(self.root, "tests/probes/other-rule/pass.expected", "right\n")
        self.assertEqual(self.run_main("no-marks")[0], 0)
        code, out, _ = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn("  unexpected: wrong\n", out)
        self.assertIn("probes: 1 of 3 case(s) failed\n", out)

    def test_the_callers_git_and_shell_settings_do_not_reach_a_case(self):
        # Each would change what a case prints: a hook's GIT_DIR points git at another repository,
        # the user's git config colours git grep's names, their excludes file keeps the notes out
        # of the repository, BASH_ENV prints first, SHELLOPTS traces each command to stderr, and an
        # exported function takes git's place.
        home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        write(home, ".gitconfig", "[color]\n\tgrep = always\n")
        write(home, ".config/git/ignore", "*.txt\n")
        write(home, "bash_env", "echo from BASH_ENV\n")
        env = {"HOME": str(home), "XDG_CONFIG_HOME": str(home / ".config"),
               "GIT_DIR": str(home / "nowhere"), "BASH_ENV": str(home / "bash_env"),
               "SHELLOPTS": "xtrace", "BASH_FUNC_git%%": "() { echo from a function; }"}
        with mock.patch.dict(os.environ, env):
            self.assertEqual(self.run_main()[0], 0)

    def test_a_case_runs_in_bash_on_a_committed_tree_in_a_fixed_environment(self):
        home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        write(home, ".config/git/attributes", "*.txt binary\n")
        (self.root / "tests/probes/no-marks/fail/link.txt").symlink_to("a.txt")
        self.write_probe("- **Probe.** `git grep -I -l MARK -- '*.txt' >/dev/null || echo unread;"
                         " cat; echo $LC_ALL $CDPATH ${BASH_VERSION:+bash}"
                         " $(git branch --show-current) $(git status --short)"
                         " $(git log --format=%s) $(readlink link.txt)`")
        write(self.root, "tests/probes/no-marks/pass.expected", "C bash main fixture\n")
        write(self.root, "tests/probes/no-marks/fail.expected", "C bash main fixture a.txt\n")
        env = {"HOME": str(home), "LC_ALL": "en_US.UTF-8", "CDPATH": "/"}
        with mock.patch.dict(os.environ, env):
            self.assertEqual(self.run_main()[:2],
                             (0, "probes: 2 case(s) of 1 rule(s) print what they expect\n"))

    def test_git_reads_no_system_attributes_file_in_a_case(self):
        self.write_probe(f"- **Probe.** `{PROBE}; git var GIT_ATTR_SYSTEM` prints no path.")
        self.assertEqual(self.run_main()[0], 0)

    def test_a_probe_that_never_ends_stops_the_run(self):
        self.write_probe("- **Probe.** `tail -f note.txt a.txt 2>&1` lists none.")
        with mock.patch.object(probes, "TIMEOUT", 0.5):
            code, _, err = self.run_main()
        self.assertEqual(code, 2)
        self.assertIn("the Probe of skills/noting/references/notes.md:8 ran past 0.5 seconds", err)

    def test_a_case_that_cannot_run_stops_the_run_before_any_does(self):
        def remove(rel: str):
            return lambda root: (shutil.rmtree if (root / rel).is_dir() else os.remove)(root / rel)

        def add(rel: str, text: str = ""):
            return lambda root: write(root, rel, text)

        def reference(text: str):
            return lambda root: write(root, REFERENCE, text)

        fixtures = "tests/probes/no-marks"
        for name, plant, args, want in [
            ("no fixture", remove("tests/probes"), (), "tests/probes is missing"),
            ("an empty fixture folder", remove(fixtures), (),
             "tests/probes holds no fixture"),
            ("a key with no fixture", lambda root: None, ("no-marks", "absent"),
             "tests/probes/absent: is missing, so rule absent has no fixture"),
            ("a file beside the rules' folders", add("tests/probes/README.md"), (),
             "tests/probes/README.md: is no rule's fixture directory"),
            ("a key no reference holds", add("tests/probes/absent/pass.expected"), (),
             "tests/probes/absent: no reference holds a rule absent"),
            ("a key two references hold",
             add("skills/noting/references/again.md", rule(f"- **Probe.** `{PROBE}`")), (),
             "rule no-marks is held by more than one reference: "
             "skills/noting/references/again.md:3, skills/noting/references/notes.md:3"),
            ("a rule with no Probe", reference(rule(None)), (),
             "skills/noting/references/notes.md:3: rule no-marks has no Probe"),
            ("a Probe with no code span", reference(rule("- **Probe.** Read each note.")), (),
             "skills/noting/references/notes.md:8: rule no-marks's Probe holds no code span"),
            ("a tree with no .expected", remove(f"{fixtures}/pass.expected"), (),
             f"{fixtures}/pass: has no pass.expected beside it"),
            ("an .expected with no tree", add(f"{fixtures}/extra.expected"), (),
             f"{fixtures}/extra.expected: has no tree extra/ beside it"),
            ("no case expecting a line", add(f"{fixtures}/fail.expected"), (),
             f"{fixtures}: no case expects a line"),
            ("a file that is neither", add(f"{fixtures}/notes.md"), (),
             f"{fixtures}/notes.md: is neither a case's tree nor its .expected"),
        ]:
            with self.subTest(name):
                self.tearDown()
                self.setUp()
                plant(self.root)
                code, out, err = self.run_main(*args)
                self.assertEqual((code, out), (2, ""))
                self.assertIn(want, err)


if __name__ == "__main__":
    unittest.main()

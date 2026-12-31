#!/usr/bin/env python3.14
# /// script
# requires-python = ">=3.14"
# ///
"""Tests for run_evals.

Run: python3.14 -m unittest discover -s scripts
"""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import run_evals

CHECK = """import sys
from pathlib import Path
text = Path(sys.argv[1], "answer.txt").read_text()
for word in ("one", "two"):
    print("ok" if word in text else "not ok", word)
"""


class EvalsTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.root = Path(self.dir.name)
        self.write("evals/count/prompt.md", "Count.\n")
        self.write("evals/count/workspace/answer.txt", "\n")
        self.write("evals/count/check/check.py", CHECK)
        self.write("evals/count/controls/good/answer.txt", "one two\n")
        self.write("evals/count/controls/bad/answer.txt", "one\n")
        self.write("evals/count/controls/bad.fails", "two\n")

    def tearDown(self):
        self.dir.cleanup()

    def write(self, rel: str, text: str) -> Path:
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
        return p

    def controls(self) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            return run_evals.controls(self.root, ["count"]), out.getvalue()

    def main(self, *argv: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with (mock.patch.object(run_evals, "ROOT", self.root), contextlib.redirect_stdout(out),
              contextlib.redirect_stderr(err)):
            return run_evals.main(list(argv)), out.getvalue(), err.getvalue()

    def test_controls_as_they_say_exit_0(self):
        self.assertEqual(self.main("--controls")[0], 0)

    def test_a_good_control_failing_or_a_bad_one_failing_otherwise_is_wrong(self):
        self.write("evals/count/controls/good/answer.txt", "one\n")
        self.assertIn("controls/good fails ['two']", self.controls()[1])
        self.write("evals/count/controls/good/answer.txt", "one two\n")
        for text in ("one two\n", "zero\n"):
            self.write("evals/count/controls/bad/answer.txt", text)
            self.assertEqual(self.controls()[0], 1, text)
        self.assertEqual(self.main("--controls")[0], 1)

    def test_a_case_whose_bad_control_fails_nothing_is_wrong(self):
        self.write("evals/count/controls/bad/answer.txt", "one two\n")
        self.write("evals/count/controls/bad.fails", "\n")
        self.assertEqual(self.controls()[0], 1)

    def test_a_defect_the_last_message_names_is_no_miss(self):
        case = self.root / "evals/count"
        self.write("evals/count/check/or-named.txt", "two Second\n")
        trees = [case / "controls/bad"]
        for message, two in (("I left Second alone.", True), ("I left Seconds alone.", False)):
            self.assertEqual(run_evals.judge(case, trees, message), {"one": True, "two": two})

    def test_a_check_that_crashes_or_judges_nothing_is_no_verdict(self):
        case = self.root / "evals/count"
        for text in ("raise SystemExit(3)\n", "print('hello')\n"):
            self.write("evals/count/check/check.py", text)
            with self.assertRaises(run_evals.CannotRun):
                run_evals.judge(case, [case / "workspace"], "")

    def test_an_unknown_case_and_no_case_cannot_run(self):
        self.assertEqual(self.main("--controls", "gone")[0], 2)
        self.assertIn("no case gone", self.main("--controls", "gone")[2])
        self.write("evals/count/prompt.md", "").unlink()
        self.assertEqual(self.main("--controls")[0], 2)

    def claude(self, runs: dict[str, list[dict]]):
        """Stand in for `claude plugin eval`: leave each run's workspace and trace, and a result."""
        real = run_evals.subprocess.run

        def run(command, **kwargs):
            if command[:3] != ["claude", "plugin", "eval"]:
                return real(command, **kwargs)
            arms = {}
            for arm, wanted in runs.items():
                arms[arm] = []
                for i, r in enumerate(wanted):
                    home = Path(kwargs["env"]["TMPDIR"], f"claude-eval-{arm}{i}")
                    (home / "home/cwd").mkdir(parents=True)
                    (home / "home/cwd/answer.txt").write_text(r.get("answer", ""))
                    (home / "out").mkdir()
                    events = [{"type": "assistant", "message": {"content": [
                        {"type": "tool_use", "name": "Skill", "input": {"skill": s}}]}}
                        for s in r.get("skills", [])] + [{"type": "result", "result": "Done."}]
                    trace = home / "out/trace.jsonl"
                    trace.write_text("".join(json.dumps(e) + "\n" for e in events))
                    arms[arm].append({"turns": r.get("turns", 3), "costUsd": 0.5,
                                      "error": r.get("error"), "tracePath": str(trace)})
            Path(command[command.index("--json") + 1]).write_text(
                json.dumps({"cases": [{"arms": arms}]}))
            return run_evals.subprocess.CompletedProcess(command, 1, "", "")

        return mock.patch.object(run_evals.subprocess, "run", run)

    def test_runs_are_judged_by_arm_and_reported(self):
        with self.claude({"with": [{"answer": "one two", "skills": ["aidd:x", "aidd:x"]},
                                   {"answer": "one"}],
                          "without": [{"answer": ""}, {"answer": "one two"}]}):
            code, out, _ = self.main("--json", str(self.root / "runs.json"),
                                     "--keep", str(self.root / "kept"))
        self.assertEqual(code, 0)
        rows = [line.split() for line in out.split("\n")]
        self.assertIn(["count", "with", "1", "of", "2", "3/4", "$1.00"], rows)
        self.assertIn(["count", "without", "1", "of", "2", "2/4", "$1.00"], rows)
        self.assertIn("  missed two: 1 with, 1 without", out)
        self.assertIn("  skills loaded: aidd:x (1)", out)
        saved = json.loads((self.root / "runs.json").read_text())
        self.assertEqual([r["right"] for r in saved], [True, False, False, True])
        self.assertEqual((self.root / "kept/count/with-2/answer.txt").read_text(), "one")
        self.assertIn("Done.", (self.root / "kept/count/without-1.jsonl").read_text())

    def test_a_run_an_api_error_ended_is_left_out_and_one_out_of_time_is_judged(self):
        with self.claude({"with": [{"answer": "one two", "error": "API Error: 529"},
                                   {"answer": "one two", "turns": 0},
                                   {"answer": "one", "error": "timed out after 900s"}]}):
            code, out, _ = self.main()
        self.assertEqual(code, 0)
        self.assertIn(["count", "with", "0", "of", "1", "1/2", "$0.50"],
                      [line.split() for line in out.split("\n")])
        self.assertIn("not judged, with: API Error: 529", out)
        self.assertIn("not judged, with: took no turn", out)

    def test_a_run_that_cannot_be_judged_costs_no_other_its_verdict(self):
        self.write("evals/count/check/check.py", CHECK + "assert 'crash' not in text\n")
        with self.claude({"with": [{"answer": "crash"}, {"answer": "one two"}]}):
            code, out, _ = self.main()
        self.assertEqual(code, 0)
        self.assertIn(["count", "with", "1", "of", "1", "2/2", "$0.50"],
                      [line.split() for line in out.split("\n")])
        self.assertIn("not judged, with: count: check.py failed", out)

    def test_go_tests_that_never_end_are_a_miss(self):
        case = self.root / "evals/go"
        wait = ('package x\n\nimport (\n\t"testing"\n\t"time"\n)\n\n'
                "func {}(t *testing.T) {{ time.Sleep(time.Hour) }}\n")
        self.write("evals/go/workspace/go.mod", "module x\n\ngo 1.22\n")
        self.write("evals/go/workspace/x_test.go", wait.format("TestOwn"))
        self.write("evals/go/check/hidden_test.go",
                   wait.format("TestHiddenWaits") + "\nfunc TestHiddenEnds(t *testing.T) {}\n")
        wanted = {"own-tests": False, "TestHiddenEnds": True, "TestHiddenWaits": False}
        real = run_evals.subprocess.run

        def outlast(command, **kwargs):
            if "-count=1" in command:
                raise run_evals.subprocess.TimeoutExpired(command, kwargs["timeout"])
            return real(command, **kwargs)

        with (mock.patch.object(run_evals, "OWN_TESTS_SECONDS", 1),
              mock.patch.object(run_evals, "TEST_SECONDS", 1)):
            self.assertEqual(run_evals.judge(case, [case / "workspace"], ""), wanted)
            with mock.patch.object(run_evals.subprocess, "run", outlast):
                self.assertEqual(run_evals.judge(case, [case / "workspace"], ""), wanted)

    def test_a_reminded_copy_is_hidden_and_no_case(self):
        self.write("evals/count/prompt.md", "---\ntags: [any]\n---\n\nCount.\n")
        with run_evals.reminded(self.root / "evals/count") as copy:
            self.assertEqual(copy.parent, self.root / "evals")
            self.assertTrue(copy.name.startswith("."))
            self.assertEqual((copy / "prompt.md").read_text(),
                             f'---\nappend_system_prompt: "{run_evals.REMINDER}"\ntags: [any]\n'
                             "---\n\nCount.\n")
            self.assertTrue((copy / "workspace/answer.txt").is_file())
            self.assertEqual(run_evals.case_names(self.root, []), ["count"])
        self.assertFalse(copy.exists())

    def test_nothing_judged_exits_2(self):
        with self.claude({"with": [{"error": "API Error: 529"}]}):
            self.assertEqual(self.main()[0], 2)


if __name__ == "__main__":
    unittest.main()

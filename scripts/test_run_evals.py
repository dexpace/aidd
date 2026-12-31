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
import os
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

import run_evals

CHECK = """import sys
from pathlib import Path
text = Path(sys.argv[1], "answer.txt").read_text()
for word in ("one", "and two"):
    print("ok" if word in text else "not ok", word)
"""
PATCH = """{names}

--- a/answer.txt
+++ b/answer.txt
@@ -1 +1 @@
-one and two
+{line}
"""
WAIT = """package x

import (
	"testing"
	"time"
)

func {}(t *testing.T) {{ time.Sleep(time.Hour) }}
"""
OWN_TEST = """package x

import "testing"

func TestOne(t *testing.T) {
	if One() %s 1 {
		t.Fatal()
	}
}
"""


class Tool:
    """Stands in for `claude plugin eval`: leaves each run's workspace and trace, and a result."""

    def __init__(self, *documents):
        self.documents, self.commands, self.prompts = list(documents), [], []

    def __call__(self, command, cwd, tmp):
        self.commands.append(command)
        self.prompts.append(Path(command[3]).read_text())
        document = self.documents.pop(0)
        if document is None:
            return "killed"
        if isinstance(document, BaseException):
            raise document
        arms = {}
        for arm, wanted in document.pop("arms", {}).items():
            arms[arm] = []
            for i, r in enumerate(wanted):
                kept = tmp / f"claude-eval-{arm}{i}"
                home = kept / r.get("home", "home")
                (home / "cwd").mkdir(parents=True)
                (home / "cwd/answer.txt").write_text(r.get("answer", ""))
                (kept / "out").mkdir()
                events = [{"type": "system", "subtype": "init", "model": "m-1",
                           "claude_code_version": "9.9"}]
                events += [{"type": "assistant", "message": {"content": [
                    {"type": "tool_use", "name": "Skill", "input": {"skill": s}}]}}
                    for s in r.get("skills", [])]
                events += [{"type": "user", "message": {"content": [
                    {"type": "tool_result", "is_error": e, "content": text}]}}
                    for e, text in r.get("answers", [])]
                events += [{"type": "user", "message": {"content": "A prompt."}},
                           *[{"type": "system", "subtype": "permission_denied",
                              "message": "No."}] * r.get("refused", 0)]
                trace = kept / "out/trace.jsonl"
                trace.write_text("".join(json.dumps(e) + "\n" for e in events))
                if home.parent.name == "sealed":
                    home.parent.chmod(0)
                    kept.chmod(0o500)
                arms[arm].append({"turns": r.get("turns", 3), "costUsd": 0.5,
                                  "error": r.get("error"), "tracePath": str(trace)})
        count = sum(map(len, arms.values()))
        result = {"partial": False, "costUsd": 0.5 * count,
                  "cases": [{"arms": arms}] if arms else []} | document
        Path(command[command.index("--json") + 1]).write_text(json.dumps(result))
        return "1 case file did not load"


REAL_FOLDER = tempfile.TemporaryDirectory


def held(*args, prefix, **kwargs) -> tempfile.TemporaryDirectory:
    """Make the folder of a case's runs, which has no prefix, one a test can tell."""
    return REAL_FOLDER(*args, prefix=prefix or "held-", **kwargs)


RIGHT, WRONG = {"answer": "one and two"}, {"answer": "one"}


class EvalsTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.root = Path(self.dir.name)
        self.case("count")
        self.claude = "/usr/bin/true"
        self.read_only, self.longest = (), 999  # The tests' own folder is below /tmp, or long.

    def case(self, name: str) -> None:
        for rel, text in {"prompt.md": "---\ntags: [any]\n---\n\nCount.\n",
                          "workspace/answer.txt": "\n", "check/check.py": CHECK,
                          "controls/good/answer.txt": "one and two\n",
                          "controls/bad/none.patch": PATCH.format(names="one\nand two", line="0"),
                          "controls/bad/two.patch": PATCH.format(names="and two", line="one"),
                          }.items():
            self.write(f"evals/{name}/{rel}", text)

    def write(self, rel: str, text: str) -> Path:
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
        return p

    def main(self, *argv: str, tool: Tool | None = None) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        which = run_evals.shutil.which
        with (mock.patch.object(run_evals, "ROOT", self.root),
              mock.patch.object(run_evals, "READ_ONLY", self.read_only),
              mock.patch.object(run_evals, "LONGEST_TMP", self.longest),
              mock.patch.object(run_evals.tempfile, "TemporaryDirectory", held),
              mock.patch.object(run_evals, "run_to_its_end", tool),
              mock.patch.object(run_evals.shutil, "which",
                                lambda c: self.claude if c == "claude" else which(c)),
              contextlib.redirect_stdout(out), contextlib.redirect_stderr(err)):
            return run_evals.main(["--tmp", str(self.root), *argv]), out.getvalue(), err.getvalue()

    def row(self, *cells: str, out: str) -> None:
        self.assertIn(" ".join(cells).split(), [line.split() for line in out.split("\n")])

    # Controls.

    def test_controls_as_they_say_exit_0(self):
        code, out, _ = self.main("--controls")
        self.assertEqual(code, 0, out)
        self.assertIn("count: 2 checks, 2 patches", out)

    def test_a_good_control_failing_a_check_is_wrong(self):
        self.write("evals/count/controls/good/answer.txt", "one\n")
        code, out, _ = self.main("--controls")
        self.assertEqual(code, 1)
        self.assertIn("controls/good fails ['and two']", out)

    def test_a_workspace_right_as_it_is_is_wrong(self):
        self.write("evals/count/workspace/answer.txt", "one and two\n")
        code, out, _ = self.main("--controls")
        self.assertEqual(code, 1)
        self.assertIn("the workspace alone holds every check", out)

    def test_a_patch_failing_more_or_less_than_it_says_is_wrong(self):
        for names, line in (("and two", "0"), ("one\nand two", "one"), ("one", "one and two,")):
            self.write("evals/count/controls/bad/two.patch", PATCH.format(names=names, line=line))
            code, out, _ = self.main("--controls")
            self.assertEqual(code, 1, line)
            self.assertIn("two.patch fails", out)

    def test_a_patch_that_does_not_apply_is_wrong_and_the_others_are_judged(self):
        self.write("evals/count/controls/bad/a.patch",
                   PATCH.format(names="one", line="0").replace("-one and two", "-three"))
        self.write("evals/count/controls/bad/two.patch", PATCH.format(names="and two", line="0"))
        code, out, _ = self.main("--controls")
        self.assertEqual(code, 1)
        self.assertIn("a.patch does not apply", out)
        self.assertIn("two.patch fails", out)

    def test_a_check_no_patch_fails_is_wrong(self):
        self.write("evals/count/controls/bad/none.patch", "").unlink()
        code, out, _ = self.main("--controls")
        self.assertEqual(code, 1)
        self.assertIn("no patch fails ['one']", out)

    def test_own_tests_of_a_case_that_is_no_go_case_are_shown_to_fail(self):
        self.write("evals/count/check/check.py", CHECK + 'print("ok" if "." not in text else '
                   '"not ok", "own-tests")\n')
        code, out, _ = self.main("--controls")
        self.assertEqual(code, 1)
        self.assertIn("no patch fails ['own-tests']", out)
        self.write("evals/count/controls/bad/own.patch",
                   PATCH.format(names="own-tests", line="one and two."))
        self.assertEqual(self.main("--controls")[0], 0)
        self.write("evals/count/controls/bad/own.patch",
                   PATCH.format(names="own-tests", line="one and two!"))
        self.assertIn("own.patch fails [], not ['own-tests']", self.main("--controls")[1])

    def test_a_go_control_that_does_not_compile_is_wrong_and_said_so(self):
        case = self.go_case()
        self.write("evals/go/controls/good/x.go", "package x\n\nfunc One() int { return 1 }\n")
        self.write("evals/go/controls/good/x_test.go", OWN_TEST % "!=")
        for name, names, line in (("other", "TestHiddenOne", "func Two() int { return 1 }"),
                                  ("nought", "TestHiddenOne", "func One() int { return 0 }")):
            self.write(f"evals/go/controls/bad/{name}.patch",
                       f"{names}\n\n--- a/x.go\n+++ b/x.go\n@@ -1,3 +1,3 @@\n package x\n \n"
                       f"-func One() int {{ return 1 }}\n+{line}\n")
        code, out, _ = self.main("--controls", "go")
        self.assertEqual((code, out.count("\n")), (1, 3), out)
        self.assertIn("go: other.patch does not compile", out)
        (case / "controls/bad/other.patch").unlink()
        self.assertEqual(self.main("--controls", "go")[0], 0)
        self.write("evals/go/controls/good/x.go", "package x\n")
        self.assertIn("controls/good does not compile", self.main("--controls", "go")[1])

    # Judging.

    def test_a_check_that_crashes_or_judges_nothing_is_no_verdict(self):
        case = self.root / "evals/count"
        for text in ("raise SystemExit(3)\n", "print('hello')\n"):
            self.write("evals/count/check/check.py", text)
            with self.assertRaises(run_evals.CannotRun):
                run_evals.judge(case, case / "workspace")

    def test_a_check_printing_a_byte_that_is_not_utf_8_is_read(self):
        self.write("evals/count/check/check.py",
                   "import sys\nsys.stdout.buffer.write(b'ok one\\nnot ok \\xff\\n')\n")
        case = self.root / "evals/count"
        self.assertEqual(run_evals.judge(case, case / "workspace"), {"one": True, "\ufffd": False})

    def go_case(self) -> Path:
        case = self.root / "evals/go"
        self.write("evals/go/prompt.md", "Go.\n")
        self.write("evals/go/workspace/go.mod", "module x\n\ngo 1.22\n")
        self.write("evals/go/workspace/x.go", "package x\n\nfunc One() int { return 0 }\n")
        self.write("evals/go/check/hidden_test.go", "package x\n\nimport \"testing\"\n\n"
                   "func TestHiddenOne(t *testing.T) {\n\tif One() != 1 {\n\t\tt.Fatal()\n\t}\n}\n")
        return case

    def tree(self, **files: str) -> Path:
        """A run's work on the Go case, each name's _ standing for a dot."""
        tree = Path(tempfile.mkdtemp(dir=self.root))
        base = {"go_mod": "module x\n\ngo 1.22\n",
                "x_go": "package x\n\nfunc One() int { return 1 }\n"}
        for name, text in (base | files).items():
            stem, _, suffix = name.rpartition("_")
            (tree / f"{stem}.{suffix}").write_text(text)
        return tree

    def test_go_work_is_judged_by_its_tests_and_by_whether_they_notice(self):
        case = self.go_case()
        all_held = {"own-tests": True, "tests-notice": True, "compiles": True,
                    "TestHiddenOne": True}
        for files, missed in (
                ({"x_test_go": OWN_TEST % "!="}, set()),
                ({"x_test_go": OWN_TEST % "!=" + 'func f() { println("a" + "b"); return; f() }\n'},
                 {"own-tests"}),  # go vet: unreachable code
                ({}, {"tests-notice"}),
                ({"x_test_go": "package x\n"}, {"tests-notice"}),
                ({"x_test_go": OWN_TEST % ">"}, {"tests-notice"}),
                ({"x_test_go": OWN_TEST % "=="}, {"own-tests", "tests-notice"}),
                ({"x_go": "package x\n\nfunc Two() int { return 1 }\n"},
                 {"tests-notice", "compiles", "TestHiddenOne"})):
            self.assertEqual(run_evals.judge(case, self.tree(**files)),
                             {n: n not in missed for n in all_held}, files)

    def test_go_tests_that_never_end_are_a_miss(self):
        case = self.go_case()
        self.write("evals/go/check/wait_test.go", WAIT.format("TestHiddenWaits"))
        tree = self.tree(x_test_go=WAIT.format("TestOwn"))
        # Tests that never end fail over the code the run started from too, so tests-notice holds.
        wanted = {"own-tests": False, "tests-notice": True, "compiles": True,
                  "TestHiddenOne": True, "TestHiddenWaits": False}
        real = subprocess.run

        def outlast(command, **kwargs):
            if "-count=1" in command:
                raise subprocess.TimeoutExpired(command, kwargs["timeout"])
            return real(command, **kwargs)

        with (mock.patch.object(run_evals, "OWN_TESTS_SECONDS", 1),
              mock.patch.object(run_evals, "TEST_SECONDS", 1)):
            self.assertEqual(run_evals.judge(case, tree), wanted)
            with mock.patch.object(run_evals.subprocess, "run", outlast):
                self.assertEqual(run_evals.judge(case, tree), wanted)

    # Running.

    def test_runs_are_judged_by_arm_and_reported(self):
        tool = Tool({"arms": {"with": [RIGHT | {"skills": ["aidd:x", "aidd:x"]},
                                       WRONG | {"refused": 2}],
                              "without": [{"answer": ""}, RIGHT]}})
        code, out, _ = self.main("--runs", "2", "--json", str(self.root / "new/runs.json"),
                                 "--keep", str(self.root / "kept"), tool=tool)
        self.assertEqual(code, 0)
        self.row("count with 1 of 2 2 of 2 3/4 $1.00", out=out)
        self.row("count without 1 of 2 2 of 2 2/4 $1.00", out=out)
        self.assertIn("  missed and two: 1 with, 1 without", out)
        self.assertIn("  skills loaded: aidd:x (1)\n  refused a tool call: 1 with\n", out)
        self.assertIn("ran on m-1 by Claude Code 9.9", out)
        saved = json.loads((self.root / "new/runs.json").read_text())
        self.assertEqual([r["right"] for r in saved], [True, False, False, True])
        self.assertEqual({(r["model"], r["version"]) for r in saved}, {("m-1", "9.9")})
        self.assertEqual([r["refused"] for r in saved], [0, 2, 0, 0])
        self.assertEqual((self.root / "kept/count/with-2/answer.txt").read_text(), "one")
        self.assertIn("aidd:x", (self.root / "kept/count/with-1.jsonl").read_text())
        self.assertEqual(list(self.root.glob("held-*")), [])

        self.write("evals/count/check/check.py", CHECK.replace('"and two"', '"two"'))
        code, out, _ = self.main("--judge", str(self.root / "kept"))
        self.assertEqual(code, 0)
        self.row("count with 1 of 2 2 of 2 3/4 $0.00", out=out)
        self.assertIn("  missed two: 1 with, 1 without", out)
        self.assertEqual(self.main("--judge", str(self.root / "gone"))[0], 2)

    def test_the_command_carries_each_option(self):
        def command(prompt: str, *middle: str) -> list[str]:
            return ["claude", "plugin", "eval", prompt, "--trust-plugin", "--scaffold",
                    "--keep-temp", "--no-publish", "--output-dir", "DIR/report", *middle,
                    "--allow-tools", "Write", "Edit", "Bash", "--json", "DIR/result.json"]

        def run(*argv: str) -> tuple[list[str], str]:
            tool = Tool({"arms": {"with": [RIGHT]}})
            self.main(*argv, tool=tool)
            given = tool.commands[0]
            tmp = str(Path(given[-1]).parent)
            return [a.replace(tmp, "DIR") for a in given], tool.prompts[0]

        case = str(self.root / "evals/count/prompt.md")
        given, prompt = run()
        self.assertEqual(given, command(case, "--ablation", "with-without", "--runs", "3",
                                        "--concurrency", "3", "--max-cost-usd", "10.0000"))
        self.assertEqual(prompt, "---\ntags: [any]\n---\n\nCount.\n")
        given, prompt = run("--ablation", "none", "--runs", "5", "--jobs", "8", "--max-cost-usd",
                            "2.5", "--model", "m", "--remind")
        copy = Path(given[3])
        self.assertEqual(given, command(str(copy), "--ablation", "none", "--runs", "5",
                                        "--concurrency", "8", "--max-cost-usd", "2.5000",
                                        "--model", "m"))
        self.assertEqual(copy.parent.parent, self.root / "evals")
        self.assertRegex(copy.parent.name, r"^\.count-")
        self.assertFalse(copy.exists())
        self.assertEqual(prompt, f'---\nappend_system_prompt: "{run_evals.REMINDER}"\n'
                                 "tags: [any]\n---\n\nCount.\n")

    def test_a_reminded_copy_a_killed_run_left_is_no_case(self):
        self.case(".count-x1")
        self.assertEqual(run_evals.case_names(self.root, []), ["count"])

    def test_cases_share_one_budget(self):
        for name in ("next", "over"):
            self.case(name)
        arms = {"arms": {"with": [RIGHT, RIGHT, RIGHT]}}
        tool = Tool(*({k: dict(v) for k, v in arms.items()} for _ in range(3)))
        code, out, _ = self.main("--ablation", "none", "--max-cost-usd", "2", tool=tool)
        self.assertEqual(code, 0)
        self.assertEqual([c[c.index("--max-cost-usd") + 1] for c in tool.commands],
                         ["2.0000", "0.5000"])
        self.row("over with 0 of 0 0 of 3 0/0 $0.00", out=out)
        self.assertIn("  not judged, 3 with: not run: cost_ceiling", out)

    def test_a_run_the_ceiling_cut_is_said_and_so_is_an_arm_it_left_out(self):
        self.case("next")
        tool = Tool({"arms": {"with": [RIGHT, RIGHT]}, "partial": True,
                     "partialReason": "cost_ceiling"})
        code, out, _ = self.main(tool=tool)
        self.assertEqual(code, 0)
        self.assertEqual(len(tool.commands), 1)
        self.row("count with 2 of 2 2 of 3 4/4 $1.00", out=out)
        self.row("count without 0 of 0 0 of 3 0/0 $0.00", out=out)
        self.assertIn("  not judged, 1 with: not run: cost_ceiling", out)
        self.assertIn("  not judged, 3 without: not run: cost_ceiling", out)

    def test_a_case_that_does_not_load_costs_the_next_nothing(self):
        self.case("next")
        tool = Tool({}, {"arms": {"with": [RIGHT] * 3}})
        code, out, _ = self.main("--ablation", "none", tool=tool)
        self.assertEqual(code, 0)
        self.assertIn("  not judged, 3 with: not run: 1 case file did not load", out)
        self.row("next with 3 of 3 3 of 3 6/6 $1.50", out=out)

    def test_a_tool_that_dies_keeps_its_folder_and_starts_no_other_case(self):
        for name in ("next", "over"):
            self.case(name)
        tool = Tool({"arms": {"with": [RIGHT] * 3}}, None)
        saved = self.root / "runs.json"
        code, out, _ = self.main("--ablation", "none", "--json", str(saved), tool=tool)
        self.assertEqual(code, 0)
        self.assertEqual(len(tool.commands), 2)
        self.row("count with 3 of 3 3 of 3 6/6 $1.50", out=out)
        kept, = self.root.glob("held-*")
        self.assertIn(f"left no result, and its runs in {kept}: killed", out)
        self.assertIn("3 with: not run: what the case before it spent is unknown", out)
        self.assertEqual([r["right"] for r in json.loads(saved.read_text())],
                         [True] * 3 + [False] * 6)

    def test_what_is_judged_is_saved_before_the_next_case_starts(self):
        self.case("next")
        saved = self.root / "runs.json"
        tool = Tool({"arms": {"with": [RIGHT]}}, RuntimeError())
        with self.assertRaises(RuntimeError):
            self.main("--ablation", "none", "--runs", "1", "--json", str(saved), tool=tool)
        self.assertEqual([(r["case"], r["right"]) for r in json.loads(saved.read_text())],
                         [("count", True)])

    def test_a_run_that_cannot_be_judged_costs_no_other_its_verdict(self):
        self.write("evals/count/check/check.py", CHECK + "assert 'crash' not in text\n")
        tool = Tool({"arms": {"with": [
            {"answer": "crash"}, RIGHT, RIGHT | {"error": "API Error: 529"}, RIGHT | {"turns": 0},
            RIGHT | {"error": "API Error: 400 upstream request timed out"},
            RIGHT | {"home": "elsewhere"}, WRONG | {"error": "timed out after 900s"},
            WRONG | {"error": "exit 1: Reached maximum number of turns (80) \u00b7 stderr: x"}]}})
        code, out, err = self.main("--ablation", "none", "--runs", "8", tool=tool)
        self.assertEqual(code, 0)
        self.row("count with 1 of 3 3 of 8 4/6 $4.00", out=out)
        for why in ("CannotRun: count: check.py failed", "API Error: 529", "took no turn",
                    "API Error: 400", "FileNotFoundError: no workspace at"):
            self.assertIn(f"  not judged, 1 with: {why}", out)
        kept, = self.root.glob("held-*")
        self.assertIn(f"count: what its runs left stays in {kept}", err)

    def test_a_run_whose_shell_never_worked_is_not_judged_and_ends_the_rest(self):
        self.case("next")
        failed = run_evals.NO_SANDBOX + ": no sockets"
        tool = Tool({"arms": {"with": [RIGHT | {"answers": [(True, failed)]},
                                       RIGHT | {"answers": [(False, f"grep: {failed}")]}]}})
        code, out, _ = self.main("--ablation", "none", "--runs", "2", tool=tool)
        self.assertEqual((code, len(tool.commands)), (0, 1))
        self.row("count with 1 of 1 1 of 2 2/2 $1.00", out=out)
        self.assertIn(f"  not judged, 1 with: CannotRun: {run_evals.NO_SANDBOX}, so no shell", out)
        self.assertIn("2 with: not run: the sandbox of the case before it did not start", out)

    def test_an_interrupt_while_judging_reports_what_is_judged(self):
        for name in ("next", "over"):
            self.case(name)
        tool = Tool({"arms": {"with": [RIGHT, RIGHT]}}, {"arms": {"with": [RIGHT] * 2}})
        real, judged = run_evals.judge, []

        def judge(case, tree):
            judged.append(case)
            if len(judged) == 4:
                raise KeyboardInterrupt
            return real(case, tree)

        with mock.patch.object(run_evals, "judge", judge):
            code, out, err = self.main("--ablation", "none", "--runs", "2", "--json",
                                       str(self.root / "runs.json"), tool=tool)
        self.assertEqual((code, len(tool.commands)), (0, 2))
        self.row("count with 2 of 2 2 of 2 4/4 $1.00", out=out)
        self.row("next with 1 of 1 1 of 2 2/2 $1.00", out=out)
        self.assertIn("  not judged, 1 with: interrupted before it was judged", out)
        self.assertIn("  not judged, 2 with: not run: interrupted", out)
        kept, = self.root.glob("held-*")
        self.assertIn(f"next: what its runs left stays in {kept}", err)
        self.assertEqual(len(json.loads((self.root / "runs.json").read_text())), 6)

    def test_a_run_that_cannot_be_kept_is_judged_and_its_folder_stays(self):
        tool = Tool({"arms": {"with": [RIGHT]}})
        with mock.patch.object(run_evals, "keep", side_effect=OSError("disk full")):
            code, out, err = self.main("--ablation", "none", "--runs", "1", "--keep",
                                       str(self.root / "kept"), tool=tool)
        self.assertEqual(code, 0)
        self.row("count with 1 of 1 1 of 1 2/2 $0.50", out=out)
        self.assertIn("with-1 is judged but not kept: OSError: disk full", err)
        kept, = self.root.glob("held-*")
        self.assertEqual(len(list(kept.glob("claude-eval-*/home/cwd/answer.txt"))), 1)

    def test_a_workspace_the_tool_sealed_is_opened(self):
        tool = Tool({"arms": {"with": [RIGHT | {"home": "sealed/home"}]}})
        code, out, _ = self.main("--ablation", "none", "--runs", "1", tool=tool)
        self.assertEqual(code, 0)
        self.row("count with 1 of 1 1 of 1 2/2 $0.50", out=out)
        self.assertEqual(list(self.root.glob("held-*")), [])

    def test_nothing_judged_exits_2(self):
        tool = Tool({"arms": {"with": [{"error": "API Error: 529"}]}})
        self.assertEqual(self.main(tool=tool)[0], 2)

    # Before spending.

    def test_what_would_lose_a_result_is_refused_before_a_run(self):
        saved = self.write("runs.json", "[1]\n")
        self.write("kept/count/with-1/answer.txt", "")
        for argv, why in ((["--keep", str(self.root / "kept")], "already holds runs of count"),
                          (["--json", str(self.root)], "Is a directory"),
                          (["gone"], "no case gone")):
            code, _, err = self.main("--json", str(saved), *argv, tool=Tool())
            self.assertEqual(code, 2)
            self.assertIn(why, err)
        self.assertEqual(saved.read_text(), "[1]\n")
        self.claude = None
        self.assertIn("needs `claude`", self.main(tool=Tool())[2])

    def test_runs_work_where_their_sandbox_lets_them_write(self):
        self.read_only = (self.root / "tmp", self.root / "var/tmp")
        for below in ("tmp", "tmp/x", "var/tmp/x"):
            code, _, err = self.main("--tmp", str(self.root / below), tool=Tool())
            self.assertEqual(code, 2, below)
            self.assertIn("no shell command write", err)
        self.read_only, self.longest = (), len(str(self.root.resolve())) + 2
        code, _, err = self.main("--tmp", str(self.root / "ab"), tool=Tool())
        self.assertEqual(code, 2)
        self.assertIn("the sandbox of a run would not start below it", err)
        self.assertEqual(self.main("--tmp", str(self.root / "a"), "--ablation", "none", "--runs",
                                   "1", tool=Tool({"arms": {"with": [RIGHT]}}))[0], 0)
        self.assertEqual(run_evals.READ_ONLY, (Path("/tmp"), Path("/var/tmp")))
        for home, cache, folder in (("home", "", "home/.cache"), ("home", "cache", "cache")):
            tool = Tool({"arms": {"with": [RIGHT]}})
            args = run_evals.parse(["--ablation", "none", "--runs", "1"])
            with (mock.patch.object(Path, "home", lambda home=home: self.root / home),
                  mock.patch.dict(os.environ, XDG_CACHE_HOME=cache and str(self.root / cache)),
                  mock.patch.object(run_evals.shutil, "which", lambda c: self.claude),
                  mock.patch.object(run_evals, "READ_ONLY", ()),
                  mock.patch.object(run_evals, "LONGEST_TMP", 999),
                  mock.patch.object(run_evals, "run_to_its_end", tool),
                  contextlib.redirect_stderr(io.StringIO())):
                run_evals.check_before_spending(self.root, ["count"], args)
                run_evals.run_all(self.root, ["count"], args)
            self.assertEqual(Path(tool.commands[0][-1]).parent.parent,
                             self.root / folder / "aidd-evals")

    def test_a_go_a_run_cannot_see_is_refused_where_a_case_needs_it(self):
        self.go_case()
        there = self.write("home/go/bin/go", "")
        for go, home, why in ((None, "/nowhere", "need `go` on PATH"),
                              (str(there), str(self.root / "home"), "is in the home directory")):
            with (mock.patch.object(run_evals.shutil, "which", lambda c, go=go: go or
                                    (self.claude if c == "claude" else None)),
                  mock.patch.object(Path, "home", lambda home=home: Path(home)),
                  mock.patch.object(run_evals, "ROOT", self.root),
                  contextlib.redirect_stderr(io.StringIO()) as err):
                self.assertEqual(run_evals.main(["go"]), 2)
            self.assertIn(why, err.getvalue())

    def test_a_json_file_that_cannot_be_written_stops_nothing(self):
        tool = Tool({"arms": {"with": [RIGHT]}})
        with mock.patch.object(Path, "replace", side_effect=OSError("disk full")):
            code, out, err = self.main("--ablation", "none", "--runs", "1", "--json",
                                       str(self.root / "runs.json"), tool=tool)
        self.assertEqual(code, 0)
        self.assertIn("runs.json is not written: disk full", err)
        self.row("count with 1 of 1 1 of 1 2/2 $0.50", out=out)

    def test_a_json_path_that_is_no_file_is_written_to_once_and_left(self):
        pipe = self.root / "pipe"
        os.mkfifo(pipe)
        self.case("next")
        read = []
        reader = threading.Thread(target=lambda: read.append(pipe.read_text()), daemon=True)
        reader.start()
        tool = Tool({"arms": {"with": [RIGHT]}}, {"arms": {"with": [WRONG]}})
        with mock.patch.object(run_evals, "check_before_spending"):  # which opens it too
            self.main("--ablation", "none", "--runs", "1", "--json", str(pipe), tool=tool)
        reader.join(10)
        self.assertTrue(pipe.is_fifo())
        self.assertEqual([r["right"] for r in json.loads(read[0])], [True, False])

    def test_the_tool_works_below_the_folder_given(self):
        printed = run_evals.run_to_its_end(
            [sys.executable, "-c", "import os; print(os.environ['TMPDIR'], os.getcwd())"],
            Path("/"), self.root)
        self.assertEqual(printed, f"{self.root} /\n")

    def test_ctrl_c_waits_for_what_the_tool_writes(self):
        # In a process group of its own, as a terminal's foreground job is.
        tool = ("import signal, sys, time\n"
                "signal.signal(signal.SIGINT, lambda *_: (time.sleep(1), print('wrote it'), "
                "sys.exit()))\nprint('up', flush=True)\ntime.sleep(60)\n")
        script = ("import sys\nfrom pathlib import Path\nimport run_evals\n"
                  "print(run_evals.run_to_its_end([sys.executable, '-c', sys.argv[1]], "
                  "Path('.'), Path(sys.argv[2])))\n")
        with subprocess.Popen([sys.executable, "-c", script, tool, str(self.root)],
                              cwd=Path(__file__).parent, start_new_session=True, text=True,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE) as p:
            stop = threading.Timer(30, p.kill)
            stop.start()
            log = self.root / "claude.log"
            while not (log.is_file() and "up" in log.read_text()) and p.poll() is None:
                time.sleep(0.05)
            os.killpg(p.pid, signal.SIGINT)
            out, err = p.communicate()
            stop.cancel()
        self.assertIn("wrote it", out, err)


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3.14
# /// script
# requires-python = ">=3.14"
# ///
"""Measure how often work comes out right the first time, with aidd's plugins and without them.

Usage: python3.14 scripts/run_evals.py [--runs N] [--max-cost-usd USD] [--model MODEL] [--jobs N]
       [--ablation MODE] [--json FILE] [--keep DIR] [--remind] [--tmp DIR]
       [CASE ...]
       python3.14 scripts/run_evals.py --controls [CASE ...]

evals/<case>/ is a case of `claude plugin eval`: prompt.md, what a person asks, with the plugins the
case loads; setup.sh, which starts the run from workspace/. That command runs each case with the
plugins and without them, and has no grader that runs code, so this script runs it and then judges
each run by what evals/<case>/check/ holds, which no run sees:

- check.py, run as `check.py <workspace>`, printing "ok <name>" or "not ok <name>" per check;
- else hidden Go tests, *_test.go with each test named TestHidden*, copied beside the run's own
  code. Each runs in a process of its own, bounded by TEST_SECONDS, so that one crash or endless
  wait fails one test. The run's own tests and `go vet` are a check too, own-tests.

check/or-named.txt lists "<check> <word>": that check also holds where the run's last message names
<word>, as a defect a run reports and leaves alone is no miss. A run is right the first time when
every check holds. One an API error ended is left out, and said so.

--controls calls no model. It judges evals/<case>/controls/good/ and controls/bad/, each laid over
workspace/: the first holds every check, and the second fails those controls/bad.fails lists and no
other, so a check that cannot fail, or fails right work, is found before a run is paid for.

A run that loads no skill shows nothing of what the skills say. --remind tells both arms to load
each skill that fits before starting, so that the runs show what the skills add once they are read,
where runs without it show whether they are.

--keep leaves what each run wrote in DIR/<case>/<arm>-<n>/, with its transcript beside it, to read
before believing a miss: a check can be wrong where good work is written as no control was.

A model run costs money or plan usage, on the caller's credential: --max-cost-usd bounds each
case by a list-price estimate. Runs execute under the sandbox of `claude plugin eval`, which on
Linux needs bubblewrap and socat. It denies all of /tmp and of the home directory, so as root --tmp
must name a directory in neither. Judging a run executes the code it wrote, outside that sandbox and
as you: give the runs a task and plugins you trust, as you would before running a branch's tests.

Exit 0 when a run was judged, whatever its score, or each control is as its case says, 1 when a
control is not, 2 when nothing could be judged.
"""

import argparse
import collections
import concurrent.futures
import contextlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import traceback
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVALS = "evals"
TEST_SECONDS = 15
OWN_TESTS_SECONDS = 90
CHECK_SECONDS = 120
# What a run may do beyond reading, each shell command in the eval's sandbox.
TOOLS = ("Write", "Edit", "Bash")
HIDDEN_TEST = re.compile(r"^func (TestHidden\w*)\(", re.M)
CHECK_LINE = re.compile(r"^(ok|not ok) (\S.*)$")
# What a run's workspace holds that is no work of the run's.
NOT_WORK = shutil.ignore_patterns(".git", ".claude", ".eval-artifacts")
ARMS = ("with", "without")
REMINDER = ("Before you start, load each available skill whose description fits the task, "
            "and follow it.")


class CannotRun(Exception):
    """Nothing can be judged, which says nothing of any plugin."""


@dataclass
class Run:
    case: str
    arm: str
    checks: dict[str, bool] = field(default_factory=dict)
    skills: list[str] = field(default_factory=list)
    cost: float = 0.0
    error: str | None = None

    @property
    def right(self) -> bool:
        return bool(self.checks) and all(self.checks.values())


def case_names(root: Path, names: list[str]) -> list[str]:
    # A hidden folder is a copy reminded() made, which a killed run leaves behind.
    found = sorted(p.parent.name for p in (root / EVALS).glob("*/prompt.md")
                   if not p.parent.name.startswith("."))
    if unknown := set(names) - set(found):
        raise CannotRun(f"no case {', '.join(sorted(unknown))}; the cases are {', '.join(found)}")
    if not found:
        raise CannotRun(f"{EVALS}/ holds no case")
    return [n for n in found if not names or n in names]


def go_checks(work: Path, check: Path) -> dict[str, bool]:
    """Run the workspace's own tests, then each hidden one in a process of its own."""
    env = os.environ | {"GOPROXY": "off", "GOFLAGS": "", "GOTOOLCHAIN": "local"}

    def go(*command: str) -> bool:
        try:
            return subprocess.run(["go", *command], cwd=work, env=env, capture_output=True,
                                  timeout=CHECK_SECONDS).returncode == 0
        except subprocess.TimeoutExpired:
            return False

    checks = {"own-tests": go("vet", "./...") and
              go("test", "-count=1", f"-timeout={OWN_TESTS_SECONDS}s", "./...")}
    names = []
    for test in sorted(check.glob("*_test.go")):
        names += HIDDEN_TEST.findall(test.read_text())
        shutil.copy(test, work / test.name)
    built = go("test", "-c", "-o", "hidden.bin", ".")

    def passes(name: str) -> bool:
        try:
            return subprocess.run([work / "hidden.bin", "-test.run", f"^{name}$"], cwd=work,
                                  env=env, capture_output=True,
                                  timeout=TEST_SECONDS).returncode == 0
        except subprocess.TimeoutExpired:
            return False

    with concurrent.futures.ThreadPoolExecutor() as pool:
        return checks | dict(zip(names, pool.map(passes, names) if built else [False] * len(names)))


def judge(case: Path, trees: list[Path], message: str) -> dict[str, bool]:
    """Return each check of case and whether it holds of trees, laid over one another in a copy."""
    check = case / "check"
    with tempfile.TemporaryDirectory(prefix="judge-") as tmp:
        work = Path(tmp) / "work"
        for tree in trees:
            shutil.copytree(tree, work, symlinks=True, dirs_exist_ok=True, ignore=NOT_WORK)
        if (check / "check.py").is_file():
            done = subprocess.run([sys.executable, check / "check.py", work], capture_output=True,
                                  text=True, timeout=CHECK_SECONDS)
            if done.returncode:
                raise CannotRun(f"{case.name}: check.py failed: {done.stderr.strip()[-400:]}")
            checks = {m.group(2): m.group(1) == "ok"
                      for m in map(CHECK_LINE.match, done.stdout.splitlines()) if m}
        else:
            checks = go_checks(work, check)
    named = check / "or-named.txt"
    for line in named.read_text().split("\n") if named.is_file() else ():
        if line:
            name, word = line.split()
            checks[name] = checks[name] or bool(re.search(rf"\b{re.escape(word)}\b", message))
    if not checks:
        raise CannotRun(f"{case.name}: its check judged nothing")
    return checks


def controls(root: Path, names: list[str]) -> int:
    """Judge each case's good and bad control; return how many are not as the case says."""
    wrong = 0
    for name in names:
        case = root / EVALS / name
        good = judge(case, [case / "workspace", case / "controls/good"], "")
        bad = judge(case, [case / "workspace", case / "controls/bad"], "")
        # A solution's own tests are its own, so neither control is held to having right ones.
        failed = {k: sorted(n for n, ok in c.items() if not ok and n != "own-tests")
                  for k, c in (("good", good), ("bad", bad))}
        wanted = (case / "controls/bad.fails").read_text().split()
        for what, got, want in (("good", failed["good"], []), ("bad", failed["bad"], wanted)):
            if got != sorted(want):
                wrong += 1
                print(f"{name}: controls/{what} fails {got}, not {sorted(want)}")
        if not wanted:
            wrong += 1
            print(f"{name}: controls/bad.fails lists nothing, so no check is shown to fail")
        print(f"{name}: {len(good)} checks, {len(wanted)} shown to fail")
    return wrong


def transcript(path: Path) -> tuple[str, list[str]]:
    """Return a run's last message and the skills it loaded, in order."""
    message, skills = "", []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "result":
            message = event.get("result") or message
        if event.get("type") == "assistant":
            for block in event["message"].get("content", []):
                if block.get("type") == "tool_use" and block.get("name") == "Skill":
                    skills.append(block["input"].get("skill", "?"))
    return message, skills


@contextlib.contextmanager
def reminded(case: Path) -> Iterator[Path]:
    """Give a copy of case whose prompt.md adds REMINDER to the system prompt, which no option of
    `claude plugin eval` does. It lies beside case, as prompt.md names its plugins from there."""
    with tempfile.TemporaryDirectory(prefix=f".{case.name}-", dir=case.parent) as tmp:
        shutil.copytree(case, tmp, dirs_exist_ok=True)
        prompt = Path(tmp) / "prompt.md"
        fields = prompt.read_text().removeprefix("---\n")
        prompt.write_text(f"---\nappend_system_prompt: {json.dumps(REMINDER)}\n{fields}")
        yield Path(tmp)


def evaluate(root: Path, name: str, args: argparse.Namespace) -> list[Run]:
    """Run one case by `claude plugin eval` and judge what each run left."""
    case = root / EVALS / name
    with reminded(case) if args.remind else contextlib.nullcontext(case) as given:
        return run_case(root, case, given, args)


def run_case(root: Path, case: Path, given: Path, args: argparse.Namespace) -> list[Run]:
    """Run the case as given and judge what each run left by case's checks."""
    name = case.name
    with tempfile.TemporaryDirectory(prefix="evals-", dir=args.tmp) as tmp:
        out = Path(tmp) / "result.json"
        command = ["claude", "plugin", "eval", str(given / "prompt.md"), "--trust-plugin",
                   "--scaffold", "--keep-temp", "--no-publish",
                   "--output-dir", str(Path(tmp) / "report"),
                   "--ablation", args.ablation, "--runs", str(args.runs),
                   "--concurrency", str(args.jobs), "--max-cost-usd", str(args.max_cost_usd)]
        command += ["--model", args.model] if args.model else []
        command += ["--allow-tools", *TOOLS, "--json", str(out)]
        done = subprocess.run(command, cwd=root, env=os.environ | {"TMPDIR": tmp},
                              capture_output=True, text=True)
        if not out.is_file():
            raise CannotRun(f"{name}: claude plugin eval wrote no result: "
                            f"{done.stderr.strip()[-600:]}")
        runs = []
        for arm, results in json.loads(out.read_text())["cases"][0]["arms"].items():
            for n, result in enumerate(results, 1):
                run = Run(name, arm, cost=result.get("costUsd") or 0, error=result.get("error"))
                runs.append(run)
                trace = Path(result.get("tracePath") or "")
                work = trace.parent.parent / "home/cwd"
                ended = re.search(r"timed out|max.?turns", run.error or "", re.I)
                if not result.get("turns") or (run.error and not ended):
                    run.error = run.error or "took no turn"
                    continue
                message, run.skills = transcript(trace)
                if args.keep:
                    kept = args.keep / name / f"{arm}-{n}"
                    shutil.copytree(work, kept, symlinks=True, ignore=NOT_WORK)
                    shutil.copy(trace, kept.with_suffix(".jsonl"))
                try:
                    run.checks = judge(case, [work], message)
                except (CannotRun, OSError, subprocess.TimeoutExpired) as e:
                    run.error = str(e)  # The other runs are paid for: judge them all the same.
        return runs


def report(runs: list[Run]) -> str:
    """Return what the runs show: per case and arm, how many were right the first time and how many
    checks held, then each check a run failed and the skills loaded."""
    lines = [f"{'case':18} {'arm':8} {'right first time':17} {'checks held':12} {'cost':>7}"]
    for name in sorted({r.case for r in runs}):
        mine = [r for r in runs if r.case == name]
        for arm in ARMS:
            judged = [r for r in mine if r.arm == arm and r.checks]
            if not judged:
                continue
            held = sum(sum(r.checks.values()) for r in judged)
            total = sum(len(r.checks) for r in judged)
            right = f"{sum(r.right for r in judged)} of {len(judged)}"
            cost = f"${sum(r.cost for r in judged):.2f}"
            lines.append(f"{name:18} {arm:8} {right:17} {f'{held}/{total}':12} {cost:>7}")
        missed = collections.Counter(
            (r.arm, n) for r in mine for n, ok in r.checks.items() if not ok)
        for check in sorted({n for _, n in missed}):
            each = ", ".join(f"{missed[arm, check]} {arm}" for arm in ARMS if missed[arm, check])
            lines.append(f"  missed {check}: {each}")
        loaded = collections.Counter(s for r in mine if r.arm == "with" for s in set(r.skills))
        if any(r.arm == "with" for r in mine):
            shown = ", ".join(f"{s} ({n})" for s, n in loaded.most_common())
            lines.append(f"  skills loaded: {shown or 'none'}")
        lines += [f"  not judged, {r.arm}: {r.error[:160]}" for r in mine if not r.checks]
    return "\n".join(lines)


def parse(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--controls", action="store_true",
                        help="judge each case's controls and call no model")
    parser.add_argument("--runs", type=int, default=3, help="runs per case and arm (default: 3)")
    parser.add_argument("--max-cost-usd", type=float, default=10, help="per case (default: 10)")
    parser.add_argument("--model", help="the model under test (default: Claude Code's)")
    parser.add_argument("--jobs", type=int, default=3, help="runs of a case at once (default: 3)")
    parser.add_argument("--ablation", choices=("with-without", "none"), default="with-without",
                        help="none leaves out the runs without the plugins")
    parser.add_argument("--json", type=Path, help="also write each run's checks to this file")
    parser.add_argument("--remind", action="store_true",
                        help="tell both arms to load each skill that fits")
    parser.add_argument("--keep", type=Path, metavar="DIR", help="keep what each run wrote there")
    parser.add_argument("--tmp", help="where runs work (default: the system's temporary directory)")
    parser.add_argument("cases", nargs="*", metavar="CASE", help="only these (default: every case)")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse(argv)
    try:
        names = case_names(ROOT, args.cases)
        if args.controls:
            wrong = controls(ROOT, names)
            print(f"run_evals: {wrong} control(s) wrong" if wrong else
                  f"run_evals: the controls of {len(names)} case(s) are as they say")
            return 1 if wrong else 0
        with concurrent.futures.ThreadPoolExecutor(len(names)) as pool:
            runs = [r for rs in pool.map(lambda n: evaluate(ROOT, n, args), names) for r in rs]
    except (CannotRun, OSError, subprocess.TimeoutExpired) as e:
        print(f"run_evals: {e}", file=sys.stderr)
        return 2
    if args.json:
        found = [vars(r) | {"right": r.right} for r in runs]
        args.json.write_text(json.dumps(found, indent=2) + "\n")
    print(report(runs))
    return 0 if any(r.checks for r in runs) else 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:  # a crash is no verdict: exit 2, never a code that means one
        traceback.print_exc()
        sys.exit(2)

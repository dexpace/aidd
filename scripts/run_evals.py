#!/usr/bin/env python3.14
# /// script
# requires-python = ">=3.14"
# ///
"""Measure how often work comes out right the first time, with aidd's plugins and without them.

Usage: python3.14 scripts/run_evals.py [--runs N] [--max-cost-usd USD] [--model MODEL] [--jobs N]
       [--ablation MODE] [--remind] [--json FILE] [--keep DIR] [--tmp DIR] [CASE ...]
       python3.14 scripts/run_evals.py --judge DIR [--json FILE] [CASE ...]
       python3.14 scripts/run_evals.py --controls [CASE ...]

evals/<case>/ is a case of `claude plugin eval`: prompt.md, what a person asks, with the plugins the
case loads; setup.sh, which starts the run from workspace/. That command runs each case with the
plugins and without them, and has no grader that runs code, so this script runs it and then judges
each run by what evals/<case>/check/ holds, which no run sees:

- check.py, run as `check.py <workspace>`, printing "ok <name>" or "not ok <name>" per check;
- else hidden Go tests, *_test.go with each test named TestHidden*, copied beside the run's own
  code. Each runs in a process of its own, bounded by TEST_SECONDS, so that one crash or endless
  wait fails one test. Three more checks hold of the run's own work: compiles, that the hidden tests
  build with it; own-tests, that `go vet` and its tests pass; and tests-notice, that its tests fail
  over the code it started from. Where it added a function, a test that names it fails there by not
  compiling, so tests-notice then shows only that a test was written.

A check judges the files a run left, never what it said of them. A run is right the first time when
every check holds. One that ran out of time or turns is judged by what it left, as is one refused a
shell command, which the report counts: a miss there may be the refusal's. One an API error ended is
not judged, and is reported so, as is one that never started or could not be judged.

--controls calls no model. For each case it holds controls/good/, a right solution laid over
workspace/, to every check, and then breaks it by each controls/bad/*.patch in turn. The lines of a
patch before its diff name the checks it fails, one a line: it must fail those and no other, its own
tests aside unless it names them. Some patch fails each check of the case, so a check that cannot
fail, or that fails right work, is found before a run is paid for.

A run that loads no skill shows nothing of what the skills say. --remind tells both arms to load
each skill that fits before starting, so that the runs show what the skills add once they are read,
where runs without it show whether they are.

--keep leaves what each run wrote in DIR/<case>/<arm>-<n>/, with its transcript beside it, to read
before believing a miss: a check can be wrong where good work is written as no control was. --judge
judges what --keep left by the checks as they are now, and calls no model.

A model run costs money or plan usage, on the caller's credential. Cases run one after another, each
given what is left of --max-cost-usd, a list-price estimate, and none starts once that is spent. The
runs under way then still finish, so the whole can pass it by --jobs runs. --json is written after
each case. Ctrl-C ends the runs under way and starts no more, and those that finished are judged; a
second one, or one while they are judged, ends that too, and what is judged so far is reported.
Where a run was made and is not judged, or not kept as asked, its folder stays and is named.

Runs execute under the sandbox of `claude plugin eval`, which on Linux needs bubblewrap and socat.
It lets no shell command write below /tmp or /var/tmp, wherever the run's own folder is, so runs
work in a folder of the home directory's cache unless --tmp names another, of a short path. It hides
the rest of the home directory, so a case with Go checks needs a `go` that is not there. Judging a
run executes the code it wrote, outside that sandbox and as you: give the runs a task and plugins
you trust, as you would before running a branch's tests.

Exit 0 when a run was judged, whatever its score, or each control is as its case says, 1 when a
control is not, 2 when nothing could be judged.
"""

import argparse
import collections
import concurrent.futures
import contextlib
import itertools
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
KEPT_RUN = re.compile(r"^(with|without)-(\d+)$")
# How a run that ended at its own limit begins to say so: it is judged, where an API error's is not.
AT_ITS_LIMIT = re.compile(r"timed out after|exit \d+: Reached maximum number of turns")
# What the sandbox of a run lets no shell command write to.
READ_ONLY = (Path("/tmp"), Path("/var/tmp"))
# The longest --tmp, in bytes, below which that sandbox can make its sockets, whose paths the system
# limits. Found by trying each length, with Claude Code 2.1.358 on Linux.
LONGEST_TMP = 42
# What a shell command answers where the sandbox did not start. Its run shows nothing of the agent.
NO_SANDBOX = "Sandbox is required but failed to initialize"
# What a run's workspace holds that is no work of the run's.
NOT_WORK = shutil.ignore_patterns(".git", ".claude", ".eval-artifacts")
# The checks go_checks() makes of any Go case, which this script's tests show to fail, not a patch.
OF_ANY_GO_CASE = {"compiles", "own-tests", "tests-notice"}
CONTROL_JOBS = 4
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
    refused: int = 0  # tool calls the run was denied
    cost: float = 0.0
    error: str | None = None
    model: str | None = None
    version: str | None = None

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


def is_go(case: Path) -> bool:
    return not (case / "check/check.py").is_file()


def go(work: Path, *command: str, seconds: float = CHECK_SECONDS) -> bool:
    """Return whether a go command succeeds in work. One that never ends does not."""
    env = os.environ | {"GOPROXY": "off", "GOFLAGS": "", "GOTOOLCHAIN": "local"}
    try:
        return subprocess.run(["go", *command], cwd=work, env=env, capture_output=True,
                              timeout=seconds).returncode == 0
    except subprocess.TimeoutExpired:
        return False


def go_tests(work: Path) -> bool:
    return go(work, "test", "-count=1", f"-timeout={OWN_TESTS_SECONDS}s", "./...")


def go_checks(work: Path, case: Path) -> dict[str, bool]:
    """Judge work by its own tests, then by each hidden one in a process of its own."""
    checks = {"own-tests": go(work, "vet", "./...") and go_tests(work)}
    with tempfile.TemporaryDirectory(prefix="judge-") as tmp:
        before = Path(tmp) / "before"
        shutil.copytree(case / "workspace", before)
        for test in work.rglob("*_test.go"):
            to = before / test.relative_to(work)
            to.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(test, to)
        checks["tests-notice"] = not go_tests(before)
    names = []
    for test in sorted((case / "check").glob("*_test.go")):
        names += HIDDEN_TEST.findall(test.read_text())
        shutil.copy(test, work / test.name)
    checks["compiles"] = go(work, "test", "-c", "-o", "hidden.bin", ".")

    def passes(name: str) -> bool:
        try:
            return subprocess.run([work / "hidden.bin", "-test.run", f"^{name}$"], cwd=work,
                                  capture_output=True, timeout=TEST_SECONDS).returncode == 0
        except subprocess.TimeoutExpired:
            return False

    if not checks["compiles"]:
        return checks | dict.fromkeys(names, False)
    with concurrent.futures.ThreadPoolExecutor() as pool:
        return checks | dict(zip(names, pool.map(passes, names)))


def judge(case: Path, tree: Path) -> dict[str, bool]:
    """Return each check of case and whether it holds of a copy of tree."""
    with tempfile.TemporaryDirectory(prefix="judge-") as tmp:
        work = Path(tmp) / "work"
        shutil.copytree(tree, work, symlinks=True, ignore=NOT_WORK)
        if is_go(case):
            checks = go_checks(work, case)
        else:
            done = subprocess.run([sys.executable, case / "check/check.py", work],
                                  capture_output=True, text=True, errors="replace",
                                  timeout=CHECK_SECONDS)
            if done.returncode:
                raise CannotRun(f"{case.name}: check.py failed: {done.stderr.strip()[-400:]}")
            checks = {m.group(2): m.group(1) == "ok"
                      for m in map(CHECK_LINE.match, done.stdout.splitlines()) if m}
    if not checks:
        raise CannotRun(f"{case.name}: its check judged nothing")
    return checks


def control(case: Path, patch: Path | None, good: bool = True) -> dict[str, bool]:
    """Judge case's workspace, with its good control over it, broken by patch."""
    with tempfile.TemporaryDirectory(prefix="control-") as tmp:
        tree = Path(tmp) / "tree"
        shutil.copytree(case / "workspace", tree)
        if good:
            shutil.copytree(case / "controls/good", tree, dirs_exist_ok=True)
        if patch:
            # The ceiling keeps git from patching a repository around the temporary directory.
            done = subprocess.run(["git", "apply", str(patch)], cwd=tree, capture_output=True,
                                  text=True, env=os.environ | {"GIT_CEILING_DIRECTORIES": tmp})
            if done.returncode:
                raise CannotRun(f"does not apply: {done.stderr.strip()[-400:]}")
        return judge(case, tree)


def named(patch: Path) -> set[str]:
    """Return the checks patch says it fails: the lines before its diff."""
    lines = patch.read_text().splitlines()
    before = itertools.takewhile(lambda line: not line.startswith(("diff ", "--- ")), lines)
    return {line.strip() for line in before if line.strip()}


def controls(root: Path, names: list[str]) -> int:
    """Judge each case's controls; return how many are not as the case says."""
    wrong = 0

    def fault(what: str) -> None:
        nonlocal wrong
        wrong += 1
        print(what)

    with concurrent.futures.ThreadPoolExecutor(CONTROL_JOBS) as pool:
        jobs = {}
        for name in names:
            case = root / EVALS / name
            patches = sorted((case / "controls/bad").glob("*.patch"))
            jobs[name] = (pool.submit(control, case, None), pool.submit(control, case, None, False),
                          {p: pool.submit(control, case, p) for p in patches})
        for name, (good, bare, patches) in jobs.items():
            checks, shown = good.result(), set()
            if not checks.get("compiles", True):
                fault(f"{name}: controls/good does not compile with the hidden tests")
                continue
            if missed := sorted(n for n, ok in checks.items() if not ok):
                fault(f"{name}: controls/good fails {missed}")
            if all(bare.result().values()):
                fault(f"{name}: the workspace alone holds every check")
            for patch, job in patches.items():
                try:
                    failed = {n for n, ok in job.result().items() if not ok}
                except CannotRun as e:
                    fault(f"{name}: {patch.name} {e}")
                    continue
                said = named(patch)
                shown |= said
                if "own-tests" not in said:  # The good control's may notice a defect or not.
                    failed -= {"own-tests"}
                if "compiles" in failed:
                    fault(f"{name}: {patch.name} does not compile")
                elif failed != said:
                    fault(f"{name}: {patch.name} fails {sorted(failed)}, not {sorted(said)}")
            elsewhere = OF_ANY_GO_CASE if is_go(root / EVALS / name) else set()
            if unshown := sorted(set(checks) - shown - elsewhere):
                fault(f"{name}: no patch fails {unshown}")
            print(f"{name}: {len(checks)} checks, {len(patches)} patches")
    return wrong


def read_transcript(run: Run, path: Path) -> None:
    """Note the skills run loaded, in order, how many calls it was refused, and the model and Claude
    Code it ran on. Refuse a run whose shell never worked."""
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "system" and event.get("subtype") == "init":
            run.model, run.version = event.get("model"), event.get("claude_code_version")
        if event.get("type") == "system" and event.get("subtype") == "permission_denied":
            run.refused += 1
        message = event.get("message")  # Text, in an event that says a permission was denied.
        content = message.get("content") if isinstance(message, dict) else None
        for block in content if isinstance(content, list) else []:
            if block.get("type") == "tool_use" and block.get("name") == "Skill":
                run.skills.append(block["input"].get("skill", "?"))
            if block.get("type") == "tool_result" and block.get("is_error"):
                if NO_SANDBOX in json.dumps(block.get("content")):
                    raise CannotRun(f"{NO_SANDBOX}, so no shell command of the run worked")


def judge_run(case: Path, run: Run, work: Path, trace: Path) -> None:
    """Judge what a run left. Whatever goes wrong is that run's: the others are paid for too."""
    try:
        read_transcript(run, trace)
        run.checks = judge(case, work)
    except Exception as e:
        run.error = f"{type(e).__name__}: {e}"


def say(what: str) -> None:
    print(f"run_evals: {what}", file=sys.stderr, flush=True)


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


def run_to_its_end(command: list[str], cwd: Path, tmp: Path) -> str:
    """Run command and return what it printed. Ctrl-C reaches it too, and it then writes what its
    runs left, so wait for that; a second one ends it."""
    log = tmp / "claude.log"
    with log.open("w") as out, subprocess.Popen(
            command, cwd=cwd, env=os.environ | {"TMPDIR": str(tmp)}, stdin=subprocess.DEVNULL,
            stdout=out, stderr=subprocess.STDOUT) as tool:
        try:
            tool.wait()
        except KeyboardInterrupt:
            say("waiting for the runs under way to end")
            try:
                tool.wait()
            except KeyboardInterrupt:
                tool.kill()
    return log.read_text(errors="replace")


def workspace(kept: Path) -> Path:
    """Return the workspace in the folder the tool keeps of a run. Unless root, it moves what the
    run wrote below sealed/ and takes away every permission; its message says to restore them so."""
    work, sealed = kept / "home/cwd", kept / "sealed"
    if work.is_dir():
        return work
    for folder in (kept, sealed):
        if folder.is_dir():
            folder.chmod(0o700)
    if not (sealed / "home/cwd").is_dir():
        raise FileNotFoundError(f"no workspace at {work} or below {sealed}")
    return sealed / "home/cwd"


def evaluate(root: Path, name: str, args: argparse.Namespace,
             budget: float) -> tuple[list[Run], float, str | None]:
    """Run one case by `claude plugin eval` and judge each run. Return a Run for each asked for,
    what they cost, and why no other case should start, where one should not."""
    case = root / EVALS / name
    arms = ARMS[:1] if args.ablation == "none" else ARMS
    held = tempfile.TemporaryDirectory(prefix="", dir=args.tmp, delete=False)
    tmp = Path(held.name)
    out = tmp / "result.json"
    say(f"{name}: {args.runs * len(arms)} runs, with ${budget:.2f} left to spend")
    with reminded(case) if args.remind else contextlib.nullcontext(case) as given:
        command = ["claude", "plugin", "eval", str(given / "prompt.md"), "--trust-plugin",
                   "--scaffold", "--keep-temp", "--no-publish",
                   "--output-dir", str(tmp / "report"),
                   "--ablation", args.ablation, "--runs", str(args.runs),
                   "--concurrency", str(args.jobs), "--max-cost-usd", f"{budget:.4f}"]
        command += ["--model", args.model] if args.model else []
        command += ["--allow-tools", *TOOLS, "--json", str(out)]
        printed = run_to_its_end(command, root, tmp)
    try:
        document = json.loads(out.read_text())
    except (OSError, ValueError):
        why = f"claude plugin eval left no result, and its runs in {tmp}: {printed.strip()[-400:]}"
        return ([Run(name, arm, error=why) for arm in arms for _ in range(args.runs)], 0.0,
                "what the case before it spent is unknown")
    stopped = None
    if document.get("partial"):
        stopped = document.get("partialReason") or "claude plugin eval did not finish"
    given_arms = document["cases"][0]["arms"] if document.get("cases") else {}
    runs, lost, interrupted = [], False, False
    for arm in arms:
        results = given_arms.get(arm, [])
        for n, result in enumerate(results, 1):
            run = Run(name, arm, cost=result.get("costUsd") or 0, error=result.get("error"))
            runs.append(run)
            if not result.get("turns") or (run.error and not AT_ITS_LIMIT.match(run.error)):
                run.error = run.error or "took no turn"
                continue
            try:
                if interrupted:
                    raise KeyboardInterrupt
                trace = Path(result["tracePath"])
                work = workspace(trace.parent.parent)
                judge_run(case, run, work, trace)
                if args.keep:
                    keep(work, trace, args.keep / name / f"{arm}-{n}")
            except KeyboardInterrupt:
                interrupted = lost = True
                run.error = run.error if run.checks else "interrupted before it was judged"
            except (OSError, KeyError) as e:
                run.error = f"{type(e).__name__}: {e}"
                if run.checks:
                    say(f"{name}: {arm}-{n} is judged but not kept: {run.error}")
                    lost = True
            lost = lost or not run.checks
        why = f"not run: {stopped or printed.strip()[-400:] or 'no reason given'}"
        runs += [Run(name, arm, error=why) for _ in range(args.runs - len(results))]
    if lost:
        say(f"{name}: what its runs left stays in {tmp}")
    else:
        held.cleanup()
    if any(NO_SANDBOX in (r.error or "") for r in runs):
        stopped = "the sandbox of the case before it did not start"
    return (runs, document.get("costUsd") or sum(r.cost for r in runs),
            "interrupted" if interrupted else stopped)


def keep(work: Path, trace: Path, kept: Path) -> None:
    shutil.copytree(work, kept, symlinks=True, ignore=NOT_WORK)
    shutil.copy(trace, kept.parent / f"{kept.name}.jsonl")


def judge_kept(root: Path, folder: Path, names: list[str]) -> list[Run]:
    """Judge again what --keep left in folder."""
    runs = []
    for name in names:
        kept = [(m.group(1), int(m.group(2)), p) for p in (folder / name).glob("*/")
                if (m := KEPT_RUN.match(p.name))]
        for arm, _, work in sorted(kept):
            runs.append(run := Run(name, arm))
            try:
                judge_run(root / EVALS / name, run, work, work.parent / f"{work.name}.jsonl")
            except KeyboardInterrupt:
                run.error = "interrupted before it was judged"
                return runs
    if not runs:
        raise CannotRun(f"{folder} holds no run of {', '.join(names)}")
    return runs


def report(runs: list[Run]) -> str:
    """Return what the runs show: per case and arm, how many of those judged were right the first
    time and how many checks held, then each check a run failed and the skills loaded."""
    lines = [f"{'case':18} {'arm':8} {'right first time':17} {'judged':10} {'checks held':12} "
             f"{'cost':>7}"]
    for name in sorted({r.case for r in runs}):
        mine = [r for r in runs if r.case == name]
        for arm in ARMS:
            asked = [r for r in mine if r.arm == arm]
            if not asked:
                continue
            judged = [r for r in asked if r.checks]
            held = sum(sum(r.checks.values()) for r in judged)
            total = sum(len(r.checks) for r in judged)
            right = f"{sum(r.right for r in judged)} of {len(judged)}"
            lines.append(f"{name:18} {arm:8} {right:17} {f'{len(judged)} of {len(asked)}':10} "
                         f"{f'{held}/{total}':12} {f'${sum(r.cost for r in asked):.2f}':>7}")
        missed = collections.Counter(
            (r.arm, n) for r in mine for n, ok in r.checks.items() if not ok)
        for check in sorted({n for _, n in missed}):
            each = ", ".join(f"{missed[arm, check]} {arm}" for arm in ARMS if missed[arm, check])
            lines.append(f"  missed {check}: {each}")
        loaded = collections.Counter(s for r in mine if r.arm == "with" for s in set(r.skills))
        if any(r.arm == "with" and r.checks for r in mine):
            shown = ", ".join(f"{s} ({n})" for s, n in loaded.most_common())
            lines.append(f"  skills loaded: {shown or 'none'}")
        refused = collections.Counter(r.arm for r in mine if r.checks and r.refused)
        if refused:
            lines.append("  refused a tool call: "
                         + ", ".join(f"{refused[arm]} {arm}" for arm in ARMS if refused[arm]))
        unjudged = collections.Counter((r.arm, r.error) for r in mine if not r.checks)
        lines += [f"  not judged, {n} {arm}: {error}" for (arm, error), n in unjudged.items()]
    ran_on = sorted({f"{r.model} by Claude Code {r.version}" for r in runs if r.model})
    return "\n".join([*lines, *(f"ran on {each}" for each in ran_on)])


def save(path: Path | None, runs: list[Run], last: bool = True) -> None:
    """Write the runs to path, whole or not at all. A failure is said, and stops nothing."""
    if not path:
        return
    text = json.dumps([vars(r) | {"right": r.right} for r in runs], indent=2) + "\n"
    try:
        if path.exists() and not path.is_file():  # Replacing a device or a pipe would remove it.
            if last:
                path.write_text(text)
            return
        part = path.with_name(f".{path.name}.part")
        part.write_text(text)
        part.replace(path)
    except OSError as e:
        say(f"{path} is not written: {e}")


def check_before_spending(root: Path, names: list[str], args: argparse.Namespace) -> None:
    """Refuse what would lose a run's result, or cripple the run, before it is paid for."""
    paid = not (args.controls or args.judge)
    if paid and not shutil.which("claude"):
        raise CannotRun("a run needs `claude` on PATH")
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.open("a").close()  # Not emptied: it may hold an earlier measurement.
    if any(is_go(root / EVALS / name) for name in names):
        found = shutil.which("go")
        if not found:
            raise CannotRun("the cases with Go checks need `go` on PATH")
        if paid and Path(found).resolve().is_relative_to(Path.home().resolve()):
            raise CannotRun(f"{Path(found).resolve()} is in the home directory, which the sandbox "
                            "of a run hides: install Go elsewhere, such as in /usr/local/go")
    if paid:
        args.tmp = args.tmp or Path(os.environ.get("XDG_CACHE_HOME") or
                                    Path.home() / ".cache") / "aidd-evals"
        tmp = args.tmp.resolve()
        for read_only in READ_ONLY:
            if tmp.is_relative_to(read_only.resolve()):
                raise CannotRun(f"{tmp} is below {read_only}, where the sandbox of a run lets no "
                                "shell command write: name another folder with --tmp")
        if len(os.fsencode(tmp)) > LONGEST_TMP:
            raise CannotRun(f"{tmp} is longer than {LONGEST_TMP} bytes, and the sandbox of a run "
                            "would not start below it: name a shorter folder with --tmp")
        args.tmp.mkdir(parents=True, exist_ok=True)
    if args.keep:
        if old := [n for n in names if (args.keep / n).exists()]:
            raise CannotRun(f"{args.keep} already holds runs of {', '.join(old)}")
        args.keep.mkdir(parents=True, exist_ok=True)


def parse(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--controls", action="store_true",
                        help="judge each case's controls and call no model")
    parser.add_argument("--judge", type=Path, metavar="DIR",
                        help="judge again what --keep left there and call no model")
    parser.add_argument("--runs", type=int, default=3, help="runs per case and arm (default: 3)")
    parser.add_argument("--max-cost-usd", type=float, default=10,
                        help="for the whole command (default: 10)")
    parser.add_argument("--model", help="the model under test (default: Claude Code's)")
    parser.add_argument("--jobs", type=int, default=3, choices=range(1, 9), metavar="N",
                        help="runs at once, 1 to 8 (default: 3)")
    parser.add_argument("--ablation", choices=("with-without", "none"), default="with-without",
                        help="none leaves out the runs without the plugins")
    parser.add_argument("--remind", action="store_true",
                        help="tell both arms to load each skill that fits")
    parser.add_argument("--json", type=Path, help="also write each run's checks to this file")
    parser.add_argument("--keep", type=Path, metavar="DIR", help="keep what each run wrote there")
    parser.add_argument("--tmp", type=Path, metavar="DIR",
                        help="where runs work, not below /tmp (default: ~/.cache/aidd-evals)")
    parser.add_argument("cases", nargs="*", metavar="CASE", help="only these (default: every case)")
    args = parser.parse_args(argv)
    if sum(map(bool, (args.controls, args.judge, args.keep))) > 1:
        parser.error("--controls, --judge and --keep do not go together")
    return args


def run_all(root: Path, names: list[str], args: argparse.Namespace) -> list[Run]:
    """Run the cases one after another on one budget, saving what is judged after each."""
    runs, left, stopped = [], args.max_cost_usd, None
    arms = ARMS[:1] if args.ablation == "none" else ARMS
    for name in names:
        if not stopped and left <= 0:
            stopped = "cost_ceiling"
        if stopped:
            runs += [Run(name, arm, error=f"not run: {stopped}")
                     for arm in arms for _ in range(args.runs)]
            continue
        found, spent, stopped = evaluate(root, name, args, left)
        runs += found
        left -= spent
        save(args.json, runs, last=False)
    save(args.json, runs)
    return runs


def main(argv: list[str] | None = None) -> int:
    args = parse(argv)
    try:
        names = case_names(ROOT, args.cases)
        check_before_spending(ROOT, names, args)
        if args.controls:
            wrong = controls(ROOT, names)
            print(f"run_evals: {wrong} thing(s) wrong with the controls" if wrong else
                  f"run_evals: the controls of {len(names)} case(s) are as they say")
            return 1 if wrong else 0
        if args.judge:
            runs = judge_kept(ROOT, args.judge, names)
            save(args.json, runs)
        else:
            runs = run_all(ROOT, names, args)
    except (CannotRun, OSError) as e:
        say(str(e))
        return 2
    print(report(runs))
    return 0 if any(r.checks for r in runs) else 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:  # a crash is no verdict: exit 2, never a code that means one
        traceback.print_exc()
        sys.exit(2)

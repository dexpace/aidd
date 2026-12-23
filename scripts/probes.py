#!/usr/bin/env python3.14
# /// script
# requires-python = ">=3.14"
# ///
"""Run the Probe of each rule that has fixtures on them, and check that it prints what each one
expects.

Usage: python3.14 scripts/probes.py [--root DIR] [KEY ...]

tests/probes/<key>/ holds the fixtures of the rule whose key is <key>. Each directory <case>/ in
it is a tree, and <case>.expected beside it the lines the rule's Probe prints on that tree, in any
order: by convention pass/ is a tree it lists nothing on, pass.expected empty, and fail/ one
holding each case it must list. At least one case expects a line, as a Probe that never prints one
passes every other. Every entry of tests/probes/<key>/ is a case or its .expected, and has the
other. With KEYs, only those rules' fixtures run.

The Probe is read from the reference that holds the rule, the one
<plugin folder>/skills/<skill>/references/*.md whose rule has `<key>` under its "## " heading, so
a fixture tests the command as written: the first code span of the rule's "- **Probe.**" bullet.
Each tree is copied into a fresh git repository and committed, and the command run from its root
by bash -c with LC_ALL=C, stdin empty and, of the caller's environment, KEPT alone: no GIT_DIR a
hook runs with, BASH_ENV or exported function. Git reads no system or user configuration, excludes
or attributes file, and no template. What a Probe prints then rests on its tree and on the tools
PATH finds. A Probe whose first code span is no whole command, or holds a placeholder such as
<base>, cannot take fixtures.

A case fails on each line the Probe prints that its .expected does not hold, on each line its
.expected holds that the Probe does not print, and on anything the Probe writes to stderr: a
command git or the shell refuses prints nothing to stdout, as the Probe does on a tree with nothing
to list.

Prints each failing case, the reference and line of its Probe, the command, and the lines missing,
unexpected and written to stderr, then a summary line. Exit 0 when every case matches, 1 when one
does not, 2 when it cannot run: no fixture, an entry of tests/probes laid out otherwise, a key no
reference or more than one holds, a rule with no Probe code span, a Probe running past TIMEOUT
seconds, or git or bash missing.
"""

import argparse
import collections
import os
import shutil
import subprocess
import sys
import tempfile
import traceback
from dataclasses import dataclass
from pathlib import Path

import skills_lint

FIXTURES = "tests/probes"
EXPECTED = ".expected"
PROBE_BULLET = "Probe"
TIMEOUT = 60  # seconds for one command, which on a fixture takes well under one
# Configuration every git command in a case reads, the Probe's included: an identity to commit
# the tree with, the branch name a Probe may expect, and no excludes or attributes file, which git
# reads from the machine whatever GIT_CONFIG_GLOBAL says, and which could keep a fixture's file
# out of the repository or change what git grep prints.
GIT_CONFIG = {
    "user.name": "probes",
    "user.email": "probes@example.invalid",
    "init.defaultBranch": "main",
    "core.excludesFile": os.devnull,
    "core.attributesFile": os.devnull,
}
# All a case reads of the caller's environment. Bash and git act on many more unasked: BASH_ENV,
# CDPATH, SHELLOPTS, an exported function named grep, GIT_DIR.
KEPT = ("PATH", "HOME", "TMPDIR")


class CannotRun(Exception):
    """A fixture or rule that cannot run, which says nothing of any Probe."""


@dataclass
class Probe:
    key: str
    command: str
    reference: str  # the reference's path from the root
    line: int  # the Probe bullet's, from 1


@dataclass
class Case:
    probe: Probe
    tree: Path
    expected: Path
    name: str  # tests/probes/<key>/<case>


def lines(text: str) -> list[str]:
    """Return text's lines, split at each newline alone; a final newline ends a line."""
    parts = text.split("\n")
    return parts[:-1] if parts[-1] == "" else parts


def code_span(text: str) -> str | None:
    """Return the content of text's first code span as CommonMark reads it: one space dropped from
    each end when both ends hold one and it is not all spaces. A line ending in the span is
    already a space, as skills_lint.rule_bullets joins a bullet's lines."""
    if not (m := skills_lint.SPAN.search(text)):
        return None
    content = m.group(2)
    if content.startswith(" ") and content.endswith(" ") and content.strip(" "):
        content = content[1:-1]
    return content


def rules(root: Path) -> dict[str, list[tuple[str, int, list[str]]]]:
    """Return, for each rule key, where each rule holding it is: its reference's path from root,
    its heading's line and its lines, from every <plugin folder>/skills/*/references/*.md."""
    found: dict[str, list[tuple[str, int, list[str]]]] = collections.defaultdict(list)
    for folder in skills_lint.plugin_folders(root):
        for ref in sorted((root / folder).glob("skills/*/references/*.md")):
            rel = ref.relative_to(root).as_posix()
            for start, block in skills_lint.rule_blocks(skills_lint.read(ref).split("\n")):
                if len(block) > 1 and (m := skills_lint.RULE_KEY.match(block[1])):
                    found[m.group(1)].append((rel, start, block))
    return found


def probe(key: str, holders: list[tuple[str, int, list[str]]]) -> Probe:
    """Return the Probe of the one rule holding key."""
    if not holders:
        raise CannotRun(f"no reference holds a rule {key}")
    if len(holders) > 1:
        where = ", ".join(f"{rel}:{start}" for rel, start, _ in holders)
        raise CannotRun(f"rule {key} is held by more than one reference: {where}")
    rel, start, block = holders[0]
    bullets, _ = skills_lint.rule_bullets(block)
    text = next((t for name, t in bullets if name == PROBE_BULLET), None)
    if text is None:
        raise CannotRun(f"{rel}:{start}: rule {key} has no Probe")
    offset = next(i for i, line in enumerate(block)
                  if (m := skills_lint.BULLET.match(line)) and m.group(1) == PROBE_BULLET)
    command = code_span(text)
    if command is None:
        raise CannotRun(f"{rel}:{start + offset}: rule {key}'s Probe holds no code span")
    return Probe(key, command, rel, start + offset)


def layout(d: Path) -> tuple[list[str], list[str]]:
    """Return the name of each case in a rule's fixture directory d, and each entry of d that is
    not a case's tree beside its .expected, nor the .expected beside it."""
    entries = sorted(d.iterdir())
    trees = {e.name for e in entries if e.is_dir()}
    outputs = {e.name.removesuffix(EXPECTED) for e in entries
               if not e.is_dir() and e.name.endswith(EXPECTED)}
    problems = []
    for e in entries:
        rel, stem = f"{FIXTURES}/{d.name}/{e.name}", e.name.removesuffix(EXPECTED)
        if e.is_dir() and e.name not in outputs:
            problems.append(f"{rel}: has no {e.name}{EXPECTED} beside it")
        elif not e.is_dir() and stem == e.name:
            problems.append(f"{rel}: is neither a case's tree nor its {EXPECTED}")
        elif not e.is_dir() and stem not in trees:
            problems.append(f"{rel}: has no tree {stem}/ beside it")
    if not trees:
        problems.append(f"{FIXTURES}/{d.name}: holds no case")
    elif not any((d / f"{n}{EXPECTED}").stat().st_size for n in trees & outputs):
        problems.append(f"{FIXTURES}/{d.name}: no case expects a line, so a Probe that never "
                        "prints one passes")
    return sorted(trees & outputs), problems


def cases(root: Path, keys: list[str]) -> tuple[list[Case], list[str]]:
    """Return each case of the rules keys names, or of every rule with fixtures when it names
    none, and each problem that keeps a case from running."""
    base = root / FIXTURES
    if not base.is_dir():
        raise CannotRun(f"{FIXTURES} is missing, so there is no fixture to run")
    entries = sorted(base.iterdir())
    dirs = {e.name: e for e in entries if e.is_dir()}
    problems = [f"{FIXTURES}/{e.name}: is no rule's fixture directory" for e in entries
                if not e.is_dir()]
    problems += [f"{FIXTURES}/{k}: is missing, so rule {k} has no fixture"
                 for k in sorted(set(keys) - dirs.keys())]
    chosen = [dirs[k] for k in sorted(set(keys) & dirs.keys())] if keys else list(dirs.values())
    if not chosen and not problems:
        raise CannotRun(f"{FIXTURES} holds no fixture")
    held = rules(root)
    found = []
    for d in chosen:
        names, wrong = layout(d)
        problems += wrong
        try:
            p = probe(d.name, held.get(d.name, []))
        except CannotRun as e:
            problems.append(f"{FIXTURES}/{d.name}: {e}")
            continue
        found += [Case(p, d / n, d / f"{n}{EXPECTED}", f"{FIXTURES}/{d.name}/{n}")
                  for n in names]
    return found, problems


def environment() -> dict[str, str]:
    """Return the environment a case's git and bash run in: the caller's KEPT variables, LC_ALL=C
    and git held to GIT_CONFIG."""
    env = {k: os.environ[k] for k in KEPT if k in os.environ}
    env |= {"LC_ALL": "C", "GIT_CONFIG_NOSYSTEM": "1", "GIT_ATTR_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_COUNT": str(len(GIT_CONFIG))}
    for i, (key, value) in enumerate(GIT_CONFIG.items()):
        env |= {f"GIT_CONFIG_KEY_{i}": key, f"GIT_CONFIG_VALUE_{i}": value}
    return env


def call(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    """Run args in repo, in environment(), with stdin empty, and return what it printed."""
    return subprocess.run(args, cwd=repo, env=environment(), stdin=subprocess.DEVNULL,
                          capture_output=True, encoding="utf-8", errors="replace", check=check,
                          timeout=TIMEOUT)


def run(case: Case) -> subprocess.CompletedProcess[str]:
    """Copy case's tree into a fresh git repository, commit it, and run its Probe there."""
    with tempfile.TemporaryDirectory(prefix="probe-") as tmp:
        repo = Path(tmp) / "repo"
        shutil.copytree(case.tree, repo, symlinks=True)
        try:
            call(repo, "git", "init", "-q", "--template=")
            call(repo, "git", "add", "--all")
            call(repo, "git", "commit", "-q", "--allow-empty", "-m", "fixture")
        except subprocess.CalledProcessError as e:
            raise CannotRun(f"{case.name}: {' '.join(e.cmd)} failed: {e.stderr.strip()}") from e
        try:
            return call(repo, "bash", "-c", case.probe.command, check=False)
        except subprocess.TimeoutExpired as e:
            p = case.probe
            raise CannotRun(f"{case.name}: the Probe of {p.reference}:{p.line} ran past "
                            f"{TIMEOUT} seconds: {p.command}") from e


def verdict(case: Case, result: subprocess.CompletedProcess[str]) -> list[str]:
    """Return what makes case fail, one line each, or nothing when its Probe printed what it
    expects."""
    printed = collections.Counter(lines(result.stdout))
    wanted = collections.Counter(lines(case.expected.read_text(encoding="utf-8")))
    found = [f"  missing: {line}" for line in sorted((wanted - printed).elements())]
    found += [f"  unexpected: {line}" for line in sorted((printed - wanted).elements())]
    found += [f"  stderr: {line}" for line in lines(result.stderr)]
    if not found:
        return []
    p = case.probe
    return [f"{case.name}: the Probe of {p.reference}:{p.line} printed otherwise than "
            f"{case.name}{EXPECTED}", f"  probe: {p.command}", *found]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].replace("\n", " "))
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent,
                        help="the repository (default: the one holding this script)")
    parser.add_argument("keys", nargs="*", metavar="KEY",
                        help="run only these rules' fixtures (default: every rule's)")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        todo, problems = cases(root, args.keys)
        if problems:
            for problem in problems:
                print(problem, file=sys.stderr)
            print(f"probes: {len(problems)} fixture problem(s); nothing ran", file=sys.stderr)
            return 2
        failed = 0
        for case in todo:
            if found := verdict(case, run(case)):
                failed += 1
                print("\n".join(found))
    except (CannotRun, OSError) as e:
        print(f"probes: {e}", file=sys.stderr)
        return 2
    rules_run = len({c.probe.key for c in todo})
    if failed:
        print(f"probes: {failed} of {len(todo)} case(s) failed")
        return 1
    print(f"probes: {len(todo)} case(s) of {rules_run} rule(s) print what they expect")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:  # a crash is no verdict: exit 2, never a code that means one
        traceback.print_exc()
        sys.exit(2)

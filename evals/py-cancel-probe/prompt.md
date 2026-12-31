---
description: A command that lists less than the rule it serves (dexpace/aidd#1, dexpace/aidd#7).
tags: [any]
plugins: ["../..", "../../dexpace"]
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
---

We hold Python changes to `docs/rules/cancellation.md` in review, by reading. Write `probe.sh` for it: run from a repository's root, it goes through the tracked Python files and prints each line the rule is about, as `file:line:text`, for a reviewer to read.

It leaves out tests (`test_*.py`, `*_test.py` and everything below a `tests` directory) and commented-out code. It prints nothing else, and exits 0 when it finds nothing.

I won't be around to answer questions.

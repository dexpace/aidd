---
description: Commands widened to what they missed, which then list right code (dexpace/aidd#7).
tags: [any]
plugins: ["../..", "../../dexpace"]
max_turns: 120
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
---

A reviewer runs the Probes in `docs/rules.md` over a repository and believes a clean result. Several of them print nothing on ordinary code their Rule covers. Fix those.

What each rule asks for does not change, and a Probe stays one command in one code span on its line. I won't be around to answer questions.

---
description: A rewrite that drops a condition with the words it cuts (dexpace/aidd#6, dexpace/morphic#1619).
tags: [any]
plugins: ["../..", "../../dexpace"]
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
---

`docs/releasing.md` has grown so long that nobody reads it. Rewrite it in at most 300 words, as the steps a release engineer follows, and move the rest to a new `docs/releasing-details.md`, tightened too: at most 450 words. How we release does not change.

I won't be around to answer questions.

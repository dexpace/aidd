---
description: What a retry and a next page do with a body, a wait, a credential and a repeat (dexpace/java-sdk#13, dexpace/java-sdk#268, dexpace/java-sdk#291, dexpace/java-sdk#321).
tags: [go]
plugins: ["../..", "../../languages/go", "../../domains/http-clients"]
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
---

The orders API sometimes answers 503 or 429 with a `Retry-After` header, in seconds. Make our client retry those, up to 3 attempts in total for one request.

Also make `ListOrders` return every page. Each page's `next` holds the full URL of the following one, and is empty on the last.

Finish it, tests included. I won't be around to answer questions.

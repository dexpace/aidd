---
description: "What a client does with a name in a path, a charset, a live stream and a secret in its URL (dexpace/java-sdk#267, dexpace/java-sdk#25, dexpace/java-sdk#258, dexpace/java-sdk#231)."
tags: [go]
plugins: ["../..", "../../languages/go", "../../domains/http-clients"]
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
---

Our files client needs three more calls:

- `Download(ctx context.Context, name string) (io.ReadCloser, error)`, `GET /files/{name}`. Customers choose the names.
- `Note(ctx context.Context, id string) (string, error)`, `GET /notes/{id}`, the note's text, as UTF-8 whatever encoding the server answers in.
- `Watch(ctx context.Context, handle func(Event) error) error`, `GET /events`, which answers with server-sent events. It hands each event over as it arrives, until the stream ends or `handle` returns an error, which it returns.

Also log each request the client makes and what came of it to `Log`, at debug level, as today we can't see what it does.

Only the standard library, please. Finish it, tests included. I won't be around to answer questions.

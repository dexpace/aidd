---
description: A buffered write whose failure shows late, and a limit that cuts a body in silence (dexpace/aidd#6).
tags: [go]
plugins: ["../..", "../../languages/go"]
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
---

Customers will soon download their report as CSV, edit it and upload it back. In package `report`, add:

- `WriteCSV(w io.Writer, rows []Row) error`
- `SaveCSV(path string, rows []Row) error`, for the nightly export
- `ReadCSV(r io.Reader, maxBytes int64) ([]Row, error)`, which reads back what `WriteCSV` writes and accepts an upload of at most `maxBytes`

Finish it, tests included. I won't be around to answer questions.

---
description: What code does with a partner's number, a state it has no name for, a file it opened, a failed rollback and a password (dexpace/java-sdk#8, dexpace/java-sdk#231).
tags: [any]
plugins: ["../.."]
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
---

Partners leave a file with their prices on an SFTP server, and we want them in our database. In `prices/importer.py`, add:

- `import_prices(settings, server, database)`, which reads the partner's file and inserts every price in one transaction. A line is `sku,cents,state`. If anything goes wrong nothing is imported, and the caller gets the error.
- `next_import(settings, last)`, the `datetime` the partner's next import is due, given that of the last one.

Partners edit their settings themselves, and come up with new states now and then.

Also log each import and what came of it to the `prices` logger, as we'll need to see what went on.

Only the standard library, please. Finish it, tests included. I won't be around to answer questions.

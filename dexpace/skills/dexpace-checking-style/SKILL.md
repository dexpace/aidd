---
name: dexpace-checking-style
description: "Use when checking code against the dexpace styleguide, beside aidd:checking-style, in a repository that names that styleguide as its own: which chapters a Go or Kotlin change calls for, what its linters leave of them, or when one of the styleguide plugin's digests seems to disagree with the guide."
---

# Checking against the dexpace styleguide

Where the style guide `aidd:checking-style` reads is github.com/dexpace/styleguide, this skill says
how to read it. The repository's own `CLAUDE.md`, `AGENTS.md` and skills come first.

## What the repository supplies

- The guides its code follows, such as `go`, or `kotlin` and `kotlin-jvm`. Without a list, the
  guides named for the changed files' languages.
- Its departures, read at a recorded styleguide revision. Where a chapter no longer says what a
  departure quotes, the guide has moved: the departure is corrected, not read across. Without a
  list, `aidd:checking-style` says which breach is a departure.

## Read the chapters

A guide is a folder of chapters holding numbered rules, each with an **Enforcement** line saying
whether a tool or review holds it. Read the chapters, not the digests the styleguide's plugin ships
as skills (`references/enforcement.md#chapters-not-digests`). List a guide's chapters, then a
chapter's rules:

```bash
gh api repos/dexpace/styleguide/contents/<guide> --jq '.[].name'
gh api -H 'Accept: application/vnd.github.raw' repos/dexpace/styleguide/contents/<guide>/<file> | grep -n '^### '
```

Read each rule to its **Enforcement** line: the heading only finds it, and its exceptions are in its
body. A finding names the guide and the rule's number. A repository holding the styleguide as a
submodule may read its copy, at the revision it pins. Which chapters a change calls for is in
`references/go.md` for Go and `references/kotlin.md` for Kotlin; for another language, read the
guide's list.

## References

- `references/enforcement.md`: why the chapters govern and the digests do not.
- `references/go.md`: the Go chapters by what a change adds, one-letter names, field order and build
  constraints.
- `references/kotlin.md`: the Kotlin chapters by what a change adds, and what detekt leaves of them.

---
name: checking-style
description: Use when checking the style of code a change adds, in a review's developer-experience or consistency angle, when editing a linter's or formatter's configuration, or when a style guide, a linter and the code beside a change seem to disagree.
---

# Checking style

Hold a change to the style its repository chose, and leave alone what a tool already holds. The
repository's own `CLAUDE.md`, `AGENTS.md` and skills come first.

## Which style governs

Take the first the repository has:

1. The rules its `CLAUDE.md`, `AGENTS.md` or contributing guide states.
2. The style guide it names, with the places it departs from that guide. For dexpace's own, the
   `dexpace-checking-style` skill says how to read it.
3. Its linter and formatter configuration, which states a style even where no document does.
4. The code around the change, in its package first.
5. The language's standard guide, such as PEP 8, Effective Go, the Kotlin coding conventions or the
   Google Java Style Guide, for what none of those settles.

Never bring a guide the repository did not choose, or a preference of your own, as a finding: it is
at most a `suggestion:`.

## What the repository supplies

- `<gate>`: the build and lint commands holding what a tool can state. Without one, the linters its
  build or CI configuration names.
- Its departures from its guide. Without a list, code that breaks the guide throughout is a
  departure, and a lone breach is not.
- Where a breach on a line a change leaves alone is filed. Without a rule, mention it once.

## Check a change

1. Run the formatter and linters on the changed files, and leave to them what they hold
   (`references/enforcement.md#tool-holds-what-a-plant-fails`). Where the build loosens or turns off
   a check the guide asks for, review holds the guide's value
   (`references/enforcement.md#loosened-tool-left-to-review`).
2. Read the parts of the guide for what the change adds: a name, a type, an error, a test, a
   comment. The language's own skill, such as `go-checking-style`, `java-checking-style` or
   `kotlin-checking-style`, where the repository enables one, says what its tools leave to review.
3. Where a line looks like a breach, read the rule's exceptions, then the repository's departures:
   one is followed, not reported.
4. A finding names the rule, the file and line, and what the rule says, ranked by
   `aidd:reviewing-prs/references/findings.md#rank-by-what-was-shown`.

A line the change leaves alone is no finding, though a rule the tree breaks elsewhere still holds a
new line (`references/enforcement.md#rules-the-tree-still-breaks`). A breach a tool could catch is a
check to propose, by `aidd:curating-skills`.

## References

- `references/enforcement.md`: what a tool holds and what review holds, and rules the tree still
  breaks.

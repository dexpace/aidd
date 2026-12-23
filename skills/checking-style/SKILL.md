---
name: checking-style
description: Use when checking code a change adds against the dexpace styleguide, in a review's developer-experience or consistency angle, when editing a linter's configuration, or when a styleguide rule, a styleguide skill's digest or the build seems to disagree with the repository.
---

# Checking a change against the styleguide

The dexpace styleguide, github.com/dexpace/styleguide, holds a guide per language in chapters of
numbered rules. Most rules name review in their **Enforcement** line, many of them nothing else.
This skill is that review. The repository's own `CLAUDE.md`, `AGENTS.md` and skills come first.

## What the repository supplies

Read these in its `CLAUDE.md` or `<repository>-checking-style` skill:

- The guides its code follows, such as `go`, or `kotlin` and `kotlin-jvm`.
- Its departures: each rule it departs from, what the guide says there, and what holds the
  difference, read at a recorded styleguide revision. Where a chapter no longer says what a
  departure quotes, the guide has moved: the departure is corrected, not read across.
- `<gate>`: the build and lint commands holding what a tool can state, and their configuration.
- The rules its `CLAUDE.md` or contributing guide adds to the guide's.
- Where a breach on a line a change leaves alone is filed.

## Read the chapters

Read the guide's chapters, not the digests the styleguide's plugin ships as skills
(`references/enforcement.md#chapters-not-digests`). List a guide's chapters, then a chapter's rules:

```bash
gh api repos/dexpace/styleguide/contents/<guide> --jq '.[].name'
gh api -H 'Accept: application/vnd.github.raw' repos/dexpace/styleguide/contents/<guide>/<file> | grep -n '^### '
```

A repository holding the styleguide as a submodule may read its copy, at the revision it pins.

## Check a change

1. Take the chapters the change calls for from the platform's table, in the `go-checking-style` or
   `jvm-checking-style` skill where the repository enables one; without one, every chapter of the
   guide. List their rules.
2. Read each listed rule to its **Enforcement** line, as a heading only finds a rule and its body
   can name lines the heading does not. Hold each line the change adds to it, and to the rules the
   repository adds. Leave to `<gate>` only what a plant shows it holds
   (`references/enforcement.md#tool-holds-what-a-plant-fails`); where the build loosens or leaves
   off a tool the rule names, review holds the guide's value
   (`references/enforcement.md#loosened-tool-left-to-review`).
3. Where a line looks like a breach, read the rule's exceptions, which are in its body, never its
   heading.
4. Look the rule up in the repository's departures. A departure is followed, not reported.
5. A finding names the guide, the rule's number, the file and line, and what the rule says, ranked
   as `aidd:reviewing-prs` ranks one
   (`aidd:reviewing-prs/references/rounds.md#rank-by-what-was-shown`).

A line the change leaves alone is no finding here, though a rule the tree breaks elsewhere still
holds a new line (`references/enforcement.md#rules-the-tree-still-breaks`); a breach on one is filed
where the repository files issues. A breach a tool could catch is a check to file, by
`aidd:curating-skills`.

## References

- `references/enforcement.md`: chapters over digests, what a tool holds and what review holds, and
  rules the tree still breaks.

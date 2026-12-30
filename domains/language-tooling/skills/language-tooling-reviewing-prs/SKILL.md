---
name: language-tooling-reviewing-prs
description: "Use when reviewing a pull request, branch or commit range that changes a parser, compiler, code generator, schema converter, linter or query command, beside aidd:reviewing-prs: whether reading an input loses anything, whether declaration order or a limit changes the output, a moved report, a reader moved off a library, a generated sweep, or a budget's charge."
---

# Reviewing language tooling

Two angles to run beside those of `aidd:reviewing-prs`, which comes first, and what its Correctness
and Robustness angles run on code taking a document in one formal format and producing another. The
repository's own `CLAUDE.md`, `AGENTS.md` and skills come first of all.
`aidd-language-tooling:language-tooling-verifying-changes` defines the oracles, corpora and
differentials named here.

## What the repository supplies

- Its own skill for the format it reads. Without one, the format's specification.
- Its order oracle and corpora. Without them, compare both declaration orders by hand.
- Its record of what it keeps verbatim and why. Without one, ask for the reason in the change.

## Angles

| Angle | Attacks | Loads |
|---|---|---|
| `references/fidelity.md` | each construct read, at every position and spelling | the format's skill |
| `references/determinism.md` | each result in both declaration orders and at every limit | `aidd-language-tooling:language-tooling-verifying-changes` |

## Also run

| The change | Rule |
|---|---|
| moves where a report is raised, collected or deduplicated | `references/correctness.md#moved-report-order` |
| alters a command answering about a position in its input | `references/correctness.md#query-differential` |
| is held by a generated sweep | `references/correctness.md#reroot-generated-sweep` |
| removes a mechanism as unneeded | `references/correctness.md#ported-check-grammar` |
| widens what a budget charges | `references/correctness.md#remeasure-a-widened-charge`, `aidd-language-tooling:language-tooling-designing-code/references/design-rules.md#charge-each-part-to-its-cost` |

## References

- `references/fidelity.md`: loss, positions and spellings, moved readers, near misses, re-attributed
  records.
- `references/determinism.md`: declaration order, limits, positions shared by two documents, and
  sequences.
- `references/correctness.md`: moved reports, queries, generated sweeps, removed mechanisms and
  widened charges.

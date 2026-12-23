---
name: language-tooling-designing-code
description: "Use when writing or restructuring code that reads, transforms or writes a formal format (a parser, compiler, code generator, schema converter or linter), beside aidd:designing-code: a pass or visitor over the input, state one run shares, one declaration's output built from another's, merging several declarations of one thing, a memo a pass keeps, a budget charged inside a walk, or a package mixing phases."
---

# Designing language tooling

The half of `aidd:designing-code` that holds only for code taking a document in one formal format
and producing another document, a model or a report. `aidd:designing-code` comes first; the
repository's own `CLAUDE.md`, `AGENTS.md` and skills come first of all.

A **run** is one input taken to one output. A **pass** or **walk** visits the input once; a
**visitor** is one reader sharing a walk; a type's **carriers** are the kinds of node that hold it.
The **registry** is the set of outputs a run has built so far. A **charge** is what one step costs
a budget that stops the run.

## What the repository supplies

- Its budget type and limits. Without one, each walk takes a limit of its own.
- Its cap on a package's free functions. Without one, take the phase rule when a package grows.
- The passes that share a walk, and the context a run hands each of them. Without a shared walk, add
  none for one reader.

## Before writing

| Adding | Rule |
|---|---|
| state every pass of a run needs | `references/design-rules.md#shared-run-state` |
| a check or transform visiting the input | `references/design-rules.md#prune-a-visitor-to-its-carriers` |
| an output read from another declaration | `references/design-rules.md#read-the-source-not-the-registry` |
| a merge of several declarations of one thing | `references/design-rules.md#fold-the-whole-set`, `references/design-rules.md#stage-a-stepwise-fold` |
| a memo or cache of a reading | `aidd:designing-code/references/deciding-once.md#remembered-reading-keys-what-it-reads`, `references/design-rules.md#handed-in-answers-join-the-key`, `references/design-rules.md#context-reads-listed-by-type` |
| a charge to a budget | `aidd:designing-code/references/design-rules.md#bound-the-product`, `references/design-rules.md#charge-each-part-to-its-cost` |
| a new caller of a bounded reader | `references/design-rules.md#reused-reader-past-its-bound` |
| an API that records refusals and runs a callback | `references/design-rules.md#refusal-inside-a-callback` |
| a function in a package that reads, builds and reports | `references/design-rules.md#split-a-package-by-phase` |

## References

- `references/design-rules.md`: a run's state, visitors, sources and registries, folds, memo keys,
  budget charges, bounded readers, refusals and phases.

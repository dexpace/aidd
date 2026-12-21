---
name: reviewing-prs
description: Use when asked to review a pull request, branch or commit range, before a branch's first push, right after opening a pull request, or for a re-review of a pull request's final state after new commits or a merge of the default branch.
---

# Reviewing pull requests

A review finds every flaw in round one and confirms the fixes in round two, each angle below read
deep and broad (`references/rounds.md#deep-and-broad`) into a matrix of runs and reasons. Decisions
rest on evidence (`references/rounds.md#decide-on-evidence`); findings survive an attempt to
disprove them (`references/rounds.md#disprove-each-finding`). The repository's own `CLAUDE.md`,
`AGENTS.md` and skills come first.

## What the repository supplies

In its `CLAUDE.md` or `<repository>-reviewing-prs` skill:

- `<workflow>`, the CI workflow whose run is the gate, a fast build `<compile>` and
  `<test one package>` (`references/rounds.md#ci-is-the-gate`).
- Its normative documents, such as a specification with requirement IDs.
- Its own skill for each subject an angle names: format, API or cost.
- Its linter configuration, where an excused finding states its reason.
- Whether findings get posted (`references/rounds.md#posted-findings`).
- Its platform's `go-reviewing-prs` or `jvm-reviewing-prs` skill, where it enables one.

## Angles

| Angle | Attacks | Loads |
|---|---|---|
| `references/correctness.md` | each altered result, against its due one and `main` | `aidd:verifying-changes` |
| `references/conformance.md` | each behaviour, against its requirements by ID | `aidd:verifying-changes` |
| `references/fidelity.md` | each construct read, at every position and spelling | its format skill |
| `references/determinism.md` | each result in both orders, at every limit and run | `aidd:verifying-changes` |
| `references/concurrency.md` | shared state, locks, interrupts, cancellation, ordering | `aidd:designing-code`, `aidd:verifying-changes` |
| `references/robustness.md` | limits, resources, foreign calls, reads, credentials | `aidd:designing-code` |
| `references/contract.md` | what consumers read or call | `aidd:shipping-prs`, its API skill |
| `references/design.md` | the mechanism, against a simpler correct one | `aidd:designing-code` |
| `references/reuse.md` | each addition, against what already exists | `aidd:designing-code` |
| `references/testing.md` | functions by input class, tests by planted defect | `aidd:verifying-changes` |
| `references/performance.md` | new work's growth and cost against `main` | its cost skill |
| `references/developer-experience.md` | names, placement, comments, messages | `aidd:checking-style` |
| `references/consistency.md` | constructs and names, against the codebase's | `aidd:checking-style` |
| `references/claims-and-process.md` | its sentences, and how it ships | `aidd:shipping-prs` |

Run them in order in one reader unless asked to fan out
(`references/readers.md#fan-out-an-angle-to-a-reader`), settling an inapplicable one in a line
saying why.

## Rounds

Setup builds the merged tree (`references/rounds.md`) and reads CI's run; the angles read the
whole change in rounds one and two (`references/rounds.md#first-round-finds-everything`), then
what moved (`references/later-rounds.md#later-rounds-read-what-moved`), then posted reviews
(`references/rounds.md#read-standing-reviews`). Fixes, on its own PR or asked, are designed
first (`references/rounds.md#design-the-fix-first`) and reviewed before they leave
(`references/rounds.md#review-own-fixes`). Rounds repeat from Setup
(`references/rounds.md#recheck-against-final-tree`) until
`references/rounds.md#review-ends-with-nothing-left`.

## Findings

Rank each finding `issue:`, `nit:` (a defect breaking nothing), `suggestion:` (no defect) or
`question:` (`references/rounds.md#rank-by-what-was-shown`), and fix or justify in writing every
`issue:` and `nit:` before merge. Each names its angle, broken rule, file and line, run and output,
and the fix removing its class. A defect the change introduces, exposes or makes reachable
is in scope however old its root; a stated limitation is an `issue:` where a valid input shows
head worse than base. Report each matrix and each equivalent mutant's reason.

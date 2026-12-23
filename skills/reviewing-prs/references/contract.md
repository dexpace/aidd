# Contract

The angle that reads the change from outside, as each consumer of what the repository publishes
meets it: an output document's shape and meaning and the version stamped on it, the names a
consumer renders, report codes and severities, a command's flags, output and exit codes, the public
API and its binary compatibility, the view a caller in another language has of it, the interfaces a
third party implements, and each platform target. Each changes on purpose or not at all. It loads
`aidd:shipping-prs` and the repository's own skill for its public surface; the platform's
`go-reviewing-prs` or `jvm-reviewing-prs` skill names what its toolchain checks.

1. A change to a versioned output's shape or meaning bumps its version by the repository's rule, to
   the version after its base's, the PR merging second moving to the next. So does a change to a
   name a consumer renders. An identifier the change mints is shown distinct across every owner it
   can be minted for.
2. A field holding a new value, a new field, or one the code stops filling at a position, is read
   by each of its consumers.
3. Each report code the change adds, removes or re-ranks is listed where the repository documents
   its codes, each new site of an existing code is in that code's entry, and each newly refused
   input runs on `main` (`references/contract.md#refusal-regression`).
4. Each exit code, flag and output stream the change alters is diffed on both trees.
5. A removed or changed public declaration, or a member a published interface gains without a body,
   makes the change breaking
   (`aidd:shipping-prs/references/commits-and-prs.md#breaking-change-marked`), and every break is
   stated in the PR's Breaking section (`references/correctness.md#better-than-main`). Where the
   repository keeps a snapshot of its public API, diff it between `$main` and the head, and read an
   unchanged snapshot beside a changed declaration as a regeneration that may not have run.
6. Call each new or changed public declaration as each caller the repository serves does, a caller
   in another language included, and send each input whose output it can alter through it on both
   trees.
7. A golden or snapshot line the change rewrites is a change of output to explain, not only to
   regenerate.
8. Give each new entry point each combination its sibling refuses (the synchronous and
   asynchronous forms, each backend, a builder and its copy), and each new input type of a shared
   layer what another layer refuses of the same data
   (`references/contract.md#new-input-refuses-what-siblings-refuse`).

The matrix is each surface, with its diff on both trees and where the PR states it.

## A refusal test can enshrine a regression
`refusal-regression`

- **Rule.** Run every input a change newly refuses, such as a spelling, a header value, a URL or a
  builder option a validation now throws on, on `$main`. Accepted there and refused on the head is
  a regression unless the PR states it as a break
  (`aidd:shipping-prs/references/commits-and-prs.md#breaking-change-marked`) or, for a security
  fix, in its Summary with the opt-out or the alternative a caller takes.
- **Why.** An over-broad refusal was pinned by the PR's own unit test and passed several rounds
  (dexpace/morphic#763).
- **Probe.** For each newly refused input, the report gives `$main`'s result beside the head's, and
  the PR sentence that makes each difference deliberate.

## A new input type refuses what another layer refuses of the same data
`new-input-refuses-what-siblings-refuse`

- **Rule.** For each public type a change adds as the input of a shared layer, list its fields, and
  `git grep` each field's counterpart in the other layers for the errors refusing a value or a
  combination of it. A state another layer refuses is refused at the new entry points too, or a
  comment at the type says why not.
- **Why.** A new configuration type carried two option channels the run options refuse together,
  and resolved a configuration setting both by precedence, dropping one silently, pinned by a test;
  five rounds filled the contract cell without reaching it, and a read beside the run options found
  it (dexpace/morphic#1636, dexpace/morphic#1645).
- **Probe.** Give each combination another layer refuses to each new entry point, and read what it
  returns.

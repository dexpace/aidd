# Correctness of language tooling

What `aidd:reviewing-prs/references/correctness.md` and
`aidd:reviewing-prs/references/robustness.md` run on a change to a report's place, a query, a
generated sweep, a removed mechanism or a budget's charge.

## Diff the report order where a moved report meets another
`moved-report-order`

- **Rule.** Where a change moves where a report is raised, collected or deduplicated (a return up a
  frame, another phase, a new dedupe), name each report whose order beside it the move can change,
  generate the inputs raising both, each kind crossed with the constructs beside it at each
  position, and diff the reports in order on both builds. Where reports are output in the order
  raised, a moved order is a behaviour change the PR body states or the change fixes; no
  sorted-multiset comparison shows it, nor a corpus whose inputs never raise both.
- **Why.** Across a refactor, 1,044 of 6,370 generated inputs reported their findings in another
  order while every committed input stayed byte-equal (dexpace/morphic#2356).
- **Probe.** The count of generated inputs whose report order differs between the builds.

## Run a query command as a differential
`query-differential`

- **Rule.** For a change to a query command, one answering about a position or entity of its input,
  run it on both builds at every position each valid input defines, at each one's parent and at the
  root, and classify every difference against the ones the change intends.
- **Why.** A unit table covers only the cases its author thought of (dexpace/morphic#551).
- **Probe.** The report gives the positions run and each difference with its class.

## Re-root a generated sweep at every root the mechanism reaches
`reroot-generated-sweep`

- **Rule.** A generator that places every target under one root proves nothing about the others:
  rerun it under each root the mechanism reaches, such as a response body or a parameter beside a
  shared definition.
- **Why.** No variant was misnamed under one root, and 61 of 164 under another
  (dexpace/morphic#553). When two functions must agree on a name and share no code, they drift
  outside the swept domain.
- **Probe.** The report gives each root swept and its count of failures.

## Before removing a check after merging `main`, sweep with the base's generators
`ported-check-grammar`

- **Rule.** Removing a mechanism because the change makes it unnecessary holds only for the cases
  the change touched. After `git merge --no-commit --no-ff`, which needs a git identity too, run the
  base's current generators over many seeds before committing the merge.
- **Why.** Evidence gathered on an older generator missed a stack overflow the base's grammar wrote
  (dexpace/morphic#566).
- **Probe.** The report names the generators and seeds run on the uncommitted merge.

## Re-measure a budget's stated margin when a change widens its charge
`remeasure-a-widened-charge`

- **Rule.** When a change widens what a budget, bound or limit charges, `git grep -n` its name
  across comments and documents for a stated margin or measured figure, rerun each on base and
  head, and give both. The comment sits outside the diff, so a sweep of the diff's claims never
  reaches it.
- **Why.** A change made an expansion budget charge what one construct's operations copy, and the
  4.3x margin its default's comment states fell to 1.6x on the input it names
  (dexpace/morphic#1470).
- **Probe.** The report gives each stated figure with its base and head reruns.

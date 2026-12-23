# Specifications and design documents

How to review a document that states rules code will follow, before or without that code. What it
says code sends, reads or names takes `references/design.md#wire-rule-through-every-library`,
`references/design.md#wire-rule-read-back`, `references/design.md#toolchain-derived-names` and
`references/design.md#filesystem-rule-against-each-volume`. A repository with no such document skips
this file.

## Give a design document's rules something that can disagree with them
`review-design-rules`

- **Rule.** With no output to compare, read each rule against every other's cases and an input it
  was not written for; run the rules as a program
  (`references/design-documents.md#program-from-the-document`); measure each premise the document
  rests on; and run each sample as printed under the document's own checks.
- **Why.** Names and citations were clean while a fallback overrode a stream's framing and a union
  of event shapes was misread, and the language's vet tool refused a sample that compiled
  (dexpace/morphic#1167, dexpace/morphic#1168).
- **Probe.** The report gives the matrix of `references/design-documents.md#design-review-matrix`.

## Give each documented refusal a witness and test defaults, tables and examples
`refusal-has-a-witness`

- **Rule.** For each refusal a normative document states, (a) write an input that triggers it alone
  past every earlier guard, which a coverage gate needs; and (b) run every built-in default, table
  entry and example the document gives through the refusal's exact predicate.
- **Why.** A refusal for a suffix that "folds empty" had no witness among 1,112,064 scalars, and the
  document's own default words failed the predicate meant to accept them (dexpace/morphic#2267,
  dexpace/morphic#2273).
- **Probe.** List each refusal's witness input and every built-in default's predicate verdict in
  the report.

## Write a design document's rules as a program before reading the author's
`program-from-the-document`

- **Rule.** Implement every clause of the rules from the document alone, before reading the
  author's program, reading each fact the code derives (a flattening, an exposed member, an alias)
  through its public function, from a scratch module depending on the tree under review. Run both
  programs over real inputs, a plant showing each reacts, and read each item they disagree on
  against the document.
- **Why.** Rerunning the author's program reproduced its count, and one written from the document
  did not. A flattening written by hand took a member's first declaration and counted 2,039 bodies
  where the code's own function gives 1,418 (dexpace/morphic#1356).
- **Probe.** The report names each item the programs disagree on, or says they agree on every one.

## Report a design review as a matrix of each rule's inputs and consumers
`design-review-matrix`

- **Rule.** Cross each rule's inputs, every case the document it reads can write, with its
  consumers: each target's requirements, output units, every artifact the design feeds, lifecycles
  and directions, later documents and other formats. Every cell gets a result and its run, or why
  it cannot change the answer; one reason may settle a row or column, such as an input no consumer
  reads. Claim nothing is left only on a full matrix.
- **Why.** Each round after the first found defects a rule should have caught in the first,
  unlisted inputs and consumers' requirements among them, as reports checked a few cases per rule,
  asking nothing of the rest (dexpace/morphic#1329, dexpace/morphic#1402).
- **Probe.** Count the cells and those settled; a cell short is a review still open.

## Require an explicit end for any self-applying design rule
`design-rule-names-its-end`

- **Rule.** A design rule that applies itself to what it produces names what ends it. Feed its
  output back in: a node listed by what it composes, or a cycle of the construct through itself.
  Write that input as a minimal case where no corpus holds one.
- **Why.** An inheritance rule recursed without end on two valid inputs, a type nested in its own
  parent and two mutually composing unions, that the verifying entry point accepted
  (dexpace/morphic#1718, dexpace/morphic#1721).
- **Probe.** Run the rule's text on a type nested in its parent and on two mutually composing
  types; a rule naming no end is a finding.

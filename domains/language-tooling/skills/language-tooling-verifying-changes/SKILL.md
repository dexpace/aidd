---
name: language-tooling-verifying-changes
description: "Use when verifying a change to a parser, compiler, code generator, schema converter or linter, beside aidd:verifying-changes: comparing a base build with the head over a corpus, writing or trusting a generator or an order oracle, checking that declaration order changes nothing, claiming two spellings read alike, changing what is refused, or choosing the fixtures a transform needs."
---

# Verifying language tooling

The half of `aidd:verifying-changes` that holds only for code taking a document in one formal format
and producing another. `aidd:verifying-changes` comes first and defines a plant and a control; the
repository's own `CLAUDE.md`, `AGENTS.md` and skills come first of all.

A **corpus** is the committed inputs a check runs over. A **differential** runs two builds over one
input and compares the results. An **oracle** decides whether one output is right without a stored
answer, as an **order oracle** does by reordering the input's declarations and expecting the same
output. A **generator** writes inputs.

## What the repository supplies

- `<differential>`: its tool comparing two builds over a corpus. Without one, build both and `diff`
  their outputs over the committed fixtures.
- `<harness>`: its runner of oracles over one input, printing what each declined. Without one, run
  the two-order comparison by hand.
- Its corpora, and the flags that turn each stage on. Without a corpus, the inputs its tests hold.

## Claim → probe

| Claim | Probe |
|---|---|
| declaration order changes nothing | swap the order, then `references/differentials.md#two-order-diagnostics`; what the oracle forgives is `references/differentials.md#order-oracle-reads-what-it-compares` |
| an oracle covered this input | its verdict is not a decline (`references/differentials.md#order-oracle-errors`) |
| two spellings read alike, or X is the whole change | `references/differentials.md#transform-differential` |
| the change refuses only what it means to | `references/differentials.md#three-build` |
| the sweep covers the change | `references/differentials.md#generator-width`, `references/differentials.md#sweep-reaches-the-changed-stage` |
| the corpus proves the fix | it does not (`references/differentials.md#corpus-is-a-guard`): a fixture spells the case (`references/fixtures.md#corpus-witnesses-every-site`) |
| a memo leaves a budget's verdict alone | `references/differentials.md#memo-across-charged-walks` |

## References

- `references/differentials.md`: generators, order oracles, two-order and three-build comparisons,
  rewrites, comparison keys, memos under a budget, and what a corpus sweep shows.
- `references/fixtures.md`: fixtures for each site a transform handles, new distinctions, sort
  orders, an oracle's equality and pins of derived sets.

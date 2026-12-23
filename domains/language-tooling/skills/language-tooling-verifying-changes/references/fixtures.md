# Fixtures

Which inputs a transform's tests must hold, and what an oracle's equality or a pin may leave out.
`aidd:verifying-changes/references/assertions-and-reach.md` and
`aidd:verifying-changes/references/tests-that-bite.md` hold the rules for any test.

## Show a corpus witness for every site a transform handles
`corpus-witnesses-every-site`

- **Rule.** List the domain a transform branches over (literal kinds, keyword positions, sites
  writing a reference, fields the code assigns itself, both halves of a rule) and confirm the
  committed corpus has an input reaching each member. Presence per capability is not coverage per
  branch.
- **Why.** Keywords were dropped at declaration level because the corpus wrote them only on
  properties, and fields the compiler assigns were never non-zero, so the code writing them had no
  witness (dexpace/morphic#137, dexpace/morphic#119).
- **Probe.** Grep the code for every site writing the construct, then the corpus for an input
  reaching each; give each site with no hit a fixture, confirmed by a mutant planted there.

## Probe a new distinction where what it compares ignores its property
`distinction-where-nothing-depends`

- **Rule.** A check telling two things apart by a property matters only where what it compares
  depends on that property, as text depends on a base only through a relative reference. Run a
  fixture with the dependent deleted, moved outside what it compares, and made irrelevant (an
  absolute reference), on `main` and the branch: outputs and diagnostics match unless the change
  says why not. The probe matches `main` by design, so its control is a build whose check fires
  without the dependency, which must differ
  (`aidd:verifying-changes/references/differentials.md#planted-control`). Test rows pin each form.
- **Why.** New checks fired on text under another base, and every input testing them wrote a
  reference: types lost a constraint of a branch writing none, and a description whose reference
  sat elsewhere or was absolute (dexpace/morphic#1406).

## Name fixtures so the right answer sorts last
`sort-order-fixture`

- **Rule.** When a change sorts for determinism, give each rule a fixture in which the semantically
  right site sorts last (declared at `/z`, reused at `/a`).
- **Why.** Pointer order picked the right site by coincidence in every fixture while the rule was
  not implemented, which a two-order oracle cannot see (dexpace/morphic#548).
- **Probe.** Make the code take the first site in sort order instead of applying the rule; the
  fixture whose right site sorts last reddens.

## Keep an oracle's equality options from hiding its defect
`no-equivalence-that-erases-the-distinction`

- **Rule.** An equality, round-trip or order-invariance oracle uses no equivalence option (empty
  equal to absent, and the like) and excludes no field unless a probe shows the exclusion is
  needed. Any option or exclusion that erases the distinction the oracle guards turns that oracle
  blind to exactly its defect.
- **Why.** The round-trip oracle equated empty and absent and so hid null-versus-`[]` flips, and the
  order-invariance oracle excluded the naming hint, the very field the order-dependent hint bug
  lived in (dexpace/morphic#18, dexpace/morphic#375).
- **Probe.** For each option or ignored field in an oracle, remove it and rerun the corpus; then
  plant the flip the oracle guards (null against `[]`, a differing hint) and confirm the oracle goes
  red with the option in place.

## Hash what is derived in a pin, never a list another test grows
`pin-hashes-what-is-derived`

- **Rule.** A pin hashes what is derived (every character of a range, the classes the tables tell
  apart), never a list another test grows. Where its input can legitimately grow, the failure text
  says what growth means.
- **Why.** On dexpace/morphic#1219 (`11739f18a`), a name pin hashed every row of a conformance
  table, so adding a correct row falsely asked for a breaking version bump (dexpace/morphic#2287).
- **Probe.** Add a correct row to the other test's list; the pin stays green.

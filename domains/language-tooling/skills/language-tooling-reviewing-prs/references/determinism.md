# Determinism

The angle that holds one input to one output: in either order of what the input declares, at any
limit, on any run and machine, with each identifier derived from the input's own positions, never
from a name or an order. It loads `aidd:verifying-changes`. A change building no output from
collected input settles the angle in one line.

1. Diff the two declaration orders of each construct the change handles, its reports compared as a
   sorted multiset and as a sequence
   (`aidd-language-tooling:language-tooling-verifying-changes/references/differentials.md#two-order-diagnostics`),
   and each sequence the change builds holding two elements
   (`references/determinism.md#ordered-result-needs-two-elements`). Declare a fixture meant to guard
   an order fix in the order that was wrong, as one already in the right order cannot see the fix.
2. Diff by hand each order the repository's order oracle forgives or never permutes that the change
   decides
   (`aidd-language-tooling:language-tooling-verifying-changes/references/differentials.md#order-oracle-reads-what-it-compares`),
   and each verdict a limit decides (`references/determinism.md#two-orders-at-every-limit`).
3. Give each node the change mints an identifier namespace apart from every position the input can
   also name, as two nodes on one position make the output depend on which came first.
4. Search the change for mutable global state, a hash table's iteration order reaching output or a
   budget (`references/determinism.md#charged-walk-sorts-its-map`), a reader of another node's
   derived form rather than its source, and time, randomness or the environment reaching a result.
5. Run the repository's oracles over each input the review writes, reading each oracle's verdict:
   one that declined the input asked it nothing
   (`aidd-language-tooling:language-tooling-verifying-changes/references/differentials.md#order-oracle-errors`).
6. Where the change orders, dedupes or breaks a tie by a position, or folds what a reference
   brings, compose two files at the same positions in both orders
   (`references/determinism.md#orders-across-two-documents`).

The matrix is each construct and fact by order and limit, with the diff each produced.

## Diff both orders at every limit a verdict turns on
`two-orders-at-every-limit`

- **Rule.** Where a verdict turns on a limit, a count or an exemption for whichever comes first, run
  both declaration orders at each limit from below the input's cost to above it, and diff the
  verdicts and reports (`references/determinism.md#charged-walk-sorts-its-map`). A memo reused
  across charged walks takes
  `aidd-language-tooling:language-tooling-verifying-changes/references/differentials.md#memo-across-charged-walks`.
  An order oracle run at the default limits alone passes such a verdict on any input whose cost is
  far from them.
- **Why.** An input's first entry of one kind went uncharged, so the order of two entries decided
  the total, and the order oracle passed it on every committed input (dexpace/morphic#1470,
  dexpace/morphic#1519).
- **Probe.** Plant a first-is-free exemption, and confirm the sweep reports the two orders apart.

## Sort any hash map that a budget-charged walk ranges over
`charged-walk-sorts-its-map`

- **Rule.** Where a change charges a budget inside a loop, each enclosing iteration over a hash map
  or set takes its keys sorted before spending, so where the budget cuts cannot vary with the run,
  the insertion order or the table's capacity.
- **Why.** A settlement charged ownership walks inside a map's iteration, changing which member a
  model declared across runs at the cut until its keys were sorted; in 20,000 trials, 30 runs
  agreed in 374, 64 in 2 and 128 in 0 (dexpace/morphic#1977, dexpace/morphic#2285).
- **Probe.** Run at a limit cutting between two items at least 128 times, and in both insertion
  orders. Remove the sort: a repeated or reordered run differs.

## Diff both orders across two documents sharing positions
`orders-across-two-documents`

- **Rule.** For a change that orders, dedupes or breaks a tie by a position, or folds what a
  reference brings, compose two files each holding one definition at the same positions in both
  orders, and diff the whole output and its reports. Where an oracle declines the input for reading
  another file, mark that cell unreached rather than clean.
- **Why.** Two files declaring the same position gave a property's provenance the first file in one
  order and the second in the other while the sequence-order oracle declined the input
  (dexpace/morphic#1977, dexpace/morphic#1982).
- **Probe.** Run both file orders through the repository's verifying entry point and diff the
  outputs and reports.

## Give a sequence the change builds two elements in a two-order fixture
`ordered-result-needs-two-elements`

- **Rule.** Where a change builds a sequence from more than one input, such as an enum's members, a
  model's mixins or a union's variants, a two-order fixture gives that sequence at least two
  elements, ordered differently in the inputs, and the probe reads the result's order in both
  declaration orders.
- **Why.** A PR built the enum two intersecting enums share, in the order the chosen one lists its
  members. Its two-order checks met `[a, b]` beside `[b, c]`, which give `[b]` either way, so
  `[a, b, c]` beside `[c, b, d]` giving `[b, c]` or `[c, b]` by branch order passed those checks and
  the order oracle (dexpace/morphic#1656, dexpace/morphic#1666, dexpace/morphic#1674).
- **Probe.** Plant a result taking the first input's order: the fixture's two declaration orders
  give two results.

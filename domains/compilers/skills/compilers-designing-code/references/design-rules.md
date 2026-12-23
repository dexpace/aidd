# Design rules for compilers and format tools

What only code taking one formal format to another needs: how a package's phases stay apart, what a
run shares, what a build may read, how several declarations of one thing fold, what a memo's key
holds, and how a budget charges. `aidd:designing-code` holds every other design rule.

## Fold several declarations of one thing from the whole set
`fold-the-whole-set`

- **Rule.** A merge of several declarations of one thing chooses from all of them at once, never
  folding each into what the ones before it left (where it cannot, it folds in steps by
  `references/design-rules.md#stage-a-stepwise-fold`); refuses values the result cannot admit
  before any first-wins tiebreak; reports every drop; and bounds any pairwise judgement it makes.
  Sweep it with three declarations in all six orders, as pairs cannot show a chain's order
  dependence.
- **Why.** A merge first folded a field's declarations as a chain, so `int32, uint32, uint16`
  reported an overlap and kept `uint32` verbatim while `uint16, int32, uint32` reported nothing; a
  741-pair sweep was clean, and only triples showed it (dexpace/morphic#1000).
- **Probe.** The triple sweep in every order gives each result and report alike, up to the ties the
  merge reports.

## Stage a stepwise fold's items and register them once
`stage-a-stepwise-fold`

- **Rule.** Where a fold cannot choose from the whole set at once
  (`references/design-rules.md#fold-the-whole-set`) and runs in steps, each making an item at an
  identity a registry holds once, hold each step's item in a working set keyed by that identity,
  read that set before the registry at every later step, and register once after the last step, so
  only the final item is registered and one no later step keeps never is.
- **Why.** A ring of three models each redeclaring `id` as another enum, folded pairwise with each
  step registered, ended in a registry refusal and kept the first fold's `b, c, d` where the
  intersection of all three is `c, d` (dexpace/morphic#2370).
- **Probe.** `references/design-rules.md#fold-the-whole-set`'s triple sweep runs with no registry
  refusal and to one registry; a plant registering each step's item makes it refuse.

## Key a remembered reading on what a function or interface it is handed answers by
`handed-in-answers-join-the-key`

- **Rule.** A function or interface a remembered reading is handed, as the receiver or a parameter
  of the memo's caller or a field of one, is read too: the key holds what its answers vary by, or it
  answers alike for every caller, listed by type
  (`aidd:verifying-changes/references/sweep-every-site.md#sweep-a-typed-mechanism-by-type`).
- **Why.** A merge read through a handed-in declaration context answering per asking document,
  which no context read shows (dexpace/morphic#2319).
- **Probe.** Through a call graph, list each function- or interface-typed value in the memo caller's
  receiver, parameters and their fields, a closure under its own, and read what each answers by.

## List a remembered reading's context reads by type
`context-reads-listed-by-type`

- **Rule.** List what a reading and its callees read off a context by type
  (`aidd:verifying-changes/references/sweep-every-site.md#sweep-a-typed-mechanism-by-type`): each
  call to a method of the context's types, through a call graph that reaches a closure passed as a
  value, the reading's own body included; and each read of the context's fields by name, other
  types' fields of that name included, so each line is read.
- **Why.** A grep by the names most transforms give a context missed a read through another
  variable and calls through four other names (dexpace/morphic#2379).
- **Probe.** The call graph's calls into the context's types, and a grep for each of its field
  names, list each read the reading makes.

## Probe a grown package's phases, and split one past the cap by phase
`split-a-package-by-phase`

- **Rule.** A package past the repository's cap on free functions splits by phase: read, build,
  keep and report. Mark phases by a parameter only one takes (a build takes the registry it fills, a
  read the source without it); a file mixes phases where something besides its build calls a read.
  Probe each grown package, not only one past the cap.
- **Why.** One package reached 755 free functions, 21 of its 55 files mixing phases, under the
  method cap, growing copied build decisions (dexpace/morphic#2083) and phases that disagreed
  (dexpace/morphic#2077) until it split (dexpace/morphic#2398, dexpace/morphic#2408).
- **Probe.** Count the package's free functions, and list each file declaring both a function
  taking the build's parameter and one taking the read's.

## Share a run-wide holder through one pointer, and say what it changes
`shared-run-state`

- **Rule.** A run's accumulators are the owning function's locals
  (`aidd:designing-code/references/design-rules.md#functional-core`), unless every walk needs one,
  as a memo or a record read after walks return. Such a holder sits behind one reference in the
  context, and its field says why copies share it and whether it can change what another reader
  gets. One that cannot is preferred; one that can, as a budget counted down across walks does, says
  which answer, and the context's documentation stops calling it immutable.
- **Why.** The rule named none of the holders a compiler's context already shared, and a context
  documented as immutable gained one that changed an answer (dexpace/morphic#1436).
- **Probe.** List the context's fields, and read each holder among them for both statements.

## Read another declaration's source, not what the build has registered
`read-the-source-not-the-registry`

- **Rule.** A build deciding one item's output from another's reads that item's source, not the
  registry of outputs the build fills, except an output this item's own build registered
  beforehand: its own, or one at an identity only it mints. Another declaration's output, even one
  it references, is registered when that declaration builds.
- **Why.** A referenced node registers when its own declaration builds or its build returns, so
  reading the registry made a draft's output depend on declaration order across a reference cycle
  (dexpace/morphic#1977, dexpace/morphic#1978); whether a build may read its own nodes went unsaid
  (dexpace/morphic#2350).
- **Probe.** Build an input declaring the read item after its reader, and one holding a reference
  cycle, in each order: the output is the same.

## Prune or filter a visitor to its carriers
`prune-a-visitor-to-its-carriers`

- **Rule.** A visitor reading a type with few carriers names them: one selecting by type declares
  the walk's type filter, where it has one; one selecting by path returns false off that path and
  takes no filter, since a filter descends past every skipped value. Each takes a test failing on a
  missed carrier and a counting seam showing fewer values visited.
- **Why.** A check written unfiltered for a type only two kinds of node carry made verifying a large
  document about 4% slower than the pruned walk (dexpace/morphic#1229); two more checks shared that
  shape (dexpace/morphic#1267).
- **Probe.** A document holding more beside the carriers shows a pruned visitor the same values and
  a filtered visitor fewer than the walk reaches.

## Hold each part of a charge to the cost it represents
`charge-each-part-to-its-cost`

- **Rule.** Grow each part a bound's charge weighs alone, on `main` and the branch. A charge growing
  while the cost stays flat refuses a valid input for nothing, and a cost growing while the charge
  stays flat is a copy left unbounded. Read a survey of cost per unit of charge at both ends: the low
  end is a charge representing almost no cost.
- **Why.** A reference budget's first revision charged at every use an inline schema that is built
  once, refusing 400 references `main` compiled, and charged nothing for an alias's own fields,
  which copy at every use, through four rounds reading the survey's high end
  (dexpace/morphic#1430).
- **Probe.** Grow each part alone with the rest of the input fixed: charge and cost move together.

## Refuse a callback's whole operation through one choke point
`refusal-inside-a-callback`

- **Rule.** An API that records refusals for a later report and runs a caller's callback refuses
  the enclosing operation when anything inside the callback is refused, marked where every refusal
  passes and cleared on every exit (a `defer` or `finally`); loses nothing to a report or drain
  called inside the callback; and rolls back, not only reports, a bad state found late.
- **Why.** An editor's change callback applied an update whose own write was refused, a drain inside
  it discarded earlier refusals, a node moved off its key was reported but kept, a mark set at some
  refusal sites missed a call refusing earlier, and a panicking change left the mark set
  (dexpace/morphic#1097).
- **Probe.** Each case against a control edit making no misuse: the update is absent and its
  refusal reported.

## Probe a reused reader past every bound it holds
`reused-reader-past-its-bound`

- **Rule.** A reader reused through a new caller is also run with an input at N and N+1 of every
  bound it holds, since its answer past the bound is a fallback chosen for its first caller.
- **Why.** Reusing a composition walk bounded at 64 types missed a 65-level hierarchy taking the
  base's description over the leaf's, through eight review rounds (dexpace/morphic#1977,
  dexpace/morphic#1983).
- **Probe.** Through the new caller, run inputs at N and N+1 of each bound the reader holds, and
  check each answer against the source.

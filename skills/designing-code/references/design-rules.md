# Design rules

How new code keeps scaling with its input, takes the next format, target or caller without a
rewrite, and stays simple. Each rule is a cost a later refactor or performance change had to pay.
`references/deciding-once.md` holds the rules on deciding a fact once and folding declarations, and
`references/boundaries.md` those on outside values, I/O, resources, failures and secrets.

## Write a function of what it reads; split a type or package as it grows
`functional-core`

- **Rule.** A transform, check, pass or helper is a function of its inputs (context, document,
  options) returning its value and diagnostics. A run's accumulators are its owning function's
  locals, bar `references/design-rules.md#shared-run-state`. A method belongs on a type only to read
  or guard its state. A type nearing the repository's method cap splits by the state its methods
  read (`references/design-rules.md#function-over-a-type-is-its-method`), a package past its cap on
  free functions by phase (`references/design-rules.md#split-a-package-by-phase`).
- **Why.** A compiler's lowering type reached 159 methods on 13 fields without one long function,
  until dexpace/morphic#217 dissolved it into functions of an immutable context; a method cap now
  holds it (dexpace/morphic#1159).
- **Probe.** Count the type's methods, and the functions over it by
  `references/design-rules.md#function-over-a-type-is-its-method`, against the cap.

## Count a same-package function reading a type's fields as its method
`function-over-a-type-is-its-method`

- **Rule.** A function in a type's package taking the type, or a reference to it, as any parameter
  and reading its fields counts toward the type's method cap, as it could be a method; another
  package's counts for none. `references/design-rules.md#leave-a-type-by-a-narrower-input` says how
  a type sheds one.
- **Why.** One type held 20 methods and 15 functions over it (dexpace/morphic#2365). A count by
  first parameter is evaded by reordering parameters, and missed 34 of the 40 functions taking one
  type, 28 of them after the context (dexpace/morphic#2377).
- **Probe.** List the package's functions naming the type, or a reference to it, in any parameter,
  a signature wrapped over lines included, and read each for a field read.

## Shed a function from a type by giving it the narrower input it reads
`leave-a-type-by-a-narrower-input`

- **Rule.** A type over the cap sheds a function by giving it the narrower input it reads, as
  dexpace/morphic#2081 moved one type's methods onto the context and a narrower reader, never by
  turning a method into a function over the same type, which still counts while a cap counting
  receivers stays green.
- **Why.** A type held 20 methods beside 15 functions over it, and a builder near the cap read that
  as the convention (dexpace/morphic#2365).
- **Probe.** `references/design-rules.md#function-over-a-type-is-its-method`'s count for the type
  falls across the change.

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
  (`references/design-rules.md#functional-core`), unless every walk needs one, as a memo or a record
  read after walks return. Such a holder sits behind one reference in the context, and its field
  says why copies share it and whether it can change what another reader gets. One that cannot is
  preferred; one that can, as a budget counted down across walks does, says which answer, and the
  context's documentation stops calling it immutable.
- **Why.** The rule named none of the holders a compiler's context already shared, and a context
  documented as immutable gained one that changed an answer (dexpace/morphic#1436).
- **Probe.** List the context's fields, and read each holder among them for both statements.

## Read an input once per run, through a shared walk or index
`read-once-per-run`

- **Rule.** A new check, transform or pass needing a whole-input fact reads a walk or index built
  once per run, adding a visitor to the shared walk
  (`references/design-rules.md#prune-a-visitor-to-its-carriers`) or a field to the run's index,
  never its own scan per query; a remembered reading takes
  `references/deciding-once.md#remembered-reading-keys-what-it-reads`. Compute a fact once, at its
  owning level: a container's, not once per member that shares it.
- **Why.** Each repeat was removed later: two parses and four walks per compile
  (dexpace/morphic#340), seventeen walks per verification (dexpace/morphic#1125), two walks building
  one list (dexpace/morphic#290), a scan per pointer hop making resolution quadratic
  (dexpace/morphic#379), and one entry per operation for the path item they share
  (dexpace/morphic#414).
- **Probe.** Count walks per run through a counting seam, and the work at input sizes n, 2n and 4n:
  it grows linearly.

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

## Give a value with a form a type of its own
`type-the-form`

- **Rule.** A value with a form, such as a pointer, a joined list, a locator of several kinds,
  "none" or "no bound", gets a type: a checking constructor, a field per kind, and an absent state
  the type spells (an ok flag, an optional, a meaningful zero), never a string or integer by
  convention. A verifier of the model holding it checks the form too.
- **Why.** Each convention was replaced once it broke: pointers built and split by hand
  (dexpace/morphic#515), three locator kinds in one string the CLI misprinted (dexpace/morphic#549),
  a marker list stored malformed and unverified (dexpace/morphic#1142), and "no bound" spelled four
  ways beside `-1` for none, two of whose disagreements were bugs (dexpace/morphic#1140).
- **Probe.** Each `-1` sentinel and hand-split or hand-joined string the diff adds gets a type or a
  reason.

## Name a declaration for what it holds, in the specification's words
`name-what-it-holds`

- **Rule.** Names stay literal and plain, sized to their scope as the repository's style and its
  language's guide size them: the specification's term where one exists, what it declares
  (`Measurements`, not an `Index` indexing nothing), a question for a boolean (`HasFilename`), and
  its type's noun for a parameter read past a few lines (`schema`, not `s`). Figurative words,
  abbreviations neither the language's idiom nor the repository's style lists, and nouns another
  module or glossary uses otherwise (`references/design-rules.md#one-sense-per-word`) are renamed,
  not explained in comments; which word a name takes follows
  `references/design-rules.md#term-an-engineer-would-use`.
- **Why.** Coined names such as `voicesAmong` for a specification's term left code and its model
  unreadable (dexpace/morphic#2130); a few abbreviations remain as unambiguous idioms
  (dexpace/morphic#2416).
- **Probe.** `references/design-rules.md#read-each-declared-name` reads each name a change declares.

## Hold each word in the glossary to its one sense, list new terms there, and omit retired words
`one-sense-per-word`

- **Rule.** A word the repository's glossary defines, such as a Words table in a normative
  document, holds that sense in code, comments and documents. A change needing a new term adds it
  there. A retired word is not written again, bar a diagnostic code, rule key or code name retaining
  it.
- **Why.** A compiler's document wrote *entry* for two different things and *stand* in several
  senses, and code comments coined *voice* and *ledger*, which no document defined
  (dexpace/morphic#2354).
- **Probe.** List the diff's added lines holding a retired word, as a whole word in any case, and
  read each for a code name or key.

## Read each name a change declares against what it holds
`read-each-declared-name`

- **Rule.** Read every name the diff declares, a local, a field, a test helper or a function, beside
  the value it holds where it is used: a word naming another thing passes every grep, as `encoded`
  did for a decoded value. Rename it by `references/design-rules.md#name-what-it-holds`.
- **Why.** `whole`, `encoded`, `unencoded` and `invalid` passed a grep for one-letter names and a
  first reading, found a round later (dexpace/morphic#2240, dexpace/morphic#2305); a test field
  `tableRow` held a kind (dexpace/morphic#2241).
- **Probe.** List each declaration and assignment the diff adds, a field by the lines reading it, and
  read each.

## Take the term an engineer of the domain would use, as its normative document spells it
`term-an-engineer-would-use`

- **Rule.** A name or term takes the word an engineer of the domain would use: the source format's
  or standard's term first, else an established term of the domain or the language, never a coined
  word. A package, type or term names what it is, never what code does with it (`decisions`). Code
  takes a normative document's term, even a figurative one, so a name leads to its document; a new
  or changed term lands there first, under this rule.
- **Why.** The naming rule asked for and renamed the documents' figurative "travels as"
  (`travelsAs`, dexpace/morphic#2395). `beside`, for a standard's "adjacent keywords", and
  `decisions` placed nothing (dexpace/morphic#2532).
- **Probe.** Name each added name's source; `git grep -n -w -i -F '<word>'` lists its senses, one in
  a normative document keeping it.

## Place shared code by its second user
`second-user`

- **Rule.** Before code enters a layer several formats, targets or modules share, name how a second
  user unlike the first (another input format, emitter or transport) would call it. What fits only
  the first stays with it. A duty every implementation owes is stated on the shared interface and
  checked where its data is, and an identity every implementation must reach is derived in the
  shared model.
- **Why.** An engine's format detection knew two YAML keys while three planned compilers read no
  YAML (dexpace/morphic#341), a duty every compiler owes was checked for one alone
  (dexpace/morphic#1038), and a shared identity was derived where nothing outside the repository's
  own compilers could be held to it (dexpace/morphic#239).
- **Probe.** The PR body names the second user's call, or the record (a matrix, an issue) of the
  need.

## Build for the callers there are: no forwarding layer, no unused seam
`no-forwarding-layer`

- **Rule.** Add no wrapper, re-export or helper that only forwards a call or supplies one argument:
  call the function. Add an interface only for a second implementation or a test seam, and an option
  or parameter only where production sets it
  (`references/design-rules.md#production-sets-each-parameter`). The second user decides where code
  goes, not what is built beforehand.
- **Why.** Three of six helper methods were one-line delegations (dexpace/morphic#195), four
  wrappers only supplied an index and swallowed diagnostics (dexpace/morphic#199), and a re-export
  gave one call two spellings and a false dependency (dexpace/morphic#1100). Test-only members were
  removed and are now refused (dexpace/morphic#1122).
- **Probe.** Each new function does more than call another, each new interface has two
  implementations or a test seam, each new option or parameter passes
  `references/design-rules.md#production-sets-each-parameter`, and the repository's architecture
  checks pass.

## Add an option or parameter only where production sets it to a value it uses
`production-sets-each-parameter`

- **Rule.** An option or parameter production passes only as nil, zero or a no-op, for tests alone
  to fill, is refused like a test-only function. A test may replace or wrap what production sets, as
  a test hook wrapping the production verifier does.
- **Why.** An architecture check counted a function's callers, not what they pass, so a parameter
  production handed nil passed it (dexpace/morphic#2359); a line grep for calls missed calls split
  over lines and calls through a function value (dexpace/morphic#2379).
- **Probe.** List each production call of the function through a call graph, calls through a
  function value included, and each production setting of the option: refused where each passes
  nil, zero or a no-op, or only tests set it.

## Add a declaration or branch only with the production code that uses it
`no-declaration-without-a-production-caller`

- **Rule.** Each function, override, option, parameter and branch a change adds has a production
  caller in it, or waits for the feature calling it, bar a guard
  `aidd:reviewing-prs/references/testing.md#guard-no-input-observes` keeps. One only tests call goes,
  with its test and any dependency only it reached; no documentation says the code calls what
  nothing calls. An issue or requirement asking for one excepts it, unless an issue records that the
  requirement only described code (dexpace/java-sdk#419).
- **Why.** Two helpers called only by tests made a core module ship a reflection library
  (dexpace/java-sdk#418); documentation said the pipeline calls a factory nothing calls
  (dexpace/java-sdk#365); no caller passes an owned executor, so the `close()` branch for one never
  runs (dexpace/java-sdk#393).
- **Probe.** For each added name, `git grep -n -w '<name>'` over production sources prints more than
  its declaration.

## Weigh a maintained tool's feature before a hand-rolled mechanism
`maintained-mechanism-first`

- **Rule.** Before adding or growing a mechanism (a script, a prescribed command or pipeline, a CI
  step, a Makefile target, custom checker code), name the maintained feature that could do the job:
  a tool flag, a repository script or binary feature, a linter entry or a CI check. Take it unless it
  cannot serve, and say why in the PR. Replace, never patch, a mechanism needing extra rounds for
  quoting, signals, word splitting or network state.
- **Why.** dexpace/morphic#1532 rejected a review-facts script, dexpace/morphic#1233 used a
  linter's forbidden-call entry over custom code, and dexpace/morphic#2292 replaced three drafted
  mechanisms with a test-timeout flag, a linter's merge-base mode and an existing script.
- **Probe.** The PR names the feature weighed; grep the diff for `perl -e`, `python3.* -c`, `xargs`
  and `while read` and hold each hit to that answer.

## A function crosses into another package only for a reason
`function-crosses-for-a-reason`

- **Rule.** A function one package hands another, as a field or a parameter, stays a function only
  for I/O, a policy the callee needs inside its logic but must not know, a live or lazily built
  query over changing state, a seam tests substitute, or a traversal or immediate callback. Any
  other becomes the data the caller holds, a named type with methods in the lowest package needing
  them. One that stays is a named type's method, so its construction names its implementation.
- **Why.** A merger relayed function fields its tests stubbed, one of them a map read in production
  and in its stub alike, where a map served both (dexpace/morphic#1477, dexpace/morphic#1486).
- **Probe.** Each function value the change hands another package is argued here.

## Bound the quantity the work grows with
`bound-the-product`

- **Rule.** A limit caps what the work grows with. Where cost is a product, such as depth times key
  length, count times size or references times what they reach, a bound per dimension leaves the
  product free: bound the product, or the steps or bytes spent, through the repository's budget
  type where it has one. A new recursion takes a bound too.
- **Why.** A 4 MB document of about 1,000 nodes a few hundred levels deep, inside every bound, made
  a compile peak at 8.2 GB, spelling each node's pointer with every key above it
  (dexpace/morphic#931).
- **Probe.** At a fixed input size, grow one dimension while shrinking the other, on `main` and the
  branch, as dexpace/morphic#931's table does, and take
  `references/design-rules.md#charge-each-part-to-its-cost`.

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

## Bound every process-lived map whose keys a remote party chooses
`bound-maps-keyed-by-remote-input`

- **Rule.** A map or set held for the life of the process (a singleton, a static, a shared
  instance) and keyed by header names, nonces, URLs or other input a server or caller chooses has a
  hard cap, and drains back under it in a loop after each insert, so concurrent inserts cannot
  leave it over.
- **Why.** Every response header name the logging saw was interned without bound
  (dexpace/java-sdk#302); a nonce map stayed over its cap after concurrent bursts until
  dexpace/java-sdk#8.
- **Probe.** List the process-lived maps and sets, and read each insert site for a cap; inserting
  more distinct remote keys than the cap, from several threads, leaves the size at the cap.

## Bound each buffer and loop that a caller's stream or a server's response sizes
`bound-what-callers-and-servers-size`

- **Rule.** A buffer filled from a caller's stream or a server's body holds at most a constant cap,
  never the length the caller or server declares: a mark-and-reset buffer marked at the declared
  length grows to it. A loop a server advances stops when the server stops advancing, as on a
  repeated cursor or link, or at a finite cap.
- **Why.** Body logging buffered whole bodies until dexpace/java-sdk#13 capped the preview; a body
  built over a buffered stream buffers a whole upload in memory (dexpace/java-sdk#240); a server
  repeating one cursor pages forever under the default page cap (dexpace/java-sdk#321).
- **Probe.** Write a body larger than the cap from a stream whose buffer a test measures, and serve
  a pager one repeated next link: the buffer stays at the cap, and paging stops.

## Share one implementation only among sites that mean the same
`share-only-what-means-the-same`

- **Rule.** Before sites share one implementation, run them over one edge-case table and show they
  agree: the library reading each mirrors, what each reports, its bound, its failure. Share what
  agrees, in the lowest package its users may import; keep apart what differs by design, commenting
  why (`aidd:verifying-changes/references/derive-never-maintain.md#parallel-implementations-agree`).
  Sharing pays with two users in the tree and a form no harder to read than each copy; a planned
  user decides where code lives, not whether it is built.
- **Why.** Three scalar hoisters differed in three inputs, so one fix for missing constraints was
  made in each (dexpace/morphic#147, dexpace/morphic#834). Of five reference-cycle checks, one chain
  walk was owned once and two YAML guards stayed apart, as sharing would change what they report
  (dexpace/morphic#789).
- **Probe.** Diff every site's results over the shared table.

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

## A reused reader's fallback must suit its new caller's decision
`fallback-suits-the-decision`

- **Rule.** When a new caller reuses a reader, name the decision its fallback (its answer for what it
  does not read) was chosen for, and the caller's. Where the fallback is unsafe for the caller, the
  reader reports that it fell back, as a budget reports a cut, and the caller takes its own safe
  answer.
- **Why.** A reader answered "any instance" for what it skipped, which kept one diagnostic quiet;
  reused to type a merge (dexpace/morphic#1656), that answer let a composition of a reference beside
  a string type lower to a bare string past three review rounds (dexpace/morphic#1673).
- **Probe.** Through the new caller, run one input per construct the reader does not read
  (`references/design-rules.md#reused-reader-past-its-bound`), checking each answer against the
  source.

## Probe a reused reader past every bound it holds
`reused-reader-past-its-bound`

- **Rule.** A reader reused through a new caller is also run with an input at N and N+1 of every
  bound it holds, since its answer past the bound is a fallback chosen for its first caller.
- **Why.** Reusing a composition walk bounded at 64 types missed a 65-level hierarchy taking the
  base's description over the leaf's, through eight review rounds (dexpace/morphic#1977,
  dexpace/morphic#1983).
- **Probe.** Through the new caller, run inputs at N and N+1 of each bound the reader holds, and
  check each answer against the source.

## Keep code that needs no domain concept apart from the domain
`domain-free-code-lives-apart`

- **Rule.** Code needing no concept of the repository's domain, such as a bounded count, a panic
  barrier, a graph walk or a URL or pointer grammar, names no domain type and lives in a package
  named for what it does, never `utils`, `helpers` or `common`. It stays private to its first user
  until a second needs it, then moves down a layer under the repository's layering check. Generic
  means free of a domain it does not need, not parameterized for users it lacks.
- **Why.** A compiler's bounds were a dozen hand-written counters until one type counted them all
  (dexpace/morphic#785, dexpace/morphic#1140), and five panic barriers rendered what they caught
  each its own way until one barrier did (dexpace/morphic#1130).
- **Probe.** List the domain types each new declaration names; one naming none is a candidate.

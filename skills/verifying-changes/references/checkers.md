# Checks that reach what they claim

Source scanners, lint and architecture-test rules, and loaders. A check is evidence only for the
forms it can see, so each rule here is about widening what a check sees or proving how far it
reaches. The platform's `go-verifying-changes` skill, where the repository enables it, lists the
forms its language's checks must match.

## Key static source checks on every syntactic form, ideally the resolved type
`source-scanners-match-every-form`

- **Rule.** An AST or grep check over source matches every form the language and codebase use:
  each receiver kind, method values and method references, instantiated generic callees, functions
  passed as values, aliases, every selector base, every way to start concurrent work, every write
  form, every constructor of an identity type, and every spelling of an import, bar a spelling the
  formatter rewrites and the gate refuses. Plant them by
  `references/checkers.md#plant-each-form-by-each-route`.
- **Why.** Pins missed value receivers and method values, a grep audit both planted writes
  (dexpace/morphic#332, dexpace/morphic#837), a blank import hid a named one, a loop clause's
  assignment passed a check of assignments (dexpace/morphic#1233, dexpace/morphic#1252), and an
  analyzer meeting every form then listed missed a method expression and read an instantiated
  method call as a method value (dexpace/morphic#1447, dexpace/morphic#1549).

## Plant each form by each route a check follows to it
`plant-each-form-by-each-route`

- **Rule.** Cross each form `references/checkers.md#source-scanners-match-every-form` lists with
  each route the check follows to it: directly, through an alias, and inside another form, as a
  walk can stop early. Plant every sibling a branch lists, not one taken for the rest. Key on the
  type checker over selectors. Where the plants may stop is
  `references/mutation.md#plants-stop-at-a-held-grid`.
- **Why.** A fixture planted `delete`, `clear`, `copy` and `append` directly and only `delete`
  through an alias, so a mutant stopping the other three through an alias passed it, as did one
  dropping arrays from the ranged types (dexpace/morphic#1447, dexpace/morphic#1586).
- **Probe.** In a scratch package each cell's plant draws a finding, and removing the check's
  handling of one route reddens that route's plants.

## A guard on how a value is built must see what undoes the build
`build-guards-see-later-writes`

- **Rule.** A source check guarding how a value is built also matches a later write that resets what
  the build set, the forbidden value in each argument of an append or other variadic call, and a
  composite literal with an elided type.
- **Why.** A guard on how a command is built passed each of these in turn; a process library keeps
  an environment key's last occurrence, so appending the parent's environment after the build hands
  its values back (dexpace/morphic#1233).
- **Probe.** Plant the forbidden value after the build and in every argument position, and confirm
  each reddens.

## Identify code with the type checker, never by name strings
`resolve-symbols-semantically`

- **Rule.** Match functions and packages by the type checker's object identity and the file's own
  import declarations (aliases included), and measure structure (call cycles, method counts) with a
  parser, cross-checked by a second method.
- **Why.** Name-string matching missed aliased imports and flagged unrelated packages, and a regular
  expression roughly doubled a mutual-recursion count and sized a plan on it (dexpace/morphic#801,
  dexpace/morphic#203).
- **Probe.** Add an aliased import and an unrelated same-named package to the guard's fixtures;
  recompute any reported metric with the parser or type checker and compare.

## Match audit paths exactly, and plant a sibling to prove it
`archtest-rules-reach-exactly`

- **Rule.** An allowlist or skip rule matches full paths exactly unless a wildcard is written, and
  every in-module import, fixtures under an audited tree included, is part of the graph the rules
  must cover.
- **Why.** A segment-prefix match let a planted sibling of an allowed package pass under its
  allowlist entry, a basename skip left nested directories audited by nothing, and a fixture's
  sibling import was missing from the allowlist (dexpace/morphic#182).
- **Probe.** Plant a forbidden import from a package sharing the allowed prefix, a same-named
  directory at another depth, and a fixture importing a sibling; run the architecture test and
  confirm each reddens.

## Fail when a loader or parser reads less than it was asked to
`loaders-fail-when-they-read-less`

- **Rule.** A source loader, package loader or document parser errors when its result is smaller
  than its input: a pattern matching nothing, a build-excluded file, a test-only package, a line it
  cannot place. A reader of a format reads every spelling the format admits, such as tilde and
  backtick fences and tables without outer pipes in Markdown.
- **Why.** Checkers reported clean on code they never saw, and a matrix reader dropped every row
  below an unexpected line (dexpace/morphic#837, dexpace/morphic#342).
- **Probe.** Feed the loader a pattern matching nothing, a build-tagged file, a test-only package
  and a malformed line mid-table, and assert each errors rather than returning less.

## A count over a whole-program analysis takes a fixed input set
`analysis-input-is-fixed`

- **Rule.** A check counting over a whole-program analysis takes an input set the program
  determines, such as the functions reachable from fixed roots, never one a library derives from map
  order. Root a check over production code where production starts: each binary's entry point and
  the API kept for a caller to come, never a function only tests call.
- **Why.** A library's set of all functions, built from map order, gave 45,411 to 45,638 on
  successive calls, and a call graph rooted at every declared function credited
  a test-only helper with seven calls no binary makes (dexpace/morphic#1504).
- **Probe.** Run it four times on one program and once on several builds, and compare the input
  set's size and a digest of the result; then diff the result against one rooted at production's
  entries alone.

## Validate a source-reading checker against history
`history-sweep`

- **Rule.** A new check that reads the source (a shape description, a declaration scan) is run,
  built from the branch, at each past commit that changed what it reads: its working directory in a
  detached worktree at that commit. It must change exactly where history did. For a check reading
  all production source, which nearly every commit changes, run it where a diff holds the construct
  it reads (`git log --first-parent -G '<construct>' --format=%h origin/main -- '<source glob>'`),
  plus a sample the report calls one.
- **Why.** A shape describer changed at every version bump and at no refactor, and found one
  unbumped shape change (dexpace/morphic#985). A lint rule over every package met 398 first-parent
  commits, and its review sampled five with no rule saying how to choose (dexpace/morphic#1447,
  dexpace/morphic#1550).

## A new gate target, CI step or check flag draws a finding planted for it
`gate-target-draws-a-plant`

- **Rule.** A new gate target, CI step or flag turning a check on carries a planted finding it must
  report (probing real external tools by `references/claims.md#probe-the-real-external-tool`), and
  the gate fails when it does not report it. A target that runs and passes looks the same whether
  or not its tool is on and meets the defect.
- **Why.** A race target ran the race detector over a listed set of packages with no plant, so
  dropping the flag or merging coverage back into it left the gate green until a planted race was
  added (dexpace/morphic#1346).
- **Probe.** Remove the flag, or empty the target's input: the gate goes red.

## A probe of a lint rule lists every finding
`lint-probe-lists-every-finding`

- **Rule.** Run a lint rule's probe with the linter's caps on repeated findings turned off: a linter
  that reports a few findings of one text or one rule and says nothing of the rest reads planted
  lines it caught as missed. A gate that keeps the caps can show more findings once the first are
  fixed.
- **Why.** Five planted lines drew three findings by default and five with the cap off
  (dexpace/morphic#1473); sixty planted calls drew fifty findings with one cap off and sixty with
  both (dexpace/morphic#1522).
- **Probe.** Over more planted lines than either cap, the probe reports one finding per line.

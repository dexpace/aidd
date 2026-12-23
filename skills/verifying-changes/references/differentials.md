# Differentials and controls

A comparison is evidence only when it could have come out the other way. `<differential>` is the
repository's tool running a build of a base and of the head over a corpus and printing each side's
exit codes and each input whose output differs, where it has one, and `<harness>` its runner of
oracles over one input. Read the exit codes before taking agreement for a pass: inputs that fail
alike on both sides agree, and an input neither build compiled says nothing. These rules decide
whether the answer means anything.

## A probe that passes on main did not reach the defect
`main-control`

- **Rule.** Run every probe on `main` too and keep only those that fail there. A "main does the
  same" sentence is a claim about `main`: probe it.
- **Why.** A batch of order probes passed on both builds because hint composition resets at property
  keys (dexpace/morphic#561). A commit's claim about `main` held for the cyclic case only
  (dexpace/morphic#763).

## A differential also needs a planted-defect control
`planted-control`

- **Rule.** Before trusting "identical to main", run a build with the fix deliberately broken. It
  must differ (for spelling or equivalence claims, take
  `references/differentials.md#transform-differential`).
- **Why.** All 40 generated documents agreed with `main` and with a broken fix, because none held
  the shape that differs (dexpace/morphic#772).

## A differential is as wide as its input generator
`generator-width`

- **Rule.** List the read paths and spellings the claim covers and make the generator write each
  one: positions past a reference and past a definition that is only one, aliases, merge keys, empty
  keys, a scalar the parser types as no string (a plain date, a binary or local tag), every position kind, both declaration orders, wide inputs as well as deep ones. Assert a
  floor on what was exercised.
- **Why.** A corpus differential never read through a reference (dexpace/morphic#774). A generator
  without empty keys missed 69 regressions (dexpace/morphic#946). A corpus with no `+` in any
  fragment reached nothing (dexpace/morphic#933). Grids writing no plain date left two defects for a
  later probe (dexpace/morphic#1226). A conjunct walk missed a two-hop chain (dexpace/morphic#2372).
- **Probe.** Count the positions passed and the answers given, not only the inputs.

## Nest a feedback construct at least two levels in its generator
`generator-nests-a-feedback`

- **Rule.** For a change whose output is again its input (a fold reading folded members, a pass
  reading a pass's output), the generator nests the construct at least two levels. Hold the result
  to an answer computed outside the code where the domain has one, such as an intersection of value
  sets.
- **Why.** Fourteen rounds of pair generators missed two defects in a fold of a fold; a nested
  generator found both on its first run (842 against 5 mismatches over 400 seeds)
  (dexpace/morphic#1977, dexpace/morphic#2014).
- **Probe.** Plant a defect in the second level alone; the generator reports it.

## Try a change to what an oracle forgives on a generator someone else wrote
`oracle-change-meets-another-generator`

- **Rule.** A change to what an oracle forgives is tried on inputs from a generator its author did
  not write: a generator written beside the oracle shares the author's model of what should be
  forgiven.
- **Why.** A sequence-order oracle passed its own tests and generators while a second generator
  found two false findings on valid documents (dexpace/morphic#2098, dexpace/morphic#2129).
- **Probe.** Name the second generator and its findings in the report.

## Hold each shape a generator leaves out to what admits the input
`generator-exclusions-are-claims`

- **Rule.** Each shape a generator leaves out claims that no valid input takes it. Check that claim
  against what admits the input, the format's grammar or the parser, never against a comment in the
  code under test, which shares the blind spot the generator would then inherit.
- **Why.** A review's generator wrote no alias to an ancestor because a comment said none could
  reach the code, and an input from another change did (dexpace/morphic#1508,
  dexpace/morphic#1538).
- **Probe.** The report lists each shape left out beside the grammar or parser behaviour that rules
  it out.

## Judge a rewrite's output by its consumer's reader
`judge-a-rewrite-by-its-consumer`

- **Rule.** Judge a rewrite's output by its consumer's reader, never only by parsing with the
  library that wrote it: for an oracle's re-encoding, run the rewritten output through the code and
  compare it against running the source.
- **Why.** Sweeping 673,680 re-encodings with the writing library missed a literal block scalar
  ending in raw U+2029, causing 192 false order findings (dexpace/morphic#2179,
  dexpace/morphic#2279).
- **Probe.** Plant a value the writer's library and the consumer read differently (a literal block
  scalar ending in raw U+2029); the check reports it.

## Probe the join, not only the output
`invariant-probe`

- **Rule.** Where two computations of positions must agree, assert the agreement for every object
  over the corpora, and keep the probe as a test.
- **Why.** A corpus differential was identical on 2,460 runs while a join probe found a reference
  end the binder could not place; the probe became a test (dexpace/morphic#1016).

## Plant every field a replaced whole-value comparison read
`structured-key-plants-every-field`

- **Rule.** A structured key built from chosen fields replacing a whole-value comparison drops
  every field it does not name. Plant a difference in each field the replaced comparison read and
  confirm the comparison fails for each.
- **Why.** A sequence-order oracle keyed conflict reports on member and lost place alone, passing a
  planted report whose severity differed between orders (dexpace/morphic#2098,
  dexpace/morphic#2129).
- **Probe.** List each field the old comparison read, plant a mismatch in each alone, and watch the
  test fail.

## Use a transform differential for spelling and equivalence claims
`transform-differential`

- **Rule.** For a fix about how a character in keys or references is read, rename every key once
  with the suffix `+Q` and once with `_Q`, run both, map one onto the other and compare. For "X is
  the whole change", apply the expected rule to `main`'s output and require equality with the
  branch.
- **Why.** The rename oracle found error text leaking a respelled form after a byte-identical corpus
  check had reached nothing (dexpace/morphic#933). A transform differential showed docs moving
  rather than lost (dexpace/morphic#728).

## Check a refusal change against main and a build with the refusal off
`three-build`

- **Rule.** For a change to what is refused, run each generated input through `main`, the branch,
  and the branch with the refusal planted off (classifying crashes by
  `references/differentials.md#crash-oracle-text`). Require: a branch crash implies a `main` crash;
  a clean `main` run implies a clean branch run; a branch-only refusal fails in the no-refusal
  build.
- **Why.** It found crashes `main` had and a draft refusal of a clean document
  (dexpace/morphic#946).

## A crash oracle reads the crash, not the exit status
`crash-oracle-text`

- **Rule.** Classify a subprocess crash by its output (`fatal error: stack overflow`, the exception's
  name), never by an exit status alone, which other crashes also give.
- **Why.** Every panic exits with the status a stack overflow gives, so an oracle reading the status
  alone recorded any panic as the overflow it looked for; the oracle reads its child's output
  instead (dexpace/morphic#942).

## Compare outputs, targets and diagnostics as a multiset in a two-order test
`two-order-diagnostics`

- **Rule.** In a two-order test, compare outputs order-invariantly and diagnostics as a sorted
  multiset keyed on every field but the message, which may list keywords in source order: severity,
  code, pointer, whether a position is set, node, source and each related entry
  (`references/differentials.md#structured-key-plants-every-field`). Compare what each operation
  targets too.
- **Why.** Diagnostics append in walk order, which the permutation changes (dexpace/morphic#808). A
  types-only diff missed a reference that took a type already interned at its pointer
  (dexpace/morphic#591).

## A clean order oracle says nothing of what it forgives or never permutes
`order-oracle-reads-what-it-compares`

- **Rule.** Before trusting a clean order oracle, read what it forgives and what it permutes: an
  oracle permuting mappings alone, or each listed sequence once at the default limits, leaves an
  order dependence among a listed collection's elements, in a message, in another sequence or order,
  or at another limit to a two-order diff of its own, however many inputs reach the sweep.
- **Why.** With a list held only on operations left unread, the oracle passed an input whose two
  headers lower in opposite orders (dexpace/morphic#1166, dexpace/morphic#684); sorting every list
  of examples passed a schema whose examples lowered reversed in one order (dexpace/morphic#1818),
  and a verdict at another limit turned on order (dexpace/morphic#1519).
- **Probe.** Plant an order dependence in the fact and see whether the oracle reddens.

## An oracle that declines an input asked it nothing
`order-oracle-errors`

- **Rule.** Before claiming an oracle covered an input, read its verdict: the declined column or
  verdict `<harness>` prints. An oracle with nothing to compare declines, by reason, such as a
  refusal's round trip or an input writing a key twice for an order oracle, and a crash leaves every
  later oracle not reached.
- **Why.** Order-dependent inputs hid behind their errors while the sweep stopped at the first one
  (dexpace/morphic#917, dexpace/morphic#685), and the order oracle reported ok on every input using
  an anchor it could not permute (dexpace/morphic#403).
- **Probe.** `<harness>` on the input, reading the row of the oracle in question.

## Charge a budget for a memoized result each walk reuses, or show the verdict order-free
`memo-across-charged-walks`

- **Rule.** Where a walk charged to a budget reuses a result another walk memoized, the memo records
  what reading it spent and charges that to each reuse, since a reuse charging nothing lets whether
  a walk runs out turn on which walk read first. Otherwise the change shows one verdict by
  `aidd:reviewing-prs/references/determinism.md#two-orders-at-every-limit`, at the first reader's
  spend and one below it.
- **Why.** The order oracle passes a charge turning on order at default budgets
  (dexpace/morphic#1519), and a memo reused across charged walks is one such charge
  (dexpace/morphic#2348).
- **Probe.** Two readers of one memoized target, the first set near its budget: run both orders at
  the first reader's spend and one below it, and diff the outputs and diagnostics.

## Re-run I/O against a server whose answers change
`flaky-io`

- **Rule.** When a design re-runs I/O (a retry, a second pass), probe it with a handler that fails
  once and then succeeds, and with one whose content changes. Then force every run in the suite
  through the second pass.
- **Why.** A deterministic test server answers alike, so "reaches no document the first pass did
  not" hid a false internal fault (dexpace/morphic#562).

## Ask the library rather than restating it
`ask-the-library`

- **Rule.** Test a helper documented "as the library reads it" against the library's own dispatch
  point, row by row, and plant the nearest plausible wrong grammar.
- **Why.** A hand-written index-grammar table agreed with a mutant bounded by an integer parse
  (dexpace/morphic#834). Swapping a copy for the library call left wrong call sites alive
  (dexpace/morphic#835).

## A change to the command line needs an argv differential
`argv-differential`

- **Rule.** A corpus differential runs one subcommand with one set of flags on both builds, so it
  cannot see a change to argument parsing, help or another subcommand. For a change to the command
  line, run both builds over every spelling the command's reference documents and each misuse class
  (no operand, an unknown flag, conflicting flags, a stray `--`, a one-dash long flag), and read
  stdout, stderr and the exit code against the documented exit codes.
- **Why.** Moving a command line onto a framework turned `<bin> -- compile <file>`, which had
  compiled, into help with exit 0: a success that wrote nothing, invisible to a sweep
  (dexpace/morphic#815).
- **Probe.** `<bin> <args> > out 2> err; echo $?` for each invocation on each build, then `diff` the
  two transcripts.

## A sweep reaches only the stages its flags run
`sweep-reaches-the-changed-stage`

- **Rule.** A differential runs the stages its flags turn on, so a change to a stage a flag turns on,
  such as a verifier a plain run skips, sweeps with that flag. Its planted control
  (`references/differentials.md#planted-control`) shows the sweep reaches the change.
- **Why.** A plant making a verifier report one violation for every document drew no difference from
  a sweep with no flag, and a failure on four inputs with the verifying flag
  (dexpace/morphic#1513, dexpace/morphic#1553).
- **Probe.** The planted control's sweep, with the flag, lists a difference.

## A real-world corpus guards against regressions; it does not prove a fix
`corpus-is-a-guard`

- **Rule.** Sweep every corpus you have (or settle a change to no shipped code with identical builds,
  and check joins by `references/differentials.md#invariant-probe`), but show that a fix works with
  inputs that spell the case.
- **Why.** About two thousand real inputs were identical on `main` and a fixing branch, because a
  few dozen wrote the construct at all (dexpace/morphic#781).

## Sweep a change built on an unmerged one against that change's head too
`sweep-against-the-unmerged-base`

- **Rule.** A change built on another not yet merged, as a commit on a branch's earlier commits or a
  stacked branch is, also sweeps with that change's head as the base. It claims as its own only what
  that sweep lists, and quotes the sweep against `main` as the two together.
- **Why.** Against the branch's earlier base a change listed 68 differing inputs, two newly exiting
  1; against the unmerged change beneath it, 62, and both exits were that change's
  (dexpace/morphic#2369).
- **Probe.** `<differential>` with the unmerged head as its base lists each input the PR body claims
  as the change's own; one it omits is the unmerged change's.

## Prove the instrument reached its target before reading its result
`validate-the-instrument-first`

- **Rule.** An empty, passing or "identical" result counts only if the check reached the input. Run
  each verifier, command and differential once against a known positive. Beside any "identical", "0
  differ" or "none found", report the exit codes on each side, the bytes of output, the files parsed
  and the positive control's hit. A transform oracle re-parses its rewritten input through its
  consumer (`references/differentials.md#judge-a-rewrite-by-its-consumer`) before blaming the code.
- **Why.** A verifier was wired into CI and never met the output it checked; an invalid flag made
  every run exit 2, so a sweep read "identical"; a missing parser, relative paths and a missing
  `timeout` each produced a false zero (dexpace/morphic#135, dexpace/morphic#200,
  dexpace/morphic#566, dexpace/morphic#591, dexpace/morphic#592, dexpace/morphic#933,
  dexpace/morphic#1032).

# Differentials and controls

A comparison is evidence only when it could have come out the other way. A **differential** runs a
build of the base and one of the head over the same inputs, printing each side's exit codes and each
input whose output differs; `<differential>` is the repository's tool for it, where it has one. Read
the exit codes before taking agreement for a pass: inputs that fail alike on both sides agree, and
an input neither build compiled says nothing. These rules decide whether the answer means anything.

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
  must differ.
- **Why.** All 40 generated documents agreed with `main` and with a broken fix, because none held
  the shape that differs (dexpace/morphic#772).

## A crash oracle reads the crash, not the exit status
`crash-oracle-text`

- **Rule.** Classify a subprocess crash by its output (`fatal error: stack overflow`, the exception's
  name), never by an exit status alone, which other crashes also give.
- **Why.** Every panic exits with the status a stack overflow gives, so an oracle reading the status
  alone recorded any panic as the overflow it looked for; the oracle reads its child's output
  instead (dexpace/morphic#942).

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
  and the positive control's hit.
- **Why.** A verifier was wired into CI and never met the output it checked; an invalid flag made
  every run exit 2, so a sweep read "identical"; a missing parser, relative paths and a missing
  `timeout` each produced a false zero (dexpace/morphic#135, dexpace/morphic#200,
  dexpace/morphic#566, dexpace/morphic#591, dexpace/morphic#592, dexpace/morphic#933,
  dexpace/morphic#1032).

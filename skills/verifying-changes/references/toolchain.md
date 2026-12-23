# Toolchain and machine behaviour that misleads probes

A run answers for the tasks it ran, on the machine it ran on. `<gate>` is the repository's gate
command. The platform's `go-verifying-changes` or `jvm-verifying-changes` skill, where the
repository enables one, holds its build tool's own traps.

## Run the whole gate on the final head before calling a change done
`build-before-done`

- **Rule.** Before calling a change done, run `<gate>` on its final head, or read CI's run of it
  there: a run scoped to one package or module skips the steps only the whole gate runs, such as an
  aggregate coverage floor or a check consuming every module, and a test run passing is not the
  coverage gate passing. Where a step cannot run here, the PR's Test plan names it.
- **Why.** Only the whole build's shrunk-consumer run caught keep rules stripping what a static
  initializer reads (dexpace/java-sdk#106); a body named the root build it skipped
  (dexpace/java-sdk#156); end-to-end tests covered a helper's every branch and the coverage gate
  still failed (dexpace/morphic#1065).
- **Probe.** The build tool's dry run of the scoped command lists no aggregate step the whole
  `<gate>` lists.

## Disable a gate only under the condition that breaks it, then run it
`gate-off-only-where-it-breaks`

- **Rule.** A build change that disables or rewires a gate (a linter, an API check, a coverage
  floor) conditions the disable on its cause, such as the runtime version a tool crashes on, keeps
  the gate reachable from the task the gate runs, and runs the gate on each module it covers under
  CI's runtime; a gate reporting itself skipped there is a finding.
- **Why.** A linter was off unconditionally on modules where the runtime CI uses runs it
  (dexpace/java-sdk#326), and a documented coverage floor was unreachable from the gate, with the
  linter off on a module the crash never affected (dexpace/java-sdk#8).
- **Probe.** Run the gate's task on each covered module under CI's runtime and read each task's
  outcome: none is skipped; with the disable deleted, it runs.

## Run long commands in the background with output in a file
`run-long-commands-in-the-background`

- **Rule.** Start any command that may run long in the background with output in a file, and read
  it once. Where a bound is wanted, use the tool's own timeout or limit flag, never a hand-rolled
  wrapper or polling loop. Never run a heavy compile beside a measured run on the same cores.
  Report an unfinished run by
  `aidd:reviewing-prs/references/rounds.md#unfinished-run-leaves-its-cell-unreached`.
- **Why.** A review waited 47 minutes and five hours in a loop while a harness wrote nothing, a
  `timeout 600` exiting 124 empty, and a heavy compile beside the harness passed 120 s against 10 s
  alone (dexpace/morphic#2201); hand-rolled wrappers were ruled out (dexpace/morphic#2292).
- **Probe.** Each long command names an output file and runs in the background or under its own
  flag; `grep -nE 'until |while .*sleep|perl -e'` over the round's commands is empty.

## A full disk or a removed cache reads as a failing build
`full-disk-reads-as-a-failure`

- **Rule.** Before trusting a failure, check the disk and the build cache: `no space left on device`,
  `disk quota exceeded` on a temporary directory, and an import or class that cannot load
  from a file under the build cache are the machine, not the change. Rerun with free disk and a
  build cache the run owns.
- **Why.** Mutants that compile read as build failures once a shared cache filled the disk
  (dexpace/morphic#1229), 16 of 20 failed to build while other work cleared the default cache
  (dexpace/morphic#1333), and tests failed on a full shared temporary directory
  (dexpace/morphic#1278).
- **Probe.** `df -h <cache>` beside the failure, and a grep of its log for the load failure.

## Tell a gate failure under load from one the change caused
`gate-failure-under-load`

- **Rule.** A timeout or wall-clock bound failing in a package the change does not touch, at a load
  average above the cores the run has, is load until a rerun says otherwise. Rerun each failed
  package alone with the gate's flags, pinned to a core count (`taskset -c` where it exists), then the steps the failure skipped, and report each run; a failure that
  holds there is real. Where reruns keep failing, take
  `references/toolchain.md#queue-gates-one-at-a-time`. Reruns never make the gate green, though a
  coverage run's profile still gives the coverage verdict.
- **Why.** Gates failed on load while several changes were built side by side, and a race run's
  profile gave the coverage verdict of a tree whose gate failed only on timeouts
  (dexpace/morphic#1248, dexpace/morphic#1347).
- **Probe.** `uptime` beside the failed package rerun alone.

## Run gates one at a time from a queue, not after a check
`queue-gates-one-at-a-time`

- **Rule.** Where gates under load keep failing, run them one at a time from one queue, such as a
  loop over the branches in one shell, from one checkout path with one private build cache. Never
  start one after checking `pgrep -f '<gate>'`: it matches any process whose command line holds
  those words, and a check before a start races another start.
- **Why.** Seven branches' gates failed repeatedly on timeouts side by side, and all seven exited 0
  run one at a time from one clean checkout sharing one private cache (dexpace/morphic#1248,
  dexpace/morphic#1347).
- **Probe.** `sh -c 'sleep 3; : run gate' & pgrep -lf 'run gate'` lists a shell running no gate.

## Stop a process by its own pid, never by a pattern
`stop-by-pid-not-pattern`

- **Rule.** Stop a process only by the pid it was started under (`$!`, or one the run printed),
  never by a pattern: `pkill -f` and `kill` over `pgrep -f` match every process whose command line
  holds the words, and `killall` every one of that name, other sessions' runs among them. A killed
  shell's children live on, so stop each by its own pid, listed first by
  `references/toolchain.md#list-a-run-by-descent`, and a plant run by
  `references/mutation.md#stop-a-plant-run`.
- **Why.** During one verification, a `pkill -f` naming a plant script matched every plant runner on
  the machine and may have stopped another run's plants (dexpace/morphic#1938).
- **Probe.** `sh -c 'sleep 3; : plant.py' & pgrep -lf plant.py` lists a shell running no plant;
  after `kill` of `sh -c 'sleep 30 & wait'`, `ps -o ppid= -p <the sleep>` prints 1.

## Freeze and list a run's processes before stopping it
`list-a-run-by-descent`

- **Rule.** Before stopping a run, freeze and list its processes at every depth, so none starts
  another: `kill -STOP <its pid>`, then
  `k() { for p in $(pgrep -P "$1"); do kill -STOP "$p"; echo "$p"; k "$p"; done; }; k <its pid>`.
  Then `kill -KILL` the run and each listed (a stopped process holds `TERM`), and see
  `ps -o pid=,comm= -p <them, comma-separated>` print nothing.
- **Why.** `pgrep -P` missed a `gtimeout` that `xargs` started, and a loop whose listed `gtimeout`
  was killed started another (dexpace/morphic#2379).
- **Probe.** With `k` defined, `bash -c 'echo 1 | xargs -I{} timeout 30 sleep 29' & sleep 1; kill -STOP $!; k $!`
  (on macOS, `gtimeout` from `coreutils`) prints three pids where `pgrep -P $!` prints one,
  `xargs`'s; end them by the Rule's `kill -KILL`, as they stay stopped.

## A script a non-interactive shell starts with `&` ignores SIGINT
`background-start-ignores-sigint`

- **Rule.** A script a non-interactive shell starts with `&` inherits SIGINT ignored, and bash
  cannot trap a signal it started ignoring, so an interrupt probe built that way reads alike with
  the script's `trap ... INT` removed. Start the target through GNU `env --default-signal=INT`, or a
  launcher resetting the signal, and show the probe bites by the same run with the trap removed.
- **Why.** Under `bash -c '... & wait'`, an `INT` trap never ran and a script without one survived
  the interrupt (dexpace/morphic#1382, dexpace/morphic#1604).
- **Probe.** `bash -c 'env --default-signal=INT bash -c "trap \"echo trapped\" INT; kill -INT \$\$" & wait'`
  prints `trapped`; without `env --default-signal=INT` it prints nothing (on macOS, `genv` from
  `coreutils`).

## Never test against a closed server's port
`closed-port`

- **Rule.** To pin how code passes a read failure through, fail a fake reader with a fixed error. To
  exercise a dial failure, dial port 0 (`http://127.0.0.1:0/`), which nothing can listen on.
- **Why.** Two dials of a freed port failed differently under the full suite's load, and another
  test could bind it in between (dexpace/morphic#1140).

## Spell a class in `git grep -E` the POSIX way, and control every zero
`git-grep-posix-classes`

- **Rule.** `git grep -E` reads the platform's regular expressions, where on macOS `\s`, `\w` and
  `\b` match nothing and raise no error, so a sweep built on them prints a clean zero. Spell a class
  `[[:space:]]` or `[[:alnum:]_]`, a word boundary by `git grep -w`, or use `git grep -P`, and read a
  zero only beside a control that must hit.
- **Why.** A sweep for a field's readers printed nothing and read as clean, and other sweeps
  reported no test named and an empty ID list, each from such a pattern (dexpace/morphic#1181,
  dexpace/morphic#1145).
- **Probe.** On macOS, `git grep -cE '^\s+return' -- <file>` prints nothing, and
  `git grep -cE '^[[:space:]]+return' -- <file>` prints a count.

## Filter test output through grep -a
`grep-test-output-as-text`

- **Rule.** Filter a test run's output, piped or in a file, with `grep -a`: macOS BSD grep (from its
  first read) and GNU grep treat input holding a NUL as binary, suppressing matching lines and
  printing `Binary file (standard input) matches` (macOS) or
  `grep: (standard input): binary file matches` (Linux) while exiting 0. `-c` and `-q` work either
  way. Under `-v` on macOS, a NUL can land past the first read and hide nothing, so one clean run
  clears no filter.
- **Why.** A filter for failure and pass lines printed none when a failure message held a NUL
  (dexpace/morphic#2383).
- **Probe.** On a scratch test failing with a message holding `\x00`, piping the run to
  `/usr/bin/grep -E '<failure line pattern>'` prints the binary-file notice and exits 0; `-a`
  prints the failure.

## Diff sorted sets in one collation
`one-collation-for-sort-and-comm`

- **Rule.** `comm` and `join` merge by the locale's collation, so input sorted otherwise, as a
  language's byte sort and `git` sort, reads a line both sides hold as held by one. Sort both inputs
  with `LC_ALL=C sort`, run `LC_ALL=C comm`, print each side's line count, and grep a reported line
  in the other file before believing it.
- **Why.** A diff of two call-graph dumps sorted by bytes reported 31 edges removed; under
  `LC_ALL=C` none was, and 39 were added (dexpace/morphic#826).
- **Probe.** Where `en_US.UTF-8` is installed,
  `printf 'B\na\n' > x; printf 'a\n' > y; LC_ALL=en_US.UTF-8 comm -13 x y` prints `a`, and
  `LC_ALL=C comm -13 x y` prints nothing.

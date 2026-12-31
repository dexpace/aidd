# What a Gradle run says

A Gradle run answers for the tasks it ran, on the JDK it ran on. Each rule narrows one of
`aidd:verifying-changes/references/mutation.md` or
`aidd:verifying-changes/references/toolchain.md`. A repository built by Maven skips this file.

## Read a Gradle kill from a FAILED test line, on a rerun task
`gradle-lines-that-are-no-verdict`

- **Rule.** Run each verdict as `./gradlew :<module>:test --tests '<FQCN>' --rerun`, since an
  up-to-date or cached test task runs nothing. A kill is a `<Class> > <test> FAILED` line from a
  mutant that compiled. A compile error (javac's `error:` or Kotlin's `e:`),
  `No tests found for given includes`, a task failing before the test task ran, and a run a limit
  ended (`aidd:verifying-changes/references/mutation.md#run-a-limit-or-a-stray-panic-ended`) are no
  verdict.
- **Why.** Unused variables and imports turned mutants into build failures, read as "not caught"
  (dexpace/morphic#321, dexpace/morphic#322) and as "killed" with no failure listed
  (dexpace/morphic#1100); a `timeout` on a hanging test exited 124, printing no failure
  (dexpace/morphic#1585).
- **Probe.** Plant `Thread.sleep(60_000)` in a test of `<FQCN>`:
  `timeout 5 ./gradlew :<module>:test --tests '<FQCN>' --rerun; echo $?` prints 124 and names no
  test.

## Count a clean run from its JUnit report
`junit-report-counts-the-run`

- **Rule.** A clean baseline or control passes only where its JUnit report counts a test: the run
  exits 0 and `<module>/build/test-results/test/TEST-<FQCN>.xml` holds `tests` above 0 and
  `failures="0"` (`aidd:verifying-changes/references/mutation.md#mutation-controls`). A kill read
  from a report names the failing method and an assertion's message, not an exception thrown before
  it (`aidd:verifying-changes/references/mutation.md#mutation-crash-kill`).
- **Why.** A quoting slip made the test command match nothing, so every mutant read as killed
  (dexpace/morphic#591), and a crash before the assertion hid whether the pinning test pinned
  (dexpace/morphic#737).
- **Probe.** On the clean tree, the report of the run holds `tests` above 0 and `failures="0"`; on
  the plant, its `<failure>` names the assertion.

## A module's own build skips the root project's tasks
`module-build-skips-root-tasks`

- **Rule.** `./gradlew :<module>:build` runs that module's tasks alone, skipping root-project tasks
  such as an aggregate coverage verification and test-only modules that consume the published ones,
  such as a shrunk-consumer run. Before calling a change done, run the root `./gradlew build`, or
  the scope the repository names where it cannot run offline, and name in the Test plan each task
  the run skipped
  (`aidd:verifying-changes/references/toolchain.md#build-before-done`).
- **Why.** Only a shrunk-consumer run in the root build caught keep rules stripping annotation enums
  a static initializer reads; no module's own build shrinks (dexpace/java-sdk#106). A body named the
  root build it skipped (dexpace/java-sdk#156).
- **Probe.** `./gradlew :<module>:build --dry-run` lists no root `:koverVerify` or consumer module's
  task, which `./gradlew build --dry-run` lists.

## Read a gate's outcome on Gradle's plain console
`gradle-plain-console-shows-skipped`

- **Rule.** A build-script change that disables or rewires a gate (detekt, ktlint, `apiCheck`, a
  Kover floor) conditions the disable on its cause, such as
  `JavaVersion.current() >= JavaVersion.VERSION_25` for a tool crashing there, and keeps the gate
  reachable from `check`. Run the gate on each module it covers under CI's JDK with
  `--console=plain`, which prints the `SKIPPED` a terminal's rich console hides; a `SKIPPED` gate is
  a finding (`aidd:verifying-changes/references/toolchain.md#gate-off-only-where-it-breaks`).
- **Why.** Detekt was off unconditionally on modules JDK 21 runs it on (dexpace/java-sdk#326), and a
  documented coverage floor was unreachable from `check`, with detekt off on a module the crash
  never affected (dexpace/java-sdk#8).
- **Probe.** `./gradlew :<module>:detekt --console=plain` under CI's JDK prints the task with no
  `SKIPPED`; with the disabling block deleted, it runs and reports.

# Planting defects under Gradle

What a Gradle test run prints for a plant. Each rule narrows one of
`aidd:verifying-changes/references/mutation.md`.

## Read a Gradle kill from a FAILED test line, on a rerun task
`gradle-lines-that-are-no-verdict`

- **Rule.** Run each verdict as `./gradlew :<module>:test --tests '<FQCN>' --rerun`, since an
  up-to-date or cached test task runs nothing. A kill is a `<Class> > <test> FAILED` line from a
  mutant that compiled. A compile error (an `e:` line), `No tests found for given includes`, a task
  failing before the test task ran, and a run an outer `timeout` ended (exit 124 or 137) are no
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

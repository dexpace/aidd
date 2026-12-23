---
name: jvm-verifying-changes
description: "Use when verifying a change to Kotlin or Java code built by Gradle, beside aidd:verifying-changes: planting a defect and reading a Gradle test run as a verdict, checking a class's bytecode target, coverage per class, a JDK-gated branch, a gate a build script disables, a Jackson adapter, a test's waits, or a Java sample in a doc."
---

# Verifying JVM changes

`aidd:verifying-changes` holds the method; this skill holds what Gradle, the JDK, JUnit and Jackson
do to it. The repository's own `CLAUDE.md`, `AGENTS.md` and skills come first.

## What the repository supplies

- `<module>` and `<FQCN>`: the Gradle module and the test class a run names.
- The scope of `./gradlew build` it accepts offline or without a JDK it provisions.
- Each module's Java target, and the JDKs its test tasks run on.
- Its failsafe wait for tests, and its convention for an interrupted blocking call.

## Claim → probe

| Claim | Probe |
|---|---|
| test T catches defect D | plant D by `aidd:verifying-changes/references/mutation.md#plant-in-a-throwaway-worktree`; `./gradlew :<module>:test --tests '<FQCN>' --rerun` prints T `FAILED` (`references/mutation.md#gradle-lines-that-are-no-verdict`), and the clean run's report counts its tests (`references/mutation.md#junit-report-counts-the-run`) |
| a module targets Java N | `javap -v -cp <module>/build/classes/kotlin/main <class>` prints `major version: 52` for Java 8, 55 for 11, 65 for 21 |
| covered | each changed class in the per-class coverage report (`./gradlew koverHtmlReport` under Kover), not the aggregate floor |
| an interrupt is honoured | a test interrupts the thread blocked in the call and asserts the interrupt flag and the exception the repository's convention names |
| a cancel reaches the work | cancel the returned future and assert the native call stopped (`aidd-jvm:jvm-designing-code/references/design-rules.md#cancel-reaches-the-work`) |
| a JDK-gated branch works | `references/toolchain.md#jdk-gated-branch-runs-in-a-test` |
| a gate ran | `--console=plain` shows no `SKIPPED` (`references/toolchain.md#gradle-plain-console-shows-skipped`) |
| done | the root `./gradlew build` on the final head (`references/toolchain.md#module-build-skips-root-tasks`) |

## Habits

- Iterate with `./gradlew :<module>:test --tests '<FQCN>'` on the touched modules; read a verdict
  only from a `--rerun`.
- Read each test's outcome in its JUnit report, not the task's status.

## References

- `references/mutation.md`: Gradle test verdicts and JUnit reports.
- `references/toolchain.md`: a module's build against the root's, disabled gates and the plain
  console, JDK-gated branches.
- `references/tests-that-bite.md`: Jackson adapter routes, bounded waits.
- `references/claims.md`: Java samples in docs.

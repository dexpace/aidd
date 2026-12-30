---
name: jvm-verifying-changes
description: "Use when verifying a change to Java or Kotlin code, beside aidd:verifying-changes: planting a defect and reading a Gradle or Maven test run as a verdict, running one module of several, checking that a new test ran, a class's bytecode target, coverage per class, a JDK-gated branch, a gate a build script disables, a Jackson adapter, or a test's waits."
---

# Verifying JVM changes

`aidd:verifying-changes` holds the method; this skill holds what the build tool, the JDK, JUnit and
Jackson do to it. Read `references/gradle.md` or `references/maven.md`, whichever the repository
builds with, and not the other. The repository's own `CLAUDE.md`, `AGENTS.md` and skills come first.

## What the repository supplies

- `<gate>`: its whole build. Without one named, `./gradlew build` or `mvn verify` at the root, with
  the wrapper (`./mvnw`) where it has one.
- `<module>` and `<FQCN>`: the module and the test class a run names. In a build of one module, leave
  out `:<module>`, or `-pl <module>`.
- The JDKs its tests run on. Without a list, those its CI configuration sets up.
- Its longest wait in a test. Without a rule, 30 seconds.

## Claim → probe

| Claim | Probe |
|---|---|
| test T catches defect D | plant D by `aidd:verifying-changes/references/mutation.md#plant-in-a-throwaway-worktree`; Gradle's lines by `references/gradle.md#gradle-lines-that-are-no-verdict`, Maven's by `references/maven.md#maven-lines-that-are-no-verdict` |
| the new test ran | `references/tests-that-bite.md#new-test-appears-in-the-report` |
| one module's run saw another's change | Gradle builds it; Maven only by `references/maven.md#module-run-builds-its-siblings` |
| a module runs on JDK N | `aidd-jvm:jvm-reviewing-prs/references/jvm-angles.md#class-files-at-the-modules-target` |
| covered | each changed class in the per-class report, JaCoCo's or Kover's, not the aggregate floor |
| an interrupt is honoured | a test interrupts the thread blocked in the call and asserts the flag and the failure the contract names |
| a cancel reaches the work | `aidd-jvm:jvm-designing-code/references/design-rules.md#cancel-reaches-the-work` |
| a JDK-gated branch works | `references/tests-that-bite.md#jdk-gated-branch-runs-in-a-test` |
| a gate ran | `references/gradle.md#gradle-plain-console-shows-skipped`, `references/maven.md#verify-is-the-gate` |
| done | `<gate>` on the final head |

## References

- `references/gradle.md`: Gradle's test verdicts and reports, a module's build against the root's,
  disabled gates.
- `references/maven.md`: Maven's test verdicts and reports, one module of several, phases.
- `references/tests-that-bite.md`: tests that never run, JDK-gated branches, bounded waits, Jackson
  adapters.

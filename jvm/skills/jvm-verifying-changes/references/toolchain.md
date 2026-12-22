# Gradle and JDK behaviour that misleads a check

A scoped Gradle run answers for the tasks it ran, on the JDK it ran on. Each rule narrows one of
`aidd:verifying-changes/references/toolchain.md`.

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

## Run a branch the runtime JDK gates in a test on a JDK that takes it
`jdk-gated-branch-runs-in-a-test`

- **Rule.** A branch taken only on some JDKs, such as `client as? AutoCloseable` taking
  `HttpClient.close()` on 21 and later, runs in a test task on a JDK that takes it: a test task with
  a second `javaLauncher`, or a run on a second launcher by hand that the PR names.
- **Why.** A transport's `close()` calls `HttpClient.close()` on JDK 21 and later, which waits for
  open response bodies; the module's tests ran only on JDK 11, so the hang ran in no test
  (dexpace/java-sdk#242).
- **Probe.** `git grep -n -E '(as\?[[:space:]]*\(?|(^|[^[:alnum:]_])is[[:space:]]+\(?|instanceof[[:space:]]+(final[[:space:]]+)?)([[:alnum:]_]+\.)*AutoCloseable|Runtime\.version\(\)|"java\.(specification\.)?version"' -- ':(glob)**/src/main/**/*.kt' ':(glob)**/src/main/**/*.java'`
  lists the candidates; each gated branch has a test task whose `javaLauncher` takes it, or a run
  by hand the PR names.

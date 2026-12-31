# JVM tests that bite

Tests that run, on the JDK they are about, and fail when the code is wrong. Each rule narrows one of
`aidd:verifying-changes/references/tests-that-bite.md`.

## Find a new test in the run's report, as an unmatched one is skipped in silence
`new-test-appears-in-the-report`

- **Rule.** After adding a test class, find it by name in the run's JUnit report. A JUnit 4 `@Test`
  in a module with only the Jupiter engine never runs and fails nothing. Maven's Surefire runs only
  classes named `Test*`, `*Test`, `*Tests` or `*TestCase`, and leaves `*IT` to Failsafe, which runs
  only where the build binds it; Gradle runs any class holding a test.
- **Why.** A failing `LibSpec` and a failing JUnit 4 class each left `mvn test` at `BUILD SUCCESS`,
  the JUnit 4 one printing `Tests run: 0` when named alone
  (https://maven.apache.org/surefire/maven-surefire-plugin/test-mojo.html).
- **Probe.** Plant a failing assertion in the new test: the run fails naming it.

## Run a branch the runtime JDK gates in a test on a JDK that takes it
`jdk-gated-branch-runs-in-a-test`

- **Rule.** A branch taken only on some JDKs, such as `client as? AutoCloseable` taking
  `HttpClient.close()` on 21 and later, runs in a test task on a JDK that takes it: a Gradle test
  task with a second `javaLauncher`, a CI job on that JDK, or a run by hand that the PR names.
- **Why.** A transport's `close()` calls `HttpClient.close()` on JDK 21 and later, which waits for
  open response bodies; the module's tests ran only on JDK 11, so the hang ran in no test
  (dexpace/java-sdk#242).
- **Probe.** `git grep -n -E 'AutoCloseable|Runtime\.version\(\)|"java\.([[:alnum:]]+\.)*version"' -- ':(glob)**/src/main/**/*.kt' ':(glob)**/src/main/**/*.java'`
  lists the candidates, bar a branch gated by reflection or a caught `LinkageError`; each gated
  branch has a test task whose `javaLauncher` takes it, or a run by hand the PR names.

## Bound every future and thread wait, and set a default JUnit timeout
`bounded-future-waits`

- **Rule.** A test waits with `get(<failsafe>, TimeUnit.SECONDS)`, `await(<failsafe>, ...)` or a
  latch's bounded `await`, at the longest wait the repository names, never `get()`, `join()`
  or `Thread.sleep` to order threads; a `junit.jupiter.execution.timeout.default` in
  `junit-platform.properties` fails a hang the test missed
  (`aidd:verifying-changes/references/tests-that-bite.md#bounded-test-waits`).
- **Why.** An unbounded `get()` under `runBlocking` hung until the runner's timeout; 2 s failsafes
  flaked under parallel builds until raised to 30 s (dexpace/java-sdk#103).
- **Probe.** `git grep -nE -e '\.(get|join)\(\)|(Thread|SECONDS|MINUTES)\.sleep' -e '\.await\(\)' --and --not -e 'Awaitility' -- ':(glob)**/src/*[tT]est*/**'`
  lists no wait on another thread, once `Optional` and atomic reads, a coroutine's own `await()` and
  the `.await()` of an Awaitility chain without `forever()` are set aside, and
  `git ls-files '*junit-platform.properties'` names the default timeout's file.

## Test a Jackson adapter on each route Jackson takes into it
`jackson-adapter-routes`

- **Rule.** A Jackson serializer, deserializer or module is tested on each route Jackson takes, not
  only a plain property: a missing key on a creator parameter without a default
  (`getAbsentValue`), polymorphic content (`serializeWithType`), containers, property annotations
  (`createContextual`) and `@JsonUnwrapped`
  (`aidd:verifying-changes/references/tests-that-bite.md#adapter-tested-on-every-library-route`).
- **Why.** A tri-state wrapper read a missing creator key as null, so a PATCH round trip cleared the
  field (dexpace/java-sdk#269), and a polymorphic wrapped value lost its type id
  (dexpace/java-sdk#272).
- **Probe.** `readValue` of `{}` into a `@JsonCreator` DTO taking the wrapper gives its absent
  state, and writing a wrapped `@JsonTypeInfo(property = "type")` value writes `type`.

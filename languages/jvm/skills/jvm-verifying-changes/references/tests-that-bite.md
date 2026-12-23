# JVM tests that bite

Library routes and waits a JVM test must hold for its plant to redden. Each rule narrows one of
`aidd:verifying-changes/references/tests-that-bite.md`.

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

## Bound every future and thread wait, and set a default JUnit timeout
`bounded-future-waits`

- **Rule.** A test waits with `get(<failsafe>, TimeUnit.SECONDS)`, `await(<failsafe>, ...)` or a
  latch's bounded `await`, at the generous failsafe the repository names, never `get()`, `join()`
  or `Thread.sleep` to order threads; a `junit.jupiter.execution.timeout.default` in
  `junit-platform.properties` fails a hang the test missed
  (`aidd:verifying-changes/references/tests-that-bite.md#bounded-test-waits`).
- **Why.** An unbounded `get()` under `runBlocking` hung until the runner's timeout; 2 s failsafes
  flaked under parallel builds until raised to 30 s (dexpace/java-sdk#103).
- **Probe.** `git grep -nE '\.(get|join)\(\)|Thread\.sleep' -- ':(glob)**/src/test/**'` lists no wait in a
  test, and `git ls-files '*junit-platform.properties'` names the default timeout's file.

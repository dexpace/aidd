# The styleguide's Kotlin chapters

Which chapters of the `kotlin` and `kotlin-jvm` guides a Kotlin change calls for, and what of them
the build's tools leave to review. Each chapter is a file of dexpace/styleguide, named from that
repository's root. A number such as 10.6 is a rule of the `kotlin` guide, and one such as kotlin-jvm
8.10 a rule of the `kotlin-jvm` guide. `<detekt config>` is the repository's detekt configuration
file.

| The change adds | Chapters |
|---|---|
| any Kotlin | `kotlin/README.md`, `kotlin/01-formatting-and-tooling.md`, `kotlin/02-naming-conventions.md`, `kotlin/03-nullability.md`, `kotlin/04-variables-and-declarations.md`, `kotlin/05-functions.md`, `kotlin/07-kotlin-idioms.md`, `kotlin/08-error-handling.md`, `kotlin/14-documentation.md`, `kotlin-jvm/README.md` |
| a class, object, enum or sealed type | `kotlin/06-classes-and-data-modeling.md` |
| a public or protected declaration, builder or interface | `kotlin/10-api-design.md`, `kotlin-jvm/01-java-interop.md` |
| a lock, thread, executor, future, coroutine or `Flow` | `kotlin/09-concurrency.md`, `kotlin-jvm/02-jvm-concurrency.md` |
| a test | `kotlin/11-testing.md` |
| a package, file or module | `kotlin/12-module-organization.md` |
| a stream, body, connection, pool or `Closeable` | `kotlin/13-resource-management.md` |
| work on a path every request takes | `kotlin/15-performance.md`, `kotlin-jvm/07-jvm-performance.md` |
| a Spring or Ktor integration | `kotlin-jvm/03-jvm-frameworks.md` |
| persistence (JPA, SQL) | `kotlin-jvm/04-persistence.md` |
| JSON, or a time or date | `kotlin-jvm/05-serialization.md` |
| a log call or MDC key | `kotlin-jvm/06-logging.md` |
| a build file, dependency or JVM target | `kotlin-jvm/08-build-and-distribution.md` |

The guides' rules needing types, which the `detekt` task never runs and the `kotlin-checking-style`
skill says how to run: `UnsafeCallOnNullableType` (3.2), `VarCouldBeVal` (4.1), `HasPlatformType`
(kotlin-jvm 1.6), `NamedArguments` (5.4), `NestedScopeFunctions` (5.7),
`ElseCaseInsteadOfExhaustiveWhen` (8.6) and `ForbiddenMethodCall` (9.13, kotlin-jvm 2.6, 6.3, 6.8).
Rule 14.9 has Dokka fail on an unresolved KDoc link, and rule 1.1 has CI run detekt on every module.

## Hold to their chapters in review the rules detekt's defaults keep off
`detekt-rules-off-in-review`

- **Rule.** Detekt's defaults keep off rules the guide's Enforcement lines name:
  `GlobalCoroutineUsage` (9.1), `DataClassShouldBeImmutable` (6.1), `OptionalUnit` (5.12),
  `BracesOnIfStatements` (1.9 names `MandatoryBracesIfStatements`, which detekt 1.23.6 no longer
  ships), `ForbiddenImport` (kotlin-jvm 5.3), and those that need types too. A line a change adds is
  held to each in review, unless the repository's configuration turns it on and a plant fails
  `<gate>`.
- **Why.** A build applied the detekt plugin on detekt's defaults, so none of them ran, and issues
  ask to turn them on (dexpace/java-sdk#511, dexpace/java-sdk#522).
- **Probe.** `grep -nE -A1 'GlobalCoroutineUsage:|DataClassShouldBeImmutable:|OptionalUnit:|BracesOnIfStatements:|ForbiddenImport:' <detekt config>`
  prints `active: true` under each rule the build holds.

## Count a function's lines as rule 1.5 does, whatever detekt's threshold
`function-length-sixty-in-review`

- **Rule.** Rules 1.5 and 5.1 cap a function at 60 lines through detekt's `LongMethod` at 60, its
  default. `LongMethod` counts lines of code alone, uncounting the blank and comment lines rule
  1.5's step 3 counts bar KDoc, reports only at its threshold and over, and a configuration may
  raise the threshold: hold a function a change adds or grows to 60 lines counted as rule 1.5
  counts, in review.
- **Why.** A configuration set the threshold to 80, so a 71-line function passed detekt while the
  org's Kotlin digest called the cap tool-enforced (dexpace/java-sdk#517).
- **Probe.** `grep -n -A2 'LongMethod:' <detekt config>` prints the threshold the build holds, a
  function planted in a throwaway worktree at one line of code past it failing
  `./gradlew :<module>:detekt`.

## Hold a public declaration's KDoc to rule 14.1 in review
`kdoc-in-review`

- **Rule.** Rule 14.1 gives every `public` symbol KDoc, through detekt's
  `UndocumentedPublicFunction` and `UndocumentedPublicClass` at error. Detekt ships those and
  `UndocumentedPublicProperty` off, so unless the repository's configuration turns them on, a
  public class, function or property a change adds without KDoc is held to the rule in review.
- **Why.** A build on detekt's defaults kept them off, and an issue asks to turn them on
  (dexpace/java-sdk#519).
- **Probe.** `grep -n -A1 'UndocumentedPublic' <detekt config>` prints `active: true` under each
  the build holds.

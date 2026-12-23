# Interop rules

What Kotlin gives a Java caller, and what a Java implementer gives back. None of it applies to
Kotlin that only Kotlin uses.

## Call each new or changed public declaration from Java
`call-it-from-java`

- **Rule.** Where Java callers are supported, call each public declaration the change adds or alters
  from a Java source in the tests: the overloads a defaulted parameter needs (`@JvmOverloads`),
  statics on a companion (`@JvmStatic`), names an `internal` member mangles or `@JvmSynthetic`
  hides, nullability a platform type loses, and each checked exception, which Java catches only
  where `@Throws` declares it (`references/interop-rules.md#throws-declared-for-java-callers`).
- **Why.** Java could not catch the `NoSuchFileException` a file body's constructor throws
  (dexpace/java-sdk#298).
- **Probe.** A Java test calling each public member, inside a `try` catching each checked exception
  it can throw, compiles.

## Declare each checked exception with `@Throws` for Java callers
`throws-declared-for-java-callers`

- **Rule.** Kotlin code a Java caller reaches declares each checked exception it can throw with
  `@Throws`, constructors included: without it `javac` refuses a `catch` of that exception, and the
  failure escapes the caller's handler. A checked exception the contract does not name is mapped to
  one it does, with the original as cause, as a `URISyntaxException` maps to `IOException`
  (`aidd:designing-code/references/boundaries.md#failures-surface-as-the-declared-type`).
- **Why.** Java cannot catch the `NoSuchFileException` a file body's constructor throws
  (dexpace/java-sdk#298).
- **Probe.** A Java test calling each public member inside `try { … } catch (<checked exception> e)`
  compiles.

## Check a Java implementation's return for null inside the scope that releases the resource
`java-null-inside-the-release-scope`

- **Rule.** Where Kotlin calls a `fun interface` or SPI a Java class may implement while it holds a
  resource, such as a stream or a response, it checks each return declared non-null for `null`
  inside the scope that closes the resource, and fails naming the implementation. Kotlin inserts no
  null check on such a return, so the `NullPointerException` or `NoWhenBranchMatchedException` is
  thrown outside that scope and the resource stays open.
- **Why.** A Java event mapper returning `null` fails with `NoWhenBranchMatchedException` and leaves
  the stream open (dexpace/java-sdk#309); a Java pagination strategy returning `null` throws
  `NullPointerException` and leaks the page response (dexpace/java-sdk#477).
- **Probe.** An implementation built by `java.lang.reflect.Proxy` to return `null`, over a
  close-counting resource: the call fails naming it, and the resource is closed once.

## Include each name Kotlin derives in a naming review
`kotlin-derived-names`

- **Rule.** A naming review's consumers
  (`aidd:reviewing-prs/references/design.md#toolchain-derived-names`) include each name Kotlin
  derives: per declaration, a property's JVM getter and setter (`getX`, `isX`, `setX`) and
  Kotlin/Native's Objective-C and Swift exports; per source file, the `<File>Kt` facade class
  holding its top-level declarations, a file holding only a `typealias` included.
- **Why.** `VALUE_1_0` and `VALUE_10` exported as `value10` and `value10_` in Swift
  (dexpace/morphic#1758), and a file holding only a `typealias` generated a duplicate
  `TimestampKt` class (dexpace/morphic#1502, dexpace/morphic#1766).
- **Probe.** `javap -p` over the classes a source file produces, and a Kotlin/Native framework's
  `<Name>.framework/Headers/<Name>.h`, list each derived name.

## Compile a Java sample through the task that compiles Java
`java-sample-in-a-java-source-set`

- **Rule.** A Java code block in a doc is checked by putting it in `<module>/src/test/java` in a
  throwaway worktree and running `./gradlew :<module>:testClasses` with the module's lint tasks:
  `compileTestKotlin` compiles no Java, so a run of it alone passes a Java sample that does not
  compile.
- **Why.** Exemplars that do not compile or use the forms the guide bans teach the wrong thing
  (dexpace/morphic#760, dexpace/morphic#315).
- **Probe.** A planted type error in the sample fails `:<module>:compileTestJava`, which
  `testClasses` runs, and passes `:<module>:compileTestKotlin`.

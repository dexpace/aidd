# JVM angles

What the angles of `aidd:reviewing-prs` run on Kotlin, Java and Gradle: monitors, interrupts and
cancellation, a Java caller's view, class-file targets, the names Kotlin derives, and a replaced
linter's suppressions.

## List each monitor the change takes, and read what it holds across
`list-each-monitor-the-change-takes`

- **Rule.** List each lock the change adds by the Probe's command. A `synchronized` block or
  method, `@Synchronized`, and a `lazy` in its default or `SYNCHRONIZED` mode or on a lock
  object each take a monitor, which pins a virtual thread's carrier while it blocks on a JDK before
  24, where the repository asks for a `ReentrantLock`. Read the code each lock is held across: a
  blocking call, callback or second lock inside it is a deadlock or pinned carrier to probe.
- **Why.** A monitor pinning a blocked virtual thread's carrier set a `ReentrantLock` convention
  (dexpace/java-sdk#6, dexpace/java-sdk#13); a writer executor was still built under a
  default-mode `by lazy` (dexpace/java-sdk#478).
- **Probe.** Comments and `PUBLICATION` or `NONE` lazies left out:
  `git diff "$b"...HEAD -- '*.kt' '*.kts' '*.java' | grep -nE '^\+.*([^[:alnum:]_]lazy([^[:alnum:]_]|$)|[Ss]ynchronized|withLock|\.(lock|tryLock|lockInterruptibly)\(|\.(read|write) *\{)' | grep -vE 'LazyThreadSafetyMode\.(PUBLICATION|NONE)|^[0-9]+:\+[[:space:]]*(//|/?\*)'`.

## Interrupt each blocking call while it waits
`interrupt-each-blocking-call`

- **Rule.** From a test, interrupt the thread blocked in each blocking call the change adds or
  alters: the call fails as its contract says, or adds the interrupt as suppressed, with the flag
  set after it returns
  (`aidd-jvm:jvm-designing-code/references/design-rules.md#interrupt-flag-only-restored`); the
  failure is not retried; a timeout with no interrupt pending leaves the flag clear and stays
  retryable (`aidd-jvm:jvm-designing-code/references/design-rules.md#interrupt-or-timeout-by-flag`);
  and each loop bounded by user input (retries, pages, events, drains) checks
  `Thread.currentThread().isInterrupted` before each iteration.
- **Why.** A transport set the caller's flag on a read timeout (dexpace/java-sdk#209); a retry step
  set it after a timeout shaped as an interrupt and stopped retrying (dexpace/java-sdk#248); a
  zero-delay retry kept re-sending on an interrupted thread (dexpace/java-sdk#283).
- **Probe.** After the interrupted call returns, `Thread.interrupted()` is `true` and the server saw
  one request; after a read timeout alone, it is `false`.

## Cancel each asynchronous call from both sides, at each stage
`cancel-each-future-both-ways`

- **Rule.** Cancel each asynchronous call the change adds or alters from the caller's side (the
  returned `CompletableFuture`, a Reactor `Mono` or `Flux` subscription, a coroutine `Job`, a Netty
  `Future`) and from the native client's, at each stage it can be in: queued, sending, waiting for
  headers, streaming a body. The other side stops, the body and connection are released, the call
  completes exactly once, and a derived future's cancel reaches the work
  (`aidd-jvm:jvm-designing-code/references/design-rules.md#cancel-reaches-the-work`).
- **Why.** A paginator's collect-all returned its walk's future through `thenApply`, so cancelling
  it reached neither the in-flight page nor the walk (dexpace/java-sdk#237).
- **Probe.** `cancel(true)` on the returned future while a test server holds the response: the
  server sees the connection close, and no second completion follows.

## Call each new or changed public declaration from Java
`call-it-from-java`

- **Rule.** Call each public declaration the change adds or alters from a Java source in the tests:
  the overloads a defaulted parameter needs (`@JvmOverloads`), statics on a companion
  (`@JvmStatic`), names an `internal` member mangles or `@JvmSynthetic` hides, nullability a
  platform type loses, and each checked exception, which Java catches only where `@Throws` declares
  it (`aidd-jvm:jvm-designing-code/references/design-rules.md#throws-declared-for-java-callers`).
- **Why.** Java could not catch the `NoSuchFileException` a file body's constructor throws
  (dexpace/java-sdk#298).
- **Probe.** A Java test calling each public member, inside a `try` catching each checked exception
  it can throw, compiles.

## Read each module's class files at its target
`class-files-at-the-modules-target`

- **Rule.** Read the class files of each module the change touches for the major version its target
  gives (52 for Java 8, 55 for 11, 65 for 21), and a module whose target moved for all three
  overrides: `jvmToolchain(N)`, the `java {}` block's source and target compatibility, and Kotlin's
  `jvmTarget`. Where the build pins a lower target elsewhere, a toolchain alone keeps it, emitting
  old bytecode that calls newer library symbols, which fails with `NoSuchMethodError` on the old
  JDK. A call to an API newer than the module's target is a finding however green a newer JDK's
  tests.
- **Why.** Modules were kept on `jvmToolchain(8)` so the compiler refuses newer APIs, which a JDK 21
  toolchain compiling for 8 would let through (dexpace/java-sdk#6, dexpace/java-sdk#523).
- **Probe.** `javap -v -cp <module>/build/classes/kotlin/main <class> | grep major` prints the
  target's version.

## Include each name Kotlin derives in a naming review
`kotlin-derived-names`

- **Rule.** A naming review's consumers (`aidd:reviewing-prs/references/design.md#toolchain-derived-names`)
  include each name Kotlin derives: per declaration, a property's JVM getter and setter (`getX`,
  `isX`, `setX`) and Kotlin/Native's Objective-C and Swift exports; per source file, the
  `<File>Kt` facade class holding its top-level declarations, a file holding only a `typealias`
  included.
- **Why.** `VALUE_1_0` and `VALUE_10` exported as `value10` and `value10_` in Swift
  (dexpace/morphic#1758), and a file holding only a `typealias` generated a duplicate
  `TimestampKt` class (dexpace/morphic#1502, dexpace/morphic#1766).
- **Probe.** `javap -p` over the classes a source file produces, and a Kotlin/Native framework's
  `<Name>.framework/Headers/<Name>.h`, list each derived name.

## Plant every suppression spelling detekt honours before trusting a replacement
`detekt-suppression-spellings`

- **Rule.** A grep or script replacing detekt's suppression handling
  (`aidd:reviewing-prs/references/testing.md#replacement-gate`) plants each spelling the pinned
  detekt-api's `isSuppressedBy` accepts, under `@Suppress` and `@SuppressWarnings`: the rule's id,
  `all` in any case, its rule set, `<RuleSet>.<Rule>`, `<RuleSet>:<Rule>`, each alias, each after a
  `detekt.` or `detekt:` prefix, quoted or in a raw string, in any argument, on each enclosing
  annotated element and the file. Plant each in a module detekt runs on
  (`aidd-jvm:jvm-checking-style/references/tool-gaps.md#detekt-skipped-modules-reviewed`), beside
  one bare breach.
- **Why.** A grep for suppression comments missed spellings the linter it replaced honours
  (dexpace/morphic#836).
- **Probe.** `./gradlew :<module>:detekt` reports only the bare breach, and the new check refuses
  every plant.

# JVM angles

What the angles of `aidd:reviewing-prs` run on Java and Kotlin alike: monitors, interrupts, and the
JDK a module's class files need.

## List each monitor the change takes, and read what it holds across
`list-each-monitor-the-change-takes`

- **Rule.** List each lock the change adds by the Probe. A `synchronized` block or method,
  `@Synchronized`, and a `lazy` in its default or `SYNCHRONIZED` mode or on a lock object each take
  a monitor, which on JDK 21 to 23 pins the carrier of a virtual thread blocked in it: code run on
  those takes a `ReentrantLock`. Read what each lock is held across: a blocking call, callback or
  second lock is a deadlock or stall to probe.
- **Why.** A monitor pinning a blocked virtual thread's carrier set a `ReentrantLock` convention
  (dexpace/java-sdk#6, dexpace/java-sdk#13), until JDK 24 (https://openjdk.org/jeps/491); a writer
  executor was built under a default-mode `by lazy` (dexpace/java-sdk#478).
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
  and each loop bounded by user input (retries, polls, pages, drains) checks
  `Thread.currentThread().isInterrupted()` before each iteration.
- **Why.** A transport set the caller's flag on a read timeout (dexpace/java-sdk#209); a retry step
  set it after a timeout shaped as an interrupt and stopped retrying (dexpace/java-sdk#248); a
  zero-delay retry kept re-sending on an interrupted thread (dexpace/java-sdk#283).
- **Probe.** After the interrupted call returns, `Thread.interrupted()` is `true`; after a timeout
  alone, it is `false`.

## Compile for the oldest JDK a module runs on, and read its class files there
`class-files-at-the-modules-target`

- **Rule.** A module run on an older JDK than the one building it sets the release, not only the
  target: `maven.compiler.release`, Gradle's `options.release`, `javac --release`, and Kotlin's
  `-Xjdk-release` beside `jvmTarget`; a toolchain of the old JDK serves too. A target alone emits
  old bytecode calling newer library methods, which fails there with `NoSuchMethodError` however
  green a newer JDK's tests. Read a class of each language in each module touched: major version 52
  is Java 8, 55 is 11, 61 is 17, 65 is 21.
- **Why.** Modules stayed on `jvmToolchain(8)`, as a JDK 21 toolchain compiling for 8 lets newer
  APIs through (dexpace/java-sdk#6, dexpace/java-sdk#523); `--release 8` refuses `List.of`, which
  `-target 8` compiles (https://openjdk.org/jeps/247).
- **Probe.** `javap -v -cp <classes> <class> | grep major`, `<classes>` being Maven's
  `target/classes`, or Gradle's `build/classes/java/main` and `build/classes/kotlin/main`.

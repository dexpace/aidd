# JVM design rules

The rules only the JVM has, for Kotlin and Java: what a builder accepts; what a Java caller needs of
Kotlin; how a suppressed failure is attached; how a read loop ends; how interrupts and cancellation
travel. `aidd:designing-code` holds every other design rule, and holds on the JVM too.

## Reject at build() what no call can honour, and drop nothing silently
`builder-rejects-unusable-settings`

- **Rule.** `build()` rejects a setting that would make each call throw or that the implementation
  cannot apply, with an `IllegalArgumentException` naming it: a zero or negative timeout, a negative
  count, a proxy type it cannot route. A positive duration under the native unit clamps up to it,
  never truncating to zero. A value dropped for a fallback the specification names is logged at
  WARN.
- **Why.** A negative retry count meant "use the default" until dexpace/java-sdk#209; a zero
  response timeout builds and every request throws, and one client drops a sub-millisecond timeout
  (dexpace/java-sdk#329); a SOCKS proxy on the JDK transport goes direct, unlogged
  (dexpace/java-sdk#278).
- **Probe.** Build with a zero timeout, a negative count and a proxy type the implementation cannot
  route: each `build()` throws, never the first call.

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
  response or stream, it checks each return declared non-null for `null` inside the scope that
  closes the resource, and fails naming the implementation. Kotlin inserts no null check on such a
  return, so the `NullPointerException` or `NoWhenBranchMatchedException` is thrown outside that
  scope and the resource stays open.
- **Why.** A Java event mapper returning `null` fails with `NoWhenBranchMatchedException` and leaves
  the stream open (dexpace/java-sdk#309); a Java pagination strategy returning `null` throws
  `NullPointerException` and leaks the page response (dexpace/java-sdk#477).
- **Probe.** An implementation built by `java.lang.reflect.Proxy` to return `null`, over a
  close-counting resource: the call fails naming it, and the resource is closed once.

## Attach a suppressed failure through Kotlin's extension, never the JDK member's reference
`add-suppressed-skips-self`

- **Rule.** Attach a secondary failure
  (`aidd:designing-code/references/boundaries.md#secondary-failure-keeps-the-original`) by calling
  `t.addSuppressed(x)`, Kotlin's extension that skips `x === t`, never through the reference
  `t::addSuppressed`, the JDK member that throws on self-suppression. A fatal `Error` propagates with
  no trail.
- **Why.** A retry step's `exception::addSuppressed` threw on a reused exception
  (dexpace/java-sdk#222, dexpace/java-sdk#508).
- **Probe.** `git grep -n '::addSuppressed' -- ':(glob)**/src/main/**'` lists none; a cleanup that throws the
  in-flight instance leaves the original surfacing.

## End a read loop on -1 only, and throw on a 0-byte read
`pump-rejects-zero-read`

- **Rule.** A loop pumping an `InputStream`, a channel or a `Source` handles three results: `-1`
  ends it, a positive count advances it, and `0` for a positive request throws `IOException` naming
  the contract violation. A loop testing only `!= -1` or `< 0` spins; one ending on `0` truncates.
  A test's zero-read source is the buffered type itself, where a wrapper reads a wrapped `0` as
  `-1`.
- **Why.** A pump took `0` as end of stream until dexpace/java-sdk#13; a body drain spun until
  dexpace/java-sdk#80 (dexpace/java-sdk#14); an error-body buffer and a discard loop still spin
  (dexpace/java-sdk#476).
- **Probe.** `git grep -n -A2 -E 'while \(.*\.read\(|= *[[:alnum:]_]+\.read\(' -- ':(glob)**/src/main/**'`
  lists the loops, each with a zero check; a source returning `0` for a positive request makes
  each fail at once.

## Tell cancellation from a timeout by the interrupt flag, never by type alone
`interrupt-or-timeout-by-flag`

- **Rule.** Code mapping an I/O failure decides cancellation by
  `Thread.currentThread().isInterrupted` or a flag the cancel path set, never by type alone: a
  `SocketTimeoutException`, a subtype of `InterruptedIOException`, and an `InterruptedIOException`
  with no interrupt pending are retryable timeouts that leave the flag clear. A
  `ClosedByInterruptException`, an `IOException` but no `InterruptedIOException`, maps to
  `InterruptedIOException` with the flag kept. A test drives each.
- **Why.** A transport set the caller's flag on a read timeout until dexpace/java-sdk#209; a retry
  step sets it after a client's `InterruptedIOException("timeout")` and stops retrying
  (dexpace/java-sdk#248); an interrupt during a file body's write surfaces as a retryable
  `ClosedByInterruptException` (dexpace/java-sdk#297).
- **Probe.** A retry step whose client throws one `InterruptedIOException("timeout")` on a clear flag
  retries and leaves the flag clear; on an interrupted thread, a file body's write fails as
  `InterruptedIOException`.

## Set the interrupt flag only to restore one this code caught, and check it before each re-send
`interrupt-flag-only-restored`

- **Rule.** A blocking call catching `InterruptedException` restores the flag and throws
  `InterruptedIOException`. Code calls `Thread.currentThread().interrupt()` only to restore an
  interrupt it caught, and clears the flag only on a thread it interrupted; a `catch (Throwable)`
  around user code restores the flag before it completes a future. A retry loop checks the flag
  before every re-send, zero-delay ones included.
- **Why.** A future helper cleared the caller's flag when its executor ran the task inline
  (dexpace/java-sdk#259); a zero-delay retry kept re-sending on an interrupted thread
  (dexpace/java-sdk#283); an async token fetch left an interrupted caller's flag clear
  (dexpace/java-sdk#294).
- **Probe.** A self-interrupting task run through an inline executor leaves the caller's flag set;
  on an interrupted thread, a zero-delay retry over repeated 503s sends once.

## Return the future whose cancel reaches the work
`cancel-reaches-the-work`

- **Rule.** A public method returning a `CompletableFuture` hands back the future its cancel hook
  watches, or one whose completion settles that future. A `thenApply`, `thenCompose` or `handle`
  derivative cancels only itself and leaves the worker, walk, attempt or timer running.
- **Why.** A paginator's collect-all returned its walk's future through `thenApply`, so cancelling
  it reached neither the in-flight page nor the walk, while its for-each, returning the walk's own
  future, aborted both (dexpace/java-sdk#237).
- **Probe.** `cancel(true)` on the returned future interrupts the task; return a `thenApply { it }`
  of it instead and the task keeps running.

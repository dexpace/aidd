# JVM design rules

What the JVM's own threads, futures and streams do that surprises, in Java and Kotlin alike.
`aidd:designing-code` holds every other design rule, and holds on the JVM too.

## End a read loop on -1, and know what a 0-byte read means there
`pump-rejects-zero-read`

- **Rule.** A loop over a blocking stream ends on `-1`, advances on a positive count, and throws
  `IOException` on `0` for a non-empty buffer, which the stream's contract forbids: testing only
  `!= -1` spins there, and ending on `0` truncates. On a non-blocking channel `0` means nothing is
  ready: go back to the selector. A library call in the loop's place takes
  `references/design-rules.md#library-copy-trusts-its-stream`.
- **Why.** A pump took `0` as end of stream (dexpace/java-sdk#13) and a drain spun on it
  (dexpace/java-sdk#14); a non-blocking `Pipe` source asked for 16 bytes returns 0
  (https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/nio/channels/ReadableByteChannel.html).
- **Probe.** `git grep -n -A2 -E 'while \(.*\.read\(|= *[^=;]*\.read\(' -- '*.java' '*.kt'`
  lists the loops; a source returning `0` for a non-empty buffer makes each blocking one fail at
  once.

## Copy by a library call only a stream known to keep its contract
`library-copy-trusts-its-stream`

- **Rule.** `transferTo`, `readAllBytes`, `readNBytes` and Kotlin's `copyTo` loop until `-1`, so they
  spin for ever on a stream returning `0`. Call them on a stream the JDK, or a library known to keep
  the contract, made. For one a caller or a plug-in supplies, keep the guarded loop of
  `references/design-rules.md#pump-rejects-zero-read`, and never replace it by one of these.
- **Why.** Over a stream whose `read` returned 0, each was still running when stopped, after
  millions of reads
  (https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/io/InputStream.html).
- **Probe.** `git grep -nE '(transferTo|readAllBytes|readNBytes|copyTo)\(' -- '*.java' '*.kt'` lists
  the calls; each whose stream comes from outside gives way to the loop.

## Tell cancellation from a timeout by the interrupt flag, never by type alone
`interrupt-or-timeout-by-flag`

- **Rule.** Code mapping an I/O failure decides cancellation by
  `Thread.currentThread().isInterrupted()` or a flag the cancel path set, never by type alone: a
  `SocketTimeoutException`, a subtype of `InterruptedIOException`, and an `InterruptedIOException`
  with no interrupt pending are retryable timeouts that leave the flag clear. A
  `ClosedByInterruptException`, an `IOException` but no `InterruptedIOException`, is a cancellation
  too. A test drives each.
- **Why.** A transport set the caller's flag on a read timeout until dexpace/java-sdk#209; a retry
  step sets it after a client's `InterruptedIOException("timeout")` and stops retrying
  (dexpace/java-sdk#248); an interrupt during a file body's write surfaces as a retryable
  `ClosedByInterruptException` (dexpace/java-sdk#297).
- **Probe.** `InterruptedIOException("timeout")` on a clear flag reads as a timeout and leaves it
  clear; a `FileChannel` write on an interrupted thread reads as a cancellation.

## Set the interrupt flag only to restore one this code caught, and check it in each loop
`interrupt-flag-only-restored`

- **Rule.** A blocking call catching `InterruptedException` restores the flag and fails as its
  contract says (`InterruptedIOException` from I/O). Code calls `Thread.currentThread().interrupt()`
  only to restore an interrupt it caught, and clears the flag only on a thread it interrupted; a
  `catch (Throwable)` around user code restores the flag before it completes a future. A loop that
  retries, polls or drains checks the flag before each turn, those with no delay included.
- **Why.** A future helper cleared the caller's flag when its executor ran the task inline
  (dexpace/java-sdk#259); a zero-delay retry kept re-sending on an interrupted thread
  (dexpace/java-sdk#283); an async token fetch left an interrupted caller's flag clear
  (dexpace/java-sdk#294).
- **Probe.** A self-interrupting task run through an inline executor leaves the caller's flag set.

## Return the future whose cancel reaches the work
`cancel-reaches-the-work`

- **Rule.** `CompletableFuture.cancel(true)` completes that one future and interrupts nothing: a
  `supplyAsync` task runs on, and a `thenApply`, `thenCompose` or `handle` derivative cancels only
  itself. Where a cancel must stop the work, submit the task to an executor, keep its `Future`, and
  cancel that from the returned future's `whenComplete` when `isCancelled()`; hand back that future,
  not a derivative. Where a cancel only abandons the result, the documentation says so.
- **Why.** A paginator's collect-all returned its walk's future through `thenApply`, so cancelling
  it reached neither the page in flight nor the walk (dexpace/java-sdk#237);
  https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/CompletableFuture.html
  says `mayInterruptIfRunning` has no effect.
- **Probe.** `cancel(true)` on the returned future interrupts a task blocked behind it; return a
  derivative instead and the task runs on.

## Name an executor for work that blocks
`blocking-work-names-its-executor`

- **Rule.** Pass an executor to each `supplyAsync`, `runAsync` or `*Async` stage whose task blocks,
  one sized for blocking or giving each task a virtual thread, and make no blocking call in a
  `parallelStream()`. With none named they share `ForkJoinPool.commonPool()`, which the whole
  process gets, at about one thread per processor. Code that creates an executor closes it.
- **Why.** On four processors, three blocked tasks left an unrelated `supplyAsync` queued past 500
  ms
  (https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/CompletableFuture.html).
- **Probe.** `git grep -nE '(supply|run|then|handle|when|apply|accept|exceptionally|complete)[A-Za-z]*Async *[({]|parallelStream\(|\.parallel\(\)' -- '*.java' '*.kt'`
  lists each site; one whose task blocks names its executor.

## Round a short timeout up, since zero often means none
`short-timeout-rounds-up`

- **Rule.** Converting a positive `Duration` to the unit an API takes gives at least one of that
  unit. `toMillis()`, `toSeconds()` and `TimeUnit` conversions truncate to 0, which
  `Socket.setSoTimeout`, `URLConnection.setReadTimeout` and JDBC's `setQueryTimeout` read as no
  limit. A zero or negative timeout a caller passes is refused, or documented as no limit.
- **Why.** A client dropped a sub-millisecond timeout (dexpace/java-sdk#329);
  `Duration.ofNanos(500_000).toMillis()` is 0, and a socket given 0 waits for ever
  (https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/net/Socket.html).
- **Probe.** Given that duration against a peer that never answers, the call times out.

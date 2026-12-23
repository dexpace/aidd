# Design rules for HTTP clients on the JVM

What a client others call owes them when the native client underneath behaves otherwise.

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

## Retry a timeout, never an interrupt, by reading the flag
`retry-reads-the-interrupt-flag`

- **Rule.** A retry step classifies a failure by
  `aidd-jvm:jvm-designing-code/references/design-rules.md#interrupt-or-timeout-by-flag`: one shaped
  as an interrupt with the flag clear is a timeout, to retry with the flag left clear; one with the
  flag set ends the retries. It checks the flag before every re-send, zero-delay ones included. An
  interrupt while a request body is written ends the call as `InterruptedIOException`, not as a
  retryable failure.
- **Why.** A step set the flag after a client's `InterruptedIOException("timeout")` and stopped
  retrying (dexpace/java-sdk#248); a zero-delay retry kept re-sending on an interrupted thread
  (dexpace/java-sdk#283); an interrupt during a file body's write surfaced as a retryable
  `ClosedByInterruptException` (dexpace/java-sdk#297).
- **Probe.** One `InterruptedIOException("timeout")` on a clear flag is retried and leaves it clear;
  on an interrupted thread, repeated 503s with no delay see one request.

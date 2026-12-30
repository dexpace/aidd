# Coroutines

How cancellation travels through suspending code. A runtime other than `kotlinx.coroutines` answers
by its own rules.

## Let `CancellationException` out of every catch around suspending code
`cancellation-is-rethrown`

- **Rule.** A `runCatching` or a `catch` of `Throwable`, `Exception`, `RuntimeException` or
  `IllegalStateException` around a suspend call rethrows `CancellationException` first, as on the
  JVM that extends all four. Else catch by name the failures it can handle. `withTimeout` throws a
  subtype of it, so code answering its own timeout uses `withTimeoutOrNull`. A loop that suspends
  nowhere calls `ensureActive()` each turn.
- **Why.** A coroutine cancelled in its first of three turns ran all three, `runCatching` around its
  `delay` having swallowed the cancellation; with the exception rethrown it ran none further. A
  `catch (e: IllegalStateException)` let one run on too
  (https://kotlinlang.org/docs/cancellation-and-timeouts.html).
- **Probe.** `git grep -nE 'runCatching|catch ?\((@.* )?[[:alnum:]_]+: *(Throwable|(Runtime|IllegalState)?Exception)\)' -- '*.kt'`
  lists the sites; cancel a coroutine inside each, and the code after it does not run.

## Run a blocking call from a coroutine where a cancel can interrupt it
`blocking-call-is-interruptible`

- **Rule.** A suspend function runs a blocking call through
  `runInterruptible(Dispatchers.IO) { ... }`, or the repository's blocking dispatcher, where the
  call honours an interrupt. `withContext(Dispatchers.IO)` alone moves it off the caller's thread,
  but a cancel then waits for it to return. A call no interrupt stops is given its own timeout, or
  is closed when the coroutine is cancelled. `runBlocking` is for `main`, tests and code a blocking
  framework calls, never inside a coroutine.
- **Why.** Cancelled after 50 ms, a 600 ms sleep held `cancelAndJoin` for 602 ms under `withContext`
  and 51 ms under `runInterruptible`
  (https://kotlinlang.org/docs/cancellation-and-timeouts.html).
- **Probe.** Cancel the coroutine while the call blocks: `cancelAndJoin` returns at once.

## Launch a coroutine in a scope whose owner cancels it
`scope-is-cancelled-by-its-owner`

- **Rule.** Concurrent work inside a suspend function goes in `coroutineScope { }`, or
  `supervisorScope { }` where one child's failure should spare the rest, so that the function
  returns once its children have. Work that outlives the call goes in a scope with a lifecycle, a
  view model's, a request's or an application's, passed in and cancelled by its owner. `GlobalScope`
  and a `CoroutineScope(...)` nobody cancels are neither.
- **Why.** Work launched in `GlobalScope` ran to its end after its caller was gone; the same work in
  `coroutineScope` stopped with it (https://kotlinlang.org/docs/coroutines-basics.html).
- **Probe.** `git grep -nE 'GlobalScope|(Coroutine|Main)Scope\(' -- '*.kt'` lists the scopes, each
  with the line that cancels it.

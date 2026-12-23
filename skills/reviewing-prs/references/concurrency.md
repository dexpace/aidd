# Concurrency

The angle that holds each result to one answer under any interleaving, and each blocking or
asynchronous call to its caller's control: the thread-safety of what the change lets two threads
reach, locks taken as the repository requires, each blocking call's interruption or cancellation
honoured, cancellation in both directions across each asynchronous boundary, and the order of
steps, callbacks, events and closes. It loads `aidd:designing-code` and `aidd:verifying-changes`.
The platform's `go-reviewing-prs` or `jvm-reviewing-prs` skill, where the repository enables one,
names its locks, interrupts and race checks. A change reaching nothing two threads share and no
blocking or asynchronous call settles the angle in one line.

1. List each field, collection, cache and resource the change lets two threads reach, with the
   lock, immutability or confinement guarding it. A thread-safety claim in a doc comment or the PR
   body holds only by a concurrent test that fails with the guard removed, run under the
   platform's race detector where it has one.
2. List each lock the change adds or takes, and the kind of lock the repository requires. For each,
   read the code it holds the lock across: a blocking call, a callback or a second lock inside it
   is a deadlock or a stalled thread to probe.
3. Interrupt or cancel each blocking call the change adds or alters while it waits, and read that
   the caller learns of it as the repository's contract says, with no interruption swallowed; that
   the failure is classified as not retryable, so no retry re-issues it; and that each loop bounded
   by user input (retry attempts, pages, streamed events, drain loops) checks for cancellation at
   the top of each iteration.
4. Cancel each asynchronous call from the caller's side (the returned future, a stream's
   subscription, a coroutine or a task) and from the underlying client's, at each stage it can be
   in: queued, sending, waiting for a response, streaming a body. The other side stops, its body
   and connection are released, and the call completes exactly once.
5. Race each check-then-act, close and completion the change writes against its neighbour: a close
   during a read, two completions of one future, a callback after cancel, a retry's wait against a
   cancel. Read each order the change relies on (steps, events, pages, listeners) in both orders
   where two can arrive together.
6. Follow what thread-local or logging context carries across each thread hop the change adds.

The matrix is each shared state, lock, blocking call and asynchronous boundary, with the
interleaving, interrupt or cancellation run on it and both trees' results.

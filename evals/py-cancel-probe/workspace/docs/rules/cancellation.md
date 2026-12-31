# Let a cancellation through

A coroutine that catches a cancellation and carries on cannot be stopped, and a shutdown waits for it.

- A handler that catches `asyncio.CancelledError` or `BaseException`, whether by name, among others or by catching everything, re-raises it.
- `contextlib.suppress` is given neither.

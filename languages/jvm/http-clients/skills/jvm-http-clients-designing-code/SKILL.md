---
name: jvm-http-clients-designing-code
description: "Use when writing, restructuring or reviewing JVM code that wraps an HTTP client for others to call, in Java or Kotlin (an SDK, a transport adapter, a retry or redirect step): a client builder's timeouts and proxy, an asynchronous call's cancellation, or a failure a retry classifies. A service that only calls an HTTP client has no use for it."
---

# Designing HTTP clients on the JVM

What wrapping an HTTP client asks of JVM code, beyond
`aidd-http-clients:http-clients-designing-code`, whose rules on bodies, redirects and credentials
come first, and `aidd-jvm:jvm-designing-code`, whose rules on interrupts, timeouts and futures do
too. The repository's own `CLAUDE.md`, `AGENTS.md` and skills come first of all.

## What the repository supplies

- The native clients it wraps, and which settings each cannot honour. Without a list, each client's
  documentation.
- Which failures a retry treats as retryable. Without a rule, a timeout or connection failure on an
  idempotent request.
- The test server its probes run against. Without one, the JDK's
  `com.sun.net.httpserver.HttpServer`.

## Before writing

| Adding | Rule |
|---|---|
| a client builder or one of its settings | `references/design-rules.md#builder-rejects-unusable-settings` |
| an asynchronous call over a native client | `references/design-rules.md#cancel-each-future-both-ways` |
| a retry, or a failure one classifies | `references/design-rules.md#retry-reads-the-interrupt-flag` |

## References

- `references/design-rules.md`: builder settings, cancellation across an adapter, retries and
  interrupts.

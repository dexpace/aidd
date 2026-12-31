---
name: http-clients-designing-code
description: "Use when writing, restructuring or reviewing code that sends HTTP requests, in any language (a client, an SDK, a transport adapter): placing a value in a URL path, encoding or decoding a body, sending a request again on a retry, redirect, authentication replay or next page, following a URL a response supplied, attaching a credential, reading a live stream such as server-sent events, or closing a response."
---

# Designing HTTP clients

The HTTP-client part of `aidd:designing-code`, which comes first: its rules hold here, and this
skill adds those on what such code sends and receives. In a review it serves the robustness angle
(`aidd:reviewing-prs/references/robustness.md`). The repository's own `CLAUDE.md`, `AGENTS.md` and
skills come first of all. The `jvm-http-clients-designing-code` skill, where the repository
enables it, adds what the JVM asks.

A **native client** is the HTTP library the code calls, and an **adapter** the code wrapping one. A
**one-shot** body can be written only once; a **replayable** one can be written again. The **seed
origin** is the scheme, host and port of the first request, before any redirect or next page. An
**internal marker** is a header the code adds for its own steps to read, never for the server.

## What the repository supplies

- Its specification of what goes on the wire, where it has one: which requests are sent again, which
  redirects are followed, and which headers are its own. Without one, the HTTP standard and the
  server's documentation.
- How a body says it is replayable. Without a way, one built from bytes or text is, and one read
  from a stream is not.
- Where every request passes (its terminal dispatch), the smallest pipeline it offers, and each
  transport adapter. Without one named, each function that calls the native client.
- How a credential is set, and the headers that can carry one. Without a list, `Authorization`,
  `Cookie`, every header the code fills from a secret, and `Proxy-Authorization`, which goes to the
  proxy alone, on a followed request too.
- The test server its probes run against. Without one, a server on a loopback port that records what
  it receives.

## Before writing

| Adding | Rule |
|---|---|
| a value placed in a URL path | `references/design-rules.md#path-parameter-rejects-dot-segments` |
| text encoded into a body, or decoded from one | `references/design-rules.md#charset-from-the-media-type` |
| a body written through a pipe or a native client's sink | `references/design-rules.md#body-write-failure-aborts` |
| a path that may send a request again (a retry, a redirect, an authentication replay, a next page, a fallback) | `references/design-rules.md#one-shot-body-written-once` |
| a wait or a count a server names | clamp it before converting or multiplying it (`aidd:designing-code/references/boundaries.md#outside-numbers-cannot-overflow`) |
| a parser, preview or wrapper over a response's stream | `references/design-rules.md#no-read-ahead-on-a-live-source` |
| an exit from code holding a response | `aidd:designing-code/references/boundaries.md#close-what-you-abandon` |
| a loop, iterable or stream over pages, responses or events | `aidd:designing-code/references/boundaries.md#views-release-on-every-exit`; end at a link seen before (`aidd:designing-code/references/design-rules.md#bound-what-callers-and-servers-size`) |
| a request to a URL a response supplied | `references/design-rules.md#credentials-stay-with-the-seed-origin`, `references/design-rules.md#redirect-safety-at-the-choke-point` |
| a check or header rule every request needs | `references/design-rules.md#redirect-safety-at-the-choke-point` |
| an adapter over a third-party HTTP client | `aidd:designing-code/references/deciding-once.md#native-defaults-pinned`, `aidd:designing-code/references/boundaries.md#failures-surface-as-the-declared-type` |
| a URL, header or credential in a log, message or string form | `aidd:designing-code/references/boundaries.md#secrets-leave-only-through-a-redactor` |

## References

- `references/design-rules.md`: values in a URL path, body charsets, failed and repeated body
  writes, live streams, and credentials and safety checks across redirects.

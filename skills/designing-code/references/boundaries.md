# Boundaries

What code does where it meets the outside: a value or number it does not define, body text and a URL
path; how a failure surfaces, and what a failure raised while handling one keeps; how a body is
sent, sent again or read; how a response, view or close guard is released; and where a credential
or secret may go. `references/design-rules.md` and `references/deciding-once.md` hold the other
design rules. Seven rules here hold only for code sending HTTP requests, or a parser on a network
stream: `charset-from-the-media-type`, `path-parameter-rejects-dot-segments`,
`body-write-failure-aborts`, `one-shot-body-written-once`, `no-read-ahead-on-a-live-source`,
`close-what-you-abandon` and `credentials-stay-with-the-seed-origin`. They wait here for a domain
plugin to move to (dexpace/aidd#2).

## Map a value from outside the code with a branch for unknown values
`total-mapping-of-foreign-values`

- **Rule.** A function mapping a value the code does not define (a dependency's enum, a protocol
  version, a server's status code) onto its own type has a branch for unknown values, a default or
  a generic instance, that matches its documentation, and a test passing an unlisted value. It
  never throws on, or rejects, a value it does not list.
- **Why.** A status lookup threw on vendor codes such as 499 and 520–526 until dexpace/java-sdk#8;
  a protocol mapping throws on HTTP/3 from a newer runtime, though its documentation promises
  HTTP/1.1 (dexpace/java-sdk#280).
- **Probe.** Pass each mapping a value its source can produce and it does not list: it returns the
  documented fallback.

## Make arithmetic on outside numbers saturate, clamp, fail soft, or wrap as a requirement says
`outside-numbers-cannot-overflow`

- **Rule.** Arithmetic on a number from a server, a configuration value or a long-lived counter
  saturates, clamps, is caught or, where a requirement says so, wraps, never going negative or
  throwing where its caller expects no failure: a duration factory or unit conversion may throw on
  overflow, and a 32-bit counter wraps negative. An accessor documented never to throw returns its
  default on overflow.
- **Why.** A Digest nonce count rendered negative after 2^31 requests (dexpace/java-sdk@c1fe733);
  an out-of-range retry delay overflowed a nanosecond conversion mid-retry until dexpace/java-sdk#8;
  parsing a configured duration of `200000000000000d` throws (dexpace/java-sdk#291).
- **Probe.** Feed each such site the largest value its source can send: the result is clamped or the
  documented default, never a failure or a negative.

## Encode and decode body text in the charset its media type declares
`charset-from-the-media-type`

- **Rule.** Code turning text into body bytes, or body bytes into text, uses the charset its media
  type declares, falls back to UTF-8 only when none is declared or it is unknown, and names the
  charset it used in any `Content-Type` it emits.
- **Why.** Log previews decoded every body as UTF-8 (dexpace/java-sdk#25, fixed by
  dexpace/java-sdk#99); a body built from a string and a Latin-1 media type encodes UTF-8 under a
  Latin-1 `Content-Type` (dexpace/java-sdk#299).
- **Probe.** `git grep -n -i -E 'utf[-_]?8'` lists the sites; each with a media type in reach takes
  its charset. `héllo` under `text/plain; charset=ISO-8859-1` is 5 bytes, not UTF-8's 6.

## Reject `.` and `..` as a value placed in a URL path
`path-parameter-rejects-dot-segments`

- **Rule.** Code placing a caller- or server-supplied value into a URL path rejects a value equal to
  `.` or `..`. Percent-encoding the dots is no defence: URL libraries normalise `%2e%2e` as `..`.
  Where `%` passes through unescaped, as a reserved expansion would, the encoded spellings are
  rejected too.
- **Why.** A request assembler turned `id=".."` under `/accounts/{id}/statements` into
  `/accounts/../statements`, which the HTTP client normalised to another resource
  (dexpace/java-sdk#267).
- **Probe.** Fill a path template's parameter with `..`, then `.`, then `%2e%2e` where `%` passes
  through: building the request fails for each.

## Surface each failure of a public operation or plug-in as a type its contract names
`failures-surface-as-the-declared-type`

- **Rule.** Every failure of a public operation or plug-in implementation surfaces as a type its
  signature, documentation or specification names. An adapter maps a library failure its contract
  does not declare to a declared type, with the original as cause. A category type is the supertype
  of the specific ones it covers, so catching the category catches each.
- **Why.** A client library's argument failure for a body-less POST escaped the transport's
  `execute` until dexpace/java-sdk#82; catching the server-error category missed a 500, whose type
  extended the general HTTP failure instead (dexpace/java-sdk#250).
- **Probe.** Send a request the wrapped client rejects, such as a URL whose query holds a space,
  through each adapter: the failure is a declared type.

## Attach a failure raised while handling another to the original, never in its place
`secondary-failure-keeps-the-original`

- **Rule.** A failure in a cleanup, close, fallback, retry trail or error-body read, while a failure
  or error status is in flight, is attached to the original (as suppressed, or however the language
  records a second failure), and the original propagates with its type and data. A fatal error
  propagates alone, with no trail.
- **Why.** A re-driven one-shot body's state failure hid the I/O failure (dexpace/java-sdk#16, fixed
  by dexpace/java-sdk#82); a failed read of an error body surfaces an I/O failure in place of the
  404's type (dexpace/java-sdk#255).
- **Probe.** Make each cleanup a change adds throw while a failure is in flight: the original
  surfaces, the cleanup's failure attached.

## Fail the send when a request body's write fails
`body-write-failure-aborts`

- **Rule.** Where an adapter pumps a request body's write into a pipe or the native client's sink, a
  failure of that write reaches the native client as an error, never an end of stream: no cleanup
  closes the pipe or sink normally on the failure path, and the send fails rather than ship a
  truncated body. A test fails a body write midway through each adapter.
- **Why.** A transport closed its pipe normally after the body's write threw, so a 128 KiB body
  failing after 8 KiB reached the server chunked as 8 KiB and the call returned 200
  (dexpace/java-sdk#229, fixed by dexpace/java-sdk#141).
- **Probe.** Send a replayable body failing midway, so a piped path runs, through each adapter to a
  test server: the call fails, and the server records no complete request.

## Check replayability before any path writes a request body again
`one-shot-body-written-once`

- **Rule.** A path that may send a request more than once (a retry, a redirect, an authentication
  replay, the next page, an adapter's fallback or re-subscription) writes its body again only if the
  body says it is replayable, else declines, never buffering it whole to make it replayable where
  the specification does not allow it. A one-shot body is written at most once.
- **Why.** Retries re-sent one-shot PUT bodies and masked the 503 with a state failure
  (dexpace/java-sdk#13); a transport's fallback re-drove a consumed body (dexpace/java-sdk#82);
  every pagination strategy sends the first request's one-shot body again for page 2
  (dexpace/java-sdk#319).
- **Probe.** Drive each re-sending path with a one-shot body over a stream without mark support: the
  second send declines, and no write runs twice.

## Read no byte past what the consumer asked for on a live source
`no-read-ahead-on-a-live-source`

- **Rule.** A parser or wrapper between a network source and its consumer returns as soon as the
  bytes it holds complete the unit asked for: it looks past a delimiter only into bytes already
  buffered, and does not drain ahead to fill a preview before handing the response on.
- **Why.** After a lone CR, a server-sent-events reader asked whether its source was exhausted, so
  `data: a\r\r` waited for the next event's bytes (dexpace/java-sdk#258); with body logging on, a
  preview drained before the response was returned, so an event stream waited for the cap
  (dexpace/java-sdk#448).
- **Probe.** Give the parser a source that throws once its bytes are served: it returns the unit for
  every delimiter spelling.

## Close each response a path drops, and leave open the one it returns
`close-what-you-abandon`

- **Rule.** At each exit of code holding a response or other closeable (a throw from a caller's
  predicate, hook, logger or request rebuild, a transform to failure, a cycle or cap stop), what the
  code drops is closed before the exit, a close failure attached to the one in flight, and what it
  returns stays open. One close-on-throw guard spans the region, not one per call, and a test per
  exit counts closes
  (`aidd:verifying-changes/references/tests-that-bite.md#failure-path-tests-count-closes`).
- **Why.** A redirect step leaked the 3xx when rebuilding the request threw, then closed the one it
  returned on a cycle (dexpace/java-sdk@b86a98c, dexpace/java-sdk@796d9b6); a throwing retry
  predicate leaked until dexpace/java-sdk#13; a throwing redirect predicate still leaks it
  (dexpace/java-sdk#282).
- **Probe.** A throwing caller predicate over a 302 whose body counts closes surfaces with one
  close.

## Release a resource-holding view on every exit, a short-circuited stream included
`views-release-on-every-exit`

- **Rule.** An iterable, iterator or stream over closeable pages, responses or events releases what
  it holds at exhaustion, on a failure, and on an early break or short-circuiting terminal operation
  (find-first, limit, any-match) followed by close. A stream type built over it registers that
  release on its own close hook, so closing the stream alone releases it.
- **Why.** A paged iterable leaked a connection on partial consumption (dexpace/java-sdk#30, fixed
  by dexpace/java-sdk#202); find-first over its page stream stranded the held page, as the stream
  had no close hook (dexpace/java-sdk#203, fixed by dexpace/java-sdk#207).
- **Probe.** Over a close-counting resource, a test per exit releases it; drop the close hook's
  registration and a test fails.

## Set a close-once guard whether or not the close throws, on every close path
`close-once-guard-in-finally`

- **Rule.** A guard promising a single close is set by a compare-and-set before the close, or in a
  `finally` or deferred block around it, and every path that closes the resource (the wrapper's
  close, a handed-out source's close, a drain) goes through that one guard.
- **Why.** A logging response body closed its delegate twice when an inner source bypassed the guard
  (dexpace/java-sdk#15, fixed by dexpace/java-sdk#80), when a drain failure left it unset
  (dexpace/java-sdk@ccc72c7), and when a throwing close left it unset (dexpace/java-sdk#115, fixed by
  dexpace/java-sdk#137).
- **Probe.** A resource whose close throws, closed twice through each path, is closed once; move the
  guard's set out of the `finally` and the test fails.

## Send no credential with a request re-aimed off the seed origin by a response
`credentials-stay-with-the-seed-origin`

- **Rule.** A request built for a URL a response supplied (a redirect's `Location`, a `Link`
  `rel="next"`, a 401 replay) whose target leaves the seed origin or drops to `http` carries no
  credential: none copied from the sent or template request, whether authentication or the caller
  set it, and none re-added by a step or challenge hook. A fixed list of stripped headers misses a
  custom credential header.
- **Why.** A redirect forwarded a custom API-key header to the foreign host (dexpace/java-sdk#228); a
  challenge-hook subclass replayed it there over `http` (dexpace/java-sdk#244); a cross-origin
  `Link` carried `Authorization` (dexpace/java-sdk#268).
- **Probe.** With a custom-header key credential, a client answering 302 to another host records a
  second request without the header.

## Let a secret reach a log, message or string form only through a redactor
`secrets-leave-only-through-a-redactor`

- **Rule.** A URL, header set, credential or proxy setting reaches a log field, an exception message
  or cause, or a string form only through a redactor or a masking string form; a type whose string
  form the language generates overrides it, and context folded into log events stays
  allow-listed. Read each new log field, message template and such type against the specification's
  redaction requirements.
- **Why.** A proxy setting logged the proxy URL's `user:pass@` at WARN (dexpace/java-sdk#231);
  headers, requests and an authorization header print `Authorization` and `Cookie` values
  (dexpace/java-sdk#303); a bearer token's string form printed the token until dexpace/java-sdk#8.
- **Probe.** List the log fields named for a URL, each passing a redacted form, and the types with a
  generated string form, each holding no secret.

## Build a redactor's output only from parts it split out and judged safe
`redactor-masks-what-it-cannot-parse`

- **Rule.** A redactor emits only the components its parser split out and classified. It returns
  its input verbatim only where the parse proved every secret-bearing part absent, never on a fast
  path keyed to a parser field that can read null while the text still holds the part, nor on a
  parse failure; a part its split leaves joined (a second `@`, a `;` pair, a fragment's `key=value`
  token, an unknown scheme) is masked.
- **Why.** A second `@` made the URL's user-info read null, so the fast path logged the password
  (dexpace/java-sdk#230); `;sig=` rode an allow-listed value (dexpace/java-sdk#313); fragment
  `key=value` tokens were logged verbatim until dexpace/java-sdk@6458a94.
- **Probe.** Read each verbatim return; redacting `https://bob@corp.com:TOKEN@api.example.com/v1`
  leaves no `TOKEN`.

# HTTP client design rules

What code that sends HTTP requests does with a value it places in a URL path, a body it encodes,
sends, sends again or decodes, a stream it reads, a response it drops or returns, and a request it
re-aims where a response says. `aidd:designing-code` holds every other design rule, and holds here
too.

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

## Hold each request-safety property on the path every request takes
`redirect-safety-at-the-choke-point`

- **Rule.** A safety property every request needs (no internal marker header on the wire, only
  `http` and `https` targets followed, a followed 303 re-issued as a body-less GET) holds where
  every request passes, the terminal dispatch or the follow branch, not in an optional step, a
  default predicate a caller can replace, or a failure a library happens to raise. Test each under
  the smallest pipeline the code offers and with a follow-everything predicate.
- **Why.** The internal marker reached a foreign host under the standard preset
  (dexpace/java-sdk#219); a `file:` target was followed (dexpace/java-sdk#245); a custom predicate
  re-sent a POST body on 303 (dexpace/java-sdk#246).
- **Probe.** Through the smallest pipeline, a cross-origin 302 sends no marker, a `file:` `Location`
  is not followed, and a 303 under a follow-everything predicate sends a body-less GET.

# Deciding once

Where a fact is decided, once and by one implementation every path reaches: a fact, policy or
constant; a rule every spelling and implementation must honour; how several declarations of one
thing fold; what a remembered reading's key holds; the precedence of merged log keys; what a model
rejects; which side owns a wrapped client's default; and the safety checks every request passes.
`redirect-safety-at-the-choke-point` holds only for code sending HTTP requests, and waits here for
a domain plugin to move to (dexpace/aidd#2).
`references/design-rules.md` holds the other design rules.

## Decide a fact, policy or constant once, and ask the code that decides it
`decide-once`

- **Rule.** Before writing a predicate, classifier, formula, limit, default, constant or helper,
  search for code deciding it (`aidd:reviewing-prs/references/reuse.md#mechanism-exists`) and call
  it. A fact one phase sets and another acts on is recorded on the value read later or asked of the
  deciding code; a phase that cannot says why in a comment. A value two sites need (twin stacks, a
  sync path and its async mirror) is declared once, in the narrowest scope both reach. A library's
  reading takes `references/deciding-once.md#call-the-librarys-reading`.
- **Why.** Two predicates for one fact parted (dexpace/morphic#2077), another drifted thrice
  (dexpace/morphic#138, dexpace/morphic#1053, dexpace/morphic#2009); two retry stacks drifted on
  defaults, jitter and 408 (dexpace/java-sdk#38); one buffer size was declared seven times
  (dexpace/java-sdk#348).
- **Probe.** `git grep -n` each predicate or constant behind a later phase, over every kind it
  decides.

## Call a library's reading rather than mirror it
`call-the-librarys-reading`

- **Rule.** Where a library the code depends on already reads a value (parses a reference, resolves
  a URI, classifies a node), call it. Where its reading contradicts the standard it implements, the
  override sits in one function every reader calls. A mirror stays only where no library call
  answers, held by a differential against the library over every token kind it treats specially.
- **Why.** Re-derived readings missed checks the library made (dexpace/morphic#563); a library read
  an absolute URL's path as a file path against RFC 3986, so one override serves every reader
  (dexpace/morphic#1849, dexpace/morphic#1850); a first-key-wins pre-scan mirroring the library's
  read let a redeclared self-reference through (dexpace/morphic#95).
- **Probe.** Plant the library's answer back in place of an override, or change a mirror's answer
  for one token kind: a test fails.

## Implement a rule once for every spelling and implementation
`one-rule-one-implementation`

- **Rule.** A rule the specification states once for every place it can be written, or that every
  implementation of an interface must honour, is implemented once, in the lowest module each
  reaches, each keeping only its own mapping. A helper a sibling holds, or the shared module keeps
  private, moves there or is widened, never copied. An implementation per spelling leaves mixed
  spellings to none of them.
- **Why.** Separate lowerings of one composition rule, standalone, beside another keyword and on its
  entries, let a mixed spelling fall between them (dexpace/morphic#2110, dexpace/morphic#2129). A
  warning's dedup and its test (dexpace/java-sdk#390), a close helper (dexpace/java-sdk#396) and a
  proxy selector (dexpace/java-sdk#392) were copied into both transports.
- **Probe.** Run the mixed spelling beside each pure one; grep the implementations for each helper,
  listing copies beside the shared one.

## Fold several declarations of one thing from the whole set
`fold-the-whole-set`

- **Rule.** A merge of several declarations of one thing chooses from all of them at once, never
  folding each into what the ones before it left (where it cannot, it folds in steps by
  `references/deciding-once.md#stage-a-stepwise-fold`); refuses values the result cannot admit
  before any first-wins tiebreak; reports every drop; and bounds any pairwise judgement it makes.
  Sweep it with three declarations in all six orders, as pairs cannot show a chain's order
  dependence.
- **Why.** A merge first folded a field's declarations as a chain, so `int32, uint32, uint16`
  reported an overlap and kept `uint32` verbatim while `uint16, int32, uint32` reported nothing; a
  741-pair sweep was clean, and only triples showed it (dexpace/morphic#1000).
- **Probe.** The triple sweep in every order gives each result and report alike, up to the ties the
  merge reports.

## Stage a stepwise fold's items and register them once
`stage-a-stepwise-fold`

- **Rule.** Where a fold cannot choose from the whole set at once
  (`references/deciding-once.md#fold-the-whole-set`) and runs in steps, each making an item at an
  identity a registry holds once, hold each step's item in a working set keyed by that identity,
  read that set before the registry at every later step, and register once after the last step, so
  only the final item is registered and one no later step keeps never is.
- **Why.** A ring of three models each redeclaring `id` as another enum, folded pairwise with each
  step registered, ended in a registry refusal and kept the first fold's `b, c, d` where the
  intersection of all three is `c, d` (dexpace/morphic#2370).
- **Probe.** `references/deciding-once.md#fold-the-whole-set`'s triple sweep runs with no registry
  refusal and to one registry; a plant registering each step's item makes it refuse.

## Key a remembered reading on everything it reads that can vary
`remembered-reading-keys-what-it-reads`

- **Rule.** A remembered reading's key, a memo's or a cache's, holds everything the reading reads
  that can differ between callers: the context's document, through it its dialect or version, and
  what a function or interface it is handed answers by
  (`references/deciding-once.md#handed-in-answers-join-the-key`).
- **Why.** A memo keyed a decision by schema alone while reading the context's dialect rules,
  leaking the first caller's dialect across documents (dexpace/morphic#1996, dexpace/morphic#2093).
- **Probe.** List what the reading and its callees read off the context
  (`references/deciding-once.md#context-reads-listed-by-type`); each that can differ between
  callers sits in the key.

## Key a remembered reading on what a function or interface it is handed answers by
`handed-in-answers-join-the-key`

- **Rule.** A function or interface a remembered reading is handed, as the receiver or a parameter
  of the memo's caller or a field of one, is read too: the key holds what its answers vary by, or it
  answers alike for every caller, listed by type
  (`aidd:verifying-changes/references/sweep-every-site.md#sweep-a-typed-mechanism-by-type`).
- **Why.** A merge read through a handed-in declaration context answering per asking document,
  which no context read shows (dexpace/morphic#2319).
- **Probe.** Through a call graph, list each function- or interface-typed value in the memo caller's
  receiver, parameters and their fields, a closure under its own, and read what each answers by.

## List a remembered reading's context reads by type
`context-reads-listed-by-type`

- **Rule.** List what a reading and its callees read off a context by type
  (`aidd:verifying-changes/references/sweep-every-site.md#sweep-a-typed-mechanism-by-type`): each
  call to a method of the context's types, through a call graph that reaches a closure passed as a
  value, the reading's own body included; and each read of the context's fields by name, other
  types' fields of that name included, so each line is read.
- **Why.** A grep by the names most transforms give a context missed a read through another
  variable and calls through four other names (dexpace/morphic#2379).
- **Probe.** The call graph's calls into the context's types, and a grep for each of its field
  names, list each read the reading makes.

## Decide once the precedence of the keys a log event merges from several sources
`one-precedence-for-merged-keys`

- **Rule.** When one structured log event takes keys from several sources (the event-name tag,
  per-event fields, the logger's global context, a folded diagnostic context), precedence is decided
  once, before an append that does not replace, and every source, one added later included, passes
  through that check. A test sets each source's key against each other source's and asserts it
  appears once, with the winning value.
- **Why.** A key in both the global context and a per-event field was emitted twice
  (dexpace/java-sdk#12, fixed by dexpace/java-sdk#81), and the event-name tag collided with a user
  key (dexpace/java-sdk#116, fixed by dexpace/java-sdk#132).
- **Probe.** Delete the reserved-key check from one source's emission: the collision test fails.

## Reject on every path into a model what the specification has the model reject
`model-rejects-what-the-spec-rejects`

- **Rule.** Every path into a model type (each constructor, builder method, setter, bulk copy and
  parser) rejects what the specification has the model reject, such as a blank or control-character
  header name, a body on a method that takes none, or a malformed or relative URL. A check at one
  path holds at every other, a bulk copy carrying a value an unchecked path admitted included. A
  test builds each bad value through each path.
- **Why.** Header names holding CR/LF (dexpace/java-sdk#140) and a GET with a body
  (dexpace/java-sdk#135) built, then one transport threw where the other dropped them; non-ASCII
  headers built and both transports dropped them (dexpace/java-sdk#207).
- **Probe.** Build each bad value through each path into the model: each fails at build time.

## Decide whether the code or the wrapped client owns each of its defaults
`native-defaults-pinned`

- **Rule.** For each third-party client an adapter builds, list its defaults acting on what callers
  see (decompression, retries, follow-ups, what a timeout bounds, body framing), decide whether the
  adapter or the client owns each, and set each one the adapter's contract contradicts, so sibling
  adapters match. Test each as
  `aidd:verifying-changes/references/tests-that-bite.md#transport-test-at-the-wire` says.
- **Why.** One HTTP client re-sent a POST after a 503 with `Retry-After: 0` (dexpace/java-sdk#274);
  a gzip body reached callers decoded through one transport, raw through the other
  (dexpace/java-sdk#212).
- **Probe.** Against a test server, each listed default acts alike through each adapter: for an HTTP
  client, a POST answered 503 with `Retry-After: 0`, then 200, reaches it once, and a gzip body
  reads alike.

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

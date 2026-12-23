# Conformance

The angle that holds the change to the repository's normative specification, with the authority
and the exceptions its `CLAUDE.md` gives it: each behaviour the change touches meets every
requirement it falls under, by ID, at every position and in every spelling that requirement
covers, and meets each external text the requirement names. Code that disagrees with a requirement
is a defect in the code, never a reason to read the requirement so that it fits. It loads
`aidd:verifying-changes`. A repository with no normative specification settles the angle in one
line, its design documents taking `references/design-documents.md#review-design-rules`.

1. List the requirements each touched behaviour falls under: grep the specification by its
   subsystem's ID prefix and by the behaviour's own words, read each hit's section whole, and
   follow each requirement it cites by ID.
2. Search the tracker for each requirement's ID, quoted so GitHub matches it whole
   (`gh issue list --state all --limit 1000 --search '"<ID>"'`); a recorded contradiction or
   decision decides that requirement's cell.
3. Run each requirement's conformance clause on the head and on `$main`, as a probe or a scratch
   test, over every case its text names: each method, kind, spelling, path and backend it covers.
   A **MUST** the head fails where `$main` passes, or that the change exposes, is an `issue:`; one
   failing alike on `$main` outside the change's mechanism is filed or cited to its open issue
   (`references/findings.md#rank-by-what-was-shown`). A **SHOULD** the change departs from is an
   `issue:` unless the departure is deliberate and documented where the next reader reaches it.
4. Where a requirement defers to an external text (an RFC, a WHATWG or W3C standard, a semantic
   convention), read the section it names and probe the cases that text adds: each spelling it
   allows (case, whitespace, quoting, an empty or repeated value) and each it forbids. What the
   code sends or reads takes `references/design.md#wire-rule-through-every-library` and
   `references/design.md#wire-rule-read-back`; telemetry named for a convention takes
   `references/conformance.md#otel-names-follow-the-convention`; and a handler of a standard scheme
   takes `references/conformance.md#auth-scheme-input-crossings`.
5. A change altering a requirement's behaviour amends that requirement in the same PR, and takes
   `!` when it breaks (`aidd:shipping-prs/references/commits-and-prs.md#breaking-change-marked`). A
   behaviour the change adds that no requirement covers is named in the report, and each sentence
   the change writes in the specification takes
   `references/claims-and-process.md#normative-sentence-probed`.

The matrix is each requirement by ID with every case its text and its external texts name, and each
case's result on both trees.

## Hold telemetry named for a published convention to that convention's text
`otel-names-follow-the-convention`

- **Rule.** A span or instrument named after an OpenTelemetry semantic convention, such as
  `http.client.request.duration` or an HTTP client span, takes that convention's unit and required
  attributes and sets error status as it says, read against the convention text, whether or not a
  requirement of the repository holds it there.
- **Why.** A duration histogram recorded `ms` where the convention says seconds
  (dexpace/java-sdk#263); spans never recorded `http.response.status_code` or marked a 4xx or 5xx as
  an error (dexpace/java-sdk#262).
- **Probe.** `git grep -n -A2 '<instrument name>'` over the production sources prints the unit each
  instrument declares, and a grep for the span API's attribute and status setters lists each one
  the convention requires.

## Check each crossing of a standard scheme's optional inputs, through the real request
`auth-scheme-input-crossings`

- **Rule.** A change to a handler of a standard's scheme, such as HTTP authentication, is read
  against the standard at each crossing of its optional inputs: each
  option with and without each other (Digest's `-sess` with and without `qop`); each target form
  (origin, absolute, `CONNECT`); a `charset` with non-ASCII values; a credential
  holding the delimiter (a Basic user-id's `:`). Each crossing's test sets the header on the real
  request type, whose validation a string assertion skips.
- **Why.** `MD5-sess` without `qop` hashed a `cnonce` it never sent (dexpace/java-sdk#288); a
  `CONNECT` challenge rendered `/` as its `uri` (dexpace/java-sdk#290); `José` yielded a header the
  request type rejects (dexpace/java-sdk#251).
- **Probe.** Answer a `qop`-less `MD5-sess` challenge twice with the same inputs: answers carrying
  no `cnonce` whose `response` values differ hash a `cnonce` they never sent.

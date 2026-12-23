# Robustness

The angle that treats every input as hostile, since deep, cyclic and huge inputs, and whatever a
server, a caller or a plugged-in provider sends, are normal input: each new loop, recursion, queue,
buffer, retry and hop has an explicit limit, each resource the change opens is closed on every
path, a failure in code the module does not own reaches the caller as its contract says, a
cancelled run stops, no read leaves what the run allows, and no credential leaves where it belongs.
It loads `aidd:designing-code`, which holds the security rules; for code that sends HTTP requests,
the `http-clients-designing-code` skill, where the repository enables it, which holds those on
request bodies, responses, redirects and credentials; and the repository's own skill for measuring
cost where it has one.

1. Name the limit on each loop, recursion, queue, buffer, retry and hop the change adds, in code or
   in a rule a design document states, and what the work grows with under it
   (`aidd:designing-code/references/design-rules.md#bound-the-product`), each part of its charge held
   to the cost it represents
   (`aidd:designing-code/references/design-rules.md#charge-each-part-to-its-cost`). A count held to
   a limit counts through the repository's budget mechanism where it has one. A charge the change
   widens re-measures what its comments state
   (`references/robustness.md#remeasure-a-widened-charge`).
2. Hold each limit at N and N+1 by lowering it by one at each site, and bound what a server or a
   caller sizes (`aidd:designing-code/references/design-rules.md#bound-what-callers-and-servers-size`).
3. Build the shapes that grow the work fastest, deep, wide, cyclic, aliased and chained across
   inputs, and run them on both trees. A crash or exhaustion on the head that `main` survives is an
   `issue:`.
4. Close each resource the change opens (a response body, a stream, a connection, a page, an
   executor, a file) on every path: success, each failure, cancellation and abandonment, what a path
   drops closed before it exits and what it returns left open
   (`aidd:designing-code/references/boundaries.md#views-release-on-every-exit`,
   `aidd:designing-code/references/boundaries.md#close-once-guard-in-finally`), the code's own
   resources only, as one the caller brought is the caller's to close.
5. Throw or return each callee's failure, a plugged-in provider's and a foreign library's included,
   and read what the caller gets: its type, its message, and whether the original is kept as the
   cause. A crash in code the package does not own becomes an error at the boundary the repository
   names for it.
6. Cancel the run inside each new long stretch
   (`aidd:verifying-changes/references/claims.md#cancellation-gaps`), and feed each new read of a
   file or the network a reference leaving the input's directory or allowed hosts: only an option
   the caller sets may let it through.
7. Carry a credential (an `Authorization` or `Proxy-Authorization` header, a token, a password, a
   cookie) through each path the change touches, and read each log line, string form, error
   message, metric and redirected request for it: it appears redacted, or not at all
   (`aidd:designing-code/references/boundaries.md#secrets-leave-only-through-a-redactor`,
   `aidd:designing-code/references/boundaries.md#redactor-masks-what-it-cannot-parse`).
8. Reach each guard from every input route, the routes a change joins included
   (`references/robustness.md#new-route-open-bugs`); for each runtime behaviour a design document
   states, bound what a caller or a server controls
   (`references/robustness.md#runtime-rule-bounds-what-a-server-sends`); and read a guard of a
   boundary whole after its last design change
   (`references/robustness.md#boundary-guard-read-whole`).

The matrix is each new limit, resource, foreign call, read and credential path, with the input that
tests it and both trees' results.

## A new route inherits the old route's open bugs
`new-route-open-bugs`

- **Rule.** When a change makes X "work as Y does", rewrite each open repro of Y
  (`gh issue list --state open --limit 1000 --search "<mechanism>"`) into X's spelling and run both
  trees. A new crash path is a regression even when its root is an open issue. Check merged and
  open PR bodies for hand-offs: `gh pr list --state all --limit 1000 --search "#<N> in:body"`.
- **Why.** A mapping resolved "as a reference would" made a reference-only crash reachable
  (dexpace/morphic#564, dexpace/morphic#749), and another reached an unbounded library recursion
  (dexpace/morphic#763).
- **Probe.** The report lists each open repro the search returned, rewritten in X's spelling, with
  its result on both trees.

## Re-measure a budget's stated margin when a change widens its charge
`remeasure-a-widened-charge`

- **Rule.** When a change widens what a budget, bound or limit charges, `git grep -n` its name
  across comments and documents for a stated margin or measured figure, rerun each on base and
  head, and give both. The comment sits outside the diff, so a sweep of the diff's claims never
  reaches it.
- **Why.** A change made an expansion budget charge what one construct's operations copy, and the
  4.3x margin its default's comment states fell to 1.6x on the input it names
  (dexpace/morphic#1470).
- **Probe.** The report gives each stated figure with its base and head reruns.

## Bound what a server or caller controls in a runtime rule
`runtime-rule-bounds-what-a-server-sends`

- **Rule.** For each runtime behaviour a design document states, name what a caller or a server
  controls in its input (a response body, a header, a cursor, a redirect target), and the work or
  memory that input can make it spend. Require a bound, or a reason none is needed.
- **Why.** A first draft formatted every decimal in plain notation, so a server cursor
  `1E+999999999` decoded from twelve characters would expand into a billion digits
  (dexpace/morphic#1743, dexpace/morphic#1744).
- **Probe.** `grep -nE 'writes|reads|sends|retries|follows' <document>`, and for each clause name
  the hostile response that grows it.

## Read a boundary guard whole after its last design change
`boundary-guard-read-whole`

- **Rule.** Code guarding a boundary, such as the addresses or hosts a request may reach, is read
  whole by one reader after its last design change. What it settles between askers is decided by a
  table of every order of askers by every route a request takes, redirects included, each row run;
  and that decision is a design change, read whole again.
- **Why.** Point reviews of an address guard found four defects while it was written; a whole
  reading found three more and a decision, settled by a table; reading it whole again found that
  decision serving a redirected read in one order and refusing it in the other
  (dexpace/morphic#1940).
- **Probe.** The report names the guard's last design commit, the whole reading after it, and each
  table row's verdict in both orders.

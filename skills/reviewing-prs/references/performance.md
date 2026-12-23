# Performance

The angle that asks what each piece of new work costs in time and memory, what it grows with, and
whether a correct alternative costs less. It loads the repository's own skill for measuring cost
where it has one; a cost read off the code is a `question:` until a probe counts it, and a count is
derived as `aidd:verifying-changes` says.

1. Name each loop, walk, recursion, copy, buffer, cache, growing collection and blocking wait the
   change adds, the input dimension it grows with and its worst shape; its limit is Robustness's.
2. Count its work at n, 2n and 4n on that shape, on both trees, with a probe counting what it does
   (calls, instructions, bytes copied, objects allocated), never wall-clock time alone; grow each
   dimension a nested loop iterates on its own, count in the process doing the work, and repeat the
   count across two rounds beside a control.
3. Price the path every input takes (`references/performance.md#price-common-path`), against the
   path a body, a page or a rare construct adds, and drive a loop the change reruns until it
   settles through many turns.
4. Read allocations on hot paths, each input the change reads whole where streaming suffices, each
   copy of a buffer per chunk, and each collection that keeps its peak after it is cleared.
5. Hold each cost the change states or weighs to the measure its kind takes, on an input where it
   can occur, and find where a small difference comes from by counting statements, not by guessing.

A finding gives the gap measured on both trees and the correct alternative closing it. The matrix
is each new piece of work with its growth, bound and measured cost.

## Price the common path
`price-common-path`

- **Rule.** When a change adds work to a path every input takes, compare instructions retired on
  base and head on an input of the old shape small enough to hold uncollected, on one thread with
  the collector off where the runtime allows. A large reference input answers only a claim of a
  large effect: with the collector on, its spread hides a percent or two.
- **Why.** Allocation counts miss CPU work, and load skews wall-clock time (dexpace/morphic#1133);
  two builds a nil check apart spread 20% on a large reference input and read -0.23% pinned on a
  1.2 MB one (dexpace/morphic#1304).
- **Probe.** The report gives both builds' instruction counts on the small input, with the runtime
  settings each ran under.

# Determinism

The angle that holds one input to one output, on any run and machine. It loads
`aidd:verifying-changes`. A change building nothing from collected, parallel or timed work skips it.

1. Follow each hash map or set the change iterates to what its order reaches: an output, a report, a
   tie-break, a limit that cuts partway, a floating-point sum, a test's expectation. Sort before the
   order can show, by a total key, as a tie on the key is an order again.
2. Collect parallel work by its input's position, not by which finished first, and read each place
   where two arrive together in both orders.
3. Take the clock, randomness, locale, time zone, environment, working directory and file listing
   order as inputs: passed in, fixed in tests, and recorded where a result depends on them.
4. Derive each identifier from what it identifies, never from a counter shared across runs, an
   address or an arrival order.
5. Run it twice in separate processes and diff the outputs, then with the input's unordered parts
   swapped
   (`aidd:verifying-changes/references/assertions-and-reach.md#ordering-tests-pin-the-order`).

Where the input is a document whose declarations may come in any order, the
`language-tooling-reviewing-prs` skill, where the repository enables it, carries this angle further.
The matrix is each unordered source with where its order goes, and both runs.

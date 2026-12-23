# Go differentials

What `go-cmp` and `go build` put into a comparison besides the change. Each rule narrows one of
`aidd:verifying-changes/references/differentials.md`.

## Never compare cmp.Diff text across runs
`cmp-diff-random`

- **Rule.** Compare outcomes (exit codes, a verdict word), never `cmp.Diff` output, which go-cmp
  randomizes on purpose. go-cmp seeds its choices from `time.Now().Unix()` at process start, so
  repeats within one second agree: repeat at least a second apart, and treat a clean repeat of
  difference text as no evidence. Name the go-cmp version `go.mod` pins.
- **Why.** A sweep flagged an input whose oracle printed a diff splitting two ways on both builds
  (dexpace/morphic#934); six immediate repeats of `cmp.Diff` agreed while runs a second apart split
  under go-cmp v0.7.0 (dexpace/morphic#2079).
- **Probe.** Run a binary printing one `cmp.Diff` in a loop once a second and hash each output:
  hashes diverge across seconds while immediate repeats agree.

## Settle a change to no linked code with two identical builds
`identical-builds-for-no-production-change`

- **Rule.** For a change altering no code a binary links (packages outside its import graph are
  checked by their own builds), build it on both sides with
  `go build -trimpath -buildvcs=false -o <file> ./<cmd>`: byte-identical builds settle every check
  reading its output at once. Without both flags, two trees of one revision build different
  binaries, as each records its path and VCS state.
- **Why.** Two unpacked copies of one revision, one with a `git init`, built different binaries
  under a plain `go build` and under `-trimpath` alone, and one under both, and two reviews worked
  this out unaided (dexpace/morphic#1381, dexpace/morphic#1515, dexpace/morphic#1554).
- **Probe.** `cmp` of the two builds exits 0, and exits 1 with a file the binary links planted on one
  side.

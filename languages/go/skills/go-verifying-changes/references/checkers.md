# Linters, and checks over Go source

What golangci-lint hides, then what a check over Go source must reach. A repository that writes no
analyzer, architecture test or source scan of its own reads only the first rule. Each narrows one of
`aidd:verifying-changes/references/checkers.md`.

## Run a golangci-lint probe with its three finding caps off
`golangci-lint-caps-off`

- **Rule.** Run a probe of a golangci-lint rule as
  `golangci-lint run --allow-serial-runners --enable-only <linters> --max-same-issues=0 --max-issues-per-linter=0 --uniq-by-line=false <packages>`:
  by default it reports at most three findings of one text, fifty of one linter and one of any line,
  and says nothing of the rest
  (`aidd:verifying-changes/references/checkers.md#lint-probe-lists-every-finding`).
- **Why.** Five planted `exec.Command` lines drew three `forbidigo` findings by default and five
  with the first flag (dexpace/morphic#1473); sixty planted `os.Remove` calls drew fifty `errcheck`
  findings with it alone and sixty with both (dexpace/morphic#1522); a line two linters flag drew
  one finding until `--uniq-by-line=false`.
- **Probe.** Over sixty planted lines, the command reports sixty.

## Match every Go form a source check claims, by its type
`go-forms-a-scanner-matches`

- **Rule.** An AST or grep check over Go source matches value and pointer receivers, method values
  and expressions (`(*T).Add(v)`), instantiated callees (`f[T]()`, `v.M[T]()`), functions passed as
  values, aliases, every selector base, `go` statements and single-argument `.Go` calls, every
  write form (a `range` clause's `=` too), every constructor of an identity type, and every import
  of a path, blank, named or dotted, bar a spelling `gofmt` rewrites. Match by `types.Object`
  identity and the file's own import declarations, never by name strings
  (`aidd:verifying-changes/references/checkers.md#source-scanners-match-every-form`).
- **Why.** A blank `os/exec` import hid a named one, a `range` clause passed a check of assignments
  (dexpace/morphic#1233, dexpace/morphic#1252), and an analyzer missed `(*T).Add(v)` and read
  `v.G[int]()` as a method value (dexpace/morphic#1447, dexpace/morphic#1549).
- **Probe.** In a scratch package, a plant of each form draws a finding.

## Root a whole-program count at RTA from each main, never AllFunctions
`rta-roots-a-whole-program-count`

- **Rule.** A check counting over an SSA program takes the functions RTA reaches from fixed roots,
  each binary's `main` and the API kept for a caller to come, never `ssautil.AllFunctions`, whose
  set follows map order
  (`aidd:verifying-changes/references/checkers.md#analysis-input-is-fixed`).
- **Why.** One program's `AllFunctions` gave 45,411 to 45,638 functions on successive calls, and a
  call graph rooted at every declared function credited a test-only helper with seven calls no
  binary makes (dexpace/morphic#1504).
- **Probe.** Four runs on one program give one input-set size and one result digest.

## Run a helper loading several packages under -race, repeatedly
`go-types-load-races`

- **Rule.** A test helper type-checking several packages in one `go/packages` load runs repeatedly
  under `-race` before it is called stable; loading each package on its own avoids the race, and a
  type another package declares is then compared through the copy the package itself imports.
- **Why.** `go/types` raced on a shared import in a fraction of runs (dexpace/morphic#560,
  golang/go#81122).
- **Probe.** `go test -race -count=200 -run '<Test>' ./<pkg>` reports no `DATA RACE`.

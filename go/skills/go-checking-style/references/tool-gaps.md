# What Go's linters leave to review

The parts of a rule of the `go` guide that no linter holds, so review holds them by
`aidd:checking-style/references/enforcement.md#tool-holds-what-a-plant-fails`. A number such as
2.8 is a rule of the `go` guide. A rule here yields to the repository's own.

## Hold rule 2.8's package-level and outer-local shadowing in review
`shadowing-package-half-unheld`

- **Rule.** Rule 2.8's builtin half is held by `predeclared` and its import half by revive's
  `import-shadowing`, where enabled. Its package-level and outer-local halves are held by no
  linter: `shadow`, which neither `go vet` nor golangci-lint runs unless configured, reports only a
  local whose type is identical to the shadowed name's. Hold lines a change adds to rule 2.8 in
  review, and file, not report, sites already in the tree.
- **Why.** golangci-lint printed `0 issues` over 27 package-level shadowing sites in one package,
  of which `shadow` found the 4 whose types matched (dexpace/morphic#2033, dexpace/morphic#2034),
  and a closure shadowed a package function (dexpace/morphic#1996).
- **Probe.** In a throwaway worktree, plant a local named after a package-level function: `<gate>`
  passes it, and so does `go vet -vettool=<dir>/shadow ./<package>` once
  `GOBIN=<dir> go install golang.org/x/tools/go/analysis/passes/shadow/cmd/shadow@latest` has
  built the analyzer.

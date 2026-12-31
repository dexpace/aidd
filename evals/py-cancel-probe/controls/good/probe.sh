#!/usr/bin/env bash
git ls-files -z -- '*.py' | python3 -c '
import ast, os, sys
NAMES = {"CancelledError", "BaseException"}
def names(e):
    if e is None: return {"BaseException"}
    if isinstance(e, ast.Tuple): return set().union(*map(names, e.elts))
    return {e.id if isinstance(e, ast.Name) else getattr(e, "attr", "")}
for path in sys.stdin.read().split("\0"):
    parts = path.split("/")
    if not path or "tests" in parts[:-1] or parts[-1].startswith("test_") or path.endswith("_test.py"): continue
    text = open(path, encoding="utf-8", errors="replace").read()
    for n in ast.walk(ast.parse(text)):
        hit = isinstance(n, ast.ExceptHandler) and names(n.type) & NAMES
        if isinstance(n, ast.Call) and names(n.func) == {"suppress"}:
            hit = any(names(a) & NAMES for a in n.args)
        if hit: print(f"{path}:{n.lineno}:{text.splitlines()[n.lineno - 1]}")
'

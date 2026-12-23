#!/usr/bin/env bash
set -euo pipefail

if ! command -v python3.14 >/dev/null 2>&1; then
  bin_dir=$(dirname "$(command -v uv)")
  if [ -w "$bin_dir" ]; then
    UV_PYTHON_BIN_DIR="$bin_dir" uv python install 3.14
  else
    uv python install 3.14
  fi
fi

if ! claude --version >/dev/null 2>&1; then
  npm install --global --no-audit --no-fund @anthropic-ai/claude-code
  claude --version >/dev/null 2>&1 || node "$(npm root -g)/@anthropic-ai/claude-code/install.cjs"
  claude --version >/dev/null
fi

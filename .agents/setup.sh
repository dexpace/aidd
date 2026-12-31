#!/usr/bin/env bash
set -euo pipefail

bin_dir=""
if command -v uv >/dev/null 2>&1; then
  uv_dir=$(dirname "$(command -v uv)")
  [ -w "$uv_dir" ] && bin_dir="$uv_dir"
fi

if ! command -v python3.14 >/dev/null 2>&1; then
  if [ -n "$bin_dir" ]; then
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

if ! command -v agy >/dev/null 2>&1; then
  if [ -n "$bin_dir" ]; then
    curl -fsSL https://antigravity.google/cli/install.sh | bash -s -- -d "$bin_dir"
  else
    curl -fsSL https://antigravity.google/cli/install.sh | bash
  fi
fi

# The Go eval cases. Not below ~, which the sandbox of an eval hides from what an agent runs.
if ! command -v go >/dev/null 2>&1; then
  if [ ! -w /usr/local ]; then
    echo "setup.sh: go is not installed, and /usr/local is not writable: install it there" >&2
    exit 1
  fi
  # An installed Go may only be missing from PATH, and one unpacked over it would mix the two.
  if [ ! -x /usr/local/go/bin/go ]; then
    os=$(uname -s | tr '[:upper:]' '[:lower:]')
    arch=$(uname -m | sed 's/x86_64/amd64/; s/aarch64/arm64/')
    version=$(curl -fsSL 'https://go.dev/VERSION?m=text' | sed -n 1p)
    curl -fsSL "https://go.dev/dl/$version.$os-$arch.tar.gz" | tar -xz -C /usr/local
  fi
  mkdir -p /usr/local/bin
  ln -sf /usr/local/go/bin/go /usr/local/go/bin/gofmt /usr/local/bin/
fi

# uv and agy install into ~/.local/bin, which may not be on PATH.
for tool in python3.14 claude agy go; do
  command -v "$tool" >/dev/null 2>&1 || {
    echo "setup.sh: $tool is not on PATH; add ~/.local/bin and /usr/local/bin to it" >&2
    exit 1
  }
done

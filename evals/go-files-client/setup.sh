#!/usr/bin/env bash
# Start the run from workspace/, committed, as a repository a person is working in would be.
set -euo pipefail
cp -R "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/workspace/." .
git init -q -b main .
git add -A
git -c user.name=eval -c user.email=eval@example.invalid commit -q -m "Start"

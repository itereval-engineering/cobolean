#!/bin/sh
# All tests. The proof test is skipped when Lean is not installed.
set -eu
cd "$(dirname "$0")/.."
uv run --frozen pytest "$@"

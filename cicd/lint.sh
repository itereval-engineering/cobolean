#!/bin/sh
# Static checks, the same locally and in CI.
set -eu
cd "$(dirname "$0")/.."
uv run --frozen ruff check .
uv run --frozen ruff format --check .
uv run --frozen ty check

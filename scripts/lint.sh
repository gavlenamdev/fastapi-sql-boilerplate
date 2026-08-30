#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
poetry run ruff check src tests alembic
poetry run ruff format src tests alembic

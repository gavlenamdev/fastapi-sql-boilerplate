#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH="${PYTHONPATH:-}:src"
message="${1:-auto}"
poetry run alembic revision --autogenerate -m "$message"

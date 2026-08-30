#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH="${PYTHONPATH:-}:src"
poetry run pytest --cov=src/app --cov-report=term-missing --cov-report=html --cov-fail-under=80

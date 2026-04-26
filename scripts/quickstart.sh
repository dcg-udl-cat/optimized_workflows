#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PUBLICATION_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
REQUIREMENTS_FILE="${PUBLICATION_DIR}/pipelines/optimized_distributed_python/requirements.txt"

if ! python -c "import pymongo, pandas, lifelines, scipy, typer, click, dotenv, pika, fastparquet, jinja2" >/dev/null 2>&1; then
  echo "Python dependencies missing; installing from ${REQUIREMENTS_FILE}..."
  python -m pip install -r "${REQUIREMENTS_FILE}"
fi

"${SCRIPT_DIR}/up.sh"
"${SCRIPT_DIR}/reset.sh"
"${SCRIPT_DIR}/run_precalculate.sh"
"${SCRIPT_DIR}/run_optimized_single.sh" A01AB09 C18 C19

echo "Quickstart completed."

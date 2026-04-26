#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/common.sh"

mkdir -p "${BASELINE_DIR}/aspirina"
cd "${BASELINE_DIR}"

if [[ "$#" -eq 0 ]]; then
  echo "Running baseline with all combinations (may take long)."
  exec python main.py
else
  exec python main.py "$@"
fi

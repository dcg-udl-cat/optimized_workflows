#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/common.sh"

MEDICINE="${1:-A01AB09}"
shift || true

if [[ "$#" -eq 0 ]]; then
  CANCERS=(C18)
else
  CANCERS=("$@")
fi

export OPTIMIZED_DIR MEDICINE FIRST_YEAR LAST_YEAR MONGO_URI MONGO_DATABASE MONGO_RESULTS_COLLECTION
export CANCERS_JOINED
CANCERS_JOINED="$(IFS=,; echo "${CANCERS[*]}")"

python "${PUBLICATION_DIR}/cli/run_optimized_single.py"

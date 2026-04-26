#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/common.sh"

cd "${TRANSITIONAL_DIR}"

if [[ "$#" -eq 0 ]]; then
  exec python main2.py \
    --database "${MONGO_DATABASE}" \
    --collection "${MONGO_PATIENTS_COLLECTION}" \
    --first-observed-year "${FIRST_YEAR}" \
    --last-observed-year "${LAST_YEAR}" \
    C18 C19 B01AC06
else
  exec python main2.py "$@"
fi

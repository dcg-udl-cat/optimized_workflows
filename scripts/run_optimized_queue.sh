#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/common.sh"

export OPTIMIZED_DIR FIRST_YEAR LAST_YEAR MONGO_URI AMQP_URI MONGO_DATABASE MONGO_RESULTS_COLLECTION

python "${PUBLICATION_DIR}/cli/run_optimized_queue.py"

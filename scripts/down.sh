#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/common.sh"

docker compose -f "${OPTIMIZED_DIR}/environment/docker-compose.yaml" down -v
echo "Infrastructure stopped and volumes removed."

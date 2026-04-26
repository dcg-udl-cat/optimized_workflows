#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/common.sh"

docker network inspect cancer-medicine-publication >/dev/null 2>&1 || \
  docker network create cancer-medicine-publication >/dev/null

docker compose -f "${OPTIMIZED_DIR}/environment/docker-compose.yaml" up -d

# Wait for MongoDB to accept connections
for i in {1..30}; do
  if docker compose -f "${OPTIMIZED_DIR}/environment/docker-compose.yaml" exec -T mongodb \
    mongosh "mongodb://admin:admin@localhost:27017/admin" --quiet --eval "db.runCommand({ ping: 1 }).ok" \
    2>/dev/null | grep -q "1"; then
    echo "MongoDB is ready."
    break
  fi
  sleep 1
done

echo "Infrastructure started."

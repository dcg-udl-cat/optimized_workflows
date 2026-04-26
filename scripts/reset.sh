#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/common.sh"

SAMPLE_FILE="${PUBLICATION_DIR}/sample-data/patients_analysis.sample.json"

if [[ ! -f "${SAMPLE_FILE}" ]]; then
  echo "Sample file not found: ${SAMPLE_FILE}"
  exit 1
fi

# Reset collections from the MongoDB service container on the shared project network.
docker compose -f "${OPTIMIZED_DIR}/environment/docker-compose.yaml" exec -T mongodb \
  mongosh "mongodb://admin:admin@localhost:27017/admin?authSource=admin" \
  --quiet \
  --eval "db.getSiblingDB('${MONGO_DATABASE}').getCollection('${MONGO_PATIENTS_COLLECTION}').drop(); db.getSiblingDB('${MONGO_DATABASE}').getCollection('${MONGO_RESULTS_COLLECTION}').drop();"

docker compose -f "${OPTIMIZED_DIR}/environment/docker-compose.yaml" exec -T mongodb sh -lc \
  "cat > /tmp/patients_analysis.sample.json && \
   mongoimport \
   --username admin \
   --password admin \
   --authenticationDatabase admin \
   --db '${MONGO_DATABASE}' \
   --collection '${MONGO_PATIENTS_COLLECTION}' \
   --file /tmp/patients_analysis.sample.json \
   --jsonArray && \
   rm -f /tmp/patients_analysis.sample.json" < "${SAMPLE_FILE}"

docker compose -f "${OPTIMIZED_DIR}/environment/docker-compose.yaml" exec -T mongodb \
  mongosh "mongodb://admin:admin@localhost:27017/admin?authSource=admin" \
  --quiet \
  --eval "db.getSiblingDB('${MONGO_DATABASE}').getCollection('${MONGO_PATIENTS_COLLECTION}').createIndex({ province: 1, age: 1 });"

echo "Sample data loaded and index ensured."

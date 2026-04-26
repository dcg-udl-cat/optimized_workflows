#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PUBLICATION_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
OPTIMIZED_DIR="${PUBLICATION_DIR}/pipelines/optimized_distributed_python"
BASELINE_DIR="${PUBLICATION_DIR}/pipelines/baseline_sequential_r"
TRANSITIONAL_DIR="${PUBLICATION_DIR}/pipelines/transitional_flattened_r"
ENV_FILE="${PUBLICATION_DIR}/.env"
ENV_EXAMPLE="${PUBLICATION_DIR}/.env.example"

if [[ -f "${ENV_FILE}" ]]; then
  # shellcheck source=/dev/null
  source "${ENV_FILE}"
elif [[ -f "${ENV_EXAMPLE}" ]]; then
  # shellcheck source=/dev/null
  source "${ENV_EXAMPLE}"
fi

export MONGO_URI="${MONGO_URI:-mongodb://admin:admin@localhost:27018/?authSource=admin&directConnection=true}"
export AMQP_URI="${AMQP_URI:-amqp://admin:admin@localhost:5673}"
export FIRST_YEAR="${FIRST_YEAR:-2007}"
export LAST_YEAR="${LAST_YEAR:-2020}"
export MONGO_DATABASE="${MONGO_DATABASE:-pharmacy_cancer_logical}"
export MONGO_PATIENTS_COLLECTION="${MONGO_PATIENTS_COLLECTION:-patients_analysis}"
export MONGO_RESULTS_COLLECTION="${MONGO_RESULTS_COLLECTION:-coxph_results}"

# Inside the Dev Container, use the host-published ports. The wrapper scripts now
# restore these values after importing modules, so they won't be overwritten by
# the pipeline's internal dotenv loading.
if [[ -f "/.dockerenv" ]]; then
  MONGO_URI="mongodb://admin:admin@host.docker.internal:27018/?authSource=admin&directConnection=true"
  AMQP_URI="amqp://admin:admin@host.docker.internal:5673"
  export MONGO_URI AMQP_URI
fi

echo "Using:"
echo "  MONGO_URI=${MONGO_URI}"
echo "  AMQP_URI=${AMQP_URI}"
echo "  YEARS=${FIRST_YEAR}-${LAST_YEAR}"
echo "  MONGO_DATABASE=${MONGO_DATABASE}"
echo "  MONGO_PATIENTS_COLLECTION=${MONGO_PATIENTS_COLLECTION}"
echo "  MONGO_RESULTS_COLLECTION=${MONGO_RESULTS_COLLECTION}"

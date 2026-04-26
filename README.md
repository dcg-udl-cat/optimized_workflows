# Optimizing Workflows: Medication–Cancer Association Pipelines

Publication-facing implementation for the article:

> **Optimizing Workflows: A Case Study on Identifying Medication–Cancer Associations in the Lleida Population Cancer Registry**
> Spaimoc R., Ventura J., Fraile P., Florensa D., Vilaplana J., Mateo J.
> Department of Computer Science, University of Lleida, Spain.

This repository provides:

- **Simple onboarding:** one command to run an end-to-end smoke workflow.
- **Reproducible execution:** scripts and Dev Container support for consistent setup.
- **Historical context:** baseline and transitional pipelines kept for comparison.
- **Privacy-safe sharing:** synthetic sample data included, private registry data excluded.

---

## Project Structure

```text
optimized_workflows/
├── README.md
├── LICENSE
├── CITATION.cff
├── .env.example
├── .devcontainer/
├── cli/                          # Thin Python entry-points (called by scripts/)
├── scripts/                      # Shell wrappers for lifecycle and pipeline runs
├── sample-data/                  # Synthetic patient fixtures (no real data)
└── pipelines/
    ├── baseline_sequential_r/    # Architecture 0: sequential Python + R via subprocess
    ├── transitional_flattened_r/ # Architecture 1: flattened schema + R via subprocess
    └── optimized_distributed_python/  # Architecture 2: full Python + Parquet + Kubernetes
```

---

## Pipeline Variants


| Pipeline                       | Schema                    | Cox engine                    | Execution                           | Paper section  |
| ------------------------------ | ------------------------- | ----------------------------- | ----------------------------------- | -------------- |
| `baseline_sequential_r`        | Year-nested MongoDB       | R `coxph()` via subprocess    | Sequential                          | Architecture 0 |
| `transitional_flattened_r`     | Flattened array MongoDB   | R `coxph()` via subprocess    | Sequential                          | Architecture 1 |
| `optimized_distributed_python` | Flattened array + Parquet | Python `lifelines` in-process | Distributed (Kubernetes + RabbitMQ) | Architecture 2 |


The optimized pipeline reduces per-task execution time from ~66 s (baseline) to <1 s.

---

## Ablation Summary (from paper)


| Configuration                 | Avg runtime per task |
| ----------------------------- | -------------------- |
| Baseline (sequential)         | 66 s                 |
| + Schema optimization         | 44 s                 |
| + Computational optimization  | 12 s                 |
| + Infrastructure optimization | < 1 s                |


---

## Dev Container Quickstart (Recommended)

Primary reproducible path for reviewers and publication users:

1. Open `optimized_workflows/` in VS Code.
2. Run: **Dev Containers: Reopen in Container**.
3. Wait for dependency installation (`postCreateCommand`).
4. From inside the container, run:

```bash
cp .env.example .env
./scripts/quickstart.sh
```

`quickstart.sh` runs:

1. `scripts/up.sh` — start MongoDB + RabbitMQ via Docker Compose
2. `scripts/reset.sh` — import sample data and create index `{ province: 1, age: 1 }`
3. `scripts/run_precalculate.sh` — generate Parquet files (fastparquet + zstd)
4. `scripts/run_optimized_single.sh A01AB09 C18 C19` — run one Cox analysis, persist result

Use this as the default end-to-end integration smoke test.

---

## Script Reference

Run all commands from repository root.

**Utility:**

```bash
scripts/check_requirements.sh    # verify local python and docker
scripts/quickstart.sh             # full optimized smoke flow
```

**Infrastructure lifecycle:**

```bash
scripts/up.sh     # start MongoDB + RabbitMQ
scripts/down.sh   # stop stack and remove volumes
scripts/reset.sh  # reload sample dataset and recreate index
```

**Optimized pipeline:**

```bash
scripts/run_precalculate.sh
scripts/run_optimized_single.sh [MEDICINE] [CANCER...]
scripts/run_queue_fill.sh
scripts/run_optimized_queue.sh
```

**Historical pipelines (for comparison):**

```bash
scripts/run_baseline.sh [CANCERS MEDICINE]
scripts/run_transitional.sh [args]
```

> `scripts/run_*.sh` are thin wrappers. Python execution logic is centralised in `cli/`.

---

## Software Versions

Versions used for the benchmarks reported in the paper (pinned in `pipelines/optimized_distributed_python/requirements.txt`):


| Package     | Version  |
| ----------- | -------- |
| Python      | 3.11     |
| MongoDB     | 7.0.8    |
| PyMongo     | 4.7.1    |
| pandas      | 2.2.2    |
| lifelines   | 0.28.0   |
| fastparquet | 2024.2.0 |
| zstandard   | 0.22.0   |
| tables      | 3.9.2    |
| pyarrow     | 17.0.0   |
| Kubernetes  | 1.30     |


> `pymongoarrow`/`pyarrow` were evaluated for BSON-to-columnar deserialization (Section: Deserialization and In-Memory Representation), but the default runnable pipeline uses standard PyMongo with manual DataFrame decomposition for wider environment compatibility.
>
> `baseline_sequential_r` and `transitional_flattened_r` keep their own legacy `requirements.txt` files for historical comparison and are intentionally versioned independently from the optimized pipeline.

---

## File-format benchmark (Section 3.9)

After `pip install -r pipelines/optimized_distributed_python/requirements.txt` (including `zstandard`, `tables`, and `pyarrow`), run from the repository root:

```bash
python benchmarks/benchmark_formats.py
python benchmarks/benchmark_formats.py --rows 50000
```

Results are written to `benchmarks/results/format_benchmark.csv`. If a format is skipped, the script prints the reason (missing dependency or unsupported environment); successful rows still appear in the summary table.

---

## Sample Data

Included file:

- `sample-data/patients_analysis.sample.json` — active synthetic fixture

`scripts/reset.sh` imports the active fixture into:

- database: `pharmacy_cancer_logical`
- collection: `patients_analysis`
- index: `{ province: 1, age: 1 }`

> Sample data is for integration validation and documentation demos only, not for reproducing publication benchmark claims.

---

## MongoDB Schema

The optimized pipeline expects the **flattened array schema** for medication exposures:

```json
{
  "_id": "CIP...",
  "gender": "female",
  "age": 67,
  "bmi": 27.4,
  "province": 25,
  "diagnostics": ["F10", "I10"],
  "expositions": [
    { "atc": "J01FA09", "year": 2017, "dosis": 28.0 },
    { "atc": "J01FA09", "year": 2018, "dosis": 20.0 }
  ],
  "cancers": [
    { "loc3": "C18", "ltum3": "C180", "data_inc_pobl": { "$date": "2017-01-01T00:00:00Z" } }
  ]
}
```

The index `{ province: 1, age: 1 }` supports the precalculation query `{ province: 25, age: { $gte: 50 } }`.
A field-level index on `expositions.atc` enables the efficient per-combination cohort queries described in the paper.

---

## Optional: Native Host Run

If you do not use Dev Container:

```bash
cp .env.example .env
./scripts/quickstart.sh
```

Requirements: Docker Desktop must be running. Python and shell tools must be available on the host.

---

## Citation

If you use this software, please cite the article and this repository:

```bibtex
@software{spaimoc2026optimizing,
  title  = {Optimizing Workflows: A Case Study on Identifying Medication--Cancer Associations
            in the Lleida Population Cancer Registry},
  author = {Spaimoc, Radu and Ventura, Jordi and Fraile, Pablo and
            Florensa, Didac and Vilaplana, Jordi and Mateo, Jordi},
  year   = {2026},
  institution = {University of Lleida},
}
```

See also `CITATION.cff` for machine-readable citation metadata.

---

## License

Distributed under the MIT license — see `LICENSE`.
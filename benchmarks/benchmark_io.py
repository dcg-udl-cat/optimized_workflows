"""
benchmark_io.py
---------------
Reproduces the Parquet I/O performance benchmarks reported in manuscript
Section 3.9 (Figures 14-15):

  - Fig. 14: Impact of data preparation strategies (sorting, dtype casting,
             indexing) on Parquet write time, read time, and file size.
  - Fig. 15: Parquet read/write time as a function of dataset size (linear
             scaling validation).

Engine: fastparquet  |  Compression: zstd  (pipeline defaults)

Usage:
    python benchmarks/benchmark_io.py              # full 164 665-row test
    python benchmarks/benchmark_io.py --rows 50000

Results written to benchmarks/results/io_benchmark_preparation.csv
                  and benchmarks/results/io_benchmark_scaling.csv
"""

import argparse
import time
from pathlib import Path

import numpy as np
import pandas as pd

RESULTS_DIR = Path(__file__).parent / "results"
ENGINE      = "fastparquet"
COMPRESSION = "zstd"


# ---------------------------------------------------------------------------
# Synthetic data — replicates the raw (un-preprocessed) patients_df shape
# before precalculate.py applies dtype casts, sorting, and indexing.
# ---------------------------------------------------------------------------

def make_raw_patients_df(n_rows: int, rng: np.random.Generator) -> pd.DataFrame:
    genders    = rng.choice(["male", "female"], n_rows)
    age_groups = rng.choice(["50_59", "60_69", "70_79", "80_89", "90_110"], n_rows)
    bmi_groups = rng.choice(["normal", "overweight", "obesity"], n_rows)
    return pd.DataFrame({
        "gender":              genders,
        "age_group":           age_groups,
        "bmi_group":           bmi_groups,
        "drinking":            rng.integers(0, 2, n_rows).astype(bool),
        "smoking":             rng.integers(0, 2, n_rows).astype(bool),
        "diabetes":            rng.integers(0, 2, n_rows).astype(bool),
        "first_observed_year": rng.integers(2007, 2016, n_rows).astype(int),
        "last_observed_year":  rng.integers(2016, 2021, n_rows).astype(int),
    })


# ---------------------------------------------------------------------------
# Preprocessing strategies (mirrors precalculate.py transformations)
# ---------------------------------------------------------------------------

def apply_none(df: pd.DataFrame) -> pd.DataFrame:
    return df.copy()


def apply_sort(df: pd.DataFrame) -> pd.DataFrame:
    return df.sort_values("first_observed_year").reset_index(drop=True)


def apply_sort_downcast(df: pd.DataFrame) -> pd.DataFrame:
    df = apply_sort(df)
    df["first_observed_year"] = df["first_observed_year"].astype(np.uint16)
    df["last_observed_year"]  = df["last_observed_year"].astype(np.uint16)
    df["gender"]    = df["gender"].astype("category")
    df["age_group"] = df["age_group"].astype("category")
    df["bmi_group"] = df["bmi_group"].astype("category")
    return df


def apply_sort_downcast_index(df: pd.DataFrame) -> pd.DataFrame:
    df = apply_sort_downcast(df)
    df.index = pd.Index(range(1, len(df) + 1), dtype=np.uint32, name="id")
    return df


PREPARATION_STRATEGIES = {
    "none":                     apply_none,
    "sort":                     apply_sort,
    "sort+downcast":            apply_sort_downcast,
    "sort+downcast+index":      apply_sort_downcast_index,
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _file_size_mb(path: Path) -> float:
    return path.stat().st_size / 1_048_576


def _timeit(fn, repeat: int = 3) -> float:
    times = []
    for _ in range(repeat):
        t0 = time.perf_counter()
        fn()
        times.append(time.perf_counter() - t0)
    return min(times)


# ---------------------------------------------------------------------------
# Benchmark: preprocessing impact (Fig. 14)
# ---------------------------------------------------------------------------

def bench_preparation(n_rows: int, rng: np.random.Generator, tmp: Path) -> pd.DataFrame:
    raw = make_raw_patients_df(n_rows, rng)
    rows = []

    print(f"\n[Fig. 14] Preprocessing impact on Parquet I/O ({n_rows:,} rows)\n")
    for label, strategy in PREPARATION_STRATEGIES.items():
        df   = strategy(raw)
        path = tmp / f"prep_{label.replace('+', '_')}.parquet"

        write_t = _timeit(lambda: df.to_parquet(path, engine=ENGINE, compression=COMPRESSION))
        size_mb = _file_size_mb(path)
        read_t  = _timeit(lambda: pd.read_parquet(path, engine=ENGINE))
        path.unlink(missing_ok=True)

        rows.append({
            "Strategy":   label,
            "Write (s)":  round(write_t, 4),
            "Read (s)":   round(read_t,  4),
            "Size (MB)":  round(size_mb, 2),
        })
        print(f"  {label:28s}  write={write_t:.4f}s  read={read_t:.4f}s  size={size_mb:.2f}MB")

    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Benchmark: linear scaling with dataset size (Fig. 15)
# ---------------------------------------------------------------------------

def bench_scaling(max_rows: int, rng: np.random.Generator, tmp: Path) -> pd.DataFrame:
    row_counts = [
        max_rows // 32,
        max_rows // 16,
        max_rows // 8,
        max_rows // 4,
        max_rows // 2,
        max_rows,
    ]
    row_counts = sorted(set(max(r, 100) for r in row_counts))
    rows = []

    print(f"\n[Fig. 15] Parquet scaling with dataset size (up to {max_rows:,} rows)\n")
    raw = make_raw_patients_df(max_rows, rng)
    strategy = apply_sort_downcast_index  # pipeline default

    for n in row_counts:
        df   = strategy(raw.iloc[:n].copy())
        path = tmp / f"scale_{n}.parquet"

        write_t = _timeit(lambda: df.to_parquet(path, engine=ENGINE, compression=COMPRESSION))
        size_mb = _file_size_mb(path)
        read_t  = _timeit(lambda: pd.read_parquet(path, engine=ENGINE))
        path.unlink(missing_ok=True)

        rows.append({
            "Rows":       n,
            "Write (s)":  round(write_t, 4),
            "Read (s)":   round(read_t,  4),
            "Size (MB)":  round(size_mb, 2),
        })
        print(f"  rows={n:8,d}  write={write_t:.4f}s  read={read_t:.4f}s  size={size_mb:.2f}MB")

    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Parquet I/O benchmark (manuscript §3.9 Figs 14-15)")
    parser.add_argument("--rows", type=int, default=164_665,
                        help="Maximum row count for the scaling test (default: 164 665)")
    args = parser.parse_args()

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    tmp = RESULTS_DIR / "tmp"
    tmp.mkdir(parents=True, exist_ok=True)

    rng = np.random.default_rng(42)

    prep_df    = bench_preparation(args.rows, rng, tmp)
    scaling_df = bench_scaling(args.rows, rng, tmp)

    prep_path    = RESULTS_DIR / "io_benchmark_preparation.csv"
    scaling_path = RESULTS_DIR / "io_benchmark_scaling.csv"
    prep_df.to_csv(prep_path,    index=False)
    scaling_df.to_csv(scaling_path, index=False)

    print("\n--- Preprocessing impact summary ---")
    print(prep_df.to_string(index=False))

    print("\n--- Scaling summary ---")
    print(scaling_df.to_string(index=False))

    print(f"\nResults saved to:\n  {prep_path}\n  {scaling_path}")


if __name__ == "__main__":
    main()

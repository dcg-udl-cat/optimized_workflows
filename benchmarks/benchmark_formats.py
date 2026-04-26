"""
benchmark_formats.py
--------------------
Reproduces the file-format I/O benchmark reported in manuscript Section 3.9
(Figures 9-13).

Formats tested: CSV, Pickle, HDF, Feather, ORC, Parquet
Metrics:        write time (s), read time (s), file size (MB)

Usage:
    python benchmarks/benchmark_formats.py              # default 164 665 rows
    python benchmarks/benchmark_formats.py --rows 50000

Results are written to benchmarks/results/format_benchmark.csv and printed as
a summary table.
"""

import argparse
import io
import os
import time
from collections.abc import Callable
from pathlib import Path

import numpy as np
import pandas as pd

RESULTS_DIR = Path(__file__).parent / "results"



def _normalize_compression(fmt: str, compression):
    if fmt == "csv" and compression == "zst":
        return "zstd"
    if fmt == "feather" and compression == "uncompressed":
        return None
    return compression


# ---------------------------------------------------------------------------
# Synthetic data generator — matches the structure of patients_df from
# precalculate.py (one row per patient, same dtypes and approximate size).
# ---------------------------------------------------------------------------

def make_patients_df(n_rows: int, rng: np.random.Generator) -> pd.DataFrame:
    age_groups = ["50_59", "60_69", "70_79", "80_89", "90_110"]
    bmi_groups = ["normal", "overweight", "obesity"]

    df = pd.DataFrame({
        "gender_male":          rng.integers(0, 2, n_rows).astype(bool),
        "age_group_60_69":      rng.integers(0, 2, n_rows).astype(bool),
        "age_group_70_79":      rng.integers(0, 2, n_rows).astype(bool),
        "age_group_80_89":      rng.integers(0, 2, n_rows).astype(bool),
        "age_group_90_110":     rng.integers(0, 2, n_rows).astype(bool),
        "bmi_group_overweight": rng.integers(0, 2, n_rows).astype(bool),
        "bmi_group_obesity":    rng.integers(0, 2, n_rows).astype(bool),
        "drinking":             rng.integers(0, 2, n_rows).astype(bool),
        "smoking":              rng.integers(0, 2, n_rows).astype(bool),
        "diabetes":             rng.integers(0, 2, n_rows).astype(bool),
        "first_observed_year":  rng.integers(2007, 2016, n_rows).astype(np.uint16),
        "last_observed_year":   rng.integers(2016, 2021, n_rows).astype(np.uint16),
    })
    df.index = pd.Index(range(1, n_rows + 1), dtype=np.uint32, name="id")
    return df


# ---------------------------------------------------------------------------
# I/O helpers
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
# Per-format benchmark functions
# ---------------------------------------------------------------------------

def bench_csv(df: pd.DataFrame, tmp: Path, compression=None):
    effective_compression = _normalize_compression("csv", compression)
    suffix = ".csv" if compression is None else f".csv.{compression}"
    path = tmp / f"bench{suffix}"
    label = f"CSV/{compression or 'none'}"

    write_t = _timeit(lambda: df.to_csv(path, compression=effective_compression))
    size_mb = _file_size_mb(path)
    read_t = _timeit(
        lambda: pd.read_csv(path, compression=effective_compression, index_col="id")
    )
    path.unlink(missing_ok=True)
    return label, write_t, read_t, size_mb


def bench_pickle(df: pd.DataFrame, tmp: Path, compression=None):
    suffix = ".pkl" if compression is None else f".pkl.{compression}"
    path = tmp / f"bench{suffix}"
    label = f"Pickle/{compression or 'none'}"

    write_t = _timeit(lambda: df.to_pickle(path, compression=compression))
    size_mb = _file_size_mb(path)
    read_t  = _timeit(lambda: pd.read_pickle(path, compression=compression))
    path.unlink(missing_ok=True)
    return label, write_t, read_t, size_mb


def bench_hdf(df: pd.DataFrame, tmp: Path, complevel: int = 0, complib: str = "zlib"):
    path = tmp / "bench.h5"
    label = f"HDF/{complib}-level{complevel}"

    write_t = _timeit(lambda: df.to_hdf(
        path, key="df", mode="w", complevel=complevel, complib=complib
    ))
    size_mb = _file_size_mb(path)
    read_t  = _timeit(lambda: pd.read_hdf(path, key="df"))
    path.unlink(missing_ok=True)
    return label, write_t, read_t, size_mb


def bench_feather(df: pd.DataFrame, tmp: Path, compression: str = "lz4"):
    effective_compression = _normalize_compression("feather", compression)
    path = tmp / "bench.feather"
    label = f"Feather/{compression}"

    df_reset = df.reset_index()
    write_t = _timeit(lambda: df_reset.to_feather(path, compression=effective_compression))
    size_mb = _file_size_mb(path)
    read_t = _timeit(lambda: pd.read_feather(path))
    path.unlink(missing_ok=True)
    return label, write_t, read_t, size_mb


def bench_orc(df: pd.DataFrame, tmp: Path):
    path = tmp / "bench.orc"
    label = "ORC/zlib"

    df_reset = df.reset_index()
    # ORC requires pyarrow
    write_t = _timeit(lambda: df_reset.to_orc(path, engine="pyarrow"))
    size_mb = _file_size_mb(path)
    read_t  = _timeit(lambda: pd.read_orc(path, columns=df_reset.columns.tolist()))
    path.unlink(missing_ok=True)
    return label, write_t, read_t, size_mb


def bench_parquet(df: pd.DataFrame, tmp: Path, engine: str = "fastparquet", compression: str = "zstd"):
    path = tmp / f"bench_{engine}_{compression}.parquet"
    label = f"Parquet/{engine}/{compression}"

    write_t = _timeit(lambda: df.to_parquet(path, engine=engine, compression=compression))
    size_mb = _file_size_mb(path)
    read_t  = _timeit(lambda: pd.read_parquet(path, engine=engine))
    path.unlink(missing_ok=True)
    return label, write_t, read_t, size_mb


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def run_benchmark(n_rows: int) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    df = make_patients_df(n_rows, rng)
    tmp = RESULTS_DIR / "tmp"
    tmp.mkdir(parents=True, exist_ok=True)

    print(f"\nRunning format benchmarks on {n_rows:,} rows ({df.memory_usage(deep=True).sum() / 1e6:.1f} MB in-memory)...\n")

    rows = []
    columns = ["Format", "Write (s)", "Read (s)", "Size (MB)"]

    # (name for error logs, callable) — names match manuscript labels, not Python internals.
    benchmarks: list[tuple[str, Callable[[], tuple[str, float, float, float]]]] = [
        ("CSV/none", lambda: bench_csv(df, tmp, compression=None)),
        ("CSV/gzip", lambda: bench_csv(df, tmp, compression="gzip")),
        ("CSV/zst", lambda: bench_csv(df, tmp, compression="zst")),
        ("Pickle/none", lambda: bench_pickle(df, tmp, compression=None)),
        ("Pickle/gzip", lambda: bench_pickle(df, tmp, compression="gzip")),
        ("Pickle/zip", lambda: bench_pickle(df, tmp, compression="zip")),
        ("HDF/zlib-level0", lambda: bench_hdf(df, tmp, complevel=0, complib="zlib")),
        ("HDF/zlib-level2", lambda: bench_hdf(df, tmp, complevel=2, complib="zlib")),
        ("HDF/zlib-level9", lambda: bench_hdf(df, tmp, complevel=9, complib="zlib")),
        ("Feather/lz4", lambda: bench_feather(df, tmp, compression="lz4")),
        ("Feather/zstd", lambda: bench_feather(df, tmp, compression="zstd")),
        ("Feather/uncompressed", lambda: bench_feather(df, tmp, compression="uncompressed")),
        ("Parquet/fastparquet/zstd", lambda: bench_parquet(df, tmp, engine="fastparquet", compression="zstd")),
        ("Parquet/fastparquet/snappy", lambda: bench_parquet(df, tmp, engine="fastparquet", compression="snappy")),
        ("Parquet/fastparquet/gzip", lambda: bench_parquet(df, tmp, engine="fastparquet", compression="gzip")),
        ("Parquet/fastparquet/brotli", lambda: bench_parquet(df, tmp, engine="fastparquet", compression="brotli")),
        ("Parquet/fastparquet/None", lambda: bench_parquet(df, tmp, engine="fastparquet", compression=None)),
    ]

    # Optionally add pyarrow engine if available
    try:
        import pyarrow  # noqa: F401
        benchmarks += [
            ("Parquet/pyarrow/zstd", lambda: bench_parquet(df, tmp, engine="pyarrow", compression="zstd")),
            ("Parquet/pyarrow/snappy", lambda: bench_parquet(df, tmp, engine="pyarrow", compression="snappy")),
            ("Parquet/pyarrow/gzip", lambda: bench_parquet(df, tmp, engine="pyarrow", compression="gzip")),
        ]
    except ImportError:
        pass

    # Optionally add ORC if pyarrow >= 7 available
    try:
        label, wt, rt, sz = bench_orc(df, tmp)
        rows.append([label, round(wt, 3), round(rt, 3), round(sz, 2)])
        print(f"  {label:45s}  write={wt:.3f}s  read={rt:.3f}s  size={sz:.2f}MB")
    except Exception as exc:
        print(f"  ORC skipped: {exc}")

    for bench_name, fn in benchmarks:
        try:
            label, wt, rt, sz = fn()
            rows.append([label, round(wt, 3), round(rt, 3), round(sz, 2)])
            print(f"  {label:45s}  write={wt:.3f}s  read={rt:.3f}s  size={sz:.2f}MB")
        except Exception as exc:
            print(f"  {bench_name:45s}  skipped/failed: {exc}")

    results_df = pd.DataFrame(rows, columns=columns).sort_values("Read (s)")
    return results_df


def main():
    parser = argparse.ArgumentParser(description="File-format I/O benchmark (manuscript §3.9)")
    parser.add_argument("--rows", type=int, default=164_665,
                        help="Number of synthetic patient rows (default: 164 665)")
    args = parser.parse_args()

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    results_df = run_benchmark(args.rows)

    out_path = RESULTS_DIR / "format_benchmark.csv"
    results_df.to_csv(out_path, index=False)

    print("\n--- Summary (sorted by read time) ---")
    print(results_df.to_string(index=False))
    print(f"\nResults saved to {out_path}")


if __name__ == "__main__":
    main()

import os
import time
import pandas as pd
import pyarrow.parquet as pq

CSV_FILE = "sales_2026201221.csv"
JSONL_FILE = "sales_2026201221.jsonl"
PARQUET_SNAPPY = "sales_2026201221_snappy.parquet"
PARQUET_ZSTD = "sales_2026201221_zstd.parquet"
RUNS = 3

def avg_time(func):
    times = []
    for _ in range(RUNS):
        t0 = time.perf_counter()
        func()
        times.append(time.perf_counter() - t0)
    return sum(times) / len(times)

def file_mb(path):
    return os.path.getsize(path) / (1024 * 1024)

def main():
    print("CSV oxunur və 'amount' sütunu təmizlənir...")
    df = pd.read_csv(CSV_FILE, dtype={"amount": str})
    df["amount"] = df["amount"].str.replace(",", ".", regex=False).astype(float)

    results = []

    # 1. CSV (müqayisə bazası)
    csv_full = avg_time(lambda: pd.read_csv(CSV_FILE))
    csv_amt = avg_time(lambda: pd.read_csv(CSV_FILE, usecols=["amount"]))
    results.append(("CSV (orijinal)", file_mb(CSV_FILE), None, csv_full, csv_amt))

    # 2. JSON Lines
    jsonl_w = avg_time(lambda: df.to_json(JSONL_FILE, orient="records", lines=True, force_ascii=False))
    jsonl_full = avg_time(lambda: pd.read_json(JSONL_FILE, lines=True))
    jsonl_amt = avg_time(lambda: pd.read_json(JSONL_FILE, lines=True)[["amount"]])
    results.append(("JSON Lines", file_mb(JSONL_FILE), jsonl_w, jsonl_full, jsonl_amt))

    # 3. Parquet (snappy)
    pq_s_w = avg_time(lambda: df.to_parquet(PARQUET_SNAPPY, engine="pyarrow", compression="snappy", index=False))
    pq_s_full = avg_time(lambda: pd.read_parquet(PARQUET_SNAPPY, engine="pyarrow"))
    pq_s_amt = avg_time(lambda: pd.read_parquet(PARQUET_SNAPPY, engine="pyarrow", columns=["amount"]))
    results.append(("Parquet (snappy)", file_mb(PARQUET_SNAPPY), pq_s_w, pq_s_full, pq_s_amt))

    # 4. Parquet (zstd)
    pq_z_w = avg_time(lambda: df.to_parquet(PARQUET_ZSTD, engine="pyarrow", compression="zstd", index=False))
    pq_z_full = avg_time(lambda: pd.read_parquet(PARQUET_ZSTD, engine="pyarrow"))
    pq_z_amt = avg_time(lambda: pd.read_parquet(PARQUET_ZSTD, engine="pyarrow", columns=["amount"]))
    results.append(("Parquet (zstd)", file_mb(PARQUET_ZSTD), pq_z_w, pq_z_full, pq_z_amt))

    print("\n| Format | Ölçü (MB) | Yazma (s) | Tam oxuma (s) | Yalnız amount (s) |")
    print("| :--- | :---: | :---: | :---: | :---: |")
    for name, size, wt, fr, ar in results:
        w_str = f"{wt:.3f}" if wt is not None else "—"
        print(f"| {name} | {size:.2f} | {w_str} | {fr:.3f} | {ar:.3f} |")

    meta = pq.ParquetFile(PARQUET_ZSTD).metadata
    print(f"\nParquet (zstd) metadata -> Row groups: {meta.num_row_groups}, Rows: {meta.num_rows:,}, Columns: {meta.num_columns}")

if __name__ == "__main__":
    main()

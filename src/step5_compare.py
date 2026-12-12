import csv
import time
import tracemalloc
from collections import defaultdict
import pandas as pd
import duckdb

CSV_FILE = "sales_2026201221.csv"

def agg_generator():
    totals = defaultdict(float)
    bad_rows = 0
    bad_sum = 0.0
    with open(CSV_FILE, "r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            raw = row["amount"]
            try:
                amt = float(raw)
            except ValueError:
                bad_rows += 1
                amt = float(raw.replace(",", "."))
                bad_sum += amt
            totals[(row["category"], row["store"])] += amt
    return dict(totals), bad_rows, bad_sum

def agg_pandas_chunks(chunksize=100_000):
    totals = defaultdict(float)
    for chunk in pd.read_csv(CSV_FILE, chunksize=chunksize, dtype={"amount": str}):
        chunk["amount"] = chunk["amount"].str.replace(",", ".", regex=False).astype(float)
        grouped = chunk.groupby(["category", "store"])["amount"].sum()
        for key, val in grouped.items():
            totals[key] += float(val)
    return dict(totals)

def agg_duckdb():
    con = duckdb.connect()
    rows = con.execute(f"""
        SELECT category, store,
               SUM(CAST(REPLACE(amount, ',', '.') AS DOUBLE)) AS total_amt
        FROM read_csv('{CSV_FILE}', types={{'amount': 'VARCHAR'}})
        GROUP BY category, store
    """).fetchall()
    con.close()
    return {(cat, store): float(val) for cat, store, val in rows}

def measure(func):
    tracemalloc.start()
    t0 = time.perf_counter()
    res = func()
    elapsed = time.perf_counter() - t0
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return res, elapsed, peak / (1024 * 1024)

def main():
    (gen_res, bad_rows, bad_sum), gen_t, gen_mem = measure(agg_generator)
    pd_res, pd_t, pd_mem = measure(agg_pandas_chunks)
    ddb_res, ddb_t, ddb_mem = measure(agg_duckdb)

    # Nəticələrin eyniliyini yoxla
    max_diff_pd = max(abs(gen_res[k] - pd_res[k]) for k in gen_res)
    max_diff_ddb = max(abs(gen_res[k] - ddb_res[k]) for k in gen_res)
    grand_total = sum(gen_res.values())

    print(f"Vergüllü sətir sayı: {bad_rows:,} | Düzəldilən məbləğ: {bad_sum:,.2f} ({bad_sum/grand_total*100:.3f}%)")
    print(f"Ümumi cəm (Grand Total): {grand_total:,.2f}")
    print(f"Maksimum fərq -> Generator vs Pandas: {max_diff_pd:.6f} | Generator vs DuckDB: {max_diff_ddb:.6f}")

    print("\n| Üsul | İcra müddəti (s) | Pik yaddaş — Python tracemalloc (MB) | Nəticə eynidir? |")
    print("| :--- | :---: | :---: | :---: |")
    print(f"| Python Generator | {gen_t:.3f} | {gen_mem:.3f} | Baza |")
    print(f"| Pandas (chunksize=100k) | {pd_t:.3f} | {pd_mem:.3f} | {'Bəli' if max_diff_pd < 0.01 else 'Xeyr'} |")
    print(f"| DuckDB | {ddb_t:.3f} | {ddb_mem:.3f} | {'Bəli' if max_diff_ddb < 0.01 else 'Xeyr'} |")

if __name__ == "__main__":
    main()

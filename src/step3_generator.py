import csv
import time
import tracemalloc
from collections import defaultdict

CSV_FILE = "sales_2026201221.csv"

def read_sales_generator(filepath):
    """Faylı yaddaşa yükləmədən sətir-sətir oxuyan Python generatoru."""
    with open(filepath, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            yield row

def main():
    tracemalloc.start()
    t0 = time.perf_counter()

    totals = defaultdict(float)
    bad_rows = 0
    bad_rows_sum = 0.0
    total_rows = 0

    for row in read_sales_generator(CSV_FILE):
        total_rows += 1
        raw_amount = row["amount"]
        try:
            amt = float(raw_amount)
        except ValueError:
            # Səbəb: bəzi sətirlərdə onluq ayırıcı nöqtə əvəzinə vergüldür (məs: "12,45")
            bad_rows += 1
            amt = float(raw_amount.replace(",", "."))
            bad_rows_sum += amt

        totals[(row["category"], row["store"])] += amt

    elapsed = time.perf_counter() - t0
    current_mem, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    grand_total = sum(totals.values())
    impact_pct = (bad_rows_sum / grand_total) * 100

    print(f"Ümumi sətir sayı: {total_rows:,}")
    print(f"Ədədə çevrilməyən (vergüllü) sətir sayı: {bad_rows:,} ({bad_rows/total_rows*100:.3f}%)")
    print(f"Düzəldilmiş sətirlərin ümumi məbləğə təsiri: {bad_rows_sum:,.2f} ({impact_pct:.3f}%)")
    print(f"Ümumi cəm (Grand Total): {grand_total:,.2f}")
    print(f"İcra müddəti: {elapsed:.3f} saniyə")
    print(f"Pik yaddaş (tracemalloc): {peak_mem / 1024:.2f} KB ({peak_mem / (1024*1024):.4f} MB)")
    print("\n--- Kateqoriya x Mağaza (ilk 8 nəticə) ---")
    for (cat, store), val in sorted(totals.items())[:8]:
        print(f"  {cat:<12} | {store:<16} | {val:>12,.2f}")

if __name__ == "__main__":
    main()

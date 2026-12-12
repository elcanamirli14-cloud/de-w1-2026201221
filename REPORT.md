# Həftə 1 — Hesabat: Mühit, Formatlar və Böyük Fayllar

**Tələbə:** Elcan Əmirli | **ID:** M2026201221 (`2026201221`) | **Qrup:** M656a  
**Dataset:** `sales_2026201221.csv` — **1,069,099 sətir** (başlıqla 1,069,100), ölçü: **43.93 MB** (`44M`).

---

## (a) Formatların Müqayisəsi və Ən Səmərəli Format

3 ölçmənin orta nəticələri:

| Format | Ölçü (MB) | Yazma (s) | Tam oxuma (s) | Yalnız `amount` (s) |
| :--- | :---: | :---: | :---: | :---: |
| CSV (orijinal) | 43.93 | — | 0.046 | 0.070 |
| JSON Lines | 94.39 | 1.452 | 2.302 | 2.292 |
| Parquet (snappy) | 8.24 | 0.232 | 0.179 | 0.007 |
| **Parquet (zstd)** | **5.08** | **0.234** | **0.036** | **0.008** |

**Nəticə:** Mənim datamda ən səmərəli format **Parquet (zstd)** oldu. CSV-dən **8.6 dəfə** (43.93 MB → 5.08 MB), JSON Lines-dan isə **18.6 dəfə** (94.39 MB → 5.08 MB) kiçikdir. JSON Lines hər sətirdə sütun adlarını təkrarladığı üçün CSV-dən 2.15 dəfə böyük çıxır. Parquet sütun əsaslı (columnar) olduğu üçün yalnız `amount` sütununu oxumaq cəmi **0.008 s** çəkir (JSONL-dən ~286 dəfə sürətli), tam oxuma isə **0.036 s** ilə hətta CSV-ni də geridə qoyur.

---

## (b) `store` Sütunundakı Vergül və Sütunların Sürüşməməsi

`head -5` ilə baxdıqda 2-ci sətirdə belə görünür: `2,ərzaq,"Bakı, Nərimanov",24.23,2026-07-03`. `csv.writer` içində vergül olan `"Bakı, Nərimanov"` dəyərini avtomatik cüt dırnaq (`"..."`) içinə alır (RFC 4180 standartı). Oxuma zamanı adi `.split(",")` əvəzinə `csv.DictReader`, `pandas.read_csv` və DuckDB `read_csv` istifadə edildiyi üçün dırnaq daxilindəki vergül sütun ayırıcısı kimi yox, mətnin hissəsi kimi qəbul olunur və sütunlar sürüşmür.

---

## (c) Ədədə Çevrilməyən Sətirlərin Emalı və Nəticəyə Təsiri

* **Aşkarlanan problem:** 1,069,099 sətirdən **3,184 sətirdə** (`0.298%`) `amount` sütununda onluq ayırıcı nöqtə əvəzinə vergül yazılıb (məs: `12,45`), bu da `float()` çevirməsində `ValueError` yaradır.
* **Həll:** Bu sətirləri silmək əvəzinə vergülü nöqtə ilə əvəz edib (`.replace(",", ".")`) `float`-a çevirdim.
* **Nəticəyə təsiri:** Düzəldilən 3,184 sətrin ümumi məbləği **106,227.55** təşkil edir ki, bu da ümumi cəmin (**35,377,886.76**) tam **0.300%**-dir. Bu sətirlər atılsaydı, hesabatda 106 minlik ciddi itki yaranardı.

---

## Üç Üsulun Müqayisəsi (`category × store` aqreqasiyası)

| Üsul | İcra müddəti (s) | Pik Python RAM — `tracemalloc` (MB) | Nəticə eynidir? |
| :--- | :---: | :---: | :---: |
| Python Generator | 6.822 | 0.074 | Baza (`35,377,886.76`) |
| Pandas (`chunksize=100k`) | 2.024 | 7.952 | Bəli (fərq: `0.000000`) |
| **DuckDB** | **0.132** | **0.009** | **Bəli (fərq: `0.000000`)** |

*Qeyd:* DuckDB hesablamaları C++ mühərrikində (Python heap-dən kənarda) icra etdiyi üçün `tracemalloc` göstəricisi 0.009 MB çıxır və icra sürətinə görə Generator-dan **51.7 dəfə**, Pandas chunksize-dan isə **15.3 dəfə** sürətlidir.

---

## Sınanmış Peşəkar Alətlər ("Maraqlı məsləhətlər")

1. **Terminal yoxlaması (`wc -l`, `du -h`, `head -5`):** 44 MB-lıq faylı Excel-də açmadan 1 saniyədən az vaxtda 1,069,100 sətir olduğunu və `"Bakı, Nərimanov"` dəyərinin dırnaqla qorunduğunu gördüm.
2. **Parquet metadata (`ParquetFile.metadata`):** `sales_2026201221_zstd.parquet` faylının daxilində **2 row group**, **1,069,099 sətir** və **5 sütun** saxlandığını faylı tam oxumadan yoxladım.

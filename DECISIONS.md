# Qərar Jurnalı (DECISIONS.md)

**Tələbə:** Elcan Əmirli | **ID:** M2026201221 (`2026201221`)

---

## Qərar 1: Vergüllü `amount` sətirlərini silmək əvəzinə təmizləyib saxlamaq
* **Seçilən yanaşma:** `ValueError` verən 3,184 sətirdə `,` simvolunu `.` ilə əvəz edib `float`-a çevirmək.
* **Rədd edilən alternativ:** `errors="coerce"` ilə `NaN` edib sətirləri silmək (drop).
* **Səbəb (öz datama istinadla):** Bu 3,184 sətrin cəmi **106,227.55** (ümumi məbləğin **0.300%**-i) təşkil edir. Onları silmək real satış dövriyyəsini süni şəkildə azaldardı; format düzəlişi isə 100% məlumat bütövlüyü verdi.

## Qərar 2: Analitik saxlama formatı kimi Parquet (zstd) seçilməsi
* **Seçilən yanaşma:** `Parquet (zstd)` formatı.
* **Rədd edilən alternativlər:** `JSON Lines` və `Parquet (snappy)`.
* **Səbəb (öz datama istinadla):** `JSON Lines` 94.39 MB yer tutur və 2.302 s-ə oxunur. `Parquet (zstd)` isə `snappy` ilə eyni yazma sürətinə (0.234 s vs 0.232 s) malik olsa da, ölçüsü **5.08 MB** (snappy-dən 38% daha kiçik) və tam oxuma müddəti **0.036 s** (snappy-dən ~5 dəfə sürətli) çıxdı.

## Qərar 3: Böyük CSV aqreqasiyası üçün DuckDB seçilməsi
* **Seçilən yanaşma:** `DuckDB` SQL mühərriki.
* **Rədd edilən alternativlər:** Saf Python Generator və Pandas `chunksize=100_000`.
* **Səbəb (öz datama istinadla):** Hər üç üsul `0.000000` fərqlə eyni nəticəni (`35,377,886.76`) versə də, DuckDB **0.132 s** müddətlə Python Generator-dan (6.822 s) 51 dəfə, Pandas chunksize-dan (2.024 s) isə 15 dəfə daha sürətli nəticə verdi.

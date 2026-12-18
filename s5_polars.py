"""TAPŞIRIQ 5 — pandas vs Polars (lazy). İşlət: python s5_polars.py <ID>
Əvvəl:  pip install polars
Müqayisə: təmizləmə + 4(a) (şəhər × ay gəlir). Vaxt = 3 ölçmənin ortası (median)."""
import math
import time

import pandas as pd

from common import CITY_MAP, DATA_YEAR, OUTLIER_K, RESULTS, get_id, save_summary
from s2_clean import clean_customers, clean_orders

try:
    import polars as pl
except ImportError:
    raise SystemExit("Polars quraşdırılmayıb:  pip install polars")

sid = get_id()


def pandas_pipeline():
    stats = {}
    o = clean_orders(pd.read_csv(f"orders_{sid}.csv"), stats)
    c = clean_customers(pd.read_json(f"customers_{sid}.jsonl", lines=True), stats)
    m = o.merge(c[["customer_id", "city"]], on="customer_id", how="left", validate="m:1")
    m = m[(m["status"] == "completed") & m["city"].notna()].copy()
    m["month"] = m["order_date"].dt.month
    out = m.groupby(["city", "month"], as_index=False)["amount"].sum().rename(columns={"amount": "revenue"})
    return out.sort_values(["city", "month"]).reset_index(drop=True)


def build_polars_lazy():
    """Hər şey LAZY: oxumadan nəticəyə qədər bir plan. Yalnız outlier həddi üçün bir kiçik collect var."""
    cust = (
        pl.scan_ndjson(f"customers_{sid}.jsonl")
        .unique(subset="customer_id", keep="first", maintain_order=True)           # C1
        .with_columns(pl.col("city").str.strip_chars().str.to_lowercase().replace(CITY_MAP))  # C2
        .select("customer_id", "city")
    )
    base = (
        pl.scan_csv(f"orders_{sid}.csv", infer_schema_length=0)                     # hamısı mətn kimi
        .unique(maintain_order=True)                                                # O1
        .with_columns(
            pl.col("customer_id").cast(pl.Int64),
            pl.col("status").str.strip_chars().str.to_lowercase(),                  # O2
            pl.col("amount").cast(pl.Float64, strict=False),                        # 'N/A' -> null
            pl.col("order_date").str.to_date("%d.%m.%Y"),
        )
        .filter(pl.col("amount").is_not_null())                                     # O3
        .filter(pl.col("amount") > 0)                                               # O4
    )
    # O5: hədd Q3 + K*IQR (log miqyasında, pandas kimi 'linear' interpolyasiya)
    lg = pl.col("amount").log()
    thr = base.select(
        q1=lg.quantile(0.25, interpolation="linear"),
        q3=lg.quantile(0.75, interpolation="linear"),
    ).collect()
    q1v, q3v = float(thr["q1"][0]), float(thr["q3"][0])
    upper = math.exp(q3v + OUTLIER_K * (q3v - q1v))

    orders = (
        base.filter(pl.col("amount") <= upper)                                      # O5
        .filter(pl.col("order_date").dt.year() == DATA_YEAR)                        # O6
    )
    return (
        orders.join(cust, on="customer_id", how="left")
        .filter((pl.col("status") == "completed") & pl.col("city").is_not_null())
        .group_by("city", pl.col("order_date").dt.month().alias("month"))
        .agg(pl.col("amount").sum().alias("revenue"))
        .sort("city", "month")
    )


def polars_pipeline():
    return build_polars_lazy().collect().to_pandas()


def bench(fn, n=3):
    times, res = [], None
    for _ in range(n):
        t = time.perf_counter()
        res = fn()
        times.append(time.perf_counter() - t)
    return sorted(times)[1], times, res


t_pd, all_pd, r_pd = bench(pandas_pipeline)
t_pl, all_pl, r_pl = bench(polars_pipeline)

same = (len(r_pd) == len(r_pl)
        and (r_pd["city"].values == r_pl["city"].values).all()
        and (r_pd["month"].values == r_pl["month"].values).all()
        and (abs(r_pd["revenue"].values - r_pl["revenue"].values) < 0.01).all())
print(f"pandas : median {t_pd:.3f}s  (3 ölçmə: {[round(x, 3) for x in all_pd]})")
print(f"Polars : median {t_pl:.3f}s  (3 ölçmə: {[round(x, 3) for x in all_pl]})")
print(f"Sürət fərqi: Polars pandas-dan {t_pd / t_pl:.1f}x {'sürətli' if t_pd > t_pl else 'yavaş'}")
print("Nəticələr eynidir:", same)

lf = build_polars_lazy()
try:
    plan_opt, plan_raw = lf.explain(optimized=True), lf.explain(optimized=False)
except TypeError:                    # yeni Polars versiyalarında parametr adı fərqli ola bilər
    plan_opt, plan_raw = lf.explain(), lf.explain()
(RESULTS / f"polars_explain_{sid}.txt").write_text(
    "=== OPTİMALLAŞDIRILMIŞ PLAN ===\n" + plan_opt + "\n\n=== OPTİMALLAŞDIRILMAMIŞ PLAN ===\n" + plan_raw,
    encoding="utf-8")
print("\n--- explain (optimized) ---\n" + plan_opt)

save_summary(sid, pandas_sec=round(t_pd, 3), polars_sec=round(t_pl, 3),
             speedup=round(t_pd / t_pl, 2), pandas_runs=[round(x, 3) for x in all_pd],
             polars_runs=[round(x, 3) for x in all_pl], pandas_polars_same=bool(same))

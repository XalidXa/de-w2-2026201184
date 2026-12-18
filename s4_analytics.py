"""TAPŞIRIQ 4 — Analitik cədvəllər. İşlət: python s4_analytics.py <ID>   (əvvəl s3_merge.py)"""
import pandas as pd

from common import get_id, save_summary

sid = get_id()
m = pd.read_csv(f"merged_{sid}.csv", parse_dates=["order_date"])
known = m[m["_merge"] == "both"]                      # müştərisi (şəhəri) məlum olanlar

# (a) Şəhər × ay gəlir pivotu — yalnız tamamlanmış sifarişlər
comp = known[known["status"] == "completed"].copy()
comp["month"] = comp["order_date"].dt.month
pivot = comp.pivot_table(index="city", columns="month", values="amount",
                         aggfunc="sum", fill_value=0).round(2)
pivot.to_csv(f"results/pivot_city_month_{sid}.csv", encoding="utf-8-sig")
print("(a) Şəhər × ay gəlir pivotu\n", pivot.to_string())


# (b) Müştərinin 1-ci və 2-ci sifarişi arasındakı günlərin medianası
def median_gap(df):
    d = df.sort_values(["customer_id", "order_date", "order_id"]).copy()
    d["rn"] = d.groupby("customer_id").cumcount()
    first = d[d["rn"] == 0].set_index("customer_id")["order_date"]
    second = d[d["rn"] == 1].set_index("customer_id")["order_date"]
    gap = (second - first).dropna().dt.days
    return float(gap.median()), len(gap)


med_all, n_all = median_gap(known)
med_comp, n_comp = median_gap(comp)
print(f"\n(b) Median gün (bütün təmiz sifarişlər): {med_all}  ({n_all} müştəri ≥2 sifarişli)")
print(f"    Median gün (yalnız completed)      : {med_comp}  ({n_comp} müştəri)")

# (c) Gəlirin ən çox olduğu ay və şəhər
by_month = comp.groupby("month")["amount"].sum()
by_city = comp.groupby("city")["amount"].sum()
by_cell = comp.groupby(["city", "month"])["amount"].sum()
top_month, top_city, top_cell = by_month.idxmax(), by_city.idxmax(), by_cell.idxmax()
print(f"\n(c) Ən çox gəlirli ay: {top_month} ({by_month.max():,.2f})")
print(f"    Ən çox gəlirli şəhər: {top_city} ({by_city.max():,.2f})")
print(f"    Ən yüksək xana (şəhər, ay): {top_cell} ({by_cell.max():,.2f})")

save_summary(sid, completed_known_orders=len(comp), total_completed_revenue=round(float(comp['amount'].sum()), 2),
             median_gap_all=med_all, median_gap_completed=med_comp,
             top_month=int(top_month), top_month_revenue=round(float(by_month.max()), 2),
             top_city=top_city, top_city_revenue=round(float(by_city.max()), 2),
             top_cell=[top_cell[0], int(top_cell[1])], top_cell_revenue=round(float(by_cell.max()), 2))

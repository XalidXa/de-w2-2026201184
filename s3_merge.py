"""TAPŞIRIQ 3 — Birləşdirmə. İşlət: python s3_merge.py <ID>   (əvvəl s2_clean.py işləməlidir)"""
import pandas as pd

from common import get_id, save_summary

sid = get_id()
orders = pd.read_csv(f"orders_clean_{sid}.csv", parse_dates=["order_date"])
cust = pd.read_csv(f"customers_clean_{sid}.csv")

# --- A) Müştəri cədvəlini həll etməsək nə olardı? (dublikatlı XAM cədvəllə sınaq) ---
raw_c = pd.read_json(f"customers_{sid}.jsonl", lines=True)[["customer_id", "city"]]
try:
    orders.merge(raw_c, on="customer_id", how="left", validate="m:1")
    print("validate keçdi (gözlənilmirdi)")
except pd.errors.MergeError as e:
    print("validate='m:1' XAM müştəri cədvəlində xəta verdi (yaxşı!):\n  ", str(e)[:120])

bad = orders.merge(raw_c, on="customer_id", how="left")  # validate-siz
completed = orders["status"] == "completed"
rev_ok = orders.loc[completed, "amount"].sum()
rev_bad = bad.loc[bad["status"] == "completed", "amount"].sum()
extra_rows = len(bad) - len(orders)
print(f"Dublikatlı müştəri ilə birləşdirsək: +{extra_rows} artıq sətir, "
      f"gəlir {rev_ok:,.2f} -> {rev_bad:,.2f} (+{rev_bad - rev_ok:,.2f})")

# --- B) Düzgün birləşdirmə ---
merged = orders.merge(cust[["customer_id", "city", "email", "phone"]],
                      on="customer_id", how="left", validate="m:1", indicator=True)
vc = merged["_merge"].value_counts()
orph = merged[merged["_merge"] == "left_only"]
print("\nindicator nəticəsi:\n", vc)
print(f"\nMüştərisi tapılmayan sifariş: {len(orph)} (unikal customer_id: {orph['customer_id'].nunique()}), "
      f"məbləğ cəmi {orph['amount'].sum():,.2f}")

merged.to_csv(f"merged_{sid}.csv", index=False)
orph.to_csv(f"orphans_{sid}.csv", index=False)

save_summary(sid, merged_rows=len(merged), matched=int(vc.get("both", 0)),
             orphan_orders=len(orph), orphan_customer_ids=int(orph["customer_id"].nunique()),
             orphan_amount=round(float(orph["amount"].sum()), 2),
             dup_cust_extra_rows=int(extra_rows), dup_cust_revenue_inflation=round(float(rev_bad - rev_ok), 2))

# keyfiyyət cədvəlinə yetim sətri əlavə et
q = pd.read_csv("quality_dimensions.csv")
q = q[q["problem"] != "orders.customer_id müştəridə yoxdur"]
q.loc[len(q)] = ["Ardıcıllıq", "orders.customer_id müştəridə yoxdur", len(orph), "merge(indicator=True) left_only"]
q.to_csv("quality_dimensions.csv", index=False, encoding="utf-8-sig")

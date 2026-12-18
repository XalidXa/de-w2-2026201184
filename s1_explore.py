"""TAPŞIRIQ 1 — Tanıma. İşlət: python s1_explore.py <ID>
Çıxışı ekran görüntüsünə al (whoami, date və ID görünsün)."""
import pandas as pd
from common import get_id

sid = get_id()
orders = pd.read_csv(f"orders_{sid}.csv")
cust = pd.read_json(f"customers_{sid}.jsonl", lines=True)

for name, df in [("ORDERS", orders), ("CUSTOMERS", cust)]:
    print(f"\n{'=' * 20} {name} {'=' * 20}")
    print("shape:", df.shape)
    print("\n--- info() ---")
    df.info()
    print("\n--- isna().sum() ---")
    print(df.isna().sum())
    print("\n--- describe(include='all') ---")
    print(df.describe(include="all").T)
    print("\n--- sample(15, random_state=1)  (head() aldadır!) ---")
    print(df.sample(15, random_state=1))

print("\n--- orders: value_counts ---")
print(orders["status"].value_counts(dropna=False))
print("\n--- customers: city value_counts ---")
print(cust["city"].value_counts(dropna=False))

print("\n--- Şübhə yoxlamaları ---")
print("orders tam dublikat sətir      :", int(orders.duplicated().sum()))
print("customers tam dublikat sətir   :", int(cust.duplicated().sum()))
print("amount < 0                     :", int((orders["amount"] < 0).sum()))
print("amount boş (N/A -> NaN)        :", int(orders["amount"].isna().sum()))
print("amount ən böyük 5              :", orders["amount"].nlargest(5).tolist())
print("tarix ili 2026 deyil           :", int((~orders["order_date"].str.endswith("2026")).sum()))
print("orders.customer_id müştəri cədvəlində yoxdur:",
      int((~orders["customer_id"].isin(cust["customer_id"])).sum()))
print("customers.phone nümunələri     :", cust["phone"].sample(5, random_state=1).tolist())

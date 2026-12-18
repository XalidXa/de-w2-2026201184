"""TAPŞIRIQ 2 — Təmizləmə + cleaning_log.csv. İşlət: python s2_clean.py <ID>

Hər ADDIM ayrıca commit olmalıdır (bax: GUIDE.md -> Git planı).
Qayda dəyişikliyi üçün yuxarıdakı sabitlərə (common.py) və aşağıdakı addımlara bax.
"""
import numpy as np
import pandas as pd

from common import (DATA_YEAR, OUTLIER_K, OUTLIER_POLICY, RESULTS, get_id,
                    norm_city, save_summary)

LOG = []


def log(step, before, after, affected, reason):
    LOG.append({"addım": step, "əvvəl_sətir": before, "sonra_sətir": after,
                "təsir_edən_sətir": affected, "səbəb": reason})


def clean_customers(raw: pd.DataFrame, stats: dict) -> pd.DataFrame:
    df = raw.copy()

    # --- ADDIM C1: müştəri dublikatları ---
    n0 = len(df)
    # yoxlama: dublikatlar tam eynidir (yəni təhlükəsiz silmək olar)
    assert df.duplicated().sum() == df.duplicated("customer_id").sum()
    dup = df.duplicated(keep="first")
    df = df[~dup].reset_index(drop=True)
    stats["cust_dup"] = int(dup.sum())
    log("C1 müştəri dublikatı sil", n0, len(df), int(dup.sum()),
        "Eyni customer_id və eyni məzmun iki dəfə yazılıb; qalsa birləşdirmədə sifarişlər ikiqat sayılar")
    # --- ADDIM C2: şəhər adlarını standartlaşdır ---
    n0 = len(df)
    mapped = df["city"].map(norm_city)
    assert mapped.notna().all(), "xəritədə olmayan şəhər yazılışı var"
    changed = int((mapped != df["city"]).sum())
    df["city"] = mapped
    stats["city_variants_fixed"] = changed
    log("C2 şəhər standartlaşdır", n0, len(df), changed,
        "BAKU/baki/' Bakı ' kimi yazılışlar 4 standart şəhərə (Bakı, Gəncə, Sumqayıt, Lənkəran) gətirildi")
    # --- ADDIM C3: telefon formatı ---
    n0 = len(df)
    digits = df["phone"].str.replace(r"\D", "", regex=True).str.replace(r"^(994|0)", "", regex=True)
    assert (digits.str.len() == 9).all()
    new_phone = "+994 " + digits.str[:2] + " " + digits.str[2:]
    changed = int((new_phone != df["phone"]).sum())
    df["phone"] = new_phone
    stats["phone_fixed"] = changed
    log("C3 telefon formatı", n0, len(df), changed,
        "3 fərqli format (+994 50 ..., 050-..., (055) ...) vahid '+994 XX XXXXXXX' formatına")
    # --- ADDIM C4: boş email (silmirik) ---
    n0 = len(df)
    n_null = int(df["email"].isna().sum())
    stats["email_null"] = n_null
    log("C4 boş email (saxla)", n0, len(df), n_null,
        "Email gəlir hesabına təsir etmir; müştərini silmək sifarişləri itirərdi. Boş saxlanıldı")
    return df


def clean_orders(raw: pd.DataFrame, stats: dict) -> pd.DataFrame:
    df = raw.copy()
    df["order_date"] = pd.to_datetime(df["order_date"], format="%d.%m.%Y")

    # --- ADDIM O1: sifariş dublikatları ---
    n0 = len(df)
    assert df.duplicated().sum() == df.duplicated("order_id").sum()
    dup = df.duplicated(keep="first")
    df = df[~dup].reset_index(drop=True)
    stats["ord_dup"] = int(dup.sum())
    log("O1 sifariş dublikatı sil", n0, len(df), int(dup.sum()),
        "Eyni order_id və eyni məzmun iki dəfə yazılıb; gəliri şişirdir")
    # --- ADDIM O2: status hərf registri ---
    n0 = len(df)
    st = df["status"].str.strip().str.lower()
    changed = int((st != df["status"]).sum())
    df["status"] = st
    stats["status_case_fixed"] = changed
    log("O2 status kiçik hərf", n0, len(df), changed,
        "'Completed' və 'completed' eyni statusdur; düzəldilməsə tamamlanmış sifarişlərin bir hissəsi itər")
    # --- ADDIM O3: boş (N/A) məbləğ ---
    n0 = len(df)
    amt = pd.to_numeric(df["amount"], errors="coerce")
    bad = amt.isna()
    df["amount"] = amt
    df = df[~bad].reset_index(drop=True)
    stats["amount_na"] = int(bad.sum())
    log("O3 boş məbləği sil", n0, len(df), int(bad.sum()),
        "Məbləğ 'N/A'. Düzgün dəyəri bilmirik; median ilə doldurmaq saxta gəlir yaradardı")
    # --- ADDIM O4: mənfi məbləğ ---
    n0 = len(df)
    neg = df["amount"] <= 0
    df = df[~neg].reset_index(drop=True)
    stats["amount_negative"] = int(neg.sum())
    log("O4 mənfi məbləği sil", n0, len(df), int(neg.sum()),
        "Sifariş məbləği mənfi ola bilməz; qaytarma statusu da yoxdur, ona görə xəta sayıldı")
    return df


if __name__ == "__main__":
    sid = get_id()
    stats = {}
    raw_c = pd.read_json(f"customers_{sid}.jsonl", lines=True)
    raw_o = pd.read_csv(f"orders_{sid}.csv")
    cust = clean_customers(raw_c, stats)
    orders = clean_orders(raw_o, stats)
    cust.to_csv(f"customers_clean_{sid}.csv", index=False)
    orders.to_csv(f"orders_clean_{sid}.csv", index=False)
    pd.DataFrame(LOG).to_csv("cleaning_log.csv", index=False, encoding="utf-8-sig")
    print(pd.DataFrame(LOG).to_string(index=False))
    print(f"orders:    {len(raw_o)} -> {len(orders)}")
    print(f"customers: {len(raw_c)} -> {len(cust)}")

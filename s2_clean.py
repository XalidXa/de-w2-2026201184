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
    return df


if __name__ == "__main__":
    sid = get_id()
    stats = {}
    cust = clean_customers(pd.read_json(f"customers_{sid}.jsonl", lines=True), stats)
    cust.to_csv(f"customers_clean_{sid}.csv", index=False)
    pd.DataFrame(LOG).to_csv("cleaning_log.csv", index=False, encoding="utf-8-sig")
    print(pd.DataFrame(LOG).to_string(index=False))
    print(f"customers: {len(pd.read_json(f'customers_{sid}.jsonl', lines=True))} -> {len(cust)}")

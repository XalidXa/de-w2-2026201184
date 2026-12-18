"""Ortaq köməkçilər: ID oxumaq, şəhər xəritəsi, nəticələrin yadda saxlanması."""
import json
import sys
import unicodedata
from pathlib import Path

RESULTS = Path("results")
RESULTS.mkdir(exist_ok=True)

# Şəhər yazılışlarının hamısı -> standart ad (açarlar: NFC + strip + kiçik hərf)
CITY_MAP = {
    "bakı": "Bakı", "baku": "Bakı", "baki": "Bakı",
    "gəncə": "Gəncə", "gence": "Gəncə", "ganja": "Gəncə",
    "sumqayıt": "Sumqayıt", "sumgait": "Sumqayıt",
    "lənkəran": "Lənkəran", "lankaran": "Lənkəran",
}

DATA_YEAR = 2026          # datanın dövrü; başqa il = vaxtında olma problemi
OUTLIER_K = 3.0           # log-miqyasda Tukey qaydası: Q3 + K * IQR
OUTLIER_POLICY = "drop"   # "drop" = sil, "keep" = saxla (yalnız bayraq qoy)


def get_id() -> int:
    if len(sys.argv) < 2:
        sys.exit("İstifadə: python <skript>.py <TƏLƏBƏ_ID>")
    return int(sys.argv[1])


def norm_city(s):
    """Ekranda eyni görünən, baytı fərqli hərfləri də düzəldir (NFC), sonra xəritədən tapır."""
    if s is None:
        return None
    key = unicodedata.normalize("NFC", str(s)).strip().lower()
    return CITY_MAP.get(key)


def save_summary(sid: int, **kw) -> dict:
    p = RESULTS / f"summary_{sid}.json"
    d = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    d.update(kw)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    return d


def load_summary(sid: int) -> dict:
    p = RESULTS / f"summary_{sid}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}

# DECISIONS.md — Qərar jurnalı (QARALAMA: öz sözünüzlə yenidən yazın, rəqəmləri öz datanızla doldurun)

## Qərar 1 — Boş (N/A) məbləğ: SİL
- **Seçim:** `amount` "N/A" olan sətirləri sildim (ID-mdə: <<say>> sətir).
- **Rədd edilən alternativ:** medianla doldurmaq.
- **Səbəb:** Məbləği bilmirik; median yazsaq saxta gəlir yaranar və hər sifariş "tipik" görünər. Say azdır (~0.3%), silmək nəticəni pozmur.

## Qərar 2 — Mənfi məbləğ: SİL
- **Seçim:** `amount <= 0` sətirləri silindi (<<say>>).
- **Rədd edilən alternativ:** `abs()` ilə müsbətə çevirmək; "qaytarma" saymaq.
- **Səbəb:** Datada qaytarma statusu yoxdur; mənfi işarənin səbəbini bilmirik, `abs()` təxmindir.

## Qərar 3 — Outlier-lər: SİL (log-IQR, K=3)
- **Seçim:** Məbləği həddi (<<hədd>>) aşan sətirlər silindi (<<say>>).
- **Rədd edilən alternativ:** saxlayıb bayraqlamaq; sabit hədd (məs. 1000).
- **Səbəb:** Məbləğlər medianın (<<median>>) ~500 qatıdır — real alış yox, daxiletmə xətası naxışı. Məbləğlər lognormal paylanıb, ona görə IQR-i log miqyasında hesabladım (adi miqyasda IQR çox sətri yanlış "outlier" sayardı). Sabit hədd datadan asılı olmazdı.

## Qərar 4 — Müştərisi tapılmayan sifarişlər: SAXLA, amma pivota salma
- **Seçim:** `left` join; yetimlər (<<say>>) təmiz cədvəldə qalır, `orphans_<ID>.csv`-yə də ayrıldı, şəhər pivotuna düşmür.
- **Rədd edilən alternativ:** silmək; "Naməlum" şəhər yaratmaq.
- **Səbəb:** Sifariş həqiqidir (silsək ümumi gəlir azalır), amma şəhəri bilmirik. "Naməlum" şəhər pivotu çirkləndirərdi.

## Qərar 5 — Müştəri dublikatları: birləşdirmədən ƏVVƏL sil
- **Seçim:** `customer_id` üzrə təkrarlar silindi (<<say>>); sonra `validate="m:1"`.
- **Rədd edilən alternativ:** birləşdirmədən sonra sifariş dublikatını silmək.
- **Səbəb:** Dublikat müştəri sifarişləri ikiqat edir (mənim datamda +<<say>> sətir, gəlir +<<məbləğ>>). `validate` bu xətanı tutur.

## Qərar 6 — Gələcək tarix (2027): SİL
- **Seçim:** İli 2026 olmayan sifarişlər silindi (<<say>>).
- **Rədd edilən alternativ:** ili 2026-ya düzəltmək.
- **Səbəb:** Düzgün tarixi bilmirik. Qeyd: "bu gün" (dekabr 2026) ilə müqayisə etmədim, çünki data 2026-nın bütün aylarını əhatə edir; qayda "il ≠ 2026" kimi seçildi.

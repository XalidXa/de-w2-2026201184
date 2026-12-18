# REPORT — Həftə 2 (ID: 2026201184)

## 1. Sətir sayları
| Cədvəl | Başlanğıc | Son |
|---|---|---|
| orders | 61550 | 60456 |
| customers | 2211 | 2184 |

Birləşmiş cədvəl: 60456 sətir; müştərisi tapılan 59628, tapılmayan (yetim) 828.

## 2. Atılan / dəyişdirilən sətir qrupları və səbəbi
| Addım | Təsir edən sətir | Səbəb |
|---|---|---|
| C1 müştəri dublikatı sil | 27 | Eyni customer_id və eyni məzmun iki dəfə yazılıb; qalsa birləşdirmədə sifarişlər ikiqat sayılar |
| C2 şəhər standartlaşdır | 1328 | BAKU/baki/' Bakı ' kimi yazılışlar 4 standart şəhərə (Bakı, Gəncə, Sumqayıt, Lənkəran) gətirildi |
| C3 telefon formatı | 1461 | 3 fərqli format (+994 50 ..., 050-..., (055) ...) vahid '+994 XX XXXXXXX' formatına |
| C4 boş email (saxla) | 87 | Email gəlir hesabına təsir etmir; müştərini silmək sifarişləri itirərdi. Boş saxlanıldı |
| O1 sifariş dublikatı sil | 366 | Eyni order_id və eyni məzmun iki dəfə yazılıb; gəliri şişirdir |
| O2 status kiçik hərf | 15288 | 'Completed' və 'completed' eyni statusdur; düzəldilməsə tamamlanmış sifarişlərin bir hissəsi itər |
| O3 boş məbləği sil | 168 | Məbləğ 'N/A'. Düzgün dəyəri bilmirik; median ilə doldurmaq saxta gəlir yaradardı |
| O4 mənfi məbləği sil | 303 | Sifariş məbləği mənfi ola bilməz; qaytarma statusu da yoxdur, ona görə xəta sayıldı |
| O5 outlier sil | 131 | Məbləğ > 1501.46 (log-IQR qaydası, K=3.0); median 33.18-dən təxminən 500 dəfə böyük |
| O6 yanlış tarixi sil | 126 | Tarix 2026 dövründən kənardadır (2027) — gələcək tarix, vaxtında olma pozuntusu |

## 3. Yetim sifarişlər
828 sifarişin (30 unikal customer_id) müştərisi customers cədvəlində yoxdur,
cəmi məbləğ 37828.86. <<Onlarla nə etdiniz və niyə? (məs.: təmiz cədvəldə saxladım, şəhər pivotuna salmadım, orphans_2026201184.csv-ə ayırdım)>>

## 4. Outlier-lər
131 sifarişin məbləği 1501.46-dən böyük idi (median 33.18). Siyasət: **drop**.
<<Niyə sildiniz/saxladınız? Əsas: məbləğlər medianın ~500 qatıdır, real alış deyil, daxiletmə xətasına bənzəyir...>>

## 5. Dublikat müştərinin gəlirə təsiri
Müştəri cədvəlini təmizləməsəydik birləşmədə 704 artıq sətir yaranar,
gəlir 16532.99 qədər şişərdi.

## 6. Analitik nəticələr
- Median 1→2-ci sifariş arası: 9.0 gün (yalnız completed: 19.0)
- Ən çox gəlirli ay: 6 (118822.23); şəhər: Lənkəran (363126.83); ən yüksək xana: ['Lənkəran', 2] (33830.4)

## 7. pandas vs Polars (təmizləmə + 4a, 3 ölçmənin ortası)
| | Median (san) | 3 ölçmə |
|---|---|---|
| pandas | ? | ? |
| Polars lazy | ? | ? |

Polars ?x fərq; nəticələr eynidir: ?.
explain() çıxışı: `results/polars_explain_2026201184.txt`.
<<Optimallaşdırıcı nəyi dəyişdi? (məs.: oxuma zamanı lazımsız sütunları atdı / filtrləri irəli çəkdi)>>

## 8. Sınadığım məsləhətlər (ən azı 2)
- <<Məsləhət 1: nə öyrəndim — bir cümlə>>
- <<Məsləhət 2: nə öyrəndim — bir cümlə>>

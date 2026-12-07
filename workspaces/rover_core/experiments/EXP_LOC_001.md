# EXP_LOC_001: Dururken konum titremesi (`lio_map_bridge` çıkış yumuşatma)

## Deney Başlığı

2026-12-07 14:20 canlı gösterimde sahip: "şu an tank olduğu yerde kımıldıyor hareket etmeden".

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-07.
- Dayanak: "Bu problemlerin bugün çözülmesi lazım ... Benden onay bekleme, git ve düzelt."
- Mod: `SIMULATION_ONLY`. Kontrat değişmez: aynı konu ve çerçeveler (`map -> odom` TF, `/localization/pose`). Yalnız `lio_map_bridge` iç parametreleri eklendi.

## Teşhis (koşulardan önce)

1. Gösterimde (14:07–14:24) tank durduğu hâlde RViz'de ve yer istasyonunda kıpırdıyordu.
   - Canlı ölçüm: `map -> base_link` std x yaklaşık 4 cm, aralık 13 cm.
   - Yer gerçeği ve EKF (`odom -> base_link`) duruyordu.
2. Sebep: dururken her GLIM düzeltmesi hız sınırı içinde kabul ediliyor, GNSS ofseti de her fix ile kayıyor. İkisi doğrudan yayımlanan `map -> odom`'a gidiyor.
3. Başsız kayıtlarda kalkıştan sonraki duruşta titreme yok (std 0.03 cm). Gösterimde ise "GNSS aligned to map" satırı tank 11 m sürdükten sonra geliyor (`demo/sim.log`). Titremenin GNSS hizalamasından sonra başladığı tahmin ediliyor. Ölçüm prosedürü bu yüzden önce sürüyor, sonra duruyor.

## Değişiklik (`feature/loc-stationary-hold`)

`lio_map_bridge.py` içinde `StillSmoother`. İç düzeltme mantığı (kabul/ret, GNSS, kapılar) değişmedi; yalnız yayımlanan değer değişti.
- EKF `still_after_s` (1 s) boyunca durursa yayımlanan `map -> odom` hedefe üstel olarak yaklaşır (`still_smoothing_s` 5 s). `/localization/pose` da bu yumuşatılmış düzeltme × son `odom -> base_link` olur. Durma eşiği `still_speed_mps` 0.02, `still_yaw_rate_radps` 0.02.
- Hareket ederken yayımlanan değer hedefe 1 m/s ve 0.5 rad/s hızla yetişir. Santimetre farkları hemen gelir, büyük düzeltme sıçramadan gelir.
- `still_smoothing_s` ≤ 0 ise eski davranış.
- Birim testleri (6 yeni): `test/test_lio_map_bridge.py`.

## Hipotez ve ölçütler (koşulardan önce sabit, 2026-12-07 16:40; sonra değişmez)

**Duruş ölçümü** (`~/ika_r18_runs/loc001/still.sh` + `jitter.py`):
- Plato başlangıcı, map (3, −9) ve (12.5, 0) hedefleri, ardından 70 s duruş.
- `/tf` ve yer gerçeği kaydedilir. Duruş penceresinin ilk 10 s'si atılır.
- Taban: `develop` köprüsü (r12 kurulumu; köprü `develop` ile aynı, dünya yalnız dokulu). Aday: `feature/loc-stationary-hold`.
- Taban titremeyi göstermezse (std x ve y < 1 cm) J1 bilgisiz sayılır ve "yeniden üretilemedi" diye yazılır. Ölçüt gevşetilmez.

| # | Ölçüt | Eşik |
|---|---|---|
| J1 | Aday, TF `map -> base_link`, duruş penceresi | std x ve y ≤ 1.0 cm, uçtan uca ≤ 3 cm, yaw uçtan uca ≤ 0.3° |
| J2 | Aday, `/localization/pose`, aynı pencere | J1 ile aynı eşikler |
| J3 | GNSS hizalaması iki koşuda da oldu | evet |
| U | `rover_navigation` birim testleri | geçer |

**Regresyon** (`scripts/run_sim_repeats.sh`, native, aday dal):

| Test | Koşu | Eşik |
|---|---|---|
| `test_sim_terrain_negative` | 5 | 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz örneği 0 |
| `test_sim_terrain_slopes` | 5 | ≥ 4/5 (`develop` 9/10) |
| `test_sim_terrain_mountain` | 5 | ≥ 4/5 |
| `test_sim_survey_lidar` | 3 | ≥ 2/3 (`develop` 2/3, bilinen `reverse_refused`) |
| `test_sim_localization` | 3 | 3/3 |
| `test_sim_survey_localization`, `test_sim_mapping`, `test_sim_navigation`, `test_sim_terrain_rough`, `test_sim_terrain_slippery`, `test_sim_terrain_ditch`, `test_sim_smoke` | 1'er | hepsi geçer |

J1–J3, U ve bütün regresyon eşikleri geçerse `develop`'a alınır. Biri düşerse alınmaz.

## Sapma (aday verisi alınmadan önce, 2026-12-07 16:50)

- Taban koşusu (16:30, iki hedef) **J3'ü sağlamadı**: GNSS hizalanmadı. Hizalama, fix'lerin en az 10 m'lik bir alana yayılmasını bekliyor (`gnss_min_extent_m`); gösterimde tam turdan sonra oldu.
- Bu koşuda titreme de yoktu: std x 0.05 cm, y 0.06 cm, uçtan uca 0.29 / 0.36 cm. Teşhis 3'teki tahmini destekliyor: GNSS hizalanmadan titreme yok.
- İlk aday koşusu, betik değiştirilirken başladığı için 16:45'te veri alınmadan durduruldu. Sayılmaz.
- Değişiklik: rota gösterimdeki tam tur oldu: (3, −9), (12.5, 0), (6, −1), (0, 0), ardından GNSS hizalaması için en çok 60 s beklenir, sonra 70 s duruş. Taban ve aday ikisi de bu rotayla yeniden koşulur.
- Eşikler değişmedi.

## Sapma 2 (aday verisi alınmadan önce, 2026-12-07 17:00)

- Tam turla yeniden koşulan taban (16:51) yine **GNSS hizalaması olmadan** bitti. Titreme yine yoktu: std 0.04 / 0.05 cm.
- Sebep: hizalama ölçüsü, fix'lerin ortalamasından en uzak fix'e mesafedir. Gösterimde tank turdan önce yaklaşık 270 s başlangıçta durdu (14:07:29 başlatma → 14:12:07 ilk hedef). Ortalama başlangıçta kaldı ve ikinci ayakta 11 m'ye ulaşıldı. Testte tank 15 s sonra kalktığı için ortalama ortada kaldı (~8 m).
- İkinci aday koşusu da 16:57'de, J3'ü sağlayamayacağı anlaşıldığı için veri alınmadan durduruldu. Sayılmaz.
- Değişiklik (`still2.sh`): Nav2 hazır olunca başlangıçta 270 s beklenir, sonra aynı tur. Taban ve aday yeniden koşulur. Eşikler değişmedi.

## Sapma 3 (regresyon verisi alınmadan önce, 2026-12-07 17:25)

- 17:08'deki taban koşusu, elle durdurulan önceki koşudan kalan 11 öksüz ROS süreciyle başladı (`base_v3_orphans`, sayılmaz). Zincirler artık her koşudan önce kalan ROS/Gazebo süreçlerini temizliyor.
- Regresyon, adayın kendisi yerine `integration/loc-color` dalında koşulur: `develop` + bu aday + EXP_COLOR_017 (dokulu dünya, renklendirici). Böylece iki değişiklik aynı seride sınanır. Bir düşüş olursa iki değişiklik ayrı ayrı yeniden koşulur.
- Liste aynı, yalnız `test_sim_colorized_points` ×1 eklendi. Eşikler aynı.
- J1/J2 aday ölçümü yine yalnız aday dalda (`IKA-wt-edges`). J1/J2 düşerse regresyon yalnız renk dalında koşar ve bu aday alınmaz.

## Sonuç (2026-12-07 17:41): **GEÇMEDİ** — aday alınmadı

Koşular `~/ika_r18_runs/loc001/{base,cand}` (`still2.sh`: 270 s bekleme, tam tur, 70 s duruş; ilk 10 s atıldı).

| | Taban (`develop` köprüsü) | Aday (5 s yumuşatma) | Eşik |
|---|---|---|---|
| GNSS hizalandı (J3) | evet | evet | evet |
| TF std x / y | 6.15 / 5.67 cm | 1.95 / **8.52** cm | ≤ 1.0 cm |
| TF uçtan uca x / y | 27.2 / 24.0 cm | 8.7 / **24.3** cm | ≤ 3 cm |
| yaw uçtan uca | 0.00° | 0.01° | ≤ 0.3° |
| `/localization/pose` | aynı | aynı (J2 düştü) | |
| Dört hedef | 4/4 | 4/4 | |

- **Titreme yeniden üretildi:** GNSS hizalandıktan sonra duran tankın yayımlanan konumu 24–27 cm geziniyor. Sahibin gördüğü kıpırdama bu.
- **Aday düştü (J1, J2).** Dizi incelendi (`series.py`): yayımlanan `map -> odom` 3–10 s ölçekte ±10–20 cm rastgele yürüyüş gibi kayıyor. 5 s zaman sabitli yumuşatma hızlı kısmı alıyor, yavaş kaymayı izliyor.
- Ön kayıt gereği regresyon bu adayla koşulmadı. Renk dalı regresyonu yalnız `IKA-wt-r12`'de başladı (`loc001/reg`, 17:40).
- Sonraki aday (EXP_LOC_002): dururken yayımlanan düzeltmeyi sabit tut. Büyük fark (≥ 0.5 m) birikirse yavaş uygula, hareket başlayınca sınırlı hızla ver.


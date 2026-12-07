# EXP_LOC_003: Dururken yalnız GNSS ofsetini tutmak (`lio_map_bridge`)

## Deney Başlığı

EXP_LOC_001 ve EXP_LOC_002'nin devamı. Sahibin 2026-12-07 gösterimindeki gözlemi: "şu an tank olduğu yerde kımıldıyor hareket etmeden".

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-07.
- Dayanak: "Bu problemlerin bugün çözülmesi lazım ... Benden onay bekleme, git ve düzelt"; "hiç durma, bitirene kadar çalış ... Benden onay bekleme, ben olmayacağım."
- Mod: `SIMULATION_ONLY`.
- Kontrat değişmez: aynı konu ve çerçeveler. Yalnız `lio_map_bridge` iç parametreleri eklendi.

## Bilinenler

- **Titremenin kaynağı GNSS ofseti** (EXP_LOC_001): GNSS hizalanmadan duruşta oynama 0.04 cm, hizalandıktan sonra 24–27 cm uçtan uca. Ofset süzgeci bir rastgele yürüyüştür.
- **EXP_LOC_002 bütün düzeltmeyi tuttu ve titremeyi tamamen sildi** (0.00 cm), ama regresyonda eğim 3/5 ile düştü.
  - 15° tepede yayımlanan konum iç değerden 0.5 m'ye kadar farklı kalabildi; harita kapısı tankı kilitledi (koşu 5).
  - GLIM düzeltmesi tutulmamalı.

## Değişiklik (`feature/loc-gnss-still-hold`, `develop` üzerine)

`GnssStillHold`: yalnız uygulanan GNSS ofseti (`gnss_offset`) değişir.

**Duruşta** (EKF 1 s duruyorsa):
- Uygulanan ofset yerinde kalır.
- Süzgecin ofseti ondan `gnss_still_hold_m` (0.5 m) fazla uzaklaşırsa (gerçek bir adım, örneğin yeniden açılan süzgeç) normal hızla (`gnss_max_rate_mps`, 0.2 m/s) 2 cm içine kadar yetişir.

**Harekette:** eskisi gibi normal hızla izler.

**Değişmeyenler:** GLIM düzeltmesi, ret/kayma kapıları ve hız sınırları `develop` ile aynı. Dururken yayımlanan düzeltme iç değerden yalnız GNSS ofsetinin tutulan farkı kadar ayrılır.

**Parametreler:** `gnss_still_hold` (varsayılan açık), `gnss_still_hold_m`, `still_speed_mps`, `still_yaw_rate_radps`, `still_after_s`. `gnss_still_hold: false` eski davranıştır.

**Birim testleri** (`test_lio_map_bridge.py`, 19/19):
- 60 s'lik rastgele yürüyüşte uygulanan ofset hiç oynamaz;
- 0.8 m'lik gerçek adım sıçramasız gelir;
- harekette normal hız;
- duruş için 1 s gerekir, yerinde dönüş hareket sayılır;
- devre dışı = eski davranış.

## Hipotez ve ölçütler (koşulardan önce sabit, 2026-12-07 20:04; sonra değişmez)

**Prosedür:**
- EXP_LOC_002 ile aynı: `~/ika_r18_runs/loc001/still2.sh` + `gate.py` (270 s bekleme, tam tur, 70 s duruş, ilk 10 s atılır).
- Taban yeniden koşulmaz (EXP_LOC_001 tabanı).

| # | Ölçüt | Eşik |
|---|---|---|
| J1 | Aday, TF `map -> base_link`, duruş penceresi | std x ve y ≤ 1.0 cm, uçtan uca ≤ 3 cm, yaw uçtan uca ≤ 0.3° |
| J2 | Aday, `/localization/pose` | J1 ile aynı |
| J3 | GNSS hizalandı ve dört hedef SUCCEEDED | evet |
| U | `rover_navigation` birim testleri | geçer |

**Regresyon** (J1–J3 geçerse):
- Dal: o anki `origin/develop` + bu aday (`integration/loc3`, `IKA-wt-int`). Renk değişikliği o ana kadar `develop`'a alındıysa içindedir.
- Liste ve eşikler EXP_LOC_001/002 ile aynı:
  - `test_sim_terrain_negative` ×5: 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz örneği 0.
  - `test_sim_terrain_slopes` ×5 ≥ 4/5.
  - `test_sim_terrain_mountain` ×5 ≥ 4/5.
  - `test_sim_survey_lidar` ×3 ≥ 2/3.
  - `test_sim_localization` ×3 3/3.
  - Birer kez, hepsi geçer: `test_sim_survey_localization`, `test_sim_mapping`, `test_sim_navigation`, `test_sim_terrain_rough`, `test_sim_terrain_slippery`, `test_sim_terrain_ditch`, `test_sim_smoke`, `test_sim_colorized_points`.

Hepsi geçerse `develop`'a alınır. Biri düşerse alınmaz.

## Ortam

- Zincir `~/ika_r18_runs/loc003/chain13.sh`, renk dalının tek başına regresyonundan (`chain12.sh`) sonra. Bir anda tek Gazebo.

## Sapma (regresyon verisi alınmadan önce, 2026-12-07 22:00)

- Ön kayıtlı listede `test_sim_terrain_ditch` ×1 "geçer" diye yazıldı. Ancak bu test `develop`'ta sürekli düşüyor:
  - geçmişte 30 koşunun 23'ü düştü;
  - `develop` koşularında (`nav011` `dev_ditch`) ve bu akşamki `develop` eşdeğeri seride (`color017/reg_alone`, 21:56) hep `a_lane_end` `status 6`, araç (7.76, 0.44) çevresinde takılıyor.
  - Liste EXP_LOC_001'den kopyalanırken bu gözden kaçtı.
- **Değişiklik:** hendek şeridi testi `develop` tabanıyla karşılaştırılır. Aynı noktada aynı şekilde düşerse gerileme sayılmaz; başka bir ayakta ya da başka bir sebeple düşerse gerileme sayılır.
- Diğer bütün eşikler aynı. Çukur için 5/5, en kısa mesafe çukurda ≥ 0.92 m, hendekte ≥ 0.81 m, düşme 0, iz örneği 0 değişmedi.
- Bilgi için: aynı `develop` eşdeğeri seride çukur 4/5 (koşu 4'te iz değdi, EXP_NAV_019). Bu eşik sahibin kuralı olduğu için gevşetilmez.

## Sonuç J1–J3 (2026-12-07 22:11): **GEÇTİ**

Koşu `~/ika_r18_runs/loc003/cand` (aday `1454e10`; duruş penceresi 332.7–384.7 s).

| | Taban (EXP_LOC_001) | Aday | Eşik |
|---|---|---|---|
| J1 TF std x / y | 6.15 / 5.67 cm | 0.05 / 0.05 cm | ≤ 1.0 cm |
| J1 uçtan uca x / y | 27.2 / 24.0 cm | 0.27 / 0.29 cm | ≤ 3 cm |
| J1 yaw uçtan uca | 0.00° | 0.00° | ≤ 0.3° |
| J2 `/localization/pose` | aynı | aynı | J1 ile aynı |
| J3 | GNSS hizalandı, 4/4 | GNSS hizalandı (643 fix, 10.5 m), 4/4 SUCCEEDED | evet |
| U | | 19/19 | geçer |

- Kalan 0.3 cm, GNSS olmadan da görülen GLIM düzeltmesinin kendi gürültüsü (EXP_LOC_001 sapma 2: 0.28 / 0.34 cm).
- Regresyon `integration/loc3` üzerinde başladı: `origin/develop` + bu aday, `~/ika_r18_runs/loc003/reg`.

## Sonuç (regresyon, 2026-12-08 00:12): **GEÇTİ** — `develop`'a alındı

`integration/loc3` (kod `1454e10` = `develop` `8fd3014` + bu aday), `~/ika_r18_runs/loc003/reg`, 22:12–00:12.

| Test | Sonuç | Eşik |
|---|---|---|
| çukur ×5 | 5/5; çukur 1.23 / 1.18 / 1.03 / 1.00 / 1.14 m, hendek 0.92 / 1.05 / 0.92 / 0.97 / 1.05 m; düşme 0, iz 0 | 5/5, ≥ 0.92 / ≥ 0.81 m, 0, 0 |
| eğim ×5 | 4/5 | ≥ 4/5 |
| dağ ×5 | 4/5 (koşu 3: zirve `status 6`, bilinen) | ≥ 4/5 |
| tarama ×3 | 3/3 | ≥ 2/3 |
| konum ×3 | 3/3 | 3/3 |
| tarama-konum, eşleme, gezinme, pürüz, kaygan, duman, renkli noktalar | geçti | geçer |
| hendek şeridi | `a_lane_end` `status 6`, (7.88, 0.00); `develop` `nav011b` `dev_ditch` (7.86, 0.00), aynı nokta ve şekil | sapma: `develop` ile aynıysa gerileme değil |

- **Eğim koşusu 2:** 15° tepede kilitlenme. GLIM düzeltmesi 0.56–0.62 m reddedildi, ardından "mapped obstacle in the turning sweep".
  - Kilitlenme GNSS hizalamasından (577 s) 24 s önce, 553 s'de başladı. Hizalamadan önce bu aday `develop` ile birebir aynıdır (ofset 0).
  - Bu düşüş adaydan gelmiyor; `develop`'un kendi durumu (EXP_LOC_002 ek notu).
- Dururken titreme giderildi: uçtan uca 27 cm → 0.3 cm.

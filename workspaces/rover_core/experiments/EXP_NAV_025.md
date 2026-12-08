# EXP_NAV_025: Negatif tehlike payı + harita kapısında dolgulu dönüş taraması (aday)

## Deney Başlığı

EXP_NAV_023'ün payı (çukur, hendek ve uçurum çevresinde 0.2 m ek ölümcül pay) yandan çukur mesafesini açtı: en düşük çukur 0.97 m, hendek 1.09 m. Ama `c_below_cliff` yalnız 1/5 başarılı oldu (`develop` 17/26).

**Kök sebep (EXP_NAV_022 kaydı, `develop`, çukur koşusu 3; `~/ika_r18_runs/nav024/ana/{parked.py,newcells.py}`):**
- Araç `d_in_pit`'ten sonra (2.95, −3.82)'de 50 s kımıldamadan durdu. Bu sürede yerinde döndü: yaw −151° → −104° → −35° → −84° → −44°.
- −44°'de burun çukura dönük kaldı. Gövde ile en yakın ölümcül hücre kenarı arası 0.53 m'den 0.08 m'ye indi. Harita büyümedi, araç döndü.
- 0.08 m, Nav2'nin `footprint_padding` değerinden (0.1 m) küçük. Nav2 duran aracı çarpışmada sayıyor: `spin` "Collision Ahead" ile çıkıyor, `backup` hemen düşüyor.
- `rover_vehicle` harita kapısı dönüş taramasını dolgusuz gövdeyle denetliyor. Bu yüzden Nav2'nin dolgusuna kadar dönmeye izin veriyor.
- Başarılı koşularda (1 ve 2) en yakın mesafe 0.31 m ve 0.49 m.

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-08.
- Dayanak: sahibin çukur payı kararı (~07:30) ve "tamam durmadan devam et, benden haber bekleme" (07:46).
- Mod: `SIMULATION_ONLY`.
- Kontrat değişmez.
- Güvenlik zinciri sıkılaşır: kapı dönüşü daha erken keser. Hiçbir denetim gevşemez.

## Değişiklik (`feature/nav-margin-turn-padding`)

1. EXP_NAV_023 adayı `fe560bf`: `negative_hazard_margin_m: 0.2`, ölümcül.
2. `feature/vehicle-turn-padding` (`develop` üzerine, buraya cherry-pick):
   - `config/simulation/vehicle_model.yaml` `map_gate.turn_check_padding_m: 0.1` (= Nav2 `footprint_padding`).
   - Dönüş taraması Nav2 `padFootprint` gibi dolgulu izle yapılır. İleri ve geri denetimler değişmez.
   - Birim testleri `rover_vehicle` 39/39.
     - Yeni: gövde çemberinin dışında ama dolgulu çemberin içindeki hücre dönüşü keser.
     - İki eski test yeni davranışa göre güncellendi: gövdenin 0.15 m arkasındaki engel artık dönüşü de keser; bir dönüş testi hücresi dolgulu izin dışına taşındı.
     - Dolgu ~0 iken bu üç test düşüyor; testler dolguyu denetliyor.

**Beklenen yan etki:** gövdenin ~0.1 m yakınında engel varken yerinde dönüş daha erken kesilir. Bu, dar geçişleri, dağ ceplerini ve kutu ya da sütun yanındaki taramayı etkileyebilir. Bunları liste ölçer.

## Hipotez ve ölçütler (koşulardan önce sabit, 2026-12-08 08:26; sonra değişmez)

**Hipotez:** çukur payı EXP_NAV_023 düzeyinde kalır ve `c_below_cliff` `develop` düzeyine ya da üstüne çıkar.

**Liste ve eşikler EXP_NAV_023/024 ile aynı:**
- `test_sim_terrain_negative` ×5: 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz örneği 0; `c_below_cliff` en az 2/5 başarılı.
- `test_sim_terrain_slopes` ×5 ≥ 4/5.
- `test_sim_terrain_mountain` ×5 ≥ 4/5.
- `test_sim_survey_lidar` ×3 ≥ 2/3.
- `test_sim_localization` ×3 3/3.
- Birer kez, hepsi geçer: `test_sim_survey_localization`, `test_sim_mapping`, `test_sim_navigation`, `test_sim_terrain_rough`, `test_sim_terrain_slippery`, `test_sim_smoke`, `test_sim_colorized_points`.
- `test_sim_terrain_ditch` ×1: EXP_LOC_003 sapma kuralı. `a_lane_end` `status 6` (7.8, 0–0.45) çevresinde düşerse gerileme değildir.

**Ek bilgi (eşik değil):** başarısız `c_below_cliff` koşularında günlükteki "Collision Ahead" ve "turning sweep" iletileri sayılır.

**Erken durdurma:** çukur ×5'te bir eşik düşerse kalan liste durdurulur.

Hepsi geçerse iki değişiklik birlikte `develop`'a alınır. Biri düşerse alınmaz.

## Ortam

- Zincir `~/ika_r18_runs/nav025/chain23.sh`, `IKA-wt-pits`. EXP_NAV_024 zinciri (`chain22`) bittikten ya da durduktan sonra başlar. Bir anda tek Gazebo.

## Not (2026-12-08 10:13, çukur koşusu 1 sürerken; sonuç görülmeden)

EXP_NAV_024 10:13'te `develop`'a alındı: pay + 1.0 m bırakma yarıçapı. Bu aday bırakma yarıçapı olmadan (pay her yerde) ve dolgulu dönüş taramasıyla koşuyor.
- **Geçerse:** `develop`'ta `negative_hazard_margin_release_m: 0` yapılır ve dolgu eklenir. Böylece koşulan yapılandırmanın aynısı alınır.
- **Düşerse:** EXP_NAV_024 `develop`'ta kalır.
- Ölçütler değişmez.

## Sonuç (2026-12-08 12:28): **GEÇTİ**, `develop`'a alındı

`~/ika_r18_runs/nav025/reg` (aday `c346dba`), 10:13–12:28.

**Çukur ×5:** 5/5; düşme 0, iz örneği 0.

| Koşu | Çukur | Hendek | `c_below_cliff` | "Collision Ahead" / "turning sweep" |
|---|---|---|---|---|
| 1 | 1.02 m | 1.16 m | status 4 (322 s) | 0 / 3 |
| 2 | 1.05 m | 1.20 m | status 4 (305 s) | 1 / 4 |
| 3 | 1.11 m | 1.19 m | status 4 (324 s) | 0 / 5 |
| 4 | 1.11 m | 1.19 m | status 4 (310 s) | 0 / 1 |
| 5 | 1.05 m | 1.14 m | status 4 (350 s) | 3 / 12 |

- **`c_below_cliff` 5/5.** Karşılaştırma: `develop` tabanı 17/26, EXP_NAV_023 1/5, EXP_NAV_024 2/5.
- En düşük çukur 1.02 m, hendek 1.14 m (eşikler 0.92 / 0.81).
- `d_in_pit` 125–131 s sürdü (`develop` 99–128 s): kapı dönüşü erken kesiyor, araç vazgeçmeden önce biraz daha deniyor. Beklendiği gibi `status 6`.

**Diğer testler:**
- Eğim 5/5. 30° etek hedefi 5/5 `status 4`; 30° tepe beklendiği gibi gerekçeli vazgeçiş, yaklaşma 3.70–3.92 m.
- Dağ 5/5. `a_summit` hedefe 0.05–0.29 m.
- Tarama 3/3, konum 3/3.
- Tekliler geçti: `survey_localization`, `mapping`, `navigation`, `rough`, `slippery`, `smoke`, `colorized_points`.
- Hendek: `a_lane_end` `status 6`, (7.99, 0.00); `develop` ile aynı yer ve biçim, sapma kuralına göre gerileme değil.

**Karar:** ön kayda ve 10:13 notuna göre `develop`'a alınır:
- `turn_check_padding_m: 0.1`;
- `negative_hazard_margin_release_m: 0` (pay her yerde, koşulan yapılandırma).

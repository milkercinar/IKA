# EXP_RELEASE_010 — `sim-v0.6` üçüncü aday kontrol listesi (kod `3c9e59c`)

## Deney Başlığı

**Geçmiş:**
- EXP_RELEASE_008 `slopes` 7/10 ile düştü.
- EXP_RELEASE_009 yalnız batarya G1 16/18 ile düştü; geri kalan her ölçüt geçti.
- Batarya düşüşünün kök nedeni: plato erişim rampasının kenar bandı, 1.2 m'lik ortayı dar geçit kuralıyla kapatıyordu.
- EXP_NAV_071/072 ile düzeltildi ve `develop`'a alındı (`3c9e59c`): kenar bandı geçit sınırı sayılmıyor, 2026-12-10 kararındaki gibi.

**EXP_RELEASE_009'dan sonra `develop`'a giren kod:** yalnız `rover_navigation` dar geçit kenar bandı kuralı. Değişen dosyalar `terrain_hazards.py`, `map_projection.py`, `map_projection.yaml`, `test_terrain_hazards.py`.

**Kim ve hangi dayanakla:**
- İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- **Terfi:** EXP_RELEASE_009 ekindeki sahip kararı geçerli (2026-12-17 06:45 ve 06:46): "sürüm başarılıysa maini ilerletebilirsin, benden izin bekleme"; "bir ölçüt bile düşerse, düzelene kadar devam et, düzelince de alabilirsin".
  - Liste bütün ölçütleri geçerse Oğuzhan Elmas `main`'i bu kayıt commit'ine (ya da sonuç commit'ine) hızlı ileri alır ve `sim-v0.6` etiketini koyar.
  - Bir ölçüt düşerse terfi yok; düzeltilip yeni listeyle tekrarlanır.
- Mod `SIMULATION_ONLY`. Taranmış ya da belirti görülmemiş zemin hiçbir yerde "güvenli / temiz / mayınsız" diye adlandırılmaz.

## Ön kayıt (koşudan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

- **Aday:** bu kayıt commit'i. Kodu `3c9e59c` ile aynı; ondan sonra `develop`'a yalnız belge girdi. Betik commit karmasını `~/ika_r18_runs/v08/run.log`'a yazar.
- Ölçütler, sıra ve eşikler EXP_RELEASE_009 ile aynı:

**Sürüm ölçütleri:**
1. ×10 parkurlar, her biri **≥ 9/10 `PASSED`**:
   - `test_sim_terrain_slopes`, `test_sim_terrain_mountain`, `test_sim_terrain_negative`;
   - `test_sim_terrain_rough`, `test_sim_terrain_slippery`, `test_sim_terrain_plain`;
   - `test_sim_mapping`, `test_sim_survey_lidar`.
2. `test_sim_survey`, toplam 3 koşu (biri tam kabulde): **3/3**.
3. Tam kabul ×1, 20 satırın her biri `PASSED`; ayrıca `test_sim_ground_station_backend` `PASSED`.
4. **Altyapı kuralı:** test adımına gelmeden açılışta düşen koşu en fazla 2 kez yeniden koşulur; sebebi kayda yazılır.
5. **Batarya görevi ×3 (E) ve rampa sondası (R):**
   - G1 ≥ 17/18;
   - G2 9/9;
   - G3: çukur ≥ 0.92 m, hendek ≥ 0.81 m, `max_drop_1s` < 0.3 m;
   - L1: medyan ≤ 0.20 m, p95 ≤ 0.45 m;
   - R: 12/12 ve eve dönüş.
6. **B ölçütleri:**
   - `test_sim_terrain_ditch` ×3, zarf kuralıyla ≥ 2/3 (`nat010/tools/ditch_envelope.sh`);
   - `test_sim_terrain_hazard_approach` ×5 ≥ 4/5;
   - `test_sim_ramp_over` ×2 2/2.

**Bilgi (eşik değil):**
- `grass` ×1, `nav_escape` ×2;
- doğal araziler ×1 (`hills`, `mountain`, `rocky`, `gullies`);
- taramada "collision ahead" sayısı.

**Sıra:** EXP_RELEASE_009 ile aynı (aşama 1 parkurlar ×10 → 2 tam kabul → 3 çukur/LiDAR kaybı/tarama/ot/hendek/yaklaşma/rampa üstü/kaçış → 4 GS → 5 batarya + rampa → 6 doğal).

**Ortam:**
- Ubuntu 22.04.5, yerli Humble, `IKA_SIM_NATIVE=1`, `ROS_LOCALHOST_ONLY=1`, `IGN_IP=GZ_IP=127.0.0.1` (bütün aşamalar).
- `~/ika_r18_runs/v08/run.sh <bu commit>`: `v07/run.sh` ile aynı, yalnız dizin ve satır öneki değişti. Ağaç `IKA-wt-lock`, tam derleme.
- Bitiş yalnız betiğin kendi satırlarıyla ya da süreç kimliğiyle beklenir.

## Sonuç

### Karar (5. aşama 2026-12-18 12:24'te bitti; 6. aşama, yalnız bilgi, sürüyor)

**Liste geçmedi, terfi yok.** Düşen ölçüt: 5 (batarya G1 16/18 < 17/18; rampa sondası R 11/12, eve dönüş düştü). Sahibin kararına göre düzeltilip yeni listeyle tekrarlanacak.

| Ölçüt | Sonuç | Eşik | |
|---|---|---|---|
| 1 ×10 parkurlar | `slopes` 9/10; `mountain`, `rough`, `slippery`, `plain`, `mapping`, `negative`, `survey_lidar` 10/10 | her biri ≥ 9/10 | geçti |
| 2 `test_sim_survey` | 3/3 ("collision ahead" 26 / 9 / tam kabulde normal) | 3/3 | geçti |
| 3 tam kabul | 20/20; GS backend `PASSED` | hepsi | geçti |
| 5 batarya E ×3 | G1 **16/18**, G2 9/9, G3 geçti, L1 geçti | G1 ≥ 17/18 | **düştü** |
| 5 rampa R | **11/12**, P6 (plato ortası) ve eve dönüş düştü | 12/12 + ev | **düştü** |
| 6 B | hendek zarfla 3/3 (7.34 / 7.79 / 7.31); yaklaşma 5/5; `ramp_over` 2/2 | ≥ 2/3; ≥ 4/5; 2/2 | geçti |
| Bilgi | kaçış 2/2; `grass` 0/1 | — | — |

- **`slopes` koşu 10:** EXP_RELEASE_009 koşu 5 ile aynı tür. 25° platformun doğu rampa dibinde arkada ölümcül hücre, EscapeBackUp 5 red; `e_30` 8.1 m kala bitti.
- **Batarya c1:** B5'te araç plato erişim rampasının üst kısmında kaldı (dünya −18.96, −3.80, z 1.26). Ardından B6, B7 ve eve dönüş aynı yerden düştü.
  - Günlük: RPP "collision ahead" ve "Controller patience exceeded" döngüsü; araç kapısı "turn zeroed (mapped obstacle in the turning sweep at (−6.8…−5.8, −0.8))".
  - Bu, `diagbat` d2'de görülen ikinci tür: kenar bandı (rampa yüzeyinin kenardan ~0.6–1.0 m içeriye kadar "engel" sayılması) rampanın ortasında ~1.2 m bırakıyor; dolgulu gövde (0.97 m) biraz yana kayınca banda değiyor.
  - EXP_NAV_071 kapanmayı çözdü, bu türü çözmez (orada da öyle yazılmıştı).
- **Rampa sondası:** P6 (plato ortası) 9.5 m kala ve eve dönüş 3.5 m kala "No drivable route" ile düştü.
- c2 ve c3: 5 tamamlandı + ev.

**Sonraki adım:** kenar bandının kendisi. Bu, `/mapping/traversability`'deki ölümcül hücreleri azaltır; güvenlik zinciri değişikliği olduğu için ADR ile yapılacak. Ardından ön kayıtlı deney ve EXP_RELEASE_011.

### 6. aşama (bilgi; 2026-12-18 12:46 bitti)

Doğal araziler ×1: `hills` ve `mountain` `PASSED`; `rocky` ve `gullies` `FAILED`. Karar değişmez.

# EXP_RELEASE_013 — `sim-v0.7` aday kontrol listesi (kod `280f7fd`)

## Deney Başlığı

**Geçmiş:**
- `sim-v0.6` EXP_RELEASE_012 ile çıktı (2026-12-21, kod `f1c0a7e`). Açık risklerden biri, `slopes` d) hedefinde 30° ile 35° platformları arasındaki koridorda sıkışmaydı (koşu 1).
- EXP_NAV_080 (aday `3098882`) bu riske karşı tek bir kural ekledi ve bütün ölçütlerini geçti. Kural şudur: geri kaçış, aracı en yakın engele (yarıçap 1.5 m) ileri kaçıştan en az 0.05 m daha fazla yaklaştıracaksa ve ileri yol serbestse, kaçış geri yerine ileri yapılır (DECISIONS "İleri Kaçış" üçüncü eki, 2026-12-22).
- `develop`'a alındı: merge `280f7fd`, sonuç kaydı `8c8d716`.

**EXP_RELEASE_012'den sonra `develop`'a giren kod:** yalnız bu değişiklik. Değişen dosyalar `rover_navigation`: `escape_check.hpp`, `escape_back_up.cpp`, `test_escape_check.cpp`. Gerisi belge ve kayıttır.

**Kim ve hangi dayanakla:**
- İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- **Terfi:** EXP_RELEASE_009 ekindeki sahip kararı geçerli (2026-12-17 06:45 ve 06:46): "sürüm başarılıysa maini ilerletebilirsin, benden izin bekleme"; "bir ölçüt bile düşerse, düzelene kadar devam et, düzelince de alabilirsin".
  - Liste bütün ölçütleri geçerse Oğuzhan Elmas `main`'i sonuç commit'ine hızlı ileri alır ve `sim-v0.7` etiketini koyar.
  - Bir ölçüt düşerse terfi yok. 2026-12-28 sunumunda `sim-v0.6` kullanılır (sahip kararı 2026-12-22, kod donması 12-24 akşamı).
- Mod `SIMULATION_ONLY`. Taranmış ya da belirti görülmemiş zemin hiçbir yerde "güvenli / temiz / mayınsız" diye adlandırılmaz.

## Ön kayıt (koşudan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

- **Aday:** bu kayıt commit'i. Kodu `280f7fd` ile aynıdır; ondan sonra `develop`'a yalnız belge girdi. Betik commit karmasını `~/ika_r18_runs/v11/run.log`'a yazar.
- Ölçütler, sıra ve eşikler EXP_RELEASE_009–012 ile aynıdır:

**Sürüm ölçütleri:**
1. ×10 parkurlar, her biri **≥ 9/10 `PASSED`**:
   - `test_sim_terrain_slopes`, `test_sim_terrain_mountain`, `test_sim_terrain_negative`;
   - `test_sim_terrain_rough`, `test_sim_terrain_slippery`, `test_sim_terrain_plain`;
   - `test_sim_mapping`, `test_sim_survey_lidar`.
2. `test_sim_survey`, toplam 3 koşu (biri tam kabulde): **3/3**.
3. Tam kabul ×1, 20 satırın her biri `PASSED`. Ayrıca `test_sim_ground_station_backend` `PASSED`.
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
- taramada "collision ahead" sayısı;
- günlüklerde "forwards instead" (yeni kural) sayısı.

**Sıra:** EXP_RELEASE_009 ile aynı:
1. parkurlar ×10;
2. tam kabul;
3. çukur, LiDAR kaybı, tarama, ot, hendek, yaklaşma, rampa üstü ve kaçış;
4. GS;
5. batarya ve rampa;
6. doğal araziler.

**Ortam:**
- Ubuntu 22.04.5, yerli Humble, `IKA_SIM_NATIVE=1`, `ROS_LOCALHOST_ONLY=1`, `IGN_IP=GZ_IP=127.0.0.1` (bütün aşamalar).
- `~/ika_r18_runs/v11/run.sh <bu commit>`: `v10/run.sh` ile aynıdır; yalnız dizin ve satır öneki değişti. Ağaç `IKA-wt-lock`, tam derleme.
- Bitiş yalnız betiğin kendi satırlarıyla ya da süreç kimliğiyle beklenir.

## Sonuç

**Düştü — iki ölçüt: `slopes` 8/10 ve R 7/12.** Aday `fce815f` (kod `280f7fd`), `~/ika_r18_runs/v11`, 2026-12-22 19:41 – 2026-12-23 05:02. Altyapı yeniden koşusu gerekmedi. **Terfi yok: `main` ve `sim-v0.6` yerinde kalır; 28 Aralık sunumu `sim-v0.6` ile yapılır.**

1. **×10 parkurlar** (19:41–23:10):
   - 10/10: `mapping`, `mountain`, `plain`, `rough`, `slippery`; aşama 3'te `negative` ve `survey_lidar`.
   - **`slopes` 8/10:**
     - Koşu 4: e) 30° kuzeydoğu köşesinde 5.14 m'de kaldı; sınır 4.5 m. Bu, EXP_RELEASE_012'de de açık risk olarak duran türdür.
     - Koşu 8: b) dönüşü 15° tepesinde kaldı. Yerinde dönüşü "mapped obstacle in the turning sweep" kesti. Tek geri kaçıştan sonra araç ilerleyemedi ve "not repeated" kuralıyla bütün sonraki hedefler düştü. Bu tür 12-10'dan beri yaklaşık 300 eğim koşusunda görülmemişti.
2. **`test_sim_survey`** 3/3 (aşama 2'de 1, aşama 3'te 2). "collision ahead" 18 / 12 / 12.
3. **Tam kabul** (23:10–00:11): 20/20 `PASSED`. `test_sim_ground_station_backend` `PASSED` (03:32).
4. **Batarya ×3 + rampa:**
   - Batarya: G1 18/18, G2 9/9, G3 ve L1 geçti. L1 medyan 0.09 / 0.12 / 0.11 m, p95 0.21 / 0.27 / 0.24 m.
   - **R 7/12, eve dönüş tamam:**
     - P4 (ağaç arkası B2'den plato ortasına) rampanın alt kısmında, harita (−8.81, −0.22)'de durdu. Rampa yüzeyinde görünen bir harita engeli önce dönüşü kesti, (−9.2, −0.8); ardından RPP sürekli "collision ahead" verdi.
     - Tek geri kaçıştan sonra araç yerinden kıpırdamadı ve kaçış "not repeated" kuralıyla tekrarlanmadı.
     - Aynı noktadan G5, P5, G6 ve P6 da düştü. Aynı noktadan eve dönüş (doğuya, rampadan yukarı) 40 s içinde geçti.
5. **B** (aşama 3): `ditch` zarfı 3/3 (x−137 = 8.02 / 7.65 / 7.62, |y−44| = 0.00), `hazard_approach` 5/5, `ramp_over` 2/2.

**Bilgi (eşik değil):**
- `grass` 1/1, `nav_escape` 2/2.
- Doğal araziler 1/4 (`mountain` geçti).
- Yeni kural ("forwards instead") iki kez tetiklendi: batarya c3'te (geri gitmek 0.00 m açıklık, ileri 0.27 m; koşu geçti) ve `natural hills`'te.
- Bu listedeki üç düşüşün hiçbirinde yeni kural tetiklenmedi. Tetiklenmediğinde aday kod `sim-v0.6` ile aynı davranır. Yani düşüşler yeni kuralın yan etkisi değil; mevcut koddaki seyrek sıkışma türleri.

**Sonraki iş (sunumdan sonra):**
- Harita engeli yerinde dönüşü ve ileri yolu kestikten sonra tek kaçış ve "not repeated" ile kalıcı sıkışma (15° tepesi, rampa altı).
- `slopes` e) kuzeydoğu köşesi.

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

(Koşu bitince yazılır.)

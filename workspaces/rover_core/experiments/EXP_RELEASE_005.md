# EXP_RELEASE_005 — `sim-v0.4` kontrol listesi: sağlamlık ×10, tam kabul ×1

## Deney Başlığı

[SIM_V0_4_RELEASE_CHECKLIST.md](../../../docs/11_testing/SIM_V0_4_RELEASE_CHECKLIST.md).

- Oğuzhan (2026-12-03): "tamam sen devam et ve durma". Sürüm kapsamı ve terfi onayı Oğuzhan'da (R18.7); liste geçince onay istenir.
- Aday: `develop` `627be7e`.

## Ön kayıt (2026-12-03 15:20, koşudan önce sabit; sonra değişmez)

Eşikler test dosyalarında. Sürüm ölçütleri:

1. ×10 parkurlar, her biri **≥ 9/10 `PASSED`**:
   - `test_sim_terrain_slopes`, `test_sim_terrain_mountain`, `test_sim_terrain_negative`;
   - `test_sim_terrain_rough`, `test_sim_terrain_slippery`, `test_sim_terrain_plain`;
   - `test_sim_mapping`, `test_sim_survey_lidar`.
2. `test_sim_survey` toplam 3 koşu (biri tam kabulde), **3/3**.
3. Tam kabul ×1, her satır `PASSED`:
   - `smoke` (9), `survey` (7), `gateway` (3);
   - `test_sim_gateway_reconnect` (broker kesinti düzeneği: istek dosyası → broker kapanır, 20 s, yeniden açılır, kalıcı mesaj yok);
   - `test_sim_ground_station_backend` (`GS_BACKEND_SITE` = backend `.venv` site-packages).
4. Altyapı kuralı: test adımına gelmeden açılışta düşen koşu ("failed to create domain", sim açılmadı; günlükten gösterilir) en fazla 2 kez yeniden koşulur. Yeniden koşu ve sebebi kayda yazılır. ×10 parkurlarda yeniden koşu yok; düşen sayılır.
5. Bilgi (eşik değil): `test_sim_terrain_grass` ×1.

Sıra (tek Gazebo; koşu sırasında derleme/eşitleme yok):

1. eğim, dağ, pürüz, kaygan, düzlük, eşleme ×10;
2. tam kabul ×1 (smoke, survey, gateway, reconnect);
3. çukur ×10, LiDAR kaybı ×10, tarama ×2;
4. GS backend ×1, ot ×1.

## Ortam

- Experiment ID: EXP_RELEASE_005
- Tarih: 2026-12-03 –
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Makine: Ubuntu 22.04.5, yerli ROS 2 Humble, Gazebo Fortress, GLIM 1.2.2, Nav2 (ADR 2026-12-02); `IKA_SIM_NATIVE=1`, `scripts/native_env.sh oguzhan`.
- Broker: `eclipse-mosquitto:2.0.18`, kimlik doğrulamasız, 127.0.0.1:1883 (koşu başına atılır).
- Fiziksel donanım: yok.

## Sonuçlar

### Deneme 1 (2026-12-03 15:02–16:13, aday `627be7e`) — BAŞARISIZ, seri durduruldu

- `test_sim_terrain_slopes` ×10: **8/10** (ölçüt ≥ 9). Seri bu adayla geçemeyeceği için aşama 1'in kalanı koşulmadan durduruldu.
- Koşu 7, (e): araç 25° platformdan doğu rampasıyla inerken (yunuslama 20.7°, yalpa 13.9°) RPP "collision ahead" verdi. Geri gitme de "Collision Ahead" ile durdu. Nav2 38 s'de vazgeçti; araç (26.18, 4.57), hedefe 7.99 m. Sonraki (d) adımı bu konumdan başladığı için o da bozuldu.
- Koşu 8, (e): `ABORTED`, tırmanma yok, araç (19.21, 12.28), hedefe **4.03 m** (sınır 4.0).
- (e)'nin on koşudaki bitiş mesafeleri: 3.91, 3.75, 3.79, 3.85, 3.90, 3.96, (7.99), 4.03, 3.99, 3.79 m.
  - Kuzey/güney tarafı 3.75–3.90 m.
  - Doğu/batı tarafı 3.91–4.03 m: rampa ucu platform ortasından 3.23 m, araç gövdesi uzunlamasına ~0.7 m daha.
  - EXP_NAV_002'nin 4.0 m sınırı ön kayıtta 3.2–3.7 m hesabıyla konmuştu; doğu/batıdaki gövde payı hesaba katılmamıştı. Sınır değişikliği Oğuzhan onayı ister.
- Diğer (a)–(d) adımları koşu 7 dışında hepsinde geçti; 25° tırmanış 10/10.

### Deneme 2 ön kaydı (2026-12-03 18:45, koşudan önce sabit)

- Aday: `develop` `5b6217f`. Yalnız kayıt commit'leri eklenebilir.
- Deneme 1'den farklar:
  - EXP_TERRAIN_006: tutmayan tarama haritaya yazılmaz (`anchor_write_max_m` 0.1);
  - (e) sınırı 4.5 m (Oğuzhan onayı, EXP_NAV_002 eki).
- Ölçütler, sıra ve altyapı kuralı yukarıdaki ön kayıtla aynı; değişmez.
- Bu serinin `test_sim_terrain_slopes` ve `test_sim_terrain_mountain` ×10 koşuları ile bütün ×10 günlükleri EXP_TERRAIN_006'nın da sayılan serisidir (ölçüt 3: koşu başına atlanan tarama ≤ 40).
- Koşulardan önce makinede ROS/Gazebo süreci kalmaz (yerli koşucu temizliği).

### Deneme 2 (2026-12-03 18:35–21:32, aday `5b6217f`) — BAŞARISIZ, seri durduruldu

Aşama 1'in ilk üç parkuru koşuldu (30 koşu); her biri ölçütün tam sınırında kaldı:

| Parkur | Sonuç | Düşen koşu ve sebep |
|---|---|---|
| `test_sim_terrain_slopes` ×10 | **9/10** | Koşu 4: (e) 25° platformdan doğu rampasıyla inerken takıldı (26.59, 4.90). Sebep: rampa tepesinde ve kenarında tek tük 27–29° okunan hücreler → güvenlik kapısı dönüşü kesti. EXP_TERRAIN_007 açıldı. |
| `test_sim_terrain_mountain` ×10 | **9/10** | Koşu 4: aynı mekanizma (tek tük dik hücre, 138 "collision ahead"). |
| `test_sim_terrain_rough` ×10 | **9/10** | Koşu 8: sürüş ölçütleri geçti; kapanışta `component_container` −11 (SIGSEGV). Kök sebep çözüldü (çekirdek günlüğü + `rclcpp` hata ayıklama sembolleri). EXP_SHUTDOWN_001 açıldı. |

- EXP_TERRAIN_006 ölçüt 3 (koşu başına atlanan tarama ≤ 40): eğimde en çok 1, dağ ve pürüzde 0.
- Seri burada durduruldu. Üç parkur sınırdaydı ve iki kök sebep için düzeltme hazırdı; yeni bir adayla baştan koşmak daha anlamlı.
- Sonraki aday: EXP_TERRAIN_007 + EXP_SHUTDOWN_001 (ve gece işleri) birlikte. `sim-v0.4` yükseltmesi Oğuzhan'ın onayını bekler.

### Deneme 3 ön kaydı (2026-12-04 17:45, koşudan önce sabit)

- Oğuzhan (2026-12-04 ~16:10): "3b lidara kadar bütün testleri vs. yap bitir düzelt ... beni bekleme devam et".
- Aday: `develop` `c37bf8c`. Deneme 2'den bu yana girenler: dik alan köşeleri (EXP_TERRAIN_010), kapanış düzeltmesi (EXP_SHUTDOWN_001), ot için tek aşılabilir yükseklik ayarı (EXP_VEG_002), gölge hafızası (EXP_NAV_005).
- Ölçütler, aşamalar ve altyapı kuralı yukarıdaki ön kayıtla **aynı** (ölçüt 1–5). Betik `~/ika_r18_runs/v04c/run.sh` (deneme 2'nin `v04b/run.sh` kopyası).
- Ağaç tam derlenir (`colcon build --symlink-install`, bütün paketler).
- Bu deneme yalnız sınamadır. `sim-v0.4` yükseltmesi (main + etiket) liste geçse bile Oğuzhan'ın onayını bekler.

### Deneme 3 (2026-12-04 18:08 – 12-05 01:58, aday `c37bf8c`, yerli Humble) — BAŞARISIZ (ölçüt 1, 2, 3)

| Test | Sonuç | Ölçüt |
|---|---|---|
| `test_sim_terrain_slopes` ×10 | 9/10 | geçti |
| `test_sim_terrain_mountain` ×10 | 10/10 | geçti |
| `test_sim_terrain_rough` ×10 | 10/10 | geçti |
| `test_sim_terrain_slippery` ×10 | 10/10 | geçti |
| `test_sim_terrain_plain` ×10 | 10/10 | geçti |
| `test_sim_mapping` ×10 | 10/10 | geçti |
| `test_sim_terrain_negative` ×10 | 10/10 | geçti |
| `test_sim_survey_lidar` ×10 (+1 tam kabulde) | **0/10 (0/11)** | **düştü** |
| `test_sim_survey` 3 koşu | **2/3** | **düştü** |
| Tam kabul ×1 (smoke, gateway, reconnect, diğerleri) | survey ve survey_lidar dışında hepsi geçti | **düştü** (2 satır) |
| `test_sim_ground_station_backend` | geçti | geçti |
| `test_sim_terrain_grass` ×1 (bilgi) | geçti | — |

Yeniden koşu yapılmadı.

**Eğim koşu 7:** EXP_NAV_002 e hedefi, 49 s'de hedefe 7.42 m'de iptal (ölçüt ≤ 4.5 m).

- Araç 25° şeridin doğu iniş rampasının ayağında kaldı: (27.04, 5.63), yunuslama ~20°, şeridin kuzey kenarına (y 6.5) 0.9 m.
- Kuzeye dönmesi gerekiyordu. Harita kapısı dönmeyi sıfırladı: şeridin yan yüzü dönme süpürmesinin içindeydi.
- RPP "collision ahead" verdi. Kurtarmalar (dönme, geri gitme) "Collision Ahead" ile düştü.
- Diğer 9 koşu 3.70–4.00 m'de, 94–185 s'de bitti.
- EXP_TERRAIN_007 ve EXP_TERRAIN_010 mekanizmalarından farklı.

**LiDAR kaybı 0/11:** kod gerilemesi değil, zaman tabanı farkı (ayrıntı EXP_SURVEY_006 deneme 3).

- Test kaybı 40 s duvar saniyesiyle tanımlıyor. Kapsayıcıda bu ≈ 14 s sim idi; yerli platformda 36 s sim oldu.
- Bu sürede GLIM yalnız IMU ile kaydı. Köprü, dönüşte gelen 317–3134 m'lik düzeltmeleri reddetti.
- Sonuç: konum hiç güncellenmedi, tarama `partial` bitti. Sistem güvenli tarafta kaldı.
- Testin kendi açıklaması "~14 s sim" diyor. Yerli platformun kabul serisi (EXP_PLATFORM_001) bu testi içermiyordu.

**Tarama 1/3 düştü** (tam kabuldeki koşu, aşama 3'teki 2 koşu geçti).

- Sütun ve küçük kutu engelli taramalar `partial` bitti: "hole_not_reached" 14 / 21, kutu çevresinde 4 m² "route-unreachable".
- Günlük: araç (4.78, −5.92)'de engelin dibinde kaldı.
  - Her hedefte RPP "collision ahead" verdi, ardından "Controller patience exceeded".
  - Kurtarmalar düştü; hedefler 7–10 s içinde `failed`.
- Bu, **EXP_NAV_003 "afallama"** mekanizması. Eğim koşu 7'deki kilitlenme de aynı.
  - Şişirilmiş iz engele değince Nav2 kurtarmaları bulunduğu pozu denetliyor.
  - Harita kapısı da dönme süpürmesini kesiyor.
- Gölge hafızası şüphesi günlükte desteklenmiyor (gölgeyle ilgili satır yok).
- İki düşüşün çözümü EXP_NAV_003'ün önerdiği iş: kilitlenince geldiği yoldan, yalnız sürülmüş hücrelerden geri çekilen kurtarma. Oğuzhan'ın kararını bekliyor.

**Çukur parkuru 10/10 geçti.** Ama en yakın `base_link` mesafesi çukura 1.00–1.17 m, hendeğe **0.85**–1.10 m. Bu, EXP_NAV_006 ölçüt sorusuyla ilgili: `develop` hendeğe 1.0 m'nin altına inebiliyor.

Karar: `sim-v0.4` yükseltilmez. Sıradaki adımlar:

1. EXP_SURVEY_006 deneme 3 (testin sim zamanına alınması, `feature/survey-lidar-sim-time`).
2. Afallama kurtarması (EXP_NAV_003'ün önerdiği "geldiği yoldan geri çekil" davranışı): tarama 1/3 ve eğim koşu 7'nin ortak nedeni; Oğuzhan'ın kararıyla.

Sonra deneme 4.

Kayıtlar: `~/ika_r18_runs/v04c/{s1,s2,s3,s4}`, `run.log`, `slopes7_analysis.md`.

### Deneme 4 ön kaydı (2026-12-06 00:25, koşudan önce sabit)

- Oğuzhan (2026-12-05 ~22:35): "sabah saat 10a kadar durmadan çalış. benden onay bekleme".
- Aday: `develop` HEAD, bu kayıt commit'i (betik commit karmasını `v04d/run.log`'a yazar). Yalnız kayıt commit'leri eklenebilir.
- Deneme 3'ten bu yana gezinme/test tarafında giren: LiDAR kaybı pencereleri sim zamanında (EXP_SURVEY_006 deneme 3, `50dc86b`). Diğer girenler renklendirme (yalnız `/sim/r17/*` ve ayrı betikler) ve belgeler.
- Bilinen açık: EXP_NAV_003 kilitlenmesi (tarama ve eğimde). Kurtarma kararı Oğuzhan'da; bu deneme onu değiştirmez. Tarama ve eğim satırları bu yüzden sınırda olabilir.
- Ölçütler, aşamalar, altyapı kuralı deneme 1–3 ile **aynı**. Betik `~/ika_r18_runs/v04d/run.sh` (deneme 3'ün `v04c/run.sh` kopyası, yalnız aday ve klasör farklı).
- Ağaç tam derlenir.
- Yalnız sınama: `sim-v0.4` yükseltmesi liste geçse bile Oğuzhan'ın onayını bekler.

### Deneme 4 (2026-12-06 00:16–07:54, aday `5fb1a4c`, yerli Humble) — GEÇTİ (bütün ölçütler)

| Test | Sonuç | Ölçüt |
|---|---|---|
| `test_sim_terrain_slopes` ×10 | 9/10 | geçti |
| `test_sim_terrain_mountain` ×10 | 9/10 | geçti |
| `test_sim_terrain_rough` ×10 | 10/10 | geçti |
| `test_sim_terrain_slippery` ×10 | 10/10 | geçti |
| `test_sim_terrain_plain` ×10 | 10/10 | geçti |
| `test_sim_mapping` ×10 | 9/10 | geçti |
| `test_sim_terrain_negative` ×10 | 10/10 | geçti |
| `test_sim_survey_lidar` ×10 (+1 tam kabulde) | 10/10 (11/11) | geçti |
| `test_sim_survey` 3 koşu | 3/3 (1538 s, 1563 s, 1741 s) | geçti |
| Tam kabul ×1: 20 satır (smoke 9, survey 7, gateway 3, reconnect) | 20/20 `PASSED` | geçti |
| `test_sim_ground_station_backend` | `PASSED` | geçti |
| `test_sim_terrain_grass` ×1 (bilgi) | `PASSED` | — |

- Yeniden koşu yapılmadı; altyapı düşüşü yok.
- Aday `5fb1a4c`'den sonra `develop`'a yalnız belge ve kayıt commit'leri girdi (`efbd600`, `54d3e16`; kod farkı yok).

**Düşen üç koşu, hepsi bilinen mekanizma:**

- **Eğim koşu 9:** `d_30deg_teleop` ayak hedefi durum 6. RPP "collision ahead" → "Controller patience exceeded"; `DriveOnHeading` "Collision Ahead" ile çıktı. Bu, EXP_NAV_003 afallaması.
- **Dağ koşu 5:** `a_summit` durum 6, zirve hedefine 5.76 m kala (−37.62, −36.76, z 1.70). Aynı afallama dizisi. Dönüş ayağı `b_back` başarılı (0.57 m).
- **Eşleme koşu 3:** `test_6_projection_matches_world_geometry`, "obstacle cells must be lethal in traversability". Bilinen damga eşleme oynaklığı; düzeltme adayı P13 (`feature/nav-gaps-p13`) Oğuzhan onayında.

**Çukur parkuru (bilgi):**

- Düşme 0, iz örneği 0.
- En yakın `base_link` mesafesi: çukura 0.97–1.13 m, hendeğe **0.86**–1.10 m.
- Deneme 3'teki gibi hendekte 1.0 m altı var (EXP_NAV_006 ölçüt sorusu açık).

**Karar:**

- Sürüm kontrol listesi geçti. `sim-v0.4` adayı `5fb1a4c` (ya da üstündeki yalnız belge commit'i).
- Ön kayıt gereği `sim-v0.4` etiketi ve `main` ilerletmesi **Oğuzhan'ın onayını bekler**; Oğuzhan Elmas yapmadı.
- Sürüm notunda açık riskler yazılmalı:
  - EXP_NAV_003 afallaması (×10 parkurlarda 2 düşüş);
  - eşleme damga oynaklığı (1/10);
  - hendek payı 0.86 m;
  - 1.5 m dar geçit "en iyi çaba" (EXP_NAV_013).

Kayıtlar: `~/ika_r18_runs/v04d/{s1,s2,s3,s4}`, `run.log`.

### Terfi (2026-12-06)

- Oğuzhan: "hepsi tamam devam et" (sabah karar listesinin 1. maddesi: `sim-v0.4` yayımı).
- `main` hızlı ileri, etiket `sim-v0.4`; ayrıntı ve sürüm notu `SIM_V0_4_RELEASE_CHECKLIST.md`.
- Aynı onayla kayda girenler:
  - dar geçit 1.5 m "en iyi çaba", güvenilir zarf 1.8 m;
  - çukur ölçütü 1.0 m olarak kaldı (öneri verilmemişti, değişiklik yok).

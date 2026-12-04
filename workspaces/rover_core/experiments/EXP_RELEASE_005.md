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

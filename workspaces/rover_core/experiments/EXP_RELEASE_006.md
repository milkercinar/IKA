# EXP_RELEASE_006 — `sim-v0.5` adayı kontrol listesi: sağlamlık ×10, tam kabul ×1

## Deney Başlığı

`sim-v0.4`'ten (`4a3c667`) bu yana `develop`'a giren kod, sürüm listesinin tamamıyla sınanıyor. Ölçütler ve sıra EXP_RELEASE_005 deneme 4 ile aynı.

**`sim-v0.4`'ten bu yana giren kod:**
- `bab396d`: harita ve geçilebilirlik ızgaralarının aynı yayım döngüsünden eşlenmesi (P13, Oğuzhan onayı 2026-12-06). Gezinmeyi etkileyen tek değişiklik.
- `1f9586e`: `hemisphere_tf` düğümü (ROS 1.6.0, ADR 2026-12-06). Yalnız fiziksel sürücü yolunda kullanılır; sim başlatmalarına eklenmedi.
- `00ddf53`, `732defe`: canlı renklendirici günlüğü ve kare tamponu. Yalnız `/sim/r17/*` ve ayrı betikler.
- Sözleşme: ROS 1.6.0 (sol/sağ kamera konuları ve çerçeveleri). Sim konuları değişmedi.

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-06.
- Dayanak: "durmadan devam et, benden onay bekleme. her şeyi en iyi hale getirmeye çalış." (2026-12-06 öğleden sonra).
- Terfi (`main` + `sim-v0.5` etiketi) R18.7 gereği Oğuzhan'ın kararıdır.
  - Ek (2026-12-06 18:40, ölçütleri değiştirmez): Oğuzhan koşu başladıktan sonra "benden onay beklemeden devam et" yazdı. Bu, 2026-11-25 iznini ("liste geçince Oğuzhan Elmas terfi edebilir") de kapsıyor.
  - Buna göre liste **bütün** ölçütleri geçerse Oğuzhan Elmas `main`'i hızlı ileri alır ve `sim-v0.5` etiketini koyar; sonucu sade dille bildirir.
  - Bir ölçüt bile düşerse terfi yok.
- Mod: `SIMULATION_ONLY`. Taranmış ya da belirti görülmemiş zemin hiçbir yerde "güvenli / temiz / mayınsız" diye adlandırılmaz.

## Ön kayıt (2026-12-06 18:36, koşudan önce sabit; sonra değişmez)

- Aday: `develop` HEAD, yani bu kayıt commit'i (betik commit karmasını `~/ika_r18_runs/v05/run.log`'a yazar). Üstüne yalnız kayıt commit'leri eklenebilir.
- Eşikler test dosyalarında.

**Sürüm ölçütleri:**

1. ×10 parkurlar, her biri **≥ 9/10 `PASSED`**:
   - `test_sim_terrain_slopes`, `test_sim_terrain_mountain`, `test_sim_terrain_negative`;
   - `test_sim_terrain_rough`, `test_sim_terrain_slippery`, `test_sim_terrain_plain`;
   - `test_sim_mapping`, `test_sim_survey_lidar`.
2. `test_sim_survey` toplam 3 koşu (biri tam kabulde), **3/3**.
3. Tam kabul ×1, 20 satırın her biri `PASSED`: smoke 9, survey 7, gateway 3 ve `test_sim_gateway_reconnect` (broker kesinti düzeneği). Ayrıca `test_sim_ground_station_backend` `PASSED`.
4. **Altyapı kuralı:** Test adımına gelmeden açılışta düşen koşu en fazla 2 kez yeniden koşulur ("failed to create domain", sim açılmadı; günlükten gösterilir). Yeniden koşu ve sebebi kayda yazılır. ×10 parkurlarda yeniden koşu yok; düşen sayılır.
5. **Bilgi (eşik değil):**
   - `test_sim_terrain_grass` ×1;
   - negatif parkurda en yakın `base_link` mesafeleri (çukur, hendek);
   - "Collision Ahead - Exiting" sayısı;
   - düşen koşuların sebebi.

**Sıra** (EXP_RELEASE_005 deneme 4 ile aynı; tek Gazebo; koşu sırasında derleme/eşitleme yok):
1. eğim, dağ, pürüz, kaygan, düzlük, eşleme ×10;
2. tam kabul ×1;
3. çukur ×10, LiDAR kaybı ×10, tarama ×2, ot ×1;
4. GS backend ×1.

**Ortam:**
- Ubuntu 22.04.5, yerli ROS 2 Humble, Gazebo Fortress, GLIM 1.2.2, Nav2; `IKA_SIM_NATIVE=1`, `scripts/native_env.sh oguzhan`.
- Broker `eclipse-mosquitto:2.0.18`, kimlik doğrulamasız, 127.0.0.1:1883.
- Fiziksel donanım yok.
- Betik `~/ika_r18_runs/v05/run.sh`, `IKA-wt-r12` çalışma ağacında tam derleme.
- Başlamadan önce ros2 daemon sıfırlanır (EXP_COLOR_015 altyapı dersi).

## Sonuçlar

(koşu sonrası)

# Aktif Görev - Rover Core

Status: IN_PROGRESS (`sim-v0.2` çıktı; dağ/`sim-v0.3` `feature/r16-slopes-wip`'te: zirve güvenilir, dönüşte GLIM sapıyor; R17 planı `develop`'ta)

- Son güncelleme: 2026-11-29
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın talimatıyla ("yarın sabaha kadar geliştir ve testler yap"; "durma hiç. tam gaz devam et. testlere ve sonuçlarına göre aksiyonlara devam").
- Görev kimliği: `R16-SLOPES-061` (önceki `R16-NEGATIVE-OBSTACLES-060`, `origin/develop` `621301a`)
- Branch: `feature/r16-slopes-wip`
- Amaç: Araç 20°'ye kadar eğime otonom çıkıp insin, daha dikine girmesin; zorlu arazide harita ve yükseklik tutarlı kalsın; `sim-v0.2` (engebeli arazi) hazırlığı.
- Ortak bileşen:
  - `rover_navigation` (`map_projection`: eğimle sınırlı zemin, tırmanılabilir eğim, zemin teması yükseklik düzeltmesi; `terrain_hazards`; `lio_map_bridge`; Nav2 tarama katmanı 1 m);
  - `rover_vehicle` (devrilme bekçisi, kapı nedeninde konum);
  - `rover_simulation` (dünya v0.2: dolu rampalar, 5 m şeritler, dağ);
  - `rover_bringup` (`test_sim_terrain_slopes`, `test_sim_terrain_mountain`, eşleme testinde kaçan nesne adları; kabul betiği).

  ROS/MQTT sözleşmesi değişmedi.
- Mevcut kontrol noktası: EXP_TERRAIN_003 3/3; LiDAR kaybı, negatif engel, eşleme 3'er/3; `run_sim_acceptance.sh all` 21/21 (dağ hariç; aynı kod `9f1b3e3`).
- Son doğrulama: yerel CI doğrulayıcıları 6/6; birim `rover_navigation` + `rover_vehicle`.
- Sahip kararları (2026-11-25, verildi): `sim-v0.1` = `c78ba95` (terfi edildi); `sim-v0.2` = engebeli arazi sürümü; GLIM `NAIVE` 3 s bekleme; R16 ADR'leri onaylı; terfiyi Oğuzhan Elmas da yapabilir.
- Açık: dağ parkuru (tek hücre eğim engeli → yamaçta dönüş → GLIM kopuyor); mekanik palet/merdiven girdileri; Zeynep/İlker handoff'ları; host saati.
- Sonraki adım: EXP_TERRAIN_004 dönüşü — GLIM global düzeltme mi odometri mi ayrımı (`/glim_ros/pose` ve `/glim_ros/odom`), ardından `sim-v0.3` kontrol listesi ([SIM_V0_3_RELEASE_CHECKLIST.md](../../docs/11_testing/SIM_V0_3_RELEASE_CHECKLIST.md)).
- Çakışma kontrolü: `origin/develop` teslimden hemen önce yeniden kontrol edildi.

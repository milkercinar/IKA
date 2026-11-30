# Aktif Görev - Rover Core

Status: NEXT (R18 sağlamlık ve gerçekçi zemin; `sim-v0.3` çıktı 2026-11-30; R17 renkli LiDAR R18'den sonra)

- Son güncelleme: 2026-11-30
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
- Mevcut kontrol noktası: `sim-v0.3` (aday `4586fa2`): tam kabul 21/22 + `test_sim_survey_lidar` altyapı hatası, ayrı 3/3; dağ, eğim, çukur/hendek, eşleme, LiDAR kaybı 3'er/3; birim 308/0.
- Son doğrulama: yerel CI doğrulayıcıları 6/6, beş çalışma profili, compose; `colcon test` (bringup ve değişmeyen interfaces hariç) 308 test 0 hata.
- Sahip kararları (2026-11-25, verildi): `sim-v0.1` = `c78ba95` (terfi edildi); `sim-v0.2` = engebeli arazi sürümü; GLIM `NAIVE` 3 s bekleme; R16 ADR'leri onaylı; terfiyi Oğuzhan Elmas da yapabilir.
- Açık: özniteliksiz düz sahnede GLIM kaçışı (dejenerasyon bekçisi yok); 18° yer tutucu; merdiven/yan eğim/taşlık testleri; elle GS gösterimi; Zeynep/İlker handoff'ları.
- Sonraki adım: R18.1 ([plan](../../docs/11_testing/ROBUSTNESS_AND_REALISTIC_GROUND.md)): çok koşulu çalıştırıcı + özet tablo, sonra `sim-v0.3` parkurlarının (dağ, eğim, çukur/hendek, LiDAR kaybı, eşleme, tarama) ≥10 koşuluk temel çizgisi. Oğuzhan 2026-12-01 (salı) akşamına kadar başka bir Oğuzhan Elmas oturumunda test yaptıracak. Ölçüm yalnız `ika-r8`; her koşu öncesi konteyner yeniden başlatılır.
- Çakışma kontrolü: `origin/develop` teslimden hemen önce yeniden kontrol edildi.

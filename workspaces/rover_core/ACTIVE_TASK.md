# Aktif Görev - Rover Core

Status: IN_PROGRESS (R18 sağlamlık ve gerçekçi zemin; R17 renkli LiDAR R18 "en iyi hal" kararından sonra)

- Son güncelleme: 2026-12-01 (akşam)
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın talimatıyla ("sonuçlar geldikçe düzeltmeler yap. bu böyle en iyi şekline gelene kadar devam et ... Emin olduğun anda ... lidar renklendirmeye geçelim"; "hiç durmadan devam et").
- Görev kimliği: `R18-ROBUSTNESS-064` (önceki `R18-ROBUSTNESS-PLAN-063`, `origin/develop` `f4dfe9f`)
- Branch: `feature/robustness-r18-1-multirun` (worktree `IKA-wt-r12`)
- Amaç: Hata payını çok koşuyla ölçmek (geçme oranı, ortalama, p95, en kötü); nesnesiz düzlük, pürüzlü toprak, çakıl, ot ve kaygan zeminde konum, harita ve sürüşü sağlamlaştırmak.
- Ortak bileşen:
  - `scripts/run_sim_repeats.sh`, `scripts/sim_repeat_report.py`;
  - `rover_navigation` (`glim_ground_thinning` gövde süzgeci ve gözlenebilirlik; `terrain_hazards.planar_observability`; `lio_map_bridge` dejenerasyon bekçisi ve düzeltme kaydırma; `lio_mapping.launch.py` `IKA_GLIM_*` anahtarları);
  - `rover_simulation` (dünya `rough_terrain_v0.6`: Z6 düzlük, pürüz + çakıl, ot, kaygan şeritler; çakıl ve ot tek ağ);
  - `rover_bringup` (`test_sim_terrain_plain`, `lane_course.py` + `test_sim_terrain_{rough,grass,slippery}`, suite `robust`).

  ROS/MQTT sözleşmesi değişmedi; yeni konu yalnız iç ad alanında (`/glim_ros/observability`).
- Mevcut kontrol noktası: sayılı A bitti (kaygan 10/10, Z6 bekçi 5/5, pürüz 6/10, ot 6/10, dağ 7/10). Düzeltmeler `4c24f02` (köprü geri dönüş), `99ff898` (zemin-çapalı yükseklik), `088c7c6` (araç gövdesi altı hiç geçilmez yayınlanmaz). B pürüz ×10 koşuyor; ardından dağ teşhis koşuları (`088c7c6`, kayıtlı), sonra plan C.
- Son doğrulama: `rover_navigation` birim 36/36 (ana makinede, ROS taklitli); yerel CI doğrulayıcıları 6/6; çevrimdışı harita yeniden üretimi; A koşuları `ika-r8`'de.
- Açık: dağ zirvesinde oyalanma ve GLIM bellek büyümesi (A koşu 4'te 10.8 GB, çekirdek öldürdü); sayılı C ve regresyon; tarama ×10 temel çizgisi; konteynerde `colcon test`.
- Sonraki adım: C2'nin kalanını koş (çukur/hendek 9, eşleme ×10, tarama ×10 `b788e51` + `CYCLONEDDS_URI` aday ağacına, duman ×1; betikler `~/ika_r18_runs/scratch_backup_2026-12-01`) → Oğuzhan kararları (ot sınırı, GNSS bedeli, `sim-v0.4`) → `develop` teslimi → R17.1.
- Çakışma kontrolü: `origin/develop` teslimden hemen önce yeniden kontrol edilir.

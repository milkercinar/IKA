# Aktif Görev - Rover Core

Status: IN_PROGRESS (R18 sağlamlık ve gerçekçi zemin; R17 renkli LiDAR R18 "en iyi hal" kararından sonra)

- Son güncelleme: 2026-12-01 (gece)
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
- Mevcut kontrol noktası: sayılı A koşuları (`e8a94ce`) sürüyor; pürüzde 3/6 düşüş analiz edildi. Düzeltmeler `4c24f02` (köprü geri dönüş) ve `99ff898` (zemin-çapalı yükseklik hizalaması); B planı sırada (EXP_ROBUST_003).
- Son doğrulama: `rover_navigation` birim 35/35 (ana makinede, ROS taklitli); çevrimdışı harita yeniden üretimi (dört kayıt); A koşuları `ika-r8`'de.
- Açık: ot örtüsü haritada (EXP_ROBUST_004 davranış tanımı); dağ, pürüz, kaygan zeminin hızlı dünyada yeniden keşfi; sayılı A/B ve regresyon koşuları; tarama ×10 temel çizgisi.
- Sonraki adım: A özetini EXP_ROBUST_002–005'e yaz → B koşuları → R18 kararı → `develop` teslimi.
- Çakışma kontrolü: `origin/develop` teslimden hemen önce yeniden kontrol edilir.

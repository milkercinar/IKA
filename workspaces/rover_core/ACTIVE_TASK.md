# Aktif Görev - Rover Core

Status: IN_PROGRESS (R18 sağlamlık ve gerçekçi zemin; R17 renkli LiDAR R18 "en iyi hal" kararından sonra)

- Son güncelleme: 2026-12-02 (sabah)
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
- Mevcut kontrol noktası: sayılı C2 bitti (`6a1509a`/`b788e51`, ROS 1.5.0): pürüz 10/10, dağ 10/10, kaygan 10/10, Z6 5/5, eşleme/eğim/tarama/çukur-hendek 10'ar 10/10; ot 8/10 (ölçüt 9). Duman 8/8, tam tarama 1/1, tarama/ağ geçidi ×1 geçti; konteynerde `colcon test` temiz.
- Son doğrulama: `ika-r8` sayılı C2 (yukarıda); yerel CI doğrulayıcıları 6/6; konteynerde `rover_navigation` + `rover_localization` testleri.
- Açık: ot/örtü ayrımı (ot 8/10; kamera ya da LiDAR gözeneklilik kuralı, Oğuzhan kararı); GNSS bedeli (nesne zengin arazide ~0.1 m); dejenere sürüşte GNSS kullanılmıyor; eşleme recall'u 3 koşuda 0.947.
- Sonraki adım: Oğuzhan kararları (ot sınırı, GNSS bedeli kabulü, `sim-v0.4`) → `develop` teslimi (`origin/develop` yeniden kontrol, `&&` zinciri) → R18 'en iyi hal' kaydı → R17.1.
- Çakışma kontrolü: `origin/develop` teslimden hemen önce yeniden kontrol edilir.

# Aktif Görev - Rover Core

Status: IN_PROGRESS (R18 sağlamlık ve gerçekçi zemin; R17 renkli LiDAR R18 "en iyi hal" kararından sonra)

- Son güncelleme: 2026-11-30 (akşam)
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
- Mevcut kontrol noktası: EXP_ROBUST_001 temel çizgisi (`sim-v0.3`) beş testte 50/50; tarama ×10 bekliyor. Keşifte dört kök neden bulundu ve üçü düzeltildi (EXP_ROBUST_002 değişiklik notu, WORKLOG).
- Son doğrulama: `rover_navigation` birim 31/31, `rover_simulation` dünya testi 8/8; Z6 bekçi açık keşif koşusu geçti (köşe hatası ≤ 0.65 m).
- Açık: ot örtüsü haritada (EXP_ROBUST_004 davranış tanımı); dağ, pürüz, kaygan zeminin hızlı dünyada yeniden keşfi; sayılı A/B ve regresyon koşuları; tarama ×10 temel çizgisi.
- Sonraki adım: keşif 3 sonuçları → sayılı koşular (EXP_ROBUST_002 A/B/C, 003, 005), ot için harita kuralı → `develop` teslimi.
- Çakışma kontrolü: `origin/develop` teslimden hemen önce yeniden kontrol edilir.

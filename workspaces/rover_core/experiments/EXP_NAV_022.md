# EXP_NAV_022 — Teşhis: çukur kenarına sürünme (harita kapısı neden bırakıyor?)

## Deney Başlığı

EXP_NAV_021 koşu 3'te (`min_forward_check_m` 0.6) çukura en kısa mesafe 0.90 m oldu.

`d_in_pit` ayağında harita kapısı ileri hareketi üç kez durdurdu. Her yaklaşmada engel noktası 0.2 m daha yakındı: (2.6 → 2.4 → 2.2, −4.6). Aradaki Nav2 kurtarmaları: önce `wait`, sonra `backup`.

Durma mesafesini büyütmek payı tek başına açmadı. Araç kenara her yaklaşmada biraz daha sokuluyor.

**Hipotezler (doğrulanmadı):**
- **H1:** çukur kenarı hücreleri `/mapping/traversability`'de tehlike (≥ ölümcül) ile geçilebilir arasında gidip geliyor (kenar titremesi); kapı geçilebilir anlarda bırakıyor.
- **H2:** kenar hücreleri kararlı, ama yayımlanan konum (`map -> base_link`) yaklaşmalar arasında kayıyor (EXP_NAV_021 koşu 3'te 0.10 m hata).
- **H3:** kapının sonuç önbelleği (`check_period_s`) ya da hız rampası, araç durmadan önce birkaç santim ilerlemeye izin veriyor.

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-08.
- Dayanak: sahibin "tamam, onaylıyorum. devam et" onayı (~05:30) ve çukur payı kararı.
- Mod: `SIMULATION_ONLY`.

## Ön kayıt (2026-12-08 06:59, koşulardan önce sabit)

- **Yalnız teşhis; aday yok, karar ölçütü yok.**
- **Kod:** `origin/develop` (`6470044`; `min_forward_check_m` 0.5, renk dalı içinde). Worktree `IKA-wt-pits`.
- **Koşular:** `test_sim_terrain_negative` ×3.
- **Kayıt (`ros2 bag record`):** `/mapping/traversability`, `/localization/pose`, `/cmd_vel`, `/sim/vehicle/cmd_vel`, `/sim/vehicle/odometry`, `/vehicle/status`.
  - Kayıt yükü zamanlamayı değiştirebilir; bu koşular hiçbir ölçüte sayılmaz.

**Çıkarılacaklar:** her çukur yaklaşmasında (araç çukur poligonuna 1.5 m'den yakın):
1. Aracın önündeki ileri tarama alanında (iz + 0.5 m) en yakın ölümcül hücrenin mesafesi, zamana göre. Kenar hücreleri ölümcül ↔ geçilebilir/bilinmiyor arasında değişiyor mu? (H1)
2. `/localization/pose` ile `/sim/vehicle/odometry` arasındaki fark, yaklaşmalar arasında (H2). `/sim/vehicle/odometry`'nin gerçek konum olup olmadığı önce koddan doğrulanır; değilse H2 yalnız test günlüğündeki "localization error vs truth" ile değerlendirilir.
3. `/cmd_vel` ile `/sim/vehicle/cmd_vel` karşılaştırması: kapı ileri komutu sıfırlarken araç ne kadar ilerliyor? (H3)

Sonuca göre ayrı bir aday deneyi önceden kaydedilir. Örnekler: kenarda tehlike hücresini bir süre tutma (H1), kapıda konum belirsizliği payı (H2).

## Ortam

- Zincir `~/ika_r18_runs/nav022/chain20.sh`. Bir anda tek Gazebo.

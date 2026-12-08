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

## Sonuç (2026-12-08 07:24): yakın geçiş önden değil yandan; harita kapısı doğru davranıyor

`develop` `dc40ad6` (0.5 m), `~/ika_r18_runs/nav022` (06:59–07:22), kayıt `nav022/bag`.

**Koşular:** çukur ×3 geçti.
- Çukur 1.15 / 1.28 / 1.11 m, hendek 0.98 / 1.05 / 1.03 m.
- Bu seride eşik altı yakın geçiş olmadı.

**Çözümleme betikleri:** `nav022/{analyse_edge.py,rim.py,closest.py}`.

**Bulgular:**
1. **Kenar hücreleri gerçek kenarın dışından başlıyor (`rim.py`).** Çukur ve hendek çevresindeki ölümcül hücrelerin en dıştakisi, gerçek kenarın (manifest poligonu, harita çerçevesi) 0.5–0.95 m dışında.
   - Hücrelerin yaklaşık %60'ı kenarın dışında.
   - Harita temkinli; kenar "içeriden" başlamıyor.
2. **H1 (kenar titremesi) desteklenmedi (`analyse_edge.py`).** Araç dururken önündeki ölümcül hücre mesafeleri harita güncellemeleri (~1.4 s) boyunca büyük ölçüde sabit.
   - İlk bakışta "0.15 m'de tehlikeye rağmen ileri izin" gibi görünen durum, kapının izinin (yarı genişlik 0.386 m) dışındaki bir hücreydi. Kapı doğru davrandı.
3. **En yakın an yandan (`closest.py`).** Altı en-yakın-anın beşinde kenar, aracın baş yönüne göre 84–95°'de (yanında); yalnız birinde 26°'de (önünde).
   - Yayımlanan mesafeler testin gerçek değerleriyle uyumlu: 1.17 / 1.27 / 1.17 m, gerçek 1.15 / 1.28 / 1.11 m.
4. **Pay hesabı:** yandan geçişte `base_link`–kenar ≈ ölümcül sınırın kenara uzaklığı (en az ~0.5 m) + gövde yarı genişliği (0.386 m) ≈ 0.9 m. Görülen eşik altı değerler 0.87–0.90 m (EXP_NAV_019/021, EXP_LOC_005).
5. **H2 (konum kayması):** `d_in_pit` konum hataları 0.10 / 0.08 / 0.08 m. Yandan payı birkaç santim etkiler, tek başına açıklamaz.
6. **H3 (önbellek/rampa):** ileri yöndeki yakın geçişlerle ilgili; bu bulgulara göre asıl yakın geçiş yandan olduğu için ikincil.

**Yorum:**
- EXP_NAV_021'deki "sürünme" ileri yöndeki yaklaşmalardı. Asıl eşik altı mesafeler yandan geçişlerde oluşuyor. Bu yüzden `min_forward_check_m` (yalnız ileriyi denetler) payı tek başına açmadı.
- Yandan payı belirleyen ayarlar:
  - Nav2 maliyet haritası şişirmesi (`inflation_radius`, `cost_scaling_factor`);
  - ölümcül sınırın kenar dışına taşma miktarı;
  - planlayıcının hedefi çukurun içinde olduğunda kenar boyunca dolaşması.
- Bu ayarları değiştirmek dar geçişleri (iki engel arası geçiş, sahibin istediği) zorlaştırabilir. Seçim sahibindir.

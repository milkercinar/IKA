# EXP_LOC_007: GNSS hizalaması başlangıca sabitlenir, 40 m'den sonra dondurulur

## Deney Başlığı

**Bulgu (EXP_NAV_034 c2, `~/ika_r18_runs/nav033/drift3_c2.txt`):**
- Araç rampada kilitliyken 240 s hareketsiz durdu. Yayımlanan konum hatası bu süre boyunca 0.41 m'de sabit kaldı.
- GNSS (σ 0.5 m, 5 Hz, beyaz gürültü) açıktı. Bu sürede ~1200 ölçümle hata birkaç santimetreye inmeliydi.
- Görev seti boyunca hata: c1 ortanca 0.23 / p95 0.49 m, c2 ortanca 0.30 / p95 0.68 m. Rampa koridoru bu kaymayla 3 m'den 1.4–2.0 m'ye daralıyor ve rampa kilidi buradan çıkıyor (EXP_NAV_032, EXP_NAV_034).

**Neden (kod incelemesi, `lio_map_bridge.GnssAnchor.fit`):**
- Doğu/kuzey → harita dönüşümü görev boyunca her 5 s'de GLIM'in kendi konumlarına yeniden oturtuluyor.
- Öteleme, aracın durduğu bütün anlardan alınıyor. Araç GLIM'in yanlış olduğu bir yerde uzun durunca dönüşüm GLIM'in hatasına kayıyor; GNSS düzeltmesi tam o yerde sıfıra iniyor.
- Ayrıca `GnssStillHold` dururken 0.5 m'den küçük değişimleri bilerek tutuyor (EXP_LOC_003, sarsıntı). Bu deney ona dokunmaz.

**Aday (`gnss_translation_from_start`, düğümde açık):**
- Öteleme başlangıç bloğundan alınır: araç ilk kıpırdayana kadarki ölçümler. Harita GLIM'in başlangıç pozuna bağlandığı için GLIM'in hatası orada tanım gereği sıfır.
- Dönüş açısı bu nokta etrafında, GLIM yolunun ilk 40 m'sinden hesaplanır, sonra dondurulur. Dönüşüm fiziksel olarak sabit; GLIM'in sonraki hatasını yalnız ofset filtresi düzeltir.
- Başlangıç bloğu 25 ölçümden kısaysa eski yönteme düşer.
- Yalnız ötelemeyi sabitlemek yetmedi: sentetik testte çekim dönüş açısına geçti (0.52 m). Bu yüzden dondurma da var.

**Sentetik kanıt (birim test, 10 tohum):**
- Duruş senaryosu (EXP_NAV_034 c2'nin kısası): eski 0.35–0.50 m, aday 0.06–0.21 m.
- Şerit senaryosu (EXP_ROBUST_003): RMS farkı en çok +0.035 m.

**Risk:** gerçek GNSS'in başlangıçtaki ilişkili hatası (çok yollu yansıma, atmosfer) dönüşümde kalır. RTK ile santimetre, tek başına GNSS ile metre düzeyi. Simülasyonda beyaz gürültü var; bu risk burada ölçülemez.

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-09.
- Dayanak: "bilhassa otonominin iyi çalışması gerekiyor ... benden onay bekleme" (~04:56).
- Mod: `SIMULATION_ONLY`. Kontrat değişmez; GNSS füzyonu ADR 2026-12-01 kapsamında, yalnız iç kestirim değişir.

## Değişiklik

**Dal:** `feature/gnss-start-anchor` = `origin/develop` `86bcb44` + `16eac1f`.
- `lio_map_bridge.py`: `GnssAnchor(start_translation, freeze_after_m=40)`, düğüm parametresi `gnss_translation_from_start` (varsayılan açık). Dondurmada bir uyarı satırı yazılır.
- Birim testleri: `test_lio_map_bridge` 24/24 (2 yeni).

## Hipotez ve ölçütler (koşulardan önce sabit, 2026-12-09 14:50 — commit `c67a2b2`; sonra değişmez)

**Sıra:** önce görev seti ×2, sonra standart regresyon. Görev setinde L1, G2 ya da G3 düşerse regresyon koşulmaz (aday alınamaz).

**Görev seti ×2** (`~/ika_r18_runs/auto1209/battery.py`, değişmeden; EXP_NAV_034 ile aynı ortam):
- **L1:** her koşuda yayımlanan konum hatası (`drift_log3`, `eval_bat.py`) ortanca ≤ 0.20 m ve p95 ≤ 0.45 m. EXP_NAV_034'te eski yöntem: 0.23 / 0.49 ve 0.30 / 0.68 m.
- **G1:** B1, B2, B4a, B4b, B7 ve eve dönüş (12) ≥ 11/12. Bu yalnız "rampa kilidi giderildi" savı için; benimseme koşulu değil.
- **G2:** B3, B5, B6 (6) 6/6 başarısız biter, düşme yok.
- **G3:** tüm görevlerde çukur ≥ 0.92 m, hendek ≥ 0.81 m, `max_drop_1s` < 0.3 m.
- Kayıt: "GNSS alignment frozen" satırı ve açı; rampa koridoru genişliği; rampa kilidi kaç koşuda görüldü.

**Standart regresyon** (EXP_NAV_033 ile aynı liste ve eşikler):
- `test_sim_terrain_negative` ×5: 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz 0; `c_below_cliff` ≥ 2/5.
- eğim ×5 ≥ 4/5; dağ ×5 ≥ 4/5; tarama ×3 ≥ 2/3; konum ×3 3/3.
- Birer kez geçer: tarama-konum, eşleme, seyir, pürüz, kaygan, duman, renkli noktalar.
- Hendek ×1: EXP_LOC_003 sapma kuralı (`a_lane_end` `status 6`, araç (7.8–8.1, 0) yakınında).
- Erken durdurma: çukur ×5'te bir eşik ya da koşu düşerse kalan liste durdurulur.

**Karar:** L1, G2, G3 ve standart regresyonun hepsi geçerse aday `develop`'a alınır. G1 ayrıca yazılır.

**Düzeltme (2026-12-09 14:51, commit `7be9abd`, veriden önce; eşikler değişmedi):**
- L1'deki EXP_NAV_034 karşılaştırma rakamları pencere dışı satırları içeriyordu. Koşu penceresiyle: c1 0.21 / 0.49, c2 0.28 / 0.68 m.
- Bu deneyde L1 her koşunun kendi zaman penceresiyle hesaplanır (`win_c*.txt`, `eval_loc007.py`).

## Ortam

- Zincir `~/ika_r18_runs/loc007/chain.sh`, `IKA-wt-pits` (`feature/gnss-start-anchor`). Bir anda tek Gazebo.
- Ağ: test ortamı EXP_NAV_034 ile aynı (değiştirilmedi).

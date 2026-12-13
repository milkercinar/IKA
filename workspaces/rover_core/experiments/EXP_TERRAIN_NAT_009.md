# EXP_TERRAIN_NAT_009: gövde ve yön bilen State Lattice planlayıcısı — dar sırtta dönüş

## Deney Başlığı

`natural_terrain_3` dünyasının `ridge` bölümünde yalnız bir kez koşuldu (canlı oturum, `natcolor/ridge`). Sonuç: 0/3 hedef.

**Mekanizma:**
- NavFn yolu yalnız merkez hücre için planlıyor.
- Dar sırtta yol, dolgulu gövdenin dönemeyeceği yerden geçti. Gövde köşeleri ölümcül hücrelere değdi ve RPP durdu.

**Aday:** `GridBased` → `nav2_smac_planner/SmacPlannerLattice`.
- Global maliyet haritasındaki dolgulu ayak izi her pozda tam (SE2) olarak denetlenir.
- Kontrol kümesi: Nav2'nin 5 cm `diff` kümesi, 0,2 m haritaya ×4 ölçeklenmiş (`scripts/scale_lattice_primitives.py`).
  - 16 yön.
  - Dönüş yarıçapı 0,5 → 2 m.
  - Yerinde dönüş ilkelleri korunur (`rotation_penalty` 5,0).
- `GridBasedApproach` NavFn olarak kalır. Merkez hücre ölümcülken lattice "Starting point in lethal space" verir; yaklaşma planlayıcısı yedektir.

**Sentetik harita duman testi** (planner_server + map_server, Gazebo yok, ayrı ROS alanı):
- 2 m'lik geçitten 0,18–0,23 s'de yol bulundu.
- Merkez duvara 0,2 m yakınken plan reddedildi. Beklenen davranış.

**Kim:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- Sahip yetkisi (2026-12-13 ~05:45): "onay beklemeden devam et ... farklı arazilerde otonomi ... en iyi olmalı".
- Mod: `SIMULATION_ONLY`. Belirti görülmeyen zemin güvenli, temiz ya da mayınsız sayılmaz.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Aday:**
- `feature/nav-lattice`, commit `63ba66b` (`develop` `ce31701` üzerinde).
- Değişen dosyalar: `nav2_simulation.yaml` (yalnız `GridBased`), `package.xml` (`nav2_smac_planner`), `config/lattice/` ve ölçekleme betiği.
- Maliyet haritaları, ayak izi, denetleyici, davranış ağaçları, güvenlik zinciri ve contract değişmez.
- NAT_008 alınırsa aday, veri toplanmadan `develop`'un yeni ucuna yeniden kurulur ve commit buraya yazılır.

**Taban:**
- `ridge` 0/3 (tek canlı oturum).
- Doğal hedef başarısı: NAT_003/004/005 19, 21, 17/30; NAT_006 16/30.
- NAT_008 alınırsa taban onun A sonucudur.

**Aşama W (amaç; `natural_terrain_3`, harita dökümüyle):** `ridge`, `basin`, `benches` ×2.
- W1: `ridge` hedef `SUCCEEDED` **≥ 3/6**.
- Bilgi: `basin` ve `benches` hedefleri; lattice planlama süresi; "Starting point in lethal space" sayısı.

**Aşama A (gerileme yok; NAT_006 ile aynı 10 doğal koşu):**
- A1: doğal hedef `SUCCEEDED` **≥ taban − 2**:
  - NAT_008 alınmazsa ≥ 17/30;
  - alınırsa ≥ (NAT_008 A sonucu − 2).
- A2: `hills` + `mountain` zirve **≥ 5/6**.

**Aşama B (eski parkurlar, gerileme yok):** NAT_007 listesi.
- ×5, her biri **≥ 4/5 `PASSED`**: `slopes`, `mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar`, `hazard_approach`.
- `ditch` ×3, zarf kuralıyla ≥ 2/3.
- Birer kez geçer: `test_sim_survey`, `test_sim_colorized_points`, `test_sim_navigation`, `test_sim_hazard`.
- `test_sim_nav_escape` ×2 ve `test_sim_ramp_over` ×2: **2/2**.

**Karar:**
- W1, A1, A2 ve B geçerse aday `develop`'a girer.
- Biri düşerse girmez. W ya da A düşerse sonraki aşamalar durdurulur.
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası için. Bellek yetmezliği ve saat sıçraması bağımsız sayılmaz.

**Sıra ve ortam:**
- NAT_008'den sonra, NAT_007'den önce. Lattice, Smac 2D'nin yaptığını da yapıyor (A*, gradyan izi yok); NAT_009 alınırsa NAT_007 koşulmaz.
- `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo, `bash ~/ika_r18_runs/nat009/run.sh` (W, A, B sırasıyla).

**Değişiklik 1 (veri öncesi, 2026-12-13 11:23):** bu aday tek başına koşulmaz. Doğal arazideki düşüşler birkaç bağımsız nedenden geliyor (NAT_008 ilk 9 hedef: düşüşlerin hiçbiri adaydan değil). Aday, düzlem zemini ve sütun düzeltmesiyle birlikte paket olarak EXP_TERRAIN_NAT_010'da sınanır; ridge ölçütü (≥ 3/6) orada aynen W1'dir.

## Sonuç

(koşudan sonra)

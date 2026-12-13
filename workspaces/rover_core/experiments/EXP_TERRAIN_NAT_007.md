# EXP_TERRAIN_NAT_007: Smac 2D planlayıcı — NavFn'in gradyan izi hatası olmadan doğal arazi

## Deney Başlığı

NavFn önce bir potansiyel alanı hesaplıyor, sonra yolu bu alanda gradyanı izleyerek çıkarıyor. Dik ölümcül hücrelerin yakınında bu iz kopuyor: "Failed to create a plan from potential when a legal potential was found".

- NAT_003–005'in 30 doğal koşusunun 14'ünde görüldü.
- NAT_004 `hills` 2'de iki hedefi tek başına düşürdü (`plan_giveup.py`).
- NAT_005 `mountain` 1'de zirve düşüşünde RPP çarpışmasıyla birlikte görüldü.

Smac 2D aynı maliyet haritasında A* araması yapıyor ve yolu arama ağacından çıkarıyor; gradyan izi yok. Nav2 belgeleri de genel amaçlı planlayıcı olarak NavFn yerine Smac 2D'yi öneriyor.

**Kim:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- Sahip yetkisi (2026-12-13 ~05:45): "onay beklemeden devam et ... en iyi çalışan sürümü çıkarmalıyız".
- Mod: `SIMULATION_ONLY`. Belirti görülmeyen zemin güvenli, temiz ya da mayınsız sayılmaz.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Aday:**
- `feature/nav-smac2d`, commit `4ccedf7` (`develop` `3fc11b9` üzerinde). Yalnız `nav2_simulation.yaml` (`GridBased` ve `GridBasedApproach` → `nav2_smac_planner/SmacPlanner2D`) ve `package.xml`.
- Planlayıcı adları, toleranslar (0,5 / 5,0 m), bilinmeyen hücre geçişi ve maliyet haritası aynı.
- Davranış ağaçları, güvenlik zinciri, contract değişmez.
- NAT_006 adayı alınırsa bu aday, veri toplanmadan `develop`'un yeni ucuna yeniden kurulur ve bu dosyaya not düşülür.

**Taban (NAT_003/004/005 aşama A; doğal arazide hedef başarısı):** 19/30, 21/30, 17/30.

**Aşama A (doğal arazi; aynı 10 koşu, harita dökümüyle):**
- A1 (hedef): doğal arazide hedef `SUCCEEDED` **≥ 23/30** ve planlayıcı yüzünden vazgeçilen hedef **0** (`plan_giveup.py`).
- A2 (gerileme yok): `hills` + `mountain` zirve **≥ 5/6**.
- Bilgi: `classify.py` düşüş türleri; RPP çarpışma sayıları; planlama süresi.

**Aşama B (eski parkurlar, gerileme yok):** NAT_003–006 listesi, artı planlayıcıya duyarlı testler.
- ×5, her biri **≥ 4/5 `PASSED`**: `slopes`, `mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar`, `hazard_approach`.
- `ditch` ×3, zarf kuralıyla ≥ 2/3.
- Birer kez geçer: `test_sim_survey`, `test_sim_navigation`, `test_sim_hazard`, `test_sim_colorized_points`.
- `test_sim_nav_escape` ×2 ve `test_sim_ramp_over` ×2: **2/2**.

**Karar:**
- A1, A2 ve B geçerse aday `develop`'a girer.
- Biri düşerse girmez.
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası için. Bellek yetmezliği ve saat sıçraması bağımsız sayılmaz.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo. NAT_006 bittikten sonra koşulur.

**Değişiklik 1 (veri öncesi, 2026-12-13 11:02, commit `1a71cf7`; ölçütler değişmez):** sıra. NAT_008 (sağlam düzlem zemini) en büyük düşüş türünü doğrudan hedeflediği için NAT_006'dan sonra önce o koşulur. NAT_008 alınırsa bu aday, veri toplanmadan `develop`'un yeni ucuna yeniden kurulur ve commit buraya yazılır.

**Değişiklik 2 (veri öncesi, 2026-12-13 11:23):** koşulmaz. State Lattice (EXP_TERRAIN_NAT_010 paketinin parçası) A* ile arar ve gradyan izi kullanmaz; Smac 2D'nin çözdüğü NavFn hatasını o da kaldırır. NAT_010'da lattice düşerse Smac 2D yeni bir ön kayıtla yeniden ele alınır.

## Sonuç

(koşudan sonra)

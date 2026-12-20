# EXP_TERRAIN_NAT_002: hücre başına yükseklik sütunu (aday)

## Deney Başlığı

EXP_TERRAIN_NAT_001'in `hills` ve `mountain` takılmalarının nedeni ve düzeltme adayı. Sahip 2026-12-12: "bir yeri düzeltirken başka yerleri bozmayalım, eski alanlardaki başarısı kalsın".

**Kim:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- Mod: `SIMULATION_ONLY`. Belirti görülmeyen zemin güvenli, temiz ya da mayınsız sayılmaz.

## Teşhis (EXP_TERRAIN_NAT_001 tanı koşusu, puanlanmaz; 19:57–20:31)

`hills` `MAP_PROJECTION_DEBUG_DIR` katman dökümüyle koşuldu (1983 döküm). Araç: `~/ika_r18_runs/nat001/tools/lethal_why.py`, `frame.py`.

**Takılma noktası:**
- Robot 30 dk dünya (−7,3, 1,6), z ≈ 7,6'da kaldı.
- Çevresindeki 3 m'de lethal hücrelerin çoğu **gölgeydi** (yakın görüşte hiç dönüş vermeyen hücre = çukur sayılır). Tüm koşuda 1494 gölge hücresi sayıldı. Hiçbiri taş ya da ağaç yanında değil; altlarındaki gerçek eğim ortalama 11°.
- Kalan 1197 hücre gölge payı ve benzerleri.

**Neden:**
- `map_projection` dönüşleri yalnız başlangıca göre z −3 … +5 m aralığında saklar (`z_min_m`, `z_max_m`).
- `hills` zirvesi başlangıçtan 5,6 m yukarıda. Robot ~4,9 m yükselince ilerideki zemin bu aralığın dışına düştü ve hiç gözlenmedi.
- Görülmeyen yakın zemin gölge oldu. Gölge belleği yüzünden bu işaret kalıcı kaldı.
- `mountain` aynı yükseklikte takıldı: başlangıçtan +4,9 m.
- Kare görüntüsü (`f301.png`) gölge duvarının yükselen düzgün zeminin tam üstünde olduğunu gösteriyor.

## Aday

`map_projection.py`:
- `cell_column: true`.
- Her hücrenin 10 m'lik (100 kutu) sütunu, o hücreye ilk ulaşan taramadaki en alçak dönüşün 5 m altından başlar.
- Bellek hücre başına aynıdır: 80 kutu yerine 100.
- Herhangi bir rakım farkı desteklenir.

Değişmeyenler:
- Hiçbir tehlike kuralı (basamak, gölge, engel bandı, eğim, dar geçit) değişmedi.
- Güvenlik zinciri gevşetilmedi.
- `false` eski davranıştır.

Birim testleri: `test_terrain_hazards.py` 58/58 (2 yeni).

## Ön kayıt (2026-12-12 20:34, koşudan önce; sonra değişmez)

**Aşama 1: doğal arazi.**
- `test_sim_terrain_natural` dört arazide ×1 (`hills`, `mountain`, `gullies`, `rocky`).
- Ölçüt: `hills` ve `mountain` en az zirveye ulaşır (a_summit `SUCCEEDED` ≤ 0,6 m). Yani z aralığı nedeni ortadan kalkar.
- Dört arazinin tam geçmesi beklenmiyor: `gullies` dönüşü, `rocky` konum sıçraması ve `mountain` eğimi ayrı nedenlerdir.
- Aşama 1 düşerse aday alınmaz.

**Aşama 2: eski parkurlar (gerileme yok).**
- ×5 koşulur, her biri **≥ 4/5 `PASSED`**: `test_sim_terrain_slopes`, `test_sim_terrain_mountain`, `test_sim_terrain_negative`, `test_sim_terrain_rough`, `test_sim_terrain_slippery`, `test_sim_terrain_plain`, `test_sim_mapping`, `test_sim_survey_lidar`, `test_sim_terrain_hazard_approach`.
- `test_sim_terrain_ditch` ×3 zarf kuralıyla, ≥ 2/3.
- `test_sim_survey` ×1 `PASSED`.
- Bilgi: çukur parkurunda en yakın `base_link` mesafeleri.

**Karar:**
- Aşama 1 ve 2 birlikte geçerse aday `develop`'a girer.
- Biri düşerse girmez; teşhis yazılır.
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası için.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo, `IKA-wt-r12` `feature/nav-cell-column`. Bu dal `feature/natural-terrain` üstüne kurulu.

## Sonuç

**Aşama 1 (20:34–20:48, `1789353`): DÜŞTÜ. Aday ön kayıt kuralına göre alınmadı; aşama 2 koşulmadı.**

| Arazi | Zirve | Geçiş | Dönüş | Not |
|---|---|---|---|---|
| `hills` | ✗ 14 m kala | ✗ | ✓ 0,19 m | devrilme koruması durdurdu: roll −28,0° (gerçek eğim 25,6°, başlangıçtan +2,6 m) |
| `mountain` | ✗ 19 m kala | ✗ | ✓ 0,45 m | (139,5, 14,7)'de takıldı, başlangıçtan +0,6 m; neden dökümsüz bilinmiyor |
| `gullies` | ✗ | ✗ | ✗ | GLIM başlangıçtan çıkışta 5,4 m sıçradı (aday GLIM'e dokunmaz) |
| `rocky` | ✓ | ✓ | ✗ 1,41 m | başlangıç düzlüğüne dönüşte konum sıçraması; NAT_001'de de aynısı |

**Hiçbir düşüş z aralığı gölgesinden değil.** Bunlar adayın hedeflediği hatanın dışında kalan, yeni görünen hata türleri.

**Tanı koşusu (puanlanmaz, 20:49–20:55, aday, `hills` dökümle):** üç hedef de başarılı (0,43 / 0,26 / 0,28 m).
- 345 dökümde gölge hücresi yok.
- Lethal hücreler gerçekten dik (gerçek ~30°) ya da taş yanında.
- Z aralığı nedeni bu koşuda ortadan kalktı.

**Ders:** tek koşu bu arazilerde gürültülü. Ön kayıt ölçütü ("hills ve mountain zirveye ulaşır") adayın etkisini başka hata türlerinden ayırmıyordu. Ölçüt EXP_TERRAIN_NAT_003'te hata türüne göre yeniden kuruldu; tekrar sayısı arttı.

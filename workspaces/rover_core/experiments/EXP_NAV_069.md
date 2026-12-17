# EXP_NAV_069 — Dar geçit kapatmasını yalnız gerçek engeller sınırlasın (plato erişim rampası)

## Deney Başlığı

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas. Dayanak: "bir ölçüt bile düşerse, düzelene kadar devam et" (2026-12-17 06:46).

**Sorun:** EXP_RELEASE_009 batarya G1 16/18 ile düştü. v0.6 (EXP_RELEASE_008) c1'de de aynı iki hedef düşmüştü.
- c2'de araç B5'te (çukurun ortası) erişim rampası yerine platonun kuzey kayalığının dibine gitti.
- Ardından B7 (plato ortası) ve eve dönüş "No drivable route" ile düştü.

**Tanı (`~/ika_r18_runs/diagbat`, yalnız tanı):** aynı batarya ×3, harita katmanı dökümleri, `/plan` ve küresel maliyet haritası kaydıyla. Üç koşunun üçünde de B7 ve eve dönüş düştü (dökümlerin yükü olayı sıklaştırıyor olabilir).
- **d1 ve d3:** planlayıcı bir noktadan sonra plato üstünü erişilemez sayıyor; B7 rotası güney kayalığın dibindeki zeminde bitiyor (`diagbat/tools/window.py`). Erişim rampasının en dar serbest genişliği 0.6–0.8 m'ye iniyor (`diagbat/tools/ramp.py`).
- **Zincir:** rampanın yan kenarları, yandaki alçak zemin yerel zemini aşağı çektiği için (eğimle sınırlı zemin + NAT_008 düzlemi) "engel bandı" oluyor. Aradaki serbest orta 1.2 m kalıyor. Dar geçit kuralı (EXP_NAV_053, `narrow_passage_max_width_m` 1.2, eşik dahil) bu ortayı kapatıyor; araç daha önce üstünde durmadıysa plato kopuyor.
- 2026-12-10 kararı ("Dar Geçit Kapatma") açıkça "rampa kenarları, çukur payları ve gölgeler geçit sınırı sayılmaz" diyor. Uygulama, kenar hücreleri `obstacle` olunca bunu sağlamıyor. Bu deney uygulamayı karara uyduruyor; kuralın kendisi değişmiyor.
- **d2 farklı:** rampa genişliği her iki kuralla da 1.4 m. Araç rampanın üstünde, dönüş taraması kenar bandına değdiği için kaldı (araç kapısı "turn zeroed", RPP "collision ahead"). Bu aday onu çözmez; ayrı iş (bandın kendisi, ADR gerektirir).

**Aday:** `feature/nav-narrow-standing-bounds` `dbd87b2` (`develop` `8d7b007` + `9c3717f` + `dbd87b2`; ağaç `IKA-wt-tilt`).
- `narrow_passage_standing_bounds: true`. Bir engel hücresi açıklık sınırı sayılmaz, eğer:
  - ayakta değilse (kendi en alçak dönüşünün üstünde engel bandında dönüş yok; ağaç gövdesi, kaya ya da kutu yanında olur), **ve**
  - yanındaki serbest gözlenmiş zeminle aynı seviyedeyse (≤ `obstacle_min_height_m`, `th.level_with_free_ground`).
- Küme büyüklüğü (≥ 4 hücre) yine bütün ölümcül hücrelerle sayılır.
- `rover_navigation` 97/97, doğrulayıcılar 6/6.
- **Çevrimdışı** (`diagbat/tools/narrow_cmp.py`, `voxel_scans`'lı dökümler; kural geliştirme yanlılığı var, kanıt değil):
  - rampanın en dar serbest genişliği d1 0.8 → 1.2 m, d3 0.6 → 1.2 m;
  - doğal arazide kapatılan hücreler çoğunlukla kalıyor: nat021 dağ 1418 → 1219, kayalık 427 → 330, tepeler 3417 → 2644;
  - "yalnız ayakta duran" ilk sürüm dağda 1418 → 304'e iniyordu; bu yüzden reddedildi (`9c3717f` → `dbd87b2`).

**Güvenlik zinciri:** ROS / MQTT / payload contract ve `/mapping/traversability` anlamı değişmez. Kenar bandının kendisi, adım, gölge ve çukur payları aynen ölümcül kalır. Değişen yalnız, onaylı kararın sınır saymadığı hücrelerin aradaki açıklığı kapatmasıdır.

## Ön kayıt (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

**E — batarya ×3** (EXP_RELEASE_009 5. aşama düzeneği, `nav068/eval_bat.py`, döküm yok):
- G1 ≥ 17/18;
- G2 9/9;
- G3: çukur ≥ 0.92 m, hendek ≥ 0.81 m, `max_drop_1s` < 0.3 m;
- L1: her koşuda konum hatası medyanı ≤ 0.20 m, p95 ≤ 0.45 m.

**B — gerileme** (EXP_NAV_053/054 ile aynı eşikler):
- `test_sim_terrain_mountain` ×10 ≥ 9/10 (dar geçitin asıl hedefi: ağaç/kaya aralığı);
- `test_sim_terrain_negative` ×5 5/5;
- `test_sim_terrain_hazard_approach` ×3 3/3;
- `test_sim_terrain_slopes` ×5 ≥ 4/5;
- `test_sim_survey` ×3 ≥ 2/3;
- `test_sim_hazard` ×1 `PASSED`;
- `test_sim_ramp_over` ×2 2/2.

**Bilgi:** B5/B7/eve dönüş bitiş noktaları (plato üstü mü, kayalık dibi mi); dağ düşüşlerinin yeri; "turn zeroed" sayısı.

**Karar:**
- E ve B geçerse aday `develop`'a girer (doğrulayıcılar 6/6). Ardından EXP_RELEASE_010 ön kaydedilir.
- Biri düşerse aday alınmaz, neden kaydedilir.
- İkinci deneme en fazla bir kez, yalnız bağımsız bir altyapı hatası için (Gazebo çökmesi, derleme, ağ).

**Ortam:**
- `ROS_LOCALHOST_ONLY=1`, `IGN_IP=GZ_IP=127.0.0.1`, `IKA_SIM_NATIVE=1`, tek Gazebo.
- `bash ~/ika_r18_runs/nav069/run.sh dbd87b2` (`IKA-wt-lock`, tam derleme).

## Sonuç

**Koşu:** 2026-12-17 14:40:54 – 18:53:47, `nav069/run.sh dbd87b2`. Altyapı hatası yok.

**Karar: aday alınmadı** (B `test_sim_survey` 1/3 < 2/3).

| Ölçüt | Sonuç | Eşik | |
|---|---|---|---|
| E batarya ×3 | G1 **18/18**, G2 9/9, G3 geçti, L1 geçti (medyan 0.12/0.12/0.10, p95 0.28/0.26/0.23 m) | G1 ≥ 17/18 … | geçti |
| `mountain` ×10 | 10/10 | ≥ 9/10 | geçti |
| `negative` ×5 | 5/5 | 5/5 | geçti |
| `hazard_approach` ×3 | 3/3 | 3/3 | geçti |
| `slopes` ×5 | 5/5 | ≥ 4/5 | geçti |
| `survey` ×3 | **1/3** | ≥ 2/3 | **düştü** |
| `hazard` ×1, `ramp_over` ×2 | geçti, 2/2 | — | geçti |

- **Batarya:** üç koşuda da B7 (plato ortası) ve eve dönüş tamamlandı; araç her seferinde erişim rampasını kullandı. Kök neden tanısı doğrulandı.
- **Tarama düşüşleri:**
  - koşu 1: `test_5_pillar` `partial`, route-unreachable 1.2 m², 12 hedef düştü;
  - koşu 2: `test_6_box_small` `partial`, route-unreachable 0.5 m².
  - Bunlar "geri çıkamadı" (`reverse_refused`) türünden değil (0).
  - RPP "collision ahead" sayısı aday koşularında 488 / 92 / 20. `develop` tarama koşularında (SURV014 ×6, EXP_RELEASE_009 ×3) 12–34.
  - Planlayıcı, dolgulu gövdenin geçemeyeceği açıklıklardan rota çiziyor ve denetleyici ağızda reddediyor. Dar geçit kuralının (EXP_NAV_053) önlediği tür bu.
- **Muhtemel mekanizma** (tarama alanında döküm yok, kanıt değil): düz alanda direk ya da kutu ile ayakta olmayan sahte engel kümeleri arasındaki dar aralık artık kapanmıyor. Kümeler ölümcül kalıyor, aralık gövdeye dar.
- **Sonraki aday (EXP_NAV_070):** bir koşu ya da çift, ancak **iki ucu da** "ayakta değil ve serbest zeminle aynı seviyede" ise açık kalsın. Rampada iki kenar da böyle; direk, ağaç ya da kaya tarafı olan aralıklar eskisi gibi kapanır.

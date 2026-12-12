# EXP_TERRAIN_NAT_001: doğal engebeli arazide ilk bakış

## Deney Başlığı

Sahip 2026-12-12 (~18:55): "dağlık bir arazide hiç düz bir rampa ya da eğim olmaz ki. her yer engebeli ve inmeli çıkmalı olur ... taşlar var başka yükseltiler falan. bu tarz ortamlarda çalışabiliyor olması lazım. bunu halletmeliyiz". ~19:05: "farklı araziler üret ve ss ler alıp testler yap ... her koşulu dene ... eski alanlardaki başarısı kalsın".

**Kim:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- Mod: `SIMULATION_ONLY`. Arazi genel bir varsayımdır, ölçülmüş bir saha değildir. Belirti görülmeyen zemin güvenli, temiz ya da mayınsız sayılmaz.

## Ön kayıt (2026-12-12 19:06, koşudan önce; sonra değişmez)

**Dünya:**
- `natural_terrain.sdf`, `natural_terrain_v0.1`. Üretici: `rover_simulation/scripts/generate_natural_terrain.py` + `config/natural_terrain.yaml`.
- Dört arazi, her biri 90 m × 90 m ve aralarında 150 m. Her yer inişli çıkışlıdır: ölçekli gürültü dağ sırtı, vadi, tümsek ve küçük yamalar üretir. Düz yalnız başlangıçta 3 m yarıçaplı bir yer vardır.
- Hepsinde yarı gömülü yuvarlak taşlar (çakıl, taş, kaya) ve ağaçlar var.
- `rough_terrain.sdf` ve eski testleri değişmez.

| Arazi | Tepe | Eğim p50 / p90 (1 m ölçek) | 27°'den dik pay | Taş / kaya | Ağaç |
|---|---|---|---|---|---|
| `hills` | 8,4 m | 15° / 24° | %3,2 | 1200 çakıl, 160 taş, 22 kaya | 25 |
| `mountain` | 12,1 m | 17° / 28° | %12,0 | 1200 / 200 / 30 | 30 |
| `rocky` | 6,3 m | 10° / 18° | %0 | 2400 / 650 / 70 | 15 |
| `gullies` | 7,3 m | 13° / 24° | %4,9 | 1200 / 160 / 20 | 25 |

**Hedefler:**
- Manifest'ten gelir: `summit` (zirve) ve `traverse` (doğuya geçiş), sonra başlangıca dönüş.
- Seçim gerçek zeminde yapılır: 22°'den dik olmayan ve taş, kaya ve ağaçtan 1 m uzak hücrelerden başlangıca bağlı olanlar.
- Hedef ve gerçek rota başlangıçtan en çok 26 m / 28 m uzakta olur. Navigasyon haritası başlangıç çevresinde 60 m'lik sabit bir karedir (`map_projection.yaml` `size_m: 60`).

| Arazi | Başlangıç (dünya) | Zirve: yükseklik, gerçek rota / düz mesafe | Geçiş: yükseklik, rota / düz |
|---|---|---|---|
| `hills` | (-22, 0) | 8,35 m, 43 / 19,5 m | 6,9 m, 45 / 26 m |
| `mountain` | (138, -5) | 12,05 m, 56,5 / 24 m | 10,8 m, 66 / 26 m |
| `rocky` | (278, 0) | 6,2 m, 20 / 17 m | 5,5 m, 29 / 25,5 m |
| `gullies` | (428, 0) | 6,9 m, 40 / 24 m | 5,6 m, 45 / 26 m |

**Ön kayıt düzeltmesi (2026-12-12 19:10, hiçbir veri toplanmadan önce):**
- İlk sürümde hedefler başlangıçtan 50–85 m uzaktaydı, yani 60 m'lik haritanın dışındaydı. Bilinen bir nedenle baştan düşerlerdi.
- Hedefler ve rotalar yukarıdaki sınırla yeniden seçildi.
- Başlangıçlar arazinin içine alındı.
- Başlangıç düzlüğünün kenar yumuşatmasından sonra yapılması düzeltildi: önceden düzlük 0,3 m eğikti.
- Eşikler değişmedi.
- Bulgu: 60 m'den büyük bir alan için harita kayan pencere olmalı. Bu ayrı bir iştir ve sahibe sorulacak.

**Test:** `rover_bringup/test/test_sim_terrain_natural.py`; arazi `IKA_NAT_TERRAIN` ile seçilir.

**Eşikler (testte sabit):**
- a) Her hedef `SUCCEEDED` olur ve bitiş hedefe ≤ 0,6 m kalır (gerçek konum).
- b) |roll| ve |pitch| hiçbir an `stop_deg`'i geçmez.
- c) base_link altındaki 1 m ölçekli gerçek eğim hiçbir an 29°'yi geçmez (harita öldürücü eğimi 27 + 2; R16 dağ testiyle aynı kural).
- Yalnız bilgi: süre, sürülen yol, tırmanış, konumlama hatası, taş/kaya/ağaca en yakın geçiş.

**Kod:**
- `develop` `ecaa391` (sim-v0.5 kodu + renk oyma birleşimi). Navigasyon parametrelerinde değişiklik yok.
- Bu tur bir ilk bakıştır; aday denenmiyor.

**Koşular:**
- Her arazi ×1, sırayla `hills`, `gullies`, `rocky`, `mountain`.
- Gazebo ve RViz ekran görüntüleri alınır.
- İkinci deneme en fazla bir kez yapılır ve yalnız bağımsız bir altyapı hatası için (OOM ve saat atlaması bağımsız sayılmaz). Bu kural EXP_RELEASE_007 ile aynıdır.

**Sonra:**
- Düşen her arazi için teşhis yapılır.
- Düzeltme gerekirse ayrı bir ön kayıtlı aday açılır.
- Aday develop'a girmeden önce şunları geçmelidir:
  - EXP_RELEASE_007'deki terrain/robust listesi (`slopes`, `mountain`, `negative`, `rough`, `slippery`, `plain`);
  - aynı doğal arazi koşuları.
- Sahibin kuralı: "bir yeri düzeltirken başka yerleri bozmayalım".

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo, `scripts/run_sim_repeats.sh`. EXP_COVER_001 bittikten sonra başlar.

## Sonuç (koşu 19:34:45–19:57:07, `IKA-wt-r12` `f3e5fd3`; kayıtlar `~/ika_r18_runs/nat001/`)

**0/4 arazi geçti.** İkinci deneme yapılmadı: altyapı hatası yok, düşüşler gerçek.

| Arazi | a) zirve | a) geçiş | a) dönüş | b) en büyük eğim (`stop_deg` 28) | c) altındaki gerçek eğim (≤ 29°) | Konum hatası (bitiş) |
|---|---|---|---|---|---|---|
| `hills` | ✗ durum 6, hedefe 4,77 m (92,6 m sürdü; rota 43 m) | ✗ 0,6 m kımıldadı | ✗ | 26,3° ✓ | 25,4° ✓ | 0,01–0,06 m |
| `gullies` | ✓ 0,21 m | ✓ 0,42 m | ✗ durum 6, başlangıca 7,04 m | 24,8° ✓ | 23,5° ✓ | 0,20 m |
| `rocky` | ✓ 0,29 m | ✓ 0,17 m | durum 4 ama gerçekte 1,49 m (> 0,6) ✗ | 23,5° ✓ | 22,3° ✓ | **1,74 m** |
| `mountain` | ✗ durum 6, hedefe 4,81 m | ✗ kımıldamadı | ✗ | **28,1° ✗** | 24,7° ✓ | 0,18 m |

**Gözlemler (teşhis öncesi):**
- `hills`:
  - Kontrolcü 198 kez "collision ahead" ve 42 kez "patience exceeded" verdi. Global plan yol buluyor, yerel kontrol önünü engelli görüyor.
  - Robot zirve çevresinde dolaştı ve sonunda kımıldayamaz oldu.
  - Konumlama iyiydi.
- `gullies`: iki hedef başarılı. Dönüşte başlangıca 7 m kala takıldı.
- `rocky`:
  - Yol boyunca konum hatası ≤ 0,22 m kaldı.
  - Başlangıç düzlüğüne dönüşte bir sıçrama oldu: 168. s'de 0,09 m, 186. s'de 1,82 m. Bu bir odometri kayması gibi değil, yanlış bir global düzeltme gibi görünüyor.
  - Nav2 hedefi "ulaşıldı" saydı; gerçekte 1,49 m uzaktaydı.
- `mountain`:
  - Robot 155,2, 12,8'de yaklaşık 80 s burun yukarı 27° eğimde durdu. Sonra yana döndü (roll −27,5°) ve takıldı.
  - En büyük eğim 28,1° ile `stop_deg` sınırını aştı.
  - Gerçek eğim 24,7°'dir; taş ve tümsek araç eğimini artırır.
- Eski parkurlar etkilenmedi: kod değişmedi.

**Sonraki:** `hills` harita katman dökümüyle tanı koşusu (puanlanmaz). Lethal hücrelerin nedeni (basamak, gölge, engel bandı, eğim) gerçek zeminle karşılaştırılacak.

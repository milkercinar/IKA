# EXP_TERRAIN_NAT_004: kendini onaran hücre sütunu (yeniden sabitleme) + eski parkur gerilemesi

## Deney Başlığı

EXP_TERRAIN_NAT_003 `hills` 3. koşuda araç, zemini yerinde olan hücreleri "görülmemiş zemin" saydığı için durdu. Sebep: hücrenin sütunu, kayıt hatası olan tek bir taramaya göre (zeminden yaklaşık 12 m yukarıdaki dönüşler, z 17,1) sabitlenmişti. Zemin dönüşleri o sütunun hiç içine düşmedi. Bu deney, sütunu tekrar tekrar dışında kalan dönüşlere göre yeniden sabitleyen adayı ölçer.

**Kim:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- Mod: `SIMULATION_ONLY`. Belirti görülmeyen zemin güvenli, temiz ya da mayınsız sayılmaz.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Aday:**
- `feature/nav-cell-column-2`, commit `956254e`. Üstünde NAT_003 adayı (`b509183`, `cell_column: true`) var.
- Yeni: `terrain_hazards.reanchor_columns`. Bir hücrenin dönüşleri en az 3 taramada sütunun dışına düşer ve bu sayı hücrenin en güçlü vokselinin tarama sayısının en az 2 katı olursa, sütun o taramanın en alçak dönüşünün 5 m altından yeniden kurulur. Hücrenin vokselleri ve ham en alçak değerleri sıfırlanır.
- Parametreler: `cell_column_reanchor_hits: 3`, `cell_column_reanchor_ratio: 2.0`.
- Birim testleri: 60/60.
- Güvenlik zinciri (araç harita kapısı, eğim, devrilme) değişmez. Contract değişmez.

**Aşama A (doğal arazi, harita katman dökümüyle; NAT_003 aşama A ile aynı koşular):**
- Koşular: `hills` ×3, `mountain` ×3, `gullies` ×2, `rocky` ×2.
- A1 (gerileme yok): `hills` + `mountain` 6 koşuda a_summit `SUCCEEDED` (≤ 0,6 m) **≥ 5/6**. NAT_003: 6/6.
- A2 (hedef hata): 10 koşunun hiçbirinde, araç harita kapısı ya da takılma, zemini kendi sütununun dışında kalan hücrelerden gelmez. Karar, durma anındaki dökümden verilir. Aracın önündeki 3 m içinde `z_ref` ile `z_ref + 10 m` aralığı gerçek zemin yüksekliğini (arazi `npz`) içermeyen ve görülmemiş sayılan hücreler varsa, bu hata sayılır.
- Bilgi:
  - koşu başına `column_reanchors` sayısı;
  - her düşüşün türü (devrilme durması, GLIM sıçraması, gerçek dik ya da kaya engeli, taşa oturma, diğer);
  - yeniden sabitlemeden gelmiş olabilecek yeni bir hata türü (`lethal_why.py`).

**Aşama B (eski parkurlar, gerileme yok):** NAT_003 aşama B ile aynı.
- ×5, her biri **≥ 4/5 `PASSED`**: `slopes`, `mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar`, `hazard_approach`.
- `ditch` ×3, zarf kuralıyla ≥ 2/3.
- `test_sim_survey` ×1.

**Karar:**
- A1, A2 ve B geçerse aday `develop`'a girer.
- NAT_003 B düşerse `cell_column` `develop`'a girmez. Bu durumda bu deney yalnız bilgi verir, aday girmez.
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası için. Bellek yetmezliği ve saat sıçraması bağımsız sayılmaz.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo. NAT_003 bittikten sonra koşulur.

## Ön kayıt değişikliği (2026-12-13 00:17, veri toplanmadan önce)

NAT_003 dökümlerinin çevrimdışı incelemesi ikinci bir durum gösterdi. Ağaç tacı, altındaki zeminden önce görülünce hücre sütunu tacın 5 m altından kuruluyor. Taç zeminden yaklaşık 5 m yukarıda olduğu için gerçek zemin sütunun hemen altında kalıyor. Koşu başına 211–381 hücre böyle. `gullies` geçiş hedefi bir ağacın 1,7 m yanında.

İlk aday (`956254e`, oran kuralı) bu hücreleri düzeltmezdi: taç vokseli de zemin dönüşleri kadar taramada görülüyor. Aday bu yüzden değişti:

- Aday: `feature/nav-cell-column-2`, commit `37e4a8b`.
- Kural "önce zemin":
  - Sütunun **altına** düşen dönüşler 3 taramada gelirse sütun, sütunda ne olursa olsun, o taramanın en alçak dönüşünün 5 m altından yeniden kurulur.
  - Sütunun **üstüne** düşen dönüşler sütunu yalnız boşsa taşır, yani hiçbir vokseli 3 taramaya ulaşmamışsa. Onaylanmış zeminin üstündeki taç böylece tepede kalır, zemin sayılmaz.
- Parametre: `cell_column_reanchor_hits: 3`. Oran parametresi kaldırıldı.
- Birim testleri: 62/62.

Ölçütler, koşular ve karar kuralı aynı kalır. A2'deki "zemin sütun dışında" sayımı, taç altı hücreleri de kapsar.

## Ön kayıt eki 2 (2026-12-13 00:31, veri toplanmadan önce)

- **Derleme:** `3bebcf9`. Bu, `37e4a8b` ile `develop`'taki ikinci doğal dünyanın (`1073160`) birleşimidir. `rover_navigation` farkı yoktur, yani aday kodu aynıdır.
- **Yeni aşama W (yalnız bilgi, karar ölçütü değil):** A ile B arasında ikinci dünyada koşulur. Koşular: `forest` ×2, `scree` ×2, `saddle` ×2.
- Her koşu için şunlar kaydedilir:
  - hedef sonuçları;
  - düşüşün türü;
  - en büyük eğim ve devrilme açısı;
  - konum hatası.
- Bu arazilerin ilk ölçümüdür; eşik sonradan konmaz.

## Sonuç (2026-12-13; A 03:29–05:24) — **alınmadı** (A1 düştü)

Kayıtlar `~/ika_r18_runs/nat004` (`run.log`, `a_*`). Aday `3bebcf9`.

**Aşama A (doğal arazi, 10 koşu):**

| Koşu | Zirve | Bütün test | Not |
|---|---|---|---|
| `hills` 1 | ✓ | geçti | |
| `hills` 2 | ✗ | düştü | 5 m sonra gerçekten dik bölgede (gerçek eğim medyanı 31°) kıstırıldı; planlayıcı yol bulamadı |
| `hills` 3 | ✓ | düştü | üç hedef de tamam; en büyük yatış 28,3° (sınır 28°) |
| `mountain` 1 | ✓ | geçti | NAT_003'te üç koşuda da olan taşa oturma yok |
| `mountain` 2 | ✓ | düştü | üç hedef de tamam; en büyük yatış 28,1° |
| `mountain` 3 | ✗ | düştü | zirve yolunda dik yamaçta (gerçek eğim medyanı 27°) kıstırıldı; harita kapısı ve "önde çarpışma" |
| `gullies` 1 | ✓ | düştü | dönüşte NAT_001/003'teki dik vadi dudağı (433,9; 3,8) |
| `gullies` 2 | ✗ | düştü | zirve yolunda erken düştü, sonra vadi cebinde 1800 s kaldı |
| `rocky` 1 | ✓ | geçti | |
| `rocky` 2 | ✓ | geçti | |

- **A1: zirve 4/6** (`hills` + `mountain`; eşik ≥ 5/6, NAT_003 6/6). **Düştü.**
- **A2:** dört takılmanın hiçbirinde aracın 3 m yakınında, zemini sütunun dışında kalmış hücre yok. Geçti. Taç altında zemini sütunun altında kalan hücre sayısı azaldı ama sıfırlanmadı (`gullies` 2: 187; NAT_003: 211–381).
- Bütün test 4/10 (NAT_003: 3/10).
- `hills` 2 ve `mountain` 3'teki kıstırılmanın sütunla ilgisi görülmedi: çevredeki ölümcül hücreler gerçek eğimi 27–31° olan yerler. Aday bu farkı yaratmış olabilir ya da koşudan koşuya değişim olabilir; bu deney ayırt edemiyor.

**Karar:** A1 düştüğü için aday `develop`'a alınmadı. Aşama W (ikinci dünya) bilgi için koşuyor. Aşama B artık kararı değiştiremeyeceği için W bittikten sonra durdurulacak; böylece makine NAT_005'e geçiyor.

NAT_005 ön kaydına göre, ilerleme denetçisi adayı veri toplanmadan `develop` üzerine yeniden kuruldu (`dc85470`).

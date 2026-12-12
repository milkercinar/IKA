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

## Sonuç

(koşudan sonra)

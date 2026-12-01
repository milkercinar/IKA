# EXP_ROBUST_003 — Z1 pürüzlü toprak + Z2 çakıl şeridi

## Deney Başlığı

MVP R18.3 ([ROBUSTNESS_AND_REALISTIC_GROUND.md](../../../docs/11_testing/ROBUSTNESS_AND_REALISTIC_GROUND.md)).

Parkur (dünya `rough_terrain_v0.6`, `courses.rough_field`; değerler simülasyon yer tutucusu, gerçek bir alanın ölçümü değil):

- Konum: Z6 düzlüğünden 165 m uzak, 6 m genişliğinde doğuya giden bir şerit. Başlangıç `rough_field` (137, 150), şeridin 3 m batısında.
- Z1 pürüzlü toprak, 12 m:
  - dalga boyu 1, 2.5 ve 5 m, genliği 1.5, 2.5 ve 3 cm olan tohumlu düzlem dalgaları;
  - tepeden tabana 8.5 cm, en dik yer 7.7°;
  - kenarda 0.8 m yumuşak geçiş, zemin düzlemiyle çakışmasın diye 1 cm gömük.
- 2 m ara.
- Z2 çakıl, 10 m:
  - 720 küçük durağan taş (m²'de 12), boyları 2–6 cm, yarı gömük, rastgele yönlü;
  - hepsi tek bir modelde.
- Şeridin çevresinde ayrı tohumlu konum nesneleri (34 ağaç, 18 kaya; serpme yoğunluğunda): ölçülen şey zemin, nesne yokluğu değil.

Neyi zorlar:

- **Harita:** zemin modeli tümsek ve taşta sahte basamak ya da geçilmez eğim üretmemeli.
- **Konum:** sarsıntılı IMU, palet kayması, dokulu zemin.
- **Sürüş:** titreşim ve devrilme bekçisi.

## Hipotez

Koşudan önce sabit (2026-11-30, ilk koşudan önce; `test_sim_terrain_rough.py`):

- a) Şerit sonuna ve b) başlangıca dönüş: `SUCCEEDED`, gerçek konumla hedefe ≤ 0.6 m (dağ testiyle aynı eşik).
- Şerit sonunda `/mapping/traversability`'de her yamanın içinde gözlenen hücrelerin en çok %5'i geçilmez (100).
  - "İçinde": yamanın kenar geçişi + bir hücre kadar içeriden.
  - Gerçekte yamalarda engel ya da geçilmez eğim yok: tümsekler ≤ 7.7°, taşlar ≤ 6 cm, engel bandı 0.15 m.
- 10 koşu; R18 ölçütü ≥ 9 `PASSED`.

## Ortam

Gazebo

- Experiment ID: EXP_ROBUST_003
- Tarih/saat: 2026-11-30 –
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch: `feature/robustness-r18-1-multirun`
- Container image / config: `ika-r8` (ekransız), her koşudan önce yeniden başlatma.
- World/environment: `rough_terrain_v0.6`, başlangıç `rough_field`.

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Simülasyon: Gazebo Fortress, ROS 2 Humble, GLIM 1.2.2, Nav2.

## Sonuçlar

Keşif (sayılmaz):

- Yavaş dünyada (`b681f62`, RTF 0.13): gidiş 0.49 m, yamalarda geçilmez pay 0; dönüşte araç çakılın doğu ucunda takıldı (`CANCELED`).
- Hızlı dünyada (`68e9803`, tek ağ, bekçi 2.5): araç çakılın ortasında (x 160.8) takıldı.
- Kök neden: kayıt (bag_gravel2), araca 0.4 m/s komut gidiyor, palet odometrisi de 0.4 m/s gösteriyor, gerçek hız 0; iki ayrı sürüşte aynı noktada (x 158.27). Dik yüzlü durağan kutu taşlar Gazebo palet modelini kilitliyor: temas normali hareketin tersine, palet itme üretemiyor. Konum doğru kaldı (GLIM, harita hatası ~0.1 m).
- Düzeltme (`6677152`): taşlar yarı gömük yuvarlak kubbeler (aynı tohum, aynı boy ve yerleşim; gerçek çakıl da yuvarlak ve gömüktür). Aynı sürüş çakılı 0.4 m/s'de durmadan geçti.
- `e8a94ce` keşfi: 4 koşunun 3'ü geçti. Kalan hata GLIM'in düz seyrek şeritteki doğruluğu: hareket yönünde sürekli 0.2–0.3 m geri kalma; dönüşlerde ve başta 0.8–1.3 m sıçramalar. Yalnız EKF: rms 0.37 m, en büyük 0.87 m.

GLIM ayarı, kayıt + tekrar oynatma (2026-12-01; tam şerit kaydı `bag_rough2`, her ayar 2 kez; gerçek konuma katı hizalı hata, m):

| Ayar (tek değişken) | rms (1 / 2) | p95 (1 / 2) | en büyük (1 / 2) |
|---|---|---|---|
| taban (mevcut) | 0.475 / 0.535 | 0.891 / 1.174 | 1.397 / 1.643 |
| `downsample_resolution` 0.15 | 0.481 / 0.448 | 0.949 / 0.859 | 1.461 / 1.436 |
| `random_downsample_target` 20000 | 0.502 / 0.502 | 0.946 / 0.916 | 1.453 / 1.477 |
| `registration_type` VGICP | 0.954 / 0.939 | 1.595 / 1.588 | 1.919 / 2.039 |
| `max_iterations` 16 | 0.764 / 0.474 | 1.269 / 0.862 | 1.837 / 1.583 |

- Sıklaştırma ve yineleme: **etkisiz** (fark, tabanın iki oynatması arasındaki oynamadan küçük).
- VGICP: açıkça kötü.
- GLIM ayarı değişmedi.
- **Sınır (sonradan bulundu):** tekrar oynatma betiği GLIM'i `lidar_timing` varsayılanıyla (`per_point`, nokta zamanları uydurulur) başlatıyordu. Canlı sim `frame` kullanıyor (Gazebo taraması anlık). Tablo canlı yapılandırmayı temsil etmez; canlı kaydın GLIM hatası daha düşük (rms 0.352). Betik düzeltildi (`lidar_timing:=frame`); karşılaştırma gerekirse yeniden yapılacak.
- Kısa vadeli gürültü: 0.5 s'lik adımlarda GLIM ile gerçek arasındaki fark rms 0.105 m (adım 0.2 m); EKF'de 2 s'de 0.03 m. Köprü çıkışına çevrimdışı alçak geçiren süzgeç (τ 2–10 s, hız terimli ve terimsiz): **etkisiz** (en büyük 1.39 → 1.29–1.56). Hata, onlarca saniye süren GLIM sapmalarından geliyor; süzgeç bunu gideremez.

`e8a94ce` keşif 5, koşu 1 düşüşünün nedeni (kilitlenme):

1. Dönüşte, başlangıca yaklaşırken GLIM 0.74 m'lik geçici bir sapma yaptı. Köprü bunu 20 güncelleme tutarlı gördü ve "kalıcı düzeltme" olarak kabul etti; harita hatası 0.17 → 0.91 m oldu.
2. GLIM birkaç saniye sonra geri döndü. Kabul edilen sapmadan 1.05–1.37 m uzaktı. Araç yanlış haritada önünü kapalı gördü ve durdu; yol alınmadığı için akla yatkınlık payı (0.5 m + 0.5 × yol) yetmedi ve bütün geri dönüşler reddedildi.
3. Araç 0.9 m hatayla kaldı, hedef `ABORTED`.

Düzeltme (bu commit, sayılı koşulardan sonra ayrıca ölçülecek): köprü kalıcı bir sıçramayı kabul edince bir önceki düzeltmeyi saklar. Sonraki 10 m sürüş içinde GLIM, sağlık sınırları (0.5 m, 0.17 rad) ve kayma payı içinde o düzeltmeye dönerse, köprü hız sınırıyla geri kayar (`returning()`, `return_window_m`).

- Sentetik sınama: eski kod 0.74 m hatada kalıyor, yeni kod 3.5 s'de doğruya dönüyor.
- `bag_rough2` üzerinde çevrimdışı köprü: değişmedi (rms 0.605 → 0.604, en büyük 1.386).
- Sayılı koşu planı: gece zinciri `e8a94ce` (A); ardından bu commit ile pürüz ×10 (B). Eşikler değişmedi.

Sayılı koşular A (2026-12-01 gece, `e8a94ce`; eşikler değişmedi): **6/10 `PASSED`** (R18 ölçütü ≥ 9 sağlanmadı).

| Ölçü | ortalama | p95 | en kötü |
|---|---|---|---|
| şerit sonu hedef hatası | 0.41 m | 0.76 m | 0.79 m |
| dönüş hedef hatası | 2.05 m | 9.23 m | 14.69 m |
| yamada geçilmez pay (pürüz / çakıl) | 0 / 0 | | |
| en büyük harita konum hatası | 1.03 m | 1.40 m | 1.45 m |
| en büyük eğim | 4.2° | | 4.7° |

- Yamalarda hiç sahte geçilmez hücre yok: zemin modeli tümsek ve taşı doğru sınıfladı.
- Düşüşler:
  - koşu 1, 5 ve 8 (dönüş): başlangıca yakın, dönüş taramasında sahte engel; araç sıkıştı (aşağıda kök neden);
  - koşu 6 ve 8 (gidiş): şerit sonunda GLIM hareket yönünde geri kaldı (0.79 ve 0.72 m > 0.6). Açık seyrek şeritte GLIM sınırı (yukarıda); gerçekte yanıt GNSS.

Sayılı A koşu 1 ve 5 düşüşü (2026-12-01 gece, `e8a94ce`): konum doğru (0.19 m), ama dönüşte haritada sahte engeller çıktı. Araç onlardan kaçarken şerit kenarına ya da başlangıç yakınında sıkıştı (`map gate`, "Collision Ahead").

Kök neden (çevrimdışı harita yeniden üretimi, `bag_rough2`, `map_projection` kayıtlı taramalar ve TF ile):

1. Sahte engel hücrelerinde birkaç taramanın dönüşleri gerçek zeminin 0.1–0.2 m altında. "En alçak zemin" oylaması bunları zemin sayıyor; gerçek yüzey 0.23 m yukarıda kalıp engel bandına giriyor.
2. Bu alçak dönüşler yer-temas yükseklik düzeltmesinden geliyor. Düzeltme, haritanın kendi düzelttiği zemine göre ölçüyor; pürüzlü zeminde palet tepelerde durduğu için her adımda küçük bir sapma birikiyor. Kusursuz konumla bile 28 m'de 0 → −0.12 m kaydı.
3. Canlı konumda buna GLIM yüksekliğinin −0.2 m kayması ekleniyor.
4. Eğim hatası değil: kusursuz konumda uzak zemin hatası 20 m'de p95 3.5 cm.

Düzeltme: zemin-çapalı yükseklik hizalaması (`ground_anchor_registration`). Her hücrenin yakın zemini ilk 3 taramada sabitlenir. Her tarama, sabit hücrelere göre ortanca farkın 0.3 katı kadar dikeyde kaydırılır. Yer-temas düzeltmesi kapatıldı.

Çevrimdışı karşılaştırma (geçilmez hücre; şerit içi pürüz / çakıl / bütün harita):

| Kayıt, poz | Yer-temas (eski) | Çapalı (yeni) |
|---|---|---|
| Pürüz şeridi, canlı poz | 62 / 0 / 684 | 0 / 0 / 437 |
| Pürüz şeridi, gerçek poz | 28 / 0 / 649 | 0 / 0 / 229 |
| Pürüz, gerçek poz + yapay kayma −0.01 m/m | 75 / 0 / 1289 | 0 / 0 / 250 |
| Dağ, gerçek poz (düzeltmesiz ideal: 1094) | 1125 | 1091 |
| Dağ, gerçek poz + yapay kayma −0.03 m/m | 1270 | 1080 |

- Gerçek pozla pürüz şeridinde kalan 229 hücre çevredeki ağaç ve kayalar.
- Dağda yeni yöntem ideale eşit; eskisi kaymada 176 hücre fazla.
- Sayılı koşu planı B (`99ff898`, A'dan sonra; eşikler ve sayılar koşudan önce sabit):
  - pürüz ×10, dağ ×10;
  - regresyon: eşleme ×10, eğim ×10, LiDAR'lı tarama ×10, çukur/hendek ×10 (EXP_ROBUST_001 ölçütleriyle).
- **Plan B değişikliği (2026-12-01 07:30, B'nin pürüz dışındaki hiçbir koşusu başlamadan):**
  - B pürüz ×10 tamamlanır.
  - B'nin kalanı (dağ ve regresyon) `3988d05` üzerinde koşulmaz. Neden: `088c7c6`, aracın altındaki hücreleri hiç geçilmez yayınlamıyor (EXP_ROBUST_004) ve bütün parkurların sürüşünü değiştiriyor; regresyon son aday kodda ölçülmeli.
  - Yerine sayılmayan 2 dağ teşhis koşusu (`088c7c6`; komut, plan ve maliyet haritası kaydı, ızgara dökümü, bellek izi). Neden: A'daki dağ düşüşleri (zirvede oyalanma, GLIM'in bellek tükenmesiyle ölmesi).
  - Ardından plan C, koşudan önce burada sabitlenecek.

Sayılı koşular B, pürüz (2026-12-01 sabah, `3988d05`: zemin-çapalı yükseklik + köprü geri dönüşü; eşikler değişmedi): **7/10 `PASSED`** (A: 6/10).

| Ölçü | A ortalama / en kötü | B ortalama / en kötü |
|---|---|---|
| şerit sonu hedef hatası | 0.41 / 0.79 m | 0.45 / 1.00 m |
| dönüş hedef hatası | 2.05 / 14.69 m | 0.38 / 0.63 m |
| yamada geçilmez pay (pürüz / çakıl) | 0 / 0 | 0 / 0 |
| en büyük harita konum hatası | 1.03 / 1.45 m | 1.01 / 1.50 m |

- Harita düzeltmesi doğrulandı: hiçbir koşuda sahte engel ya da sıkışma yok, dönüş en kötü 14.69 → 0.63 m.
- Üç düşüşün üçü de yalnız konum: şerit sonunda 0.63 ve 1.00 m (koşu 3, 7), dönüşte 0.63 m (koşu 9). Harita konum hatası sürüşte 0.5–1.5 m'ye çıkıyor, durunca 0.1–0.2 m'ye iniyor.
- Gecikme değil: `bag_rough2`'de GLIM adımlarını gerçeğe −0.6…+0.2 s kaydırmak hiçbir şeyi değiştirmedi. 0.2 m'lik adımda GLIM'in gürültüsü rms 0.1 m. Hata, seyrek şeritte LiDAR eşleşmesinin hareket yönünde zayıf kalmasından birikiyor.
- Sonuç: pürüz şeridinde ≥9/10 bugünkü konum mimarisiyle (yalnız LiDAR + IMU + palet odometrisi) erişilemiyor. Yanıt GNSS'nin konuma katılması (`map -> odom` sahipliği değişir, ADR gerekir; `docs/05_autonomy/localization_sensor_fusion.md`). Karar Oğuzhan'da.
- `~/ika_r18_runs/b_mountain` yalnız durdurulan B'nin yarım kalmış ilk koşusu; sayılmaz.

Keşif `0624768` (ROS 1.5.0: `base_footprint` + GNSS kayma sınırı; sayılmaz, 2026-12-01 öğle):

- Pürüz 2/2: şerit sonu 0.11 ve 0.47 m, dönüş 0.25 ve 0.06 m. GNSS hizalaması 10.0–10.2 m yoldan sonra kuruldu (dönüş −0.1 / −0.3°); hizalamadan sonra harita konum hatası 0.03–0.4 m (önce 0.6–1.5 m).
- Z6 düzlük 1/1 (köşe 0–0.54 m). GNSS hizalanmadı: GLIM dejenere olduğu için köprü GLIM pozu biriktirmiyor (açık iyileştirme: dejenere sürüşte yalnız GNSS).
- Dağ 1/1: 181 s, zirve 0.42 m, dönüş 0.34 m. Bedel: GLIM'in zaten iyi olduğu dağda GNSS (σ 0.5 m beyaz, RTK'sız yer tutucu) harita hatasını zirvede 0.02–0.05'ten 0.17–0.19 m'ye çıkardı.
- Denenen ve geri alınan: GNSS ötelemesinin hızını GLIM gözlenebilirliğine bağlamak. Çakıl yamasında gözlenebilirlik yüksek (20–56) ama GLIM yine kayıyor; çevrimdışı pürüz rms 0.26 → 0.31 m kötüleşti. Öteleme hızı taraması 0.02/0.03/0.05/0.1/0.2: 0.05 en iyi.

**Sayılı plan C** (2026-12-01 11:30, koşulardan önce sabit; aday `0624768`; `ika-r8`, her koşudan önce yeniden başlatma; eşikler her testin kendi dosyasında, değişmedi; R18 ölçütü ≥ 9/10, düzlük 5/5):

| Test | Sayı | Kayıt |
|---|---|---|
| `test_sim_terrain_rough` | 10 | EXP_ROBUST_003 |
| `test_sim_terrain_grass` | 10 | EXP_ROBUST_004 |
| `test_sim_terrain_slippery` | 10 | EXP_ROBUST_005 |
| `test_sim_terrain_plain` (bekçi açık) | 5 | EXP_ROBUST_002 |
| `test_sim_terrain_mountain` | 10 | EXP_ROBUST_002 (EXP_ROBUST_001 ölçütü) |
| `test_sim_mapping`, `test_sim_terrain_slopes`, `test_sim_survey_lidar`, `test_sim_terrain_negative` | 10'ar | EXP_ROBUST_001 ölçütleriyle regresyon |

- Bir koşu düşerse kök neden kayda yazılır; kod değişirse etkilenen testler yeni adayla baştan 10 koşulur.
- `test_sim_survey` ×10 (koşu başına ~77 dk) ayrı karar: C'den sonra.

Sayılı C pürüz (`0624768`, ROS 1.5.0): **8/10 `PASSED`** (A 6/10, B 7/10).

| Ölçü | ortalama | p95 | en kötü |
|---|---|---|---|
| şerit sonu hedef hatası | 0.29 m | 0.53 m | 0.65 m |
| dönüş hedef hatası | 0.29 m | 0.55 m | 0.65 m |
| yamada geçilmez pay | 0 / 0 | | |
| en büyük harita konum hatası | 0.92 m | 1.24 m | 1.31 m |

- Koşu 6: dönüşün son metrelerinde GLIM hatası hızla büyüdü, GNSS ötelemesi (τ ~4–5 s) yetişemedi (0.65 m).
- Koşu 9: GNSS hizalaması kendi hatasını doğruladı (yan 0.6 m) → `6a1509a`.

**Plan C2** (2026-12-01 12:40, C'nin pürüz dışındaki hiçbir koşusu başlamadan):

- C pürüz koşu 9'da yeni bir kök neden: GNSS hizalaması yalnız 10 m'den kurulup ~0.6° yanlış çıktı; yeniden hizalamalar düzeltilmiş konumlara yapıldığı için bu hata kendini doğruladı ve şerit sonunda 0.6 m yan hataya yol açtı.
- Düzeltme `6a1509a`: hizalama GLIM'in kendi konumlarına yapılır. Çevrimdışı, 6 sentetik GNSS tohumu: en kötü rms 0.44 → 0.27 m.
- **C2 değişikliği (17:27):** `test_sim_mapping` ilk koşuda düştü: test `/tf` yayıncı kümesini 1.4.0'a göre sabit tutuyordu, ROS 1.5.0'ın `base_footprint_publisher`'ı yoktu (sözleşme güncellemesinde atlanan test). Ürün kodu değişmedi; yalnız `test_sim_mapping.py` ve `test_sim_localization.py` kümesi güncellendi (bir sonraki commit). Eşleme aşaması durduruldu (koşu 1 sayılmaz), C2 eğim, tarama ve çukurla sürer; eşleme ×10 test düzeltmesiyle en sonda koşulur.
- **C2 değişikliği (19:16):** `test_sim_survey_lidar` ilk koşuda açılışta düştü: tarama grafiği 33 süreç + test düğümü; CycloneDDS katılımcı sınırı 32 ve `survey_manager` "rmw handle is invalid" verdi (ROS 1.5.0'ın eklediği süreç). Düzeltme `b788e51`: `MaxAutoParticipantIndex` 32 → 64. Tarama aşaması durduruldu (koşu 1 sayılmaz). Konteyner ortak dosyayı ana çalışma kopyasından okuyor (başka oturumun dalı); bu koşularda `CYCLONEDDS_URI` aday ağacındaki dosyaya yönlendirilir. Eşleme ×10 ve tarama ×10 `b788e51` ile en sonda; ardından duman takımı ×1 (ROS 1.5.0 regresyonu, sayılmaz). Ürün kodu `6a1509a` ile aynı; yalnız test kümeleri ve DDS ayarı.
- **C2 duraklatıldı (2026-12-01 19:50, Oğuzhan bilgisayarı kapatıyor):** çukur/hendek 1/10 geçti (koşu 1, 1164 s); süren koşu 2 sayılmaz. Kalan, aynı aday ve eşiklerle: çukur/hendek 9 koşu (`6a1509a` = `b788e51` ürün kodu), eşleme ×10, tarama ×10 (`b788e51`, `CYCLONEDDS_URI` aday ağacına), duman takımı ×1. Geçici betikler ve kayıtlar `~/ika_r18_runs/scratch_backup_2026-12-01`'de.
- GNSS her parkurda etkin olduğu için C'nin kalanı `0624768` üzerinde koşulmaz. C pürüz ×10 tamamlanır ve kayda geçer. **C2** aynı listeyi, aynı sayı ve eşiklerle `6a1509a` üzerinde koşar (`~/ika_r18_runs/c2_*`).

Sayılı C2 pürüz (`6a1509a`; 2026-12-01 12:41–13:58): **10/10 `PASSED`** — R18 ölçütü sağlandı.

| Ölçü | ortalama | p95 | en kötü |
|---|---|---|---|
| şerit sonu hedef hatası | 0.24 m | 0.42 m | 0.43 m |
| dönüş hedef hatası | 0.25 m | 0.44 m | 0.46 m |
| yamada geçilmez pay (pürüz / çakıl) | 0 / 0 | | |
| en büyük harita konum hatası | 0.90 m | 1.20 m | 1.33 m |

- En büyük harita hatası hâlâ GNSS hizalamasından önceki ilk 10 m'de (GLIM tek başına).
- Seyir: A 6/10 → B 7/10 (çapalı yükseklik) → C 8/10 (ROS 1.5.0) → C2 10/10 (GNSS hizalaması GLIM'e).

## Yorum

## Karar

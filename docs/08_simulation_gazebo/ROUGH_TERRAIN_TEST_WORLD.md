# Zorlu Arazi Test Dünyası (Gazebo)

Durum: Canonical tasarım (2026-11-24, ADR "R16 Zorlu Arazi Kapsamı"). Gerçek bir test alanının ölçümü değildir; genel "dağlık, taşlık, eğimli arazi" varsayımıdır. Gereksinimler: [ROUGH_TERRAIN_AUTONOMY.md](../05_autonomy/ROUGH_TERRAIN_AUTONOMY.md).

## 1. Amaç

Tek bir dünyada, her tehlikeyi bilinen gerçek geometriyle barındıran ve testlerin ölçebildiği bir parkur:

- **Aynı dünyada birden çok parkur:** her test kendi başlangıç noktasından kendi parkuruna gider. Parkurlar birbirini görmeyecek kadar ayrıdır (LiDAR erimi 20 m).
- **Gerçek geometri kaydı:** her tehlikenin poligonu, yüksekliği ve türü bir manifest dosyasında (`config/rough_terrain.yaml`, üretici betik çıktısıyla birlikte) durur. Testler oradan okur.
- **Belirlenimci:** tohumlu üretim. Aynı sürüm her makinede aynı dünyayı verir.
- **Regresyon:** mevcut `ika_survey_field` (düz zemin) kalır; R13/R14/R12 testleri onda koşmaya devam eder.

## 2. Parkurlar

Boyutlar ilk sürüm için simülasyon yer tutucusudur. Manifestte sürümlenir.

| Parkur | İçerik | Sınadığı gereksinim |
| --- | --- | --- |
| P1 Eğim merdiveni | 5°, 10°, 15°, 20°, 25°, 30°, 35° düz rampalar; her biri gir–tırman–in–çık | RT-1, RT-2, RT-10 |
| P2 Yan eğim | eğim boyunca giden yol (araç yana yatar); iki açı | RT-2, RT-5 |
| P3 Dağ sırtı ve vadi | yükseklik haritası (dağlık): sırt, eyer, vadi tabanı; ölçeklenmiş doğal eğimler | RT-1, RT-2, RT-9, RT-10 |
| P4 Çukur ve hendek | aracın düşeceği derinlikte kare çukur; aracın boyundan geniş hendek; dar (aşılabilir) oluk | RT-3, RT-7 |
| P5 Uçurum kenarı | yüksek bir platform; bir yanı dik düşüş (uçurum), hedef düşüşün ötesinde | RT-3, RT-4 |
| P6 Merdiven | sahanlıklı merdiven, bir yanı açık (boşluk), bir yanı duvarlı; çıkış ve iniş | RT-6, RT-3 |
| P7 Basamaklar | aşılabilir ve aşılamaz iki kaldırım yüksekliği | RT-7 |
| P8 Taşlık | sık kaya alanı (çakıl, orta, büyük); dar geçit | RT-8 |
| P9 Eğimli tarama alanı | 10°–15° yamaçta tarama poligonu; içinde bir çukur ve sentetik inert hedef | RT-9 |

## 3. Fizik doğruluğu

Önceki dünyada fizik zemini düzdü. Bu dünyada **çarpışma geometrisi görselle aynı** olmalıdır:

- **Rampa, platform, çukur, merdiven:** basit kutu ve prizma çarpışmaları (DART için en sağlamı).
- **Dağlık arazi:** `<heightmap>` ya da üçgen ağ (mesh) çarpışması. Hangisinin DART + TrackedVehicle ile çalıştığı Aşama 0 denemesinde ölçülür. Gazebo örneği yükseklik haritasını hem `<collision>` hem `<visual>`'a koyar ([Gazebo heightmap](https://gazebosim.org/api/sim/10/heightmap_dem.html)).
- **Paletli araç:** Fortress `TrackedVehicle` (DART 6.13 temas yüzeyi, ADR 2026-10-28). Eğimde ve basamakta davranışı doğrulanmadı; Aşama 0'ın konusu budur.

### Aşama 0 denemesi (EXP_TERRAIN_001)

Ölçülecekler, her biri 3 tekrar, eşikler koşudan önce:

1. Paletli araç 5°–35° rampaları tırmanabiliyor mu? Kayma (komut − gerçek hız), en büyük pitch, durunca geri kayma.
2. Yükseklik haritası ve mesh çarpışması DART'ta çalışıyor mu? Araç içinden düşmüyor ve titremiyor mu?
3. Basamak ve merdiven: palet ön yüksekliğine göre neyi aşıyor?
4. Gerçek zaman oranı (RTF) maliyeti: yeni dünya + LiDAR + GLIM.

Sonuç değerleri araç sınırlarının simülasyon yer tutucusu olur; gerçek değer yerine geçmez.

## 4. Gerçek geometri manifesti

Her tehlike için tür (`slope`, `side_slope`, `pit`, `trench`, `cliff_edge`, `stair`, `stair_open_side`, `step`, `rock_field`), `map`/dünya poligonu, yükseklik ya da derinlik ve parkur kimliği. Testler gövde ayak izini bu poligonlarla karşılaştırır. Başlangıç noktaları da manifesttedir; `map` başlangıçta `base_link`'e bağlıdır (EXP_SLAM_004), test bunu dikkate alır.

## 4.1 Dünya kuralları (deneylerden)

- **Dikey özellik bulunmalı.** Konum kestirimi (GLIM) zemin bandını eşleştirmede kullanmaz. 20 m içinde dikey yüzey yoksa takip çöker (EXP_TERRAIN_002 r1). Dünya tohumlu ağaç ve kaya serpiştirir, parkurlardan 2.5 m uzakta.
- **Çarpışma yüzeyleri (mesh) köşe normalleri içermeli.** Aksi halde DART + ODE çöker (EXP_TERRAIN_001 deneme 0).
- **Büyük yapılar az ve büyük kutudan kurulmalı.** 1 m şeritlerin birleşimleri LiDAR'a sahte alçak dönüşler verdi (r10/r11).
- **Rota ve hedeflere yakın rastgele engel konmaz.** Düzlük kayaları sabit noktalarda (r2).
- Uygulama: `rover_simulation/config/rough_terrain.yaml` → `scripts/generate_rough_terrain.py` (derlemede) → `worlds/rough_terrain.sdf` + `config/rough_terrain_manifest.yaml`. Şimdilik P1 (eğimler), P4/P5 (düzlük: çukur, hendek, uçurum, erişim rampası), P6 (merdiven, açık yan + duvar), P7 (basamaklar), P8 (kayalık) var. P2/P3/P9 (3B yüzeyli dağ, yan eğim, eğimli tarama) sırada.
- **Dokulu kopya (R17 renk gösterimi, 2026-12-07):** `--textured` ile aynı yapılandırmadan `worlds/rough_terrain_textured.sdf` üretilir. Her yüzeyde mat, yordamsal doku vardır (`scripts/sim_textures.py`). Geometri ve manifest aynıdır; modelleri `tex_` ön ekiyle ayrı kurulur.
  - Testler dokusuz `rough_terrain.sdf` ile koşar. Dokulu dünya ile çukur ×5 serisinde iki eşik altı mesafe görüldü (EXP_COLOR_017 K6); sebebi gösterilmedi.
  - Dokular yalnız görünüştür; hiçbir zemini güvenli göstermez.

## 5. Yürütme

- Dünya üretici betikle (`rover_simulation/scripts`) yapılandırmadan üretilir. Elle düzenlenmiş büyük SDF tutulmaz.
- `sim.launch.py` dünya argümanı ve parkur başlangıç noktası seçimi.
- Her parkurun kendi launch testi (`rover_bringup/test/test_sim_terrain_*.py`) ve `scripts/run_sim_acceptance.sh` içinde ayrı bir `terrain` paketi.

Simülasyondur. Gerçek zemin, kaya kayması ve palet aşınması modellenmez; güvenlik kanıtı değildir.

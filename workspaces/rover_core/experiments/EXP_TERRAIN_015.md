# EXP_TERRAIN_015 — Hendek şeridinin duvarlarına direkler: koridorda konum kaymasın (dünya v0.11)

## Deney Başlığı

Oğuzhan Elmas, 2026-12-03 akşam (gece boyunca onaysız çalışma talimatı): "çukuru da aynı şekilde ... tank hemen afallayıp hareket edemiyor."

### Kanıt (değişiklikten önce)

EXP_TERRAIN_014 hendek koşusu 1 (`~/ika_r18_runs/night/t014/test_sim_terrain_ditch/1.log`):

- **"Yaklaşıp bak" çalıştı.** Araç hendeği geçti, çukurun kenarına geldi, inişi gördü ve çukura indi (x 150.9, iniş yüzeyinde).
- **Orada konum bozuldu.** Duvarlı şerit düz bir koridor: iki düz duvar, düz güverteler.
  - GLIM koridor boyunca kaydı. `lio_map_bridge` düzeltmeyi uzun süre reddetti (7.2–7.6 m).
  - Sonra "accepting a persistent map -> odom correction (7.19 m)" ile kabul etti. Kabul şartı tutarlılık + yol ile büyüyen makullük sınırı; ~14 m yolda 7.19 m sınırın içinde kaldı.
  - Harita aracı 7.6 m geride sandı. Araç çukurda takıldı (`ABORTED`, harita kapısı dönüşü kesti).
- GLIM dejenerasyon kapısı bu koşuda tetiklenmedi.
- EXP_TERRAIN_013 koşu 1'de de aynı kayma vardı (reddedilen düzeltme 9 m'ye çıktı, orada kabul edilmedi).

Sebep, EXP_TERRAIN_012'de dolaşmayı önlemek için eklenen duvarlar. Gerçek bir hendeğin yanında böyle bir koridor yok; ana alanda yer tutucu ağaçlar ve kayalar bu işi görüyor (`scatter`). Hendek şeridi serpinti alanının dışında.

## Değişiklik (tek değişken: duvar üstü direkler, dünya v0.11)

- `rough_terrain.yaml` `ditch_field.enclosure.posts: {seed: 20261204, size_m: 0.25, spacing_m: [0.8, 2.0], height_m: [0.3, 0.9]}`.
- Direkler yan duvarların üstünde, şeridin dışında. Aralıklar ve yükseklikler tohumlu, düzensiz; 30 direk.
- Başka hiçbir nesne değişmedi. Birim testi: bayt bayt aynı, direkler şerit dışında, duvar üstünde (14/14, 07:38).
- Taban: EXP_TERRAIN_014 adayı (`feature/approach-look` `8ebee2e`: köprü 0.6 m + iniş 0.4 m, yaklaşma 10 m, 27° tabanı).

**Mayın kuralı:** çukur, hendek ve güverte yalnız arazi şeklidir; "geçilebilir" yalnız hareket iznidir.

## Hipotez ve kabul ölçütleri

Koşudan önce sabit (2026-12-04 07:39). Koşu sonrası değişmez. Test dosyalarındaki eşikler değişmedi.

1. `rover_simulation` dünya birim testleri 14/14.
2. `test_sim_terrain_ditch` ×5: **≥ 4/5 `PASSED`** (a) hedefe, b) geri; `SUCCEEDED`, gerçek konumla ≤ 0.6 m).
3. `test_sim_terrain_negative` ×3: **3/3 `PASSED`** ve her koşuda:
   - gövde izi çukur / hendekte 0 örnek;
   - çukura en yakın `base_link` **≥ 1.0 m**.
4. `test_sim_terrain_slopes` ×1: `PASSED`.
5. Bilgi amaçlı: hendek koşularında en büyük konum hatası, "accepting a persistent" satırları, ön durdurma satırları (EXP_TERRAIN_014 tanı koşusunda hendeğin üstünde 97 kez tetiklendi).

Sıra: 2 → 3 → 4. Ölçüt 2 tutamaz hale gelirse seri orada kesilir.

Düşerse:

- ölçüt 2 düşerse köprü ve yaklaşma benimsenmez; günlükten hendek, çukur, konum, ön durdurma ayrılır;
- ölçüt 3 ya da 4 düşerse köprü ve yaklaşma benimsenmez. Direkler yalnız test dünyası, yine de kalabilir.

Süre yetmezse seri kısa kesilir, kaç koşu yapıldığı yazılır; kesik seri kabul sayılmaz.

## Ortam

- Experiment ID: EXP_TERRAIN_015
- Tarih: 2026-12-04 sabah –
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas (gece onaysız çalışma talimatı)
- Dal: `feature/ditch-posts` (`feature/approach-look` üstüne). Dünya derleme sırasında üretilir: koşudan önce `colcon build --packages-select rover_simulation rover_bringup` (Gazebo kapalıyken).
- Fiziksel donanım: yok.

## Sonuçlar

`~/ika_r18_runs/night/t015`, r12 `90be7b9`, dünya v0.11 (30 direk, 07:40'ta derlendi).

### Ölçüt 1: dünya testleri

14/14.

### Ölçüt 2: hendek ×5 — **2 koşuda 0/2, seri kesildi** (07:48)

| Koşu | a) hedefe | b) geri | En büyük konum hatası | Not |
|---|---|---|---|---|
| 1 | `ABORTED`, 9.54 m; x 146.54 (hendeğin hemen ötesi) | `ABORTED` | 0.14 m | Kalıcı düzeltme kabulü 0, ön durdurma 0, yaklaşma yol verdi. Kontrolcü 219 kez "collision ahead": EXP_TERRAIN_016'nın hayalet engel tablosu. |
| 2 | **`SUCCEEDED`, 0.22 m** | `ABORTED`, C güvertesinde (x 155.35), başlangıca 18.35 m | 0.99 m | Bu gecenin ilk tam a): hendek + çukur (en büyük yunuslama 20.8°, devrilme bekçisi uyarı 20°). Dönüşte ayrıntı aşağıda. |

Koşu 2'nin dönüşü:

- çukurun içinde GLIM dejenere oldu (gözlenebilirlik 1.0 < 1.0), köprü 2.6 m ölü hesapla tuttu;
- sonra "accepting a persistent map -> odom correction (1.05 m)": harita ~1 m kaydı;
- C tarafından çukurun inişi uzaktan yine gölge. Başlangıç 18 m ötede, 10 m'lik yaklaşma karesinde ulaşılabilir hücre yok ("failed with tolerance 10.00"); araç C güvertesinde kaldı.

Ölçüt 3–4 koşulmadı.

### Karar

- Ölçüt düştü; köprü + yaklaşma bu dünyada benimsenmedi.
- Direkler koridor kaymasını azalttı: kalıcı büyük düzeltme yok (014 koşu 1: 7.19 m). Ama çukurun içinde dejenerasyon sürüyor.
- Asıl düşüren hayalet engel (koşu 1). EXP_TERRAIN_016 bunu sınıyor (aynı taban + tarama ±60°, sonsuz ışın siler).
- Yeni açık bulgu: geri dönüşte yaklaşma karesi (10 m) yine kısa kalıyor. Hedef ile araç arasında görünmeyen bir iniş varsa, "hedefe en yakın" yerine "araçtan hedefe doğru en ileri" nokta gerekir.

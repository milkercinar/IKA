# EXP_COLOR_019: Çukur ve hendek üstündeki sahte renk "derisi" — boş alan oyma

## Deney Başlığı

Sahibin 2026-12-12 ~10:10 talimatı: "bizim alanımızın en iyi versiyonuna ulaşacağız. bu hem renklendirme hem de otonomi için geçerli ... her senaryoyu test et, gerekirse ss al ve incele. sonra düzelt".

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-12.
- Mod: `SIMULATION_ONLY`. Renk görünüştür. Hiçbir zemin güvenli, temiz ya da mayınsız sayılmaz. Bir vokselin silinmesi geçilebilirlik ya da güvenlik bilgisi değildir.
- `/sim/r17/*` yalnız sim gösterim konularıdır; kontrat değişmez.
- Dokunulmayan: `rover_perception/colorizer_node.py`, İlker ve Zeynep'in kodu, güvenlik zinciri, test dünyası.

## Teşhis (keşif, 2026-12-12 10:30–11:27; `~/ika_r18_runs/colorbest`)

1. **Sahte deri.**
   - EXP_COLOR_017 kaydının (`data_tex`) haritasında platodaki çukur (map x 2–4, y −7…−5) ve hendek (x 9–10, y −5…3) üstünde, plato yüksekliğinde renkli voksel tabakası var: `skin_in_hazard_top` 7250 voksel.
   - Görüntüde çukur ve hendek bantlı bir kapakla örtülü görünüyor (`base_views/pit.png`, `trench.png`).
2. **Sebep.**
   - Uzak taramalarda halkalar çukuru atlıyor ve tarama ağı onu üst seviyede köprülüyor.
   - `VoxelMap` yalnız biriktiriyor, hiçbir şey silmiyor. Yakın tarama içeri baksa bile uzak taramanın çizdiği deri kalıyor.
3. **Keşif taramaları (sayılmaz, yalnız `data_tex`).** Sonuçlar `sweep1–3.out` dosyalarında.

   | Koşu | Ne denendi | Sonuç |
   |---|---|---|
   | `s_e10`, `s_e05`, `s_e3` | Ağ kenar eşikleri | Deriyi yalnız %3–10 azaltıyor |
   | `c_round` | Oyma, en yakın ışın testi | Düz zemini de siliyordu (151 k silme) |
   | `c_brk` | Oyma, 4 ışın testi | Deri 7250 → 3232 |
   | `c_libnv` | Oyma, paket kodu, void yok | Silinen yerler uzak taramalarca yeniden çiziliyordu: deri 3485 |
   | `c_lib` | Oyma, paket kodu, void ile | Deri 7250 → 2246. Kenardan 0.3 m'den içeride 1900 → 83. K1 0.515 → 0.515, K3 0.9716 → 0.9715, gökyüzü aynı. Plato zemininin 10 cm hücrelerinden kayıp 0 |

4. **Görüntüler (aynı açı, taban → aday).**
   - `cmp_pit.png` ve `cmp_trench.png`: çukur ve hendek açık, duvarları görünüyor.
   - `cmp_oblique.png` ve `cmp_edge.png`: ağaç, kaya ve gövdeler aynı.
   - Kalan deri kenarın 20 cm içinde. Bu bölge kenar üçgenlerinin taşması; ayrı bir iş.

## Aday ve ön kayıt (2026-12-12 11:28, sayılan veri görülmeden önce sabit; sonra değişmez)

**Değişiklik:** dal `feature/color-carve-019`, aday `b860fec` (`origin/develop` `f2f6900` üstünde).
- Yeni `rover_colorization/carve.py`:
  - `scan_layout`: halka yükseklikleri ve sütun açısı taramadan çıkarılır.
  - `passed_through`: bir voksel, yönünü çevreleyen 2 halka × 2 sütun ışının **hepsi** ondan en az (0.15 + 0.03·menzil) m öteye çarptıysa "içinden geçildi" sayılır. Dönüşü olmayan ışın kanıt sayılmaz.
- `r17_live_colorize.py VoxelMap.carve`:
  - LiDAR'a `--carve-radius` 10 m içindeki vokseller sınanır.
  - `--carve-min-free` 2 taramada içinden geçilen voksel silinir.
  - Silinen anahtar hatırlanır (void), uzak tarama onu yeniden ekleyemez.
  - `--carve-radius 0` oymayı kapatır.
- Birim testleri: `test/test_carve.py` (6 test; paket 43/43).

**Sayılan veri: bekletilmiş ikinci kayıt** `~/ika_r18_runs/color017/data_rec`.
- EXP_COLOR_017 canlı kaydı: 308 tarama, dokulu dünya, aynı plato başlangıcı.
- Keşif ve ayar yalnız `data_tex` ile yapıldı. `data_rec` bu deneyde henüz hiç oynatılmadı.

**Koşu:**
- `colorbest/tools/replay.py`, `pkg` yolu, canlı ayarlar (`map_max_range` 30, `map_max_range_level` 25, erode 2, ağırlık `pkg`), `--every 2`, TF pozu, `R17_WT=IKA-wt-r12` (`b860fec`).
- Taban: aynı ayarlar, oyma yok (`r_base`).
- Aday: `"carve": {"radius": 10, "min_free": 2, "lib": true, "void": true}` (`r_carve`). Bu yol paketteki `carve.passed_through` ve `scan_layout`'u kullanır; silme ve void mantığı `VoxelMap.carve` ile aynıdır.
- Değerlendirme: `colorbest/eval019.py r_base r_carve`. Betik ön kayıtla birlikte sabitlendi; `eval_rim.py` + `evalmap.py`'yi kullanır.

**Ölçütler:**

| Kod | Ölçüt | Eşik |
|---|---|---|
| C1 (asıl) | Çukur/hendek ayak izinde, kenardan 0.3 m'den içeride, plato seviyesinde (±5 cm) voksel sayısı | ≤ 0.25 × taban |
| C2 | `skin_in_hazard_top` (ayak izinin tamamı) | ≤ 0.6 × taban |
| C3 | K1 doku korelasyonu | ≥ taban − 0.01 |
| C4 | K2 gökyüzü payı | ≤ %0.01 ve ≤ taban + %0.002 |
| C5 | K3 kapsama | ≥ taban − 0.005 |
| C6 | L4 sahte yüzey payı | ≤ taban + %0.1 |
| C7 | Plato zemininde, tehlikelerin 0.5 m dışında, tabanda renkli olan 10 cm hücrelerden adayda kaybolanların payı | ≤ %0.5 |
| C8 (canlı) | Sürüm listesi bittikten sonra Gazebo'da canlı gösterim (`r17_live_eval.sh` ya da gösterim düzeni, varsayılan argümanlar) | Tarama başına süre medyanı ≤ 4 s (EXP_COLOR_017 K4); harita 3 M sınırına ulaşmaz; RViz'de çukur ve hendek ekran görüntüsü alınır ve incelenir |
| C9 | `rover_colorization` birim testleri | Hepsi geçer |

**Karar kuralı:**
- C1–C7 ve C9 geçerse ve C8 geçerse aday `develop`'a alınır.
- C8 Gazebo meşgul olduğu için sonra koşulur. C8 bitmeden `develop`'a alınmaz.
- Bir ölçüt düşerse alınmaz; sonuç olduğu gibi yazılır.
- Altyapı kuralı: oynatma çökerse (bağımsız hata) bir kez yeniden koşulur. OOM bağımsız sayılmaz.

**Test etkisi:**
- Değişiklik yalnız sim gösterim renklendiricisinde (`r17_live_colorize.py`).
- Navigasyon, harita ve güvenlik zinciri bu kodu kullanmaz. Standart regresyon gerekmez.

## Sonuç — çevrimdışı kısım (2026-12-12 11:41): C1–C7 ve C9 **geçti**; C8 (canlı) bekliyor

Koşu: `~/ika_r18_runs/colorbest/exp019.sh`, 11:29:41–11:40:42, `R17_WT` = `b860fec`, veri `data_rec` (153 tarama oynatıldı). Taban `r_base` 623 s, aday `r_carve` 641 s; 20 776 voksel silindi. Çökme yok, yeniden koşu yok.

| Ölçüt | Taban | Aday | Eşik | Durum |
|---|---|---|---|---|
| C1 kenardan 0.3 m içeride deri | 2432 | 383 (×0.16) | ≤ ×0.25 | geçti |
| C2 `skin_in_hazard_top` | 7051 | 2430 (×0.34) | ≤ ×0.6 | geçti |
| C3 K1 doku korelasyonu | 0.582 | 0.576 | ≥ taban − 0.01 | geçti |
| C4 K2 gökyüzü payı | %0.003 | %0.003 | ≤ %0.01 ve ≤ taban + %0.002 | geçti |
| C5 K3 kapsama | 0.9712 | 0.9712 | ≥ taban − 0.005 | geçti |
| C6 L4 sahte yüzey payı | %0.000 | %0.000 | ≤ taban + %0.1 | geçti |
| C7 kaybolan zemin hücresi payı | | 0 / 13 609 | ≤ %0.5 | geçti |
| C9 birim testleri | | 43/43 | hepsi | geçti |
| C8 canlı | | | | sürüm listesi bitince |

Görüntüler (`colorbest/rcmp_*.png`, taban | aday, aynı açı):
- Çukurun üstündeki bantlı kapak kalktı; duvarlar ve içi görünüyor.
- Plato, ağaçlar ve kayalar değişmedi.
- Kalan deri kenar şeridinde (kenar üçgeni taşması). Ayrı keşif konusu.

Bilgi: K1'in mutlak değeri bu kayıtta 0.58 (`data_tex` 0.515). Ölçüt yalnız göreli kullanılıyor.

Karar kuralı gereği C8 bitmeden `develop`'a alınmaz.

## Karar (2026-12-12 12:01): aday `b860fec` **alınmadı**; yerine EXP_COLOR_020

- Sonuç görüntülerini incelerken (C8'in "ekran görüntüsü alınır ve incelenir" kısmı, çevrimdışı haritalarda) ölçütlerin yakalamadığı yeni bir kusur görüldü (`rcmp_topzoom.png`, `cmp3.png` orta sütun).
- **Kusur:** plato zemininde çukura doğru uzanan açık renkli ince çizgiler.
- **Sebep:** çukura bakan ışınlar düz zemini çok yatık açıyla sıyırıyor. Zeminin gürültülü üst voksel katmanı "içinden geçildi" sayılıp siliniyor. Alttaki katmanın rengi daha soluk.
- **Ölçüm** (sonradan eklenen `streak.py`): zemin hücrelerinin %1.6'sında (`data_tex`) ve %2.6'sında (`data_rec`) üst renk 8 birimden fazla değişti. C7 hücre kaybını ölçtüğü için bunu görmedi.
- Ön kayıtlı C1–C7 ve C9 sonucu olduğu gibi kalır. Aday görünür bir kusur getirdiği için `develop`'a alınmaz. C8 bu aday için koşulmayacak.
- **Düzeltme ve yeni aday:** altında voksel olan voksel silinmez (EXP_COLOR_020).

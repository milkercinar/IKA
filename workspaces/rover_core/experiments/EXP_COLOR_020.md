# EXP_COLOR_020: Boş alan oyma + yüzey katmanı koruması

## Deney Başlığı

EXP_COLOR_019'un devamı. Sahibin 2026-12-12 ~10:10 talimatı: "her senaryoyu test et, gerekirse ss al ve incele. sonra düzelt".

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-12.
- Mod: `SIMULATION_ONLY`. Renk görünüştür. Hiçbir zemin güvenli, temiz ya da mayınsız sayılmaz. Silinen voksel geçilebilirlik bilgisi değildir.
- `/sim/r17/*` yalnız sim gösterim konularıdır; kontrat değişmez.
- Dokunulmayan: `colorizer_node.py`, İlker ve Zeynep'in kodu, güvenlik zinciri, test dünyası.

## Keşif (sayılmaz, yalnız `data_tex`; 11:43–11:59)

EXP_COLOR_019 adayı zeminde çizgi bıraktı (bkz. EXP_COLOR_019 Karar). Yeni kural: silinecek bir vokselin 1 voksel altında map vokseli varsa o voksel bir yüzeyin katmanıdır ve silinmez. Çukur üstündeki derinin altı boştur (çukur ≥ 0.5 m derin), o yine silinir.

| Koşu | İç deri (C1) | Toplam deri (C2) | Çizgi hücresi (>8) | K1 | K3 |
|---|---|---|---|---|---|
| `s_base` | 1900 | 7250 | — | 0.515 | 0.9716 |
| `c_lib` (EXP_COLOR_019 adayı) | 83 | 2246 | %1.64 | 0.515 | 0.9715 |
| `c_sup2` (2 voksel altı) | 288 | 4192 | %0 | 0.515 | 0.9715 |
| `c_sup1` (1 voksel altı) | 183 | 3988 | %0 | 0.515 | 0.9715 |
| `c_e10` / `c_e15` (oyma + sıkı ağ kenarı) | 82 / 83 | 2233 / 2223 | | 0.508 / 0.513 | 0.9693 / 0.9706 |

- Ağ kenarı eşiği deriyi azaltmıyor, K1 ve K3'ü düşürüyor; aday dışı.
- Görüntü (`colorbest/cmp3.png`, taban | 019 | 020): çukur ve hendek açık, zeminde çizgi yok, hendek önündeki yakın zemindeki delikler de yok.
- Toplam deri (C2) 019'dan yüksek: kenar şeridindeki iki katlı deri ve duvar üstü korunuyor. Asıl ölçüt iç deri.

## Aday ve ön kayıt (2026-12-12 12:01, sayılan veri görülmeden önce sabit; sonra değişmez)

**Değişiklik:** dal `feature/color-carve-019`, aday `c4a0c5e`.
- EXP_COLOR_019 oyması (`--carve-radius` 10, `--carve-min-free` 2, 4 ışın testi, void).
- Yeni: `carve.supported` + `--carve-below` 1 (altında voksel olan voksel silinmez).
- Birim testleri: `test_carve.py` 8 test; paket 45/45.

**Sayılan veri (asıl): üçüncü kayıt** `~/ika_r18_runs/color017/data`.
- EXP_COLOR_017'nin ilk kaydı: 254 tarama, aynı plato başlangıcı.
- Oyma çalışmasında hiç oynatılmadı.
- Bu kayıt dokulu dünyadan önce alınmış olabilir. K1 bu yüzden yalnız göreli okunur.

**İkinci veri (bilgi + aynı ölçüt):** `data_rec`.
- EXP_COLOR_019 adayıyla görüldü, ama yeni kural yalnız `data_tex` ile seçildi.
- İki kayıtta da ölçütler geçmelidir.

**Koşu:**
- `colorbest/tools/replay.py`, EXP_COLOR_019 ile aynı canlı ayarlar, `R17_WT=IKA-wt-r12` (`c4a0c5e`).
- Taban: oymasız (`d_base`; `data_rec` için mevcut `r_base` yeniden kullanılır, kod yolu aynı).
- Aday: `"carve": {"radius": 10, "min_free": 2, "lib": true, "void": true, "below": 1}` (`d_sup`, `r_sup`).
- Değerlendirme: `colorbest/eval020.py BASE CAND`. Betik `eval019.py` + `streak.py` ile birlikte bu ön kayıtta sabitlendi.

**Ölçütler (her iki kayıtta):**

| Kod | Ölçüt | Eşik |
|---|---|---|
| C1 (asıl) | İç deri | ≤ 0.25 × taban |
| C2 | `skin_in_hazard_top` | ≤ 0.75 × taban |
| C3 | K1 | ≥ taban − 0.01 |
| C4 | K2 | ≤ %0.01 ve ≤ taban + %0.002 |
| C5 | K3 | ≥ taban − 0.005 |
| C6 | L4 | ≤ taban + %0.1 |
| C7 | Kaybolan zemin hücresi | ≤ %0.5 |
| C10 (yeni) | Tehlikelerin 0.5 m dışındaki plato hücrelerinde üst voksel parlaklığı 8'den fazla değişen hücre payı | ≤ %0.2 |
| C8 (canlı) | Sürüm listesi bittikten sonra Gazebo canlı gösterimi, varsayılan argümanlar | Tarama başına süre medyanı ≤ 4 s; harita 3 M sınırına ulaşmaz; RViz'de çukur, hendek ve zemin ekran görüntüsü alınır ve incelenir; görünür yeni kusur yok |
| C9 | `rover_colorization` birim testleri | Hepsi geçer |

**Karar kuralı:**
- Hepsi geçerse aday `develop`'a alınır.
- C8 bitmeden alınmaz.
- Biri düşerse alınmaz; sonuç yazılır.
- Altyapı kuralı EXP_COLOR_019 ile aynı.

**Test etkisi:** EXP_COLOR_019 ile aynı. Yalnız sim gösterim renklendiricisi değişiyor; standart regresyon gerekmez.

## Sonuç — çevrimdışı kısım (2026-12-12 12:21): C1–C7, C9, C10 iki kayıtta da **geçti**; C8 (canlı) bekliyor

Koşu: `colorbest/exp020.sh`, 12:01:57–12:20:32, `R17_WT` = `c4a0c5e`. Çökme yok, yeniden koşu yok.
- `data`: 126 tarama; taban 478 s, aday 489 s, 5417 voksel silindi.
- `data_rec`: 153 tarama; aday 583 s, 4534 voksel silindi.

| Ölçüt | `data` taban → aday | `data_rec` taban → aday | Eşik | Durum |
|---|---|---|---|---|
| C1 iç deri | 1992 → 253 (×0.13) | 2432 → 566 (×0.23) | ≤ ×0.25 | geçti |
| C2 toplam deri | 7043 → 3199 (×0.45) | 7051 → 3913 (×0.55) | ≤ ×0.75 | geçti |
| C3 K1 | 0.019 → 0.019 | 0.582 → 0.582 | ≥ taban − 0.01 | geçti |
| C4 K2 | %0.005 → %0.005 | %0.003 → %0.003 | ≤ %0.01 | geçti |
| C5 K3 | 0.9688 → 0.9686 | 0.9712 → 0.9712 | ≥ taban − 0.005 | geçti |
| C6 L4 | %0 → %0 | %0 → %0 | ≤ taban + %0.1 | geçti |
| C7 zemin hücresi kaybı | 0 | 0 | ≤ %0.5 | geçti |
| C10 çizgi hücresi (>8) | %0 | %0 | ≤ %0.2 | geçti |
| C9 birim testleri | 45/45 | | hepsi | geçti |
| C8 canlı | | | | sürüm listesi bitince |

- `data` kaydında K1 0.019: kayıt dokusuz dünyada alınmış. Ön kayıtta öngörüldüğü gibi K1 yalnız göreli okunuyor.
- `data_rec`'te C1 ×0.23, eşiğe yakın. Bu kayıtta tank çukura daha az yaklaşıyor olabilir; incelenmedi.
- Karar kuralı gereği C8 bitmeden `develop`'a alınmaz.

## Sonuç — canlı C8 (2026-12-12 18:42): **geçti**; aday `develop`'a alındı

Koşu: `~/ika_r18_runs/c020live/live.sh`, `IKA-wt-r12` `c4a0c5e` derlemesi, dokulu plato, `ROS_LOCALHOST_ONLY=1`, varsayılan argümanlar. Nav2 hedefleri (3, −9), (12.5, 0), (6, −1); üçü de SUCCEEDED.
- Aday 18:08:33–18:15:58. Karşılaştırma için oymasız koşu (`--carve-radius 0`) 18:15:58–18:23:41.

| C8 parçası | Aday | Oymasız | Eşik | Durum |
|---|---|---|---|---|
| Tarama başına süre medyanı (günlükteki 17 satır) | 2.22 s (en çok 3.96) | 2.06 s (en çok 3.69) | ≤ 4 s | geçti |
| Harita | 1 959 096 voksel (2344 silindi) | 1 956 519 | < 3 M | geçti |
| RViz görüntüleri (`cand/v_*.png`, `cmp_v_*.png`) | çukur açık; hendeğin içi ve duvarları görünüyor; zeminde çizgi yok; kaya ve ağaçlar aynı | çukurun üstü yarı kapalı; hendek düz şerit gibi | görünür yeni kusur yok | geçti |

- Bütün ölçütler (C1–C10) geçti. Karar kuralına göre aday alındı: `develop` birleştirmesi `05a81b0`.
- Birleştirmeden sonra paket testleri 45/45.
- Uzak zemindeki düz kenarlı açık/koyu yamalar oymadan bağımsız; oymasız haritada da var. Ayrıca incelenir.

## Ek inceleme (2026-12-16 02:51, Oğuzhan Elmas): uzak zemindeki koyu yamalar

Sonuçta açık kalan nokta "uzak zemindeki düz kenarlı açık/koyu yamalar"dı. Bunu canlı C8 haritasından (`cand/livemap.npz`, 1.96 M voksel) çevrimdışı inceledim.

**Yöntem:** haritayı dünya çerçevesine çevirip (doğuş (−24, −4), yaw π) yukarıdan çizdim ve plato çokgenini üstüne koydum. Araç: `~/ika_r18_runs/c020live/patches_world_top.py`, çıktı `patches_world_top.png`. Plato çokgeni haritadaki plato üstüyle örtüşüyor, yani dönüşüm doğru.

**Bulgular:**
- **Koyu yuvarlak yamalar ağaç gölgeleri.** Her ağaç tepesinin yanında bir koyu disk var ve hepsi aynı yöne kaymış: −x ve +y. Dünyadaki güneş yönü de (−0.4, 0.2, −0.9) (`generate_rough_terrain.py`, `cast_shadows` açık). Kamera gölgeyi görüyor, renklendirici de doğru olarak koyu boyuyor.
- **Araca doğru uzanan ince koyu kamalar LiDAR gölgeleri.** Ağaç ve kayaların arkası görülmemiş, yani orada voksel yok; bunlar renk değil.
- Renklendiriciye bağlanabilecek bir düz kenar, dikiş ya da parlaklık sıçraması görülmedi. Kameralar arası parlaklık farkı da zaten %0.2 ölçülmüştü.

**Sonuç:** yamalar simülasyon dünyasının gerçek görünüşü (güneş gölgesi), bir renklendirme hatası değil. Değişiklik yapılmadı.

**Seçenek (önerilmez):** gösterimde gölgesiz bir zemin istenirse dünya ışığı değiştirilebilir (`cast_shadows` ya da güneş yönü). Gerçek kamera da gölge göreceği için mevcut hali daha gerçekçi.

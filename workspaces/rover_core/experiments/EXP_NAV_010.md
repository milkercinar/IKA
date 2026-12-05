# EXP_NAV_010: Dar geçit dönüş takılmasının tanısı (sayılmaz)

## Deney Başlığı

EXP_NAV_009'da P8'in üç düşüşü de dönüş ayağında geçidin doğu ağzında oldu (araç merkezde, bariyerden ~1 m doğuda):

- RPP "detected collision ahead";
- araç kapısı "mapped hazard ahead at (6.3, -0.6)". Bu nokta (harita çerçevesi) açıklığın içinde, kenardan ~0.15 m içeride.

Soru: geçidin ağzında haritada (ya da yerel/global maliyet haritasında) gerçekte olmayan bir tehlike hücresi var mı?

Bu bir tanı koşusudur: robot kodu P8 ile aynıdır. Yalnız test yardımcısı (`lane_course.py`) `IKA_DUMP_GRIDS` verildiğinde her ayaktan sonra şu üç ızgarayı kaydeder:

- `/mapping/traversability`;
- `/local_costmap/costmap`;
- `/global_costmap/costmap`.

Eşik yok, karar yok. Sonuç bir sonraki aday için ön kayda girdi olur.

## Ortam

- Experiment ID: EXP_NAV_010
- Tarih: 2026-12-05
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Dal: `feature/nav-gaps-p8-diag` (P8 `c29a4cc` + test yardımcısında ızgara kaydı)
- Koşu: w150 ×4, o150 ×2. Her koşu ayrı kayıt klasörüne yazar. Zincir `~/ika_r18_runs/night/chain61.sh`, çıktı `~/ika_r18_runs/nav010/`.
- Fiziksel donanım: yok. Yalnız simülasyon.

## Sonuç

Koşu 2026-12-05 17:47–18:03 (`chain61`, derleme `ff724f7`). Koşular: w150 2/4, o150 1/2; duvar teması 0.

| Koşu | Sonuç | Haritada açıklık (`/mapping/traversability`, bariyer boyunca en dar) | Takıldığı yer |
|---|---|---|---|
| w150_1 | düştü (gidiş) | **1.20 m** | batı ağzı x 147.74 |
| w150_2 | düştü (gidiş) | **1.20 m** | açıklığın içi x 149.25 |
| w150_3 | geçti | 1.30 m | — |
| w150_4 | geçti | 1.30–1.40 m | — |
| o150_1 | geçti | 1.30 m | — |
| o150_2 | düştü (dönüş) | 1.30 m → **1.20 m** (dönüşte) | doğu ağzı x 150.25 |

Gerçek açıklık 1.50 m (y −0.75…+0.75). Haritadaki açıklık 1.20–1.40 m: her yanda 0.05–0.2 m kayıp.

**Düşüş ancak harita açıklığı 1.20 m'ye indiğinde oluyor.**

Ayrıntı (w150_2, takıldığı an, yerel maliyet haritası 0.05 m, odom çerçevesi):

- Ölümcül açıklık y 249.35–250.50 arasında, yani ~1.15 m.
- Araç merkezi y 250.07'de: ölümcül açıklığın ortasından 0.14 m kuzeyde.
- Dolgulu iz yarı genişliği 0.486 m. Kuzey kenarı 250.56'ya uzanıyor ve ölümcül hücreye değiyor. RPP "collision ahead" diyor.
- Global maliyet haritasında ölümcül sınırlar gerçeğe yakın (249.2 / 250.75). Global planlayıcı yolu gerçek açıklığın ortasından çiziyor; yerel harita ise daha dar.

**Kök neden (koddan):** `terrain_hazards.step_hazard` bir zemin basamağının iki yanını da ölümcül işaretliyor ("the lower side the foot of a wall/curb").

- Bariyerin x yüzleri (tam karşıdan görülen) haritada kalınlaşmıyor (x 148.8–149.2 doğru).
- Açıklığın yan yüzleri (yalnız sıyırarak görülen) haritada kalınlaşıyor. Yorum: duvar hücresinin "en alçak" zemini yüksek okunuyor, böylece açıklık tabanındaki komşu hücre "basamağın alt yanı" olarak işaretleniyor. Kayıp `develop`'ta 0.2 m hücre, P3/P8'de 0.1 m hücre.

**Sonraki aday (P11, `feature/nav-gaps-p11`):** P9 (`develop` haritası + global 0.1 m + Smac 2D, P3 yok) + `step_upper_side_only: true` (basamağın yalnız yüksek yanı ölümcül).

- Uçurum/çukur kenarı (yüksek yan) yine işaretli.
- Duvar dibi (alçak yan) artık işaretli değil.
- Bu harita değişikliğidir: güvenlik zinciri, `develop` için Oğuzhan onayı / ADR gerekir.

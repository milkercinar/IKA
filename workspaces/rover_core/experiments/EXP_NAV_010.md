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

(koşudan sonra)

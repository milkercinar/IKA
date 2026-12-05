# EXP_COLOR_013: Canlı renklendirme, tam yüz setiyle tekrar (EXP_COLOR_012 B'nin tekrarı)

## Deney Başlığı

EXP_COLOR_012 Bölüm B düştü: kayalık koşuda taramaların %6.4'ü eksik yüz setiyle renklendirildi. Renklendirici artık bir yüzün o ana ait karesini bekliyor (`99f6a32`, `--scan-buffer` dolmak üzereyse eksik setle işler).

- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-05/06 gecesi.
- Talimat: "sabah saat 10a kadar durmadan çalış. benden onay bekleme".
- Mod: `SIMULATION_ONLY`. Renk görünüştür; hiçbir zemin güvenli/temiz sayılmaz. `/sim/r17/*` yalnız sim gösterim konuları.

## Hipotez (koşudan önce sabitlendi, 2026-12-05 ~23:20; sonra değişmez)

Kurulum, ölçüm ve eşikler EXP_COLOR_012 Hipotez B ile **aynı**:

- C2f, rig `--scale 1.0 --rate 2`, 90 sim s, sürüş deseni.
- 4 başlangıç: pürüzlü `137,150`, kayalık `-40,40`, merdiven `15,-35`, hendek `137,44`.
- Ölçütler, her koşuda: B1 süre ≥ 81 s; B2 medyan ≥ 0.93; B3 p10 ≥ 0.90; B4 0.80 altı pay ≤ 0.05; B5 dilim medyanlarının en küçüğü ≥ 0.88; B6 yoğun ≥ 10×; B7 hız ≥ 0.5 / sim s.

**Sıra:**

1. Pilot (sayılmaz): kayalık başlangıç, aynı ayarlar. Kod hatası çıkarsa sayılan koşular geçersiz sayılır ve bu dosyaya yazılır.
2. Sayılan 4 koşu.

**Karar:** 4 koşu da B1–B7'yi geçerse canlı renklendirme simde sürüş sırasında kesintisiz ve tam yüz setiyle çalışıyor (bu masaüstünde; Jetson'da ölçülmedi).

## Ortam

Kod `feature/r17-live-c2` `99f6a32`; zincir `chain80`; çıktı `~/ika_r18_runs/color013/`.

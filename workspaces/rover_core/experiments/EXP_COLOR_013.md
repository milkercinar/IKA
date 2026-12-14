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

## Sonuç — GEÇTİ (zincir `chain80`, 2026-12-05 23:30–23:44, `4fb9f99`, kod `99f6a32`)

| Koşu | B1 süre | B2 medyan | B3 p10 | B4 < 0.80 payı | B5 dilim min | B6 yoğun | B7 hız | Durum |
|---|---|---|---|---|---|---|---|---|
| pilot kayalık (sayılmaz) | 87.6 s | 0.956 | 0.951 | 0.014 | 0.929 | 36.3× | 0.81 | — |
| pürüzlü (137, 150) | 86.5 s | 0.949 | 0.945 | 0.035 | 0.920 | 36.5× | 0.97 | GEÇTİ |
| kayalık (−40, 40) | 86.7 s | 0.960 | 0.953 | 0.027 | 0.946 | 35.7× | 0.83 | GEÇTİ |
| merdiven (15, −35) | 86.4 s | 0.967 | 0.957 | 0.000 | 0.947 | 33.9× | 0.79 | GEÇTİ |
| hendek (137, 44) | 86.3 s | 1.000 | 0.969 | 0.000 | 1.000 | 34.0× | 0.68 | GEÇTİ |

Gerçek zaman oranı 0.69–0.71. Eşleşmeyen tarama koşu başına 1–3.

**Karar (ön kayda göre):** GEÇTİ. C2f (2 × IMX219-200) ile canlı renklendirme simde sürüş sırasında 4 arazide kesintisiz çalışıyor. Ölçüm bu masaüstünde yapıldı; Jetson Orin NX'te ölçülmedi.

**Kalan düşük taramalar** (eşiğin içinde, kayıt için):

- Pürüzlü koşuda 3 tarama 0.76–0.77: sol dilim (2) 0.25. Kayalıkta 2 tarama.
- Sayaçlar: koşu başına 2–11 "geç yüz bekleme", 0–6 "eksik setle boyama".
  - Eksik set, tarama tampondan düşmek üzereyken ya da bir yüzün karesi kaybolunca oluşuyor. Görüntü konuları `sensor_data` QoS'ta (en iyi çaba), yani kare düşebilir.
  - Kayalık 28.0 s: ilk tarama, yalnız 2 yüzün ilk karesi gelmişti ("2/10 cameras").
- Eksik setle boyanan noktaların rengi doğrudur, yalnız az yer kaplanır.
- İyileştirme seçenekleri (koşulmadı):
  - bütün yüzler en az bir kare göndermeden başlamamak;
  - eksik seti hiç boyamamak.

**Sonuç olarak R17 renklendirmesinde simde açık ölçüm kalmadı:**

- Kamera önerisi: `docs/15_research/HEMISPHERE_SYSTEM_OPTIONS.md` §0.
- Doğruluk: EXP_COLOR_012 A.
- 200° kalibrasyon: EXP_COLOR_012 C.
- Canlı çalışma: bu deney.

Kalanlar gerçek donanım işi:

- kameranın Jetson'da açılması;
- iç kalibrasyon (`r17_intrinsic_calib.py`);
- LiDAR–kamera dış kalibrasyonu;
- Jetson'da süre ölçümü.

Yer istasyonu görünümü sözleşme 1.6.0'ı bekliyor.

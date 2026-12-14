# EXP_NAV_004 — Rampanın üstünden karşıya geçiş: "durdu, arkasını döndü, iptal etti"

## Deney Başlığı

Oğuzhan Elmas, 2026-12-04 öğle: "rampadan geçmesini istediğimde durdu arkasını döndü ve işlemi iptal etti."

### Kanıt (değişiklikten önce)

- Mevcut eğim testi (`test_sim_terrain_slopes`) hedefi yalnız platformun **üstüne** koyuyor ve geri dönüyor. Rampanın karşı tarafına geçiş (çık, platformu geç, öbür yandan in) hiç sınanmadı.
- Beklenen zorluk: platformdan inen rampa LiDAR'dan ancak kenara yakınken görünüyor (EXP_TERRAIN_013 "gölge" bulgusu); planlayıcı karşı tarafı geçilmez ya da bilinmeyen görebilir.

## Değişiklik

Davranış değişikliği yok. Yeni keşif testi `test_sim_ramp_over.py` (`feature/ramp-over`, `origin/develop` üstüne):

- `RAMP_DEG` ortam değişkeni şeridi seçer (varsayılan 25);
- araç şeridin eteğinin 4 m batısında, +x'e bakarak doğar; hedef şeridin karşı eteğinin 3 m doğusunda, şeridin orta çizgisinde;
- a) `SUCCEEDED`, gerçek konumla ≤ 0.6 m. Geri dönüş yok.

**Mayın kuralı:** rampa yalnız arazi şeklidir; "geçilebilir" yalnız hareket iznidir.

## Hipotez ve kabul ölçütleri

Koşudan önce sabit (2026-12-04 12:53). Bu bir **keşif**: kabul/benimseme ölçütü yok, amaç Oğuzhan'ın gördüğü davranışı yeniden üretmek.

1. 25° ×1 ve 15° ×1, katman dökümüyle (`MAP_PROJECTION_DEBUG_DIR`), `develop` davranışıyla.
2. Kaydedilecekler: sonuç kodu, aracın izlediği yol (rampanın üstü mü, şeridin yanından dolaşma mı), Nav2 kurtarmaları (`Spin` / `BackUp`), "en yakın ulaşılabilir nokta" kuralı ve gerekçe kodu, hangi hücrelerin geçilmez göründüğü.
3. Yeniden üretilirse: sebebe göre tek değişkenli düzeltme deneyi, ölçütleri o deneyde koşudan önce yazılır.

## Ortam

- Experiment ID: EXP_NAV_004
- Tarih: 2026-12-04 öğleden sonra –
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Dal: `feature/ramp-over` (`origin/develop` + test). Test kaynak dosyadan koşar.
- Fiziksel donanım: yok.

## Sonuçlar

Klasörler: `~/ika_r18_runs/night/t004a` (25°, `539b10e`), `t004b` (15°), `t004c` (25°, hedef kayadan kaydırılmış, `ceaa54b`).

### 25° (`t004a`): **yeniden üretildi**

- 905 s boyunca hedefe ulaşmadı; test duvar süresinde iptal etti (status 5). Araç 8.19 m kala, rampanın eteğindeydi.
- Katman dökümü: **6 kez tepeye çıktı, 5 kez geri döndü**.
- `GridBased` 817 kez yol bulamadı; `GridBasedApproach` her döngüde yol verdi. `Spin`/`BackUp` hiç çalışmadı, harita kapısı ya da ön durdurma da yok. Konum hatası en çok 0.14 m.
- Karışıklık: hedef `boulder_6`'nın üstüne düşmüştü. Test düzeltildi (25°'de hedef 2 m güneye). Tepedeki döngü hedeften bağımsız: araç dönerken hedefe 8 m'den fazla uzaktaydı.

### 15° (`t004b`): geçti

- `SUCCEEDED`, 99 s, hedefe 0.28 m; 1 çıkış, 0 geri dönüş. İniş 15°'de kenara ~2.2 m'den görünüyor; 25°'de ancak ~1.3 m'den.

### Mekanizma

- Gölge (görülmemiş düşüş) kuralı yalnız aracın seviyesinde ya da altındaki zeminin kenarında çalışıyor.
- Tepedeyken platformun uzak kenarının ötesi gölge, yani geçilmez → planlayıcı şeridin yanından dolaşmayı seçiyor → araç dönüp iniyor.
- Etekteyken aynı hücreler "yukarıda, örtülü" → bilinmiyor → rampanın üstünden yol yeniden açılıyor → araç yeniden çıkıyor.
- Haritanın cevabı aracın yüksekliğine göre değişiyor. Planlayıcı iki yol arasında gidip geliyor: Oğuzhan'ın "durdu, arkasını döndü".

### Sonraki

Düzeltme adayı EXP_NAV_005 (gölge hafızası). Rampanın üstünden gerçekten karşıya geçmek ise kenara yaklaşıp bakmayı gerektirir; ayrı deney.

### 25°, hedef kayadan kaydırılmış (`t004c`, `ceaa54b`): **aynı döngü**

- 905 s, hedefe ulaşmadı (status 5); araç 9.38 m kala rampanın üstünde (z 0.59).
- **5 tırmanış, 4 geri dönüş.** Konum hatası en çok 0.14 m. Döngü hedefin kayada olmasından bağımsız.

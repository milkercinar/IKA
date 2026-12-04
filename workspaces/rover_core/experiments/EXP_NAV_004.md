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

@@R@@

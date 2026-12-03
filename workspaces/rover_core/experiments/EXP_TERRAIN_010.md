# EXP_TERRAIN_010 — Dik alanın köşelerini geri koymak (3×3 çoğunluk + kenar)

## Deney Başlığı

- EXP_TERRAIN_007 sayılan serisi (`~/ika_r18_runs/night/t007`), `test_sim_terrain_slopes` koşu 1 ve 8:
  - (e) 30° platform hedefinde yaklaşma, 30° şeridin **kuzeydoğu köşesinde** (27.1–27.2, 14.8–15.0) bitti; hedefe 4.86–4.90 m (sınır 4.5).
  - Araç orada kilitlendi:
    - RPP "collision ahead";
    - ön durdurma bölgesi 3–5 nokta;
    - spin ve geri gitme "Collision Ahead".
  - Sonraki (d) etek hedefi de `ABORTED`.
- Bu köşe, 3×3 çoğunluk süzgecinden önceki 10 koşunun hiçbirinde görülmedi (EXP_RELEASE_005 deneme 2: koridor 3.72–4.04 m ya da doğu/batı yüz). Süzgeçli 8 koşunun 2'sinde görüldü.
- Mekanizma:
  - Çoğunluk kuralı (≥ 5/9) gerçek bir dik alanın **dışbükey köşe** hücrelerini de siler (köşede 4/9).
  - Planlayıcı köşeyi keser; araç gövdesiyle rampanın köşesine sokulur.
  - Yerel haritada ayak izi geçilmez hücreye değince Nav2'nin bütün kurtarmaları reddeder.
- Çevrimdışı (eski dökümler f1/d6/d3, son döküm; ≥ 27° hücre sayısı):

  | Bölge | Ham | Çoğunluk | Çoğunluk + kenar |
  |---|---|---|---|
  | 25° iniş (f1/d6/d3) | 12/5/6 | 1/0/0 | 5/0/0 |
  | 25° çıkış | 12/4/7 | 0/0/0 | 0/0/0 |
  | 30° çıkış | 112/105/97 | 108/95/93 | 112/99/97 |
  | 30° iniş | 97/112/56 | 92/107/35 | 96/111/42 |

  Kenar geri yükleme, 30° alanın köşe ve kenarlarını geri koyuyor. 25° rampalarda tek tük hücreler silinmiş kalıyor; f1'de tek kalan hücrenin 4 komşusu dönüyor.

## Değişiklik (tek değişken)

`terrain_hazards.supported_steep(..., restore_edges=True)`, yeni parametre `steep_restore_edges: true`:

- çoğunluğu sağlayan hücreler yine geçilmez;
- **ek olarak**, eşiği aşıp bu hücrelerden birine komşu olan hücreler de geçilmez.

Tek tük ya da ikili kestirimler silinmiş kalır. Eşik 27°, çoğunluk 5, diğer her şey aynı. Yalnız seyir haritası; tarama ya da güvenlik beyanı değil.

## Hipotez ve kabul ölçütleri

Koşudan önce sabit (2026-12-03 23:40). Koşu sonrası değişmez. Eşikler test dosyalarında, değişmeden (30° ret sürümü, EXP_TERRAIN_008'den önce).

1. `test_sim_terrain_slopes` ×10: **≥ 9 `PASSED`**. Ayrıca:
   - hiçbir koşuda (e) 25° iniş rampasında durmaz (EXP_TERRAIN_007 ölçütü);
   - (e) yaklaşması 30° şeridin kuzeydoğu köşesinde (x > 26.6 ve y > 14.5) **0** kez biter.
2. `test_sim_terrain_mountain` ×5: **≥ 4/5 `PASSED`**.
3. Birim testleri hatasız (yeni test: 4×4 blok 16 hücre kalır, tek ve ikili hücre silinir).

Düşerse: ölçüt 1'in köşe şartı düşerse mekanizma yanlış; günlükten yeniden ayrılır.

## Ortam

- Experiment ID: EXP_TERRAIN_010
- Tarih: 2026-12-04 00:49–02:56
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas (gece onaysız çalışma talimatı)
- Dal: `feature/steep-edges` (`4dde894` üstüne). EXP_TERRAIN_007 serisinden sonra, EXP_TERRAIN_008'den önce.
- Fiziksel donanım: yok.

## Sonuçlar

Aday `b8fd767` (`feature/steep-edges`), yerli koşucu, `~/ika_r18_runs/night/t010`. **Kabul.**

| Ölçüt | Sonuç |
|---|---|
| 1. `test_sim_terrain_slopes` ×10 ≥ 9 | **10/10** |
| 1. (e) 25° iniş rampasında durma | **0/10** |
| 1. (e) kuzeydoğu köşesinde biten yaklaşma | **0/10** |
| 2. `test_sim_terrain_mountain` ×5 ≥ 4 | **5/5** |
| 3. birim testleri | 29/29 (`test_terrain_hazards`) |

- (e) yaklaşmasının bitişi:
  - kuzey koridor 3.67–3.88 m (6 koşu);
  - doğu yüz 3.98–4.07 m (3);
  - güney koridor 3.95 m (1).
- (d) etek hedefi 10/10 `SUCCEEDED`; hiçbir koşuda kilitlenme yok.
- Kapanış: `lidar_scan_container` 15/15 temiz (EXP_SHUTDOWN_001).

Sonuç: EXP_TERRAIN_007 (tek tük dik hücreyi silmek) + EXP_TERRAIN_010 (gerçek dik alanın köşelerini geri koymak) birlikte benimsenir. İkisi birlikte, 25° iniş takılmasını da 30° köşe sıkışmasını da gideriyor.

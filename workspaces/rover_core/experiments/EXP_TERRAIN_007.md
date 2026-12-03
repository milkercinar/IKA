# EXP_TERRAIN_007 — Tek tük "fazla dik" hücreyi geçilmez saymamak (3×3 çoğunluk)

## Deney Başlığı

- EXP_RELEASE_005 deneme 2, `test_sim_terrain_slopes` koşu 4 (aday `5b6217f`):
  - (e)'de araç 25° platformdan doğu rampasıyla inerken (26.59, 4.90)'da durdu, hedefe 7.85 m.
  - Önce `rover_vehicle` "map gate: turn zeroed (mapped obstacle in the turning sweep at (11.4, 5.4))" dedi, ardından RPP "collision ahead" verdi.
  - EXP_TERRAIN_006 sayacı 0 tarama atladı. Konum sıçraması mekanizması bu takılmanın sebebi değil.
  - Deneme 1 koşu 7 de aynı yerde aynı biçimde durdu.
- Teşhis (f1 dökümleri, `~/ika_r18_runs/descent/f1`, sayılmadı):
  - Rampa geometrisi tam 25° (dünya dosyası).
  - Haritanın ham en düşük noktaları iniş rampasında 24.3° veriyor: ölçüm doğru.
  - Haritadaki eğim (1 m pencere ortalaması + gradyan) iniş rampasının içinde medyan 25.4°, %90'lık dilim 26.6°.
  - Tepe ve yan kenar geçişlerinde tek tük hücreler 27.1–28.9° okunuyor.
  - 27° sınırı = 25° + 2° pay (EXP_TERRAIN_005). Kestirimin yayılımı bu payı geçiyor; geçen hücre geçilmez (100) oluyor.
  - Araç bu hücrelerden birine dönüş süpürmesinde rastlayınca güvenlik kapısı dönüşü kesiyor.
- Çevrimdışı ölçüm (f1 son döküm, 3×3 çoğunluk ≥ 5/9):

  | Bölge | ≥ 27° hücre (şimdi) | Çoğunlukla |
  |---|---|---|
  | 25° iniş rampası | 12 | 1 |
  | 25° çıkış rampası | 10 | 0 |
  | 30° çıkış rampası | 107 | 105 |
  | 30° iniş rampası | 89 | 86 |

- Onay: Oğuzhan, 2026-12-03 akşam, "Onaylıyorum". Haritanın geçilmez kararı güvenlik zincirinin girdisi olduğu için sorulup alındı.

## Değişiklik (tek değişken: fazla dik hücrenin kabulü)

`map_projection` + `terrain_hazards.supported_steep`, yeni parametre `steep_min_cells: 5` (1 = eski davranış):

- Bir hücre yalnız şu iki koşul birlikte sağlanırsa "fazla dik" (geçilmez) olur:
  - kendi eğimi ≥ 27° ise;
  - 3×3 komşuluğundaki (kendisi dahil) en az 5 hücre de ≥ 27° ise.
- Bir dik alan en çok dış köşelerinden bir hücre küçülür.
- Değişmeyenler:
  - eşik 27°, 18–27° pahalı bant ve dik eğim halesi;
  - basamak (P), gölge (H), engel bandı (O);
  - devrilme bekçisi, ileri harita kapısı, yakın alan tarama dilimi;
  - sözleşmeler.

Yalnız seyir haritası; asla tarama ya da güvenlik beyanı değil.

## Hipotez ve kabul ölçütleri

Koşudan önce sabit (2026-12-03 19:35). Koşu sonrası değişmez. Eşikler test dosyalarında, değişmeden.

1. `test_sim_terrain_slopes` ×10: **≥ 9 `PASSED`**. Ayrıca hiçbir koşuda (e) 25° iniş rampasında durmaz: bitiş noktası 25° rampa üstünde değil.
2. `test_sim_terrain_mountain` ×10: **≥ 9 `PASSED`**. `MAX_GT_SLOPE_DEG` 22° dahil eşikler aynı. Filtrenin dağda aracı dik yere sokmadığını sınar.
3. `test_sim_terrain_negative` ×10: **≥ 9 `PASSED`**. Uçurum, hendek ve çukur kenarları: dik hücrelerin azalması kenar tehlikesini açmamalı.

Düşerse:

- ölçüt 2 ya da 3 düşerse filtre benimsenmez;
- ölçüt 1 düşerse sebep günlükten ayrılır.

Sınır ya da eşik değişikliği yapılmaz.

## Ortam

- Experiment ID: EXP_TERRAIN_007
- Tarih: 2026-12-03 22:02 – 2026-12-04 00:48
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Makine: Ubuntu 22.04.5, yerli Humble, Gazebo Fortress, GLIM 1.2.2; `IKA_SIM_NATIVE=1 scripts/run_sim_repeats.sh`.
- Dal: `feature/steep-majority` (`f367a2f` üstüne). EXP_RELEASE_005 deneme 2 serisi bitmeden koşulmaz (tek Gazebo).
- Fiziksel donanım: yok. Değerler simülasyon yer tutucusu.

## Sonuçlar

Aday `4dde894` (`feature/platform-gpu-native-humble`: EXP_TERRAIN_006/007, EXP_SHUTDOWN_001, EXP_VEG_002), yerli koşucu, `~/ika_r18_runs/night/t007`.

| Ölçüt | Sonuç | Karar |
|---|---|---|
| 1. `test_sim_terrain_slopes` ×10 ≥ 9 | **8/10** | **düştü** |
| 1. (e) 25° iniş rampasında durmaz | **0/10 durma** | geçti (asıl hedef) |
| 2. `test_sim_terrain_mountain` ×10 ≥ 9 | **10/10** | geçti |
| 3. `test_sim_terrain_negative` ×10 ≥ 9 | 1/1 `PASSED`, seri durduruldu | değerlendirilmedi |

- **Düşen eğim koşuları 1 ve 8: yeni bir mekanizma.**
  - (e) 30° platform hedefinde araç, 30° şeridin kuzeydoğu köşesinde (27.13, 14.96) / (27.18, 14.83) kaldı; hedefe 4.90 / 4.86 m (sınır 4.5).
  - Orada kilitlendi:
    - RPP "collision ahead", ön durdurma bölgesinde 3–5 nokta;
    - spin ve geri gitme "Collision Ahead";
    - sonraki (d) etek hedefi `ABORTED`.
  - Bu köşe, süzgeçten önceki 10 koşunun (EXP_RELEASE_005 deneme 2) hiçbirinde yoktu.
  - Mekanizma: çoğunluk kuralı dik alanın dışbükey köşe hücrelerini de siliyor (köşede 4/9); planlayıcı köşeyi kesiyor. EXP_TERRAIN_010 bunun için açıldı (ön kayıtlı, çoğunluk + kenar geri yükleme).
- Kalan 8 koşuda (e) yaklaşması koridorda ya da doğu/güney yüzde 3.79–3.95 m'de bitti; (d) geçti.
- **Çukur serisi neden durduruldu:**
  - koşu başına ~19 dakika ((c) adımı 900 s süre sınırına kadar bekliyor); ×10 gecenin geri kalanını yiyordu;
  - koşu 1 geçti (çukur/hendek ayak izi örneği 0, düşme 0); koşu 2 yarıda kesildi, sayılmadı.
  - Çukur denetimi, EXP_TERRAIN_007/010/008/009'u birlikte içeren son adayda ×5 yapılacak (EXP_TERRAIN_009 ölçüt 3). O aday 007'yi de içerir; kenarları daha çok değiştiren aday olduğu için daha sıkı bir sınamadır. Ön kayıttan bu sapma burada açıkça yazılı.
- EXP_TERRAIN_006: hiçbir koşuda "scan not written" sayacı 40'ı aşmadı.

**Karar:** Süzgecin kendisi (tek tük hücreyi silmek) amacına ulaştı: 25° iniş takılması 0/10, dağ 10/10. Ama tek başına benimsenmez; köşe sorunu yüzünden ölçüt 1 düştü. EXP_TERRAIN_010 (kenar geri yükleme) ile birlikte değerlendirilir.

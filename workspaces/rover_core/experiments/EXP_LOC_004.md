# EXP_LOC_004: 15° tepede kilitlenme; dururken kalıcı düzeltmeyi kabul etmek (`lio_map_bridge`)

## Deney Başlığı

`develop`'ta bilinen bir düşüşün teşhisi ve düzeltme adayı: `test_sim_terrain_slopes`'ta 15° tepeye çıktıktan sonra araç yerinde kilitleniyor, `b_back` ve sonraki ayaklar `status 6` (EXP_LOC_002 koşu 5, EXP_LOC_003 regresyon koşu 2).

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-08 gecesi.
- Dayanak: "tamam sabaha kadar düzeltmelere devam et, durma benden haber bekleme" (2026-12-07 ~20:10).
- Mod: `SIMULATION_ONLY`.
- Kontrat değişmez: aynı konu ve çerçeveler. Yalnız `lio_map_bridge` iç parametreleri eklendi. Fake/Gazebo/Fiziksel için aynı kod ve varsayılanlar.

## Teşhis (kayıtlardan, simülasyon koşturmadan; 2026-12-08 00:50)

İki kilitlenmenin imzası aynı (`~/ika_r18_runs/loc002/reg/test_sim_terrain_slopes/5.log`, `loc003/reg/test_sim_terrain_slopes/2.log`):

1. **Tırmanışta kayma:** 15° rampada palet kayıyor, EKF GLIM'in önüne geçiyor. Köprü düzeltmeyi hız sınırında kaydırıyor (`slewing ... 0.27 m`, `0.42 m`).
2. **Tepede ret:** düzeltme 0.56 → 0.70–0.74 m'ye çıkıyor ve orada sabit kalıyor (yüzlerce güncellemede ±1 cm).
   - Tek adım sınırı (`max_correction_jump_m` 0.5) aşıldığı için hız sınırında izlenmiyor.
   - Son kabulden beri az sürüldüğü için makullük bütçesi (0.5 m + 0.5 × sürülen) kabul ettirmiyor.
   - LOC_003 koşu 2'de ayrıca "yerinde dönerken tut" kuralı (`turning_in_place`) tutuyor, çünkü son kabulden beri toplam dönüş 0.5 rad'ı geçmiş.
3. **Harita kapısı:** yayımlanan konum 0.7 m kaymış. `rover_vehicle` dönüş taramasında platform kenarını engel görüyor ("mapped obstacle in the turning sweep") ve her dönüşü sıfırlıyor.
4. **Kilit:** araç duruyor, sürülen mesafe artmıyor, düzeltme kabul edilmiyor. Düzeltme ancak testin elle sürüş adımında (`d_30deg_teleop`) araç hareket edince kabul ediliyor (`accepting a persistent map -> odom correction (0.70 m / 0.77 m)`). Bu noktada `b_back`, `c_25deg_top` ve `e_30deg_top` zaman aşımına uğramış oluyor.

- Kilit GNSS'ten bağımsız: LOC_003 koşu 2'de GNSS hizalanmadan 24 s önce başladı.
- GLIM düzeltmesinin doğru olduğu doğrudan ölçülmedi (bu koşularda yayımlanan konumun kaydı yok). Dolaylı kanıt: düzeltme kabul edilince araç yeniden hareket etti.

## Değişiklik (`feature/loc-still-accept`, `develop` `f5b99d3` üzerine)

`still_settled()`: ret sırasında (yeniden kilitlenme hariç), EKF şu koşullarda düzeltmeyi kabul eder:
- `still_accept_s` (3 s) boyunca duruyorsa (`GnssStillHold` ile aynı duruş algılayıcı: 0.02 m/s, 0.02 rad/s);
- son `accept_after_rejections` (20) aday birbirinin `still_accept_spread_m` (5 cm) ve 0.17 rad içindeyse;
- sıçrama `still_accept_max_m` (1.0 m) ve 0.17 rad altındaysa.

Kabul her duruş döneminde en fazla bir kez olur. Yavaş kayan bir GLIM haritayı dururken 1 m'lik adımlarla taşıyamaz.

Bu kabul "yerinde dönerken tut" kuralını da geçer. Normal yolla kabul edilen düzeltmeler için o kural değişmedi.

**Gerekçe:** mevcut kapılar GLIM'in araç sürerken, dönerken ya da kayarken kaymasına karşıdır:
- dağda tutarlı adımlarla 0.6 → 11.8 m kayma (EXP_TERRAIN_004 hm7);
- dönüşte 0.1–0.2 m sallantı (EXP_ROBUST_002).

Araç dururken birkaç cm içinde sabit kalan bir düzeltme, GLIM'in durağan bir sahneyi eşleştirdiği durumdur.

`still_accept_s: 0` eski davranıştır.

**Birim testleri** (`test_lio_map_bridge.py`, 22/22):
- sabit düzeltme 3 s duruştan sonra kabul edilir;
- 2.5 s yetmez;
- devre dışıyken ve 12 retle kabul yok;
- 1.4 m sınır üstü;
- kayan (2 cm/güncelleme), sallanan (0.15 m) ve dönen adaylar reddedilir;
- `still_for` duruş süresini sayar ve harekette sıfırlanır.

## Hipotez ve ölçütler (koşulardan önce sabit, 2026-12-08 01:00; sonra değişmez)

**Hipotez:** aday, tepe kilidini kaldırır ve başka testlerde gerileme yapmaz.

**Aday dalı:** `feature/loc-still-accept`. `origin/develop` `f5b99d3` üzerine tek kod değişikliği olduğu için regresyon da bu dalda koşar (`IKA-wt-edges`).

| # | Ölçüt | Eşik |
|---|---|---|
| L1 | `test_sim_terrain_slopes` ×10 | ≥ 9/10 geçer |
| L2 | Aynı 10 koşuda tepe kilidi: `a_15deg_top` SUCCEEDED, `b_back` `status 6`, araç tepede kalıyor (log'da `turning sweep` ile birlikte `rejected` ya da `turning in place`) | 0 |
| L3 | `standing still: accepting` satırları | her koşu için sayılır ve raporlanır; eşik değil |
| U | `rover_navigation` birim testleri | geçer (22/22) |

**Regresyon** (L1 ve L2 geçerse; eşikler EXP_LOC_003 ile aynı):
- `test_sim_terrain_negative` ×5: 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz örneği 0.
- `test_sim_terrain_mountain` ×5 ≥ 4/5.
- `test_sim_survey_lidar` ×3 ≥ 2/3.
- `test_sim_localization` ×3 3/3.
- Birer kez, hepsi geçer: `test_sim_survey_localization`, `test_sim_mapping`, `test_sim_navigation`, `test_sim_terrain_rough`, `test_sim_terrain_slippery`, `test_sim_smoke`, `test_sim_colorized_points`.
- `test_sim_terrain_ditch` ×1: EXP_LOC_003 sapmasıyla aynı kural. `develop`'taki gibi `a_lane_end` `status 6` (7.8, 0–0.45) çevresinde düşerse gerileme değildir; başka bir ayakta ya da sebeple düşerse gerilemedir.
- Eğim için ayrı ×5 koşulmaz; L1'in ×10 serisi yerine geçer.

Hepsi geçerse `develop`'a alınır. Biri düşerse alınmaz; sonuç ve sebep yazılır.

**Bilinen risk:** `develop` eşdeğeri son seride çukur 4/5 idi (EXP_NAV_019, iz değdi). Bu aday çukuru değiştirmez ama çukur serisi yine düşebilir. Eşik gevşetilmez; düşerse aday alınmaz ve EXP_NAV_019 ile birlikte sahibe sorulur.

## Ortam

- Zincir `~/ika_r18_runs/loc004/chain16.sh`, `chain15` (renk gösterimi canlı kontrolü) bittikten sonra. Bir anda tek Gazebo.

## Sonuç (2026-12-08 02:51): **GEÇMEDİ** (L1), regresyon koşulmadı; `develop`'a alınmadı

`~/ika_r18_runs/loc004/slopes` (aday `8e3f792`, 01:35–02:51).

| # | Sonuç | Eşik |
|---|---|---|
| L1 | 8/10 | ≥ 9/10 — **düştü** |
| L2 | tepe kilidi 0 | 0 — geçti |
| L3 | `standing still: accepting` 10 koşunun hepsinde 0; `rejected` yalnız koşu 5 ve 7'de birer kez | sayım |
| U | 22/22 | geçer |

**İki düşüş de 30° bölgesinde:**
- **Koşu 2:** `e_30deg_top` 4.98 m'de vazgeçti (> 4.5 m); ardından etek hedefi `status 6`.
- **Koşu 4:** yaklaşma 3.73 m'de doğru vazgeçti. Ardından etek hedefi (3.40, 12.00) `status 6`: araç 30° platformunun yanında sıkıştı.
  - RPP "collision ahead", `spin` ve `backup` "Collision Ahead" ile kesildi.
- Her iki koşuda da yayımlanan konum gerçek konumdan yaklaşık 0.1 m farklıydı:
  - koşu 2: harita (11.83, 15.45), gerçek (11.92, 15.34);
  - koşu 4: harita (8.86, 15.74), gerçek (8.80, 15.69).
- Aday kodu hiç devreye girmedi. Bu düşüşler `develop`'un 30° bölgesindeki kendi davranışı.
  - Aynı tür düşüş son `develop` eşdeğeri serilerde de var: `color017/reg_alone` koşu 2, `loc002/reg` koşu 1.
  - `nav018` serisinde (`e563adf`) 0/10.

**Ön kayıt hatası (dürüst not):** L1 eşiği `develop`'un 30° düşüş oranını hesaba katmadı. Son 29 `develop` eşdeğeri eğim koşusunda bu oran 4/29; o oranla ≥ 9/10 olasılığı yaklaşık %58. Sonuç değiştirilmez.

**Devam:** aynı kod, standart aday regresyonuyla EXP_LOC_005'te (ön kayıt 02:20, bu sonuçtan önce yazıldı). Bu seride tepe kilidi çıkmadığı için adayın faydası burada gösterilmedi.

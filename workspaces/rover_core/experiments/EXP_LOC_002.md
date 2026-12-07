# EXP_LOC_002: Dururken yayımlanan düzeltmeyi tutmak (`lio_map_bridge`)

## Deney Başlığı

EXP_LOC_001'in devamı. Sahip, 2026-12-07 gösterimi: "şu an tank olduğu yerde kımıldıyor hareket etmeden".

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-07.
- Dayanak: "Bu problemlerin bugün çözülmesi lazım ... Benden onay bekleme, git ve düzelt."
- Mod: `SIMULATION_ONLY`.
- Kontrat değişmez. Konu ve çerçeveler aynı; yalnız `lio_map_bridge` iç parametreleri var.

## Bilinenler (EXP_LOC_001'den)

- **Taban, `develop` köprüsü** (`loc001/base`): GNSS hizalandıktan sonra duran tankta yayımlanan `map -> base_link` std 6.15 / 5.67 cm, uçtan uca 27 / 24 cm. Titreme yeniden üretildi.
- **5 s yumuşatma yetmedi:** y'de std 8.5 cm, uçtan uca 24 cm. İçteki düzeltme 3–10 s ölçekte ±10–20 cm rastgele yürüyüş gibi kayıyor; yumuşatma bunu izliyor.

## Değişiklik (`feature/loc-stationary-hold-2`)

`StillSmoother` artık yumuşatmıyor, **tutuyor**. İç düzeltme mantığı değişmedi.

**Duruşta** (EKF 1 s duruyorsa):
- Yayımlanan `map -> odom` yerinde kalır.
- İçteki düzeltme ondan `still_hold_m` 0.5 m ya da 0.1 rad'dan fazla uzaklaşırsa (gerçek düzeltme) 0.05 m/s ve 0.01 rad/s ile yetişir, 2 cm / 0.005 rad içine girene kadar.
- `/localization/pose` = tutulan düzeltme × son `odom -> base_link`.

**Harekette:** yayımlanan değer `still_release_mps` 0.5 m/s ve 0.25 rad/s ile yetişir.

`still_hold: false` eski davranışı verir. Yeni parametreler: `still_hold`, `still_hold_m`, `still_release_mps`; `still_smoothing_s` kaldırıldı.

Birim testleri (`test_lio_map_bridge.py`, 22/22):
- 60 s'lik 0.25 m rastgele yürüyüşte çıkış hiç oynamaz;
- 0.8 m'lik gerçek düzeltme sıçramadan ve tamamen gelir;
- harekette yetişme hızı;
- tutulan fark hareketle bırakılır;
- devre dışı = iç değer.

## Hipotez ve ölçütler (koşulardan önce sabit, 2026-12-07 17:43; sonra değişmez)

**Prosedür:**
- `~/ika_r18_runs/loc001/still2.sh` + `gate.py` aynen: 270 s bekleme, tam tur, 70 s duruş, ilk 10 s atılır.
- Taban yeniden koşulmaz: EXP_LOC_001 tabanı (`develop` köprüsü, 17:21) kullanılır.

| # | Ölçüt | Eşik |
|---|---|---|
| J1 | Aday, TF `map -> base_link`, duruş penceresi | std x ve y ≤ 1.0 cm, uçtan uca ≤ 3 cm, yaw uçtan uca ≤ 0.3° |
| J2 | Aday, `/localization/pose` | J1 ile aynı |
| J3 | GNSS hizalandı ve dört hedef tamam | evet |
| U | `rover_navigation` birim testleri | geçer |

**Regresyon:**
- J1–J3 geçerse koşulur. Dal: `develop` + bu aday (+ o ana kadar `develop`'a alınmış renk değişikliği).
- Liste ve eşikler EXP_LOC_001 ile aynı:
  - `test_sim_terrain_negative` ×5: 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz örneği 0.
  - `test_sim_terrain_slopes` ×5 ≥ 4/5.
  - `test_sim_terrain_mountain` ×5 ≥ 4/5.
  - `test_sim_survey_lidar` ×3 ≥ 2/3.
  - `test_sim_localization` ×3 3/3.
  - Birer kez, hepsi geçer: `test_sim_survey_localization`, `test_sim_mapping`, `test_sim_navigation`, `test_sim_terrain_rough`, `test_sim_terrain_slippery`, `test_sim_terrain_ditch`, `test_sim_smoke`, `test_sim_colorized_points`.

Hepsi geçerse `develop`'a alınır. Biri düşerse alınmaz.

## Sapma (regresyon verisi alınmadan önce, 2026-12-07 18:25)

- Renk değişikliği (EXP_COLOR_017) henüz `develop`'ta değil; renk dalı regresyonu durduruldu (EXP_COLOR_017 "Sapma K6").
- J1–J3 geçerse regresyon dalı: `develop` + `feature/r17-color-quality` + bu aday (`IKA-wt-int`). Bu dizi iki değişikliğin regresyonu sayılır. Bir eşik düşerse ikisi ayrı ayrı yeniden koşulur.
- Liste ve eşikler değişmedi.

## Sonuç J1–J3 (2026-12-07 18:39): **GEÇTİ**

Koşu `~/ika_r18_runs/loc002/cand` (`still2.sh`, aday `IKA-wt-edges` `1f45fcb`; duruş penceresi 346.6–400.0 s, ilk 10 s atıldı).

| | Taban (EXP_LOC_001, `develop` köprüsü) | Aday (tutma) | Eşik |
|---|---|---|---|
| J1 TF `map -> base_link` std x / y | 6.15 / 5.67 cm | 0.00 / 0.00 cm | ≤ 1.0 cm |
| J1 uçtan uca x / y | 27.2 / 24.0 cm | 0.00 / 0.00 cm | ≤ 3 cm |
| J1 yaw uçtan uca | 0.00° | 0.01° | ≤ 0.3° |
| J2 `/localization/pose` | aynı | aynı (0.00 cm, 0.01°) | J1 ile aynı |
| J3 GNSS hizalandı, dört hedef | evet, 4/4 | evet, 4/4 SUCCEEDED | evet |
| U birim testleri | | 22/22 | geçer |

- Not: taban dokulu `rough_terrain` (r12) üzerinde, aday `develop` dünyasında koşuldu. Geometri aynı; renk dalında dokular artık ayrı dünyada (EXP_COLOR_017).
- Regresyon (Sapma kuralıyla) `integration/loc2-color` dalında başladı: `develop` + renk dalı `0e3495c` + bu aday, `~/ika_r18_runs/loc002/reg`.

## Sonuç (regresyon, 2026-12-07 20:01): **GEÇMEDİ** — aday alınmadı

Birleşik dal `integration/loc2-color` (`0126818`), `~/ika_r18_runs/loc002/reg`:
- Çukur ×5: 5/5, eşikler geçti. En düşük çukur 0.97 m, hendek 0.95 m.
- **Eğim ×5: 3/5 (eşik ≥ 4/5).**
  - Koşu 1: bilinen aralıklı yaklaşma hatası (4.81 m > 4.5 m).
  - Koşu 5: tank 15° tepeye çıktı; gerçek konumda hedeften 0.59 m uzakta durdu (`develop`'ta 0.07–0.22 m).
    - Sonra GLIM düzeltmeleri 0.41–0.74 m büyüyüp reddedildi.
    - Harita kapısı dönüş taramasında platform kenarını "mapped obstacle" gördü; tank 6 dakika inemedi.
  - Bu örüntü (b ayağı `status 6`, artan ret) yüzlerce `develop` eğim koşusunda hiç görülmedi.
- **Olası mekanizma (gösterilmedi):** tutma, dururken yayımlanan düzeltmeyi iç değerden 0.5 m'ye (`still_hold_m`) kadar farklı bırakıyor. Harita ve kapılar yayımlanan TF ile çalıştığı için tank haritada yanlış yerde kalabiliyor.
- Dizi 20:01'de durduruldu. Renk dalı tek başına yeniden koşuluyor (EXP_COLOR_017).
- Sonraki aday: EXP_LOC_003. Dururken yalnız GNSS ofseti tutulur; GLIM düzeltmesi ve kapıları `develop` gibi kalır.

**Ek not (2026-12-07 23:10, EXP_LOC_003 regresyonundan):**
- Aynı "15° tepede kilitlenme" örüntüsü EXP_LOC_003 eğim koşusu 2'de de görüldü. LOC_003 köprüsü GNSS hizalanmadan önce `develop` ile birebir aynıdır, ve kilitlenme hizalamadan 24 s önce başladı.
- Bu koşudaki (koşu 5) kilitlenme de GNSS hizalamasından (717 s) çok önce, 521 s'de başladı.
- Durum `develop`'un kendisinde var: GLIM düzeltmesi tırmanışın sonunda 0.4–0.7 m büyüyüp reddediliyor, ardından harita kapısı kilitleniyor. Yukarıdaki "olası mekanizma" büyük olasılıkla yanlıştı.
- Sonuç değişmez: ön kayıt gereği GEÇMEDİ.

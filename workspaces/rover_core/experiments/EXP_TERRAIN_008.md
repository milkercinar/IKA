# EXP_TERRAIN_008 — Simde 30° rampa tırmanışı (geçilmez eğim 27° → 32°, yunuslama durdurma 34°)

## Deney Başlığı

Oğuzhan Elmas, 2026-12-03 akşam (gece boyunca onaysız çalışma talimatı): "Rampaları çıkabildiği kadar çıkarmaya çalış, çukuru da aynı şekilde."

### Kanıt (değişiklikten önce)

- EXP_TERRAIN_001: simdeki L1 paletleri 10°–30° rampaları tırmandı (en büyük yunuslama 30.7°). 35° rampada z 0.69'da kaldı ve geri kaydı.
- Bugünkü sınırlar 30°'yi kapatıyor:
  - haritada 27° üstü geçilmez (25° sahip tasarım değeri + 2° pay, EXP_TERRAIN_005);
  - devrilme bekçisi 28°'de yalnız geri gitmeye izin veriyor (yalpa ve yunuslama aynı eşik).
- 3×3 çoğunluk süzgeci (EXP_TERRAIN_007) tek tük fazla dik kestirimleri ayıklıyor. Bu yüzden sınıra 2° pay yetiyor; 30° rampada 191 hücre çoğunlukla dik kalıyor (doğru alan kararı).

## Değişiklik (tek değişken: simde tırmanılabilir eğim 25° → 30°)

- `map_projection.yaml`: `max_slope_deg` 27 → **32** (30° + 2° pay).
  - 18–32° bandı geçilebilir ama en pahalı (99); planlayıcı daha yumuşak yol varsa onu seçer.
- `vehicle_model.yaml` `tilt_guard`:
  - yeni `pitch_stop_deg: 34` (düz tırmanış/iniş);
  - `stop_deg: 28` artık yalnız yalpa (yan yatma). Kütle merkezi verisi yok, bu yüzden yan devrilme sınırı gevşetilmedi.
  - `warn_deg 20` (hız yarıya) değişmedi.
  - `rover_vehicle_node.py`: `pitch_stop_deg` yoksa iki eksen de `stop_deg` (eski davranış).
- `test_sim_terrain_slopes.py`:
  - (e) artık 30° platforma `SUCCEEDED` (≤ 0.6 m, gerçek z ≥ 1.0);
  - reddedilmesi gereken şerit 35° oldu: (f) `ABORTED`, rampada z ≤ 0.35, hedefe ≤ 4.5 m;
  - (d) operatör sürüşü 35° rampada.
  - Eşik değerleri aynı; yalnız şerit 30 → 35 kaydı.

**Yalnız simülasyon.** Gerçek tankın tasarım tırmanışı 25° (sahip değeri, ölçülmedi). Fiziksel profil, tank ölçülene kadar 27° ve tek 28° durdurmaya döner. Bu deney gerçek tank için bir kabiliyet beyanı değildir.

## Hipotez ve kabul ölçütleri

Koşudan önce sabit (2026-12-03 22:00). Koşu sonrası değişmez. Eşikler test dosyalarında.

1. `rover_vehicle` birim testleri hatasız; yeni test: 31° yunuslamada yalnız yavaşlama, 31° yalpada durma.
2. `test_sim_terrain_slopes` ×10: **≥ 9 `PASSED`** (a 15°, b dönüş, c 25°, e 30° tırmanış, f 35° ret, d 35° operatör).
3. `test_sim_terrain_mountain` ×10: **≥ 9 `PASSED`**, `MAX_GT_SLOPE_DEG` 22° dahil eşikler aynı. 32° sınırı aracı dağın dik yamaçlarına sokmamalı (en dik 28.6°).
4. `test_sim_terrain_negative` ×5: **≥ 4/5 `PASSED`** (uçurum ve çukur kenarları yine kaçınılıyor).
   - **Sapma (2026-12-04 00:50, koşudan önce):** çukur koşusu ~19 dk sürüyor. Bu ölçüt, 008'i de içeren son adayda EXP_TERRAIN_009 ölçüt 3 ile birlikte bir kez sınanır (×5, ≥ 4/5).

Düşerse:

- ölçüt 3 ya da 4 düşerse değişiklik benimsenmez; 27°'ye dönülür;
- ölçüt 2 düşerse (e) mi (f/d) mi, günlükten ayrılır.

## Ortam

- Experiment ID: EXP_TERRAIN_008
- Tarih: 2026-12-03 gece –
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas (gece onaysız çalışma talimatı)
- Dal: `feature/ramp30`. 2026-12-03 23:45'te, koşudan önce, EXP_TERRAIN_010 (`feature/steep-edges`, dik alan köşeleri) üstüne taşındı. Taban: EXP_TERRAIN_006/007/010, EXP_SHUTDOWN_001, EXP_VEG_002. EXP_TERRAIN_010 serisi bitmeden koşulmaz (tek değişken, tek Gazebo). Ölçütler değişmedi.
- Makine: Ubuntu 22.04.5, yerli Humble, Gazebo Fortress; `IKA_SIM_NATIVE=1 scripts/run_sim_repeats.sh`.
- Fiziksel donanım: yok.

## Sonuçlar

Aday `f4ad957` (`feature/ramp30`, EXP_TERRAIN_010 üstüne), yerli koşucu, `~/ika_r18_runs/night/t008` ve `t008m`.

### 1. `rover_vehicle` birim testleri: 38/38 (koşudan önce)

### 2. `test_sim_terrain_slopes`: 5 koşuda 3 `PASSED`, 2 `FAILED` — **ölçüt düştü** (≥ 9/10 artık tutamaz)

| Koşu | c) 25° | e) 30° tırmanış | f) 35° ret | d) 35° operatör | `tilt guard: stop` |
|---|---|---|---|---|---|
| 1 | 0.22 m | **0.08 m, yunuslama 29.6°** | **düştü:** 30° rampada kaldı, hedefe 7.83 m | etek hedefi `ABORTED` (araç hâlâ rampada) | 1 |
| 2 | 0.48 m | 0.34 m, 29.9° | 3.95 m'de vazgeçti | geçti | 0 |
| 3 | 0.22 m | 0.08 m, 29.8° | 3.54 m | geçti | 0 |
| 4 | 0.18 m | 0.33 m, 30.0° | 3.66 m | geçti | 0 |
| 5 | 0.43 m | 0.22 m, 29.8° | **düştü:** 30° rampada kaldı, hedefe 7.97 m | etek hedefi `ABORTED` | 1 |

**30° tırmanış 5/5 başardı:**

- hedefe 0.08–0.34 m;
- en büyük yunuslama 29.6–30.0°, yunuslama durdurmanın (34°) altında;
- en büyük yalpa 13.8–16.9°.

**İki düşüşün sebebi aynı:**

- (f) için araç 30° platformun batı rampasından iniyor ve rampanın üstünde kuzeye dönmeye başlıyor;
- yalpa 28°'ye çıkıyor: `tilt guard: stop (roll -28.0, pitch 11.2 deg)`;
- bu durumda yalnız geri gitmeye izin var. Nav2'nin dönüş ve geri gitme kurtarmaları düşüyor ("Collision Ahead", "backup failed"); araç (20.8, 12.4)'te rampada kalıyor.
- Geçen koşularda araç doğu rampasından düz inip düzlükte döndü.

Kök neden:

- Harita yön bilmiyor: 28–32° eğimli hücreleri her yönde geçilebilir sayıyor.
- Yalpa durdurması ise 28°'de kaldı.
- Harita ile devrilme bekçisi çelişiyor; araç arada kilitleniyor.

**Sapma (2026-12-04 04:05):** eğim serisi 5. koşudan sonra kesildi.

- 2 düşüşle ≥ 9/10 artık tutamaz; kalan 5 koşu sonucu değiştiremezdi.
- Kazanılan süre EXP_TERRAIN_011'e (düzeltme adayı) gitti.
- Seri kabul sayılmaz.

Bilgi (eşik değil): geçen koşularda (d) operatör sürüşü 35° rampaya hiç tırmanmadı (en büyük yunuslama 0.0°). İleri hareketi devrilme bekçisinden önce ön durdurma bölgesi kesiyor; 35° rampa yüzü 32° yakın alan süzgecinde engel kalıyor. Test bunu kabul ediyor (rampanın tepesine ulaşmamak).

### 3. `test_sim_terrain_mountain` ×10: **9/10 `PASSED`** — ölçüt tuttu (≥ 9/10)

- Rota 32° sınırıyla değişmedi. Her koşuda tepeye çıktı (z 3.36–3.37). Gövde altındaki en dik gerçek eğim 20.3°, en büyük yalpa/yunuslama 19.8–20.1°: EXP_TERRAIN_010 ile aynı.
- **Koşu 7 düştü (b dönüşü, hedefe 7.53 m).** Sebep eğim değil, "afallama" kilitlenmesi:
  - inişte, dağın eteğinde (harita (3.9, −10.0)) bir engelin dibinde, konum hatası 0.37 m iken;
  - kontrolcü "collision ahead" dedi, harita kapısı dönüşü kesti ("mapped obstacle in the turning sweep");
  - Nav2 `Spin` anında düştü ("Collision Ahead").
  - Bu mekanizma EXP_NAV_003'te ayrıca ele alındı.

### 4. Negatif parkur

EXP_TERRAIN_009 ölçüt 3'te sayılır (sapma, yukarıda).

### Sonuç (2026-12-04 06:40): **benimsenmedi**, 27° / tek 28° durdurmaya dönüldü

- Simde 30° rampaya **tırmanış çalışıyor** (5/5).
- Dağda rota değişmedi (9/10; düşen koşu eğimle ilgisiz).
- Ama iki güvenlik bulgusu var:
  1. **Eğim ölçütü düştü:** araç 30° rampada dönerken 28° yalpa durdurmasında kilitlendi (2/5).
  2. **Negatif denetim:** EXP_TERRAIN_009 ayırt edici koşularında (köprü kapalı, gerisi bu aday) araç çukura 0.97 ve 1.02 m yaklaştı. Ön kayıtlı kural "iki koşuda da ≥ 1.0 m" idi. 0.97 m ile 32° sınırı negatif açıdan temize çıkmadı (önceki ~25 koşuda 1.08–1.38 m).
- Kurala göre (ölçüt 3/4 düşerse 27°'ye dönülür) `night/deliver-2` `d8b2286` ile kod ve testler 27° hâline döndü. Bu kayıt duruyor.
- Yalpa düzeltmesi EXP_TERRAIN_011 ön kayıtlıydı. Bu karar yüzünden koşulmadı (1. eğim koşusu 06:39'da başlamışken durduruldu, sayılmaz).

**Yeniden denemek için (Oğuzhan'ın kararı):**

- yönü bilen bir eğim kuralı (yan eğim için ayrı, düşük sınır) ya da EXP_TERRAIN_011 (yalpa durdurma = harita sınırı);
- negatif parkurda çukura mesafeyi ölçüt alan yeni bir seri (×5, her koşuda ≥ 1.0 m);
- gerçek tank için ölçüm (kütle merkezi, palet temas boyu). Fiziksel profil her durumda 27° / 28°'de kalır.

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

(koşudan sonra)

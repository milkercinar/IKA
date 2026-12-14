# EXP_TERRAIN_011 — Simde yan yatma durdurma sınırı haritanın geçilmez eğimiyle aynı (28° → 32°)

## Deney Başlığı

Oğuzhan Elmas, 2026-12-03 akşam (gece boyunca onaysız çalışma talimatı): "tank hemen afallayıp hareket edemiyor. Rampaları çıkabildiği kadar çıkarmaya çalış."

### Kanıt (değişiklikten önce)

EXP_TERRAIN_008 `test_sim_terrain_slopes` koşu 1 (2026-12-04 03:13, `~/ika_r18_runs/night/t008/test_sim_terrain_slopes/1.log`):

- (e) 30° platforma çıkış başarılı: hedefe 0.08 m, en büyük yunuslama 29.6°.
- (f) 35° platform hedefi için araç 30° rampadan indi ve rampanın üstünde dönmeye başladı.
  - `tilt guard: stop (roll -28.0, pitch 11.2 deg)`. Bu durumda yalnız geri gitmeye izin var.
  - Ardından dönüş ve geri gitme kurtarmaları düştü ("Collision Ahead", "backup failed").
  - Araç rampada kaldı: (20.80, 12.46), hedefe 7.83 m.
- (d) Etek hedefi de düştü (`ABORTED`). Durum yine `stop`.

Neden: harita yön bilmiyor.

- 32°'ye kadar her hücre geçilebilir (EXP_TERRAIN_008). Planlayıcı 30° rampayı çapraz da kesebilir.
- Araç rampanın üstünde dönerken yan yatma 28°'yi geçti ve devrilme bekçisi aracı kilitledi.
- Harita "geçebilirsin" diyor, bekçi "dur" diyor; araç arada kalıyor. Bu, gece düzeltmeye çalıştığımız "afallama"nın bir örneği.

Simdeki araç bu yan eğimi taşıyor:

- EXP_TERRAIN_001: 30° yan eğimde 9.5 m düz gitti, yana kayma 0.00 m; yerinde dönüşte kayma ≤ 0.03 m, devrilme yok.
- Simdeki modelin durağan devrilme açısı yaklaşık 50°:
  - kütle merkezi yüksekliği ~0.25 m (gövde 30 kg, merkezi 0.29 m; paletler 2×5 kg, 0.12 m);
  - palet ekseninin yarı açıklığı 0.31 m;
  - bu kütleler simülasyon yer tutucusu.

## Değişiklik (tek değişken: simde yan yatma durdurma sınırı)

- `vehicle_model.yaml` `tilt_guard`: yeni `roll_stop_deg: 32` (haritanın geçilmez eğimi `max_slope_deg` 32 ile aynı).
  - `stop_deg: 28` değişmedi. Artık "anma sınırı": dağ testi bu sınırı denetler, fiziksel profil bu değeri kullanır.
  - `pitch_stop_deg: 34` ve `warn_deg: 20` (hız yarıya) değişmedi.
- `rover_vehicle_node.py`: yan yatma durdurma sınırı `roll_stop_deg`, yoksa `stop_deg` (eski davranış).
- Birim testleri:
  - durdurma testi yan yatmada `roll_stop_deg`'i kullanır;
  - yeni test: 28–32° arası yan yatmada araç durmaz, yavaşlar ve dönebilir.

**Yalnız simülasyon.** Gerçek tankın kütle merkezi ölçülmedi. Fiziksel profil tek 28° durdurmaya döner (EXP_TERRAIN_008 ile aynı not). Bu deney gerçek tank için bir yan eğim beyanı değildir.

## Hipotez ve kabul ölçütleri

Koşudan önce sabit (2026-12-04 03:25). Koşu sonrası değişmez. Eşikler test dosyalarında, değişmedi.

Aday: `feature/roll-stop` = EXP_TERRAIN_008 + 009 + bu değişiklik. EXP_TERRAIN_009 serisinden sonra koşulur (tek Gazebo).

1. `rover_vehicle` birim testleri hatasız (39 test; 2026-12-04 03:20'de yerelde 39/39 geçti).
2. `test_sim_terrain_slopes` ×5: **≥ 4/5 `PASSED`**.
3. `test_sim_terrain_mountain` ×3: **3/3 `PASSED`**. Dağ testi yalpa ve yunuslamayı hâlâ `stop_deg` 28 ile sınırlar. Bu sınırın altındaki rota değişmemeli.
4. Bilgi amaçlı (eşik değil): slopes koşularında `tilt guard: stop` satır sayısı ve 30° şeridindeki en büyük yalpa.

Negatif parkur koşulmaz. Devrilme bekçisi uçurum ve çukur kenarı kaçınmasında rol almaz (harita kapısı, basamak tehlikesi, ön durdurma bölgesi). O denetim EXP_TERRAIN_009 adayında sayılır.

Düşerse:

- ölçüt 2 düşerse değişiklik benimsenmez. 30° rampa "yalnız düz çıkış / iniş" sınırlamasıyla kalır ya da 27°'ye dönülür; karar Oğuzhan'ın.
- ölçüt 3 düşerse değişiklik benimsenmez.

Süre yetmezse seri kısa kesilir ve kaç koşu yapıldığı yazılır. Kesilen seri kabul sayılmaz.

## Ortam

- Experiment ID: EXP_TERRAIN_011
- Tarih: 2026-12-04 gece –
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas (gece onaysız çalışma talimatı)
- Dal: `feature/roll-stop` (`feature/ditch-crossing` üstüne).
- Makine: Ubuntu 22.04.5, yerli Humble, Gazebo Fortress; `IKA_SIM_NATIVE=1 scripts/run_sim_repeats.sh`.
- Fiziksel donanım: yok.

## Sonuçlar

**Koşulmadı (2026-12-04 06:40).**

- Bu deney EXP_TERRAIN_008'in düzeltmesiydi. 008, EXP_TERRAIN_009'un ayırt edici negatif koşularında ön kayıtlı kurala göre temize çıkmadı ve benimsenmedi; 011'in koşulmasının anlamı kalmadı.
- İlk eğim koşusu 06:39'da başlamıştı, durduruldu; sayılmaz.
- Kod (`roll_stop_deg`) teslim dalında geri alındı. Bu kayıt ve `feature/roll-stop` dalı yeniden deneme için duruyor.

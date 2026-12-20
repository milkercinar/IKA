# EXP_NAV_035: Rampa kilidinin kaynağı (konum kayması değil) ve Smac Hybrid-A* keşfi

## Deney Başlığı

Kayıt incelemesi ve tek bir keşif koşusu. Benimseme adayı değil.

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-09.
- Dayanak: "bilhassa otonominin iyi çalışması gerekiyor ... benden onay bekleme" (~04:56).
- Mod: `SIMULATION_ONLY`. Kontrat ve güvenlik zinciri değişmez.

## Bulgu 1: kilit konum doğruyken de oluyor (EXP_LOC_007 görev seti c2)

- Yayımlanan konum hatası düşük: ortanca 0.09 m, araç kilitliyken 0.03 m. Buna rağmen araç rampa tepesinde, harita (−4.7, −0.3), z 1.33'te kilitlendi.
- B5, B7 ve eve dönüş düştü.
- Kapının kestiği her dönüşün engel hücresi y = −0.8'de: "turning sweep at (−5.4, −0.8)" (24 kez, x −8.0…−5.3).
- Rampanın gerçek kenarı y = ±1.5.

## Bulgu 2: rampanın kenarında 0.8 m'lik ölümcül şerit

Kaynak: 05:22 geçilebilirlik dökümü, `~/ika_r18_runs/auto1209/trav_0522.npz`.

| x | ölümcül (güney) | serbest bant | ölümcül (kuzey) | rampa dışı zemin |
|---|---|---|---|---|
| −9 … −7 | y −1.4 … −0.8 | −0.6 … 0.8 (1.6 m) | 1.0 … 1.8 | serbest (1–2) |

Şeridin 4 hücresi rampanın kendi yüzeyinde:
- 1 hücre basamak (`step_hazard`, basamağın iki yanı);
- 1 hücre negatif engel payı (`negative_hazard_margin_m` 0.2);
- ~2 hücre "çok dik": eğim, 5 hücrelik pencerede ortalaması alınan zeminden (`map_projection.py`, `smooth`) hesaplanıyor. Pencere rampanın yanındaki ~1 m aşağıdaki zemine taşıyınca kenardan ~0.4 m içeriye kadar eğim sınırı aşılıyor.

## Neden düzeltilmedi

- Aynı bant çukur kenarında da var. Rampa kenarı ile çukur kenarı araç için aynı tehlike: kenardan düşmek.
- Çukur geçişlerinde ölçülen `base_link` mesafesi (0.87 m → 0.2 m payla ≥ 0.92 m, EXP_NAV_022/023) bu bandın da içinde olduğu zincirle elde edildi.
- Bandı kaldırmak çukur mesafesini sahibin 0.92 m kuralının altına indirebilir. Bu güvenlik zincirini gevşetmek demek, sahibin kararı.

## Sonuç (teşhis)

- Bu kurallarla rampa tek şeritli: serbest bant 1.6–2.4 m, dolgulu dönüş çemberi 1.95 m. Araç rampada yerinde dönemez.
- Rampa tepesi platonun kenarıyla birleştiği için giriş ağzı daha da dar.
- NavFn noktasal plan çiziyor ve yol rampa tepesinde hemen kıvrılıyor. RPP "collision ahead" diyor (c2'de 328 kez); kapı dönüşleri kesiyor; `spin`/`backup` da düşüyor.
- Dağdaki ağaç–kaya boşluğu kilidi (EXP_NAV_032) aynı türden: plan aracın gövdesini bilmiyor.

## Keşif (koşudan önce yazıldı, 2026-12-09 15:41, commit `ececbcb`; sayılmaz)

- Dal `explore/smac-hybrid` (`32cb74f`) = `feature/gnss-start-anchor` (EXP_LOC_007) + `GridBased` için `nav2_smac_planner/SmacPlannerHybrid`.
- Ayarlar: Reeds–Shepp, en küçük dönüş yarıçapı 0.6 m, ayak izi denetimi Nav2 kostmap ayak izi.
- `GridBasedApproach` (NavFn Dijkstra), kapı ve güvenlik zinciri değişmez.
- Görev seti ×1, `~/ika_r18_runs/smac1`. Yalnız şuna bakılır: rampa tepesi kilidi oluyor mu, planlayıcı süre/başarısızlık veriyor mu.
- Bu tek koşu benimseme kanıtı değildir. Sonuç sahibin seçenekleri için yazılır.

## Keşif sonucu (2026-12-09 16:21–16:24, sayılmaz)

Kayıtlar `~/ika_r18_runs/smac1` (`bat_c1.log`, `bat_c1/B1.png`, `sim_c1.log`). Yığın `GridBased.plugin = nav2_smac_planner/SmacPlannerHybrid` ile kalktı.

**B1 (uçurum dibi, rampadan dolanarak):** 92 s'de düştü (`GOAL_NOT_REACHED`, hedefe 11.1 m).
- Smac yolu plato hendeğinin kenarına yapışık çizdi.
- Araç hendeğe 0.5 m yaklaştı. Görev setinin G3 eşiği 0.81 m; NavFn ile bütün koşularda ≥ 1.11 m.
- Kapı ileri ve dönüş komutlarını kesip aracı durdurdu ("forward zeroed (mapped hazard ahead at (9.0, −5.3))"); düşme yok.
- RPP "collision ahead" 87 kez.

**Karar:** keşif B1'den sonra durduruldu, Gazebo EXP_LOC_008'e bırakıldı.
- Bu ayarlarla Smac Hybrid doğrudan takılacak bir çözüm değil. Maliyet alanlarını NavFn kadar dikkate almadan kenara sokuldu; güvenlik payını kapıya bıraktı.
- Rampa kilidine ulaşılmadığı için Smac'in rampadaki davranışı ölçülmedi.

## Sahip seçenekleri (rampa ve dağ boşluğu kilidi)

- **(a)** Smac Hybrid / Lattice'i maliyet cezası ve ayak izi denetimiyle ayarlamak. Ayrı bir deney: birkaç keşif ve tam regresyon. Bugün denenen hâli kenara sokuldu.
- **(b)** Kapının dönüş modeli: şu an her dönüş komutu yerinde dönüş gibi süpürülüyor. İleri giderken yay süpürmesiyle denetlemek rampada direksiyona izin verir. Güvenlik zinciri değişikliği; ADR ve sahip onayı gerekir.
- **(c)** Eğim penceresinin basamağın öbür yanındaki zemini dışlaması. Rampa koridorunu ~0.8 m genişletir, ama çukur kenarındaki bandı da daraltır. 0.92 m çukur kuralına karşı ölçülmeli; güvenlik zinciri, sahip kararı.
- **(d)** Görev planında rampayı tek şeritli yol saymak: rampanın iki ucuna ara hedef koyup araç rampadayken dönüş istememek. Operatör / görev düzeyi, kontrat değişmez.

## Keşif 2: rampa tek şeritli yol, ara hedeflerle (seçenek d; 2026-12-09 17:06–17:56, sayılmaz)

Kayıtlar `~/ika_r18_runs/ramp1` (`battery_wp.py`, `bat_c*`, `drift3_c*`, `win_c*`).
- Kod saf `origin/develop` (`56e2338`; 028 + 033).
- Görev setinin kopyası: rampayı geçen her görevden önce iki ara hedef. "Wt" rampa tepesinin 2 m ötesi (−2.5, 0); "Wb" rampa dibinin 1.5 m ötesi (−11, 0). Böylece araçtan rampa üstünde dönmesi istenmez.

| | c1 | c2 |
|---|---|---|
| ara hedefler (Wt, Wb ×2) | 4/4, rampa çıkışı 34 s, inişi 40 s | 4/4 |
| B1, B2, B4a, B4b | 4/4 | 4/4 |
| B3, B5, B6 (ret) | 3/3 | 3/3 |
| B7, eve dönüş | 0/2: araç B5'ten sonra çukur yanında kilitli | 2/2 |
| çukur / hendek en yakın (`base_link`) | **0.80** / 1.09 m | 1.08 / **0.71** m |
| konum hatası (ortanca / p95) | 0.11 / 0.29 m | 0.12 / 0.26 m |

**Rampa:** iki koşuda da rampa kilidi hiç oluşmadı. Araç rampayı düz geçip dönüşlerini genişlikte yaptı.

**Sıradaki engel, çukur yanı:**
- `develop`'un yaklaşma davranışı (geçilemez hedefe "olabildiğince yaklaş") c1'de `base_link`'i çukura 0.80 m'ye getirdi; sahibin kuralı 0.92 m. Araç yan dönüktü, gövdenin yanı kenardan ~0.4 m uzaktaydı; düşme yok.
- Ardından araç çukur yanında kilitlendi (SHUTDOWN_002'deki çukur yanı kilidi). B7 ve eve dönüş düştü.
- Önceki 8 görev setinde B5'te en yakın mesafe 1.17–1.85 m'ydi. 034 gateway bekleme noktası çalıştığı koşuda 1.68 m'de durmuştu.

**Hendek köşesi:**
- c2 B1'de `base_link` hendeğin kuzey köşesinin çaprazından 0.71 m geçti (dünya −32.5, 1.5); sahibin kuralı 0.81 m.
- Ölçüm yatay mesafe; kayıtta yükseklik yok, araç o an platoda mıydı doğrulanmadı.
- Önceki görev setlerinde aynı değer 1.09–1.32 m.

**Güvenlik bulgusu:**
- İki eşik ihlali (0.80 / 0.92, 0.71 / 0.81) adaysız `develop` davranışı. Bu koşu sayılmaz, ama sahibe iletilir.
- Regresyonun çukur testi bu iki durumu (çukur ortası hedefine yaklaşma, hendek köşesinden çapraz geçiş) kapsamıyor.

**Sahip için sonuç:**
- Rampa kilidi görev düzeyinde ara hedeflerle önlenebiliyor (d).
- Çukur yanı için gateway bekleme noktası (EXP_NAV_031/034 kodu, `feature/gateway-standoff`) bu senaryonun ilacı.
- İkisinin birlikte görev setiyle ve tam regresyonla sınanması önerilir.

## Keşif 3: ara hedefler + gateway bekleme noktası (d + EXP_NAV_034; 2026-12-09 17:58–18:37, sayılmaz)

Kayıtlar `~/ika_r18_runs/ramp2`.
- Kod `feature/start-release-standoff` `4a27eee`: 034 adayı, yani `develop` 028 + 033 + gateway bekleme noktası; GNSS adayı yok.
- Görev seti Keşif 2'deki ara hedefli kopya.

| | c1 | c2 |
|---|---|---|
| B1, B2, B4a, B4b, B7, eve dönüş | **6/6** | **6/6** |
| ara hedefler | 4/4 | 4/4 |
| B3, B5, B6 (ret) | 3/3 | 3/3 |
| B5 bekleme noktası, çukura en yakın | 1.87 m | 1.78 m |
| bütün görevlerde çukur / hendek en yakın | 1.38 / 1.12 m | 1.40 / 1.23 m |
| `max_drop_1s` | ≤ 0.07 m | ≤ 0.07 m |
| konum hatası (ortanca / p95) | 0.14 / 0.42 m | 0.19 / 0.48 m |

**Sonuç:**
- Rampa kilidi ve çukur yanı kilidi iki koşuda da oluşmadı. Görev setinin bütün ölçütleri (EXP_NAV_034 G1–G3) bu iki koşuda geçerdi.
- Keşif 2'deki iki eşik ihlali (0.80 m, 0.71 m) bu koşularda görülmedi.
- Bu bir keşif: ön kayıt yok, tam regresyon yok, 2 koşu.

**Önerilen sonraki deney (sahip onayıyla):**
- 034 gateway bekleme noktasını tam regresyonla yeniden sınamak.
- Ara hedef kuralını görev düzeyinde (operatör ya da görev planlayıcı) bir özellik olarak tasarlamak.
- Çukur ortası yaklaşması ve hendek köşesi senaryolarını regresyona eklemek.

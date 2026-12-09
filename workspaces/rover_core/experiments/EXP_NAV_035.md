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

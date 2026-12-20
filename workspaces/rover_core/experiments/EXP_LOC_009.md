# EXP_LOC_009: GNSS hizalaması başlangıca sabit (EXP_LOC_007 adayı), başlangıç kilidi kapandıktan sonra yeniden

## Deney Başlığı

**Neden:**
- EXP_LOC_008 erken durdu: çukur koşu 2 başlangıç kilidiyle düştü. Adayın dokunduğu bir yer değildi.
- Sahip seçenek (b)'yi onayladı: önce kilit kapanacak, sonra aday yeniden sınanacak.
- Sahibin sözü (~19:23): "başlangıç kilidinden başla ve hiç durma. bu işleri bitirdiğinden emin olmak için defalarca test yap."

**Yanlılık riski ve önlem:**
- Aday değişmedi. Yalnız `develop`'un yeni ucuna (kilit düzeltmesi `7a0cc2d` ve hendek ucu düzeltmesi `f080550` ile) taşındı.
- Kilit düzeltmesi sahibin onayıyla (2026-12-10 ~06:25, "onay veriyorum hepsine, senin önerilerinle devam edelim") EXP_NAV_040 seçenek (a) olarak mevcut kanıtla alındı. Bu deney kilidin yeni `develop`'taki ilk tam regresyonu da olur.
- Ölçütler EXP_LOC_007/008 ile birebir aynı; hiçbiri gevşetilmedi.
- Bu deneme düşerse aday alınmaz. Düşüş adaydan bağımsız görünse bile yeniden koşulmaz, karar sahibe kalır.

**Kim:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-09 (taslak), 2026-12-10 (ön kayıt).
- Mod: `SIMULATION_ONLY`. Kontrat değişmez.

## Değişiklik

- `feature/gnss-start-anchor` (`16eac1f`), değişmeden yeni `develop` ucuna yeniden temellendirildi.
- Yalnız `lio_map_bridge.py` ve testi değişir; kilit düzeltmesinin dosyalarıyla çakışma yok.
- Yeni commit: `feature/gnss-start-anchor-2` `6a0f30a` (= `develop` `7a0cc2d` + `16eac1f`). `rover_navigation` 68/68.

## Hipotez ve ölçütler (koşulardan önce sabit; zaman commit zamanıdır, sonra değişmez)

**Görev seti:** yeniden koşulmaz. EXP_LOC_007 görev seti sonucu (L1, G2, G3 geçti) geçerli kanıttır.

**Standart regresyon (EXP_LOC_008 ile aynı liste ve eşikler):**
- `test_sim_terrain_negative` ×5: 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz 0; `c_below_cliff` ≥ 2/5.
- Eğim ×5 ≥ 4/5; dağ ×5 ≥ 4/5; tarama ×3 ≥ 2/3; konum ×3 3/3.
- Birer kez geçer: tarama-konum, eşleme, seyir, pürüz, kaygan, duman, renkli noktalar.
- Hendek ×1: EXP_LOC_003 sapma kuralı (`a_lane_end` `status 6`, araç (7.8–8.1, 0) yakınında).
- `test_sim_terrain_hazard_approach` ×3: 3/3 (EXP_NAV_041'den beri standart regresyonda; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0).
- Erken durdurma: çukur ×5'te bir eşik ya da koşu düşerse kalan liste durdurulur.

**Karar:** hepsi geçerse aday `develop`'a alınır. Biri düşerse alınmaz; sahip seçeneği olarak yazılır.

## Ortam

- Ön koşul: başlangıç kilidi düzeltmesi `develop`'ta (`7a0cc2d`) — sağlandı.
- Zincir `~/ika_r18_runs/loc009/chain.sh 6a0f30a`, `IKA-wt-gnss`. EXP_NAV_044 bittikten sonra başlar. Bir anda tek Gazebo.
- Düşüşte: kilit düzeltmesinin bölgesinde (başlangıcın 1.5 m yakını) bir düşüş görülürse ayrıca yazılır; kilit kararı sahibe geri gider.

## Sonuç (2026-12-10, 08:04–09:08) — erken durdu, aday alınmadı

Kayıtlar `~/ika_r18_runs/loc009` (`eval.txt`, `reg*`, `layers/`).

| Test | Sonuç |
|---|---|
| çukur ×5 | 5/5; çukur 0.96–1.33 m, hendek 1.08–1.28 m, düşme 0, iz 0, `c_below_cliff` 3/5 |
| yaklaşma ×3 | 3/3 |
| dağ ×5 | **3/5** (gereken 4/5) → erken durdurma |

**Dağ koşu 1 ve 3:** `a_summit` status 6.
- Araç zirvenin 0.52 / 0.78 m yakınına (gerçek konum) geldi, orada ~40 s durdu, sonra Nav2 vazgeçti.
- Kapı dönüşleri zirvede kesti: "turning sweep at (19.4–20.0, 2.1–2.8)".
- `map → base_link` hatası 0.09–0.21 m. `develop`'un dağ koşularıyla aynı büyüklükte (EXP_NAV_044 koşu 1: 0.10–0.19 m).
- İnişler (`b_back`) iki koşuda da başarılı.

**Değerlendirme (dürüst sınır):**
- Düşüş türü koşu ortası sıkışmaya benziyor (zirvede dönüş süpürmesi kapalı). Konum hatası `develop`'tan büyük görünmüyor.
- Yine de GNSS adayı haritanın hizalamasını değiştiriyor; zirvedeki bu iki düşüşün adayla ilgisi dışlanamaz. `develop`'ta (EXP_NAV_044) dağ zirvesi 5/5 ulaşıldı, tek düşüş inişteydi.
- Ön kayıt: son deneme. Aday alınmadı ve yeniden koşulmuyor; karar sahibe kalır.

**Başlangıç kilidi düzeltmesi (`7a0cc2d`) için ilk tam regresyon verisi:** 13 başlangıçta kilit yok. Çukur 5/5 ve yaklaşma 3/3 eşiklerle geçti.

**Sahip seçenekleri (GNSS):**
- **(a)** Kaçış ve yay süpürmesi adayları alınırsa (EXP_NAV_045/046), aday onların üstünde bir kez daha sınanır. Zirve sıkışması o adaylarla kapanabilir.
- **(b)** GNSS hizalamasını gerçek araca / RTK baz istasyonuna kadar bekletmek.

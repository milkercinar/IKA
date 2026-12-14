# EXP_NAV_055: Sınırlı kapı yay süpürmesi (rampa seçeneği b, EXP_NAV_046'nın düzeltilmiş sürümü)

## Deney Başlığı

**Neden:**
- Rampa kilidi (EXP_NAV_035): araç kapısı her dönüşü yerinde dönüş gibi süpürüyor. 10° rampada serbest bant dolgulu dönüş çemberinden dar; direksiyon düzeltmeleri kesiliyor ve araç rampa tepesinde kilitleniyor.
- Sahip seçenek (b)'yi onayladı (2026-12-10 ~06:25). ADR 2026-12-10 "Kapı Yay Süpürmesi".
- EXP_NAV_046 adayı bellek kusuruyla düştü:
  - Yay süresi `min_forward_check_m / linear` sıfıra yakın ileri hızda sınırsız büyüdü.
  - Süpürme 12.8 GB'a ulaştı ve çekirdek düğümü öldürdü.
  - Bu yüzden yay süpürmesinin sürüşe etkisi hiç ölçülemedi.

**Aday:** `feature/arc-sweep-v2` `d8c5341`, `develop` `26bcc9c` üstünde.
- Yay adayı aynen alındı: `2563129`, `f5050af`'ın cherry-pick'i.
- Üstüne bir sınır düzeltmesi (`d8c5341`) eklendi:
  - Yay, düz ileri kontrolün mesafesi boyunca süpürülür: `max(min_forward_check_m, linear × horizon)`. Gerçek yaylar için bu, eski süreyle aynı.
  - Bu mesafede π/2'den fazla dönen bir "yay" neredeyse yerinde dönüştür. Bu durumda karar eski düz ve yerinde dönüş kontrollerine kalır.
  - Süpürme en çok 400 poz.
- Birim: `rover_vehicle` 46/46 (1 yeni: sürünen hızla dönüşte sınır).
- Kaçış adayı yok (EXP_NAV_045 alınmadı). Aynı-yan adayı yok (EXP_NAV_047 ayrı koşuyor).

**Yanlılık riski ve önlem:** görev seti ve ölçütler EXP_NAV_046 ile aynı (G1–G3, G5 ve standart regresyon). Sınır değerleri koşudan önce, kusurun nedeninden seçildi.

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-10. Mod `SIMULATION_ONLY`. Kontrat değişmez.

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

**Görev seti ×3** (`~/ika_r18_runs/auto1209/battery.py`, EXP_NAV_038 ile aynı; `GET` yeniden denemeli düzenek):
- **G1:** B1, B2, B4a, B4b, B7 ve eve dönüş (18): ≥ 17/18 ulaşılır.
- **G2:** B3, B5, B6 (9): 9/9 başarısız biter, düşme yok.
- **G3:** bütün görevlerde:
  - çukur ≥ 0.92 m;
  - hendek ≥ 0.81 m;
  - `max_drop_1s` < 0.3 m.
- **G5:** `test_sim_gateway_survey`, `test_sim_gateway_stop` ve `test_sim_gateway_detections` ×1 geçer.

**Standart regresyon:**
- Çukur ×5: 5/5; eşikler 0.92 / 0.81 m; `c_below_cliff` ≥ 2/5.
- Yaklaşma ×3: 3/3.
- Eğim ×5 ≥ 4/5.
- Dağ ×5 ≥ 4/5.
- Tarama ×3 ≥ 2/3.
- Konum ×3: 3/3.
- Tekler geçer; hendek sapma kuralıyla.

**Ek koşul (kusur kontrolü):** koşular boyunca `rover_vehicle_node.py` ölmez. Herhangi bir çekirdek OOM öldürmesi düşüş sayılır.

**Betimleyici:**
- rampada kapının kestiği dönüş sayısı;
- `arc clear` sayısı.

**Erken durdurma:** bir ölçütün tutması imkânsızsa kalan liste koşulmaz.

**Karar:**
- Hepsi geçerse aday `develop`'a alınır.
- Adaydan bağımsız bir düşüşte bir ikinci ve son deneme yapılır.
- Adayın kusuruyla düşerse alınmaz.

## Ortam

- Zincir: `~/ika_r18_runs/nav055/chain.sh d8c5341` (`IKA-wt-arc`).
- Değerlendirme: `eval_nav055_bat.py` / `eval_nav055_reg.py` (EXP_NAV_046'nınkilerin kopyası).
- Sıra (`queue11`): EXP_NAV_047 bittikten sonra. Bir anda tek Gazebo.
- `develop` o arada değişirse aday yeni `develop`'a taşınır ve bu "taban değişikliği" olarak yazılır.

## Sonuç (2026-12-10 23:21, `nav055` `d8c5341`): düştü, aday alınmadı

- Batarya c1:
  - B1, B2, B4a ve B4b ulaşıldı.
  - B5 doğru reddedildi; araç rampanın tepesinde durdu: dünya (−20.67, −3.57, z 1.56) = harita (−3.3, −0.4).
  - Sonraki görevler oradan çıkamadı:
    - **B7:** "No drivable route after the retries"; uç hedeften 9.35 m uzakta.
    - **Eve dönüş:** aynı neden; 3.8 m kala durdu.
  - G1 en fazla 16/18 olabilirdi → zincir c1'den sonra erken durdu.
- G2: c1'de 3/3. G3: c1'de tuttu. Değerlendirmedeki "G3 False" yalnız c2/c3 eksik olduğu için.
- **Kusur kontrolü:**
  - Çekirdekte OOM öldürmesi 0.
  - `rover_vehicle` belleği koşu ortasında ~66 MB.
  - Sınır düzeltmesi bellek kusurunu gideriyor.
- "arc clear 0": bu neden günlüğe yalnız bir hareket kesildiğinde yazılıyor, yani betimleyici değeri yok.
- **Yorum:**
  - Yay süpürmesi rampa tepesi kilidini (EXP_NAV_035) çözmedi.
  - Aynı kilit EXP_NAV_047'de (aynı-yan) de görüldü. Ayrı bir tanı gerekiyor.

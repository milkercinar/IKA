# EXP_NAV_040: Başlangıç kilidi düzeltmesi v2 (`6bbe200`), ikinci ve son deneme

## Deney Başlığı

**Neden ikinci kez:**
- EXP_NAV_039 çukur koşu 2'de düştü. Düşüş adayın dokunmadığı yerden geldi: rampa inişinden sonra 0.45 m konum hatası, `c_below_cliff` hedefe 0.64 m (sınır 0.6). 129 koşuda ilk kez.
- Aynı gerekçeyle EXP_LOC_008 de bir kez yeniden koşulmuştu (kapanışta köprü çökmesi). Bu deney o kuralı izler.

**Yanlılık riski ve önlem:**
- Bir adayı geçene kadar yeniden koşmak sonucu yanıltır. Bu yüzden bu ikinci ve **son** deneme.
- Aday ve ölçütler EXP_NAV_039 ile birebir aynı; hiçbiri gevşetilmedi.
- 040 de düşerse aday alınmaz, karar sahibe kalır.

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-09.
- Dayanak: "başlangıç kilidinden başla ve hiç durma. bu işleri bitirdiğinden emin olmak için defalarca test yap." (~19:23)
- Mod: `SIMULATION_ONLY`. Kontrat değişmez.

## Değişiklik

`feature/start-lock-view-v2` (`6bbe200`), değişmeden. Ayrıntı EXP_NAV_039.

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

EXP_NAV_039 ile aynı:
- **Regresyon** (sıra: çukur, dağ, eğim, gerisi): çukur ×5 5/5, çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz 0, `c_below_cliff` ≥ 2/5; dağ ×5 ≥ 4/5; eğim ×5 ≥ 4/5; tarama ×3 ≥ 2/3; konum ×3 3/3; tekler geçer (hendek sapma kuralıyla).
- **K1:** 30 başlangıçta (çukur ×5, eğim ×5, ölçüm ×20) başlangıcın 1.5 m yakınında dönüş reddi 0.
- **K2:** aynı 30 başlangıçta ilk 90 s'de başlangıcın 1.3 m yakınında ölümcül hücre 0.
- **K3:** ölçüm koşularında araç 60 s'de ≥ 5 m (20/20).
- **Erken durdurma:** bir ölçütün tutması artık imkânsızsa kalan liste koşulmaz.
- EXP_NAV_039'un iki koşusu bu deneye sayılmaz; 30 başlangıç bu deneyde yeniden toplanır.

**Karar:**
- Hepsi geçerse aday `develop`'a alınır: dosyalar `6bbe200` ile aynı.
- Biri düşerse alınmaz ve yeniden koşulmaz. Sahip seçeneği yazılır (ör. GNSS adayıyla birlikte tek aday).

## Ortam

- Zincir `~/ika_r18_runs/nav040/chain.sh 6bbe200`, `IKA-wt-lock`; değerlendirme `eval_nav040.py` (039'unkiyle aynı).
- EXP_NAV_038 (koridor ara noktaları) zinciri bittikten sonra başlar. Bir anda tek Gazebo.

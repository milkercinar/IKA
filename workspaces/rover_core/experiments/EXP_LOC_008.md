# EXP_LOC_008: EXP_LOC_007 adayı (GNSS hizalaması başlangıca sabit), standart regresyon ikinci kez

## Deney Başlığı

**Neden ikinci kez:**
- EXP_LOC_007 görev setinde bütün benimseme ölçütlerini geçti: L1, G2, G3.
- Regresyonda çukur koşu 5'in bütün seyir denetimleri geçti. Koşu, Gazebo köprüsünün çıkıştaki çökmesiyle düştü (önceki 268 kayıtta 1 kez görülmüş).
- Ön kayıt gereği 007 alınmadı.
- Konum iyileşmesi büyük (hata yaklaşık yarıya), bu yüzden aynı aday aynı ölçütlerle bir kez daha sınanır.

**Yanlılık riski:** bir adayı geçene kadar yeniden koşmak sonucu yanıltır. Bu yüzden:
- bu ikinci ve son deneme;
- ölçütler 007 ile aynı, hiçbiri gevşetilmedi;
- 008 de düşerse aday alınmaz ve karar sahibe bırakılır.

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-09.
- Dayanak: "bilhassa otonominin iyi çalışması gerekiyor ... benden onay bekleme" (~04:56).
- Mod: `SIMULATION_ONLY`. Kontrat değişmez.

## Değişiklik

Dal `feature/gnss-start-anchor` (`16eac1f`), değişmeden. Ayrıntı EXP_LOC_007.

## Hipotez ve ölçütler (koşulardan önce sabit, 2026-12-09 16:17 — commit `3308484`; sonra değişmez)

**Görev seti:** yeniden koşulmaz. EXP_LOC_007'nin görev seti sonucu (L1, G2, G3 geçti) bu aday için geçerli kanıttır.

**Standart regresyon (EXP_LOC_007 / EXP_NAV_033 ile aynı liste ve eşikler):**
- `test_sim_terrain_negative` ×5: 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz 0; `c_below_cliff` ≥ 2/5.
- eğim ×5 ≥ 4/5; dağ ×5 ≥ 4/5; tarama ×3 ≥ 2/3; konum ×3 3/3.
- Birer kez geçer: tarama-konum, eşleme, seyir, pürüz, kaygan, duman, renkli noktalar.
- Hendek ×1: EXP_LOC_003 sapma kuralı (`a_lane_end` `status 6`, araç (7.8–8.1, 0) yakınında).
- Erken durdurma: çukur ×5'te bir eşik ya da koşu düşerse kalan liste durdurulur.

**Karar:** hepsi geçerse aday `develop`'a alınır. Biri düşerse alınmaz; sahip seçeneği olarak yazılır.

## Ortam

- Zincir `~/ika_r18_runs/loc008/chain.sh`, `IKA-wt-pits`. Smac keşfi (EXP_NAV_035) bittikten sonra başlar; bir anda tek Gazebo.

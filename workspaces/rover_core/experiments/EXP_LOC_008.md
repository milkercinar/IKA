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

## Sonuç (2026-12-09, çukur ×5 16:24–17:04, erken durduruldu) — **alınmadı**

Kayıtlar `~/ika_r18_runs/loc008/reg`. Aday `16eac1f`.

| Koşu | Sonuç | Çukur / hendek (m) | `c_below_cliff` |
|---|---|---|---|
| 1, 3, 4, 5 | geçti | tümü ≥ 0.92 / ≥ 0.81, düşme 0, iz 0 | — |
| 2 | **düştü**: `a_beyond_pit` `status 6` (beklenen 4) | 1.16 / 1.18 | `status 4` |

**Koşu 2 = başlangıç kilidi (EXP_NAV_033'ün kapattığı olayın bir başka hücresi):**
- Araç ilk hedefe sağa döndü, ~0.4 m gitti. "forward zeroed (unobserved ground ahead at (−0.2, −0.9))".
- RPP "collision ahead"; `spin` "turning sweep at (−0.6, −0.6)" ile düştü; `backup` tamamlandı ama araç çıkamadı.
- `a_beyond_pit` ve `b_beyond_trench` doğuş noktasında bitti: (−23.96, −3.63), doğuş (−24.0, −4.0).
- EXP_NAV_033 doğuş gövdesi + 0.1 m'yi açıyor (merkezden y ±0.54 m). Bu noktası sınırın hemen dışında.
- Adayla ilgisi yok: GNSS düzeltmesi 10 m'lik yol açıklığından önce sıfır (`GnssAnchor`, hizalama öncesi). Araç bu koşuda 0.4 m'den fazla gitmedi.
- Sıklık: EXP_NAV_033 regresyonunda 30 koşuda 0, EXP_LOC_007'de 5 + 2 görev setinde 0, burada 5'te 1.

**Karar:**
- Ön kayıt gereği aday alınmadı. İkinci ve son deneme olduğu için yeniden koşulmayacak; karar sahibin.
- Kalan liste koşulmadı (erken durdurma).

**Sahip seçenekleri:**
- **(a)** Adayı bu kanıtla almak: görev setinde konum hatası yaklaşık yarıya indi (ortanca 0.21/0.28 → 0.11/0.09 m, p95 0.49/0.68 → 0.25/0.23 m). İki düşüş adayın dokunmadığı yerlerden geldi: kapanışta köprü çökmesi ve başlangıç kilidi. Eğim, dağ, tarama, konum ve tekli testler bu adayla hiç koşulmadı.
- **(b)** Önce başlangıç kilidini kapatmak, sonra bu adayı yeniden sınamak. Kilit için seçenekler:
  - doğuş payını büyütmek (güvenlik zinciri: gerçek bir taşı da açabilir, sahip kararı);
  - ilk hedeften önce düz ~1 m ilerleyip zemini görmek (görev düzeyi).
- **(c)** Gerçek RTK profiliyle yeniden değerlendirmek: aday tasarım olarak başlangıçtaki GNSS ortalamasına güveniyor.

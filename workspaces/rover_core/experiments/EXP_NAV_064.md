# EXP_NAV_064: GNSS sabitlemesi + bekleme noktasına geçiş + yay süpürmeli dönüş kapısı

## Deney Başlığı

**Neden:**
- EXP_NAV_063'te G1 16/18, G2 9/9, G3 tuttu, L1 üç koşuda geçti. Ret sonrası sıkışma görülmedi.
- Tek kayıp c3'te: B5'e giderken araç rampada, (−4.90, −0.30)'da, kaldı. 062 c3'te de aynısı oldu.
- `rover_vehicle` harita kapısı ileri giderken verilen küçük dönüş komutlarını da en az 0.35 rad'lık yerinde dönüş süpürmesiyle (dolgu 0.1) denetliyor. Araç eksenden 0.3 m kaymışken süpürme rampanın güney bandına değiyor, yön düzeltmesi sıfırlanıyor.
- Sahibin onayladığı (b) seçeneği bunu hedefliyor: ileri giderken dönüş, aracın izleyeceği yay boyunca denetlenir (ADR 2026-12-10 "Kapı yay süpürmesi").
- EXP_NAV_055 (sınırlı yay) G1'de düşmüştü. O taban GNSS'sizdi; konum kayması rampa bandını 0.4–0.8 m daraltıyordu (EXP_NAV_059 teşhisi). Bu deney yay süpürmesini GNSS'li tabanda sınıyor.

**Aday:** `feature/gnss-standoff-arc-064` `c9ca05f` = EXP_NAV_063 adayı `5bba51e` + EXP_NAV_046/055 commit'lerinin cherry-pick'i (`2563129`, `d8c5341`):
- `rover_vehicle`: `arc_turns: true`. İleri giderken dönüş, yay boyunca dolgulu ayak iziyle (ölümcül) ve çıplak ayak iziyle (ölümcül ya da bilinmeyen) denetlenir. Mesafe ileri denetimiyle aynı.
- Yay π/2'den fazla dönüyorsa eski denetimler geçerli. En çok 400 poz (EXP_NAV_046 bellek taşması düzeltmesi).
- Güvenlik zinciri değişikliği; ADR kabul edildi (2026-12-10).
- Birim: `rover_vehicle` 47/47; `rover_gateway` 70/70; `rover_navigation` + `rover_survey` + `rover_hazard` 190/190. Doğrulayıcılar 6/6.
- Kontrat değişmez.

**Yanlılık riski ve önlem:**
- Ölçütler EXP_NAV_059–063 ile aynı.
- Zincirde OOM denetimi var: OOM öldürmesi kusur sayılır ve zincir durur.

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-11. Mod `SIMULATION_ONLY`.

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

- **G1:** B1, B2, B4a, B4b, B7 ve eve dönüş (18): ≥ 17/18.
- **G2:** B3, B5, B6 (9): 9/9 başarısız biter.
- **G3:** çukur ≥ 0.92 m, hendek ≥ 0.81 m, `max_drop_1s` < 0.3 m.
- **L1:** her batarya koşusunda konum hatası ortanca ≤ 0.20 m ve p95 ≤ 0.45 m.
- **R:** rampa sondası 12/12 ve eve dönüş.
- **G5:** `gateway_survey`, `gateway_stop` ve `gateway_detections` ×1.
- **Standart regresyon ve tekler:** EXP_NAV_058 listesi.
  - Çukur ×5: 5/5; eşikler 0.92 / 0.81 m; `c_below_cliff` ≥ 2/5.
  - Yaklaşma ×3: 3/3.
  - Dağ ×5 ≥ 4/5.
  - Eğim ×5 ≥ 4/5.
  - Tarama ×3 ≥ 2/3.
  - Konum ×3: 3/3.
  - Tekler.
  - Hendek sapma kuralıyla geçer.

**Betimleyici:** rampa çevresindeki dönüş sıfırlamaları, yolda bekleme noktasına geçiş, başlangıç bloğu, `wedge.py`.

**Erken durdurma ve karar:**
- Bir ölçütün tutması imkânsızsa kalan liste koşulmaz.
- Hepsi geçerse `c9ca05f` `develop`'a alınır, ardından EXP_FULL_002 ön kayda alınır.
- Bağımsız düşüşte (yalnız `wedge.py` penceresi ya da simülatör/düzenek çökmesi) bir ikinci ve son deneme yapılır. OOM öldürmesi bağımsız sayılmaz.
- Adayın kusuruyla düşerse alınmaz.
- Hiçbir sonuç zemini "güvenli/temiz/mayınsız" olarak etiketlemez.

## Ortam

- Zincir: `~/ika_r18_runs/nav064/chain.sh c9ca05f` (`IKA-wt-lock`).
- Değerlendirme: `eval_nav064_bat.py`, `eval_nav064_reg.py`.
- Bir anda tek Gazebo.

## Sonuç (2026-12-11 14:44)

**Karar: BAŞARISIZ — alınmadı.** L1 c1'de düştü; zincir erken durdu (14:43:05).

- **Batarya c1:** G1 6/6 (B1, B2, B4a, B4b, B7, eve dönüş). G2 3/3. G3 tuttu (çukur ≥ 1.65 m, hendek ≥ 1.36 m).
- RPP "collision ahead" 6. Önceki adaylarda 79–444 arasındaydı.
- Rampa çevresinde dönüş sıfırlaması 0. Yolda bekleme noktasına geçiş 1.
- **L1:** ortanca 0.26 m, p95 0.48 m → FAIL (eşik 0.20 / 0.45).
- `wedge.py` uygulanmadı; düşüş takılma değil.

**L1 neden düştü (konum kodu 062/063 ile aynı):**
- GNSS hizalaması dönmeyi başlangıç bloğu ortalaması etrafında kestiriyor. Bu koşuda +179.30° bulundu, gerçek 180°. Diğer koşularda sapma 0.01–0.41° idi.

| Koşu | Dönme sapması | L1 ortanca |
|---|---|---|
| LOC_007 | 0.07–0.10° | 0.09–0.11 m |
| 062/063 | 0.01–0.30° | 0.12–0.17 m |
| 061 | 0.41° | 0.20 m |
| 064 | 0.70° | 0.26 m |

- Başlangıç bloğu 42 ölçüm. 0.5 m GNSS gürültüsüyle ortalamanın hatası ≈ 0.08 m; 10–20 m kolda bu 0.2–0.4° dönme hatası demek. LOC_007'de araç 5 dakika beklediği için blok ~1000 ölçümdü.
- Sentetik karşılaştırma (16 tohum): dönmeyi ağırlık merkezine göre kestirmek ya da 80 m'de dondurmak tutarlı bir iyileşme vermedi. Kod değişikliği yapılmadı.

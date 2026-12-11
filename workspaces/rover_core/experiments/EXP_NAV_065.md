# EXP_NAV_065: EXP_NAV_064 adayı, ilk görevden önce 60 s GNSS başlangıç beklemesiyle

## Deney Başlığı

**Neden:**
- EXP_NAV_064'te navigasyon c1'de kusursuzdu: G1 6/6, "collision ahead" 6, rampada dönüş sıfırlaması 0.
- Aday L1'de düştü (0.26 / 0.48 m). Neden, GNSS hizalamasının dönme tahmini: başlangıç bloğu 42 ölçüm (yaklaşık 9 s), 0.5 m simülasyon GNSS gürültüsüyle dönme 0.70° saptı.
- Dönme sapması ile L1 arasındaki ilişki dokuz koşuda tutarlı (EXP_NAV_064 tablosu). LOC_007'de araç başlangıçta ~5 dakika beklediği için sapma 0.07–0.10°, L1 0.09–0.11 m idi.

**Ne değişiyor (ortam, kod değil):**
- Batarya ve rampa sondasında, yığın hazır olduktan sonra ilk görevden önce 10 s yerine 60 s beklenir.
- 60 s, 5 Hz'de ≈ 250 başlangıç ölçümü demek.
- Bu bir işletme yöntemi: "araç açıldıktan sonra GNSS oturana kadar 1 dakika bekle." Gerçek RTK'da (UM982) başlangıç bloğu santimetre düzeyinde olacağından bekleme kısa olabilir.
- **Bu bir sahip kararı.** Sahip onaylamazsa bu deneyin sonucu yalnız "60 s beklemeyle" geçerlidir. Ana kayıtlarda açıkça belirtilir.
- Aday aynı: `feature/gnss-standoff-arc-064` `c9ca05f`. Kod değişikliği yok.

**Yanlılık riski ve önlem:**
- Aynı adayın, adaya bağlı bir düşüşten sonra yeniden sınanması. Ortam değişikliğiyle geçmeye çalışma riski var.
- Önlemler:
  - Eşikler aynen korunuyor (L1 dahil).
  - Değişiklik tek ve önceden yazılı.
  - Gerekçe, veri toplamadan önce dokuz koşudan çıkarıldı.
  - Sonuç hangi yönde olursa olsun kaydedilir.
  - Bu deney düşerse aynı aday bir daha bu ortam değişikliğiyle sınanmaz.

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-11. Mod `SIMULATION_ONLY`.

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

EXP_NAV_064 ile aynı:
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

**Betimleyici:** başlangıç bloğu ölçüm sayısı ve donma dönmesi; diğerleri EXP_NAV_064 gibi.

**Erken durdurma ve karar:**
- Bir ölçütün tutması imkânsızsa kalan liste koşulmaz.
- Hepsi geçerse `c9ca05f` `develop`'a alınır. 60 s bekleme işletme yöntemi olarak kayda girer ve sahibin onayına sunulur. Ardından EXP_FULL_002 ön kayda alınır.
- Bağımsız düşüşte (yalnız `wedge.py` penceresi ya da simülatör/düzenek çökmesi) bir ikinci ve son deneme yapılır. OOM öldürmesi bağımsız sayılmaz.
- Hiçbir sonuç zemini "güvenli/temiz/mayınsız" olarak etiketlemez.

## Ortam

- Zincir: `~/ika_r18_runs/nav065/chain.sh c9ca05f` (`IKA-wt-lock`). Fark yalnız bataryada ve rampa sondasında `sleep 60`.
- Değerlendirme: `eval_nav065_bat.py`, `eval_nav065_reg.py`.
- Bir anda tek Gazebo.

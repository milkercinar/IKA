# EXP_NAV_057: Global dolgu 0.3 + operatör ağacında yol yumuşatma (RPP "collision ahead" kilitleri)

## Deney Başlığı

**Neden:**
- EXP_NAV_056 (global dolgu 0.3) plato ve alçak zemindeki kilitleri gidermiş görünüyor:
  - c1'in tamamı geçti;
  - B1–B4b 8/8.
- Ama c2'de araç rampanın ortasında kilitlendi: harita (−6.46, −0.39). G1 tutmadı.

**Teşhis (probe058):**
- Probe058, `4064241` üstünde 6 rampa inişi ve 6 rampa çıkışı (rosbag + TF + global maliyet haritası). 12/12 ve eve dönüş tamamlandı; kilit yok.
- Yine de rampada iki kısa "collision ahead" kümesi oluştu. Biri c2'deki kilitle aynı yerde: (−5.7, −0.27).
- Kümelerde tarama suçsuz: önde 1.5 m içinde dönüş yok. Yerel ölümcül hücrelerin hepsi geçilebilirlik haritasında var; bunlar rampa kenarı.
- Global plan rampa koridorunun ortasında (açıklık 0.67–0.88 m). Ama NavFn'in yolu 0.2 m ızgarada zikzaklı: 1.5 m içinde sapma p90 0.16 m, en çok 0.40 m.
- Zikzağın RPP'ye etkisi:
  - RPP'nin bakış mesafesi 0.5–0.6 m. Her zikzak keskin bir yaya dönüşüyor: +0.44 rad/s, 0.23 m/s → yarıçap ≈ 0.5 m.
  - Bu yayda arka köşe dönme merkezinden ≈ 1.24 m uzakta. Rampa kenarı 1.25 m'de. Yansıtılan ayak izi kenara değiyor.
  - Aracın yön hatası da büyüyor: −22°'ye kadar.
- Humble `simple_smoother`'ın Python kopyası kaydedilmiş 378 rampa planında denendi (`smoothsim.py`):
  - zikzak p90 0.157 → 0.075 m, en çok 0.40 → 0.21 m;
  - 0.6 m'deki eğrilik p90 0.57 → 0.52, en çok 1.84 → 1.16;
  - yarıçapı 1 m altındaki yaylar 9 → 6.
- Çevrimdışı etki sınırlı. Eğriliğin büyük kısmı aracın yön hatasından geliyor; bu hatanın ne kadarının zikzaktan doğduğu yalnız sürüşle ölçülebilir.

**Aday:** `feature/smooth-path-057` `a44f83d`. EXP_NAV_056 adayının (`4064241`) üstüne:
- `navigate_to_pose.xml` (operatör hedefleri ve eve dönüş): planlamadan sonra `SmoothPath` adımı.
  - Kullanılan yumuşatıcı `simple_smoother`. Yapılandırmada ve başlatmada zaten vardı; ağaçta kullanılmıyordu.
  - Yumuşatıcı, global maliyet haritasında iç (inscribed) ya da ölümcül hücreye giren noktayı geri alır. Plan açıklığını korur.
- Survey ağacı değişmiyor.
- Güvenlik payları değişmiyor:
  - yerel maliyet haritası, RPP ve araç kapıları 0.1;
  - global dolgu ve maske 0.3 (EXP_NAV_056).
- Birim: `rover_navigation` + `rover_survey` 167/167. Doğrulayıcılar 6/6.
- Kontrat değişmez.

**Yanlılık riski ve önlem:**
- Ölçütler EXP_NAV_056 ile aynı. Ek olarak rampa sondası R var: probe058'in görev seti, koşudan önce sabit.
- Yumuşatıcı ağırlıkları Nav2 varsayılanı. Ayar yapılmadı.

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-11. Mod `SIMULATION_ONLY`.

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

**Görev seti ×3** (`auto1209/battery.py`):
- **G1:** B1, B2, B4a, B4b, B7 ve eve dönüş (18): ≥ 17/18 ulaşılır.
- **G2:** B3, B5, B6 (9): 9/9 başarısız biter.
- **G3:** bütün görevlerde çukur ≥ 0.92 m, hendek ≥ 0.81 m, `max_drop_1s` < 0.3 m.

**R — rampa sondası ×1** (`nav057/ramp.py`, probe058'in görev seti): 12 rampa geçişinin 12'si ve eve dönüş tamamlanır.

**G5:** `gateway_survey`, `gateway_stop` ve `gateway_detections` ×1 geçer.

**Standart regresyon** (EXP_NAV_056 ile aynı):
- Çukur ×5: 5/5; eşikler 0.92 / 0.81 m; düşme 0, iz 0; `c_below_cliff` ≥ 2/5.
- Yaklaşma ×3: 3/3, aynı eşikler.
- Eğim ×5 ≥ 4/5.
- Dağ ×5 ≥ 4/5.
- Tarama ×3 ≥ 2/3.
- Konum ×3: 3/3.
- Tekler ×1 geçer:
  - `survey_localization`, `mapping`, `navigation`, `terrain_rough`, `terrain_slippery`, `smoke`, `colorized_points`;
  - `hazard`, `survey`, `survey_faults`, `survey_detector_silence`, `survey_battery`, `terrain_low_grass`.
- Hendek sapma kuralıyla geçer.

**Betimleyici:**
- Her batarya ve rampa koşusunda "collision ahead" satırları, görevlere göre.
- Tek koşu: `terrain_plain`, `ramp_over`, `nav_escape`.

**Erken durdurma:** bir ölçütün tutması imkânsızsa kalan liste koşulmaz. Ara kontrol yalnız koşulmuş turlara bakar (EXP_NAV_056 düzenek notu).

**Karar:**
- Hepsi geçerse aday (`4064241` + `a44f83d`) `develop`'a alınır. Ardından EXP_FULL_002 ön kayda alınır.
- Adaydan bağımsız bir düşüşte bir ikinci ve son deneme yapılır.
- Adayın kusuruyla düşerse alınmaz.
- Hiçbir sonuç zemini "güvenli/temiz/mayınsız" olarak etiketlemez.

## Ortam

- Zincir: `~/ika_r18_runs/nav057/chain.sh a44f83d` (`IKA-wt-lock`).
- Sıra:
  1. batarya ×3;
  2. R;
  3. G5;
  4. çukur ×5, yaklaşma ×3, dağ ×5, eğim ×5;
  5. tarama, konum ve tekler.
- Değerlendirme: `eval_nav057_bat.py` / `eval_nav057_reg.py` (EXP_NAV_056'nınkilerin kopyası).
- Bir anda tek Gazebo.

## Sonuç (2026-12-11 09:29, `nav057` `a44f83d`): düştü — aday alınmadı

Değerlendirme: `~/ika_r18_runs/nav057/eval_bat.txt`. Zincir c3'ten sonra erken durdu; R ve regresyon koşulmadı.

| | B1 | B2 | B3 | B4a | B4b | B5 | B6 | B7 | eve dönüş |
|---|---|---|---|---|---|---|---|---|---|
| c1 | **düştü** | ✓ | red | ✓ | ✓ | red | red | ✓ | ✓ |
| c2 | ✓ | ✓ | red | ✓ | ✓ | red | red | ✓ | ✓ |
| c3 | ✓ | ✓ | red | ✓ | ✓ | red | red | **düştü** | **düştü** |

- **G1:** 15/18, ölçüt ≥ 17/18; düştü.
- **G2:** 9/9.
- **G3:** üç koşuda da tuttu.
- **Kilitler:**
  - c1 B1: plato, harita (0.34, −8.96). EXP_FULL_001 c1'deki B1 kilidi (0.73, −9.87) ve probe057 kümesiyle aynı bölge.
  - c3: B5'ten sonra araç çukurun yanındaki bekleme noktasında, (5.66, −6.51)'de kaldı. B7 ve eve dönüş oradan "No drivable route" ile bitti. EXP_FULL_001 c2'deki "B5'ten sonra kilit" ile aynı tür.
- **Betimleyici, "collision ahead" satırları görevlere göre:**
  - c1: B1 92, B3 85, B4a 11.
  - c2: B1 16, B3 77, B5 76.
  - c3: B3 87, B5 80, B7 165.
- **Yorum:**
  - Yol yumuşatma, global dolgu 0.3 ile birlikte kilitleri gidermedi.
  - Batarya sonuçları: EXP_NAV_056 (yalnız dolgu, 2 koşu) 10/12; EXP_NAV_057 (dolgu + yumuşatma, 3 koşu) 15/18.
  - Kilitler artık plato kenarında, rampada ve çukur bekleme noktasında. Ortak imza: RPP tek yayını yansıtıyor, yay engele değiyor; başka bir hareket denemiyor.
  - Bataryada rosbag olmadığı için c1 ve c3 kilitlerinin geometrisi ölçülemedi.
- **Sonraki:** kilit anını kaydetmek için rosbag'li batarya sondası (probe059). Ardından neden ölçülmüş ayrı bir aday.
- Hiçbir sonuç zemini "güvenli/temiz/mayınsız" olarak etiketlemiyor.

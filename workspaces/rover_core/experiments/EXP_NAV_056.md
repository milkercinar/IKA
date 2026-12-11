# EXP_NAV_056: Global maliyet haritası dolgusu 0.1 → 0.3 (RPP "collision ahead" kilidi)

## Deney Başlığı

**Neden:**
- EXP_FULL_001'in E ölçütü düştü:
  - B1 c1 platoda (harita (0.73, −9.87)) kilitlendi;
  - c2'de araç B5'ten sonra (4.39, −12.04)'te kilitlendi.
  - İkisinde de RPP her denemede "collision ahead" verdi.
- Aynı imza rampada (probe056), EXP_NAV_047 ve EXP_NAV_055'in rampa tepesi kilitlerinde de görüldü.

**Teşhis (probe057):**
- Probe057, `3536a5d` üstünde bataryanın tek koşusu. Kaydedilenler:
  - yerel maliyet haritası, yayımlanan ayak izi;
  - plan, LiDAR taraması, hız komutları;
  - odometri (rosbag) ve harita katmanı dökümleri.
- Batarya kusursuz bitti. Yine de `sim.log`'da 7 "collision ahead" kümesi var:
  - 2'si B1 sırasında, platoda;
  - 5'i B3'te. B3 kaya dibi, reddedilmesi beklenen hedef.
- Kümelerde yerel haritadaki ölümcül (100) hücreler aracın 1.0–2.0 m önünde.
  - Bunların neredeyse hepsi geçilebilirlik haritasındaki gerçek engellerin 0.3 m yakınında.
  - Yani "tarama katmanı fazladan engel çiziyor" hipotezi tutmadı.
- B1 kümelerinde global plan, ölümcül hücre merkezlerinden 0.41–0.42 m uzaktan geçiyor.
- **Neden 1, global taraf:**
  - Global şişirme 0.2 m hücrede merkezden merkeze ölçüyor.
  - Dolgu 0.1 ile iç yarıçap 0.486 m. Ölümcül merkeze 0.566 m uzaklıktaki hücre serbest sayılıyor.
  - NavFn'in gradyan yolu köşeleri bunun da içine kesiyor.
- **Neden 2, yerel taraf:**
  - Yerel harita aynı 0.2 m hücreyi 0.05 m'de tam kare olarak çiziyor; kenarı merkezden 0.1 m önde.
  - Gerçek açıklık ≈ 0.32 m kalıyor. Dolgulu gövdenin yarı genişliği 0.486 m.
  - RPP'nin tam ayak izi kontrolü bu yüzden haklı olarak çarpışma görüyor.
  - Yeniden planlama aynı yolu verdiği için kilit tekrarlanıyor.

**Aday:** `feature/global-padding-056` `4064241`, `develop` `d265dac` üstünde.
- `nav2_simulation.yaml`: yalnız global maliyet haritasında `footprint_padding` 0.1 → 0.3. İç yarıçap 0.686 m.
  - Gerekçe: yerel yarı genişlik 0.486 + yarım hücre 0.1 + yol payı 0.1.
  - Değişmeyenler (0.1 kalır):
    - yerel maliyet haritası;
    - RPP'nin çarpışma kontrolü;
    - `rover_vehicle` kapıları;
    - `map_projection`'ın kendi ayak izi serbest bırakma payı.
- `hazard_simulation.yaml`: `mask.footprint_padding_m` 0.10 → 0.30.
  - Maske global dolguya eşit olmalı (birim testi). Nav2 filtreleri şişirmediği için maske ayak izini kendisi taşır.
  - Böylece bölge kaçınma payı da 0.2 m büyür. Daha tutucu bir yön; güvenlik zinciri gevşemiyor.
- Dar geçit tutarlılığı:
  - 0.3 dolgu, eksen boyunca hücre merkezleri ≤ 1.4 m olan açıklığı kapatıyor.
  - Dar geçit kuralı (EXP_NAV_054) zaten ≤ 1.5 m'yi kapatıyor. Yeni bir kapanma beklenmiyor.
  - Plato rampası 3.0 m genişliğinde; haritada kenar hücreleri ±0.8 m'de. Merkez hattı açık kalır (her iki yana 0.8 m > 0.686 m).
- Birim:
  - `rover_hazard`, `rover_survey` ve `rover_navigation` birlikte 177/177 geçiyor.
  - Doğrulayıcılar 6/6.
- Kontrat değişmez. Topic, frame ve şema değişmez.

**Yanlılık riski ve önlem:**
- Görev seti ve ölçütler EXP_NAV_046/047/055 ile aynı: G1–G3, G5 ve standart regresyon.
- Dolgu tek bir değer olarak, koşudan önce teşhisten hesaplandı. Koşular arasında ayar yapılmaz.

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-11. Mod `SIMULATION_ONLY`.

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

**Görev seti ×3** (`~/ika_r18_runs/auto1209/battery.py`; `GET` yeniden denemeli düzenek):
- **G1:** B1, B2, B4a, B4b, B7 ve eve dönüş (18): ≥ 17/18 ulaşılır.
- **G2:** B3, B5, B6 (9): 9/9 başarısız biter, düşme yok.
- **G3:** bütün görevlerde çukur ≥ 0.92 m, hendek ≥ 0.81 m, `max_drop_1s` < 0.3 m.
- **G5:** `test_sim_gateway_survey`, `test_sim_gateway_stop` ve `test_sim_gateway_detections` ×1 geçer.

**Standart regresyon:**
- Çukur ×5: 5/5; eşikler 0.92 / 0.81 m; düşme 0, iz 0; `c_below_cliff` ≥ 2/5.
- Yaklaşma ×3: 3/3, aynı eşikler.
- Eğim ×5 ≥ 4/5.
- Dağ ×5 ≥ 4/5.
- Tarama (`survey_lidar`) ×3 ≥ 2/3.
- Konum ×3: 3/3.
- Tekler ×1 geçer:
  - `survey_localization`, `mapping`, `navigation`, `terrain_rough`, `terrain_slippery`, `smoke`, `colorized_points`.
  - Bu adayın dokunduğu zincirler: `hazard` (maske), `survey`, `survey_faults`, `survey_detector_silence`, `survey_battery`, `terrain_low_grass`.
- Hendek sapma kuralıyla geçer: `a_lane_end` durum 6, yerel (7.8–8.1, |y| ≤ 0.3).

**Betimleyici:**
- Her batarya koşusunda `sim.log`'daki "collision ahead" satır sayısı. Karşılaştırma: EXP_FULL_001 c1/c2 ve probe057.
- Tek koşu: `terrain_plain` (geçmiş 46/51), `ramp_over` (5/7), `nav_escape`.

**Erken durdurma:** bir ölçütün tutması imkânsızsa kalan liste koşulmaz.

**Karar:**
- Hepsi geçerse aday `develop`'a alınır. Ardından EXP_FULL_001'in A/B/E ölçütleriyle yeni bir geçmişe dönük tam sınama (EXP_FULL_002) ön kayda alınır.
- Adaydan bağımsız bir düşüşte bir ikinci ve son deneme yapılır.
- Adayın kusuruyla düşerse alınmaz. Teşhis kaydedilir.
- Hiçbir sonuç zemini "güvenli/temiz/mayınsız" olarak etiketlemez.

## Ortam

- Zincir: `~/ika_r18_runs/nav056/chain.sh 4064241` (`IKA-wt-lock`). Sıra nav055'tekiyle aynı:
  1. batarya ×3;
  2. G5;
  3. çukur ×5, yaklaşma ×3, dağ ×5, eğim ×5;
  4. tarama, konum ve tekler.
- Değerlendirme: `eval_nav056_bat.py` / `eval_nav056_reg.py` (EXP_NAV_055'inkilerin kopyası, tekler listesi genişletildi).
- Bir anda tek Gazebo.
- Teşhis araçları: `probe057/` (rosbag, katman dökümleri). Betikler: scratchpad `bagcheck3.py`, `planview.py`.

## Düzenek notu (2026-12-11 07:35)

- Zincir c1'den sonra 07:35'te "ölçüt düştü" diyerek erken durdu. Oysa c1'in sonucu: G1 6/6, G2 3/3, eşikler tuttu.
- Neden düzenek hatası: ara kontrol, değerlendiricinin "G3 False" satırına bakıyordu. Değerlendirici bu satırı koşulmamış c2/c3 eksik olduğu için yazıyor. Aynı yan etki EXP_NAV_055 sonucunda not edilmişti.
- Düzeltme:
  - Değerlendirici ayrıca "G3 measured so far" satırını yazıyor. Bu satır eşikleri yalnız var olan koşular üzerinden hesaplıyor.
  - Ara kontrol bu satıra bakıyor.
  - Son karar, eksik koşuyu yine düşüş sayıyor.
- Ölçütler değişmedi. c1 verisi geçerli: aynı commit, aynı düzenek.
- Zincir `RUNS="c2 c3"` ile c2'den sürdürüldü. İlk kısmın günlüğü: `chain_part1.log`.

## Sonuç (2026-12-11 07:55, `nav056` `4064241`): düştü — aday alınmadı

Değerlendirme: `~/ika_r18_runs/nav056/eval_bat.txt`. Zincir c2'den sonra 07:54'te erken durdu: G1 en fazla 16/18 olabilir.

| | B1 | B2 | B3 | B4a | B4b | B5 | B6 | B7 | eve dönüş |
|---|---|---|---|---|---|---|---|---|---|
| c1 | ✓ | ✓ | red | ✓ | ✓ | red | red | ✓ | ✓ |
| c2 | ✓ | ✓ | red | ✓ | ✓ | red | red | **düştü** | **düştü** |

- **G1:** 10/12; ölçüt (≥ 17/18) tutamaz.
- **G2:** 6/6.
- **G3:** iki koşuda da tuttu: çukur ≥ 1.68 m, hendek ≥ 1.21 m, `max_drop_1s` ≤ 0.07 m.
- **c2 düşüşü:**
  - Araç B5 için rampaya çıkarken rampanın ortasında kaldı: harita (−6.46, −0.39), z 1.01. probe056'daki rampa kilidiyle aynı yer (−5.7, −0.3).
  - B5 orada "GOAL_NOT_TRAVERSABLE" ile bitti; reddedilmesi beklenen hedef.
  - B7 ve eve dönüş oradan "No drivable route" ile bitti. RPP her yeni yolda "collision ahead" verdi.
- **Betimleyici, "collision ahead" satırları:**
  - c1: 155, hepsi B3 ve B5'te. İkisi de ret görevi; ulaşma görevlerinde 0. probe057'de B1'de 2 küme vardı.
  - c2: B3 90, B4b 4, B5 85, B7 80, eve dönüş 90.
- **Yorum:**
  - Aday plato ve alçak zemindeki kilidi (EXP_FULL_001 E) gidermiş görünüyor: 4 ulaşma görevi 8/8 ve c1 tümüyle.
  - Rampa kilidi ise sürüyor. Bu kilit `develop`'ta da var (probe056, EXP_NAV_047/055). İkinci bir deneme büyük olasılıkla aynı kilide çarpar.
  - Bu yüzden ikinci deneme yapılmadı. Önce rampa kilidi teşhis edilecek (probe058: aday üstünde 6 rampa inişi/çıkışı + rosbag). Ardından birleşik aday ayrı bir ön kayıtla sınanacak.
- Hiçbir sonuç zemini "güvenli/temiz/mayınsız" olarak etiketlemiyor.

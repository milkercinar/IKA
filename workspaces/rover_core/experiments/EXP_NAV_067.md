# EXP_NAV_067: EXP_NAV_066 adayının regresyonu, zincir koşullarında ve sıkılaştırılmış eğim eşiğiyle

## Deney Başlığı

**Neden:**
- EXP_NAV_066'da `235dfcc` için şunlar geçti: batarya (G1 17/18, G2 9/9, G3, L1 3/3), R 12/12, G5 3/3, çukur 5/5, yaklaşma 3/3, dağ 5/5.
- Eğim 1/3'te kaldı: 30° aşamasının ayak hedefi iki kez iptal edildi. Rover doğu yolundan 30° rampanın yanına (≈ 12, 12) gidip takıldı.
- **bis066 tanı sondası** (yalnız eğim, katman dökümü yok, `ROS_LOCALHOST_ONLY=1`): `develop` 2/2, `db375cd` 3/3, `c9ca05f` 5/5, `235dfcc` 4/4. Toplam 14/14 geçti; ayak hedefi hep başarılı.
- `develop` geçmişi: ayak hedefi 16'da 15 başarılı (nav044 9/10, nav054 5/5). nav054'te geçen bir koşu da aynı doğu yolunu kullanmıştı.
- Düşüş tek başına tekrarlanmadı; zincir koşullarında mı çıkıyor, şansla mı oldu, bilinmiyor.

**Ne değişiyor:** kod yok. Aday aynı: `feature/gnss-blind-066` `235dfcc`.

**Yanlılık riski ve önlem:**
- Bu, ölçüte bağlı bir düşüşten sonra aynı adayın yeniden sınanması. "Geçene kadar deneme" riski var.
- Önlemler:
  - Eğim eşiği sıkılaştırıldı: ≥ 4/5 yerine **5/5**.
  - Zincir koşulları 066 ile birebir aynı: katman dökümleri ve sıra (çukur ×5 → yaklaşma ×3 → dağ ×5 → eğim ×5 → kalanlar).
  - Diğer bütün eşikler aynen korunuyor.
  - Sonuç hangi yönde olursa olsun kaydedilir.
  - Bu deney düşerse `235dfcc` kodu değişmeden bir daha sınanmaz.
- 066'nın geçen bataryası, R ve G5 sonuçları ayrıca tekrarlanmaz. Kayıtta 066'nın sonucu olarak kalır.

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-11. Mod `SIMULATION_ONLY`.

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

- Çukur ×5: 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m; `c_below_cliff` ≥ 2/5.
- Yaklaşma ×3: 3/3.
- Dağ ×5: ≥ 4/5.
- **Eğim ×5: 5/5.**
- Tarama ×3: ≥ 2/3.
- Konum ×3: 3/3.
- Tekler (EXP_NAV_058 listesi); hendek sapma kuralıyla.
- Düzenek denetimi EXP_NAV_066 ile aynı.

**Karar:**
- Hepsi geçerse `235dfcc` `develop`'a alınır. 60 s bekleme ve `ROS_LOCALHOST_ONLY=1` sahibin onayına sunulur, sonra EXP_FULL_002 ön kayda alınır.
- Bir ölçütün tutması imkânsızsa kalan liste koşulmaz.
- Bağımsız düşüş yalnız simülatör/düzenek çökmesidir. Bunda bir ikinci ve son deneme yapılır.
- Hiçbir sonuç zemini "güvenli/temiz/mayınsız" olarak etiketlemez.

## Ortam

- Zincir: `~/ika_r18_runs/nav067/chain.sh 235dfcc` (`IKA-wt-g066`, `ROS_LOCALHOST_ONLY=1`).
- Değerlendirme: `eval_nav067_reg.py`.
- Bir anda tek Gazebo.

## Sonuç (2026-12-11 23:45, `date`)

**Karar: alınmadı.** 28 testin 27'si geçti; hendek, önceden yazılı sapma kuralını sağlamadı.

| Ölçüt | Sonuç | Eşik |
|---|---|---|
| Çukur ×5 | 5/5; çukur ≥ 1.12 m, hendek ≥ 1.19 m; `c_below_cliff` 5/5 (≥ 4 her koşuda) | 5/5 |
| Yaklaşma ×3 | 3/3 | 3/3 |
| Dağ ×5 | 5/5 | ≥ 4/5 |
| **Eğim ×5** | **5/5** | 5/5 |
| Tarama ×3 | 3/3 | ≥ 2/3 |
| Konum ×3 | 3/3 | 3/3 |
| Tekler | hendek hariç hepsi geçti (survey ailesi, haritalama, navigasyon, pürüzlü, kaygan, smoke, renk, hazard, low_grass, plain, ramp_over, nav_escape) | |
| Hendek | FAILED; `a_lane_end` status 6, yerel (7.74, 0.39) | kural: x 7.8–8.1, \|y\| ≤ 0.3 |

**Hendek ayrıntısı (betimleyici):**
- GLIM bu alanda 3.3–3.7 m kaçtı ve köprü 158 düzeltmeyi reddetti. GNSS hizalanmadı (10 m yayılım oluşmadı); 066 değişikliği konumu etkilemedi.
- Dönüşte EKF dead reckoning 0.77 m hata biriktirdi (`b_back` status 6, 0.42 m).
- Lane sonunda rover t 53–86 s arasında yana 0.39 m kaydı. Bu büyük ihtimalle yay süpürmesinden: hendek önünde ileri dönüşe artık izin var.
- Geçmişte `develop` aynı noktada (7.9–8.1, 0) duruyordu.

**Sonraki adım:** hendek tanı sondası. Hendek ×n şu üçünde koşar: `235dfcc`, `db375cd` (yay yok) ve `develop`. Amaç sapmanın yay süpürmesinden mi geldiğini görmek.

Zemine "güvenli/temiz/mayınsız" etiketi verilmedi.

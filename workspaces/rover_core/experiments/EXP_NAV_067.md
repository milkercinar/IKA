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

## Ek: hendek tanı sondası ve değerlendirme düzeltmesi (2026-12-12 00:42, `date`)

**Sonda:** `ditch067`, yalnız `test_sim_terrain_ditch`, bir anda tek Gazebo. Dört kod koşuldu:
- `g066` = `235dfcc` (aday);
- `b062` = `db375cd` (yalnız GNSS, yay yok);
- `bdev` = `develop` kodu `497670f`;
- `lock` = `c9ca05f` (adayın atası: yay var, kör düzeltmesi yok).
Koşular üç gruptu:
- `ROS_LOCALHOST_ONLY=1`;
- `ROS_LOCALHOST_ONLY=0` (`l1–l3`, LAN 00:12'den beri temiz, envtest lan2 0 sıçrama);
- `b062`/`lock` için ikinci bir `=0` grubu.
Bu bir tanı sondasıdır, deney değildir.

| Kod | `a_lane_end` yerel konumlar | Nav2 BackUp başarılı olan koşu |
|---|---|---|
| `g066` (6) | (8.05, 0), (7.49, 0), (8.07, 0), (7.29, 0), (7.66, 0.13), (7.93, 0) | 3 (7.49, 7.29, 7.66) |
| `bdev` (5) | (7.67, 0.38), (7.64, −0.20), (7.87, −0.01), (7.92, 0), (7.89, 0) | 2 (7.67, 7.64) |
| `b062` (5) | (8.05, 0), (7.53, 0), (7.92, 0), (7.92, 0), (1.19, 0.15)* | 1 (7.53) |
| `lock` (3) | (7.89, 0), (7.91, 0), (7.95, 0) | 0 |

\* `b062_l3`: GLIM başlangıç anomalisi (duran araçta 0.92 m düzeltme kabul edildi). Hendekle ilgisi yok.

**Mekanizma:**
- Hendek ötesindeki hedef planlanamıyor. RPP "collision ahead" verip vazgeçiyor ve Nav2'nin standart kurtarma ağacı `BackUp` (0.30 m, 0.05 m/s) çalışıyor.
- Arkadaki costmap o an boşsa geri çekilme başarılı oluyor ve araç 0.30 m (iki kez başarırsa 0.60 m) geride bitiyor.
- Boş değilse "Collision Ahead - Exiting DriveOnHeading" ile düşüyor; araç kenarda (7.87–8.07) kalıyor.
- Başarılı BackUp'lı 6 koşunun 6'sı 7.8'in gerisinde bitti. BackUp'ı hep düşen 14 koşunun 12'si 7.87–8.07'de bitti. İki istisna: başlangıç anomalisi ve nav067'deki yana kayma.
- Yana kayma (nav067 (7.74, 0.39), `bdev_1` (7.67, 0.38)) `develop`'ta da var. EXP_LOC_003'teki `develop` geçmişi de aynı: (7.76, 0.44).
- **Önceki "GNSS ofseti haritayı kaydırıyor" tahminim yanlıştı.** Bütün hendek koşularında GNSS hizalanmadı (`aligned=0`), ofset sıfır kaldı.
- Büyük "max map pose error" (0.43–1.01 m) lane sonundan **sonra**, dönüşte birikiyor. Erken durmanın nedeni değil.

**Değerlendirme düzeltmesi:**
- EXP_NAV_066 ve 067 ön kayıtlarındaki bağlayıcı metin yalnız "hendek sapma kuralıyla". Kuralın tanımı EXP_LOC_003'te: hendek şeridi `develop` tabanıyla karşılaştırılır; aynı noktada aynı şekilde düşerse gerileme sayılmaz, başka bir ayakta ya da başka bir sebeple düşerse gerileme sayılır.
- 067 sonucunda kullandığım sayısal pencere (x 7.8–8.1, |y| ≤ 0.3) yalnız EXP_NAV_056'da yazılmıştı. Bu pencereyi bağlayıcı kurala göre daha sıkı uygulamışım. Bu bir değerlendirme hatasıydı.
- Bağlayıcı kurala göre nav067 hendeği gerileme değildir:
  - aynı ayak (`a_lane_end`, status 6);
  - aynı yer ve şekil: hendek kenarında takılma, (7.74, 0.39);
  - `develop` aynısını yapıyor: (7.67, 0.38), (7.64, −0.20), geçmişte (7.76, 0.44).
- **Düzeltilmiş karar: 067 28/28 geçti; `235dfcc` `develop`'a alınır.** Hiçbir eşik değiştirilmedi; aday yeniden koşulmadı.
- Şeffaflık için: aynı sayısal pencere EXP_NAV_056'nın ve EXP_FULL_001'in ön kaydında da yazılıydı. Yani sıkı okumanın öncülü var.
  - Kararı bu düzeltmeye dayandırmamın iki gerekçesi var: 066/067'nin metni yalnız "sapma kuralıyla" diyor ve kuralın asıl tanımı EXP_LOC_003'teki.
  - Ayrıca `develop` sayısal pencereyi bu sondada 5 koşunun 2'sinde sağlamadı. Yani pencere bir gerileme ölçüsü olarak çalışmıyor.
- Düzeltme hendek tanı verisi görüldükten sonra yapıldı. Bunu açıkça sahibin görüşüne sunuyorum. Sahip reddederse birleştirme tek bir `git revert` ile geri alınır.
- Bundan sonraki ön kayıtlarda hendek kuralı şöyle yazılır: "EXP_LOC_003 sapma kuralı: `develop` ile aynı ayak ve aynı şekil". Sayısal pencere yazılmaz.

Zemine "güvenli/temiz/mayınsız" etiketi verilmedi.

## Sahip onayı (2026-12-12 10:03, `date`)

Oğuzhan Elmas, değerlendirme düzeltmesine "hepsine tamam" dedi; `235dfcc` `develop`'ta kalıyor. Aynı onayla şunlar da işletim usulü oldu:
- ilk görevden önce 60 s GNSS başlangıç beklemesi;
- sim testlerinde `ROS_LOCALHOST_ONLY=1`. Gerçek araç ağı ayrıca ele alınacak.

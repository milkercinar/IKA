# EXP_NAV_066: GLIM reddedilirken ya da susarken GNSS eşleştirmesi sürer

## Deney Başlığı

**Neden:**
- EXP_NAV_065'te batarya ilk kez tamamen geçti, ama rampa sondası düştü.
- Dış bir DDS taşıma arızası yüzünden sim zamanı sıçradı; GLIM plato üstünde koptu ve sonraki bütün düzeltmeleri reddedildi.
- Köprü reddederken konum yayımlamadığı için GNSS ölçümleri hiç eşleşmedi. GNSS ofseti kör kaldı.
- EKF 3.7 m kaydı; rover kendini plato kenarında sandı ve bütün görevler kilitlendi.

**Ne değişiyor:** aday `feature/gnss-blind-066` `235dfcc` = `c9ca05f` + GNSS eşleştirmesi için tutulan map -> odom × EKF pozu artık şu durumlarda da hatırlanıyor:
- düzeltme reddedildiğinde;
- dejenere dead-reckoning sınırı aşıldığında;
- zamanlayıcıda GLIM 2 s'den uzun sustuğunda.

`/localization/pose` yayını değişmedi; survey için "güncel konum" anlamı korunuyor. Sözleşme değişikliği yok. `test_lio_map_bridge.py` 31/31.

**Ortam:**
- 60 s GNSS başlangıç beklemesi EXP_NAV_065'teki gibi; hâlâ sahip kararı bekliyor.
- **Yeni:** zincir `ROS_LOCALHOST_ONLY=1` ile koşar. Bu bir düzenek yalıtımı, aday değil. Kanıt EXP_NAV_065 eki; öneri EXP_SHUTDOWN_002'de.
- Kaydedici PID hatası düzeltildi: `sh -c 'echo $$ …; exec ros2 bag record'`.

**Yanlılık riski ve önlem:**
- Eşikler aynen korunuyor.
- Düzenek değişikliği önceden yazılı ve veriden bağımsız gerekçeli: `envtest` 14 → 0 sıçrama.
- Sonuç hangi yönde olursa olsun kaydedilir.

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-11. Mod `SIMULATION_ONLY`.

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

EXP_NAV_065 ile aynı:
- **G1:** ≥ 17/18.
- **G2:** 9/9.
- **G3:** çukur ≥ 0.92 m, hendek ≥ 0.81 m, drop < 0.3 m.
- **L1:** her koşuda ortanca ≤ 0.20 m ve p95 ≤ 0.45 m.
- **R:** rampa sondası 12/12 ve eve dönüş.
- **G5:** `gateway_survey`, `gateway_stop`, `gateway_detections` ×1.
- **Standart regresyon ve tekler** (EXP_NAV_058 listesi):
  - Çukur ×5: 5/5, eşikler 0.92 / 0.81 m, `c_below_cliff` ≥ 2/5.
  - Yaklaşma ×3: 3/3.
  - Dağ ×5: ≥ 4/5.
  - Eğim ×5: ≥ 4/5.
  - Tarama ×3: ≥ 2/3.
  - Konum ×3: 3/3.
  - Tekler; hendek sapma kuralıyla.

**Betimleyici (yalnız kayıt):**
- Başlangıç bloğu ve donma.
- Stand-off geçişi.
- Dönüş sıfırlaması.
- "scan not fresh", reddedilen düzeltme ve "GNSS … re-opened" sayıları.

**Düzenek denetimi (önceden yazılı):**
- Her batarya koşusunun ve R'nin yer doğrusu bag'inde `jumps.py` ile 0.5 s'den büyük sim zamanı sıçramaları sayılır.
- Bir koşuda ≥ 3 sıçrama varsa o koşu düzenek arızası sayılır (bağımsız). O koşu için bir ikinci ve son deneme yapılır.

**Erken durdurma ve karar:**
- Bir ölçütün tutması imkânsızsa kalan liste koşulmaz.
- Hepsi geçerse `235dfcc` `develop`'a alınır. 60 s bekleme ve `ROS_LOCALHOST_ONLY=1` sahibin onayına sunulur, sonra EXP_FULL_002 ön kayda alınır.
- Bağımsız düşüş: `wedge.py` penceresi, simülatör/düzenek çökmesi ya da yukarıdaki sıçrama denetimi. Bunlarda bir ikinci ve son deneme yapılır. OOM öldürmesi bağımsız sayılmaz.
- Hiçbir sonuç zemini "güvenli/temiz/mayınsız" olarak etiketlemez.

## Ortam

- Zincir: `~/ika_r18_runs/nav066/chain.sh 235dfcc` (`IKA-wt-g066`).
- Değerlendirme: `eval_nav066_bat.py`, `eval_nav066_reg.py`, `jumps.py`.
- Bir anda tek Gazebo.

## Sonuç (2026-12-11 19:08, `date`)

**Karar: alınmadı.** Eğim testinde 3 koşudan 2'si düştü, ≥ 4/5 artık tutamaz. Zincir 19:06:52'de erken durdu; kalan regresyon ve tekler koşulmadı.

| Ölçüt | Sonuç | Eşik |
|---|---|---|
| G1 | 17/18 (c1 6/6, c2 6/6, c3 5/6) | ≥ 17/18 |
| G2 | 9/9 | 9/9 |
| G3 | tuttu | |
| L1 c1 / c2 / c3 | 0.12/0.24, 0.10/0.24, 0.10/0.24 m | ≤ 0.20 / 0.45 |
| R | 12/12 + eve dönüş; "collision ahead" 2 | 12/12 + ev |
| G5 | 3/3 | 3/3 |
| Çukur | 5/5 | 5/5 |
| Yaklaşma | 3/3 | 3/3 |
| Dağ | 5/5 | ≥ 4/5 |
| Eğim | 1 / 3 (1 ve 3 düştü) | ≥ 4/5 |

**Düzenek denetimi:** sim zamanı sıçraması c1, c2, c3 ve R'de 0 (en büyük adım 0.04 s). `ROS_LOCALHOST_ONLY=1` ile taşıma kaybı yok.

**Betimleyici:**
- Başlangıç bloğu 240 / 241 / 240 ölçüm; hizalama donmuş.
- "scan not fresh" 0.
- Reddedilen düzeltme 1 / 1 / 1; GNSS yeniden açılma 0.
- c3'teki B1 kaybı: NavFn "Failed to create a plan from potential" ve RPP "collision ahead" kilidi (14, −9) civarında. Konum kaynaklı değil.

**Eğim düşüşü:**
- 1. ve 3. koşuda 15° tırmanış ve dönüş başarılı; 30° aşamasının "ayak" hedefi (8.23, 12.0) iptal edildi (status 6).
- Planlayıcı 33 kez yol bulamadı. RPP "collision ahead" 142 kez; ayrıca GLIM gözlenebilirlik 0.0 (dejenere) ve "turning sweep (8.9, 14.6)".
- Geçmişte `develop`'ta ayak hedefi 16 koşudan 15'inde başarılıydı (nav044 9/10, nav054 5/5).
- 062–066 adaylarının hiçbiri şimdiye kadar regresyona ulaşmamıştı. Bu yüzden gerilemenin hangi değişiklikten geldiği bilinmiyor.

**Sonraki adım:** bis066 tanı sondası. Eğim ×3 şu üçünde koşar: `develop` (kod `497670f`), `db375cd` (yalnız GNSS) ve `c9ca05f` (+ bekleme noktası + yay süpürmesi), hepsi `ROS_LOCALHOST_ONLY=1` ile. Sonuca göre aday düzeltilir ve yeni ön kayıt yapılır.

Zemine "güvenli/temiz/mayınsız" etiketi verilmedi.

### bis066 tanı sondası sonucu (2026-12-11 20:46, `date`)

Yalnız eğim testi, katman dökümü yok, `ROS_LOCALHOST_ONLY=1`:
- `develop` (kod `497670f`): 2/2. Bir koşu, koruma kontrolü benim kabuk komutumu yakaladığı için "NOT_RUN" oldu; yeniden koşuluyor.
- `db375cd`: 3/3.
- `c9ca05f`: 5/5.
- `235dfcc`: 4/4.

Ayak hedefi her koşuda başarılı. Düşüş tek başına tekrarlanmadı. Devamı EXP_NAV_067'de, sıkılaştırılmış eşikle.
- **Ek (2026-12-11 20:51, `date`):** `develop`'un yeniden koşusu (bdev_3b) da düştü: ayak hedefi status 6. `develop` tek başına 2/3.
  - Ayak hedefi hatası `develop`'ta zaten var olan aralıklı bir hata; GNSS adaylarına özgü değil.
  - Bütün eğim koşuları: `develop` 2/3, `db375cd` 3/3, `c9ca05f` 5/5, `235dfcc` 4/4 tek başına ve 1/3 zincirde.
  - EXP_NAV_067'nin önceden yazılı 5/5 eşiği değiştirilmedi.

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

## Sonuç (2026-12-11 16:07, `date`)

**Karar: aday `c9ca05f` alınmadı.** R düştü: rampa sondası 4/12, eve dönüş yok. Önceden yazılı kurala göre bu aday 60 s beklemeyle bir daha sınanmaz.

**Batarya (G1, G2, G3, L1, ilk kez hepsi geçti):**
- G1 18/18 (eşik ≥ 17), G2 9/9, G3 tuttu.
- L1:
  - c1: ortanca 0.13 m, p95 0.26 m.
  - c2: 0.10 / 0.22 m.
  - c3: 0.11 / 0.24 m.
- Betimleyici:
  - Başlangıç bloğu 236 / 232 / 234 ölçüm; üçünde de hizalama dondu.
  - Yolda stand-off geçişi 2 / 0 / 0.
  - Dönüş sıfırlaması 0 / 2 / 1; rampa yakınında 0 / 0 / 1.
  - "collision ahead" 54 / 213 / 104.

**R (rampa sondası):**
- G1, P1, G2, P2 tamamlandı.
- G3 (rampa altı batı) 15:55:41'de başladı ve düştü; P3–P6, G4–G6 ve eve dönüşün hepsi "No drivable route".
- "collision ahead" 1197.

**Ne oldu (`sim_ramp.log`, `ramp.log`):**
1. **15:55:42 — tarama gecikmesi.**
   - Rover plato üstünde dönmeye başladığı anda bütün yığında tarama ~1.4–1.8 s gecikmeye girdi ve koşu sonuna kadar öyle kaldı (`rover_vehicle` "scan not fresh" 53 kez, en çok 3.5 s).
   - C++ `collision_monitor` da aynı gecikmeyi gördü.
   - Aynı makinede önceki 30'u aşkın koşunun hiçbirinde bu yok (nav060–065 bataryaları, probe056–062, auto1209; aynı `ramp.py` ile koşan probe058 dahil).
2. **15:55:47 — GLIM yerinde dönerken koptu.**
   - Aday düzeltme 4.4 m / 28.6° saptı.
   - 15:56:04'te 3.4 s sustu, sonra hep 16–19 m / 133–179° uzakta kaldı.
   - Köprü bunların hepsini reddetti (map -> odom tutuldu, 500'ü aşkın red).
3. **Konum tahmini kaydı.**
   - Gerçek konum (yer doğrusu → map, G1/P1/G2 uçlarından): ≈ (4.3, −1.6).
   - Sistemin sandığı (`bt_navigator`): (7.93, −0.83). Hata ≈ 3.7 m.
   - Rover gerçekte ~2 m batıya gitti; tahmin ~1.7 m doğuya kaydı.
   - GNSS ofset filtresi bunu yakalamadı: "GNSS disagreed … re-opened" olayı hiç yok.
4. **Kilit.**
   - Rover kendini plato doğu kenarında (x ≈ 7.9) sandığından dönüş taraması her seferinde kenar hücresine (8.7, −1.2) çarptı (26 kez).
   - Bütün görevler "No drivable route" ile bitti.

**Neden bağımsız sayılmadı:**
- Kural yalnız `wedge.py` penceresini ya da simülatör/düzenek çökmesini bağımsız sayıyor. Ortada çökme yok.
- GLIM ve konum zinciri yığının parçası; GNSS'in 3.7 m'lik hatayı düzeltmemesi adayın kendi bileşenini ilgilendiriyor.
- Gecikmenin kökü belirlenemedi; bag kaydı yoktu.

**Düzenek kusuru (ayrıca kayda):**
- `chain.sh`'deki `wedge` kaydedicisinin PID dosyası, kaydedicinin değil alt kabuğun PID'ini tutuyordu. TERM boşa gidiyordu.
- R sırasında nav063, nav064 ve nav065'ten kalma 7 `ros2 bag record` çalışıyordu. Hepsi 16:04'te PID ile INT gönderilerek durduruldu.
- Batarya c3 sırasında da 6 tanesi açıktı ve gecikme yoktu. Bu yüzden tek başına neden sayılmadı, ama düzeltilecek.
- O sırada AnyDesk arka ucu da sürekli ~1 çekirdek kullanıyordu. Bu da bataryalarda vardı.

**Sonraki adım:**
- Yalnız R aşamasını koşan bir tanı sondası (probe065). Sonda bir benimseme deneyi değildir.
- Bag'e alınacaklar: GLIM pozları, GNSS, EKF, yer doğrusu, tarama damgaları; ayrıca 10 s'de bir `top` örneği.
- Amaç iki soruyu ayırmak: gecikme tekrarlanıyor mu, GNSS ofseti neden düzeltmedi.
- Zemine "güvenli/temiz/mayınsız" etiketi verilmedi.

### Ek: gecikmenin kaynağı (2026-12-11 16:25, `date`)

- **Ne değildi:** "tarama gecikmesi" aslında ROS tarafındaki `/clock` ve yer doğrusu akışında yaşanan sim zamanı sıçramaları. Yaklaşık her 2.8 s'de, araya mesaj girmeden 1.0–1.3 s ileri atlama oluyordu. Bu sıçramalarda bütün veriler bir anda ~1.3 s eski görünüyor; araç motorları sıfırlıyor, `collision_monitor` taramayı yok sayıyor.
- **Gazebo suçsuz:**
  - Gazebo'nun kendi `/clock` ve `/stats` akışı pürüzsüz: 10 s'de 1954 mesaj, sıçrama 0.
  - ROS `/clock` aynı sürede 484 mesaj ve 3 sıçrama.
  - Kayıp Gazebo→ROS köprüsü/DDS katmanında.
- **Ne zaman başladı:** nav063–065'ten kalan kayıt dosyaları 13:26–16:02 arasını kesintisiz kapsıyor. Sıçramalar tam **15:55:42'de** başlıyor; öncesinde sıfır. Bütün bataryalar temiz ortamda koştu.
- **Görevsiz yığınla tekrar** (`~/ika_r18_runs/envtest`, 40 s):
  - `ROS_LOCALHOST_ONLY=0` (DDS yerel ağa, `eno1`, açık): 14 ve 14 sıçrama, en büyüğü 1.3 s; mesaj sayısı 435–436.
  - `ROS_LOCALHOST_ONLY=1`: 0 sıçrama; mesaj sayısı 846.
  - RViz, yer istasyonu arka ucu ve gateway kapatılınca da 14 sıçrama.
  - İşlemci %60 boşta, takas hareketsiz, UDP tampon hatası artışı yok.
- **Sonuç:**
  - Tetikleyici, yerel ağdaki DDS trafiğiyle ilgili dış bir ortam değişikliği. Ağdaki karşı tarafın ne olduğu belirlenemedi; tcpdump yetkisi yok.
  - Karar değişmedi: kural yalnız çökmeyi bağımsız sayıyor.
  - Ortaya çıkan aday kusuru gerçek: GLIM reddedilirken GNSS'in kör kalması.
  - Öneri, EXP_SHUTDOWN_002 ile aynı: test ortamında `ROS_LOCALHOST_ONLY=1`.
- probe065 (yalnız R, `c9ca05f`): gecikme ilk görevden itibaren vardı ve G1 düştü. 16:14'te elle durduruldu; ortam bozuk olduğu için sürdürülmedi.

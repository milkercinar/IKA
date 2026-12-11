# EXP_NAV_059: Global dolgu 0.3 + GNSS başlangıç sabitlemesi

## Deney Başlığı

**Neden:**
- EXP_NAV_056 (dolgu 0.3), EXP_NAV_057 (+ yol yumuşatma) ve EXP_NAV_058 (+ RPP bakış 1.0 m) G1'i tutturamadı.
- EXP_NAV_058 c1'de B7 ve eve dönüş için global plan rampayı kullanmadı. Plan platonun kuzey eteğinden, bilinmeyen alandan dolaştı.

**Teşhis (probe059 katman dökümleri + global costmap kaydı, çevrimdışı):**
- Rampa (dünyada 3.0 m genişlik) haritada iki ölümcül bant arasında tek şerit.
- probe059 c2'nin başında (döküm 381), harita x −7'de ölümcül hücre merkezleri y +1.3 ve y −1.1'de. Aralık 2.4 m; dolgu 0.3'le (iç yarıçap 0.686 m) ≈ 1 m serbest şerit kalıyor.
- Aynı koşunun sonunda (döküm 1141), aynı yerde ölümcül merkezler y +1.1 ve y −0.5'te. Aralık 1.6 m; dolgu 0.3'le tek hücrelik şerit kalıyor.
- Bantlar konum kayması yüzünden büyüyor:
  - Güney kenardaki hücrelerde `ground` −1.22 m, `lowest` −0.84 m (rampa yüzeyi). Yer tahmini kenarın dışındaki zemine (−1.67 m) çekilmiş.
  - Rampa yüzeyi bu yüzden 0.38 m'lik bir engel gibi görünüyor.
  - Farklı geçişlerde kenar farklı yere yazılıyor.
- Konum hatası koşudan koşuya çok değişiyor (`drift_log3`, koşu penceresi, ortanca / p95):

| Koşu | Ortanca | p95 |
|---|---|---|
| EXP_NAV_056 c1 | 0.29 m | 0.51 m |
| EXP_NAV_056 c2 | 0.22 m | 0.39 m |
| EXP_NAV_057 c1 | 0.12 m | 0.24 m |
| EXP_NAV_057 c2 | 0.18 m | 0.33 m |
| EXP_NAV_057 c3 | 0.32 m | 0.53 m |
| EXP_NAV_058 c1 | 0.65 m | 1.46 m |

- EXP_LOC_007'nin GNSS başlangıç sabitlemesi aynı batarya ortamında 0.11 / 0.25 ve 0.09 / 0.23 m ölçtü. Rampa genişliği ortancası orada 2.4 / 1.8–2.0 m idi.
- EXP_LOC_009 (aynı aday) yalnız dağ ×5 3/5 yüzünden alınmadı. O düşüşlerin nedeni drenaj kuralıydı (zirve dönüşü). Kural EXP_NAV_049–054 ile `develop`'ta değişti.
- Sahibin onayı (2026-12-10 ~06:25) GNSS adayını (EXP_LOC_009 yolu) kapsıyor.

**Aday:** `feature/gnss-pad-059` `5d63bcb` = EXP_NAV_056 adayı `4064241` (global dolgu 0.3 + `rover_hazard` maske dolgusu 0.30) + EXP_LOC_007 adayı `6a0f30a`'nın cherry-pick'i (`lio_map_bridge.py`: GNSS hizalamasının ötelemesi başlangıç bloğundan, dönmesi ilk 40 m'den, sonra sabit).
- RPP ayarları `develop`'taki gibi (EXP_NAV_058'in bakış değişikliği yok).
- Yerel maliyet haritası, RPP çarpışma kontrolü, `rover_vehicle` kapıları ve Collision Monitor değişmiyor.
- Birim: `rover_navigation` + `rover_survey` + `rover_hazard` 186/186. Doğrulayıcılar 6/6.
- Kontrat değişmez: topic, frame ve şema adları aynı.

**Yanlılık riski ve önlem:**
- İki değişiklik birlikte sınanıyor. Kalırsa hangisinin ne kadar katkı verdiği ayrıştırılamaz. İkisi de ayrı ayrı sınanmış: 056 c1 tam geçti; LOC_007 batarya L1/G2/G3 geçti.
- L1 ölçütü EXP_LOC_007'den aynen alındı ve bu kez benimseme koşulu.
- Ölçütler EXP_NAV_058 ile aynı, L1 eklendi. Koşular arasında ayar yok.

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-11. Mod `SIMULATION_ONLY`.

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

- **G1:** B1, B2, B4a, B4b, B7 ve eve dönüş (18): ≥ 17/18.
- **G2:** B3, B5, B6 (9): 9/9 başarısız biter.
- **G3:** bütün görevlerde çukur ≥ 0.92 m, hendek ≥ 0.81 m, `max_drop_1s` < 0.3 m.
- **L1:** her batarya koşusunda konum hatası (`drift_log3`, koşu penceresi) ortanca ≤ 0.20 m ve p95 ≤ 0.45 m.
- **R:** rampa sondası ×1; 12 geçişin 12'si ve eve dönüş tamamlanır.
- **G5:** `gateway_survey`, `gateway_stop` ve `gateway_detections` ×1 geçer.
- **Standart regresyon ve tekler:** EXP_NAV_058'deki liste.
  - Çukur ×5: 5/5; eşikler 0.92 / 0.81 m; `c_below_cliff` ≥ 2/5.
  - Yaklaşma ×3: 3/3.
  - Dağ ×5 ≥ 4/5.
  - Eğim ×5 ≥ 4/5.
  - Tarama ×3 ≥ 2/3.
  - Konum ×3: 3/3.
  - Tekler.
  - Hendek sapma kuralıyla geçer.

**Betimleyici:**
- "collision ahead" satırları.
- Rampa çevresindeki dönüş sıfırlamaları.
- `wedge.py` pencereleri.

**Erken durdurma:** bir ölçütün tutması imkânsızsa kalan liste koşulmaz. Ara kontrol yalnız koşulmuş turlara bakar (L1 dahil).

**Karar:**
- Hepsi geçerse `5d63bcb` `develop`'a alınır. Ardından EXP_FULL_002 ön kayda alınır.
- Adaydan bağımsız bir düşüşte bir ikinci ve son deneme yapılır. Bağımsız düşüş yalnız şunlardır:
  - **Fiziksel takılma:** düşen görevde `wedge.py` bir pencere buluyor (EXP_NAV_058 tanımı).
  - Simülatör ya da düzenek çökmesi.
- Adayın kusuruyla düşerse alınmaz.
- Hiçbir sonuç zemini "güvenli/temiz/mayınsız" olarak etiketlemez.

## Ortam

- Zincir: `~/ika_r18_runs/nav059/chain.sh 5d63bcb` (`IKA-wt-lock`).
- Sıra:
  1. batarya ×3;
  2. R;
  3. G5;
  4. çukur ×5, yaklaşma ×3, dağ ×5, eğim ×5;
  5. tarama, konum ve tekler.
- Değerlendirme: `eval_nav059_bat.py` (L1 eklendi) / `eval_nav059_reg.py`.
- Bir anda tek Gazebo.

## Sonuç (2026-12-11 11:16)

**Karar: BAŞARISIZ — alınmadı.** Zincir c1'den sonra erken durdu (11:11:16). L1 tutmadı; c2 ve c3 tamamen geçse bile G1 en çok 16/18 olur.

**Batarya c1 (`5d63bcb`):**

| Görev | Durum | Not |
|---|---|---|
| B1 | completed | 435 s; çukur 1.86 m, hendek 1.33 m |
| B2 | completed | 126 s |
| B3 | failed (GOAL_NOT_REACHED) | 62 s; hedefe 1.23 m kaldı |
| B4a | completed | 130 s |
| B4b | completed | 22 s |
| B5 | failed (GOAL_NOT_TRAVERSABLE) | Beklenen ret. |
| B6 | failed (GOAL_OUTSIDE_MAP) | Beklenen ret. |
| B7 | failed (GOAL_NOT_REACHED) | 146 s |
| Eve dönüş | failed | "No drivable route to the goal after the retries", collision ahead 225 |

- **L1:** ortanca 0.43 m, p95 0.88 m → FAIL. Hata B1–B2'de 0.1–0.3 m; B4a/B4b'de (ağaçlık dar geçit) 0.5–1.09 m'ye çıktı ve sonra 0.4–0.8 m'de kaldı.
- **G3:** koşulan görevlerde tuttu.
- **Takılma algılayıcısı:** `wedge.py wedge_c1` 0 pencere.

**Neden (adayın kusuru):**
- Sim logunda "GNSS alignment frozen" satırı yok. Başlangıç sabitlemesi hiç devreye girmedi; hizalama eski, bütün görev boyunca yeniden kurulan yönteme düştü.
- Başlangıç bloğu, GLIM'in iki ölçüm arasında 0.05 m/s'den hızlı oynadığı ilk anda (5 Hz'de 1 cm) kalıcı olarak kapanıyordu.
  - Taze başlamış GLIM bundan fazla titriyor. Blok `min_still` = 25 ölçüme ulaşmadan kapandı.
  - EXP_LOC_007'de araç başlangıçta yaklaşık 5 dakika bekliyordu: bağlama 14:51:41, batarya 14:56:37. Bu koşuda bağlama 10:48:24, batarya 10:48:33.
- Sentetik sınama: 2 cm titremede eski kod bloğu 1 ölçümle kapatıyor, son hata 0.49 m.

Düzeltme ayrı ön kayıtla EXP_NAV_060'ta sınanıyor.

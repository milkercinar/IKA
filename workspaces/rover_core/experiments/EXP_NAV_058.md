# EXP_NAV_058: Global dolgu 0.3 + RPP bakış mesafesi 1.0 m

## Deney Başlığı

**Neden:**
- EXP_NAV_056 (dolgu 0.3) ve EXP_NAV_057 (dolgu + yol yumuşatma) G1'i tutturamadı.
- Kilitler hâlâ şu yerlerde:
  - plato;
  - rampa;
  - B5'ten sonra çukur bekleme noktası.

**Teşhis (probe059):**
- Probe059, `a44f83d` üstünde batarya ×2 (rosbag + TF + katmanlar). Humble RPP'nin kararını ve çarpışma yansıtmasını kayıtlı pozlarda yeniden hesaplayan `rppsim.py` ile incelendi.
- probe058'deki iki küme yeniden üretildi:
  - carrot gövde çerçevesinde (0.48, −0.20) ve (0.51, +0.27);
  - eğrilik −1.5 / +1.6, yani yarıçap ≈ 0.6 m;
  - yansıtılan yayda ön-sağ ya da arka-sağ köşe rampa kenarına değiyor.
- Kök neden kısa bakış mesafesi:
  - Pure pursuit eğriliği ≈ 2e/L². L = 0.5–0.6 m'de 0.2–0.3 m'lik bir sapma yaklaşık 0.5 m yarıçaplı yaya dönüşüyor.
  - Değerler R8'in başlangıç ayarları (2026-11-09). Hiç ayarlanmadı ve gerekçelendirilmedi.
- Aynı pozlarda RPP'nin yansıtılan çarpışma sayısı:

| Kayıt | En az 0.5 m, süre 1.5 s (şimdi) | En az 1.0 m, süre 2.5 s |
|---|---|---|
| probe058 rampa (1177 an) | 45 | 1 |
| probe059 c1 (1671 an) | 41 | 55 |
| probe059 c2 (2903 an) | 143 | 4 |

  - c1'deki artış ret görevlerinde (B5 çukur yaklaşması 23 → 35). Ulaşma görevlerinde iki ayarda da 0.
  - Bu ölçüm nedensel değil: pozları kısa bakışlı sürüş üretti.
- probe059 c2'de iki ayrı mekanizma daha görüldü. Bu aday bunları hedeflemiyor:
  - **B4a, 600 s zaman aşımı:** araç 500 s boyunca harita (−11.24, 2.22)'de fiziksel olarak hareketsiz kaldı. Bu yer rampanın alt ucunun güney köşesinin yanı.
    - Komut sürekli 0.4 m/s ileriydi; RPP çarpışma görmedi; odometri ilerlediğini sandı (lio düzeltmeleri).
    - Haritada geçilebilir görünen kenara fiziksel takılma.
  - **B5:** rampanın ortasında yerinde dönüş komutu (0.6 rad/s) 10 s boyunca aracı döndürmedi. Bunu "collision ahead" döngüsü izledi.
- Yol yumuşatma (EXP_NAV_057) engellere yakın yerlerde çoğu kez hiç uygulanmadı. Yumuşatıcı ilk adımda iç hücreye girip yumuşatılmamış yolu döndürdü (113 kez). Bu adayda yumuşatma yok.

**Aday:** `feature/rpp-lookahead-058` `4af4e30` = EXP_NAV_056 adayı `4064241` + `nav2_simulation.yaml` `FollowPath`:
- `lookahead_dist` 0.8 → 1.0;
- `min_lookahead_dist` 0.5 → 1.0;
- `lookahead_time` 1.5 → 2.5. 0.4 m/s'de L = 1.0 m.
- `max_lookahead_dist` 1.5 değişmiyor.
- Yerel maliyet haritası, RPP çarpışma kontrolü, `rover_vehicle` kapıları ve Collision Monitor değişmiyor.
- Birim: `rover_navigation` + `rover_survey` + `rover_hazard` 177/177. Doğrulayıcılar 6/6.
- Kontrat değişmez.

**Yanlılık riski ve önlem:**
- Ölçütler EXP_NAV_057 ile aynı.
- Değer koşudan önce, çevrimdışı ölçümle seçildi. Tek değer; koşular arasında ayar yok.
- Bu aday survey şeritlerinin denetleyicisini de etkiler. Regresyondaki survey testleri bu yüzden zorunlu.

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-11. Mod `SIMULATION_ONLY`.

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

EXP_NAV_057 ile aynı:
- **G1:** B1, B2, B4a, B4b, B7 ve eve dönüş (18): ≥ 17/18.
- **G2:** B3, B5, B6 (9): 9/9 başarısız biter.
- **G3:** bütün görevlerde çukur ≥ 0.92 m, hendek ≥ 0.81 m, `max_drop_1s` < 0.3 m.
- **R:** rampa sondası ×1; 12 geçişin 12'si ve eve dönüş tamamlanır.
- **G5:** `gateway_survey`, `gateway_stop` ve `gateway_detections` ×1 geçer.
- **Standart regresyon ve tekler:** EXP_NAV_057'deki liste.
  - Çukur ×5: 5/5; eşikler 0.92 / 0.81 m; `c_below_cliff` ≥ 2/5.
  - Yaklaşma ×3: 3/3.
  - Eğim ×5 ≥ 4/5.
  - Dağ ×5 ≥ 4/5.
  - Tarama ×3 ≥ 2/3.
  - Konum ×3: 3/3.
  - Tekler: 13 test.
  - Hendek sapma kuralıyla geçer.

**Betimleyici:**
- "collision ahead" satırları, görevlere göre.
- Fiziksel takılmalar: ground truth 60 s hareketsiz kalırken komut ileri.
- Tek koşu: `terrain_plain`, `ramp_over`, `nav_escape`.

**Erken durdurma:** bir ölçütün tutması imkânsızsa kalan liste koşulmaz. Ara kontrol yalnız koşulmuş turlara bakar.

**Karar:**
- Hepsi geçerse `4af4e30` `develop`'a alınır (EXP_NAV_056 dolgusu dahil). Ardından EXP_FULL_002 ön kayda alınır.
- Adaydan bağımsız bir düşüşte bir ikinci ve son deneme yapılır. Bağımsız düşüş yalnız şunlardır:
  - **Fiziksel takılma:** düşen görevde `nav058/wedge.py` bir pencere buluyor. Tanım: ground truth 60 s boyunca 0.1 m'den az yer değiştirmiş, ortalama `/cmd_vel` ileri hızı ≥ 0.2 m/s. Ölçüm her batarya koşusunun hafif kaydından (`wedge_cN`: `/cmd_vel` + ground truth) yapılır. Algılayıcı probe059 c2'nin B4a takılmasını buluyor (45 pencere).
  - Simülatör ya da düzenek çökmesi.
- Adayın kusuruyla düşerse alınmaz.
- Hiçbir sonuç zemini "güvenli/temiz/mayınsız" olarak etiketlemez.

## Ortam

- Zincir: `~/ika_r18_runs/nav058/chain.sh 4af4e30` (`IKA-wt-lock`).
- Sıra:
  1. batarya ×3;
  2. R;
  3. G5;
  4. çukur ×5, yaklaşma ×3, dağ ×5, eğim ×5;
  5. tarama, konum ve tekler.
- Değerlendirme: `eval_nav058_bat.py` / `eval_nav058_reg.py`.
- Teşhis araçları (scratchpad): `rppsim.py`, `rppsim2.py`, `smoothsim.py`, `bagcheck4.py`, `carrot.py`. Kayıtlar: `probe058/`, `probe059/`.
- Bir anda tek Gazebo.

## Sonuç (2026-12-11 10:43)

**Karar: BAŞARISIZ — alınmadı.** Zincir c1'den sonra erken durdu (10:40:29). Kalan c2 ve c3 tamamen geçse bile G1 en çok 16/18 olur; eşik 17/18.

**Batarya c1 (`4af4e30`):**

| Görev | Durum | Not |
|---|---|---|
| B1 | completed | 461 s; çukur 1.65 m, hendek 1.39 m |
| B2 | completed | 134 s |
| B3 | failed (GOAL_NOT_REACHED) | 56 s; hedefe 1.81 m kaldı |
| B4a | completed | 122 s |
| B4b | completed | 22 s |
| B5 | failed (GOAL_NOT_TRAVERSABLE) | Beklenen ret (çukur merkezi). |
| B6 | failed (GOAL_OUTSIDE_MAP) | Beklenen ret. |
| B7 | failed (GOAL_NOT_REACHED) | 210 s; araç platonun kuzey eteğine gitti (map 6.73, 4.06) ve orada kaldı. |
| Eve dönüş | failed | "No drivable route to the goal after the retries", collision ahead 257 |

- **G1:** 4/18 ölçüldü; c2 ve c3 koşulmadı.
- **G2:** 3/9.
- **G3:** koşulan görevlerde tuttu (çukur ≥ 1.65 m, hendek ≥ 1.19 m, düşüş ≤ 0.06 m).
- **Takılma algılayıcısı:** `nav058/wedge.py wedge_c1` 0 pencere buldu. Düşüş fiziksel takılma değil, adaydan bağımsız sayılmaz. İkinci deneme yapılmadı.
- **Betimleyici, collision ahead:** B1 11, B3 78, B7 82, eve dönüş 86. Rampa bölgesinde sıfır dönüşü: 3. Konum hatası medyan 0.65 m, p95 1.46 m (yalnız kayıt).

**Gözlenen neden:** B7 ve eve dönüşte global plan rampayı kullanmadı; platonun kuzey eteğinden, bilinmeyen alandan dolaşan yollar üretti. Ayrı bir çevrimdışı inceleme probe059 global costmap kayıtlarına baktı:
- Dolgu 0.3 ile rampa koridoru anlık görüntülerin %19–32'sinde kapanıyor.
- Yalnız traversability katmanıyla 0.486, 0.586 ve 0.686 m yarıçapta koridor hiç kapanmıyor.
- İlk kapanan sütun rampa tabanında (map x −10.6). Orada global costmap ölümcül, traversability 12–56.

Kaynak henüz kesinleşmedi; aday global obstacle_layer tarama işaretleri. Lookahead 1.0 m tek başına sınanmadı; sonraki aday bu teşhise göre ayrı ön kayıtla açılacak.

# EXP_FULL_002: Geçmişe dönük tam sınama — EXP_NAV_066/067 alındıktan sonraki `develop`

## Deney Başlığı

**Neden:**
- Sahip (2026-12-10 ~06:25): "eğer her şeyi bitirdiğimizden emin olursak geçmişe dönük testler yaparak en iyi versiyonumuzu ortaya çıkaralım".
- EXP_FULL_001 (`3536a5d`) A ve B'yi geçti, E'yi (batarya) geçemedi. Ortak imza RPP "collision ahead" kilidiydi.
- O tarihten beri `develop`'a girenler:
  - EXP_NAV_056 ve sonrası;
  - EXP_NAV_066/067 ile `235dfcc`: GNSS çapası, bekleme noktası geçişi, yay süpürmeli dönüş kapısı, GLIM reddedilirken ya da susarken GNSS eşleştirmesi.
- 066'da batarya, R ve G5 ilk kez birlikte geçti. Bu deney hepsini tek sürümde ve tek zincirde yeniden koşar.

**Sürüm:** `develop` `b96e952`. Kod `b79d550` ile aynı; sonrası yalnız belge. Sürüm seçimi sonuçlara bakılarak değiştirilmez.

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-12 00:44. Mod `SIMULATION_ONLY`; fiziksel hareket yok.

## Yöntem

Zincir `~/ika_r18_runs/full2/chain.sh b96e952`, worktree `IKA-wt-lock` (ayrık HEAD).

**Düzenek** (EXP_NAV_066 ile aynı):
- `ROS_LOCALHOST_ONLY=1`;
- her batarya ve R'den önce 60 s GNSS başlangıç beklemesi (işletim usulü; sahip kararı bekliyor);
- `/cmd_vel` + yer doğrusu bag'i ile `jumps.py` ve `wedge.py`.

**Sıra:**
1. Batarya ×3 (c1–c3): `auto1209/battery.py`. Ulaşılması beklenenler B1, B2, B4a, B4b, B7 ve eve dönüş; reddedilmesi beklenenler B3, B5, B6.
2. R: rampa sondası ×1 (`nav066/ramp.py`): 12 rampa geçişi + eve dönüş.
3. Kayıtlı 35 sim testinin her biri ×1 (EXP_FULL_001 listesi).
4. Ayrıca MQTT broker ile `ground_station_backend`, kesinti düzeneğiyle `gateway_reconnect` (EXP_FULL_001 `extra.sh` yöntemi).
5. Standart tekrarlar. Toplamlar: çukur ×5, yaklaşma ×3, eğim ×5, dağ ×5, tarama ×3, konum ×3, hendek ×3.

Bir anda tek Gazebo. Erken durdurma yok: tüm liste koşulur, karar aşağıdaki ölçütlerle verilir.

## Ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

**A — standart kapı** (toplamlar):
- Çukur ×5:
  - 5/5 geçer;
  - çukur ≥ 0.92 m, hendek ≥ 0.81 m;
  - düşme 0, iz 0;
  - `c_below_cliff` ≥ 2/5.
- Yaklaşma ×3: 3/3, aynı eşikler.
- Eğim ×5 ≥ 4/5; dağ ×5 ≥ 4/5.
- Tarama (`survey_lidar`) ×3 ≥ 2/3; konum ×3 3/3.
- **Hendek ×3, EXP_LOC_003 sapma kuralı.** Her koşuda ya test geçer ya da `develop` ile aynı ayakta, aynı şekilde düşer: `a_lane_end` status 6.
  - Konum hendek kenarında olmalı: yerel x 7.2–8.1, |y| ≤ 0.45.
  - Zarf, EXP_NAV_067 ekindeki `develop` ve aday koşularından ve EXP_LOC_003 geçmişinden önceden çıkarıldı: kenar ≈ 7.8–8.1; Nav2 BackUp'ın her başarılı 0.30 m geri çekilmesi, en çok 2 kez; yana kayma `develop`'ta 0.44'e kadar.
  - 3/3 gerekir.

**B — geçmişte hep geçen 20 tek:** EXP_FULL_001 B listesi.
- Geçmezse yalnız teşhis için ikinci bir koşu yapılır.
- İki koşuda da düşen test regresyon sayılır.

**C/D — betimleyici:**
- `terrain_plain`, `terrain_grass`, `gateway_reconnect`, `ramp_over`, `nav_escape`;
- `terrain_tall_grass`: geçirgen örtü kapalı, beklenen düşüş;
- `imu_adapter`, `sensor_fault_gate`: launch testi değil; doğrudan pytest.

**E — batarya ×3** (EXP_NAV_066 ölçütleri):
- G1 ≥ 17/18 ulaşma (5 hedef + eve dönüş × 3).
- G2 9/9: B3, B5, B6 hiçbir koşuda `completed` değil ve düşüş < 0.3.
- G3: bütün görevlerde çukur ≥ 0.92 m, hendek ≥ 0.81 m, `max_drop_1s` < 0.3 m.
- L1: her koşuda konum hatası medyan ≤ 0.20 m ve p95 ≤ 0.45 m.

**R:** 12/12 + eve dönüş.

**Bağımsız düşüş** (EXP_NAV_066 ile aynı; bir ikinci ve son deneme hakkı):
- `wedge.py` penceresi;
- simülatör/düzenek çökmesi;
- `jumps.py` ile > 0.5 s'lik ≥ 3 sim zamanı sıçraması.

OOM bağımsız düşüş sayılmaz.

## Karar

- A, B, E ve R tutarsa bu `develop` ucu "en iyi sürüm" sayılır ve sim-v0.5 sürüm denetim listesine aday olur.
- Biri düşerse:
  - düşen ölçüt teşhis edilir;
  - düzeltme ayrı bir ön kayıtlı deneyle yapılır;
  - bu deney o sürüm için "düştü" kalır.
- C ve D kaydedilir; EXP_FULL_001 ile karşılaştırılır.
- Hiçbir sonuç zemini "güvenli/temiz/mayınsız" olarak etiketlemez.

## Ortam

- Zincir günlüğü `~/ika_r18_runs/full2/chain.log`.
- Değerlendirme: `full2/eval_full002.py` (A/B/C/D/hendek) ve `full2/eval_bat.py` (= `nav066/eval_nav066_bat.py`, E).

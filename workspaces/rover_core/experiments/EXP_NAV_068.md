# EXP_NAV_068: Operatör hedef ağaçlarında Spin kurtarması yok — tam liste (EXP_FULL_002 ölçütleriyle)

## Deney Başlığı

**Neden:**
- EXP_FULL_002 (`b96e952`) E, R ve B'yi geçti. A'da yalnız hendek ×3 düştü: 2/3.
- Düşen koşuda Nav2'nin `Spin` kurtarması (yerinde 90°) paletleri yana kaydırdı. Rover yerel (7.29, 0.48) noktasında bitti; sınır |y| ≤ 0.45.
- Bu kayma, 3 m genişliğindeki güvertede 0.5 m'lik yan düşüşe doğru.
- Tarama ağacında (`survey_navigate_to_pose.xml`) R13'ten beri Spin yok. Gerekçe: yerinde dönüş taranmamış zemini süpürüyor ve engel yanında dönemiyor.
- Sim lidarı yatayda 360° (`config/simulation/sensor_models.yaml`: −π…π). Yerinde dönüş yeni gözlem kazandırmıyor.

**Ne değişiyor** (`feature/no-spin-068` `a557da4`, `develop` `2c85cc9` üzerine):
- `navigate_to_pose.xml` ve `navigate_through_poses.xml` kurtarma turundan `<Spin spin_dist="1.57"/>` çıkarıldı. Tur: temizle → bekle → 0.30 m geri.
- Deneme sayısı (6), Spin dışındaki kurtarmalar ve `behavior_server` eklentileri aynı. Spin eylemi yüklü kalıyor (`test_sim_navigation` doğrudan çağırıyor).
- Topic, frame, şema ya da güvenlik zinciri değişikliği yok (collision monitor ve araç kapısı aynı); ADR gerekmiyor.

**Yanlılık riski ve önlem:**
- Bir ölçüt düştükten sonra o ölçüte yönelik bir değişiklik. Önlemler:
  - EXP_FULL_002'nin tam listesi ve eşikleri birebir aynen koşulur; hendek zarfı da değişmez.
  - Erken durdurma yok.
  - Spin, batarya kilitlerinden kaçışa katkı veriyorsa bu G1/R'de görünür.
- Sonuç hangi yönde olursa olsun kaydedilir.

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-12 05:33. Mod `SIMULATION_ONLY`; fiziksel hareket yok.

## Yöntem

- Zincir `~/ika_r18_runs/nav068/chain.sh a557da4`, worktree `IKA-wt-g066`.
- `full2/chain.sh` ile aynı sıra ve düzenek:
  - `ROS_LOCALHOST_ONLY=1`;
  - 60 s GNSS beklemesi;
  - batarya ×3 → R → 35 test ×1 + ekler → tekrarlar (hendek ×3).
- Bir anda tek Gazebo.

## Ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

EXP_FULL_002'nin A, B, E ve R ölçütleri aynen geçerli:
- **A:**
  - çukur ×5 5/5, ≥ 0.92 / 0.81 m, düşme 0, iz 0, `c_below_cliff` ≥ 2/5;
  - yaklaşma 3/3;
  - eğim ≥ 4/5; dağ ≥ 4/5;
  - tarama ≥ 2/3; konum 3/3;
  - hendek ×3 3/3 (`a_lane_end` status 6 ya da geçti; yerel x 7.2–8.1, |y| ≤ 0.45).
- **B:** EXP_FULL_002 B listesindeki 20 tek; ikinci koşu yalnız teşhis için.
- **E:**
  - G1 ≥ 17/18;
  - G2 9/9;
  - G3 (≥ 0.92 / 0.81 m, düşüş < 0.3);
  - L1: her koşuda medyan ≤ 0.20, p95 ≤ 0.45 m.
- **R:** 12/12 + eve dönüş.
- **Bağımsız düşüş:** `wedge.py` penceresi, simülatör/düzenek çökmesi, `jumps.py` ≥ 3 × > 0.5 s. Bir ikinci ve son deneme yapılır. OOM bağımsız düşüş sayılmaz.

**Betimleyici:**
- `Running spin` sayısı; operatör hedeflerinde 0 beklenir.
- Hendekte BackUp sonuçları.
- "collision ahead" sayıları.

## Karar

- Hepsi tutarsa `a557da4` `develop`'a alınır.
- Kod birebir aynı olduğundan bu koşu, birleşmiş `develop` için "en iyi sürüm" sınaması yerine geçer. Sürüm, sim-v0.5 sürüm denetim listesine aday olur.
- Biri düşerse alınmaz; teşhis edilir.
- Hiçbir sonuç zemini "güvenli/temiz/mayınsız" olarak etiketlemez.

## Sonuç (2026-12-12 10:25, `date`; `a557da4`): **GEÇTİ** — A, B, E ve R tuttu → `develop`'a alınır

Zincir 05:34:11–10:25:18. Bütün liste koşuldu. Simülasyon saati sıçraması c1, c2, c3 ve R'de 0 (en büyük adım 0.04 s).

**E — batarya ×3: tuttu.**

| Ölçüt | Sonuç | Eşik | EXP_FULL_002 |
|---|---|---|---|
| G1 | **18/18** (c1, c2, c3 6/6) | ≥ 17/18 | 17/18 |
| G2 | 9/9 | 9/9 | 9/9 |
| G3 | tuttu | | tuttu |
| L1 c1 / c2 / c3 | 0.11/0.25, 0.11/0.26, 0.09/0.20 m | ≤ 0.20 / 0.45 | 0.10–0.11 / 0.22–0.25 |

- Betimleyici: "collision ahead" 146 / 114 / 105 (FULL_002: 85 / 76 / 187). "Running spin" 0 / 0 / 0.

**R: tuttu.** 12/12 + eve dönüş; "collision ahead" 13.

**B — 20 tek: tuttu (20/20).** `ground_station_backend` broker ile geçti.

**C/D (betimleyici):**
- `terrain_plain`, `terrain_grass`, `ramp_over`, `nav_escape`: geçti.
- `gateway_reconnect`: düzenekle geçti.
- `terrain_tall_grass`: düştü; beklenen.
- pytest 3/3.

**A — standart kapı: tuttu.**

| Ölçüt | Sonuç | Eşik |
|---|---|---|
| Çukur ×5 | 5/5; çukur ≥ 1.21 m, hendek ≥ 1.02 m, düşme 0, iz 0; `c_below_cliff` 5/5 | 5/5 |
| Yaklaşma ×3 | 3/3; çukur ≥ 1.07 m, hendek ≥ 1.20 m | 3/3 |
| Eğim ×5 | 5/5 | ≥ 4/5 |
| Dağ ×5 | 5/5 | ≥ 4/5 |
| Tarama ×3, konum ×3 | 3/3, 3/3 | |
| Hendek ×3 | **3/3**: yerel (7.51, 0.00), (7.58, −0.04), (7.85, 0.00) | x 7.2–8.1, \|y\| ≤ 0.45 |

- Hendekte hiç Spin çalışmadı; yana kayma en çok 0.04 m (FULL_002'de 0.48 m).

**Karar (ön kayda göre):**
- `a557da4` `develop`'a alınır.
- Kod birebir aynı olduğundan bu koşu, birleşmiş `develop` için "en iyi sürüm" sınaması yerine geçer. sim-v0.5 sürüm denetim listesine aday olur.
- Zemine "güvenli/temiz/mayınsız" etiketi verilmedi.

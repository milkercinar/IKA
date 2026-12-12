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

# EXP_ROBUST_002 — GLIM girdisinden gövde süzgeci, Z6 nesnesiz düzlük ve dejenerasyon bekçisi

## Deney Başlığı

MVP R18.2 ([ROBUSTNESS_AND_REALISTIC_GROUND.md](../../../docs/11_testing/ROBUSTNESS_AND_REALISTIC_GROUND.md)).

Üç değişiklik, ayrı ayrı ölçülür (tek değişken):

1. **Gövde süzgeci** (`glim_ground_thinning`, `IKA_GLIM_SELF_FILTER`, varsayılan açık).
   - Ham `/sensors/lidar/points` bulutunun ~%5'i (bir kayıtta 54 639 noktanın 2 632'si) aracın kendi gövde kutusunda, LiDAR'a 0.40–0.53 m uzakta.
   - GLIM'in yakın mesafe sınırı 0.3 m olduğu için bu noktalar GLIM'e gidiyordu; kırpma modunda da böyleydi.
   - Gövde araçla birlikte hareket eder; kayıt eşleşmesini "hareket yok" yönüne çeker.
   - Kutu `lidar_self_filter` ile aynı formül (`lio_mapping.launch.py`).
2. **Z6 nesnesiz düzlük parkuru:**
   - dünya `rough_terrain_v0.6`: zemin 800 m, başlangıç `plain` (220, 0), 160 m içinde nesne yok, LiDAR menzili 60 m;
   - test `test_sim_terrain_plain` (suite `robust`).
3. **Dejenerasyon bekçisi:**
   - `terrain_hazards.planar_observability`: taramadaki yüzey normallerinden x, y, yön için bilgi matrisinin özdeğerleri;
   - `glim_ground_thinning` her 5 taramada bir yayınlar (`/glim_ros/observability`, iç ad alanı);
   - `lio_map_bridge` `DegeneracyGate`: en küçük özdeğer eşiğin altına inerse GLIM düzeltmesi tutulur ve araç EKF ile en çok `degeneracy_dead_reckoning_m` (10 m, yer tutucu) konum yayınlar. Eşiğin 1.5 katında 3 ardışık ölçümle bekçi açılır ve GLIM, EKF tahminine yeniden bağlanır;
   - `IKA_GLIM_DEGENERACY_MIN` (0: kapalı; 2026-11-30 22:20'den beri varsayılan 1.0).

## Hipotez

Koşudan önce sabit (2026-11-30):

- Z6 eşikleri (`test_sim_terrain_plain.py`):
  - 12 m'lik karenin dört köşesi `SUCCEEDED`;
  - her köşede `|map->base_link − gerçek| ≤ 1.0 m`.
- Bekçi eşiği `IKA_GLIM_DEGENERACY_MIN=5` (19:20'de 2.5'e değişti, aşağıya bkz.).
  - Kayıttaki dağ koşusunda (bag_m2) en küçük özdeğer yol boyunca 13.8–70, başlangıçta ~60.
  - Yapay nesnesiz düzlükte < 1.
- Karşılaştırmalar ve sayılar:
  - A) gövde süzgeci: `test_sim_terrain_mountain` 10 koşu (süzgeç açık), EXP_ROBUST_001 temel çizgisiyle (süzgeç yok);
  - B) Z6 bekçi kapalı 5 koşu, açık 5 koşu (ikisinde de gövde süzgeci açık);
  - C) bekçi açıkken regresyon: dağ, eğim, çukur/hendek, LiDAR kaybı, eşleme, tarama; her biri ≥10 koşu (EXP_ROBUST_001 ile aynı ölçüt). Bekçinin bu parkurlarda yanlışlıkla kapanması sayılır (köprü günlüğünde "GLIM degenerate").
- Beklentiler (eşik değil):
  - gövde süzgeci dağ dönüş hatasını düşürür ya da etkisizdir;
  - Z6'da bekçi kapalıyken GLIM kayar, açıkken konum EKF kaymasıyla sınırlı kalır.

### Değişiklik 2026-11-30 19:20 (sayılı koşulardan önce)

- Keşif koşusu (sayılmaz; bekçi kapalı, gövde süzgeci açık, `b681f62`): Z6'da GLIM aracı duruyor sandı, araç 30 m gitti; köprü bunu kabul etti (`map->base` hatası 29.7–30.7 m). Gözlenebilirlik ölçüsü düzlükte 18.9–19.3 çıktı: eşik 5 bekçiyi açsa bile tetiklemezdi.
- Kök neden: düzlükte uzakta 0.5 m'lik bir voksel tek LiDAR halkası tutar, yani yüzey değil, gürültülü bir çizgi (yay). Çizginin "normali" çizgiye dik herhangi bir yöndür ve 1 cm gürültü onu yana yatırır. Kayıttaki bir taramada (bag_plain) 248 sahte "dik yüzey" vardı.
- Düzeltme: `planar_observability` çizgi gibi vokselleri de atar (orta yayılım < 0.3 × en büyük). Birim testi: halkalı düzlük, eski kodda 2.15, yeni kodda < 1.
- Kayıtlarda yeni değerler: düzlük 0.8 (önce 19.3); dağ kaydı (bag_m2) en düşük 4.9, %10'luk 8.9, ortanca 26.6 (önce en düşük 13.8).
- Bu yüzden bekçi eşiği **5 → 2.5** (düzlüğün ~3 katı, dağ en düşüğünün yarısı). Testlerin geçme eşikleri (köşe ≤ 1.0 m) değişmedi; bekçi açık hiçbir sayılı koşu yapılmamıştı.
- Dead reckoning sınırı (10 m, yer tutucu) yalnız `/localization/pose` içindir: aşılınca görev katmanı "localization not current" görüp gerekçeyle durur. `map->odom` TF'i tutulan düzeltmeyle yayınlanmaya devam eder, Nav2 EKF ile sürer. Z6 testi `map->base` hatasını ölçer: kaçış var mı yok mu.

### Değişiklik 2026-11-30 22:20 (sayılı koşulardan önce)

- Keşif (`6677152`, eşik 2.5, pürüzlü şerit ×2): bekçi şeritte de tetiklendi. Başlangıçta, şeride bakarken ölçü 1.8'e indi; dönüşte, ileri bakan LiDAR seyrek batıyı görürken 1.1–2.1'e. Her kurtuluşta GLIM, kayan paletlerin odometrisine yeniden bağlandı ve hata kalıcı oldu: en büyük harita hatası 1.49 ve 0.88 m, bir dönüş 0.99 m.
- Ölçü değerleri: Z6 düzlükte sürüşte 0.0–0.3 (dururken 0.8), şeritlerde en düşük 1.1, dağ kaydında en düşük 4.9; çakıl yamasında 20–56.
- Değişiklik 1: kurtuluşta GLIM'in pozu, tutulan düzeltme + EKF dead reckoning ile karşılaştırılır (`glim_still_plausible`: yol orantılılık sınırı ve yön sınırı). Makulse GLIM korunur, hız sınırlı kapı haritayı ona geri getirir. Değilse, Z6'daki gibi, yeniden bağlanır.
- Değişiklik 2: eşik **2.5 → 1.0** (düzlükte sürüş değerinin ~3 katı, şeritlerin en düşüğünün altında); varsayılan da 1.0.
- Testlerin geçme eşikleri değişmedi.

## Ortam

Gazebo

- Experiment ID: EXP_ROBUST_002
- Tarih/saat: 2026-11-30 –
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch: `feature/robustness-r18-1-multirun`
- Container image / config: `ika-r8` (ekransız), her koşudan önce yeniden başlatma; `scripts/run_sim_repeats.sh`, `scripts/sim_repeat_report.py`.
- World/environment: `rough_terrain_v0.6`, `ika_survey_field`.

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Simülasyon: Gazebo Fortress, ROS 2 Humble, GLIM 1.2.2, Nav2.

## Sonuçlar

Sayılı koşular A (2026-12-01 gece, `e8a94ce`, `ika-r8`, her koşudan önce yeniden başlatma; eşikler değişmedi):

| Karşılaştırma | Geçen | Ana ölçü (ortalama / en kötü) |
|---|---|---|
| B) Z6 bekçi açık (eşik 1.0) | 5/5 | köşede harita hatası 0.50 / 0.62 m |
| B) Z6 bekçi kapalı | 1/5 | köşede harita hatası 96 / 121 m (4 koşuda GLIM kaçtı) |
| A) dağ, gövde süzgeci + bekçi açık | 7/10 | zirve 0.74 / 4.10 m; harita hatası 0.16 / 0.35 m |

- Bekçi Z6'yı çözüyor: kapalıyken 4/5 koşuda GLIM aracı duruyor sandı, araç ~120 m kaydı. Açıkken 5/5.
- Dağda bekçi hiç kapanmadı (günlükte "GLIM degenerate" yok); konum hatası düşük (en kötü 0.35 m).
- **Gerileme:** `sim-v0.3` temel çizgisinde dağ 10/10 idi, A'da 7/10. Üç düşüş de zirvede: araç zirvenin 0.4–4.1 m yakınında takılıyor (RPP "collision ahead", Spin "Collision Ahead", ilerleme yok). Konum hatası küçük olduğundan neden konum değil, zirvedeki harita/plan davranışı. Koşu 4 zirvede 1505 s oyalandı; test zaman aşımında süreçler kapandığı için dönüş hiç başlamadı. Kök neden aşağıda.

Dağ teşhisi (2026-12-01 sabah, sayılmaz; `088c7c6`, komut/plan/TF kaydı + bellek izi):

- Koşu A'daki gibi düştü: zirve hedefine 0.35 m'de kaldı, 1016 s sonra `ABORTED`; GLIM belleği 12 dakikada 0.18 → 8.5 GB, çekirdek GLIM'i öldürdü.
- Kayıt:
  - araç 79. saniyede hedefin 0.35 m yakınına geldi (harita pozuyla 0.33–0.40 m; genel hedef toleransı 0.3);
  - RPP yerinde dönüşe geçti ve 250 s boyunca hiç durmadan döndü: komut 0.8 rad/s (yumuşatıcı sınırı), gerçek dönüş 1.4–1.9 rad/s;
  - yerinde dönüşte simüle paletler komutun 1.8 katı hızla döndü (zirvede eğim ~2°).
- Mekanizma: Humble RPP yerinde dönüş komutunu *ölçülen* dönüş hızının ± `max_angular_accel` / denetim frekansı (3.2 / 10 = 0.32 rad/s) içine sıkıştırıyor. Ölçülen hız 1.4 olunca her komut ≥ 1.08 rad/s ve hep aynı işarette kaldı: araç hedef yönünü geçip durmadan döndü (pozitif geri besleme).
- Bellek: sürekli dönen taramalar GLIM'e durmadan yeni anahtar kare ve alt harita ekletiyor (~1 GB/dk).
- Düzeltme (`d4ab3a4`): RPP `max_angular_accel` 3.2 → 20. İvme sınırını açık çevrimli `velocity_smoother` (1.5 / −2.0 rad/s²) zaten uyguluyor; RPP'nin ölçüme bağlı sıkıştırması artık ±0.8 rad/s içinde hiç bağlamıyor ve kaçan dönüşü tersine çevirebiliyor.
- Simdeki 1.8 kat dönüş kazancı fizik modelinin özelliği; gerçek palette kazanç bilinmiyor. Düzeltme, kazançtan bağımsız olarak geri beslemeyi kırıyor.

Keşif `d4ab3a4` ve `4e56738` (sayılmaz, kayıtlı):

- `d4ab3a4`: sonsuz dönüş bitti, ama araç hedef yönü etrafında sağa sola salındı (0.33 m, zaman aşımı, GLIM yine bellekten öldü). Bu sırada köprü GLIM'in her dönüşteki 0.1–0.2 m'lik oynamasını kabul ediyordu: `map -> odom` 125 s'de 11.2 m yol aldı, EKF ve gerçek konum sabitti.
- `4e56738` (yerinde dönüşte düzeltmeyi tut): oynama büyük ölçüde kesildi (1 s pencerede yayılma ortanca 0.06 → 0, p95 0.18 → 0.07 m), ama araç yine 0.31–0.35 m'de salındı (0.53 m, zaman aşımı).
- **Asıl kök neden:** Nav2 planı z = 0'da; RPP plan noktalarını eğik `base_link`'e (zirvede 3.36 m yükseklikte) çevirip yatay uzaklığı orada ölçüyor. Kayıtta bu uzaklık gerçek yatay uzaklıktan 0.15–0.60 m kısa: yükseklik × eğim (zirvede 3.36 m × sin 2.5° ≈ 0.15 m; yamaçta 2.5 m × sin 11° ≈ 0.5 m). Hedef denetleyicisi ise `odom` çerçevesinde doğru uzaklığı görüyor. Sonuç: RPP "toleranstayım" deyip hedef yönüne dönüyor, denetleyici xy'yi hiç kabul etmiyor, araç sonsuza dek dönüyor. Yamaçtaki salınım da aynı bozulmadan (taşıma noktası 0.5 m kayık).
- `sim-v0.3`'ün 10/10'u bu bakımdan şanstı: zirve hatası hep sınırdaydı (0.24–0.30 m).
- Çözüm adayı: Nav2'ye eğimi atılmış bir taban çerçevesi (REP-120 `base_footprint`). Sözleşmede yok (`rover_description/README.md`): **ADR ve Oğuzhan onayı gerekir.** Kanıt için teslim edilmeyecek deney dalı `exp/r18-level-base-frame` (`d749bfb`): dağ ×2, eğim ×1, ot ×1.
- Deney dalı sonucu (`d749bfb`, sayılmaz): dağ 2/2 (zirve 0.25 ve 0.24 m, 188 ve 184 s; dönüş 0.15 ve 0.13 m; GLIM en çok 0.48 GB), eğim 1/1 (15° tepe 0.34 m), ot 1/1 (0.16 / 0.10 m).
- Karar (Oğuzhan, 2026-12-01): `base_footprint` için ADR onaylandı; GNSS kayma sınırı için ADR hazırlanıp R18 içinde uygulanacak. ADR 2026-12-01, ROS 1.5.0, `0624768`.

Sayılı C2 dağ (`6a1509a`, ROS 1.5.0; 2026-12-01 14:58–16:02): **10/10 `PASSED`** (A 7/10; `sim-v0.3` 10/10).

| Ölçü | ortalama | p95 | en kötü | `sim-v0.3` (EXP_ROBUST_001) |
|---|---|---|---|---|
| zirve hedef hatası | 0.27 m | 0.42 m | 0.42 m | 0.28 / 0.30 m |
| dönüş hedef hatası | 0.26 m | 0.33 m | 0.34 m | en kötü 0.22 m |
| en büyük harita konum hatası | 0.33 m | 0.49 m | 0.51 m | |
| duvar süresi | 372 s | | 391 s | 512 / 795 s |

- Zirvede dönüş ve GLIM bellek tükenmesi bir daha görülmedi; koşular 364–391 s'de, sabit.
- Bedel: GNSS (σ 0.5 m yer tutucu) zirve ve dönüş hatasını `sim-v0.3`'e göre ~0.1 m artırdı (en kötü 0.42 / 0.34 m, eşik 0.6).

Sayılı C2 Z6 düzlük, bekçi açık (`6a1509a`; 16:54–17:22): **5/5 `PASSED`**; köşede en büyük harita hatası ortalama 0.58 m, en kötü 0.62 m (eşik 1.0; A: 0.50 / 0.62 m). GNSS burada hizalanmıyor (GLIM dejenere, köprü dead reckoning'de); açık iyileştirme.

## Yorum

## Karar

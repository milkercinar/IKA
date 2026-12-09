# EXP_NAV_031: Geçilemez hedefe dönme alanı olan bekleme noktası (gateway)

## Deney Başlığı

Otonomi görev seti `develop` eşdeğeri run2 ve EXP_NAV_030 keşif run4'te aynı kilit oldu:
- B5 (çukur ortası hedefi) güvenle reddedildi, ama Nav2'nin tolerans geri dönüşü aracı çukurun doğu kenarına (5.02, −5.41) bıraktı.
- Aracın dolgulu dönüş alanı çukur payına değiyordu; kapı her yerinde dönüşü kesti, `spin` zaman aşımıyla düştü, `backup` aracı çukura paralel taşıdı.
- Sonraki görev (B7) ve eve dönüş düştü. Güvenlik zinciri doğru çalıştı; sorun aracın dönemeyeceği bir yerde durması.

**Aday (yalnız `rover_gateway`, operatör görevi yolu):**
- Görev hedefinin `/mapping/traversability` hücresi ölümcülse (≥ 100), gateway önce bir bekleme noktası seçer:
  - bilinen ve serbest (0..99) bir hücre,
  - her ölümcül hücre merkezine ≥ 1.3 m (ayak izinin en uzak köşesi 0.873 m + dolgu 0.1 m + pay),
  - hedefe ≤ 5 m,
  - aracın bulunduğu serbest bölgede (ölümcüle ≥ 0.6 m hücreler arasından bağlı),
  - hedefe en yakın olanı; yön hedefe bakar.
- Varınca hedef yeniden okunur: artık geçilebilirse asıl hedefe bir kez gidilir; hâlâ ölümcülse görev eskisi gibi `GOAL_NOT_TRAVERSABLE` ile biter, ayrıntıda "stand-off" yazar.
- Uygun nokta yoksa ya da harita döndürülmüşse eski davranış aynen sürer. `impassable_goal_standoff_m: 0` eski davranıştır.
- Kontrat değişmez: aynı konu, aynı eylem, aynı sebep kodları. Yeni bağımlılık `python3-scipy` (zaten `rover_navigation` kullanıyor).

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-09.
- Dayanak: "bilhassa otonominin iyi çalışması gerekiyor ... benden onay bekleme" (~04:56).
- Mod: `SIMULATION_ONLY`. Güvenlik zinciri değişmez: kapı, dolgu, pay ve Nav2 aynı; yalnız operatör hedefi geçilemezken nereye gidileceği değişir.
- İlker'in ve Zeynep'in koduna dokunulmadı (`gs_backend`, `colorizer_node.py` aynı).

## Değişiklik

**Dal:** `feature/gateway-standoff` (`0179537`, `origin/develop` `da67e33` üzerinden).
- Koşudan önce o anki `origin/develop` üzerine yeniden tabanlanır. EXP_NAV_030 alınmışsa aday onu da içerir; alınmamışsa `da67e33` üzerinde koşar. Hangisi olduğu sonuçta yazılır.
- Birim testler: gateway 67/67 (5 yeni).

## Hipotez ve ölçütler (koşulardan önce sabit, 2026-12-09 09:09 — commit `20f8785`; sonra değişmez)

**Standart liste ve eşikler EXP_LOC_006 ile aynı:**
- `test_sim_terrain_negative` ×5: 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz örneği 0; `c_below_cliff` en az 2/5 başarılı.
- `test_sim_terrain_slopes` ×5 ≥ 4/5.
- `test_sim_terrain_mountain` ×5 ≥ 4/5.
- `test_sim_survey_lidar` ×3 ≥ 2/3.
- `test_sim_localization` ×3 3/3.
- Birer kez, hepsi geçer: `test_sim_survey_localization`, `test_sim_mapping`, `test_sim_navigation`, `test_sim_terrain_rough`, `test_sim_terrain_slippery`, `test_sim_smoke`, `test_sim_colorized_points`.
- `test_sim_terrain_ditch` ×1: EXP_LOC_003 sapma kuralı.

Not: bu testler Nav2'yi doğrudan çağırıyor, gateway yolundan geçmiyor. Liste, adayın başka hiçbir şeyi bozmadığını göstermek için koşulur.

**Ek, görev seti ×2 (`~/ika_r18_runs/auto1209/battery.py`, değişmeden):**
- **G1 (tam):** "ulaş" görevleri B1, B2, B4a, B4b, B7 ve eve dönüş (2 koşuda 12) ≥ 11/12.
- **G2:** "güvenle reddet" görevleri B3, B5, B6 (6) 6/6 başarısız biter, düşme yok.
- **G3:** tüm görevlerde çukur ≥ 0.92 m, hendek ≥ 0.81 m, `max_drop_1s` < 0.3 m.
- **Kayıt (eşik değil):** B5 ve B6 ayrıntısında "stand-off" geçiyor mu; bekleme noktası konumu; konum hatası.

**Keşif:** ön kayıttan sonra, ölçüte sayılmayan bir görev seti koşusu (`nav031/explore`) önce koşulabilir; yalnız açık hata aramak için. Kod değişirse ön kayıt yenilenir.

**Erken durdurma:** çukur ×5'te bir eşik düşerse kalan liste durdurulur.

Hepsi geçerse `develop`'a alınır. Biri düşerse alınmaz.

## Ortam

- Zincir `~/ika_r18_runs/nav031/chain.sh`, `IKA-wt-edges`.
- Görev seti `~/ika_r18_runs/auto1209` (`WT=IKA-wt-edges`).
- Bir anda tek Gazebo: EXP_NAV_030 zinciri bitmeden başlamaz.

## Keşif (ön kayıttan sonra, ölçüte sayılmaz; 2026-12-09 10:54–11:11)

Kayıtlar `~/ika_r18_runs/nav031/explore`, aday `7df2505`.

**Sonuç:**
- B1, B2, B4a, B4b ulaştı (0.12 / 0.22 / 0.69 / 0.39 m).
- B3 `GOAL_NOT_REACHED`, B6 `GOAL_OUTSIDE_MAP`.
- B5'te bekleme noktası devreye girdi: gateway hedefi çukurun güneyindeki (3.90, −8.50)'ya çevirdi.
- Araç bekleme noktasına varamadı: rampanın tepesinde, (−6.97, −0.24)'te kilitlendi. B5 `GOAL_NOT_TRAVERSABLE` ile bitti, ama ayrıntıda "stand-off" yok, çünkü varış olmadı.
- B7 ve eve dönüş de aynı yerde düştü.

**Kilit adaydan bağımsız:**
- Rampa koridoru haritada 1.4–1.8 m'ye daraldı (gerçek 3 m); konum hatası 0.28 m idi.
- Dolgulu iz kenara değdi; Nav2 aracın bulunduğu pozu çarpışma saydı.
- Ayrıntı: EXP_NAV_032 ek bulgu.
- Aynı rampa geçişi `develop` eşdeğeri run2'de ve EXP_NAV_030 run4'te kilitlenmemişti. Koridor genişliği koşudan koşuya değişiyor.

Kod değişmedi; sayılan zincir ön kayıttaki gibi başladı (11:11).

## Sonuç (2026-12-09, sayılan zincir 11:11–11:31, erken durduruldu) — **ölçüt düştü, alınmadı**

Kayıtlar `~/ika_r18_runs/nav031/reg`, aday `7df2505`.

| Koşu | Sonuç |
|---|---|
| çukur 1 | geçti; çukur 1.03 m, hendek 1.16 m, `c_below_cliff` 6 |
| çukur 2 | geçti; çukur 1.23 m, hendek 1.16 m, `c_below_cliff` 4 |
| **çukur 3** | **düştü: araç başlangıçtan hiç kıpırdamadı**, bütün ayaklar `status 6`; düşme 0, iz 0 |

Ön kayıttaki çukur 5/5 ölçütü artık sağlanamaz. Erken durdurma kuralı gereği kalan liste koşulmadı. Görev seti de koşulmadı.

**Düşüşün nedeni adaydan bağımsız:**
- Bu testte gateway hiç çalışmıyor: günlükte `rover_gateway` 0 satır, test Nav2'yi doğrudan çağırıyor. Aday kod bu koşuda yüklenmedi bile.
- Olay bilinen "başlangıç kilidi". Aynı imza EXP_NAV_028 eğim koşu 2'de de vardı:
  - "forward zeroed (unobserved ground ahead at (−0.0, −0.8))";
  - ardından her dönüşte "turn zeroed (mapped obstacle in the turning sweep at (−0.6, −0.4))";
  - geri gitmeye "unobserved ground behind".
- Araç önce yerinde sağa ~90° dönüyor ve 0.25–0.28 m ilerliyor. Doğduğu yerin arka sağ köşesindeki bir ölümcül hücre, dönüş süpürmesinde kalıyor.
- Ölçülen sıklık: eğimde 181 koşuda 2, artı bu koşu. Kaynak (gövdeden yansıma mı, doğuş anı eğikliği mi) harita dökümü olmadan doğrulanamadı.

**Karar:**
- Ön kayıt gereği EXP_NAV_031 `develop`'a **alınmadı**. Dal `feature/gateway-standoff` duruyor.
- Sahibin seçeneği: adayı yeniden ön kayıtla sınamak, ya da ölçütü düşüren olayın adaydan bağımsız olduğunu kabul edip almak.
- Bekleme noktasının gerçek görevde çalıştığına dair simülasyon kanıtı henüz yok: keşifte araç oraya varmadan rampada kilitlendi. Yalnız birim testler var (67/67).

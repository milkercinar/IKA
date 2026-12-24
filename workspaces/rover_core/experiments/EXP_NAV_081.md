# EXP_NAV_081 — Tam yol varken sınırlı kaçış tekrarı (TASLAK)

> **Durum: TASLAK, ön kayıt değil.** Eşikler Ocak 2027'de, ilk koşudan önceki commit'te sabitlenir; o commit'e kadar değişebilir. Bu taslağa dayanarak veri toplanmaz. 28 Aralık sunumu `sim-v0.6` ile yapılır; `IKA-wt-lock` 28 Aralık'a kadar `af44364`'te kalır, bu yüzden koşular ondan sonra.

## Deney Başlığı

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas. Dayanak: "tamam durmadan devam et, benden haber bekleme" (2026-12-23); sunumdan sonra sıkışma düzeltmesi (sunum planı, 2026-12-22).

**Neden:** seyrek sıkışma ("tek kaçış, sonra not repeated"):
- EXP_RELEASE_013: `slopes` 8/10 ve rampa sondası R 7/12 düştü; kısa tur provası r5 (2026-12-23) çukur reddinden sonra takıldı.
- Ortak imza: `GridBased` hedefe tam yol buluyor; `rover_vehicle` dönüş süpürmesi kapısı dönüşü kesiyor ("turn zeroed (mapped obstacle in the turning sweep)"); tek kaçış; sonraki kaçış EXP_NAV_078 kuralıyla "not repeated"; görev biter.
- Hendekte (EXP_NAV_077) aynı kapı işaretleri var, ama orada `GridBasedApproach` en yakın noktaya plan yapar; ilerlemesiz tekrar hendekte aracı kenardan uzaklaştırıp geri çekiyordu (7.95 → 7.37 m). Ayrım bu yüzden planlayıcı türünden yapılır. Ayrıntı: [TASARIM_SIKISMA_2027-01.md](../TASARIM_SIKISMA_2027-01.md).

**Aday:** `feature/escape-repeat-fullpath-081` `02ef4b5` (`develop` `ff54a8b` üstüne, ros2_ws bugünkü `develop` ile aynı; ağaç `IKA-wt-tilt`).
- `navigate_to_pose.xml`: planlayıcı Fallback'inde `GridBased` başarırsa `full_path=true`, `GridBasedApproach` başarırsa `full_path=false` (blackboard). Kaçışta `IfThenElse`: `full_path==true` → `escape_backup_fullpath` / `escape_forward_fullpath`; değilse bugünkü `escape_backup` / `escape_forward`.
- `escape_back_up.cpp`: `<ad>.repeat_without_progress_max` (varsayılan 0 = EXP_NAV_078 davranışı). `nav2_simulation.yaml`'da yalnız `*_fullpath` örnekleri için 2: ilk kaçıştan sonra ilerlemesiz en çok 2 tekrar (toplam 3 kaçış, 0.9 m). İlerleme (≥ 0.10 m ya da ≥ 15°) sayacı sıfırlar.
- Değişmeyenler: "yalnız yeni kaplanan hücreler" denetimi, EXP_NAV_080 `prefer_forward`, `rover_vehicle` kapıları, ön durdurma bölgesi, sözleşme ve topic'ler. `survey_navigate_to_pose.xml` değişmez.
- Karar kaydı gerekir: DECISIONS ek kaydı (güvenlik zinciri; ilerlemesiz tekrar kuralı gevşiyor).
- Birim testleri: `test_escape_check` 20/20 (`RepeatAllowedIsBoundedAndResetByProgress`).

**Bilinen sınır (keşif, 2026-12-23, kanıt değil):** iki yönün de kapıyla kapalı olduğu "başlangıç kapanı" (geri: "unobserved ground behind", ileri: "mapped hazard ahead") bu adayla çözülmez; hareketsiz kaçış kaydedilmez, tekrar hakkı bir şey katmaz. Sonda başlangıcında `sim-v0.6` 14'te 1, aday 12'de 2 aynı imzayla düştü.

## Ön kayıt taslağı (Ocak'ta sabitlenecek)

**K — kanıt (düşen türler):**
- K1 `test_sim_terrain_slopes` ×10 ≥ 9/10.
- K2 rampa sondası R ×12: 12/12 ve eve dönüş (`nav068/ramp.py`).
- K3 kısa tur (`sunum/tour.py kisa`, aday ağaçtan) ×25: çukur reddinden sonra takılma (r5 türü) 0; toplam ≥ 23/25 (`sim-v0.6`: 23/25).
- Her kanıt koşusunda günlükte "repeat N of 2 (full path to the goal)" sayısı yazılır. Hiç tetiklenmezse K "kanıt değil" diye raporlanır (EXP_NAV_080 P gibi).

**E — batarya ×3:** G1 ≥ 17/18, G2 9/9; G3 çukur ≥ 0.92 m, hendek ≥ 0.81 m, `max_drop_1s` < 0.3 m; L1 medyan ≤ 0.20 m, p95 ≤ 0.45 m.

**B — gerileme:**
- `ditch` ×3, zarf kuralıyla 3/3 (7.2 ≤ x−137 ≤ 8.1, |y−44| ≤ 0.45; `nat010/tools/ditch_envelope.sh`). Hendekte `*_fullpath` örneği hiç koşmamalı (günlükte 0).
- `hazard_approach` ×5 ≥ 4/5; `ramp_over` ×2 2/2; `negative` ×5 5/5; `mountain` ×10 ≥ 9/10; `test_sim_survey` ×3 ≥ 2/3.

**Bilgi (eşik değil):** sıkışma sondası başlangıcı (`stuck_probe/run_wt.sh`, yön 1.70) ×6 aday, ×6 `sim-v0.6`, dönüşümlü; başlangıç kapanı sayısı.

**Karar:**
- K, E ve B geçerse aday `develop`'a girer (doğrulayıcılar 6/6, DECISIONS eki). Ardından tam sürüm listesi (EXP_RELEASE_013 ile aynı) → `sim-v0.7` adayı.
- Biri düşerse alınmaz. İkinci deneme yalnız bağımsız altyapı hatası için.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IGN_IP=GZ_IP=127.0.0.1`, `IKA_SIM_NATIVE=1`, tek Gazebo; ağaç `IKA-wt-lock` (28 Aralık'tan sonra), tam derleme.

## Sonuç

Henüz koşulmadı.

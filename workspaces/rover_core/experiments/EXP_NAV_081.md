# EXP_NAV_081 — Tam yol varken sınırlı kaçış tekrarı

> **Durum: DÜŞTÜ (2026-12-28 14:48; K1 `slopes` 7/10), aday alınmadı.** Ön kayıt 2026-12-28 13:06, ilk koşudan önce. Eşikler 2026-12-23 taslağındakiyle aynı; yalnız ağaç ve araç yolları 28 Aralık klasör birleştirmesine göre güncellendi. Bu commit'ten sonra eşik değişmez. Dayanak: Oğuzhan 2026-12-28 "hiç durmadan çalış ... otonomi işini bitirene kadar".

## Deney Başlığı

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas. Dayanak: "tamam durmadan devam et, benden haber bekleme" (2026-12-23); sunumdan sonra sıkışma düzeltmesi (sunum planı, 2026-12-22).

**Neden:** seyrek sıkışma ("tek kaçış, sonra not repeated"):
- EXP_RELEASE_013: `slopes` 8/10 ve rampa sondası R 7/12 düştü; kısa tur provası r5 (2026-12-23) çukur reddinden sonra takıldı.
- Ortak imza: `GridBased` hedefe tam yol buluyor; `rover_vehicle` dönüş süpürmesi kapısı dönüşü kesiyor ("turn zeroed (mapped obstacle in the turning sweep)"); tek kaçış; sonraki kaçış EXP_NAV_078 kuralıyla "not repeated"; görev biter.
- Hendekte (EXP_NAV_077) aynı kapı işaretleri var, ama orada `GridBasedApproach` en yakın noktaya plan yapar; ilerlemesiz tekrar hendekte aracı kenardan uzaklaştırıp geri çekiyordu (7.95 → 7.37 m). Ayrım bu yüzden planlayıcı türünden yapılır. Ayrıntı: [TASARIM_SIKISMA_2027-01.md](../TASARIM_SIKISMA_2027-01.md).

**Aday:** `feature/escape-repeat-fullpath-081` `edd37407` = `02ef4b5` + `develop` `d2fc3b6b` birleştirmesi (ros2_ws farkı yalnız adayın 5 dosyası). Koşu ağacı `~/Desktop/Projeler/IKA-calisma/sim`, tam derleme.
- `navigate_to_pose.xml`: planlayıcı Fallback'inde `GridBased` başarırsa `full_path=true`, `GridBasedApproach` başarırsa `full_path=false` (blackboard). Kaçışta `IfThenElse`: `full_path==true` → `escape_backup_fullpath` / `escape_forward_fullpath`; değilse bugünkü `escape_backup` / `escape_forward`.
- `escape_back_up.cpp`: `<ad>.repeat_without_progress_max` (varsayılan 0 = EXP_NAV_078 davranışı). `nav2_simulation.yaml`'da yalnız `*_fullpath` örnekleri için 2: ilk kaçıştan sonra ilerlemesiz en çok 2 tekrar (toplam 3 kaçış, 0.9 m). İlerleme (≥ 0.10 m ya da ≥ 15°) sayacı sıfırlar.
- Değişmeyenler: "yalnız yeni kaplanan hücreler" denetimi, EXP_NAV_080 `prefer_forward`, `rover_vehicle` kapıları, ön durdurma bölgesi, sözleşme ve topic'ler. `survey_navigate_to_pose.xml` değişmez.
- Karar kaydı gerekir: DECISIONS ek kaydı (güvenlik zinciri; ilerlemesiz tekrar kuralı gevşiyor).
- Birim testleri: `test_escape_check` 20/20 (`RepeatAllowedIsBoundedAndResetByProgress`).

**Bilinen sınır (keşif, 2026-12-23, kanıt değil):** iki yönün de kapıyla kapalı olduğu "başlangıç kapanı" (geri: "unobserved ground behind", ileri: "mapped hazard ahead") bu adayla çözülmez; hareketsiz kaçış kaydedilmez, tekrar hakkı bir şey katmaz. Sonda başlangıcında `sim-v0.6` 14'te 1, aday 12'de 2 aynı imzayla düştü.

## Ön kayıt (sabit)

**K — kanıt (düşen türler):**
- K1 `test_sim_terrain_slopes` ×10 ≥ 9/10.
- K2 rampa sondası R ×12: 12/12 ve eve dönüş (`scripts/sim_release/ramp.py`, `run_release.sh` aşama 5).
- K3 kısa tur (`~/ika_r18_runs/sunum/tour.py kisa`, `start.sh` `WT=` aday ağaç, `RETRY_WAIT=0`; geçiş = ilk denemede `TOUR_DONE 4/4 PASS`) ×25: çukur reddinden sonra takılma (r5 türü) 0; toplam ≥ 23/25 (`sim-v0.6`: 23/25).
- Her kanıt koşusunda günlükte "repeat N of 2 (full path to the goal)" sayısı yazılır. Hiç tetiklenmezse K "kanıt değil" diye raporlanır (EXP_NAV_080 P gibi).

**E — batarya ×3:** G1 ≥ 17/18, G2 9/9; G3 çukur ≥ 0.92 m, hendek ≥ 0.81 m, `max_drop_1s` < 0.3 m; L1 medyan ≤ 0.20 m, p95 ≤ 0.45 m.

**B — gerileme:**
- `ditch` ×3, zarf kuralıyla 3/3 (7.2 ≤ x−137 ≤ 8.1, |y−44| ≤ 0.45; `scripts/sim_release/ditch_envelope.sh`). Hendekte `*_fullpath` örneği hiç koşmamalı (günlükte 0).
- `hazard_approach` ×5 ≥ 4/5; `ramp_over` ×2 2/2; `negative` ×5 5/5; `mountain` ×10 ≥ 9/10; `test_sim_survey` ×3 ≥ 2/3.

**Bilgi (eşik değil):** sıkışma sondası başlangıcı (`~/ika_r18_runs/stuck_probe/run_wt.sh`, yön 1.70) ×6 aday (`IKA-calisma/sim`), ×6 `sim-v0.6` (`IKA-calisma/sunum` = `sim-v0.6` + yalnız yer istasyonu ön yüzü), dönüşümlü; başlangıç kapanı sayısı.

**Karar:**
- K, E ve B geçerse aday `develop`'a girer (doğrulayıcılar 6/6, DECISIONS eki). Ardından tam sürüm listesi (EXP_RELEASE_013 ile aynı) → `sim-v0.7` adayı.
- Biri düşerse alınmaz. İkinci deneme yalnız bağımsız altyapı hatası için.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IGN_IP=GZ_IP=127.0.0.1`, `IKA_SIM_NATIVE=1`, `LC_ALL=en_US.UTF-8`, tek Gazebo; ağaç `IKA-calisma/sim`, tam derleme. Koşucu `~/ika_r18_runs/nav081/run.sh` (sıra: A = K1+B tekrarları, E+K2 = `run_release.sh` aşama 5, K3, bilgi).

## Sonuç

**Düştü — K1 `slopes` 7/10 (ölçüt ≥ 9/10). Aday benimsenmez; `develop` değişmez.** Koşu `~/ika_r18_runs/nav081`, aday `edd37407`, 2026-12-28 13:06 – 14:48.

- **A (13:06–14:46):** `slopes` 7/10 (1, 5, 8 düştü), `mountain` 10/10.
- **Erken durdurma:** K1 düşünce karar belirlendi (ön kayıt: "biri düşerse alınmaz"). Kalan aşamalar sonucu değiştiremeyeceği için 14:47'de durduruldu: B'nin geri kalanı, E+K2, K3 ve bilgi sondaları. Süreçler kimlikleriyle kapatıldı. Bu aşamalar için sonuç **yok**; "geçti" ya da "düştü" diye okunmaz.
- **Tekrar kuralı sayımı ("repeat N of 2 (full path to the goal)"):** `slopes` toplam 3 (koşu 5'te 2, koşu 10'da 1), `mountain` 0.

**Düşüşler (üç ayrı tür):**
1. **Koşu 1, c) 25° hedefi — NavFn yol çıkaramadı.** Araç başlangıçta (harita 0.22, −0.08) hiç kıpırdamadı. `planner_server` 32 kez "Failed to create a plan from potential when a legal potential was found" yazdı; `GridBased` (A*) da `GridBasedApproach` (Dijkstra) da aynı hedefe düştü, görev 34 s sonra bitti. Sonraki hedefler normal sürdü. Aday kodla ilgisi yok: bu satır eski koşularda da sık (nav011'den beri; `negative`, doğal araziler, batarya ve sunum provası günlüklerinde). Bu yüzden ayrı bir sonda açıldı (NavFn kayıt sondası, keşif).
2. **Koşu 5, e) 30° hedefi — 25° platform sırtında sıkışma.** Araç 25° platformunun üstündeyken e) hedefi bilinmeyen alandaydı. `GridBased` (allow_unknown) platformun öbür sırtından geçen "tam yol" buldu. Sırtta kapı "mapped hazard ahead" ve "turn zeroed" verdi. Adayın iki tekrarı çalıştı ama RPP aracı her seferinde sırta geri sürdü. 8.34 m'de bitti (sınır 4.5 m). `sim-v0.6` EXP_RELEASE_013 koşu 8 ile aynı tür (15° tepesi). Yani "tam yol" bayrağı bilinmeyen alanda yanıltıcı; aday bu türü çözmüyor.
3. **Koşu 8, e) — kuzeydoğu köşesi, 5.04 m (sınır 4.5).** Tekrar kuralı hiç tetiklenmedi. EXP_RELEASE_013 koşu 4 (5.14 m) ile aynı açık risk.

**Sonraki iş:**
- NavFn kayıt sondası. Hata anındaki ham global costmap'i, robot konumunu ve hedefi kaydeder; NavFn 1.1.20 kaynağı çevrimdışı aynı girdiyle koşturulup hangi dalın düştüğü bulunur.
- Sırt sıkışması için planlayıcı/kapı uyumsuzluğu sondası (`~/ika_r18_runs/crest_probe`).

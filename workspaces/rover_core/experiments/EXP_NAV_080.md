# EXP_NAV_080 — Kaçış, yer açan yöne: koridorda arkadaki kenara doğru geri gitmek yerine ileri

## Deney Başlığı

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas. Dayanak: "tamam öyle planla, sunuma yetişir bir model çıkartacak şekilde çalışmaya başla. durmadan devam et. bir daha da benden haber bekleme" (2026-12-22). 28 Aralık sunumu; `sim-v0.6` yedek sürüm olarak kalır.

**Neden:** EXP_RELEASE_012 `slopes` koşu 1 düştü: d) ayak hedefi `status 6`.
- Durum: e) bitince araç 30° ve 35° platformları arasındaki 3 m'lik koridordaydı, (22.88, 15.74). 30° platformunun kenarı (y 14.5) aracın arka yanında kalıyordu.
- Yerinde dönüşü `rover_vehicle` dönüş süpürmesi kesti: "mapped obstacle in the turning sweep at (8.0, 14.8)".
- İki geri kaçış (0.3 m) kuyruğu kenara daha da yaklaştırdı: araç dünya (23.85, 14.84)'e geldi. Üçüncüsü "ilerleme yok" kuralıyla atlandı, görev bırakıldı.
- Kod `f1c0a7e` ile 20 eğim koşusunda 1 kez görüldü; aynı tür NAV_076/9'da da vardı.

**Aday:** `feature/escape-clearance-080` `3098882` (`develop` `35556de` üstüne; ağaç `IKA-wt-tilt`).
- `prefer_forward` (`escape_check.hpp`). EscapeBackUp başlarken üç şeye bakar:
  1. İleri 0.3 m'nin yeni kapladığı hücreler boş mu (aynı `newly_covered_free` kuralı)?
  2. İleri gidince ayak izi en yakın ölümcül hücreden ne kadar uzakta kalır (1.5 m içinde)?
  3. Geri gidince ne kadar uzakta kalır?
- İleri yol boşsa ve ileri gitmek geri gitmekten en az 0.05 m daha fazla açıklık bırakıyorsa geri kaçış reddedilir: "… - forwards instead". Ağaçtaki Fallback o zaman EscapeDriveOnHeading'i (ileri kaçış) koşturur.
- Ağaç, parametre, sözleşme ve topic değişmez. `rover_vehicle`'ın ileri kapısı ve ön durdurma bölgesi yürürlükte kalır.
- Çukur ya da hendek kenarına bakan araç eskisi gibi geri gider: ileri yol kenarı kapsar ya da açıklığı azaltır.
- Karar kaydı: DECISIONS 2026-12-20 "İleri Kaçış", 2026-12-22 üçüncü eki.
- Birim testleri: `test_escape_check` 19/19 (yeni `EscapeDirection` grubu, 7 test: koridor → ileri; çukur kenarı → geri; ileride erişilmeyen engel → geri; açık zemin → geri; ileride bilinmeyen zemin → geri; paralel duvar → geri; çokgen uzaklığı).

## Ön kayıt (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

**P — koridor sondası** (`~/ika_r18_runs/nav080/probe.sh`):
- Araç `rough_terrain.sdf` içinde dünya (23.0, 15.6), yaw 2.27 rad'da (130°) doğar. 30° platform kenarı sağ arkasında 0.9 m kalır.
- 20 s bekler, sonra 30° rampanın ayağına, (18.4, 12.0)'ye gider. Bu, `slopes` d) hedefiyle aynıdır.
- Önce `sim-v0.6` (`af44364`) ×2: bilgi için. Sonra aday ×3.
- **Ölçüt P:** aday ×3'te 3/3 `SUCCEEDED`. `sim-v0.6` sondada düşmezse P "kanıt değil" diye yazılır; o zaman da aday 3/3 geçmelidir.

**M:** `test_sim_terrain_slopes` ×10 ≥ 9/10.

**S:** `test_sim_survey` ×3 ≥ 2/3; "detected collision ahead" > 60 olan koşu ≤ 1/3.

**E — batarya ×3 + rampa sondası** (`nav068/eval_bat.py`, `nav068/ramp.py`):
- G1 ≥ 17/18, G2 9/9;
- G3: çukur ≥ 0.92 m, hendek ≥ 0.81 m, `max_drop_1s` < 0.3 m;
- L1: medyan ≤ 0.20 m, p95 ≤ 0.45 m;
- R: 12/12 + eve dönüş.

**B — gerileme:**
- `mountain` ×10 ≥ 9/10;
- `negative` ×5 5/5;
- `hazard_approach` ×5 ≥ 4/5;
- `test_sim_hazard` ×1 `PASSED`;
- `ramp_over` ×2 2/2;
- `ditch` ×3, zarf kuralıyla ≥ 2/3.

Doğal arazi (A) koşulmaz. Sürüm ölçütü değil; süre sunuma ayrılır.

**Karar:**
- P, M, S, E ve B geçerse aday `develop`'a girer (doğrulayıcılar 6/6). Ardından EXP_RELEASE_013 (`sim-v0.7` adayı, EXP_RELEASE_012 ile aynı liste).
- Biri düşerse alınmaz. 28 Aralık sunumunda `sim-v0.6` kalır.
- İkinci deneme yalnız bağımsız altyapı hatası için.

**Ortam:**
- `ROS_LOCALHOST_ONLY=1`, `IGN_IP=GZ_IP=127.0.0.1`, `IKA_SIM_NATIVE=1`, tek Gazebo.
- `bash ~/ika_r18_runs/nav080/run.sh 3098882` (`IKA-wt-lock`, tam derleme). Betik `nav079/run.sh` ile aynı, şu farklarla: P eklendi, M yalnız `slopes`, `hazard_approach` ×5, A yok.

## Sonuç

**Geçti — bütün ölçütler.** `~/ika_r18_runs/nav080`, 14:13–19:39 (2026-12-22). Altyapı yeniden koşusu gerekmedi.

- **P — kanıt değil.** `sim-v0.6` sondada da 2/2 geçti: durum 4, ayağa 0.22 / 0.20 m. Koridor sıkışması bu doğuşla yeniden üretilemedi. Aday 3/3 geçti: durum 4, 27–29 s, ayağa 0.21–0.22 m. Yeni kural hiç tetiklenmedi ("forwards instead" 0).
- **M:** `slopes` 10/10. Bütün koşularda d) ayağına ulaşıldı. "forwards instead" 0.
- **S:** `test_sim_survey` 3/3. "collision ahead" 14 / 25 / 14, eşik > 60 olan yok. "forwards instead" 0.
- **E:**
  - G1 18/18, G2 9/9, G3 ve L1 geçti. L1 medyan 0.10 / 0.14 / 0.09 m, p95 0.27 / 0.31 / 0.22 m. Üç koşuda da eve dönüş tamam.
  - R 12/12 ve eve dönüş (18:03).
  - c1 ve c3'te betik `BATTERY_DONE`'dan sonra kapanışta iptal edildi (EXP_RELEASE_012'de de); sonuç satırları tam.
- **B:**
  - `mountain` 10/10, `negative` 5/5, `hazard_approach` 5/5, `test_sim_hazard` 1/1, `ramp_over` 2/2.
  - `ditch` zarfı 3/3: x−137 = 7.63 / 7.65 / 7.68, |y−44| ≤ 0.14. Testin kendi çıkışı her zaman FAILED; karar yalnız zarf kuralıyla.
- **Yeni kuralın tetiklenmesi:** yalnız `hazard_approach` koşu 4'te bir kez. Geri 0.30 m gitmek ölümcül hücreye 0.32 m açıklık bırakıyordu, ileri gitmek 0.37 m; araç ileri kaçtı ve koşu geçti.

**Karar:** aday `develop`'a alındı (doğrulayıcılar 6/6). Sıradaki adım EXP_RELEASE_013 (`sim-v0.7` adayı).

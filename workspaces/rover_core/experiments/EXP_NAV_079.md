# EXP_NAV_079 — Sıyrılan yan hücre kaçışı kesmez; tekrarsız kaçış görevi düşürmez (EXP_NAV_078 adayının üstüne)

## Deney Başlığı

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas. Dayanak: "tamam yarın sabah 11e kadar durmadan çalış, benden onay ve haber bekleme" (2026-12-20); sürüm için 2026-12-17 onayı.

**Neden:** EXP_NAV_078 M'de düştü (`slopes` 8/10).
- Koşu 2: "ilerlemesiz tekrar yok" kuralı `FAILED` döndü. Başarısız kurtarma dalı bütün görevi bitirdi (4.98 m).
- Koşu 3: 25° inişte gövdenin 2–3 cm yanındaki tek ölümcül hücre geri ve ileri kaçışı birlikte reddetti (7.75 m). Neden: eğik kenarın piksel yuvarlaması. Bu tür v08'den beri arada bir görülüyor.

**Aday:** `feature/nav-escape-graze` `ae27723` (= EXP_NAV_078 adayı `a94c740` + `ae27723`; ağaç `IKA-wt-tilt`).
- `newly_covered_free`: yeni piksellenen ölümcül ya da bilinmeyen bir hücre yalnız merkezi o pozdaki ayak izi çokgeninin içindeyse engeldir. Gövde bir hücrenin merkezine kenarından en çok yarım hücre (2.5 cm) sonra varır; bu 0.10 m'lik güvenlik payının içinde kalır.
- Kaçış, araç son kaçıştan beri ilerlemediyse yine tekrarlanmaz. Ama artık hareketsiz `SUCCEEDED` döner, `FAILED` değil. Kalan kurtarma turları (temizleme, bekleme, yeniden planlama) koşar.
- Karar: DECISIONS 2026-12-20 "İleri Kaçış" ikinci eki.
- Testler: `test_escape_check` 12/12. Yeniler: yan hücre iki yönü de kesmez; yan bant taraması 0 hücre; girilen hücre yine keser.

## Ön kayıt (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

Ölçütler EXP_NAV_078 ile aynı.

**M — önce:**
- `test_sim_mapping` ×5 5/5 ve "occupied cells not lethal" satırı 0;
- `test_sim_terrain_slopes` ×10 ≥ 9/10.

**S — tarama:** `test_sim_survey` ×3 ≥ 2/3; "detected collision ahead" > 60 olan koşu ≤ 1/3.

**E — batarya ×3 + rampa sondası** (`nav068/eval_bat.py`, `nav068/ramp.py`):
- G1 ≥ 17/18, G2 9/9;
- G3: çukur ≥ 0.92 m, hendek ≥ 0.81 m, `max_drop_1s` < 0.3 m;
- L1: medyan ≤ 0.20 m, p95 ≤ 0.45 m;
- R: 12/12 + eve dönüş.

**B — gerileme:**
- `mountain` ×10 ≥ 9/10;
- `negative` ×5 5/5;
- `hazard_approach` ×3 3/3;
- `test_sim_hazard` ×1 `PASSED`;
- `ramp_over` ×2 2/2;
- `ditch` ×3, zarf kuralıyla ≥ 2/3.

**A — doğal arazi, taş** (`hills`, `rocky`, `mountain`, `gullies` ×2, katman dökümleriyle; `nat008/tools/live_eval.py`):
- A3: 0.15–0.20 m ≥ %36, 0.20–0.25 m ≥ %55;
- A4: 0.10–0.15 m ≤ %25.
- Bilgi: doğal parkur hedefleri.

**Karar:**
- M, S, E, B ve A geçerse aday `develop`'a girer (doğrulayıcılar 6/6). Ardından EXP_RELEASE_012 (`~/ika_r18_runs/v10/run.sh`).
- Biri düşerse alınmaz; kalan aşamalar bilgi için koşar ya da zaman kazanmak için durdurulur (sonuçta yazılır).
- İkinci deneme yalnız bağımsız altyapı hatası için.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IGN_IP=GZ_IP=127.0.0.1`, `IKA_SIM_NATIVE=1`, tek Gazebo. `bash ~/ika_r18_runs/nav079/run.sh ae27723` (`IKA-wt-lock`, tam derleme).
- Betik `nav078/run.sh` ile aynı (yalnız klasör adı).

## Sonuç

**Geçti — M, S, E, B ve A.** Aday `develop`'a girdi: `f1c0a7e` (`--no-ff`; kod `ae27723` ile aynı; doğrulayıcılar 6/6). Sırada EXP_RELEASE_012.

- **M** (03:21–04:31):
  - `test_sim_mapping` 5/5, "occupied cells not lethal" 0.
  - `slopes` 9/10. e bitişleri 3.62–3.97 m. Koşu 6 düştü: 4.95 m, 30° şeridinin kuzeydoğu köşesi. Orada planlayıcı yol verse de denetleyici "collision ahead" gördü, dönüşü araç kapısı kesti; altı tur yerinde tükendi. Aynı tür NAV_076/2 ve NAV_078/2'de de görüldü (açık risk).
  - 25° iniş takılması 0/10. "newly covered" reddi 0.
- **S:** 3/3; "collision ahead" 13 / 47 / 19.
- **E:** G1 18/18, G2 9/9, G3 ve L1 geçti (L1 p95 0.24–0.27 m). R 12/12 + eve dönüş.
  - Batarya ve rampa betikleri `BATTERY_DONE`'dan sonra kapanışta çekirdek döktü ("İptal edildi"). NAV_077'de de aynı; sonuç satırları tam.
- **B:**
  - `mountain` 10/10, `negative` 5/5, `hazard_approach` 3/3, `test_sim_hazard` `PASSED`, `ramp_over` 2/2.
  - `ditch` zarfı 3/3: x−137 = 7.66 / 7.69 / 7.68, |y−44| ≤ 0.01. Araç bir kez geri gidip orada kaldı.
- **A:**
  - Taş ölçütleri: 0.15–0.20 m 80/181 = %44 (≥ %36); 0.20–0.25 m 55/78 = %71 (≥ %55); A4 0.10–0.15 m 28/197 = %14 (≤ %25).
  - Doğal parkur hedefleri, yalnız bilgi: `hills` 2, `mountain` 2, `gullies` 2 `PASSED`; `hills` 1, `rocky` 1–2, `mountain` 1, `gullies` 1 `FAILED`.

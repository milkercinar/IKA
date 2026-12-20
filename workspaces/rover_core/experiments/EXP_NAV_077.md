# EXP_NAV_077 — Geri kaçış reddedilince ileri kaçış (EXP_NAV_076 adayının üstüne)

## Deney Başlığı

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas. Dayanak: "tamam yarın sabah 11e kadar durmadan çalış, benden onay ve haber bekleme" (2026-12-20); sürüm için 2026-12-17 onayı.

**Neden:** EXP_NAV_076 M'de düştü: `slopes` 8/10.
- Haritalama 5/5 geçti; 25° iniş takılması 0/10 kez görüldü.
- **Koşu 9:** araç 30° ile 35° platformları arasındaki 3 m'lik koridorda koridora dik duruyordu, kuyruğu duvar dibindeydi.
  - Dönüşü `rover_vehicle` dönüş süpürme kapısı kesti; RPP her denemede "collision ahead" verdi.
  - EscapeBackUp arkada duvarı gördü. Altı deneme 29 s'de tükendi.
  - Öndeki 35° duvarına ~0.9 m boşluk vardı. 0.3 m ileri gitmek aracı koridorun ortasına, dönebileceği yere getirirdi.
- **Koşu 2:** e 4.93 m'de bitti (sınır 4.5); deneme hakları koridorun doğu köşesinde bitti. Bu aday bu türü hedeflemiyor, risk olarak kalıyor.

**Aday:** `feature/nav-escape-forward` `d96ee9d` (= EXP_NAV_076 adayı `5c81a60` + `d96ee9d`; ağaç `IKA-wt-tilt`).
- `EscapeDriveOnHeading`: EscapeBackUp ile aynı "yalnız yeni kaplanan ölümcül/bilinmeyen hücre" denetimi, ileri yönde (`nav2_msgs/action/DriveOnHeading`).
  - `behavior_server` örneği `escape_forward`.
  - Operatör ağaçları (`navigate_to_pose.xml`, `navigate_through_poses.xml`) kaçış yuvasında önce geri gider. Geri reddedilirse 0.3 m, 0.05 m/s ileri gider.
- Tarama ağacı, eşikler, `rover_vehicle` ileri harita kapısı ve ön durma bölgesi değişmez.
- Karar: DECISIONS 2026-12-20 "İleri Kaçış".
- Testler:
  - `test_escape_check` 8/8; iki yeni test: kuyruk duvar dibindeyken ileri serbest, önde ölümcül ya da bilinmeyen hücre varsa ileri reddedilir.
  - `rover_navigation` pytest 100/100, `rover_survey` `test_coverage` 77/77, doğrulayıcılar 6/6.

## Ön kayıt (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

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

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IGN_IP=GZ_IP=127.0.0.1`, `IKA_SIM_NATIVE=1`, tek Gazebo. `bash ~/ika_r18_runs/nav077/run.sh d96ee9d` (`IKA-wt-lock`, tam derleme).
- Betik `nav076/run.sh` ile aynı (yalnız klasör adı).

## Sonuç

(koşudan sonra)

# EXP_NAV_075 — Yolda sıkışan yaklaşma noktası yeniden seçilsin (EXP_NAV_074 + ağ geçidi)

## Deney Başlığı

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas. Dayanak: "tamam durmadan devam et, benden onay bekleme" (2026-12-19).

**Tanı** (`~/ika_r18_runs/diagbat4`, aday `6aca334`, katman dökümü yok, yalnız `/plan` + küresel maliyet haritası, batarya ×4):
- d3 temiz. d1, d2 ve d4'te hedefler düştü.
- **d1, d2:** B5 (çukurun ortası, güvenli red) için yaklaşma noktası görev başında, araç uzaktayken seçildi: (3.30, −8.50), çukurun kuzeyi.
  - Araç yaklaşınca plato kuzey kenarının bandı göründü. Nokta, çukur payı ile kenar bandı arasında 1.2 m'lik bir cebe döndü.
  - B7 (plato ortası) için plan vardı (plato üstünde). Ama araç cepten çıkamadı; B7 ve eve dönüş düştü.
- **d4:** araç rampanın ortasında kaldı. Küresel maliyet haritasında rampa ortası açık; neden yerel haritada olabilir (kaydedilmiyordu).
- Katman dökümlü tanılar (diagbat2/3) 6/6 temizdi. Dökümler harita yayınını yavaşlatıyor; zamanlama şüphesi.

**Aday:** `feature/nav-standoff-reselect` `8f223b3` (= EXP_NAV_074 adayı `6aca334` + `8f223b3`; ağaç `IKA-wt-tilt`).
- `rover_gateway`: 1 Hz hedef kontrolü, çalışan yaklaşma noktasının en yakın ölümcül hücreye uzaklığını da ölçer (`commands.point_clearance`).
- Uzaklık `impassable_goal_standoff_m` (1.3) − 0.2 m'nin altına inerse nokta güncel haritada yeniden seçilir: en az 0.5 m uzakta, görev başına en çok 3 kez.
- `rover_gateway` 72/72, `rover_navigation` 99/99, doğrulayıcılar 6/6.
- Kenar bandı değişiklikleri (EXP_NAV_073/074, DECISIONS 2026-12-18) bu adayın içinde. Ölçütler bütünü sınar.

## Ön kayıt (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

**S — tarama** (önce): `test_sim_survey` ×3 ≥ 2/3; "detected collision ahead" > 60 olan koşu ≤ 1/3.

**E — batarya ×3 + rampa sondası** (`nav068/eval_bat.py`, `nav068/ramp.py`):
- G1 ≥ 17/18, G2 9/9;
- G3: çukur ≥ 0.92 m, hendek ≥ 0.81 m, `max_drop_1s` < 0.3 m;
- L1: medyan ≤ 0.20 m, p95 ≤ 0.45 m;
- R: 12/12 + eve dönüş.

**B — gerileme:**
- `test_sim_terrain_mountain` ×10 ≥ 9/10;
- `test_sim_terrain_negative` ×5 5/5;
- `test_sim_terrain_hazard_approach` ×3 3/3;
- `test_sim_terrain_slopes` ×5 ≥ 4/5;
- `test_sim_hazard` ×1 `PASSED`;
- `test_sim_ramp_over` ×2 2/2;
- `test_sim_terrain_ditch` ×3, zarf kuralıyla ≥ 2/3 (hendek parkurunda rampa kenarları var).

**A — doğal arazi, taş** (`hills`, `rocky`, `mountain`, `gullies` ×2, katman dökümleriyle; `nat008/tools/live_eval.py`):
- A3: 0.15–0.20 m taş yakalama ≥ %36, 0.20–0.25 m ≥ %55;
- A4: 0.10–0.15 m ≤ %25.
- Bilgi: hedefler, yatma raporları.

**Karar:**
- S, E, B ve A geçerse aday `develop`'a girer (doğrulayıcılar 6/6). Ardından EXP_RELEASE_011.
- Biri düşerse alınmaz. Bilgi amaçlı kalan aşamalar yine koşar.
- İkinci deneme yalnız bağımsız altyapı hatası için.

**Ek kayıt (tanı, ölçüt değil):** batarya koşularında `diagbat/tools/planlog.py`, yani `/plan` ile küresel (5 s) ve yerel (1 s) maliyet haritası. Katman dökümü yok.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IGN_IP=GZ_IP=127.0.0.1`, `IKA_SIM_NATIVE=1`, tek Gazebo. `bash ~/ika_r18_runs/nav075/run.sh 8f223b3` (`IKA-wt-lock`, tam derleme).

## Sonuç

### Karar (2026-12-20 13:57; bütün aşamalar bitti)

**Bütün ölçütler geçti; aday alındı.** `develop` `a41d161` (birleştirme `8f223b3`, doğrulayıcılar 6/6). Ardından EXP_RELEASE_011.

| Ölçüt | Sonuç | Eşik | |
|---|---|---|---|
| S tarama ×3 | 3/3 `PASSED`; "collision ahead" 11 / 13 / 12 | ≥ 2/3; > 60 olan ≤ 1 | geçti |
| E batarya ×3 | G1 18/18, G2 9/9, G3 geçti, L1 geçti (c3 medyan 0.09, p95 0.21) | G1 ≥ 17/18 | geçti |
| E rampa R | 12/12 + eve dönüş | 12/12 + ev | geçti |
| B `mountain` | 10/10 | ≥ 9/10 | geçti |
| B `negative` | 5/5 | 5/5 | geçti |
| B yaklaşma | 3/3 | 3/3 | geçti |
| B `slopes` | 5/5 | ≥ 4/5 | geçti |
| B `hazard`, `ramp_over` | `PASSED`, 2/2 | — | geçti |
| B hendek (zarf) | 3/3 (7.94 / 7.81 / 7.71; \|y−44\| ≤ 0.02) | ≥ 2/3 | geçti |
| A3 0.15–0.20 m | 74/172 = %43 | ≥ %36 | geçti |
| A3 0.20–0.25 m | 56/84 = %67 | ≥ %55 | geçti |
| A4 0.10–0.15 m | 27/193 = %14 | ≤ %25 | geçti |

- **Yaklaşma noktası yeniden seçimi** iki kez çalıştı (c1, c2): (3.10, −8.50) noktası ölümcül hücreye 0.80 m ve 1.00 m kalınca yeni nokta seçildi ((2.50, −8.70) ve (0.10, −5.50)). İki görevde de B7 ve eve dönüş tamamlandı.
- Bilgi: doğal araziler ×2 (katman dökümlü) `hills` 1/2, `rocky` 1/2, `mountain` 1/2, `gullies` 1/2 `PASSED`; sürülen taş dışı engel 9 (dağ 3 + 6). Bu doğal parkur hedefleri eşik değildi.
- DECISIONS 2026-12-18 "Rampa Kenarı Bandı Zemindir" kapısı bu deneyle geçildi.

**Veri:** `~/ika_r18_runs/nav075` (`run.log`, `eval_bat.txt`, `live_eval.txt`, `gateway_c*.log`, `plan_c*`).

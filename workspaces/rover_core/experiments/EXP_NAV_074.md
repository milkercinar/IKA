# EXP_NAV_074 — Rampa kenarı bandı zemin, rampanın eğimiyle (EXP_NAV_073 + eğim düzeltmesi)

## Deney Başlığı

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas. Dayanak: "bir ölçüt bile düşerse, düzelene kadar devam et" (2026-12-17 06:46). Karar kaydı: DECISIONS 2026-12-18 "Rampa Kenarı Bandı Zemindir".

**Geçmiş:**
- EXP_NAV_073 (`fcfb93a`): batarya 16/18 ile alınmadı.
  - Tarama 3/3 ve rampa sondası 12/12 + ev geçti.
  - c3'te araç rampa tepesine 1.1 m kala kaldı.
- **Tanı** (`~/ika_r18_runs/diagbat2`, aday kodla batarya ×3, katman dökümleri; yalnız tanı):
  - 18/18; ama d2'de B5 sırasında araç yine tepe yakınında durdu, sonra toparlandı.
  - Döküm: temizlenen kenar bandı, tepeye yakın yerde "engel" yerine **"çok dik"** (`too_steep`) olmuş. Hücrenin kendi eğimi yanındaki 1.5 m düşüşü de kapsıyor (32–74°); eşik 27°.

**Aday:** `feature/nav-ramp-edge-band-clear-2` `6aca334` (= `fcfb93a` + `6aca334`; ağaç `IKA-wt-tilt`).
- Temizlenen kenar bandı hücreleri, bir zemin penceresi içindeki gerçek zemin hücrelerinin en küçük eğimini alır. Çevrimdışı, tepede 0–10°.
- Geri kalan her şey EXP_NAV_073 ile aynı.
- `rover_navigation` 99/99, doğrulayıcılar 6/6.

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

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IGN_IP=GZ_IP=127.0.0.1`, `IKA_SIM_NATIVE=1`, tek Gazebo. `bash ~/ika_r18_runs/nav074/run.sh 6aca334` (`IKA-wt-lock`, tam derleme).

## Sonuç

**Koşu:** 2026-12-18 16:22:49 – 18:50:21, `nav074/run.sh 6aca334`. E düştüğü için B ve A 18:51'de elle durduruldu (yalnız bilgi vereceklerdi).

**Karar: aday alınmadı** (E batarya G1 15/18 < 17/18).

| Ölçüt | Sonuç | Eşik | |
|---|---|---|---|
| S `survey` ×3 | 3/3; "collision ahead" 17 / 16 / 17 | ≥ 2/3; > 60 ≤ 1 | geçti |
| E batarya ×3 | G1 **15/18**, G2 9/9, G3 geçti, L1 geçti | G1 ≥ 17/18 | **düştü** |
| E rampa R | 12/12 + eve dönüş | 12/12 + ev | geçti |

- **c1:** B1 (rampadan inip batı kayalığının dibi) düştü. Araç plato üstünde kuzeye gitti (dünya −24.01, 4.63, z 1.62), "No drivable route". Sonraki hedefler tamamlandı.
- **c2:** B5'te araç erişim rampasının ortasında kaldı (dünya −15.51, −3.83, z 0.65; harita x ≈ −8.5). RPP "collision ahead" 80; araç kapısı "turning sweep at (−9.4, −0.8)". B6, B7 ve eve dönüş oradan düştü.
  - `develop` dökümünde o hücre serbest. Rampanın alt yarısında yan düşüş 0.5 m'den az olduğu için bant temizliği orada çalışmaz; çevrimdışı 0.2 m eşik de rampada temizlenen hücre sayısını değiştirmiyor.
- **Değerlendirme:** batarya sonucu adaydan adaya 14/18 ile 18/18 arasında oynuyor; tek bir takılma 2–3 hedefi götürüyor. Kör aday denemek yerine aday kodla dökümlü tanı (`~/ika_r18_runs/diagbat3`, batarya ×3) 18:52'de başladı.

# EXP_NAV_073 — Dikey kenar yanındaki rampa yüzeyi zemindir (rampa kenarı bandı)

## Deney Başlığı

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas. Dayanak: "bir ölçüt bile düşerse, düzelene kadar devam et, düzelince de alabilirsin ben onay verdim sana" (2026-12-17 06:46). Karar kaydı: DECISIONS 2026-12-18 "Rampa Kenarı Bandı Zemindir".

**Sorun:**
- EXP_RELEASE_010 batarya G1 16/18 ve rampa sondası 11/12 ile düştü.
- c1'de araç B5'te plato erişim rampasının üst kısmında kaldı (dünya −18.96, −3.80, z 1.26). RPP "collision ahead" ve sabır aşımı tekrarlandı; araç kapısı "turn zeroed (… (−6.8…−5.8, −0.8))" dedi.
- Rampa yüzeyi iki kenardan ~0.6–1.0 m içeriye kadar "engel bandı": yerel zemin, rampanın yanındaki alçak zemine çekiliyor (eğimle sınırlı zemin + NAT_008 düzlemi). 3 m'lik rampada ~1.2 m kalıyor; dolgulu gövde 0.97 m.
- `diagbat` d2 aynı türdü. EXP_NAV_071 (`develop`) kapanmayı çözdü, bu türü çözmez.

**Aday:** `feature/nav-ramp-edge-band-clear` `fcfb93a` (`develop` `f3f0760` + `fcfb93a`; ağaç `IKA-wt-tilt`).
- `th.edge_band_cells` + `edge_band_clear: true`. Bir bant hücresi şu koşullar tutarsa geçilebilirlik haritasında zemin olur:
  - ayakta değil;
  - 0.8 m içinde bir jant var (komşusundan 0.5 m'den yüksek hücre), ama kendisi jant değil;
  - yanındaki ≥ 5° eğimli serbest zeminin 0.05 m + eğim payı içinde devamı;
  - kontrol 4 adımda serbest taraftan kenara ilerler.
- Jant, basamak, gölge, çukur payı ve ayakta duran hücreler ölümcül kalır. `/mapping/map` değişmez.
- `rover_navigation` 99/99, doğrulayıcılar 6/6.

**Çevrimdışı** (`diagbat/tools/band_clear.py`, `stone_cmp.py`; kural geliştirme yanlılığı var, kanıt değil):
- rampa en dar serbest genişlik d1 1.2 → 2.0, d2 1.4 → 2.0, d3 1.2 → 2.0 m;
- temizlenen hücre: batarya dünyasında döküm başına 160–220 (rampada ~100–120); nat021'de 30–80;
- nat021 taş yakalama: 0.15–0.20 m 88/236 → 88/236; 0.20–0.25 m 61/88 → 60/88; 0.10–0.15 m 32/258 → 32/258.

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

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IGN_IP=GZ_IP=127.0.0.1`, `IKA_SIM_NATIVE=1`, tek Gazebo. `bash ~/ika_r18_runs/nav073/run.sh fcfb93a` (`IKA-wt-lock`, tam derleme); EXP_RELEASE_010'un 6. aşaması bittikten sonra.

## Sonuç

**Koşu:** 2026-12-18 12:46:42 – 15:23:11, `nav073/run.sh fcfb93a`. E düştüğü için B ve A 15:24'te elle durduruldu (yalnız bilgi vereceklerdi); dağ 1/1 koşmuştu.

**Karar: aday alınmadı** (E batarya G1 16/18 < 17/18). DECISIONS 2026-12-18 kararı geçerli kalır, ama kod `develop`'a girmedi.

| Ölçüt | Sonuç | Eşik | |
|---|---|---|---|
| S `survey` ×3 | 3/3; "collision ahead" 23 / 16 / 15 | ≥ 2/3; > 60 ≤ 1 | geçti |
| E batarya ×3 | G1 **16/18**, G2 9/9, G3 geçti, L1 geçti | G1 ≥ 17/18 | **düştü** |
| E rampa R | **12/12 + eve dönüş** (EXP_RELEASE_010'da 11/12) | 12/12 + ev | geçti |
| B, A | koşulmadı | — | — |

**c3:** B5'te araç erişim rampasının tepesine 1.1 m kala kaldı (dünya −19.88, −3.77, z 1.42; harita x ≈ −4.1). B6, B7 ve eve dönüş aynı yerden düştü.
- Araç kapısı: "mapped hazard ahead at (−4.0 / −3.8 / −3.4, −0.8)", "turning sweep at (−5.2…−5.4, −1.2)"; RPP "collision ahead" 89.
- Eski (`develop`) dökümlerde bu hücreler aday kuralıyla çevrimdışı temizleniyor. Canlı haritada neden ölümcül kaldıkları bilinmiyor.
- **Sonraki adım:** aday kodla katman dökümlü tanı (`~/ika_r18_runs/diagbat2`, batarya ×3), 15:25'te başladı.

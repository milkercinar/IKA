# EXP_NAV_076 — Kenar bandı yalnız düz hücrelerde; tarama ölçülen yüksekliğinde yazılır

## Deney Başlığı

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas. Dayanak: "tamam yarın sabah 11e kadar durmadan çalış, benden onay ve haber bekleme" (2026-12-20); sürüm için 2026-12-17 onayı.

**Neden:** EXP_RELEASE_011 iki ölçütte düştü (`7919685`).

1. **`test_sim_mapping` 0/10:**
   - `/mapping/map`'te dolu olan 9–26 hücre geçilebilirlikte ölümcül değildi.
   - Kenar bandı temizliği (EXP_NAV_073) bir kenarın yakınındaki kaya ve kutu yüzlerini de açtı. Bu hücreler bir hücre içinde 0.3–0.5 m düşüyor ama 0.5 m'lik kenar ölçütüne girmiyor.
2. **`slopes` 8/10:** bilinen rampa dibi takılması. Tanı `diag076` (aday `50a8f3d`, katman dökümlü) koşu 5'te yakaladı:
   - 25° iniş rampasında 3×7 hücrelik bir "çok dik" şerit oluştu (tahmin 27–33°, gerçek 25°). Araç kuzeye dönerken bu şeritle sıkıştı; EscapeBackUp arkada ölümcül hücre gördü.
   - Şeridin nedeni harita yüksekliği. GLIM'in z tahmini inişte +0.09 / −0.06 m salındı. Çapa kaydı `z_offset`'i kazanç 0.3 ile yumuşak taşıdığı için her tarama artığının 0.7 katı kadar hatalı yazıldı (0.1 m yazma sınırının altında).
   - Hücre en alçak dönüşü tuttuğu için ~5 cm alçak yazılan yeni hücreler eski hücrelerin yanında yapay bir eğim oluşturdu.
   - Aynı tanıda `test_sim_mapping` ×3 `PASSED` ("ölümcül değil" satırı yok).

**Aday:** `feature/nav-anchor-aligned-write` `5c81a60` (= `develop` `3ecf4ac` + `50a8f3d` + `5c81a60`; ağaç `IKA-wt-tilt`).
- `50a8f3d`:
  - `terrain_hazards.edge_band_cells(..., max_step_m)`: bant hücresi yalnız her gözlenen komşusuyla en çok `edge_band_max_step_m` = 0.2 m (`max_step_m`) farklıysa temizlenir.
  - Temizlenen bant `/mapping/map`'te de zemin (tırmanılabilir eğim gibi); böylece her dolu hücre ölümcül kalır (DECISIONS 2026-12-18 eki).
  - Çevrimdışı: plato rampası en dar serbest genişlik ≥ 2.0 m kalıyor (diagbat3); nav075 doğal döküm sonlarında R6-ölümcül-değil hücreler rocky 28 → 1, mountain 30 → 4.
- `5c81a60`: `anchor_write_aligned: true`. Kayıtlı bir tarama `z_offset` − kendi artığı yüksekliğinde yazılır; `z_offset` yine `anchor_gain` ile ilerler. Yazma sınırı (0.1 m) ve sıçrama kabulü değişmez.
- `rover_navigation` 100/100.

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
- M, S, E, B ve A geçerse aday `develop`'a girer (doğrulayıcılar 6/6). Ardından EXP_RELEASE_012.
- Biri düşerse alınmaz; kalan aşamalar bilgi için koşar ya da zaman kazanmak için durdurulur (sonuçta yazılır).
- İkinci deneme yalnız bağımsız altyapı hatası için.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IGN_IP=GZ_IP=127.0.0.1`, `IKA_SIM_NATIVE=1`, tek Gazebo. `bash ~/ika_r18_runs/nav076/run.sh 5c81a60` (`IKA-wt-lock`, tam derleme).
- Betik `nav075/run.sh` ile aynı. Fark: önce M aşaması, `slopes` B'den M'ye taşındı (5 → 10 koşu).

## Sonuç

**Düştü (M).** Koşu 2026-12-20 19:04'te başladı, M 20:16'da bitti. Aday `develop`'a alınmadı.

- **M:**
  - `test_sim_mapping` 5/5 `PASSED`, "occupied cells not lethal" satırı 0. Haritalama gerilemesi (EXP_RELEASE_011) düzeldi.
  - `test_sim_terrain_slopes` **8/10** (ölçüt ≥ 9/10).
- **Eski takılma kayboldu:**
  - 25° iniş rampasında araç e hedefinde 6.7–8.1 m uzakta kalıyordu. Bu takılma v07, v08 ve v09'daki 4 düşüşün nedeniydi; bu koşuda 0/10 kez görüldü.
  - Bu koşuda e hedefinin bitiş uzaklıkları 3.65–4.93 m.
- **İki yeni düşüş, ikisi de 30° platformunun yanında:**
  - **Koşu 9:** e, hedeften 3.69 m uzakta bitti. Araç 30° ve 35° platformları arasındaki 3 m'lik koridorda koridora dik duruyordu, kuyruğu 30° duvarının dibindeydi.
    - Ayak hedefine dönüşü `rover_vehicle` dönüş süpürme kapısı kesti: "mapped obstacle in the turning sweep at (7.7, 14.8)".
    - RPP her denemede 0.4 s içinde "collision ahead" verdi. EscapeBackUp arkada ölümcül hücre gördü (duvar).
    - Altı deneme 29 s'de tükendi; ayak hedefinin durumu 6.
  - **Koşu 2:** e 4.93 m'de bitti (sınır 4.5). Araç güneyden doğu ucunu dolanıp koridora girmeye çalışırken köşede deneme hakları bitti; ön durma bölgesi açılıp kapanıyordu.
    - Daha önce doğu yanında bitişler hep ~3.9 m'deydi (v08 6 ve 8, v09 6).
- **Kalan aşamalar:** S başladı (20:17); zaman kazanmak için 20:26'da durduruldu, sonuç yazılmadı. E, B ve A koşmadı.
- **Sonraki:** EXP_NAV_077. Aynı adaya geri kaçış reddedilince ileri kaçış eklendi (koşu 9 türü).

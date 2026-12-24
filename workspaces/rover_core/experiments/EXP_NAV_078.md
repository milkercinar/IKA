# EXP_NAV_078 — Kaçış ilerleme olmadan tekrarlanmaz (EXP_NAV_077 adayının üstüne)

## Deney Başlığı

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas. Dayanak: "tamam yarın sabah 11e kadar durmadan çalış, benden onay ve haber bekleme" (2026-12-20); sürüm için 2026-12-17 onayı.

**Neden:** EXP_NAV_077 yalnız hendek zarfında düştü (0/3). M (`slopes` 10/10), S, E, rampa sondası ve diğer B testleri geçti.
- Hedef hendeğin ötesindeydi ve hiç yol bulunamadı. Bu yüzden her kurtarma turunda geri kaçış aracı 0.3 m daha geri çekti: 7.95 → 7.37 m.
- Eski sürümlerde bu geri kaçışları arkadaki sahte bir engel hücresi reddediyordu; yeni yükseklik yazımı o hücreyi kaldırdı.

**Aday:** `feature/nav-escape-no-repeat` `a94c740` (= EXP_NAV_077 adayı `d96ee9d` + `a94c740`; ağaç `IKA-wt-tilt`).
- EscapeBackUp ve EscapeDriveOnHeading, hareket ettiren son kaçışın bittiği pozu paylaşır.
- Yeni bir kaçış reddedilir, eğer araç hâlâ o pozdaysa: 120 s içinde, 0.10 m'den az yer değiştirmiş ve 15°'den az dönmüş.
- Hendekte araç bir kez geri gider ve orada kalır. Koridorda ileri kaçıştan sonra araç döner; bu ilerleme sayılır.
- Karar: DECISIONS 2026-12-20 "İleri Kaçış" eki.
- Testler: `test_escape_check` 9/9 (yeni: ilerlemesiz tekrar, yaw sarması, pencere); `rover_navigation` pytest 100/100; doğrulayıcılar 6/6.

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

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IGN_IP=GZ_IP=127.0.0.1`, `IKA_SIM_NATIVE=1`, tek Gazebo. `bash ~/ika_r18_runs/nav078/run.sh a94c740` (`IKA-wt-lock`, tam derleme).
- Betik `nav077/run.sh` ile aynı (yalnız klasör adı).

## Sonuç

**Düştü — M (`slopes` 8/10).** Zincir S'nin ilk koşusunda (03:03) durduruldu; aday alınmadı.

- **M:** `test_sim_mapping` 5/5, "occupied cells not lethal" 0 (01:51–01:55). `test_sim_terrain_slopes` 8/10 (01:56–03:03): koşu 2 ve 3 `FAILED`, e) hedefe uzaklık 4.98 m ve 7.75 m (≤ 4.5 m gerekli). Diğer sekiz koşu 3.70–3.97 m.
- **Koşu 2, bu adayın kuralı:**
  - 30° şeridinin kuzeydoğu köşesinde planlayıcı yol bulamadı. Bir geri kaçış 0.3 m gitti.
  - 7 s sonraki turda iki kaçış da "no progress since the last escape" ile `FAILED` döndü.
  - Başarısız kurtarma dalı RecoveryNode'u bitirdi: hedef 73 s'de düştü, kalan kurtarma turları hiç koşmadı.
- **Koşu 3, eski tür:**
  - 25° iniş rampasında (harita 11.74, 4.46) araç gövdenin 2–3 cm yanındaki tek ölümcül hücreye (11.175, 4.675) takıldı. Geri ve ileri kaçış dokuz kez üst üste reddedildi, dönüşü araç kapısı kesti.
  - Aynı uç noktası (~7.7–8.1 m) v08 s1/10, v09 s1/2–3 ve diag076 s_5'te de var.
  - Sınama programı: eğik yan kenarın pikselleri milimetrelik harekette bir hücre kayıyor. Yan banttaki hücrelerin ~%6'sı iki yönü birden kapatıyor, oysa düz bir kaçış o hücreye hiç girmez.
- Düzeltme: EXP_NAV_079.

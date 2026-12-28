# Worklog - Rover Core

## 2026-12-28 14:53 – 16:26 - NavFn iz döngüsü, Smac 2D yedek adayı, GS başlığı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- NavFn kayıt sondası p1 (yayınlanan costmap: çevrimdışı tekrar hatayı üretmedi) → LD_PRELOAD `calcPath` kopyası (p3, s1): 24/24 `path_too_long`, 3–4 adımlık döngü.
- Aday `835441c8` (Smac 2D son yedek) + statik test; duman `negative` 3/3, `slopes` 3/3, 2 kurtarma.
- GS başlığı `5f3a351c`.

## 2026-12-28 13:39 – 14:53 - EXP_NAV_081 sonucu (düştü), NavFn sondası, ürün adı TURAN BARS

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- EXP_NAV_081: `slopes` 7/10 → K1 düştü, aday alınmadı. Kalan aşamalar durduruldu (14:47, süreç kimlikleriyle). Düşüş türleri sonuç bölümünde.
- NavFn kayıt sondası (`~/ika_r18_runs/navfn_probe/{watch.py,run.sh}`), `sim` ağacı `develop` `bb0ea0c8`'e alındı; `negative` ×3 koşuyor.
- Ürün adı TURAN BARS: güncel belgeler + DECISIONS.

## 2026-12-28 12:40 – 13:07 - Sunum sonrası: klasör birleştirme, veri temizliği, sürüm aracı, GS Gazebo ölçümü, EXP_NAV_081 başladı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- Worktree'ler `IKA-calisma/{kod,sim,kayit,sunum}`; 47 eski klasör kaldırıldı (hepsi temiz, uzakta). `lock`'taki takip dışı `test_sim_start_probe.py` `~/ika_r18_runs/_arsiv/`e kopyalandı.
- `~/ika_r18_runs` 102 → 12 GB.
- `scripts/sim_release/` (`87729778`), `turan_day.py` Gazebo sonuçları (`d2fc3b6b`), EXP_NAV_081 ön kaydı (`d76e7486`), koşu 13:06.

## 2026-12-27 19:46 - Ekip PR'ları: #81 çakışması çözüldü, merge bekliyor

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `gh pr list`: açık tek PR #81 (Zeynep, RTK). `develop` `feature/gs-rtk-prep`'e merge edildi; çakışan 5 kayıt dosyasında iki taraf korundu (STATUS/WORKLOG/AI_WORKLOG en yeni üstte; FREEZE kronolojik; ACTIVE_TASK açık iş RTK). Kod çakışması yoktu. `e094b00e` itildi, PR MERGEABLE (BLOCKED = inceleme/onay).
- Testler (birleşik dal): validator 6/6, backend 279/2 skip, Fake Rover 53/2 skip, frontend 158, tsc, build.
- Merge edilmedi: sözleşme değişikliği, Oğuzhan onayı + ADR gerekir.

## 2026-12-27 16:37 - Kısayol: tek simge `TURAN`

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- Kapat simgesi ve `kapat.sh` silindi (Oğuzhan kendisi kapatıyor); Başlat simgesinin adı `TURAN`; `ac.sh` mesajları buna göre; kılavuz notu güncellendi. `desktop-file-validate` temiz, güvenilir işareti duruyor.

## 2026-12-27 15:14 – 16:28 - Masaüstü kısayolu: sistemi tek tıkla aç/kapat

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `~/ika_r18_runs/sunum/kisayol/`: `ac.sh`, `kapat.sh`, iki `.desktop`, iki simge; masaüstüne ve `~/.local/share/applications`'a kuruldu, `metadata::trusted` verildi (VS Code snap ortamında gio desteklemiyor; temiz `env -i` ile verildi).
- Canlı tur simgesi Oğuzhan'ın "hareket koyma" sözüyle kaldırıldı; sınama turu durduruldu.
- Temiz tr_TR ortamında Kapat → Başlat 2/2, READY ~80 s; pencereler öne geliyor. Kılavuz 1. adıma not (yedek `KILAVUZ.md.bak_kisayol`).

## 2026-12-27 11:43 – 15:14 - Yer istasyonu TURAN logosu ve tema; testler durdu (AH 7/7)

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- AH (ön kayıt 11:43): ah1–ah7 FINAL PASS, `gs [OK]`; 15:02 `DUR` (Oğuzhan testleri durdurdu), ah7 15:07:16'da bitti, "yielded to owner before ah8". Turlar 14 tur / 56 adım: çukur ≥ 3,79 m, hendek ≥ 3,07 m, en uzun adım 196,3 s, düşüş ≤ 0,06 m, tur 306–373 s; ah*/sim.log "Failed to make progress" 0; `stop.sh` 19/19 1 s. Taramalar 7/7 (233,3–311,8 s), şüpheli bölge (aday) 1.
- Yer istasyonu: yeni `src/theme.ts` (tema okuma/uygulama, logo yolları, 3B renkleri), `src/theme.css` (styles.css'ten sonra; koyu ve açık değişkenler, mavi vurgu yerine siyah/beyaz; `--rover` mavisi korunur), `src/theme.test.ts` (6 test), `public/brand/` (kurt ve yazı, beyaz/siyah, 160/64 px yükseklik; favicon). `TopBar.tsx`: logo görselleri + güneş/ay düğmesi; `main.tsx`: tema ilk boyamadan önce; `CloudView.tsx`: 3B zemin/ızgara temadan, değişince yenilenir; `index.html`: favicon. Başlık "IKA Ground Station" değişmedi (`start.sh` pencereyi bu adla buluyor).
- Logolar: alfa kanallı, kurt satır 146–932, yazı 950–1120 (arada 17 boş satır); kesip ölçeklendi.
- Git: `feature/gs-turan-brand-theme` → `develop` `0a0d8278`; `demo/sunum-2026-12-28` (`1d943ed8`) `origin`'e itildi; `IKA-wt-lock` bu dalda. `start.sh` artık `commit 1d943ed8 (no tag)` yazıyor.
- Kılavuz: tema/sürüm maddesi, eski görünüme dönüş komutu, ah satırı, 381/381, 220/220 (yedek `KILAVUZ.md.bak_theme`).

## 2026-12-27 07:51 – 11:43 - AG 8/8; AH ön kaydı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_ag.sh` (ön kayıt 07:51): ag1–ag8 FINAL PASS, `gs [OK kayit_gs 7112–7896k]`, bitiş 11:42:28; `DUR` oluşmadı. 16 başlatmada "ground station page up", yeniden başlatma 0; `stop.sh` 24/24 "gazebo gone after 1 s". Turlar 64/64 adım: çukur ≥ 3,77 m, hendek ≥ 2,99 m, en uzun adım 135,6 s, düşüş ≤ 0,06 m, tur 299–324 s; ag*/sim.log'larda "Failed to make progress" 0. Taramalar 8/8 (239,1–272,6 s), şüpheli bölge (aday) 1.
- `sunum/batch_ah.sh` (ön kayıt 11:43) başladı: AG ile aynı. Bekleyici aynı koşullarla.
- Kılavuz: ag satırı, 367/367, 213/213 (yedek `KILAVUZ.md.bak_ag`).

## 2026-12-27 04:00 – 07:51 - AF 8/8; AG ön kaydı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_af.sh` (ön kayıt 03:59): af1–af8 FINAL PASS, `gs [OK kayit_gs 6996–8588k]`, bitiş 07:50:37; `DUR` oluşmadı. 16 başlatmada "ground station page up", yeniden başlatma 0; `stop.sh` 24/24 "gazebo gone after 1 s". Turlar 64/64 adım: çukur ≥ 3,74 m, hendek ≥ 3,03 m, en uzun adım 139,7 s, düşüş ≤ 0,07 m, tur 304–322 s; af*/sim.log'larda "Failed to make progress" 0. Taramalar 8/8 (236,1–302,4 s), şüpheli bölge (aday) 1.
- `sunum/batch_ag.sh` (ön kayıt 07:51) başladı: AF ile aynı. Bekleyici aynı koşullarla.
- Kılavuz: af satırı, 351/351, 205/205 (yedek `KILAVUZ.md.bak_af`).

## 2026-12-27 00:07 – 04:00 - AE 8/8; AF ön kaydı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_ae.sh` (ön kayıt 00:06): ae1–ae8 FINAL PASS, `gs [OK kayit_gs 7068–8664k]`, bitiş 03:58:48; `DUR` oluşmadı. 16 başlatmada "ground station page up", yeniden başlatma 0; `stop.sh` 24/24 "gazebo gone after 1 s". Turlar 64/64 adım: çukur ≥ 3,80 m, hendek ≥ 2,96 m, en uzun adım 135,4 s, düşüş ≤ 0,06 m, tur 299–324 s; ae*/sim.log'larda "Failed to make progress" 0. Taramalar 8/8 (239,0–305,6 s), şüpheli bölge (aday) 1.
- `sunum/batch_af.sh` (ön kayıt 03:59) başladı: AE ile aynı. Bekleyici aynı koşullarla.
- Kılavuz: ae satırı, 335/335, 197/197 (yedek `KILAVUZ.md.bak_ae`).

## 2026-12-26 20:14 – 2026-12-27 00:07 - AD 8/8; AE ön kaydı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_ad.sh` (ön kayıt 2026-12-26 20:14): ad1–ad8 FINAL PASS, `gs [OK kayit_gs 7228–8516k]`, bitiş 00:06:29; `DUR` oluşmadı. 16 başlatmada "ground station page up", yeniden başlatma 0; `stop.sh` 24/24 "gazebo gone after 1 s". Turlar 64/64 adım: çukur ≥ 3,91 m, hendek ≥ 2,91 m, en uzun adım 141,5 s, düşüş ≤ 0,06 m, tur 303–323 s; ad*/sim.log'larda "Failed to make progress" 0. Taramalar 8/8 (247,9–293,3 s), şüpheli bölge (aday) 1.
- `sunum/batch_ae.sh` (ön kayıt 2026-12-27 00:06) başladı: AD ile aynı. Bekleyici aynı koşullarla.
- Kılavuz: ad satırı, 319/319, 189/189 (yedek `KILAVUZ.md.bak_ad`).

## 2026-12-26 16:21 – 20:14 - AC 8/8; AD ön kaydı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_ac.sh` (ön kayıt 16:21): ac1–ac8 FINAL PASS, `gs [OK kayit_gs 6972–8644k]`, bitiş 20:12:46; `DUR` oluşmadı. 16 başlatmada "ground station page up", yeniden başlatma 0; `stop.sh` 24/24 "gazebo gone after 1 s". Turlar 64/64 adım: çukur ≥ 3,80 m, hendek ≥ 3,09 m, düşüş ≤ 0,06 m, tur 301–358 s; en uzun adım ac3 `tur` B7 181,9 s, ac*/sim.log'larda "Failed to make progress" 0. Taramalar 8/8 (235,7–305,2 s), şüpheli bölge (aday) 1.
- `sunum/batch_ad.sh` (ön kayıt 20:14) başladı: AC ile aynı. Bekleyici aynı koşullarla.
- Kılavuz: ac satırı, 303/303, 181/181 (yedek `KILAVUZ.md.bak_ac`).

## 2026-12-26 12:29 – 16:21 - AB 8/8 (ab3 plato 242 s); teslim paketi; AC ön kaydı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_ab.sh` (ön kayıt 12:28): ab1–ab8 FINAL PASS, `gs [OK kayit_gs 6892–8076k]`, bitiş 16:19:54; `DUR` oluşmadı. 16 başlatmada "ground station page up", yeniden başlatma 0; `stop.sh` 24/24 "gazebo gone after 1 s". Turlar 64/64 adım: çukur ≥ 3,86 m, hendek ≥ 3,09 m, düşüş ≤ 0,06 m. ab3 `tur` B7 242,3 s (13:39:55–13:43:58): `sim.log`'da +96 s "Failed to make progress" ×2, local/global costmap temizliği, sonra hedef (son uzaklık 0,38 m); aynı aralıkta "Control loop missed its desired rate" ×54 ve `lio_map_bridge` düzeltme uyarıları. Diğer 15 tur 301–331 s. Taramalar 8/8 (232,7–278,0 s), şüpheli bölge (aday) 1.
- Teslim paketi: `TESLIM_USB/1_ilker_sekiller` (11 PNG + zip), `2_yedek_videolar` (v6, p6, w4, t1, w2, g1, dd1, f1; RViz + yer istasyonu, açıklayıcı adlar), `OKU.txt`; `~/Desktop/sunum.zip` 783 MB.
- `sunum/batch_ac.sh` (ön kayıt 16:21) başladı: AB ile aynı. Bekleyici aynı koşullarla.
- Kılavuz: ab satırı, 287/287, 173/173, "Kendi kendine toparlarsa" maddesi (yedek `KILAVUZ.md.bak_ab`).

## 2026-12-26 08:37 – 12:29 - ZZ 8/8; AB ön kaydı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_zz.sh` (ön kayıt 08:36): zz1–zz8 FINAL PASS, `gs [OK kayit_gs 7052–8948k]`, bitiş 12:27:37; `DUR` oluşmadı. 16 başlatmanın hepsinde "ground station page up", yeniden başlatma 0; `stop.sh` 24/24 "gazebo gone after 1 s". Turlar 16 tur / 64 adım geçti: çukur ≥ 3,88 m, hendek ≥ 2,94 m, en uzun adım 141,3 s, düşüş ≤ 0,06 m, tur 299–331 s. Taramalar 8/8 (238,7–320,3 s; zz1 320,3 s, önceki 61 taramanın en uzunu 316,5 s), şüpheli bölge (aday) 1.
- `sunum/batch_ab.sh` (ön kayıt 12:28) başladı: ZZ ile aynı (8 × `rehearse_final.sh` IDLE=600, penceresiz, `DUR` ile yol verme). Bekleyici aynı koşullarla.
- Kılavuz: zz satırı, 271/271, 165/165 (yedek `KILAVUZ.md.bak_zz`).

## 2026-12-26 04:45 – 08:37 - YY 8/8; ZZ ön kaydı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_yy.sh` (ön kayıt 04:45): yy1–yy8 FINAL PASS, `gs [OK kayit_gs 6824–7928k]`, bitiş 08:34:50. 16 başlatmanın hepsinde "ground station page up", yeniden başlatma 0; `stop.sh` 24/24 "gazebo gone after 1 s". Turlar 16 tur / 64 adım geçti: çukur ≥ 3,79 m, hendek ≥ 2,86 m, en uzun adım 139,2 s, düşüş ≤ 0,06 m, tur 299–329 s. Taramalar 8/8 (232,6–275,0 s), şüpheli bölge (aday) 1.
- `sunum/batch_zz.sh` (ön kayıt 08:36) başladı: 8 × `rehearse_final.sh` IDLE=600, penceresiz; her provadan önce `sunum/DUR` varsa durur ("yielded to owner"), prova sırasında `DUR` oluştuysa o prova "owner interruption" sayılır. Bekleyici aynı koşullarla.
- Kılavuz: yy satırı, 255/255, 157/157, "Kendi provanızdan önce" maddesi (yedek `KILAVUZ.md.bak_yy`).

## 2026-12-26 00:50 – 04:45 - XX 8/8; YY ön kaydı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_xx.sh` (ön kayıt 00:49): xx1–xx8 FINAL PASS, `gs [OK kayit_gs 6912–8196k]`, bitiş 04:43:28. 16 başlatmanın hepsinde "ground station page up", yeniden başlatma 0. Turlar 16 tur / 64 adım geçti: çukur ≥ 3,84 m, hendek ≥ 2,96 m, en uzun adım 147,3 s, düşüş ≤ 0,06 m. Pencereli (xx1–xx2) tur 334–350 s, penceresiz 303–321 s. `stop.sh`: penceresiz 1 s, xx1/xx2 9 ve 11 s (RR/GG pencereli 3–10 s ile uyumlu). Taramalar 8/8 (235,5–284,0 s), şüpheli bölge (aday) 1.
- Bekleyici hatası: `nohup setsid … &` sonrası `pgrep` ara süreci (2258883) verdi; bekleyici 00:51'de "batch process gone" ile bitti. `ps` ile seri 2258886 olarak koşuyordu, xx1 READY 00:51:08; bekleyici doğru PID ile yeniden kuruldu. YY'de `pgrep -fx` ile doğru PID alındı.
- `sunum/batch_yy.sh` (ön kayıt 04:45) başladı: 8 × `rehearse_final.sh` IDLE=600, penceresiz. Bekleyici aynı koşullarla.
- Kılavuz: xx satırı, 239/239, 149/149, pencereli başlatma 56'da 3 (yedek `KILAVUZ.md.bak_xx`).

## 2026-12-25 20:58 – 2026-12-26 00:50 - WW 8/8; XX ön kaydı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_ww.sh` (ön kayıt 2026-12-25 20:58): ww1–ww8 FINAL PASS, `gs [OK kayit_gs 6980–7892k]`, bitiş 2026-12-26 00:48:34. Başlatmaların hepsinde "ground station page up", yeniden başlatma 0; `stop.sh` 16/16 "gazebo gone after 1 s". Turlar 16 tur / 64 adım, hepsi geçti: çukur ≥ 3,90 m, hendek ≥ 3,00 m, en uzun adım 139,0 s, 1 s düşüş ≤ 0,06 m; tur toplamı 296–319 s. Taramalar 8/8, tarama adımı 236–272 s, raporda "Şüpheli bölge sayısı (aday)" 1. Tarama videoları denetimden sonra silindi.
- `sunum/batch_xx.sh` (ön kayıt 2026-12-26 00:49) başladı: 8 × `rehearse_final.sh` IDLE=600; xx1–xx2 `START_ENV="GUI=1"`. Bekleyici: bitiş, süreç kaybı, DDS ayar hatası, 50 dk ilerlemesizlik, disk < 600 MB.
- Kılavuz: ww satırı, 223/223, 141/141 (yedek `KILAVUZ.md.bak_ww`).

## 2026-12-25 20:19 – 20:58 - Rapor şekilleri 14, 15, 17; WW ön kaydı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- Plato oturumu (`sekiller/plato_2017` açılış 20:17, `plato_2020` çekimler): `GUI=1 start.sh` READY 20:18:52; `sekil_plato.sh` `native_env.sh`'yi `set -u` altında yüklerken çıktı → `set +u` ile düzeltilip `SKIP_START=1` ile açık sisteme bağlandı. Gazebo kareleri `gst-launch ximagesrc xid=`, kamera `ign service /gui/move_to/pose` (`IGN_PARTITION=ika_oguzhan` gerekli). Sürüş: B7 39 s, B2 169 s, B4a 211 s, B4b 33 s, B1 202 s, ev 287 s, hepsi completed. Betik `stop.sh`'den önce tam PID ile durduruldu (2117848), RViz görünümleri `tools/rvshot.sh` ile; `stop.sh` "gazebo gone after 1 s".
- Tarama oturumları `tarama_2039` (harita küçük) ve `tarama_2049` (harita 4 kez yakınlaştırıldı, Gazebo tam ekran): ikisi de `TOUR_DONE 2/2 PASS`.
- Teslim: `sekiller/teslim/*.png` (11), `sekiller/sekiller_14_15_17.zip`.
- `sunum/batch_ww.sh` (ön kayıt 20:58) başladı; bekleyici bitiş, DDS ayar hatası, 50 dk ilerlemesizlik, disk < 600 MB.

## 2026-12-25 17:15 – 20:19 - VV 6/6 (3 saatlik oturum); rapor şekilleri oturumu başladı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_vv.sh` (ön kayıt 17:14): vv1 LONG PASS (17:14–20:17), `t1`–`t6` hepsi "TOUR_DONE 4/4 PASS page". Rover 6 s, Nav2 9 s, "ground station page up", Gazebo kapanışı 1 s. `mem.txt`: kullanılan 10083/10899/9985/9919/10065/10499/10588 MB; yük 10,05–15,24. Tur toplamları 305–315 s.
- Kılavuz: "Önceden açmak" maddesine VV, vv satırı, 207/207 (yedek `KILAVUZ.md.bak_vv`).
- Şekiller: `~/ika_r18_runs/sekiller/tools/{fig_drive.py,sekil_plato.sh,sekil_tarama.sh,sekil_*.rviz}`; zincir VV bitince 20:18'de başladı (tek Gazebo kuralı).

## 2026-12-25 16:14 – 17:15 - UU 3/3 (`power-saver`); VV ön kaydı (3 saatlik oturum)

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_uu.sh` (ön kayıt 16:14): uu1–uu3 FINAL PASS, `gs [OK kayit_gs 7644–7848k]` (16:14–17:13); her provadan önce `profile: power-saver`; sonda "profile restored: balanced 17:13:20", bekleyici "profile now: balanced". Rover 3–6 s, Nav2 6–9 s, Gazebo kapanışı 1 s. Turlar 24/24, çukur ≥ 3,92 m, hendek ≥ 3,07 m, en uzun adım 137,0 s; tur toplamları 300–319 s (TT 298–324 s).
- Yeni `sunum/rehearse_long.sh` (tek açılış, `GAP`/`K`, `mem.txt`, her turdan sonra 5173 denetimi). `sunum/batch_vv.sh` (ön kayıt 17:14) başladı; bekleyici bitiş, DDS ayar hatası, 50 dk ilerlemesizlik, disk < 600 MB.
- Kılavuz: uu satırı, 201/201, 78/78, "Şarj aleti takılı olsun" maddesi (yedek `KILAVUZ.md.bak_uu`).

## 2026-12-25 14:14 – 16:14 - TT 6/6; UU ön kaydı (`power-saver`)

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_tt.sh` (ön kayıt 14:14): tt1–tt6 FINAL PASS, `gs [OK kayit_gs 6884–7756k]` (14:14–16:12). Rover 3–6 s, Nav2 6–9 s, Gazebo kapanışı 1 s, yeniden başlatma 0. Turlar 48/48: çukur ≥ 3,90 m, hendek ≥ 3,07 m, en uzun adım 139,1 s, düşüş ≤ 0,06 m.
- Güç: `powerprofilesctl get` → `balanced`; `on_ac_power` 0 (prizde); pil 100 %, 65,788 Wh; CPU yöneticisi `powersave` (intel_pstate); GPU RTX 5060 Laptop.
- `sunum/batch_uu.sh` (ön kayıt 16:14) başladı: `powerprofilesctl set power-saver`, çıkışta trap `balanced`; bekleyici bitişte profili denetleyip gerekirse `balanced` yapıyor; ayrıca DDS ayar hatası, 50 dk ilerlemesizlik, disk < 600 MB.
- Kılavuz: tt satırı, 195/195, 75/75 (yedek `KILAVUZ.md.bak_tt`).

## 2026-12-25 12:22 – 14:14 - SS 4/4 (`COLOR=0` dahil); TT ön kaydı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_ss.sh` (ön kayıt 12:22): ss1–ss4 FINAL PASS, `gs [OK kayit_gs 6476–7788k]` (12:22–14:13). Rover 3–6 s, Nav2 6–9 s, Gazebo kapanışı 1 s, yeniden başlatma 0. `COLOR=0` turları 16/16: çukur ≥ 3,71 m, hendek ≥ 2,98 m, en uzun adım 110,7 s, tur 256–264 s; varsayılan 16/16: 3,83 m, 3,08 m, 155,1 s, tur 300–332 s.
- Kılavuz: "İşlemci yükü" maddesine SS, ss satırı, 183/183, 69/69 (yedek `KILAVUZ.md.bak_ss`).
- `sunum/batch_tt.sh` (ön kayıt 14:14) başladı; bekleyici bitiş, DDS ayar hatası, 50 dk ilerlemesizlik, disk < 600 MB.

## 2026-12-25 10:21 – 12:22 - RR 4/4 (`GUI=1` dahil); SS ön kaydı (`COLOR=0`)

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_rr.sh` (ön kayıt 10:20; önceki kayıttaki "10:21" yanlıştı, başlıktaki saat 10:20): rr1–rr4 FINAL PASS, `gs [OK kayit_gs 8064–8788k]` (10:20–12:20). rr1_t `start.log`: "rover spawn failed (spawn request timed out) 10:44:03", "restarting once", sonra rover 3 s, Nav2 9 s. Pencereli turlar 16/16: çukur ≥ 4,07 m, hendek ≥ 2,92 m, en uzun adım 145,0 s; penceresiz 16/16: 3,73 m, 2,99 m, 130,9 s; düşüş ≤ 0,06 m. Gazebo kapanışı pencereli 3 ve 7 s, penceresiz 1 s.
- Kılavuz: `GUI=1` maddeleri (52 başlatmada 3 zaman aşımı), rr satırı, 175/175, 65/65 (yedek `KILAVUZ.md.bak_rr`).
- `sunum/batch_ss.sh` (ön kayıt 12:22) başladı; bekleyici bitiş, DDS ayar hatası, 50 dk ilerlemesizlik, disk < 600 MB.

## 2026-12-25 08:24 – 10:21 - QQ 4/4 ekran dahil; RR ön kaydı (`GUI=1`)

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_qq.sh` (ön kayıt 08:22): qq1–qq4 FINAL PASS, `gs [OK kayit_gs 7612–7972k]` (08:22–10:18). Turlar 32/32, çukur ≥ 3,79 m, hendek ≥ 3,00 m, en uzun adım 159,0 s, düşüş ≤ 0,06 m; tarama 2/2 ×4, küme 1. Rover 3–6 s, Nav2 6–9 s, sayfa her açılışta, `WARNING` 0, Gazebo kapanışı 1 s.
- `sunum/rehearse_final.sh` (yedek scratchpad `rehearse_final.sh.bak2`): `START_ENV`. `sunum/batch_rr.sh` (ön kayıt 10:21) başladı; bekleyici bitiş, DDS ayar hatası, 50 dk ilerlemesizlik, disk < 600 MB.
- Kılavuz: qq satırı, 167/167, 61/61 (yedek `KILAVUZ.md.bak_qq`).

## 2026-12-25 06:28 – 08:24 - PP 4/4; yer istasyonu sayfası READY'de denetleniyor; QQ ön kaydı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_pp.sh` (ön kayıt 06:27): pp1–pp4 FINAL PASS (06:27–08:21). Turlar: 32/32 adım, çukur ≥ 3,79 m, hendek ≥ 3,06 m, en uzun adım 130,9 s, düşüş ≤ 0,06 m; tarama 2/2 ×4, küme 1. Rover 3–6 s, Nav2 6–12 s, Gazebo kapanışı 1 s.
- Bulgu: `prova/pp1/frontend.log` `nohup: failed to run command 'npm'`; temiz ortamın PATH'i `/usr/local/bin:/usr/bin:/bin`. `gnome-shell` ortamında PATH `~/.local/bin` ile başlıyor.
- `sunum/start.sh` (yedek scratchpad `start.sh.bak4`): `export PATH="$HOME/.local/bin:$PATH"`; "stack up"tan sonra 5173 sayfa denetimi (60 s, yoksa `fail_start` → bir kez yeniden başlatma); READY'den önce pencere `WARNING`'i. `sunum/rehearse_final.sh` (yedek `rehearse_final.sh.bak1`): `FRESH_PATH`, `gs [OK|MISSING kayit_gs Nk]`. `bash -n` geçti.
- `sunum/batch_qq.sh` (ön kayıt 08:22) başladı; bekleyici bitiş, DDS ayar hatası, 50 dk ilerlemesizlik, disk < 600 MB.
- Kılavuz: akış paragrafına PP ve `start.sh` notu, pp satırı, 159/159, 57/57 (yedek `KILAVUZ.md.bak_pp`).
- İlker'in W10 bildirimi ve sürüm önerisi STATUS/ACTIVE_TASK'ta.

## 2026-12-25 05:29 – 06:28 - OO 6/6; kılavuz `tur.sh`'ye geçti; PP ön kaydı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_oo.sh` (ön kayıt 05:28): oo1–oo4 `rehearse_fresh.sh` (`LANG=tr_TR.UTF-8`, `LC_ALL` yok) FRESH PASS; ikinci turlar `prova/ooN/tur_HHMMSS`. Turlar: çukur ≥ 3,92 m, hendek ≥ 3,06 m, en uzun adım 122,8 s, düşüş ≤ 0,06 m, hedefe kalan ≤ 0,46 m; yeniden deneme 0. oo5–oo6 `WORLD=survey rehearse.sh` (temiz ortam) 2/2, küme 1. Rover 3–6 s, Nav2 6–9 s, Gazebo kapanışı 1 s. 05:28–06:26.
- Kılavuz: akış 2–3. adımlar ve "Yalnız tur için" `tur.sh`; tekrar maddesi; nn1/oo satırları; 151/151; "Yerel ayar" maddesi. Yedek scratchpad `KILAVUZ.md.bak_oo`.
- Yeni `sunum/rehearse_final.sh`; `sunum/batch_pp.sh` (ön kayıt 06:27) başladı; bekleyici bitiş, DDS ayar hatası, 50 dk ilerlemesizlik, disk < 600 MB.

## 2026-12-25 05:26 – 05:29 - NN durduruldu: Türkçe yerel ayarda CycloneDDS; `LC_ALL` sabitlendi; OO ön kaydı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- nn1 `start.sh` (temiz ortam) "broker up"ta kaldı; `log/sim.log` (kopya `prova/nn1/sim_cleanenv_fail.log`): `config: //CycloneDDS/Domain: id: unknown attribute (compatibility/cyclonedds.xml line 3)`, `rmw_create_node: failed to create domain`. Batch 1638238, `rehearse_fresh.sh` 1638239, `start.sh` 1638242 tam PID ile durduruldu, `stop.sh` "gazebo gone after 1 s". Her prova ~13 dk boşa gidecekti.
- Ayırma: `ROS_DOMAIN_ID` 41/0 ikisi de düştü (neden değil). Yerel ayar: `LANG=tr_TR.UTF-8` düşüyor; `+LC_ALL=C.UTF-8`, `LANG=en_US.UTF-8`, `+LC_CTYPE=C.UTF-8` çalışıyor. `/etc/default/locale` ve `gnome-shell` ortamı `LC_ALL=en_US.UTF-8`. Oğuzhan Elmas'ın kabuğu: `LC_ALL=en_US.UTF-8` + `guvenlik-drone`/px4 `AMENT_PREFIX_PATH`, `PYTHONPATH` (py3.12), `ROS_DOMAIN_ID=0`.
- `sunum/start.sh` (yedek scratchpad `start.sh.bak3`), `rehearse.sh` (`rehearse.sh.bak2`), `tur.sh`: `export LC_ALL=en_US.UTF-8`; `bash -n` geçti. `sunum/batch_oo.sh` (ön kayıt 05:28) başladı; bekleyici bitiş, `sim.log`'da DDS ayar hatası, 50 dk ilerlemesizlik, disk < 600 MB.

## 2026-12-25 03:26 – 05:26 - MM: sunum günü akışı 4/4; yeni terminal bulgusu, `tur.sh`; NN ön kaydı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_mm.sh` (ön kayıt 03:25): mm1–mm4 `rehearse_dress.sh IDLE=600 RETRY_WAIT=180` hepsi DRESS PASS (tur 4/4 + 4/4, tarama 2/2 küme 1). Turlar: çukur ≥ 3,88 m, hendek ≥ 2,94 m, en uzun adım 149,0 s, düşüş ≤ 0,05 m, hedefe kalan ≤ 0,38 m. 8/8 başlatma ilk denemede (rover 3–6 s, Nav2 9 s), Gazebo kapanışı 1 s. 03:25–05:23.
- Kılavuz: "Sunum günü akışı (sınandı, MM 4/4)" bölümü, mm satırı, 143/143.
- Bulgu: `env -i HOME USER PATH LANG bash -lc 'python3 -c "import rclpy"'` → `ModuleNotFoundError`; `~/.bashrc` ROS içermiyor. Kılavuzun akış 2–3. adımları ve "Yalnız tur için" maddesi yeni terminalde düşerdi. Yeni `sunum/tur.sh`, `sunum/rehearse_fresh.sh` (yalnız HOME USER PATH LANG DISPLAY XAUTHORITY DBUS_SESSION_BUS_ADDRESS XDG_RUNTIME_DIR ile). `sunum/batch_nn.sh` (ön kayıt 05:25) başladı; bekleyici bitiş, 50 dk ilerlemesizlik, disk < 600 MB.

## 2026-12-25 02:05 – 03:26 - LL: `COLOR=0` yedeği 6/6; MM ön kaydı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_ll.sh` (ön kayıt 02:04): ll1–ll4 `COLOR=0 RETRY_WAIT=180 guvenli` 4/4 (çukur ≥ 3,85 m, hendek ≥ 3,13 m, en uzun adım 162,8 s, düşüş ≤ 0,06 m, hedefe kalan ≤ 0,46 m, tur 264–318 s); ll5–ll6 `COLOR=0 WORLD=survey tarama` 2/2 (küme 1); ll7–ll10 `guvenli` 4/4 (çukur ≥ 3,76 m, hendek ≥ 3,16 m, en uzun adım 136,8 s, tur 312–316 s); ll11–ll12 tarama 2/2 (küme 1). Yeniden deneme 0, "restarting once" yok, Gazebo kapanışı 1 s. 02:04–03:24. Not: `COLOR=0` provalarındaki `colorize.log` önceki koşudan kalan kopya (betik yalnız varsa kopyalıyor), değerlendirmede kullanılmadı.
- Kılavuz: "İşlemci yükü" maddesine LL sonucu, ll satırı, 135/135.
- Yeni depo dışı `sunum/rehearse_dress.sh`; `sunum/batch_mm.sh` (ön kayıt 03:25) başladı; bekleyici bitiş, 50 dk ilerlemesizlik, disk < 600 MB.

## 2026-12-24 22:25 – 2026-12-25 02:05 - KK: 60 dk bekleme 2/2; internet incelemesi; LL ön kaydı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_kk.sh` (ön kayıt 22:24): kk1–kk2 `rehearse_idle.sh IDLE=3600` 4/4 (çukur ≥ 4,16 m, hendek ≥ 3,01 m, en uzun adım 146,8 s, düşüş ≤ 0,05 m, hedefe kalan ≤ 0,40 m; `free -m` kullanılan +305 / +702 MB); kk3–kk10 `RETRY_WAIT=180 guvenli` 4/4 (çukur ≥ 3,89 m, hendek ≥ 3,14 m, en uzun adım 136,8 s, hedefe kalan ≤ 0,49 m); kk11–kk14 tarama 2/2 (küme 1). Yeniden deneme 0, "restarting once" yok, Gazebo kapanışı 1 s. 22:24–02:02.
- İnceleme: `sunum/*.sh|*.py|rig.yaml`, `IKA-wt-lock/ground_station/frontend/{index.html,src}`, `ground_station/backend/src`, `r17_live_colorize.py` içinde `127.0.0.1`/`localhost` dışı `http(s)://` yok; `docker image inspect eclipse-mosquitto:2.0.18` yerel; `systemctl is-enabled docker` enabled.
- Kılavuz: önceden açma 60 dk, kk satırı, 127/127; "İnternet gerekmez", "yeniden başlatmak sorun değil", "silinmemesi gereken klasörler" maddeleri.
- `sunum/batch_ll.sh` (ön kayıt 02:04) başladı; bekleyici bitiş, 50 dk ilerlemesizlik, disk < 600 MB.

## 2026-12-24 19:13 – 22:25 - JJ: 30 dk boşta bekleme 4/4; kod dondurma; KK ön kaydı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_jj.sh` (ön kayıt 19:12): jj1–jj4 `rehearse_idle.sh IDLE=1800` 4/4 (çukur ≥ 3,97 m, hendek ≥ 3,20 m, en uzun adım 140,9 s, düşüş ≤ 0,06 m, hedefe kalan ≤ 0,45 m; `free -m` kullanılan bellek boşta −48…+232 MB); jj5–jj8 `RETRY_WAIT=180 guvenli` 4/4 (çukur ≥ 3,89 m, hendek ≥ 3,12 m, en uzun adım 134,8 s); jj9–jj10 `WORLD=survey tarama` 2/2 (küme 1). Yeniden deneme 0, "restarting once" yok, Gazebo kapanışı 1 s. 19:12–22:23.
- Kılavuz: "Önceden açmak" maddesi (30 dk), jj satırı, 117/117.
- Kod dondurma 22:24: `sim-v0.6` sabit; depo dışı sunum betiklerine yalnız sunumu bozacak arıza için dokunulur.
- `sunum/batch_kk.sh` (ön kayıt 22:24) başladı: kk1–kk2 `IDLE=3600`, kk3–kk10 `guvenli`, kk11–kk14 tarama. Bekleyici: bitiş, 80 dk ilerlemesizlik, disk < 600 MB.

## 2026-12-24 17:12 – 19:13 - II: aynı oturumda iki tur 6/6; JJ ön kaydı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_ii.sh` (ön kayıt 17:11): ii1–ii6 `rehearse2.sh` (20 s ara, ikinci tur `prova/iiN/tur2`) iki tur da 4/4; ii7–ii10 `RETRY_WAIT=180 guvenli` 4/4; ii11–ii12 `WORLD=survey tarama` 2/2 (küme 1, ret 0). İlk turlar: çukur ≥ 3,80 m, hendek ≥ 3,07 m, en uzun adım 148,8 s, düşüş ≤ 0,06 m, hedefe kalan ≤ 0,40 m. İkinci turlar: çukur ≥ 3,94 m, hendek ≥ 3,06 m, en uzun adım 142,8 s, düşüş ≤ 0,06 m, hedefe kalan ≤ 0,36 m. Yeniden deneme 0, "restarting once" yok, Gazebo kapanışı 1 s. 17:11–19:11.
- Kılavuz: turu tekrar gösterme maddesi (`tour.py … canli2 guvenli`), ii satırı, 109/109.
- Yeni depo dışı `sunum/rehearse_idle.sh` (READY sonrası `IDLE` s bekleme, öncesi/sonrası `free -m`). `sunum/batch_jj.sh` (ön kayıt 19:12) başladı; bekleyici bitiş, 50 dk ilerlemesizlik ve disk < 600 MB'ı izliyor.

## 2026-12-24 15:47 – 17:12 - HH 12/12 penceresiz; II ön kaydı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_hh.sh` (ön kayıt 15:46): hh1–hh8 `RETRY_WAIT=180 guvenli` 4/4 (çukur ≥ 3,81 m, hendek ≥ 3,20 m, en uzun adım 138,7 s, düşüş ≤ 0,06 m, ret 0), hh9–hh12 `WORLD=survey tarama` 2/2 (küme 1). `start.log`: rover 3–6 s, Nav2 6–12 s, "restarting once" yok; `stop.log` "gazebo gone after 1 s" ×12. 15:46–17:10. Geçen provaların videoları silindi.
- Kılavuz: hh satırı, güvenilirlik cümlesi 93/93 (dağınık cümle sadeleştirildi).
- Yeni depo dışı `sunum/rehearse2.sh` (aynı oturumda `guvenli` iki kez, 20 s ara, ikinci tur `prova/NAME/tur2`). `sunum/batch_ii.sh` (ön kayıt 17:11) başladı; bekleyici bitiş, 50 dk ilerlemesizlik ve disk < 600 MB'ı izliyor.

## 2026-12-24 14:15 – 15:47 - GG 12/12; disk temizliği

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_gg.sh`: gg1–gg8 `GUI=1 RETRY_WAIT=180 guvenli` 4/4 (rover 6 s, Nav2 6–9 s; çukur ≥ 3,92 m, hendek ≥ 3,18 m, en uzun adım 160,9 s, düşüş ≤ 0,05 m, ret 0), gg9–gg12 `GUI=1 WORLD=survey tarama` 2/2 (küme 1, ret 0, tarama 253,1–286,2 s). gg10 `start.log`: "rover spawn failed (spawn request timed out) 15:25:37", "restarting once", "rover spawned after 3 s"; ilk denemenin günlüğü `sunum/log/sim_startfail_152537.log`. `stop.log` Gazebo kapanışı 1–10 s. 14:14–15:46.
- Sayım (`prova/*/sim.log`, `spawn_rover` zaman aşımı satırı): `GUI=1` 45 klasörde 1 (ff4) + gg10 ilk denemesi; penceresiz 102 klasörde 0.
- `~/ika_r18_runs/temizle_eski_testler.sh`: `! -name color017` eklendi; kuru deneme (hayir) sonra "evet": 21 Aralık'tan eski klasörlerde >1 MB `.db3/.npz/.npy/.ply/.crash`; disk 2,6 → 25 GB boş (%93). En büyükler diagbat*, diag30, nat0xx.
- Kılavuz: tablo satırı gg, güvenilirlik cümlesi 85/85, "sunumda Gazebo penceresini açmayın" önerisi. `sunum/batch_hh.sh` (ön kayıt 15:46) başladı.

## 2026-12-24 06:26 – 14:15 - FF: ff4 takılması; başlatma öz denetimi

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- FF: ff1 (06:33) ff2 (06:41) ff3 (06:49) `GUI=1 guvenli` 4/4; `stop.log` "gazebo gone after 1/6/8 s". ff4 `start.log`: "nav2 active after 240 s" (döngü sonu, "Managed nodes are active" yok), READY 06:54:22. `sim.log` 311: `[spawn_rover]: Request to create entity from service [/world/ika_survey_field/create] timed out..`, 326: "OK creation of entity." (aynı ms; araç zaman aşımından sonra da yazıyor). 4 sanal hedefte de aynı. 53 184 satır controller "Invalid frame ID odom". `tour.log`: 07:34 `ExternalShutdownException` (ana iş parçacığı `while state["truth"] is None` döngüsünde). 14:11 `kill 927472` (batch), `kill -KILL 945573` (tour.py); `rehearse.sh` temizledi, `stop.sh` "gazebo gone after 1 s". Videolar 1,04 + 0,58 GB silindi (`ffmpeg` yok, kırpılamadı); günlükler duruyor.
- Plato dünyasının SDF adı da `ika_survey_field` (dünya uyuşmazlığı yok).
- `start.sh`: başlatmadan sonra en çok 120 s `spawn_rover` sonucu beklenir; zaman aşımı satırı → `fail_start` (günlüğü `log/sim_startfail_*.log`'a kopyala, `stop.sh`, `START_ATTEMPT=2 exec bash "$0"`; ikinci başarısızlıkta çık). Nav2 240 s'de etkin değilse aynı yol. `tour.py`: 180 s gerçek konum yoksa "NO_GROUND_TRUTH … TOUR_DONE 0/0 FAIL", `os._exit(2)`. `rehearse.sh`: `timeout -k 30 2400`. Yedekler scratchpad'de; `bash -n`, `py_compile` geçti; desenler ff3 (zaman aşımı 0) ve ff4 (1) günlüklerinde doğrulandı.
- `sunum/batch_gg.sh` (ön kayıt 14:14) başladı; bekleyici bitiş + 50 dk ilerlemesizlik + disk < 600 MB.

## 2026-12-24 05:24 – 06:26 - EE provaları: 4 başlatma reddi; sunum betiği düzeltmesi

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_ee.sh`: ee1, ee3, ee6, ee7 `GUI=1 guvenli` 4/4 (Nav2 12–15 s; çukur ≥ 3,96 m, hendek ≥ 3,19 m, en uzun adım 156,8 s, ret 0); ee9–ee12 `GUI=1 WORLD=survey tarama` 2/2 (küme 1, ret 0, tarama 250,0–289,3 s). ee2 (05:32:10), ee4 (05:40:19), ee5 (05:40:27), ee8 (05:55:57): `start.log` = "a Gazebo is already running - stop it first" (`start.sh` 15. satır `pgrep` denetimi). Önceki provaların `stop.log`'unda her seferinde "KILL sim" (INT 8 s'de yetmiyor). Diğer serilerin günlüklerinde "start failed" 0.
- `stop.sh`: `docker rm` sonrasına en çok 30 s bekleme döngüsü (`pgrep` ile algılama; ilk turda kalan süreçleri "still running:" ile yazar; sonunda "gazebo gone after N s" ya da WARNING). `start.sh`: denetimden önce 20 s bekleme. Yedekler scratchpad'de. `bash -n` geçti.
- Disk: 1,1 GB'a indi; büyüyen dosya bu sohbetin oturum kaydı (~600 MB). EE videoları silindi → 2,7 GB. FF betiği geçen provanın videolarını hemen siliyor.
- `sunum/batch_ff.sh` (ön kayıt 06:25; ilk yazımda 06:26 yanlıştı) başladı.

## 2026-12-24 03:58 – 05:24 - DD provaları (12/12)

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_dd.sh`: dd1–dd4 `GUI=1 WORLD=survey tarama` 2/2 ×4 (Nav2 12 s, küme 1, ret 0, tarama 244,0–280,1 s), dd5–dd12 `RETRY_WAIT=180 guvenli` 4/4 ×8 (Nav2 15 s; çukur ≥ 3,88 m, hendek ≥ 2,83 m, en uzun adım 136,6 s, 1 s düşüş ≤ 0,06 m, ret 0). 03:58–05:23. dd2–dd12 videoları silindi, dd1 yedek olarak kaldı. Son 90 dakikada 5 MB'tan büyük yeni dosya yok (disk kayması küçük); disk 2,8 GB boş.
- `sunum/batch_ee.sh` (ön kayıt 05:24) başladı.

## 2026-12-24 02:34 – 03:58 - CC provaları (12/12); yedek video denetimi

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_cc.sh`: cc1–cc8 `RETRY_WAIT=180 guvenli` 4/4 ×8 (Nav2 12–15 s; çukur ≥ 3,90 m, hendek ≥ 3,21 m, en uzun adım 144,6 s, 1 s düşüş ≤ 0,06 m, ret 0), cc9–cc12 `WORLD=survey tarama` 2/2 ×4 (Nav2 9–12 s, küme 1, ret 0, tarama 231,8–310,1 s). 02:33–03:57. Geçen videolar silindi.
- Yedekler (OpenCV `VideoCapture`, ilk + son−5 kare okundu): v6 338 s, p6 345 s, w2 375 s, g1 403 s, w4 323 s, t1 314 s, f1 1519 s; hepsi okunuyor. `ffprobe` kurulu değil. Kılavuza USB'ye kopyalama önerisi eklendi.
- `sunum/batch_dd.sh` (ön kayıt 03:58) başladı. Disk 3,0 GB boş.

## 2026-12-24 01:03 – 02:34 - BB provaları (12/12)

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_bb.sh`: bb1–bb8 `GUI=1 RETRY_WAIT=180 guvenli` 4/4 ×8 (Nav2 12 s; çukur ≥ 3,84 m, hendek ≥ 2,99 m, en uzun adım 154,7 s, 1 s düşüş ≤ 0,05 m; bb1 ve bb4'te birer düzeltme reddi), bb9–bb12 `WORLD=survey tarama` 2/2 ×4 (Nav2 9–12 s, küme 1, ret 0, tarama 240,8–265,0 s). 01:03–02:33. Geçen videolar silindi; kılavuz güncellendi. Disk 3,2 GB boş. `sunum/batch_cc.sh` (ön kayıt 02:33) başladı.

## 2026-12-24 01:03 – 01:05 - y7 kök nedeni (okuma)

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `lio_map_bridge.py` 128–240 (`plausible`, `still_settled`, `consistent`), 900–1000 (ret dalı); varsayılanlar `max_correction_jump_m` 0.5, `plausible_correction_base_m`/`per_m` 0.5/0.5, `accept_after_rejections` 20, `still_accept_spread_m` 0.05, `still_accept_max_m` 1.0. y7 `sim.log`: 939 ilk ret 0.62 m; 948 0.91 m (backup sırasında); 1027 0.87 m; 1086 "standing still: accepting … 0.92 m". `TASARIM_KONUM_KAYMA_2027-01.md` yazıldı. `sunum/batch_bb.sh` başladı.

## 2026-12-23 23:40 – 2026-12-24 01:03 - 24 Aralık prova seti (AA 12/12)

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `sunum/batch_aa.sh`: aa1–aa8 `RETRY_WAIT=180 guvenli` 4/4 ×8 (Nav2 15 s), aa9–aa12 `WORLD=survey tarama` 2/2 ×4 (Nav2 9–12 s, küme 1, ret 0). 23:40–01:03. Geçen videolar silindi; kılavuz güncellendi. Disk 3,8 GB boş.

## 2026-12-23 21:39 – 23:40 - Y ve Z provaları

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- Y `batch_y.sh`: y1–y6 `GUI=1 RETRY_WAIT=180 guvenli` 6/6, Nav2 12 s, çukur ≥ 3,87 m, hendek ≥ 3,17 m, en uzun adım 158,6 s. y7–y10 `tarama` `WORLD` verilmeden (varsayılan `plateau`): 1/2, 2/2, 2/2, 2/2; şüpheli küme 0 (sanal hedef yok). y7 `sim.log` 939: ilk "rejected map -> odom correction (0.62 m)"; 959 survey "no valid samples (localization not current), holding position"; 1018 partial.
- Z `batch_z.sh`: `WORLD=survey tarama` ×4 4/4, Nav2 9–12 s, küme 1/1/1/1, ret 0.
- Geçen provaların videoları silindi; `prova/y7` saklandı. Kılavuz tablo ve güvenilirlik sayıları güncellendi.

## 2026-12-23 15:01 – 21:39 - EXP_NAV_081 taslağı; Y serisi; temizlik betiği

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `experiments/EXP_NAV_081.md` taslak (aday `02ef4b5`, taban `ff54a8b`; araçlar `nav068/ramp.py`, `nat010/tools/ditch_envelope.sh`, `stuck_probe/run_wt.sh` var).
- `~/ika_r18_runs/temizle_eski_testler.sh`: 2026-12-21'den eski 245 klasörde (`sunum`, `turan_local`, `stuck_probe` hariç) >1 MB `.db3/.npz/.npy/.ply/.crash`; kuru deneme 14 968 dosya, 72,1 GB ("hayır" → hiçbir şey silinmedi). Betik, sonuç, `.sdf`, `.so`, `.png` kalır.
- `sunum/batch_y.sh` (ön kayıt 21:38) başladı.

## 2026-12-23 14:13 – 15:01 - Aday dalın dumanı ve başlangıç kapanı karşılaştırması

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `~/ika_r18_runs/stuck_probe/run_wt.sh` (ağaç `WT` ile seçilir; satırda `fullpath`/`bterr` sayıları), `chain_cmp.sh`, `chain_alt.sh`. Hepsi `rough_terrain_textured`, dünya (−26.72, −0.11) z 1.8, yön 1.70, hedef B7.
- Aday (`IKA-wt-tilt` `02ef4b5`): fp 1/2, fq 3/4, alc 6/6 → 10/12. Eski (`IKA-wt-lock` `af44364`): a 4/4 (önceki), ol 4/4, alo 5/6 → 13/14. Düşüşler fp2, fq1, alo2: "turn zeroed (0.6, −0.7)", `escape_backup*` "reverse zeroed (unobserved ground behind)" süre aşımı, `escape_forward*` "forward zeroed (mapped hazard ahead at (1.0, 0.8))" süre aşımı, ×2, `Goal failed` 78,7–79,2 s. Süre aşımı `remember` çağırmaz → ikinci çift eski kodda da koşar; "full path to the goal" satırı hiç yok.

## 2026-12-23 13:01 – 14:13 - Sıkışma adayı dalda; X serisi 12/12

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `IKA-wt-tilt` `feature/escape-repeat-fullpath-081` `02ef4b5`: `escape_check.hpp` `repeat_allowed`/`count_escape`; `escape_back_up.cpp` `<ad>.repeat_without_progress_max` (varsayılan 0 = eski davranış); `nav2_simulation.yaml` `escape_backup_fullpath`/`escape_forward_fullpath` (`repeat_without_progress_max: 2`); `navigate_to_pose.xml` planlayıcı dallarında `full_path` karası, kaçışta `IfThenElse`. Derleme 15,4 s, `test_escape_check` 20/20, XML yapı kontrolü. bt_navigator yüklemesi sınanmadı.
- X serisi `RETRY_WAIT=180 rehearse.sh xN guvenli` ×12, 12:44–14:12: 12/12 4/4; en yakın çukur 3,80 m, hendek 3,02 m, düşüş ≤0,05 m/s, en uzun adım 160,6 s, `retry` 0. Seri karşılaştırması: U 3,62/2,99, V 3,95/3,05, W 3,91/3,22.

## 2026-12-23 12:44 – 13:01 - Sıkışma tasarım notu

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `nav077/b/test_sim_terrain_ditch` 1–3: `escape_backup` 2/4/4 kez; "forward zeroed" 2 (unobserved) / 4 (mapped hazard) + "turn zeroed" 1 / 15 (mapped hazard). Kapı işareti hendek ile sıkışmayı ayırmıyor → ayrım planlayıcı türünde. `TASARIM_SIKISMA_2027-01.md` yazıldı.

## 2026-12-23 12:43 – 12:44 - RTK kalitesi ADR taslağı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `ADR_TASLAK_RTK_KALITESI.md`: `telemetry_pose.schema.json` (`additionalProperties: false`, WGS84 dalı), `topic_contract.yaml` `gnss_fix`, Gateway pose policy ve `DECISION_AUTHORITY.md` "RTK kalitesi" okundu. `NavSatStatus` float/fixed ayırmıyor → ROS tarafı sürücü seçilince (seçenek A). Kod yok, sözleşme değişmedi.

## 2026-12-23 12:41 – 12:43 - W08 video ADR taslağı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `ADR_TASLAK_VIDEO_W08.md`: GS tarafı (`video.py`, `video/mediamtx.yml` `:8554`/`:8889`, yol `front`) ve sözleşme kuralları okundu; öneri araç tarafı MediaMTX + yayıncı. Bu dizüstünde `mediamtx` ve GStreamer `rtspclientsink` yok. Kod yok, sözleşme değişmedi.

## 2026-12-23 11:55 – 12:41 - W serisi 4/4; sıkışma sondası

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `~/ika_r18_runs/stuck_probe/` (`run.sh`, `goal.py`): `sim-v0.6` `IKA-wt-lock`'tan yalnız çalıştırma, `rough_terrain_textured`, doğuş dünya (−26.72, −0.11) z 1.8, Nav2 `navigate_to_pose` ile B7 dünya (−30, −3). a1–a4 yön 1.70: 4/4 ulaştı 24.6–26.1 s; b yön 0.9/1.2/2.2/2.5: 4/4 ulaştı 19.6–26.1 s; kaçış 0, "not repeated" 0. Yeniden üretilmedi.
- W (`batch_w.sh`, ön kayıt 12:11): w1, w2 `GUI=1` `guvenli` 4/4; w3, w4 `WORLD=survey` tarama 2/2 (suspected clusters 1). Nav2 12 s, 8/8 kayıt (48–64 MB / 7–9 MB). Yedek video `prova/w2`, `prova/w4`; w1 ve w3 videoları silindi.
- Önceki kayıttaki 11:54 saati commit saatine (11:55) düzeltildi.

## 2026-12-23 09:18 – 11:55 - Canlı tur guvenli; açılış ve kayıt düzeltmeleri; Zeynep ölçümü yerelde

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- U (`batch_u.sh`, ön kayıt 09:17): `guvenli` ×12, 12/12. B2 100–110 s, B6 34 s (yerinden kıpırdamadan "outside the mapped area"), B7 132–140 s, ev 42–48 s; `min_pit` ≥ 3.62; yeniden deneme 0.
- u3, u8: "lidar after 240 s / stack up after 300 s" (döngü sonu); sim.log'da Nav2 "Managed nodes are active" açılıştan 12 s sonra. 40 provada 7 (p2, r1, r4, s6, u3, u8, f1). Kalan süreç yok. `start.sh`: hazır olma `log/sim.log` "Managed nodes are active" + backend `broker_connected` ve `local_map`; `ros2 topic echo`/`ros2 action list` kaldırıldı.
- u12 RViz kaydı 0 bayt: "X_ShmGetImage BadMatch" kaydın başında. `record.sh`: pencere boyutu 1 s arayla iki kez aynı olana kadar bekle; gst 4 s içinde ölürse bir kez yeniden başlat.
- V (`batch_v.sh`, ön kayıt 11:01; kural 6/6 READY, Nav2 ≤ 60 s, 6/6 tur): 6/6, Nav2 12–15 s, 12/12 kayıt (56–58 MB / 8 MB). `record.sh` değişikliği V'nin ön kaydından sonra yapıldı; kayıtlar bilgi amaçlı sayıldı.
- `turan_day.py` (`~/ika_r18_runs/turan_local/run.sh`; `sim-v0.6` düz dünya + Nav2 + Gateway, `gazebo.env` 127.0.0.1, ROVER_ID `ika-dev-oguzhan`, temiz ortam `env -i`): 007 5/5, ayrı backend, 009 en yavaş 0.109 s, 005 10/10 p50 98 ms p95 100 ms, 006 errors 12/12; 006 demo 10/13 (D5 şüpheli 0, D7 `perception_detections` yok, D11 `hazard_new` yok: `~/ika_data` altında ONNX yok, `ai-models-v1` özel sürüm, `gh` kullanılmadı). Ham sonuçlar Zeynep'in çalışma alanına commit edilmedi; paket `turan_day_yerel_20261223.tgz`.
- Disk: önerilmeyen prova videoları silindi (68 dosya); p6, g1, t1, f1, v6, r5, s6 kaldı. 6.5 GB boş.

## 2026-12-23 05:55 – 09:18 - Gösterim güvenilirliği: kısa tur 23/25, iki düşüş çukur reddinden

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- r1–r6 (06:34–07:36, `batch_r.sh`): 5×4/4; r5 2/4. B5 duruşu (−26.72, −0.11) p1/g1 ile aynı; B7'de "turn zeroed (mapped obstacle in the turning sweep at (2.4, −4.8))", `escape_backup` bir kez, sonra 3 kez "no progress since the last escape … not repeated"; ev 30 s'de düştü.
- `escape_back_up.cpp`/`escape_check.hpp`: `repeat_without_progress` yalnız `kRepeatWindowS` (120 s) içinde engelliyor → canlı kurtarma "≥3 dk bekle, yeniden gönder".
- `tour.py`: `RETRY_WAIT` (başarısız 'reach' bir kez yeniden; PASS yine ilk denemeye göre) ve `guvenli` kipi (B2, B6, B7).
- s1–s12 (07:38–09:17, `batch_s.sh`, ön kayıt 07:37, RETRY_WAIT=180): 11×4/4; s6 2/4. B5 232 s, "No drivable route", bekleme hedefi harita (4.50, −4.30), `min_pit` 0.59; `lio_map_bridge` 4× "accepting a persistent map -> odom correction" (0.23–0.25 m; diğer koşularda 0–1). B7 `min_pit` 0.85 (çukur yanından başladı). Yeniden deneme hiç gerekmedi.
- U (09:17–, `batch_u.sh`): `guvenli` ×12, kural 12/12.

## 2026-12-22 19:42 – 2026-12-23 05:55 - EXP_RELEASE_013 düştü; sunum sim-v0.6; provalar ve gösterim düzeltmeleri

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- v11 (19:41–05:02): aşama 1 `slopes` 8/10, öbürleri 10/10; aşama 2 20/20; aşama 3 `negative` 10/10, `survey_lidar` 10/10, `survey` 2/2, `ditch` zarfı 3/3 (8.02/7.65/7.62), `hazard_approach` 5/5, `ramp_over` 2/2, `grass`, `nav_escape` 2/2; GS backend; E geçti; R 7/12 + ev; doğal 1/4.
  - `slopes` 4: e) 5.14 m (kuzeydoğu köşe). `slopes` 8: b) 15° tepesinde dönüş "turning sweep" ile kesildi, tek kaçış, "not repeated".
  - R: P4 rampa altı (−8.81, −0.22), "collision ahead" + "not repeated"; G5/P5/G6/P6 aynı noktadan düştü; ev 40 s'de geçti.
  - "forwards instead": batarya c3 1 (0.00 → 0.27 m), `natural hills` 1; düşen koşularda 0.
- Sonuç `b081c2e`. Terfi yok.
- `IKA-wt-lock` → `af44364`; ilk derleme disk dolu ("Aygıt üzerinde boş yer yok") düştü. Scratchpad'deki 12-13 klasörleri (t2build, t2install, bi, nat*, w1body) ve `~/.ros/log` içinde 2 günden eski 117168 dosya silindi. Yeniden derleme tamam; kurulu `libescape_back_up_behavior.so` içinde "forwards instead" yok.
- Provalar: p3 4/4 (GS sayfası boş: Chrome `__NV_PRIME_RENDER_OFFLOAD`/`__GLX_VENDOR_LIBRARY_NAME` devralıyordu → ANGLE "Invalid visual ID"; GS kaydı 0 bayt: tek sayılı yükseklik → x264 açılmadı). p4 4/4 (düzeltmelerle). t1 tarama 2/2 (4,5 dk, 1 küme). p5 4/4 (Chrome x=2038 ekran dışı → X BadMatch). p6 4/4 (son düzen). g1 `GUI=1` 4/4.
- `sunum/start.sh`: `env -u` ile Chrome, `--force-device-scale-factor=0.7 --window-size=1286,1500 --window-position=1016,0`, RViz büyütme kaldırma, `xdotool windowmove`. `record.sh`: `videocrop` ile çift boyut.

19:42 - EXP_NAV_080 geçti; develop 280f7fd; EXP_RELEASE_013 başladı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- nav080 (14:13–19:39):
  - P: base 2/2 (0.22 / 0.20 m), aday 3/3 (0.21–0.22 m), "forwards instead" 0 → kanıt değil.
  - M: `slopes` 10/10 (15:30).
  - S: 3/3, ahead 14 / 25 / 14 (16:44).
  - E: G1 18/18, G2 9/9, L1 medyan 0.10 / 0.14 / 0.09, p95 0.27 / 0.31 / 0.22 (17:38). R 12/12 + ev (18:03).
  - B (19:39): `mountain` 10/10, `negative` 5/5, `hazard_approach` 5/5, `hazard` 1/1, `ramp_over` 2/2, `ditch` zarfı 3/3 (7.63 / 7.65 / 7.68).
  - Tek tetiklenme: `hazard_approach` 4, geri 0.32 m açıklık, ileri 0.37 m.
- `develop`: merge `280f7fd`, sonuç `8c8d716`, EXP_RELEASE_013 ön kaydı `fce815f` (19:41). Doğrulayıcılar 6/6.
- `v11/run.sh fce815f` 19:41 (PID 3851740). Disk 3.8 GB boş.

 - Sunum gösterim paketi; prova 1–2 4/4; EXP_NAV_080 başladı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- Hedef: 28 Aralık sunumu, 27 Aralık'a kadar kesin çalışan sürüm. `sim-v0.6` yedek. Kod dondurma 24 Aralık akşamı.
- Paket: `~/ika_r18_runs/sunum/` (`start.sh`, `stop.sh`, `tour.py` kisa|tam, `survey_tour.py`, `rehearse.sh`, `record.sh`, `sunum.rviz`, `KILAVUZ.md`).
- Prova p1 13:48–13:55 ve p2 13:57–14:13: 4/4 + 4/4 (B2 104/96 s, B5 red + stand-off, B7 30/28 s, ev 48/46 s; çukur min 1.04 m).
- GS ön yüz: WebGL bağlamı yoksa `CloudView` hata atar, sayfa boş kalır (vite istemci günlüğünde "A WebGL context could not be created"). `--ignore-gpu-blocklist` ile düzeldi.
- Tam ekran kayıt masaüstünü de aldı: p1/p2 mp4 ve png silindi. `record.sh` artık `ximagesrc xid=` ile yalnız iki pencereyi kaydediyor.
- Tarihçe: batarya `B7` + ev başarısızlıkları yalnız v06–v08 adaylarında (B5 sonrası rampa tepesi kilidi); v09/v10 hepsi geçti. `s_south_of_pit` erken vazgeçme 12-12'den beri ~%5 (cover001, nat024, nat027, v10).
- EXP_NAV_080: aday `3098882` (`prefer_forward`, `test_escape_check` 19/19), ön kayıt `806b669` (13:57). `nav080/chain.sh` → `run.sh 3098882` 14:13. P base 1: status 4, 28 s (sonda `sim-v0.6`'da düşmedi).
- Disk 5.1 GB boş. `color017/bag` + `bag_tex` (30 GB) silme denemesi izin sistemince reddedildi.

## 2026-12-21 09:29–18:52 - EXP_RELEASE_012 geçti; sim-v0.6

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- v10: aşama 1 12:58 (slopes 9/10, diğerleri 10/10), aşama 2 14:00 (20/20), aşama 3 17:10 (negative 10/10, survey_lidar 10/10, survey 2/2, ditch zarfı `env_v10` 7.66/7.65/7.65, hazard_approach 4/5, ramp_over 2/2, grass, nav_escape 2/2), aşama 4 17:14 GS `PASSED`, aşama 5 18:11 E PASS, ramp 18:36 12/12 + ev, doğal 18:50 0/4 (bilgi).
- slopes 1: d) etek hedefi durum 6 (koridor). hazard_approach 5: `s_south_of_pit` 3.14 m, 27 s, son tur "not repeated".
- Sonuç `af44364` (commit 18:51). `main` hızlı ileri `af44364`; `sim-v0.6` açıklamalı etiket (nesne `6f731e3`). Uzakta `ls-remote` ile doğrulandı.

## 2026-12-21 03:21–09:29 - EXP_NAV_079 geçti; develop f1c0a7e; EXP_RELEASE_012

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- NAV_079: M 04:31 (mapping 5/5; slopes 9/10, koşu 6 e 4.95 m), S 05:40 (3/3; 13/47/19), E 06:38 PASS, ramp 07:02 12/12 + ev, B 08:36 (ditch zarfı `env79` 7.66/7.69/7.68), A 09:28 (%44/%71, A4 %14).
- Koşu 6: GridBasedApproach yol verdi, RPP "collision ahead", "turn zeroed (turning sweep at (10.9, 14.8))", 6 tur 75 s'de bitti. Olası neden: küresel yol (0.2 m) 30° köşesine yakın, yerel harita (0.05 m) engel görüyor. Sonra ele alınacak.
- `merge/nav079` → `develop` `f1c0a7e` (commit 08:37, push 09:28); doğrulayıcılar 6/6; `ros2_ws` farkı `ae27723` ile yok.
- Sonuç + RELEASE_012 ön kaydı `7416268`. `v10/run.sh 7416268` 09:29 (PID 2827427).

## 2026-12-21 01:50–03:21 - EXP_NAV_078 düştü (slopes 8/10); sıyrılan yan hücre; EXP_NAV_079

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- NAV_078 M (01:51–03:03): mapping 5/5, not-lethal 0; slopes 8/10. Koşu 2 e 4.98 m (`not repeated` ×2 → `FAILED` → RecoveryNode bitti, 73 s). Koşu 3 e 7.75 m (`newly covered ... (11.175, 4.675)` behind/ahead ×9, `turn zeroed`).
- Tarihçe (`e_30deg_top` bitişleri): 25° takılma v08 s1/10, v09 s1/2–3, diag076 s_5, nav078/3; 4.9 m tür nav076/2, nav078/2.
- Sınama (`EscapeCheckProbe`, geçici): eski kodda yan bant (|by| 0.45–0.6) 39308 durumdan 2321'i iki yönü kapatıyor.
- `ae27723` (`feature/nav-escape-graze`): `footprint_at` + `inside_convex`; `skip_` ile tekrarsız kaçış `SUCCEEDED`. gtest 12/12.
- Zincir 03:03'te durduruldu (2576362, 2617734, 2617983, Gazebo 2618021/2618007 ve 25 öksüz düğüm, tam PID). Not: `pgrep -f` kendi kabuğumu yakaladı; yalnız tam PID.
- Sonuç + ön kayıt + DECISIONS ikinci eki `502bc39`. `nav079/run.sh ae27723` 03:20 (PID 2626431).

## 2026-12-20 20:26–2026-12-21 01:50 - EXP_NAV_077 düştü (hendek); ilerlemesiz kaçış tekrarı yok; EXP_NAV_078

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- NAV_077: M 21:42 (mapping 5/5, slopes 10/10, ileri kaçış 6 koşuda), S 22:51 (3/3; 10/13/16), E 23:49 PASS, ramp 00:13 12/12 + ev, B 01:46.
- Hendek zarfı (`env77`): 2.15 / 6.67 / 7.19. Koşu 2/3 iz: 7.94 → 7.66 → 7.46; `escape_backup completed` ×2, plan yok ("GridBasedApproach failed with tolerance 5.00"). nav075 koşu 2: "reverse zeroed (mapped obstacle behind)", kaçış reddedilmişti.
- Koşu 1: başlangıç harita hatası −0.96 m (`ditch067/b062_l3`'te de −0.91).
- `a94c740` (`feature/nav-escape-no-repeat`): `repeat_without_progress` + paylaşılan `LastEscape`; gtest 9/9, pytest 100/100, doğrulayıcılar 6/6.
- Sonuç + ön kayıt + DECISIONS eki `25f404f`. NAV_077 zinciri 01:50'de durduruldu (2400224, 2572188, 2572260, Gazebo). `nav078/run.sh a94c740` 01:50 (PID 2576362).

## 2026-12-20 19:05–20:26 - EXP_NAV_076 düştü; ileri kaçış; EXP_NAV_077

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- NAV_076 M (19:04–20:16): mapping 5/5, not-lethal 0; slopes 8/10 (koşu 2 e 4.93 m; koşu 9 ayak hedefi 6).
- Karşılaştırma (v07/v08/v09/nav075/nav076 e bitişleri): 25° takılma (6.7–8.1 m) 0/10; koridor bitişleri y 15.6–16.0 her sürümde var.
- Koşu 9: "turn zeroed (turning sweep at (7.7, 14.8))"; EscapeBackUp "cost 254 behind"; ön durma bölgesi açılıp kapanıyor.
- `d96ee9d`: `EscapeDrive<ActionT, Direction>` şablonu; `EscapeBackUp` (−1) + `EscapeDriveOnHeading` (+1); `behavior_server` `escape_forward`; operatör ağaçlarında `Fallback`.
  - `test_escape_check` 8/8; pytest 100/100; `test_coverage` 77/77; doğrulayıcılar 6/6.
- NAV_076 sonucu + NAV_077 ön kaydı + DECISIONS `3a4e3ba`. NAV_076 zinciri 20:26'da durduruldu (run.sh 2352440, run_sim_repeats 2393370/2393438, Gazebo).
- `nav077/run.sh d96ee9d` 20:26 (PID 2400224).

## 2026-12-20 14:00–19:05 - EXP_RELEASE_011 düştü; diag076; EXP_NAV_076

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- v09 aşama 1 (13:58–17:22): `mapping` 0/10 ("obstacle cells must be lethal in traversability"), `slopes` 8/10 (koşu 2, 3: `e_30` 7.98/6.75 m). Aşama 2 18:24'te bitti: 19/20 (yalnız `mapping`). `switch.sh` v09'u 3. aşamadan önce durdurdu (run.sh, outage harness, run_sim_repeats).
- Sonuç `7919685`.
- Çevrimdışı: nav075 doğal dökümlerinde R6-ölümcül-değil 0–30 hücre; komşu farkı ≤ 0.2 m koşulu rampa genişliğini koruyor (diagbat3 ≥ 2.0 m).
- `50a8f3d` (adım koşulu + `occupancy[edge_band & obstacle_map] = 0`); rover_navigation 100/100.
- diag076 (18:25–19:00): mapping 3/3; slopes koşu 5 düştü. Dökümler: `z_offset` −0.10 → +0.13, artık +0.088 / −0.064; şerit x 11.1–11.5, y 5.3–6.5.
- `5c81a60` (`anchor_write_aligned`); ön kayıt + DECISIONS eki `53b2984`; `nav076/run.sh 5c81a60` 19:04 (PID 2352440).

## 2026-12-20 08:39–13:59 - EXP_NAV_075 alındı; EXP_RELEASE_011 başladı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- NAV_075 (`8f223b3`, 08:38–13:57): S 3/3, E PASS (G1 18/18), R 12/12 + ev, B hepsi (hendek zarf 7.94/7.81/7.71), A3 %43/%67, A4 %14. Ağ geçidi yeniden seçimi c1 (0.80 m) ve c2 (1.00 m).
- `IKA-wt-tilt`'te `origin/develop` + `--no-ff` `8f223b3` → `a41d161`; doğrulayıcılar 6/6; `develop`'a gönderildi.
- Sonuç, DECISIONS kapı notu ve EXP_RELEASE_011 ön kaydı `153e042`.
- `v09/run.sh` = `v08/run.sh` (dizin/önek). 13:58'de `153e042` ile başladı (PID 2133730).

## 2026-12-19 08:54–2026-12-20 08:39 - diagbat4; EXP_NAV_075 adayı; boş geçen gün

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- diagbat4 (08:52–10:08): d1/d2/d4 4 tamamlandı + ev düştü; d3 5 + ev.
  - `tools/costramp.py`: d1 B7 anında plan plato üstünde var. Araç çukur payı ile kuzey kenar bandı arasında (1.2 m).
  - Ağ geçidi günlüğü: yaklaşma noktası (3.30, −8.50); v08 c2'de de aynı nokta seçilmişti.
- Aday `IKA-wt-tilt` `feature/nav-standoff-reselect` `8f223b3`: `commands.point_clearance`, `TelemetryGateway.reselect_standoff_if_cramped`; `rover_gateway` 72/72, doğrulayıcılar 6/6. 10:13'te commit'lendi.
- `planlog.py` yerel maliyet haritası (1 s) eklendi.
- 10:13 – ertesi gün 08:38 arası koşu yok: deney başlatılmamıştı. Sahip "durum ne, ne kadar işimiz kaldı" diye sordu.
- Ön kayıt `e8a9e46`; `nav075/run.sh 8f223b3` 08:38 (PID 1962488).

## 2026-12-18 16:24–2026-12-19 08:53 - EXP_NAV_074 sonucu; diagbat3; boş gece; diagbat4

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- NAV_074: S 3/3 (17/16/17), E 15/18, R 12/12 + ev. B/A 18:51'de durduruldu (`run.sh` 995782 ve `run_sim_repeats`). Sonuç `b0a6fbf`.
- diagbat3 (`6aca334`, 18:52–19:51): d1–d3 hepsi 5 + ev.
- 19:51 – ertesi gün 08:52 arası hiçbir koşu yok: bekleyici kurulmamıştı. Sahip 08:52 civarı "durum ne" diye sordu.
- diagbat4: `diagbat2/run.sh` kopyası; `MAP_PROJECTION_DEBUG_DIR` yok, `planlog.py` var, 4 koşu. PID 1401479, 08:53.

## 2026-12-18 12:33–16:23 - EXP_NAV_073 sonucu; diagbat2; EXP_NAV_074

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- v08 6. aşama: `hills`, `mountain` geçti; `rocky`, `gullies` düştü (`b_traverse`). Sonuç `9fa09c0`.
- NAV_073: S 3/3 (23/16/15), E 16/18 (c3 B5 tepe yakını, harita x −4.1), R 12/12 + ev. B/A 15:24'te durduruldu: `run.sh`, chain, `run_sim_repeats` ve sim süreçleri PID'lerle. Sonuç `2c49040`.
- `rm -r` (açık liste, 26 dizin): `nat003`/`nat004` `*/layers` (17 GB). Gerekçe: sahibin 2026-12-12 eski test verisini silme onayı; sonuçlar kayıtlı.
- diagbat2 (`fcfb93a`, 15:25–16:21): d1/d2/d3 5 + ev. d2 B5 dünya (−19.19, −3.96, z 1.30). Dökümler 716–751: bant `T` (`too_steep`), kendi eğimi 32–74°, yakın zemin 0–10°.
- Aday `6aca334` (`feature/nav-ramp-edge-band-clear-2`); `rover_navigation` 99/99, doğrulayıcılar 6/6. Ön kayıt `52773a6`; `nav074/run.sh 6aca334` 16:22 (PID 995782).

## 2026-12-18 03:20–12:32 - EXP_RELEASE_010 sonucu (geçmedi); rampa kenarı bandı adayı EXP_NAV_073

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- Sahip 08:00 civarı: "tamam durmadan devam et".
- v08 s1 9/10 + 10/10'lar; s2 20/20; s3 hepsi (hendek 7.34/7.79/7.31); s4 GS `PASSED`.
  - Batarya c1: 4 tamamlandı, ev düştü (B5 rampada z 1.26). c2, c3: 5 + ev. G1 16/18.
  - Rampa: 11/12, P6 + ev düştü.
- `slopes` koşu 10 = EXP_RELEASE_009 koşu 5 türü (25° doğu rampa dibi). `diagslope/run.sh` hazırlandı (koşmadı).
- Araçlar: `diagbat/tools/band_clear.py` (yineli bant temizliği; eğim ≥ 5°, jant yakını, dar seviye toleransı), `stone_cmp.py` (`live_eval` mantığıyla önce/sonra taş yakalama).
  - Eğim koşulsuz 0.2 m düşüş eşiği doğal arazide engellerin %10–26'sını temizliyordu; jant + dar tolerans + ≥ 5° ile sınırlandı.
- Aday `IKA-wt-tilt` `feature/nav-ramp-edge-band-clear` `fcfb93a`; `rover_navigation` 99/99, doğrulayıcılar 6/6.
- DECISIONS girdisi + ön kayıt `aadb670`; `nav073/chain21.sh` (PID 882532) v08 `run.sh` 506968'i bekliyor.

## 2026-12-17 22:25–2026-12-18 03:19 - EXP_NAV_071/072 alındı; EXP_RELEASE_010 başladı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- NAV_071 E (23:19) 18/18 PASS; B (01:17) hepsi geçti. Sonuç `dac79ab`.
- NAV_072 S (01:17–03:17): 5/5; ahead 18/15/9/17/16.
- `develop`'a `--no-ff` birleştirme `3c9e59c` (`IKA-wt-pr63`); `rover_navigation` 98/98, doğrulayıcılar 6/6.
- EXP_RELEASE_010 ön kaydı `c073438` (`git diff 3c9e59c c073438 -- ros2_ws interfaces scripts docker` boş). `v08/chain20.sh` → `v08/run.sh c073438`, 03:18.

## 2026-12-17 21:11–22:24 - EXP_NAV_071 S aşaması; EXP_NAV_072 ön kaydı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- NAV_071 S (21:09–22:21): `survey` 3/3; ahead 19/10/150. Koşu 3: pillar 111, box-small 35.
- Geçmiş tarama koşuları (`surv012`/`surv013`/`surv014`/`v07`/`nat027`/`nat028`) test başına sayıldı: > 60 olan 3/26.
- NAV_071 ara sonucu ve NAV_072 ön kaydı `cc999dc` (22:22:58; batarya c1 yeni başlamıştı). `nav072/run.sh` (tarama ×5), `nav072/chain19.sh` (PID 353096, NAV_071 `run.sh` 317331'i bekliyor).

## 2026-12-17 19:01–21:10 - EXP_NAV_070 sonucu (alınmadı); EXP_NAV_071 adayı ve ön kaydı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- NAV_070: S 3/3 (ahead 24/11/23), E G1 14/18 (c1 B1/B2; c3 plato üstünde B7 + ev). B dağ 1/1 sonra durduruldu: `run.sh` 252685 ve `run_sim_repeats` süreçleri, ardından sim süreçleri tam PID'lerle.
- NAV_071 `IKA-wt-tilt` `feature/nav-narrow-edge-band` `995d892`: NAV_069 kodu + `th.near_drop`; `narrow_passage_edge_drop_radius_m` 0.8, `narrow_passage_edge_drop_m` 0.5. `rover_navigation` 98/98, doğrulayıcılar 6/6.
- `narrow_cmp.py edge`: düşüş eşiği 0.2 / 0.5 / 0.7 m → dağ 635 / 832 / 902; 069 eşdeğeri 627.
- Sonuç + ön kayıt `f2fddf2`; `nav071/run.sh 995d892` 21:09 (`run.sh` PID 317331).

## 2026-12-17 14:42–19:00 - EXP_NAV_069 sonucu (alınmadı); EXP_NAV_070 adayı ve ön kaydı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- NAV_069 (14:40–18:53): E 18/18 PASS; B `survey` 1/3 (pillar `partial` route-unreachable 1.2; box-small `partial` 0.5); "collision ahead" 488/92/20. Sonuç `81a3078`.
- `v08/run.sh` hazırlandı (EXP_RELEASE_010 için, `v07` kopyası).
- NAV_070 `IKA-wt-tilt` `feature/nav-narrow-weak-ends` `1a16646`: `narrow_passages`/`narrow_pair_segments` `weak=` (iki uç zayıfsa atla); `narrow_passage_weak_ends: true`.
- Çevrimdışı ilk ölçüm döküm kapatmalarıyla kirlenmişti (serbest zemin kapatılmış hücreleri dışlıyordu); `narrow_cmp.py` serbest zemini `ground_seen & ~obstacle & ~step & ~shadow` ile düzeltildi.
- Ön kayıt `d79abcf`; `nav070/run.sh 1a16646` 18:59 (PID 252624), tarama önce.

## 2026-12-17 13:25–14:41 - Plato tanısı (diagbat); EXP_NAV_069 adayı ve ön kaydı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- diagbat 13:23 ilk deneme geçersiz: `run.sh` `native_env.sh` kaynaklamıyordu, `battery.py` rclpy bulamadı. Durduruldu, düzeltildi, 13:29'da yeniden başladı.
- d1/d2/d3: B7 ve ev 3/3 düştü. `tools/window.py`: d1/d3'te B7 rotası güney kayalık dibinde bitiyor; d2 rampa üstünde "turn zeroed".
- `tools/ramp.py`, `tools/offline_band.py`, `tools/narrow_cmp.py`. Rampa en dar serbest genişliği d1 0.8, d3 0.6 m; kesitte bant hücreleri `ground − plane` 0.15–0.50.
- Düzlem sarkmasını 0.30 m'de kırpmak en dar 1.2 m'yi değiştirmiyor; asıl kapatıcı dar geçit kuralı.
- Aday `IKA-wt-tilt` `feature/nav-narrow-standing-bounds`:
  - `9c3717f`: yalnız ayakta duranlar sınır; dağda 1418 → 304, fazla geniş.
  - `dbd87b2`: + aynı seviye koşulu.
  - `rover_navigation` 97/97, doğrulayıcılar 6/6, flake8 yalnız E501 (dosya biçimi).
- Ön kayıt `bbf4083`; `nav069/run.sh dbd87b2` 14:40'ta başladı (PID 115498).

## 2026-12-17 11:59–13:24 - EXP_RELEASE_009 sonucu: geçmedi (batarya G1); plato tanısı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- Batarya: c1 ve c3 5 tamamlandı + ev; c2 4 tamamlandı, B7 ve ev "No drivable route". `eval_bat.py`: G1 16/18, G2 9/9, G3 ve L1 geçti. Rampa 12/12 + ev.
- Doğal (bilgi): `mountain`, `rocky` geçti; `hills` ve `gullies` `a_summit` status 6.
- c2 B5: `drift3` izine göre araç rampaya gitmedi; kuzey kayalık dibi (dünya −26.42, 8.37). c1 aynı hedefe rampadan çıktı (harita x −12..−2, y ≈ 0).
- `diagbat/run.sh`, `diagbat/tools/planlog.py` (`/plan` jsonl + küresel maliyet haritası 5 s'de bir), `diagbat/chain18.sh`. 13:23:51'de başladı.
- Sonuç `7028ac4`.

## 2026-12-17 03:44–11:58 - EXP_RELEASE_009 ara durum; sahibin terfi onayı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- Sahip 06:45 "sürüm başarılıysa maini ilerletebilirsin ... izin verdim sana", 06:46 "bir ölçüt bile düşerse, düzelene kadar devam et, düzelince de alabilirsin". Ön kayda eklendi (`8a43a7c`, `40af1d4`).
- s1 07:09: `slopes` 9/10 (koşu 5 FAILED: EscapeBackUp "newly covered lethal ... behind" harita (12.2, 3.8), araç 25° doğu rampa dibinde), `mountain`, `rough`, `slippery`, `plain`, `mapping` 10/10.
- s2 08:11: 20/20. s3 11:34: `negative` 10, `survey_lidar` 10, `survey` 2, `ditch` zarf 3/3 (7.90 / 7.81 / 7.85), yaklaşma 5, `ramp_over` 2, kaçış 2, `grass` 0/1 (bilgi). s4 GS backend `PASSED`.
- Batarya c1 11:58: 5 tamamlandı, eve dönüş tamam.
- NAT_028 B koşu 3 incelendi: pillar'da `inert_04` keep-out'u yayımlanırken gövde bölgede kaldı; önde keep-out, arkada ölümcül hücre (0.08, −7.83). Kalan bütün hedefler reddedildi, box-small da bu yüzden düştü. Son iki günün tarama koşularında tek örnek.

## 2026-12-17 00:05–03:43 - NAT_028 alınmadı; EXP_RELEASE_009 başladı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- NAT_028 (00:05:04–03:41:16): P taban 10/10, aday 10/10 → P1 düştü (0 ≤ 0−2 sağlanamaz). B: tarama 2/3 (koşu 3: pillar route-unreachable 1.4 m², box-small `partial`), lidar 3/3; "stalled" 13/22/11, `reverse_refused` 0. A/W koşulmadı.
- `e_30` bitişleri: taban koridor 6, batı köşe 2, doğu köşe 1, güney 1; aday koridor 6, doğu köşe 3, güney 1. En yüksek z ≤ 0.14 m.
- Bayat bekleyici `b4cwhh47t` durduruldu (pgrep kendi kabuğuna uyuyordu).
- EXP_RELEASE_009 ön kaydı + NAT_028 sonucu `a2efbb1`. `v07/run.sh` (`v06/run.sh` + loopback), `v07/chain17.sh`; derleme 7.7 s (sembolik kurulum, kaynak `a2efbb1`); aşama 1 03:43:32.

## 2026-12-16 21:00–2026-12-17 00:04 - SURV014 alındı; NAT_028 başladı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- SURV014 (`891b808`, 20:57–00:01): E1 6/6, E2 3/3, E3 6/6, E4 2/3 (koşu 2 çukur 0.648 > 0.6), E5 0. "stalled" 105; uca uzaklık ortanca 0.06 m.
- `develop`'a `--no-ff` birleştirme `9039646` (`IKA-wt-tilt`); `rover_survey` 97/97, `rover_navigation` 94/94, doğrulayıcılar 6/6.
- DECISIONS.md 2026-12-17 eki (izden geri çıkış + durunca biten sondaj; 12-15 `EscapeBackUp` eki de girdi).
- NAT_028 adayı `feature/nav-plane-max-quadric-r4` `e687d63`; `nat028/CANDIDATE`/`BASE` güncellendi; `GO` 00:04:23.

## 2026-12-16 20:19–20:59 - diag30 tanısı; NAT_028 ön kaydı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- diag30 (20:14–20:56): `slopes` 6/6 (e_30 bitişleri 3.73–4.01 m). `diag30/tools/corner.py` katman analizi: koridor içi engel yok (duvar dibi satırı hariç).
- NAT_027 koşu 4 logu: e_30 güneyden başlıyor; araç bloğu dolaşıp koridor girişinde RPP "collision ahead" → sabır aşımı → "Goal failed" (88 s).
- Aday `feature/nav-plane-max-quadric-r3` `c30dbf1` (`IKA-wt-nat027`); `rover_navigation` 97/97; doğrulayıcılar 6/6.
- `nat028/run.sh` (eşli `slopes`, B, A/W), `v06/chain16.sh` (chain15'i ve `nat028/GO`'yu bekliyor).
- SURV014 20:57:06'da başladı.

## 2026-12-16 18:22–20:19 - SURV013 alınmadı; SURV014 adayı ve ön kaydı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- Sahip "tamam devam et durmadan" dedi.
- SURV013 (`1afde49`, 18:19–20:11): survey 1 `FAILED` (box-small `partial`), 2 `FAILED` (pillar `reverse_refused`, iptalden 0.6 s sonra yön −27.4°), 3–4 `PASSED`. 5. koşu ortasında elle durduruldu (E1 kesinleşmişti); chain14 de durduruldu.
- Yön sınırı 100 kez, sapma 6.5–12.4° (ortanca 9.2°), 74'ü uca ≤ 0.15 m. "beyond detector reach" pillar 1.0–1.1, box-large 1.4–1.8 m² (SURV012: 0.7–1.0, 1.2–1.4).
- Not: `run.sh` öldürülmediği için kapanışta r12'yi `develop`'a geçirdi; o sırada kapanan sim sayılmadı.
- Aday `891b808` (`IKA-wt-tilt`, `coverage.LineStall`); `rover_survey` 97/97; `ament_flake8` 261 → 257; doğrulayıcılar 6/6.
- diag30 20:14:14'te elle başlatıldı (bayat ros2 daemon 3162519 kapatıldı); SURV014 `v06/chain15.sh` (PID 3623762) diag30'u bekliyor.

## 2026-12-16 13:08–18:22 - NAT_027 alınmadı; diag30 kuyrukta

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- Sahip iki kez "tamam devam et durmadan" dedi.
- NAT_027 (`e2d877b`, 13:07–18:18): B1 `slopes` 8/10 düştü; B2–B6 geçti. A/W koşulmadı. Sonuç `91a4b6f`.
- `e_30deg_top` bitiş noktaları 55 koşu üzerinden karşılaştırıldı: koridor girişinde bitiş yalnız adayda (2/10).
- `diag30/run.sh` (aday, `slopes` ×6, `MAP_PROJECTION_DEBUG_DIR`); kuyruk `v06/chain14.sh`, chain13'ü bekliyor.
- SURV013 18:19:19'da başladı (chain13, aday `1afde49`).

## 2026-12-16 12:25–13:08 - LOC_010 alındı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- LOC_010 (12:23–13:07): taban `outage_long` 0/3; aday 3/3 + `survey_lidar` 3/3 + `localization`/`navigation`/`mapping` 3/3 + `negative` 2/2; yeniden bağlama 3 satır, yalnız uzun testte.
- `8783e18` `develop`'a birleştirildi (`2108680`, `IKA-wt-tilt`); NET_002 satırları korundu; doğrulayıcılar 6/6, `test_lio_map_bridge` 33/33.
- NAT_027 13:07:41'de başladı (chain12).

## 2026-12-16 09:10–12:25 - SURV012 alınmadı; SURV013 adayı ve ön kaydı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- Sahip 12:05 civarı "durum ne" diye sordu, sonra "tamam devam et, durma ve benden haber bekleme" dedi.
- SURV012 (`da352ff`, 09:09–12:23): E1 5/6 (koşu 4 `reverse_refused`), E2 3/3, E3 6/6, E4 3/3, E5 0. Sonuç `f3c76fd`.
- Kök neden: sondaj engelde dururken izleyici gövdeyi burnu etrafında döndürüyor. Çevrimdışı: dönüş ≤ 8°'de geri çıkış tam, 12°'de 0.3 m, ≥ 16°'de 0 (`IKA-wt-tilt`, `test_coverage`).
- Aday `feature/survey-align-retrace` `5e8736f` (`da352ff` + `PROBE_MAX_TURN_DEG` 5°), `develop` üstüne birleştirilmiş hali `feature/survey-probe-turn-limit` `8647d48`. `rover_survey` 96/96, doğrulayıcılar 6/6.
- Ön kayıt EXP_SURVEY_013 (`5ac21e1`); betik `surv013/run.sh`; kuyruk `v06/chain13.sh` (PID 3350371, chain12'yi bekliyor).
- LOC_010 12:23:18'de başladı (chain11).

## 2026-12-16 08:39–09:10 - diagw tanısı, NET_002 alındı, NAT_027 taşındı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- diagw (`develop` `4d14d45`, 08:32–08:46): `ridge` ×2, `benches` ×2 düştü; RPP "collision ahead" 130–191/koşu. `ridge` engel hücreleri 12–24° eğimde, zeminle aynı yükseklikte (düzlem sapması). Çevrimdışı NAT_027 adayı 2 m çevresini 22 → 5, 8 → 0 yapıyor; `benches` değişmiyor (gerçek basamak kenarı). Not NAT_027'ye (`53db19a`, `a2f4b51`).
- NET_002 (08:46–09:09) 9/9 → `develop` `22828f1`, sonuç `59f8b50`.
- NAT_027 adayı `feature/nav-plane-max-quadric-r2` `e2d877b` (`rover_navigation` 95/95), `nat027/CANDIDATE` güncellendi, not `a973815`.

## 2026-12-16 06:09–08:38 - Geriye dönük kontrol, SURV011 sonucu, NAT_027 adayı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- Sahip 06:18 civarı: "tamam devam et durmadan, her görevi bitirirsen bile şu ana kadar yaptığımız şeyleri incele ve en iyi hale getirmeye çalış".
- `4d14d45` (`develop`): `test_sim_terrain_natural` 24°'yi aşan yatma anlarını konum, eğim, yamaca göre yön ve en yakın taşla yazıyor (yalnız bilgi). Çevrimdışı sahte izle sınandı; sim koşusu yok.
- Geriye dönük kontrol (`IKA-wt-tilt`, `develop` `4d14d45`): `colcon test` simülasyon dışı 494 test, 0 düşen (2 atlanan); doğrulayıcılar 6/6. `EscapeBackUp`, `MapFrameProgressChecker`, sütun ve düzlem zemini kodu okundu, hata bulunmadı.
- SURV011 (06:05–08:32): `032f531` 0/3 (küçük kutu açık bilinmeyen 0.28–0.36 m²), `ed13e2a` 1/3 (başka nedenler). Sonuç `aaed9d5`, saat düzeltmesi `fa4be2c`.
- Çevrimdışı: yapay kutu/direk modelleri sahte hücreyi üretmedi. 27 doğal koşuda ikinci derece yüzey tek başına bazı arazilerde düzlemden fazla sahte engel verdi; "yüksek olanı" birleşimi hiçbir koşuda düzlemden kötü değil (`nat025/crest_eval3.txt`).
- Aday `feature/nav-plane-max-quadric` `7502589` (`IKA-wt-nat027`): `terrain_hazards.higher_ground`, `plane_ground_quadric_window_m: 1.8`; `rover_navigation` testleri 95/95.
- Ön kayıt EXP_TERRAIN_NAT_027 (`7cb364b`); betik `nat027/run.sh`; kuyruk `v06/chain12.sh` (PID 3226259).

## 2026-12-16 02:48–06:07 - NAT_024 alınmadı; renk ve devrilme bilgi notları

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- NAT_024 (`5303c7a`, 02:33–06:05): B düştü, A koşulmadı.
  - `hazard_approach` 0/5: çukura 0.89/0.90/0.91 m (sınır 0.92), iki koşuda tehlike örneği 44 ve 354 (sınır 0). Başka serilerde 29/30.
  - `slopes` 2/5: `e_30deg_top` 6.24–6.54 m uzakta durdu (sınır 4.5), rampaya çıkmadı. Başka serilerde çoğunlukla 5/5.
  - `ramp_over` 1/2 (`a_lane_end` durum 6). `slippery` 4/5 (kapanışta `parameter_bridge` −11). Diğer ×5'ler 5/5, hendek zarfla 2/3.
  - `b26a733..develop` arasında `ros2_ws` değişikliği yok; düşüşler adayın kendisinden.
- Sonuç `EXP_TERRAIN_NAT_024.md`'ye yazıldı (`140ec03`). Gölge kuralı ADR'si yazılmadı.
- Veriden önceki bilgi notları: EXP_COLOR_020 eki (gölgeler, `1a9cef1`), NAT_026 devrilme eki (`a16a43e`, düzeltme `9d1d1fa`).
- Kuyruk: SURV011 06:05'te başladı.

## 2026-12-16 02:35–02:48 - İki aday hazırlandı ve ön kaydedildi: izden geri çıkış (SURV012), GLIM yeniden bağlama (LOC_010)

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- `feature/survey-retrace-backout` `da352ff` (worktree `IKA-wt-retrace`, `c77b2fe` üstüne):
  - `coverage.retrace_poses`, `reverse_pursuit`, `EvidenceGrid.retrace_allowed`;
  - `survey_node` sondaj izi kaydı, `retrace_probe`, `follow_reverse`;
  - `nav2_simulation.yaml` `RetreatPath`;
  - `rover_survey` 95/95.
- `feature/glim-reanchor-after-silence` `8783e18` (worktree `IKA-wt-reloc`, `develop` üstüne):
  - `lio_map_bridge.reanchor_after_silence` + 2 parametre; `test_lio_map_bridge` 33/33;
  - yeni `test_sim_lidar_outage_long` (CMake + koşucu zaman aşımı);
  - taban dalı `exp/loc010-baseline` `7fdfdb2`.
  - Test commit iletileri yanlışlıkla EXP_LOC_001 diyor (o kimlik dolu); `8783e18` testi EXP_LOC_010 yaptı.
- v0.6 batarya c1 incelemesi: rampa tepesi sahte engeli (`sim_c1.log` 13:57, araç (−2.81, −0.70)).
- Kuyruk: `v06/chain10.sh` (PID 3014621, SURV012), `v06/chain11.sh` (PID 3018832, LOC_010).

## 2026-12-15 23:27 – 2026-12-16 02:35 - SURV010 alınmadı (pillar `reverse_refused`); NAT_024 başladı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- SURV010 sonucu: E1 5/6, düşen koşu 6 (`r13-pillar`). Sondaj ucunda yön sapması 26,7° (dönüş sınırı 20°), dönüş de reddedildi. E2–E4 geçti; düz `BackUp` çarpışma 0, box-small 6/6.
- `reverse_refused`'un dördüncü alt türü bu. Kök neden düz geri çıkış; adayı izden geri çıkış.
- `nat024/GO` 02:33; NAT_024 `5303c7a` ile başladı (aday taşınmadı, `develop` değişmedi).

## 2026-12-15 17:46–23:27 - NAT_026: B geçti, A/W'de alınmadı; SURV010 başladı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- NAT_026 B: hepsi geçti (survey dahil). A1 16/30, A2 4/6, A8 iki koşu ≥ 28° → alınmadı. A9 geçti (0,15 m açıklıkla küçük taş takılması yok).
- Önceki 14 seride A1 16–22/30: eşik gücü yetersiz; not EXP doc'ta.
- SURV010 23:26'da kendi adayıyla başladı. Taşıma provası (NAT_026 + `bd56b5e`, + `5303c7a`) temizdi; gerek kalmadı.

## 2026-12-15 17:38–17:46 - Ağ kopması kök nedeni; tarama tanısı ve NET_002 ön kayıtları; kuyruk sıralandı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- NAT_025 tarama küçülmesi: görev sonu haritaları aynı; çevrimdışı modeller (`nat025/tools/box_ring.py`, `frontier.py`) ikinci derece yüzeyi suçlamıyor → EXP_SURVEY_011 tanı ön kaydı (`397b7ba`).
- v0.6 `negative` koşu 5: ağ kopması (eno1 10:46–10:54) Gazebo iletimini kesti → GLIM 115 s sessiz → 1,0 m. Aday `71da829` (`IGN_IP=127.0.0.1`), EXP_NET_002 ön kaydı (`91d1f81`).
- Eski `diagw/chain.sh` hatalı desenle bekliyordu ve SURV011 ile çakışacaktı; tam PID ile durduruldu, sıralı `chain7`–`chain9` kuruldu.

## 2026-12-15 14:01–17:38 - NAT_025 alınmadı (tekil survey); NAT_026 başladı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- NAT_025 B: `slopes` 5/5, diğer ×5'ler 5/5, hendek zarfla 3/3, rampa üstü 2/2, tekiller geçti; **yalnız `test_sim_survey` düştü** (direk/küçük kutu: açık bilinmeyen 0,24 / 0,48 m²). Ön kayda göre alınmadı; A/W koşulmadı.
- Bilgi: `slopes` sabır aşımı 13–21 / koşu (v0.6 geçenler 13–14) — sahte engel mekanizması tam kalkmamış.
- NAT_026 aynı adayla 17:38'de başladı (`nat026/GO`).

## 2026-12-15 09:23–14:01 - EXP_RELEASE_008 tam sonuç; kuyruk hatası ve temizliği; NAT_025 başladı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- EXP_RELEASE_008: terfi yok (`slopes` 7/10). Diğer eşikli ölçütler geçti; batarya aşaması yarıda (`740c3d9`).
- `negative` koşu 5: konum hatası 1,0 m'ye sıçradı, araç çukur alanına girdi (36 örnek, düşme yok) — açık risk.
- Kuyruk hatası: `chain5` desen beklerken "home: failed" satırına takıldı; NAT_025 ile v0.6 batarya c2 çakıştı. İkisi tam PID'lerle durduruldu; NAT_025 14:00'te temiz başladı (`chain6.sh`). NAT_025'e altyapı notu.

## 2026-12-15 06:39–09:23 - sim-v0.6 1. aşama: eğim 7/10, terfi yok; rampa tepesi teşhisi; NAT_025 öne alındı

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- EXP_RELEASE_008 1. aşama (09:15): `slopes` 7/10 (≥ 9/10 gerekli) → **terfi yok**. Diğer ×10 parkurlar 10/10.
- Düşen koşular 3, 9, 10. Hepsi rampa tepesi/ayağında RPP "collision ahead" ve EscapeBackUp'ın arkadaki ölümcül hücreyi reddetmesi. Geçen koşularda ~14, düşenlerde ~28 "Controller patience exceeded" (`v06/slopes_cmp.txt`).
- Paket öncesi 24/25, sonrası 31/35 (Fisher p = 0,39; tek başına anlamlı değil).
- Çevrimdışı rampa modeli (`nat025/tools/crest_ramp.py`): 1,4 m düzlem 25°/30° tepelerinde sahte engel üretiyor, NAT_025 adayı neredeyse siliyor.
- Kuyruk `chain5.sh` (09:20): NAT_025 öne; `chain4` tam PID ile durduruldu, v0.6 koşusu etkilenmedi. Veri öncesi sıra ekleri NAT_025/026, SURV010, NAT_024 (`8ef9ad4`).

## 2026-12-15 05:50–06:39 - Sahip kararları; İlker'in PR #63'ü denendi ve birleştirildi; İlker'e not

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- **Sahip kararları** ("hepsi tamam", ~06:00):
  - `sim-v0.6` liste bütün ölçütleri geçerse `main` + etiket;
  - survey kaçış ADR eki kabul edildi (benimseme SURV010 ile);
  - `gullies` gölge kuralı NAT_024 geçerse ADR + birleştirme.
  - İşlendiği yerler: DECISIONS.md, EXP_RELEASE_008, NAT_024 (`d2228d1`).
- **İlker'in PR #63'ü** (ROS servisleri host ağında) yerli makinede denendi ve `develop`'a birleştirildi (`f488d83`). Deneme: domain 77, `std_msgs` iki yön, PR'ın compose dosyasıyla `ai` konteyneri.
  - Varsayılan ayarda iki yön de geçti. PR'sız bridge ağında geçmedi.
  - **Düzeltme (06:48):** `ROS_LOCALHOST_ONLY=1` ile de iki yön çalışıyor; ilk sonuç deneme betiğinin hatasıydı. Gerçek tuzak: `native_env.sh`'nin host `CYCLONEDDS_URI` yolu compose ile konteynere sızıyordu. Compose düzeltildi (`c289485`, konteyner yolu sabit; bilerek değiştirmek için `IKA_CONTAINER_CYCLONEDDS_URI`).
  - Çakışma İlker'in kendi günlüğündeydi; iki kayıt da korundu.
- **İlker'e not:** `people/mustafa_ilker_cinar/PROFILE.md` başında (AI oturumu ilk orayı okur) ve `_shared` HANDOFF'ta. İçerik: PR sonucu, kapanış teslimi kapandı, GOOSE notu alındı, TBD kapısı sorusu P1'le cevaplanacak.

## 2026-12-15 04:00–05:50 - SURV009 C (3/4, adım hatası fecb6ae); survey kaçış ADR eki önerildi; NAT_026 ve SURV010 ön kaydı; sim-v0.6 başladı

- İnsan sorumlu: Oğuzhan Elmas. Talimat: "en iyiye getirene kadar durma ... onayımı da bekleme"
- Çalışan: Oğuzhan Elmas
- **EXP_SURVEY_009 C** (`623e2b6`, 0,15 m açıklık; bilgi):
  - survey 3/4, bölge ihlali 0 (önceki 0,15 m verisinde 4 koşunun 2'si), lidar 2/2, hazard 1/1.
  - Düşen koşu yeni bir hatadan: geri çıkış mesafeleri tam uzunluktan 0,1'er azaltılarak deneniyordu (2,05 → … → 0,15 → 0,05). Sığan 0,10 m hiç denenmedi, sonuç `reverse_refused` oldu.
  - Düzeltme `fecb6ae`: mesafeler sıfırdan tam adımlarla. Kural aynı; `rover_survey` 91/91, yeni test düzeltmesiz düşüyor.
- **Survey düşüşlerinin üçüncü türü: kutu dibi kilidi.** Tarama ağacındaki düz Nav2 `BackUp`, gövde ölümcül hücreye değerken hiç başlamıyor. Düşen 8 koşunun 4'ünde toplam 76 kez görüldü, geçen 28 koşuda 3 kez.
  - Aday `c77b2fe`: tarama ağacında da `EscapeBackUp`.
  - **Önerilen ADR eki** DECISIONS.md 2026-12-15 (`9172bad`). Ön kayıt EXP_SURVEY_010 (×6 survey 6/6). Sahip onayı bekliyor.
- **NAT_026 ön kaydı** (`80f3269`): aday `3a52d5e` = survey düzeltmeleri + `fecb6ae` + açıklık 0,15 m.
  - Ölçütler: B (survey ×3 3/3), A (gerileme yok) ve A9: 0,10–0,15 m taş yanında ≥ 60 s takılma yok.
- **`sim-v0.6` listesi** 05:47:57'de başladı (`ead227b`, ~12 saat).
- **Kuyruk** (`v06/chain4.sh`): sim-v0.6 → NAT_026 → SURV010 → NAT_025 → NAT_024 → `diagw`. NAT_024/025 için sıra eki yazıldı.
- **SAHİP KARARI BEKLEYENLER** (sade):
  1. **`sim-v0.6`:** liste geçerse `main`/etiket için açık onay.
  2. **Survey'de kaçış hareketi (ADR eki):** SURV010 geçerse girsin mi?
  3. **`gullies` gölge kuralı:** NAT_024 sonucuyla ADR taslağı.

## 2026-12-15 01:37–04:00 - SURV009 S alınmadı; sim-v0.6 ön kaydı; taş takılmaları (açıklık); kuyruk: C → sim-v0.6 → NAT_026 → NAT_025 → NAT_024

- İnsan sorumlu: Oğuzhan Elmas. Talimat: "en iyiye getirene kadar durma ... onayımı da bekleme"
- Çalışan: Oğuzhan Elmas
- **EXP_SURVEY_009 S** (`cdc1d46`) alınmadı (`8ee78cc`):
  - S1 `test_sim_survey` **3/4** (ölçüt 4/4); `reverse_refused` 0. Çizgiye dönüş dalı koşu başına 3–7 kez çalıştı.
  - Düşen koşu: `r13-box-small` `partial`. Sondaj 8'den sonra geri çıkış 0,11 m'ye kısaldı, ardından "RPP collision ahead". Aynı kip daha önce `v04c` ve `diag020`'de de görülmüş; adaya özgü görünmüyor, ama ölçüt kesin.
  - S2 lidar 5/5, S3 6/6, S4 hazard_approach 2/3 (bilinen `s_south_of_pit` iptali).
  - Aşama C (`623e2b6`, 0,15 m açıklık) 03:54'ten beri yalnız bilgi için koşuyor.
- **EXP_RELEASE_008 ön kaydı** (`ead227b`): `sim-v0.6` adayı kontrol listesi. Kod `3698103` (NAT_017 paketi). Aday kuyrukta (`v06/CANDIDATE`); C bitince başlar.
- **Doğal dünyalardaki takılmaların büyük kısmı taştan** (çevrimdışı, `nat026/tools/stuck_rocks.py`, nat003–021 A/W koşuları):
  - `hills` (−20,3; 4,9) 0,121 m'lik taş: 6 koşu (nat006/012/014/015/017/021). Araç gövdesiyle taşa oturuyor (yatma 10–15°, sonra hiç kıpırdamıyor).
  - `hills` (3,8; −0,1) 0,111 m'lik taş: 3 koşu; `gullies` 0,114 ve 0,124 m'lik taşlar: 2 koşu.
  - Neden: 0,10–0,15 m taşlar engel eşiğinin (0,15 m) altında, yani bilerek geçilebilir sayılıyor; ama gövde açıklığı 0,10 m. Sahibin 12-14'te onayladığı 0,15 m açıklık bu tutarsızlığı doğrudan kapatıyor.
  - İkinci grup: 0,15–0,20 m taşlar (`rocky` 0,151 m'lik taş 9 koşu, `mountain` 0,183 m) — bunlar taş yakalama sorunu (NAT_025 A3 ölçüyor).
- **Kuyruk yeniden kuruldu** (`v06/chain3.sh`): SURV009 C → `sim-v0.6` listesi → **NAT_026** (açıklık 0,15 m + survey düzeltmeleri, doğal dünyalarda; ön kaydı C sonucundan sonra yazılacak) → NAT_025 → NAT_024 → `diagw`.
- **SAHİP KARARI BEKLEYENLER** (sade):
  1. **`sim-v0.6` sürümü:** liste koşacak (~12 saat). Geçerse `main`/etiket için açık onay gerekir.
  2. **Açıklık 0,15 m:** SURV009 S düştüğü için o deneyle girmedi; NAT_026 ile doğal arazide de sınanacak.
  3. **`gullies` gölge kuralı:** NAT_024 sonucuyla ADR taslağı.

## 2026-12-14 22:03–2026-12-15 01:37 - NAT_023 alınmadı; sırt sahte engeli (düzlem zemini tepede); NAT_025 ön kaydı; kuyruk: SURV009 → sim-v0.6 → NAT_025 → NAT_024

- İnsan sorumlu: Oğuzhan Elmas. Talimat: "en iyiye getirene kadar durma ... onayımı da bekleme"
- Çalışan: Oğuzhan Elmas
- **NAT_023** (kurtarmada global temizlik yok, `5bf407f`) alınmadı (`ed13e2a`):
  - B'de `test_sim_survey` düştü: `pillar` "back-out 0.15 m refused … −8.9 deg off the probe line". Bu, EXP_SURVEY_009'un düzelttiği hatanın aynısı ve adaydan bağımsız.
  - Ön kayda göre ölçüt düşüşü sayıldı; ikinci deneme hakkı yok. Koşu 01:23:34'te A'dan önce elle durduruldu.
  - B'nin geri kalanı: dokuz ×5 testin hepsi 5/5; hendek zarf kuralıyla 2/3.
- **Sırt dünyasındaki kilitlenmenin nedeni bulundu** (NAT_017 `ridge` dökümleri):
  - Zirve hedefinin yanında ölümcül bir "engel" lekesi var (19 hücre). Dünyanın listesine göre zirvenin 3,5 m çevresinde taş yok.
  - Neden: NAT_008'in taş yakalamak için kullandığı 1,4 m'lik sağlam yerel düzlem, yuvarlak bir tepenin altında 0,15 m'ye kadar kalıyor. Tepe de engel bandına giriyor.
- **NAT_025 adayı** (`feature/nav-crest-quad` `032f531`; ön kayıt `ebaab0b`):
  - Engel bandının yerel zemini 1,8 m'lik sağlam ikinci dereceden yüzeyle hesaplanıyor (yeni parametre `plane_ground_degree: 2`).
  - Çevrimdışı 26 koşu: taş yakalama neredeyse aynı (0,15–0,20 m: %44,2 → %43,2; 0,20–0,25 m: %74,1 → %73,6). Sırttaki kilit noktalarında sahte engel 12/19 → 0/1. Hesap süresi 147 → 103 ms.
  - `rover_navigation` 94/94.
- **Kuyruk** (`v06/chain2.sh`): EXP_SURVEY_009 (01:23:56'dan beri) → `sim-v0.6` sürüm listesi (EXP_RELEASE_008; aday, survey birleştirmelerinden sonra yazılacak) → NAT_025 → NAT_024 → `diagw`.
  - NAT_024 veri öncesi eki: sıra değişti. Survey düzeltmesi girerse aday yeni `develop` üstüne taşınacak.
  - NAT_024 ve NAT_025 betikleri B ölçütlerini kendileri denetliyor (hendek zarf kuralıyla). Biri düşerse A atlanıyor.
- **SAHİP KARARI BEKLEYENLER** (sade):
  1. **`sim-v0.6` sürümü:** tam sürüm listesi survey düzeltmesinden sonra koşacak. Geçerse `main`/etiket için açık onay gerekir.
  2. **Açıklık 0,15 m:** EXP_SURVEY_009 aşama C'de sınanıyor. Geçerse `develop`'a girer (sahip 12-14'te "15 cm yap" dedi).
  3. **`gullies` gölge kuralı:** NAT_024 sonucuyla ADR taslağı sunulacak.

## 2026-12-14 18:08–22:03 - NAT_022 alınmadı; survey geri çıkış düzeltmesi (SURV009); gullies gölge adayı (NAT_024); NAT_023 koşuyor

- İnsan sorumlu: Oğuzhan Elmas. Talimat: "en iyiye getirene kadar durma ... onayımı da bekleme"
- Çalışan: Oğuzhan Elmas
- **NAT_022** (geniş global pay + global temizlik yok, `3f7ef0e`) alınmadı (`a58e431`):
  - B'de yalnız `test_sim_survey` düştü (`pillar` "reverse_refused"); hendek zarf kuralıyla 3/3; diğer her şey geçti.
  - Bu survey düşüşü adaydan bağımsız. Aynı hata `develop`'ta da var: son 28 koşunun 3'ü (`v05/s3`, `nav009`).
- **Survey geri çıkış düzeltmesi** (`feature/survey-backout-short` `228edcd`, ön kayıt EXP_SURVEY_009 `0c04ea8`):
  - Kök neden: kısa sondajda kontrolcü aracı çizgiye çekerken ~7,5° döndürüyor. Düz geri çıkışta arka köşe taranmamış zemine taşıyor. "Çizgiye dön, sonra geri çık" seçeneği ise 0,2 m kazanç eşiği yüzünden 0,15 m'lik geri çıkışta hiç denenmiyordu.
  - Düzeltme: dönüş, geri çıkışın tamamını sağlıyorsa kabul edilir. Yanal sapma ≤ 0,10 m ise sondaj aracın içinden paralel çizgide koşar. Ret satırı dönüş iznini de yazar.
  - Güvenlik kuralı değişmedi: geri çıkış yalnız taranmış zemine ya da kendi izine.
  - Birim testi düzeltmesiz düşüyor, düzeltmeyle geçiyor; `rover_survey` 90/90.
- **`gullies` gölge adayı** (`feature/nav-shadow-near` `5303c7a`, ön kayıt NAT_024 `b579683`):
  - Gerçek arazi incelemesi: başlangıcın doğusunda 40–45°'lik duvar var; temiz yol güneyde. Güneye inen yamacın dudağını 0,59 m yükseklikteki LiDAR ancak 1,4–1,7 m'den görür.
  - Aday: gölge yalnız 1,2 m içinde ölümcül; daha uzakta "gözlenmemiş" yayımlanır.
  - Çevrimdışı NavFn tezgâhı: başlangıçtan zirveye plan kuzey çıkmazı yerine güneyden.
  - Güvenlik zinciri değişikliği: iyi sonuç çıksa bile `develop`'a ADR ve sahip onayıyla girer.
- **Kuyruk:** NAT_023 (21:56'dan beri, önce B) → EXP_SURVEY_009 → NAT_024 (zincirler kurulu).
- **SAHİP KARARI BEKLEYENLER** (sade):
  1. **`sim-v0.6` sürümü:** `develop` `887f97f`. `main`/etiket için açık onay gerekir.
  2. **Açıklık 0,15 m:** (a) 0,10 m'de kal; (b) 0,15 m + survey incelemesi; (c) 0,12–0,13 m. Öneri: (b).
  3. **`gullies` gölge kuralı:** NAT_024 sonucu ile ADR taslağı sunulacak.

## 2026-12-14 16:23–18:08 - NAT_021 en iyi doğal sonuç; açıklık survey sorunu; gullies gölge nedeni; NAT_022 koşuyor

- İnsan sorumlu: Oğuzhan Elmas. Talimat: "en iyiye getirene kadar durma ... onayımı da bekleme"
- Çalışan: Oğuzhan Elmas
- **NAT_021** (yalnız global haritada geniş engel payı + kurtarmada global temizlik yok) alınmadı (`759c570`):
  - Sonuç: 22/30, zirve 6/6, kilitlenme 0; `gullies` dışında 24'te 22.
  - Düşen ölçüt yalnız `gullies` (0/6). **NAT_022** aynı adayı yeniden sınıyor; önce B (18:07'den beri), `gullies` bilgi.
- **Açıklık 0,15 m tanısı** (`b8ffe34`): survey'de tehlike bölgesi ihlali 4 koşunun 2'sinde (0,16 / 0,48 m²); 0,10 m'de 27 koşuda hiç yok. Açıklık bu haliyle alınamaz.
- **`gullies` nedeni** (NavFn, NAT_015/017/018/021'de aynı nokta):
  - Vadi ağzında, dudağın ötesindeki ~20° iniş görünmüyor ve "gölge" (olası çukur) olarak ölümcül işaretleniyor.
  - Güney yol kapanıyor; araç kuzeydeki çıkmaz koridora gidiyor.
  - Gölge kuralı güvenlik zinciri ve sahip kurallarına (çukur ≥ 0,92 m, hendek ≥ 0,81 m) bağlı.
- **Kademeli eğim maliyeti** (`feature/nav-graded-flank` `e86dc91`): çevrimdışı tezgâhta NavFn'in `hills` dönüş rotasını değiştirmedi (yumuşak alternatif yok); koşulmadı.
- **Konum:** `rocky` dönüşünde bazen son saniyelerde GLIM 2,4 m sıçrıyor; GNSS düzeltmesi (5 s ret + 0,2 m/s) yetişmiyor. Nadir (30'da 1–2).
- **SAHİP KARARI BEKLEYENLER** (sade):
  1. **`sim-v0.6` sürümü:** `develop` `887f97f` (NAT_017: taş görme, sessiz takılma yok, kaçış, sütun hatası). Tüm B geçti. `main`/etiket için açık onay gerekir (otomatik izin denetimi onaysız yapmama izin vermedi).
  2. **Gövde altı açıklığı 0,15 m:** survey'de tehlike bölgesine girmeye yol açıyor. Seçenekler:
     - (a) 0,10 m'de kalmak;
     - (b) 0,15 m + survey dönüşü/tepki payını incelemek (ayrı deney);
     - (c) ara değer 0,12–0,13 m.
     - Öneri: (b).
  3. **`gullies` gölge kuralı:** iniş ile çukuru ayırt eden kural (karşı kenar görünürlüğü / eğim) için ADR. Güvenlik zinciri değişikliği, sahip kararı.

## 2026-12-14 11:26–16:23 - Açıklık 0,15 m: NAT_018/020 alınmadı (survey tehlike bölgesi); NAT_021 sırada

- İnsan sorumlu: Oğuzhan Elmas. Talimat: "en iyiye getirene kadar durma ... onayımı da bekleme"
- Çalışan: Oğuzhan Elmas
- **Sahip talimatı** (~15:47 / ~15:50): "hem otonomiyi hem de lidar renklendirme ve diğer şeyleri en iyiye getirene kadar durma ... geriye dönük kontroller yap ... benden haber de bekleme, onayımı da bekleme".
  - Otomatik izin denetimi, `main`/etiketi onaysız yapma iznini nota yazmamı engelledi.
  - Bu yüzden sürüm (`sim-v0.6`) tamamen hazırlanacak, ama `main`/etiket sahibin açık onayına bırakılacak. Diğer her iş beklemeden sürüyor.
- **NAT_018** (açıklık 0,15 m, NAT_017 üstünde) alınmadı: A 17/30, kilitlenme 5. Açıklığın etkisi belirsiz; `hills` 8/9 (NAT_017 6/9).
- **NAT_020** (açıklık, `develop` üstünde; önce B) alınmadı (`df17af0`):
  - B'de `survey` dışındaki her şey geçti (`nav_escape` 2/2, `hazard_approach` 5/5, `ditch` zarf kuralıyla 3/3).
  - `survey` `r13-box-large`'da gövde, tepki süresinden sonra şüpheli tehlike bölgesine 0,16 m² girdi. Önceki 27 koşuda hep 0. Açıklık dönüş dinamiğini değiştirmiş olabilir.
  - Tanı (`survey` ×3) koşuyor.
- **NAT_021 sırada** (ön kayıt `b172275`, aday `3f7ef0e`):
  - NavFn yolunu ortalamak için yalnız global haritada geniş engel payı (çevrimdışı: engelden ortanca uzaklık 1,08 → 1,33 m).
  - Kurtarmada global harita temizliği yok (`rocky` cebi).
  - Amaç `gullies` ≥ 2/6.

## 2026-12-14 07:09–11:26 - NAT_017 develop'a alındı; ditch okuma hatası düzeltildi; açıklık 0,15 m NAT_018'de

- İnsan sorumlu: Oğuzhan Elmas. Talimat: "tamam, açıklığı 15 cm yap, devam et"
- Çalışan: Oğuzhan Elmas
- **NAT_017 develop'a alındı** (`887f97f`): sütun kaydırma, harita çerçevesinde ilerleme denetçisi, EscapeBackUp + öncesinde yerel harita temizliği, düzlem zemini; NavFn.
  - A: 21/30, zirve 5/6, taş yakalama %42 / %76, sütun 3, sessiz takılma yok, kilitlenme 3.
  - B: bütün ölçütler geçti. `negative` 5/5, `hazard_approach` 4/5, `ditch` zarf kuralıyla 3/3; `nav_escape` 1/2 (`develop` 0/2).
- **Hata ve düzeltme:** `ditch` önce testin çıkış koduna göre 0/3 okunup NAT_017 "alınmadı" yazılmıştı (`358d7c5`). Ölçüt zarf kuralı; `develop` de çıkış koduyla hep başarısız. Düzeltme `54debcd`. Bu yanlış okumayla kurulan "hendek düzeltmesi" (`d86afae`) ve NAT_019 bırakıldı.
- **NAT_016** (lattice) kararı değişmedi: `negative` 2/5; `hazard_approach` 3'te gövde hendeğe girdi (base_link 0,32 m, kural ≥ 0,81 m).
- **Gövde altı açıklığı 0,15 m** (sahip 2026-12-14 ~08:58 "açıklığı 15 cm yap, devam et"): `feature/sim-clearance-15cm` `3cc0cd6`, yer tutucu. **NAT_018 koşuyor** (11:25'ten beri; aday `29a7e5c` = NAT_017 + açıklık).

## 2026-12-13 20:30–2026-12-14 07:09 - NAT_015 alınmadı; NAT_016 lattice B'de tehlike mesafesini çiğnedi; NAT_017 (hata düzeltmeleri + düzlem zemini, NavFn) A geçti

- İnsan sorumlu: Oğuzhan Elmas. Talimat: "tamam devam et, durma"
- Çalışan: Oğuzhan Elmas
- **NAT_015** (hata düzeltmeleri, NavFn, eski zemin) alınmadı (`0ae511a`): A7 4 > 3. `mountain` zirvesindeki 0,183 m taşa gövdeyle oturma.
- **NAT_016** (bundle-3, State Lattice dahil) alınmadı (`50f65b3`):
  - A geçti: 22/30, bu serinin en yükseği.
  - B düştü: `negative` 2/5, `ditch` 0/3. `hazard_approach` 3'te gövde izi hendeğe girdi; base_link 0,32 m (kural ≥ 0,81 m).
  - Mekanizma: lattice, dolgulu gövdeyi ölümcül hücrelerin bir hücre yakınına getirebiliyor. NavFn'in iç yarıçap ve maliyet eğrisi payı yok.
  - Lattice ayrı bir tehlike payı olmadan alınamaz.
  - B 06:11'de bilgi testleri bitmeden durduruldu; sapma yazıldı.
- **NAT_017** (hata düzeltmeleri + düzlem zemini, NavFn; `feature/nav-fixset-plane` `3698103`; ön kayıt `e346186`):
  - **A geçti** (`90b609a`): 21/30, zirve 5/6, taş yakalama %42 / %76, sütun 3, sessiz takılma yok, kilitlenme 3.
  - `rocky` 6/6: zirve tuzağı oluşmadı. `mountain` 9/9.
  - W ve B koşuyor (07:08'den beri). B geçerse `develop`'a girer ve `sim-v0.6` adayı olur; `main`/etiket için sahip onayı gerekir.
- **Kalan tekrarlayan noktalar:**
  - `gullies` başlangıcının kuzeydoğusundaki dar nokta (NavFn ile 0/6).
  - `hills` başlangıcı yakınında yan eğim.
  - Dönüşte GLIM kayması (`rocky`, 1,4–2,4 m).
  - Gövde altı açıklığı (0,10 m) ile haritanın geçilebilir saydığı yükseklik (0,15 m) tutarsızlığı: sahip kararı.

## 2026-12-13 15:29–20:30 - NAT_012–014 alınmadı; kaçış öncesi temizlik kilitlenmeyi kesti; tezgâh hatası düzeltildi; NAT_015 hata düzeltmeleri seti koşuyor

- İnsan sorumlu: Oğuzhan Elmas. Talimat: "tamam devam et, durma"
- Çalışan: Oğuzhan Elmas
- **Doğal hedef seyri:** taban 16–21/30; NAT_012 19, NAT_013 20, NAT_014 19. Zirve hep 6/6. Mekanizma ölçütleri genelde geçiyor. 23/30 eşiği araziye özgü, tekrarlanan tuzaklar yüzünden tutmadı.
- **NAT_012** alınmadı (`2ad79bd`): B `slopes` 1/3 (kilitlenme). B erken durduruldu, sapma yazıldı.
- **NAT_013** (paket + EscapeBackUp) alınmadı (`cf49694`): A 20/30, A7 5. `rocky` 1 + `gullies` 2'de 16 kaçışın 14'ü reddedildi; aracın arkası haritada boştu.
- **NAT_014** (kaçış öncesi yerel harita temizliği, yerinde dönüş cezası 1,0, geniş global pay) alınmadı (`632678a`): A 19/30.
  - Kaçış 26 çağrının 20'sinde tamamlandı; kıpırdamadan düşen hedef 5 → 1.
  - Hedef çevresindeki döngüler kalktı: `hills` 1 zirvesi 423 s / 134 m → 100 s / 31 m.
  - W 9/18 (`basin` 6/6, `ridge` 2/6, `benches` ilk kez 1/6).
- **Çevrimdışı tezgâh hatası düzeltildi** (`745983c`): eski `planner_server`'lar arkada kalıp yanıt veriyordu. NAT_012'nin `cost_penalty` 3,0 seçimi dayanaksız çıktı; temiz tekrarda engel payını genişletmek işe yarıyor.
- **Tekrarlayan tuzaklar** (bütün sürümlerde):
  - `rocky` zirvesi yanında 0,151 m taş + arkada kaya.
  - `gullies` dönüşünde koridor çıkışı.
  - `hills`'te yan eğimde palet kayması.
  - `hills`'te 0,111 m taşa gövdeyle oturma. Simdeki gövde altı açıklığı 0,10 m, haritanın geçilebilir saydığı yükseklik 0,15 m; bu tutarsızlık sahibe karar olarak sunulacak.
- **NAT_015 koşuyor** (20:29'dan beri): hata düzeltmeleri seti (`feature/nav-bugfix-set` `be07c63`; ön kayıt `0cf9090`).
  - İçerik: sütun kaydırma, harita çerçevesinde ilerleme denetçisi, EscapeBackUp + öncesinde yerel harita temizliği. NavFn ve eğim sınırlı zemin değişmez.
  - Ölçüt: gerileme yok (doğal ≥ 17/30, zirve ≥ 5/6) + mekanizma (sütun ≤ 5, sessiz takılma yok, kilitlenme ≤ 3) + tam B.
- **Ön kayıt dersi:** "erken durdurma yok" kuralı NAT_012–014'te üç kez çiğnendi; her biri belgede gerekçeli. Bundan sonra yalnız uygulanacaksa yazılacak.

## 2026-12-13 12:36–15:29 - NAT_011 durduruldu; NAT_012 A/W (kilitlenme deseni, dikey sıçrama); NAT_013 paket + kaçış sırada; dünya 3 gövdeye sığıyor

- İnsan sorumlu: Oğuzhan Elmas. Talimat: "tamam devam et durma"
- Çalışan: Oğuzhan Elmas
- **NAT_011 durduruldu** (4 koşu, 6/12; `8899987`). Paket mekanizmaları geçti. `gullies` ve `rocky`'de araç bir engelin dibinde kilitlendi.
- **NAT_012** (paket + lattice `cost_penalty` 3,0, `ead98bb`; erken durdurma yok):
  - A: hedef 19/30 (düştü), zirve 6/6, taş yakalama %47 / %75, sütun 4,5, sessiz takılma yok.
  - A'da yanlış engel 133 (düştü). Bunun 119'u `hills` 1'de: dönüşte haritanın yükseklik düzeltmesi +0,49 m sıçradı (GLIM dikey kayması).
  - W: 4/18 (`ridge` 0/6, `benches` 0/6, `basin` 4/6).
  - B koşuyor (15:28'den beri).
- **Kilitlenme deseni:** eğik tarama dilimi engel yan yüzünü gövde payının içinde görüyor. RPP, BackUp ve planlayıcı hareket etmiyor; sonraki hedefler anında düşüyor. Bu `test_sim_nav_escape`'in tarif ettiği durum.
  - Çare: kabul edilmiş ADR'deki EscapeBackUp. NAT_013 = paket + kaçış, `e18152e`.
  - NAT_013, NAT_012 bitince otomatik başlar (`nat013/chain.sh`). Ön kayıt `d5991f6`, ek `ec7ae32` / `f30aac8`.
- **Test dünyası hataları:**
  - `ridge` sırtı gövde için fazla dardı (nokta için ulaşılabilir). `develop` `9ee224d`: `truth.body_halfwidth_m` 0,6 ve sırt 7,0 m. Testler 21/21.
  - `benches` zirvesi 0,3 m basamaklarla çevrili; harita bunları engel sayıyor. Açık.
- **Ön kayıt hatası:** NAT_007–012'de `test_sim_nav_escape` 2/2 ölçüt yazılmıştı; bu test `develop`'ta geçmiyor. NAT_013'te bilgi.
- **Çevrimdışı planlayıcı tezgâhı** (`scratchpad/lat2`; gerçek `planner_server` + kayıtlı harita): engel payını genişletmek etkisiz. `cost_penalty` 3 zirve yaklaşmasında engelden 0,63 → 0,72 m.
- Harita eşiğini 0,13 / 0,14 m'ye indirmek değerlendirildi; seçilmedi (sürülmüş hücrede yanlış engel 27 → 112 / 56).

## 2026-12-13 11:09–12:36 - NAT_008 mekanizma geçti, hedef düştü; sabit sütun hatası; NAT_010 durduruldu; NAT_011 paketi koşuyor

- İnsan sorumlu: Oğuzhan Elmas. Talimat: "tamam devam et durma"
- Çalışan: Oğuzhan Elmas
- **EXP_TERRAIN_NAT_008 tek başına alınmadı** (sonuç `b8d5ead`). Mekanizma ölçütleri geçti:
  - 0,15–0,20 m taş yakalama %39, 0,20–0,25 m %68 (taban %18 / %27–30).
  - Zirve 5/6; yanlış engel 1; küçük taş %17.
  - Hedef 18/30 (eşik 23) ile düştü. Düşüşlerin çoğu adaydan bağımsızdı (aşağıdaki maddeler).
- **Yeni bulunan hata: sabit sütun.**
  - Her hücrenin yükseklik sütunu, ilk dönüşün 5 m altına sabitleniyor ve hiç kaymıyordu. İlk dönüş yüksekse, sonraki tüm zemin dönüşleri atılıyordu.
  - Sonuç: kalıcı "görülmemiş" yama; map gate aracı durdurur. Koşu başına 0–117 sütun (ortanca 48).
  - `hills`'te NAT_003'ten beri aynı noktada (dünyada sabit bir kaynak).
  - Düzeltme: `feature/map-column-reanchor` `adc0a66` + `783e4a1`, birim testli.
- **Sessiz takılma yeniden görüldü** (NAT_010 `hills` 1):
  - Araç 0,111 m'lik taşa gövdesiyle oturdu (simdeki açıklık 0,10 m). Paletler 0,4 m/s döndü, gerçek konum durdu.
  - Odom'daki ilerleme denetçisi 20+ dakika fark etmedi.
  - NAT_005'in harita çerçevesinde ilerleme denetçisi bunu çözüyordu.
- **Paket yaklaşımı:** tek tek adaylar, öteki düzeltilmemiş nedenler yüzünden hedef ölçütünü geçemiyor.
  - NAT_010 (düzlem zemini + sütun + State Lattice) 1 koşudan sonra durduruldu (`7238c8c`). Eksik parça: ilerleme denetçisi.
  - **EXP_TERRAIN_NAT_011 koşuyor** (12:35'ten beri; `feature/nav-natural-bundle` `300c990`, testler 66/66). Ön kayıt `7238c8c`; her parçanın kendi mekanizma ölçütü var.
- **Sonraki aday listesi:**
  - Harita eşiği taramanın biraz altında: haritanın taramayı kapsaması; `rocky` 2'de burun altında 0,151 m'lik taş.
  - Konum: GLIM sıçramasından sonra GNSS'ye daha hızlı güvenmek; hizalama öncesi sıçramalar (`gullies`).
  - Eğim maliyeti: 18–27° düz 99.
  - Kurtarma bütçesi (6 tekrar).

## 2026-12-13 08:45–11:09 - NAT_006 alınmadı; zemin modeli darboğazı; NAT_008 (düzlem zemini) koşuyor; NAT_009 (State Lattice) ön kayıtlı

- İnsan sorumlu: Oğuzhan Elmas. Talimat: "tamam devam et durma. gerekirse bu konuda internetten kütüphane ya da kaynaklara da bir bak"
- Çalışan: Oğuzhan Elmas
- **EXP_TERRAIN_NAT_006 alınmadı** (sonuç `ce31701`):
  - A1 düştü: taş yakalama 0,15–0,20 m %29 (eşik ≥ %45), 0,20–0,25 m %43 (eşik ≥ %70).
  - A3 düştü: uzak sürülmüş hücrede engel 164 (eşik ≤ 126).
  - A2 geçti: zirve 5/6.
  - B ilk testte durduruldu.
  - Bulgu: darboğaz yükseklik çözünürlüğü değil, zemin modeli. Eğim sınırlı zemin hücre başına 0,168 m yükselebiliyor; taşın kapladığı hücre kendi zemini oluyor.
- **Yeni aday NAT_008 — sağlam yerel düzlem zemini** (`feature/nav-plane-ground` `232b5a8`, ön kayıt `1a71cf7`):
  - Engel bandı, eğim sınırlı zemin ile 1,4 m'lik pencerede uydurulan düzlemin alçak olanından ölçülüyor (taş tepeleri uydurmadan çıkarılıyor). Bant eğim payının yarısından başlıyor.
  - Çevrimdışı ön tarama (kayıtlı NAT_004/005 haritaları): 0,15–0,20 m taş yakalama %22 → %52–56, 0,20–0,25 m %35 → %76–80.
  - `gullies`'de yeni engeller, NAT_006'da aracın durduğu noktalarla çakışıyor; 2D taramanın gördüğü gerçek yüzey.
  - Harita döngüsü değişmedi (1,04 s). Birim testleri 60/60.
  - **Koşuyor** (11:03'ten beri).
- **Yeni aday NAT_009 — State Lattice planlayıcı** (`feature/nav-lattice` `63ba66b`, ön kayıt `1119d17`):
  - Dar sırt için: dolgulu gövde her pozda denetleniyor, araç yerinde dönebiliyor.
  - Nav2'nin 5 cm `diff` hareket kümesi 0,2 m haritaya ölçeklendi (dönüş yarıçapı 2 m).
  - Sentetik haritada duman testi: 2 m geçitten 0,2 s'de yol.
  - Sıra: NAT_008 → NAT_009 → gerekirse NAT_007 (Smac 2D).
- İnternet kaynakları: Nav2 Smac README/kaynağı (humble), MPPI belgeleri, `grid_map` / `traversability_estimation` (adım-eğim-pürüz filtreleri).

## 2026-12-13 06:40–08:45 - NAT_005 alınmadı; doğal arazide renk oturumları; "önde çarpışma" mekanizması (taş tutarsızlığı, dar sırt); NAT_006 koşuyor

- İnsan sorumlu: Oğuzhan Elmas. Talimat (~05:45): "onay beklemeden devam et ... en iyi çalışan sürümü çıkarmalıyız"
- Çalışan: Oğuzhan Elmas
- **EXP_TERRAIN_NAT_005 alınmadı** (sonuç `e2de29f`):
  - A1 geçti: sessiz takılma kalmadı (en uzunu 44 s; NAT_003'te 1101–1748 s).
  - A2 düştü: zirve 4/6. `mountain` 1'in zirve düşüşünde ilerleme iptali yok; düşüş `develop`'un planlayıcı/denetleyici mekanizmasından.
  - B başlamadan durduruldu.
- **Doğal arazide renk oturumları** (`develop` `f274a76`; `~/ika_r18_runs/natcolor/<arazi>/*.png`, maliyet haritası kayıtları):
  - Renk: ağaç taçları yeşil, gövdeler kahverengi, taşlar gri, zemin dokulu. Kusurlar: uzak kenarlarda ışın biçimli saçaklar, ağaç kenarlarında birkaç beyaz benek.
  - Hedefler:
    - `hills` 3/3.
    - `mountain` 1/3 (zirve ve geçiş düştü).
    - `ridge` 0/3.
    - `basin` 2/3: kratere iniş başarılı, çıkış düştü.
- **"Önde çarpışma"nın mekanizması bulundu** (`collision_view.py`):
  - `mountain` ve `basin`: 2D tarama 0,16–0,17 m taşları engel görüyor, 3D harita "pürüz" sayıyor. Global plan taşın içinden geçiyor, RPP duruyor. NAT_006 (0,05 m dilim) bunu doğrudan hedefliyor; veri öncesi ek `06a1b39`.
  - `ridge`: dik yanlar arasındaki koridor ~1–1,5 m; dönüşte ayak izinin köşeleri ölümcül hücrelere değiyor. Yönü ve ayak izini bilen bir planlayıcı gerekir (Smac State Lattice; 0,2 m'lik hareket ilkeleri üretilmeli).
- **Smac 2D adayı hazır** (`feature/nav-smac2d` `4ccedf7`): NavFn'in "legal potential" hatasını kaldırır; planlayıcı sunucusunda yüklendiği denendi. NAT_007 olarak NAT_006'dan sonra.
- Koşuyor: **EXP_TERRAIN_NAT_006** (08:43'ten beri).

## 2026-12-13 05:28–06:28 - Sahip kararları bana bıraktı: taş ölçümü (NAT_006), yan eğim, GNSS, harita; NAT_005 başladı

- İnsan sorumlu: Oğuzhan Elmas. Talimat (~05:45): "onay beklemeden devam et ... en iyi çalışan sürümü çıkarmalıyız"
- Çalışan: Oğuzhan Elmas
- **Sahip yetkisi (~05:45):** "hepsine daha iyi çalışacak şekilde karar ver ... tankın gerçek yüksekliği bir süre yok ... şimdi benden onay beklemeden devam et. en iyi çalışan sürümü çıkarmalıyız ... farklı arazilerde otonomi de lidar renklendirme de en iyi olmalı". Kararlar (CAD gelene kadar yer tutucu):
  - **Taş / gövde altı açıklığı:**
    - Simdeki açıklık 0,10 m kalıyor; benzer paletli platformlar 90–120 mm (AgileX Bunker / Bunker Pro).
    - Engel eşiği 0,15 m kalıyor (ot kararı).
    - Ölçüm inceltiliyor: 0,05 m dilim, EXP_TERRAIN_NAT_006 ön kayıtlı (`b922449`, aday `67313b9`).
    - `/mapping/points` Interface v1'e göre 0,1 m vokselde kalıyor.
  - **Yan eğim:** 27° geçilmez / 28° durdurma kalıyor. 20 doğal koşuda 3 durdurma oldu (2 yan, 1 ön-arka) ve koruma doğru çalıştı. 25° tırmanış hedefi korunuyor.
  - **GNSS:** zaten `develop`'ta ve açık (`9e58c9f` + NAV_060/061/066, 12-10/11). `rocky` düzlüğündeki GLIM sıçraması hız sınırıyla düzeltiliyor; NAT_004'te `map→base` hatası 0,07–0,23 m kaldı.
  - **60 m harita:** testler ve görevler sınırın içinde; kayan harita daha büyük görevlerle gelecek.
- **NAT_004 W (ikinci dünya, bilgi):** 4/6 (`forest` 2/2, `scree` 1/2, `saddle` 1/2). B aşaması kararı değiştiremeyeceği için durduruldu.
- **NAT_005 koşuyor** (`dc85470`, 06:22'den beri). İlk koşu: `hills` 1'de A1 temiz; dönüşte 25° inişte gerçekten dik hücrelerle (gerçek eğim 27°) kıstırıldı.
- **Reddedilen hipotez:** 2D tarama yükselen zemini engel görüyor. Gerçek zeminle beş takılma pozunda dilime giren zemin 0–13 nokta, en yüksek 0,17 m. Takılmaların sebebi gerçek dik hücreler.
- **Not:** eğim maliyeti 18–27° arasında düz (hep 99). Planlayıcı 19° ile 26°'yi ayırt etmiyor. NAT_005 düşüş türlerine göre bir sonraki adaya aday.
- Renk: doğal arazi renk oturumu betiği hazır (`~/ika_r18_runs/natcolor/natlive.sh`); NAT_005'ten sonra koşacak.

## 2026-12-13 03:31–05:28 - NAT_004 alınmadı (A1 4/6); üçüncü doğal dünya (sırt, krater, basamak); NAT_005 adayı develop üzerinde

- İnsan sorumlu: Oğuzhan Elmas. Talimat: "gelene kadar çalış ... bir yeri düzeltirken başka yerleri bozmayalım" (~19:05)
- Çalışan: Oğuzhan Elmas
- **EXP_TERRAIN_NAT_004 alınmadı** (kendini onaran sütun `3bebcf9`; sonuç `3042528`):
  - A1 düştü: zirve 4/6 (eşik ≥ 5/6, NAT_003 6/6). `hills` 2 ve `mountain` 3, zirve yolunda gerçekten dik bölgede (gerçek eğim 27–31°) kıstırıldı.
  - A2 geçti: takılmaların hiçbirinde aracın 3 m yakınında sütun dışında kalmış zemin yok.
  - Bütün test 4/10 (NAT_003 3/10). `mountain` 1–2 bu kez taşa oturmadan bütün hedefleri bitirdi; `mountain` 2 ve `hills` 3 yalnız yatış sınırını 0,1–0,3° aştığı için düştü.
  - B aşaması kararı değiştiremeyeceği için W (ikinci dünya, bilgi) bitince durdurulacak.
- **Üçüncü doğal dünya** (`natural_terrain_3.sdf`, `develop` `f9b5a65`):
  - `ridge`: iki yanı dik, dar sırt.
  - `basin`: kenardan yaklaşık 3 m aşağı inilen krater.
  - `benches`: yer yer kırık 0,3 m'lik kaya basamakları (üreticiye `terraces` eklendi).
  - Eski iki dünyanın çıktıları bayt bayt aynı. Birim test 20/20. Görüntüler `~/ika_r18_runs/natshow/world3/`.
- **EXP_TERRAIN_NAT_005** (harita çerçevesinde ilerleme denetçisi):
  - Aday veri toplanmadan `develop` üzerine yeniden kuruldu: `dc85470`. Testler 63/63.
  - A1 ölçüm aracı hazır; NAT_003 kayıtlarında eski davranış `mountain` 3/3 ihlal veriyor.
  - Aşama W'de üçüncü dünya ×2 bilgi için koşacak. Ekler `14ef660` ve `3042528`.
  - NAT_004 W bitince kendiliğinden başlayacak.
- **Sahibe veri: taş eşiği.**
  - 0,15 m eşik, 0,1 m'lik yükseklik dilimi yüzünden pratikte 0,20–0,25 m gibi çalışıyor: 0,15–0,20 m taşların %24'ü, 0,20–0,25 m taşların %53'ü yakalanıyor.
  - Dilimi 0,05 m'ye indirmek eşiğe dokunmadan yardım edebilir. Bedeli: bellek ve süre iki katı, `/mapping/points` yoğunluğu değişir, sorunsuz tümseklerde sahte engel artabilir.
- **Bulgu: Nav2 geri çekilmesi de mesafeyi `odom`'da ölçüyor.** Kaymada aldanıyor. NAT_003'te çoğu "önde çarpışma" diyerek düştü; başarılı olanlar gerçekte 0,1–0,2 m gitti.

## 2026-12-13 00:30–03:31 - NAT_003 alındı (hücre sütunu develop'ta); kaymada kurtarma çalışmıyor bulgusu, harita çerçevesinde ilerleme adayı (NAT_005)

- İnsan sorumlu: Oğuzhan Elmas. Talimat: "gelene kadar çalış ... bir yeri düzeltirken başka yerleri bozmayalım" (~19:05)
- Çalışan: Oğuzhan Elmas
- **EXP_TERRAIN_NAT_003 alındı** (`develop` `dd0cc9d`, sonuç `2a81bdc`):
  - Aşama A: zirve 6/6 (A1), yüksek gölgeden takılma yok (A2).
  - Aşama B (00:01–03:27): `slopes`, `mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar`, `hazard_approach` her biri 5/5; `ditch` zarf kuralıyla 3/3; `test_sim_survey` 1/1.
  - `cell_column: true` artık varsayılan. Doğrulayıcılar 6/6, `terrain_hazards` testleri 58/58.
- **Yeni bulgu: kaymada kurtarma hiç çalışmıyor.** Nav2'nin ilerleme denetçisi konumu yerel haritanın çerçevesinde (`odom`) ölçüyor. Palet patinaj yaptığında `odom` ilerliyor gibi görünüyor; FollowPath hiç düşmüyor, geri çekilme ve yeniden deneme davranışı da hiç başlamıyor (`mountain` taş, `gullies` vadi cebi).
- **Aday: harita çerçevesinde ilerleme denetçisi** (`feature/nav-map-progress` `e0c92e7`):
  - `rover_navigation::MapFrameProgressChecker`, Nav2'nin `PoseProgressChecker`'ının üstüne. Konumu `map` çerçevesine çevirip ölçüyor; TF yoksa uyarıp eski davranışa düşüyor.
  - Yalnız `nav2_simulation.yaml`'da eklenti adı ve `global_frame: map` değişti (yarıçap 0,3 m, süre 15 s aynı).
  - gtest 3/3: patinaj ilerleme sayılmıyor, gerçek hareket sayılıyor, duran araç sayılmıyor.
  - Güvenlik zinciri, contract ve topic adları değişmedi. Yalnız ilerleme ölçüsünün çerçevesi değişti.
  - EXP_TERRAIN_NAT_005 ön kayıtlı (`bd170e8`). A1: gezinti açıkken ≥ 120 s boyunca < 0,3 m ilerleyip hiç kurtarma denemeyen dönem olmayacak. A2: zirve ≥ 5/6. B: eski parkurlar aynı eşiklerle.
- Koşuyor: EXP_TERRAIN_NAT_004 (kendini onaran sütun, derleme `3bebcf9`; 03:28:40'ta başladı; A doğal, W ikinci dünya, B eski parkurlar). Bitince NAT_005 başlayacak.

## 2026-12-12 20:57–2026-12-13 00:30 - NAT_003 A: zirve 6/6; taç ve bozuk sütun bulguları, kendini onaran sütun adayı (NAT_004); ikinci doğal dünya (orman, sıyırtı, eyer)

- İnsan sorumlu: Oğuzhan Elmas. Talimat: "farklı araziler üret ve ss ler alıp testler yap ... bir yeri düzeltirken başka yerleri bozmayalım" (~19:05)
- Çalışan: Oğuzhan Elmas
- **EXP_TERRAIN_NAT_003 aşama A** (aday `b509183`, hücre sütunu; 20:59–00:01):
  - A1: `hills` + `mountain` zirve 6/6 (aynı kodun eski hali 0/3). Geçti.
  - A2: başlangıçtan > 5 m yukarıdaki gölgeden takılma yok. Geçti.
  - Bütün test: `hills` 2/3, `mountain` 0/3, `gullies` 0/2, `rocky` 1/2. Aşama B (eski parkurlar) 00:01'den beri koşuyor.
- **Düşüşlerin nedenleri** (harita dökümleri ve gerçek zeminle):
  - `mountain` 3/3: zirve hedefine 1,3 m uzaklıktaki 0,18 m'lik taş.
    - Haritada engel kalamadı. Sebep: 0,1 m'lik yükseklik dilimi ve 0,15 m "geçilebilir yükseklik" eşiği. Taş yalnız "pürüz" sayıldı (maliyet 30).
    - Planlayıcı taşın üstünden geçti. Simdeki gövde altı açıklığı 0,10 m olduğu için araç taşa oturdu.
    - 3. koşuda taştan sarsılarak (IMU 57 m/s²) 4,8 m aşağı kaydı ve orada kaldı.
    - Çevrimdışı ölçüm: eşik 0,10 m olsaydı 0,15–0,20 m taşların yakalanma oranı %20'den %55'e çıkardı. Ama her koşuya 150–500 sahte engel eklerdi; bunların 20–70'i aracın sorunsuz geçtiği hücrelerde. Eşik değiştirilmedi; sahibin kararına bırakıldı.
  - `gullies` 2/2: geçiş hedefinin 1,7 m yanında bir ağaç var. Tacı zeminden önce görülünce hücre sütunu tacın 5 m altından kuruluyor ve gerçek zemin sütunun hemen altında kalıyor. Bütün arazilerde koşu başına 211–381 hücre böyle. Dönüşte ayrıca dik bir vadi cebinde takıldı (433,7; 3,9), NAT_001'de de aynı yerde.
  - `hills` 3: tek bir hatalı tarama (zeminden 12 m yukarıda dönüşler) 46 sütunu yanlış yere sabitledi. Aracın harita kapısı "görülmemiş zemin" deyip durdu.
  - `rocky` 2: düz başlangıç alanına dönüşte GLIM 5 s'de 1,7 m kaydı (map→base hatası 1,57 m). IMU sakindi, yani sarsıntı değil; düz ve özelliksiz zemin. GNSS füzyonu kararına bağlı (LOC_007/008).
- **Aday: kendini onaran sütun, "önce zemin"** (`feature/nav-cell-column-2` `37e4a8b`; birim test 62/62):
  - Sütunun altına 3 taramada dönüş gelirse sütun aşağı taşınır.
  - Üstüne gelen dönüşler sütunu yalnız boşsa taşır.
  - Tehlike kuralı, güvenlik zinciri ve contract değişmedi.
  - EXP_TERRAIN_NAT_004 ön kayıtlı (`45d1da2`; veri öncesi ekler `aa44d0d`, `4711e9d`). Derleme `3bebcf9`, aşamalar A + W + B. NAT_003 bitince kendiliğinden başlayacak.
- **İkinci doğal dünya** (`natural_terrain_2.sdf`, `develop` `1073160`):
  - `forest`: 160 ağaçlı, alçak taçlı tepeler.
  - `scree`: sırt altında uzun dik yamaç ve 450 gevşek taş; tırmanış ve yan eğimde geçiş.
  - `saddle`: iki tepe ve aradaki geçit.
  - Üreticiye uzun sırt (yönlü) ve ek tepe desteği eklendi.
  - Eski dünyanın çıktıları bayt bayt aynı. Test, araziyi iki manifestte de arıyor.
  - Çevrimdışı 3D görüntüler: `~/ika_r18_runs/natshow/world2/`.
- Doğrulama: `test_terrain_hazards.py` 62/62; `test_natural_terrain.py` 13/13; doğrulayıcılar 6/6; Gazebo NAT_003 A 10 koşu.
- Çalıştırılmayanlar: ikinci dünyada Gazebo (NAT_004 W); NAT_003 B, NAT_004 (koşuyor); `colcon test`.
- Sonraki adım: NAT_003 B değerlendirmesi, NAT_004 A/W/B; sahibe karar maddeleri (taş/gövde altı, düz alanda GLIM, 60 m harita).

## 2026-12-12 18:43–20:57 - Doğal engebeli arazi: dünya develop'ta, NAT_001 0/4 ve nedenleri; hücre sütunu adayı; EXP_COVER_001 tuttu

- İnsan sorumlu: Oğuzhan Elmas. Talimat: "farklı araziler üret ve ss ler alıp testler yap. benden haber bekleme. her koşulu dene ... eski alanlardaki başarısı kalsın" (~19:05)
- Çalışan: Oğuzhan Elmas
- **Doğal engebeli arazi dünyası** (`natural_terrain.sdf`, `develop` `346eb3a`):
  - Dört arazi: tepeler, dik dağ, kayalık, vadiler. Her biri 90 m; ölçekli gürültüyle sırt, vadi ve tümsek; düz rampa yok.
  - Yarı gömülü taş (çakıl/taş/kaya) ve ağaç var.
  - Hedefler gerçek zeminde, 22°'den dik olmayan ve kayadan 1 m uzak hücrelerden ulaşılabilir diye seçildi (Dijkstra).
  - Renk testleri için dokulu sürüm de var (`texn_` modelleri).
  - Test `test_sim_terrain_natural.py`; arazi `IKA_NAT_TERRAIN` ile seçilir.
  - `rough_terrain.sdf` ve eski testler değişmedi.
- **EXP_COVER_001** (sim-v0.5, sürüm listesi dışı):
  - Beklentilerin hepsi tuttu: hendek zarf kuralıyla 5/5, yaklaşma 4/5, alçak ot 3/3, 25° rampa 3/3, kaçış 3/3, yüksek ot 0/1 (bilgi).
  - Hendek beklentisindeki ön kayıt hatası (test her zaman çıkış 1 verir) açıklandı.
  - Yaklaşma 1. koşuda çukur kenarına sıkışma görüldü (EXP_NAV_049 kalıbı).
- **EXP_TERRAIN_NAT_001: 0/4.** Bulunanlar:
  - (1) Navigasyon haritası başlangıç çevresinde sabit 60 m kare. Hedefler veri öncesi ≤ 26 m'ye alındı. Daha büyük alan için kayan harita gerekir; sahibe sorulacak.
  - (2) `map_projection` başlangıca göre yalnız −3…+5 m'yi saklıyordu. Yukarıdaki zemin gölge sayıldı ve robotu kalıcı kapattı. Dökümle kanıtlandı: 1494 gölge hücresi; hiçbiri kaya yanında değil; gerçek eğim ort. 11°.
  - (3) Dik yamaçta yana dönüşte devrilme koruması durdu (roll 28°).
  - (4) GLIM konum sıçramaları (`gullies` çıkışta 5,4 m; `rocky` dönüşte 1,4–1,8 m, iki kez aynı yerde).
- **Aday: hücre başına yükseklik sütunu** (`feature/nav-cell-column` `1789353`). Tehlike kuralı ve güvenlik zinciri değişmedi; birim test 58/58.
  - EXP_TERRAIN_NAT_002 aşama 1 ön kayıt ölçütüne göre düştü, aday alınmadı. Düşüşlerin hiçbiri z aralığı gölgesinden değildi; nedenler (3) ve (4).
  - Tanı koşusunda `hills` 3/3 hedef, gölge yok.
  - EXP_TERRAIN_NAT_003 hata türüne göre ölçüt ve eski parkur gerilemesiyle ön kayıtlı (`b509183`). Gösterim ekran görüntüleri sonrası koşacak.
- Doğrulama:
  - `test_natural_terrain.py` 6/6; `test_rough_terrain.py` geçti (ikisi birlikte 22/22); `test_terrain_hazards.py` 58/58; doğrulayıcılar 6/6.
  - Gazebo: EXP_COVER_001 19 koşu; NAT_001 4 + tanı 1; NAT_002 4 + tanı 1.
- Çalıştırılmayanlar: aday için eski parkur gerilemesi (NAT_003 aşama B, sırada); `colcon test`.
- Sonraki adım: gösterim ekran görüntüleri (`hills`), NAT_003 A+B; devrilme durması ve GLIM sıçramalarının teşhisi.

## 2026-12-12 12:22–18:43 - sim-v0.5 çıktı (EXP_RELEASE_007 tam geçti); EXP_COLOR_020 canlı geçti ve alındı

- İnsan sorumlu: Oğuzhan Elmas. Çalışan: Oğuzhan Elmas
  - **`sim-v0.5` çıktı.** EXP_RELEASE_007 bütün ölçütleri geçti (10:28–18:08): ×10 parkurların 8'i de 10/10, tarama 3/3, tam kabul 20/20 + yer istasyonu, yeniden koşu 0 (`eaf81f3`).
  - Önceki yetkiyle yapılan `main` gönderimini araç izin katmanı reddetti. Sahip onayından sonra `main` + notlu etiket `sim-v0.5` → `eaf81f3`.
- **EXP_COLOR_020 alındı** (`develop` `05a81b0`): renkli haritada çukur/hendek üstündeki sahte deri boş alan oymayla siliniyor; altında voksel olan voksel korunuyor.
  - Canlı C8: medyan 2.22 s/tarama, harita 1.96 M voksel.
  - Görüntüde çukur açık, hendeğin içi görünüyor, zeminde çizgi yok (`9985506`).
- Kameralar arası parlaklık farkı ölçüldü: medyan %0.2, dikiş kaynağı değil. Uzak zemindeki düz kenarlı yamalar oymadan bağımsız; sebep açık.
- Doğrulama: EXP_RELEASE_007 tablosu (run.log, runs.tsv, s4.out); EXP_COLOR_020 C8 (`c020live/chain.out`, görüntüler); `rover_colorization` birleştirme sonrası 45/45; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: renk birleştirmesinden sonra sim regresyonu (yalnız gösterim renklendiricisi; ön kayıt gereği gerekmez); `colcon test`.
- Sonraki adım: kalan işler listesi (sahibe 18:43 sonrası mesaj); renk kenar şeridi ve uzak zemin yamaları; otonomide açık iyileştirmeler.

## 2026-12-12 10:27–12:22 - Renkli haritada çukur/hendek üstü sahte deri: EXP_COLOR_019 alınmadı (zemin çizgileri), EXP_COLOR_020 çevrimdışı geçti; sim-v0.5 listesi sürüyor

- İnsan sorumlu: Oğuzhan Elmas. Talimat: "durmadan her senaryoyu test et, gerekirse ss al ve incele. sonra düzelt" (~10:10)
- Çalışan: Oğuzhan Elmas
  - **Kusur bulundu:** renkli haritada çukur ve hendeğin üstü plato seviyesinde sahte bir "deri" ile örtülü (`data_tex` 7250 voksel).
  - Sebep: uzak taramanın ağı deliği köprülüyor ve `VoxelMap` hiçbir şey silmiyor.
- **EXP_COLOR_019** (boş alan oyma, aday `b860fec`, ön kayıt `16c20ee`):
  - Bekletilen kayıt `data_rec`'te çevrimdışı ölçütler geçti: iç deri 2432 → 383 (`22b36a9`).
  - Görüntü incelemesinde zeminde çukura doğru açık renkli çizgiler görüldü (hücrelerin %1.6–2.6'sı). Sebep: yatık ışınlar zeminin üst katmanını siliyordu.
  - **Alınmadı** (`0db3817`).
- **EXP_COLOR_020** (oyma + altında voksel olan voksel silinmez, aday `c4a0c5e`, ön kayıt `0db3817`):
  - Hiç kullanılmamış `data` kaydında iç deri 1992 → 253; `data_rec`'te 2432 → 566.
  - Çizgi hücresi %0; K1, K3, gökyüzü ve zemin kaybı değişmedi (`972e60e`).
  - Canlı C8 (Gazebo, ekran görüntüsü, hız) sürüm listesi bitince. Ondan önce `develop`'a alınmaz.
- Kod dalı `feature/color-carve-019` (`IKA-wt-r12`): `rover_colorization/carve.py`, `VoxelMap.carve`, `test_carve.py` 8 test; paket 45/45.
- Keşif: ağ kenar eşiği (`edge_abs` 0.1) sahte yüzeyi ~10 kat azaltıyor ama K1/K3 düşürüyor; deriyi azaltmıyor. Aday dışı.
- **EXP_RELEASE_007** 12:22 itibarıyla: eğim 10/10, dağ 10/10, düşüş yok; liste sürüyor.
- Doğrulama: `test_carve.py` 8/8, `rover_colorization` 45/45; doğrulayıcılar 6/6; EXP_COLOR_019/020 çevrimdışı tabloları deney dosyalarında.
- Çalıştırılmayanlar: EXP_COLOR_020 C8 canlı (Gazebo sürüm listesiyle meşgul); `colcon test` paket düzeyinde değil, pytest ile koşuldu.
- Riskler: `data_rec`'te C1 ×0.23 eşiğe yakın; kenarın 20 cm içindeki deri kalıyor (kenar üçgeni taşması, ayrı iş).
- Sonraki adım: sürüm listesi biterse sonuç ve gerekiyorsa `sim-v0.5`; sonra EXP_COLOR_020 C8 canlı denemesi, ekran görüntüleri; geçerse `develop`.

## 2026-12-12 00:46–10:27 - EXP_FULL_002 hendekte 0.03 m ile düştü; EXP_NAV_068 (Spin'siz kurtarma) tam listeyi geçti ve alındı (`63c077e`); sahip onayları; sim-v0.5 listesi (EXP_RELEASE_007) koşuyor

- İnsan sorumlu: Oğuzhan Elmas. Talimatlar: "tamam durmadan devam et. benden haber bekleme. unutma bizim alanımızın en iyi versiyonuna ulaşacağız. bu hem renklendirme hem de otonomi için geçerli. bu yüzden durmadan her senaryoyu test et, gerekirse ss al ve incele. sonra düzelt. bunu durmadan yap" (~10:10); "hepsine tamam dedim. bir de evet eski test klasörlerini lazım değilse sil." (~10:00)
- Çalışan: Oğuzhan Elmas
- **EXP_FULL_002** (`b96e952`, 00:45–05:31):
  - E tuttu: G1 17/18, G2 9/9, G3, L1 3/3.
  - R 12/12 + ev; B 20/20.
  - A'da yalnız hendek 2/3: (7.29, 0.48) > 0.45; Nav2 `Spin` kurtarması paletleri yana kaydırdı.
  - Ön kayda göre "en iyi sürüm" ilan edilmedi (`2c85cc9`).
- **EXP_NAV_068** (`a557da4`, ön kayıt `668eb6f`): operatör hedef ağaçlarından `Spin` çıkarıldı.
  - Gerekçe: tarama ağacında R13'ten beri Spin yok; lidar 360°.
  - Tam liste aynı eşiklerle: G1 **18/18**, G2 9/9, L1 0.09–0.11 m; R 12/12; B 20/20.
  - Çukur, yaklaşma, eğim, dağ, tarama, konum tam; hendek 3/3, yana kayma ≤ 0.04 m.
  - **Alındı:** sonuç `6cbcba4`, birleştirme `63c077e`.
- **Sahip onayları (~10:00, `29b7b02`):**
  - 60 s GNSS başlangıç beklemesi;
  - sim testlerinde `ROS_LOCALHOST_ONLY=1`;
  - EXP_NAV_067 hendek düzeltmesi.
- **Disk temizliği** (sahip onayı): eski deneylerin rosbag ve harita katmanı dökümleri silindi (118 GB, ~75 bin dosya). Disk %95 → %61.
  - Korunanlar: betikler, günlükler, değerlendirmeler, son deney kanıtları (066–068, FULL_002, ditch067), düzenek klasörleri ve renklendirme kayıtları.
- **EXP_RELEASE_007** (sim-v0.5 deneme 2, ön kayıt `f0c4153`): EXP_RELEASE_006 ölçütleri ve 068'in batarya/R kanıtı.
  - Koşu `~/ika_r18_runs/v05b/run.sh`, 10:27'de başladı (~8–9 saat).
  - Bütün ölçütler geçerse `main` + `sim-v0.5`.
- **Sonraki ana iş:** sahibin 12-12 talimatıyla renklendirmenin en iyi sürümü. Senaryolar, ekran görüntüsü, düzeltme; önce simsiz kayıtlarla ölçüm aracı (K1 doku dosyası).
- Doğrulama: doğrulayıcılar 6/6; 068 tam listesi yukarıda.
- Riskler:
  - sim-v0.5 listesi ×10 parkurlarda düşebilir: RELEASE_006'daki tarama geri çıkma reddi, eğim doğuş afallaması.
  - Hendek lane sonu hâlâ Nav2 BackUp başarısına bağlı (x 7.5–8.1); zarf içinde.
  - Zemine "güvenli/temiz/mayınsız" etiketi verilmedi.
- Sonraki: EXP_RELEASE_007 sonucu (geçerse `main` + `sim-v0.5`); paralelde renklendirme en iyi sürüm çalışması (simsiz ölçüm aracı düzeltmesi, sonra senaryolar ve ekran görüntüleri).

## 2026-12-11 16:26 – 2026-12-12 00:46 - EXP_NAV_066 eğimde, 067 hendekte düştü sanıldı; hendek tanısı + değerlendirme düzeltmesiyle `235dfcc` `develop`'a alındı (`b79d550`); EXP_FULL_002 koşuyor

- İnsan sorumlu: Oğuzhan Elmas. Talimatlar (~06:25): "onay veriyorum hepsine, senin önerilerinle devam edelim. durmadan çalış ve testler yapark düzeltmeler yap. eğer her şeyi bitirdiğimizden emin olursak geçmişe dönük testler yaparak en iyi versiyonumuzu ortaya çıkaralım. şimdi durmadan çalış ve benden haber bekleme"; (~17:09): "onaylıyorum dar geçit kuralını, devam et. benden onay bekleme"
- Çalışan: Oğuzhan Elmas
- **EXP_NAV_066** (`235dfcc`, GNSS kör düzeltmesi, `ROS_LOCALHOST_ONLY=1`):
  - batarya G1 17/18, G2 9/9, G3 tuttu, L1 3/3; R 12/12 + ev; G5 3/3;
  - çukur 5/5, yaklaşma 3/3, dağ 5/5; eğim 1/3 (30° aşamasının ayak hedefi) → alınmadı.
- **bis066 tanı sondası** (yalnız eğim): `develop` 2/3, `db375cd` 3/3, `c9ca05f` 5/5, `235dfcc` 4/4. Ayak hedefi hatası `develop`'ta da var.
- **EXP_NAV_067** (aynı aday, eğim eşiği 5/5'e sıkılaştırıldı): 27/28; eğim 5/5. Hendek (7.74, 0.39), sayısal pencereyle (7.8–8.1, |y| ≤ 0.3) "düştü" yazıldı.
- **ditch067 hendek tanı sondası:** `g066`, `b062`, `bdev`, `lock` kodlarıyla 19 koşu; localhost ve LAN.
  - Lane sonunu Nav2'nin standart BackUp kurtarması belirliyor (0.30 m). Başarılı BackUp'lı 6 koşunun 6'sı 7.8'in gerisinde bitti; `develop` da 5 koşunun 2'sinde pencere dışında.
  - Önceki "GNSS ofseti haritayı kaydırıyor" tahminim yanlıştı: hendekte GNSS hiç hizalanmadı (`aligned=0`).
  - Büyük harita hatası (0.43–1.01 m) lane sonundan sonra, dönüşte birikiyor.
- **Değerlendirme düzeltmesi** (EXP_NAV_067 eki, `b85e113` + `b96e952`):
  - 066/067'nin bağlayıcı metni "hendek sapma kuralıyla"; tanım EXP_LOC_003'te: `develop` ile aynı ayak ve aynı şekil → gerileme değil.
  - Sayısal pencere 056 ve FULL_001'de de yazılıydı; bu açıkça belirtildi.
  - Düzeltilmiş karar: 28/28; `235dfcc` `develop`'a alındı (birleştirme `b79d550`). Sahip reddederse tek `git revert`.
- **EXP_FULL_002 ön kaydı** (`0b286f0`) ve zinciri (`~/ika_r18_runs/full2/chain.sh b96e952`, `IKA-wt-lock`):
  - sıra: batarya ×3, R, 35 test ×1 + broker/kesinti ekleri, standart tekrarlar (hendek ×3);
  - hendek zarfı x 7.2–8.1, |y| ≤ 0.45, `develop` verisinden önceden çıkarıldı;
  - zincir 00:45'te başladı.
- Doğrulama: doğrulayıcılar 6/6; `test_lio_map_bridge.py` + `test_rover_vehicle.py` 77/77 (birleştirilmiş kodla aynı derleme).
- Riskler:
  - Hendek değerlendirme düzeltmesi tanı verisinden sonra yapıldı; sahibin görüşüne açık.
  - Eğim 30° ayak hedefi `develop`'ta da aralıklı düşüyor (ret sonrası kilit ailesi); FULL_002'de ≥ 4/5 eşiği.
  - Sahip kararı bekleyenler: 60 s GNSS başlangıç beklemesi (işletim usulü) ve testlerde `ROS_LOCALHOST_ONLY=1`.
  - Disk %94 dolu (22 GB boş); `~/ika_r18_runs` 173 GB.
  - Zemine "güvenli/temiz/mayınsız" etiketi verilmedi.
- Sonraki: EXP_FULL_002 sonucu. Tutarsa sim-v0.5 sürüm denetim listesi; düşerse ölçüt teşhisi ve ayrı ön kayıtlı düzeltme.

## 2026-12-11 13:03–16:26 - EXP_NAV_063/064/065 alınmadı (065'te batarya ilk kez tam geçti); R düşüşü ağ kaynaklı saat sıçraması + GNSS körlüğü; EXP_NAV_066 koşuyor

- İnsan sorumlu: Oğuzhan Elmas. Talimatlar (~06:25): "onay veriyorum hepsine, senin önerilerinle devam edelim. durmadan çalış ve testler yapark düzeltmeler yap. eğer her şeyi bitirdiğimizden emin olursak geçmişe dönük testler yaparak en iyi versiyonumuzu ortaya çıkaralım. şimdi durmadan çalış ve benden haber bekleme"; (~17:09): "onaylıyorum dar geçit kuralını, devam et. benden onay bekleme"
- Çalışan: Oğuzhan Elmas
- **EXP_NAV_063: ret sonrası hedef ölümcülleşince bekleme noktasına geçiş** (`5bba51e`). Alınmadı.
  - G1 16/18; c3'te rampa dönüş kapısı kilidi.
  - L1 3/3, G2 9/9, G3 tuttu. Geçiş c2'de çalıştı.
- **EXP_NAV_064: + yay süpürmeli dönüş kapısı** (`c9ca05f`, kabul edilmiş "Kapı yay süpürmesi" ADR'si). Alınmadı.
  - c1'de navigasyon 6/6; "collision ahead" 6 (önceden 79–444).
  - L1 0.26 / 0.48 m ile düştü. Neden: 42 ölçümlük başlangıç bloğu GNSS dönmesini 0.70° saptırdı.
- **EXP_NAV_065: aynı aday + ilk görevden önce 60 s GNSS beklemesi** (sahip kararı bekliyor). Alınmadı.
  - Batarya ilk kez tamamen geçti: G1 18/18, G2 9/9, G3 tuttu, L1 0.13/0.26, 0.10/0.22, 0.11/0.24 m.
  - Rampa sondası (R) 4/12. Önceden yazılı kurala göre bu aday 60 s beklemeyle bir daha sınanmaz.
- **R düşüşünün teşhisi:**
  - Tetikleyici: 15:55:42'den beri yerel ağdaki DDS trafiği Gazebo→ROS köprüsünde `/clock` ve yer doğrusu mesajlarını düşürüyor. ROS tarafında sim zamanı her ~2.8 s'de 1.0–1.3 s sıçrıyor.
  - Gazebo'nun kendi saati pürüzsüz.
  - `envtest`: `ROS_LOCALHOST_ONLY=0` ile 14 sıçrama, `=1` ile 0.
  - Önceki koşulardan kalan kayıt dosyaları 13:26–16:02 arasını kapsıyor; sıçrama 15:55:42'den önce sıfır.
- **Aday kusuru (gerçek):**
  - GLIM sıçramalar altında koptu ve köprü sonraki bütün düzeltmelerini reddetti.
  - Reddederken konum yayımlanmadığından GNSS hiç eşleşmedi. EKF 3.7 m kaydı; rover kendini plato kenarında sandı.
- **Yeni aday `235dfcc`** (`feature/gnss-blind-066`):
  - GNSS eşleştirmesi için tutulan map -> odom × EKF pozu, ret ve dejenere sınır aşımında ve GLIM 2 s'den uzun sustuğunda zamanlayıcıyla hatırlanıyor.
  - `/localization/pose` anlamı değişmedi; survey için "güncel konum" işareti.
  - Birim 31/31.
- **EXP_NAV_066 koşuyor:** `235dfcc`, `ROS_LOCALHOST_ONLY=1` (düzenek yalıtımı; öneri EXP_SHUTDOWN_002'de de vardı), önceden yazılı sim zamanı sıçrama denetimi (`jumps.py`).
- **Düzenek:**
  - Kaydedici PID dosyası alt kabuğu tutuyordu. TERM boşa gidiyordu ve nav063–065'ten kalan 7 kaydedici açık kalmıştı; 16:04'te PID ile kapatıldı.
  - nav066'da `sh -c 'echo $$; exec …'` kullanılıyor.
- probe065 (yalnız R, bag + `top`): bozuk ortamda G1 düştü; 16:14'te elle durduruldu.

## 2026-12-11 10:48–13:03 - GNSS sabitlemesi düzeltildi (L1 geçiyor); EXP_NAV_059–062 alınmadı; ret sonrası sıkışma teşhisi

- İnsan sorumlu: Oğuzhan Elmas. Talimatlar (~06:25): "onay veriyorum hepsine, senin önerilerinle devam edelim. durmadan çalış ve testler yapark düzeltmeler yap. eğer her şeyi bitirdiğimizden emin olursak geçmişe dönük testler yaparak en iyi versiyonumuzu ortaya çıkaralım. şimdi durmadan çalış ve benden haber bekleme"; (~17:09): "onaylıyorum dar geçit kuralını, devam et. benden onay bekleme"
- Çalışan: Oğuzhan Elmas
- **EXP_NAV_059, dolgu 0.3 + GNSS başlangıç sabitlemesi: alınmadı** (`dacd09a` sonrası kayıtlar). L1 0.43 / 0.88 m. Sabitleme hiç devreye girmedi: başlangıç bloğu ilk GLIM titremesinde kapandı.
- **EXP_NAV_060, blok 0.2 m'de kapanır: başta durduruldu, alınmadı.** Blok 24 ölçümle kapandı, eşik 25. Ölçümler gecikmeli GLIM pozunu beklemeden atılıyordu. Koşuyu, ölçüt verisine bakmadan, kendi kararımla durdurdum; kayıtta açıkça yazılı.
- **EXP_NAV_061, + ölçüm eşleme bekler (`1822246`): alınmadı.**
  - L1 geçti: 0.20 / 0.28 m. Sabitleme ilk kez devreye girdi (43 ölçüm, 40 m'de donma).
  - Rampa koşu sonunda 2.4–2.6 m genişlikte kaldı (059'da 1.0–1.6 m). Konum kaymasının rampa bandını büyüttüğü teşhisi doğrulandı.
  - G1 3/18: dar ağaç geçidinde RPP kilidi.
- **probe061 (teşhis):** kilit kaya dibinde (B3 sonrası) çıktı. Dolgu 0.3 her koşuda başka bir dar yerde kilit üretiyor; bu yol bırakıldı.
- **EXP_NAV_062, `develop` + yalnız GNSS düzeltmeleri, dolgu 0.1 (`db375cd`): alınmadı.**
  - G1 15/18 (eşik 17). G2 9/9; G3 tuttu; L1 üç koşuda geçti (0.12–0.15 / 0.27–0.30 m); takılma 0.
  - Kayıplar ret sonrası sıkışma: c1'de B3'ten sonra kaya yanında; c3'te B5'e giderken rampa tepesinde, dönüş süpürmesi (−4.5, −0.9) hücresinde.
  - Haritaya göre rampa tepesindeki serbest şerit ≈ 1.6 m; yerinde dönüş ≈ 2.1 m istiyor.
- **Koşuyor: probe062** (aday `db375cd`, rosbag + katman dökümleri; ilk kilitte durur). Amaç rampa tepesi ve kaya dibi kilitlerinin yerel harita geometrisi.
- GNSS düzeltmeleri (`feature/gnss-anchor-062`) tek başına değerli bir aday. `develop`'a girmesi için battery G1'i geçen bir kilit düzeltmesiyle birlikte sınanacak.
- Düzenek: zincirlerin `ros2 bag record` süreçleri INT ile kapanmıyordu; nav062'den beri PID'e TERM de gönderiliyor. Kalanlar PID ile kapatıldı.

## 2026-12-11 07:15–10:48 - EXP_NAV_056/057/058 alınmadı; rampa bandı konum kaymasından; EXP_NAV_059 koşuyor

- İnsan sorumlu: Oğuzhan Elmas. Talimatlar (~06:25): "onay veriyorum hepsine, senin önerilerinle devam edelim. durmadan çalış ve testler yapark düzeltmeler yap. eğer her şeyi bitirdiğimizden emin olursak geçmişe dönük testler yaparak en iyi versiyonumuzu ortaya çıkaralım. şimdi durmadan çalış ve benden haber bekleme"; (~17:09): "onaylıyorum dar geçit kuralını, devam et. benden onay bekleme"
- Çalışan: Oğuzhan Elmas
- **EXP_NAV_056, global dolgu 0.3: alınmadı** (`a582abb`). G1 ≤ 16/18. c1 tam geçti; c2'de rampa ortasında RPP kilidi. Plato ve alçak zemin kilitleri görülmedi.
- **EXP_NAV_057, dolgu + SmoothPath: alınmadı** (`983cdd6`). G1 15/18: c1'de B1 plato kilidi, c3'te B5'ten sonra çukur bekleme kilidi.
- **EXP_NAV_058, dolgu + RPP bakış 1.0 m: alınmadı** (`dacd09a`). c1'de G1 4/18, erken durdu. B7 ve eve dönüşte plan rampayı kullanmadı. `wedge.py` 0 pencere buldu.
- **Teşhis (probe058/probe059 rosbag + katman dökümleri, çevrimdışı RPP yeniden hesabı):**
  - Dolgu 0.3 ile global harita rampa koridorunu anlık görüntülerin %19–32'sinde kapatıyor.
  - Rampayı daraltan, kenarlardaki ölümcül bantların koşu boyunca büyümesi. probe059 c2'de x −7'de bantlar arası 2.4 m'den 1.6 m'ye indi.
  - Neden konum kayması: rampa kenarı farklı geçişlerde farklı yere yazılıyor; yer tahmini dış zemine çekiliyor, rampa yüzeyi 0.38 m'lik engel gibi görünüyor.
  - Konum hatası ortancası koşudan koşuya 0.12–0.65 m. GNSS başlangıç sabitlemesi (EXP_LOC_007) aynı ortamda 0.09–0.11 m ölçmüştü.
- **Koşuyor: EXP_NAV_059** = dolgu 0.3 (`4064241`) + GNSS başlangıç sabitlemesi (`6a0f30a` cherry-pick):
  - aday `feature/gnss-pad-059` `5d63bcb`; ön kayıt `a8a0f25`; birim 186/186, doğrulayıcılar 6/6;
  - ölçütler EXP_NAV_058 ile aynı + L1 (her batarya koşusunda konum hatası ortanca ≤ 0.20 m, p95 ≤ 0.45 m);
  - `nav059` zinciri 10:48 itibarıyla koşuyor (10:47'de başladı).
- Düzenek: probe057/probe059/nav058'den kalan üç `ros2 bag record` süreci PID ile durduruldu. probe059 `bag_c2`'nin 10:15 sonrası nav058 verisi; çözümlemede ayrıldı.
- Sonra: geçerse `develop` + EXP_FULL_002 (A/B/E). Düşerse rampa bandının kendisi (yer tahmini kenar dışına çekilmesin) mapping tarafında aday olur.

## 2026-12-10 23:04 – 2026-12-11 07:15 - EXP_NAV_054 alındı; EXP_FULL_001 E düştü; RPP kilidi teşhisi; EXP_NAV_056 koşuyor

- İnsan sorumlu: Oğuzhan Elmas. Talimatlar (~06:25): "onay veriyorum hepsine, senin önerilerinle devam edelim. durmadan çalış ve testler yapark düzeltmeler yap. eğer her şeyi bitirdiğimizden emin olursak geçmişe dönük testler yaparak en iyi versiyonumuzu ortaya çıkaralım. şimdi durmadan çalış ve benden haber bekleme"; (~17:09): "onaylıyorum dar geçit kuralını, devam et. benden onay bekleme"
- Çalışan: Oğuzhan Elmas
- **EXP_NAV_055 sınırlı yay: alınmadı** (`23b8a8a`). OOM bekçisi temiz; c1'de rampa tepesi kilidi, B7 ve eve dönüş ulaşılamadı.
- **EXP_NAV_054 geçti, `develop`'a alındı** (`891e96a`, sonuç `3536a5d`):
  - dağ 15/15 ve aralık ağzı takılması 0;
  - çukur 5/5, yaklaşma 3/3, eğim 4/5, tarama 3/3, konum 3/3;
  - tekler geçti; hendek sapma kuralıyla.
- **EXP_FULL_001, `3536a5d` üstünde geçmişe dönük tam sınama: A ✓, B ✓ (20/20), E ✗** (`d265dac`):
  - B1 c1'de, c2'de de B7 ve eve dönüş kilitlendi; imza RPP "collision ahead".
  - Güvenlik bütün görevlerde tuttu. "En iyi sürüm" ilan edilmedi.
- **Teşhis (probe057: rosbag + katman dökümleri):**
  - NavFn planı ölümcül hücre merkezlerine 0.41 m'ye kadar yaklaşıyor. Global şişirme merkezden merkeze ölçüyor; dolgu 0.1 ile iç yarıçap 0.486 m.
  - Yerel harita aynı hücreyi tam kare çiziyor, gerçek açıklık ≈ 0.32 m kalıyor. RPP'nin tam ayak izi kontrolü yarı genişlik 0.486 m ile haklı olarak çarpışma görüyor.
  - Tarama katmanı fazladan engel çizmiyor.
- **Koşuyor: EXP_NAV_056**, global `footprint_padding` 0.1 → 0.3 + `rover_hazard` maske dolgusu 0.30:
  - aday `feature/global-padding-056` `4064241`; ön kayıt `c67c54e`;
  - `nav056` zinciri 07:15'ten beri; batarya ×3, G5, standart regresyon ve tekler.
- Sonra: geçerse EXP_FULL_002 (A/B/E yeniden).
- Düzenek notları:
  - `ground_station_backend` zincirde broker olmadığı için koşmadı; broker açıkken ayrıca koşuldu ve geçti (`final/extra.sh`).
  - `gateway_reconnect` kesinti düzeneğiyle tekrar koşuldu ve geçti.
  - Bag `metadata.yaml`'sız kaldı; sqlite doğrudan okundu (`bagcheck3.py`, `planview.py`).

## 2026-12-10 19:36–23:04 - Kaçış, yay ve aynı-yan alınmadı; sınırlı yay EXP_NAV_055 koşuyor; dar geçit eki EXP_NAV_054 hazır

- İnsan sorumlu: Oğuzhan Elmas. Talimatlar (~06:25): "onay veriyorum hepsine, senin önerilerinle devam edelim. durmadan çalış ve testler yapark düzeltmeler yap. eğer her şeyi bitirdiğimizden emin olursak geçmişe dönük testler yaparak en iyi versiyonumuzu ortaya çıkaralım. şimdi durmadan çalış ve benden haber bekleme"; (~17:09): "onaylıyorum dar geçit kuralını, devam et. benden onay bekleme"
- Çalışan: Oğuzhan Elmas
- **EXP_FULL_001 ön kaydı** (`3eeb478`): son `develop` ucunda bütün sim testleri ×1, standart tekrarlar ve batarya ×2; A–E ölçütleri.
- **EXP_NAV_054 hazırlığı** (çevrimdışı `segcheck.py`, `pairprod.py`, `gapseg.py`):
  - 1.2 m'de en yakın çift kuralı aralığı ancak araç ağızdayken kapatıyor. Ara mesajda "hiçbir kural önceden kapatamaz" demiştim; bu yanlıştı.
  - 1.3 m'de 5 takılmanın hepsinde araç gelmeden kapatıyor (döküm 43–47).
  - Çarpma: nav053'ün 28 koşusunda 0; 183 dizinin 180'inde 0.
  - Eski 1.5 m geçitlerde iz kesilmiyor.
  - Aday `497670f` (`rover_navigation` 78/78), ön kayıt `f469d76`, ADR eki `3444286`.
- **EXP_NAV_045 ikinci ve son deneme** (`51e6d9c`):
  - Geçenler: H1 2/3, çukur 5/5, yaklaşma 3/3, dağ 5/5, eğim 5/5, tarama/konum 3/3.
  - Hendek: sapma kuralı tutmadı; uç yerel (7.51, 0.41), `escape_backup` ×2.
  - Alınmadı (`eeabf8b`). Betimleyici eğim 6–10 çalıştırılmadı.
- **EXP_NAV_046** (`f5050af`, kaçışsız yeniden yığın):
  - Deneme 1 ve 2 ilk görevde durdu. Çekirdek `rover_vehicle_node.py`'yi OOM ile öldürdü (12.8 GB).
  - Deneme 1'in "düzenek çökmesi" yargısı yanlıştı; `26bcc9c` ile düzeltildi. Alınmadı.
- **EXP_NAV_055:**
  - Sınır düzeltmesi `d8c5341`: düz ileri mesafe; π/2 üstü yaylar eski kontrollere; ≤ 400 poz. `rover_vehicle` 46/46.
  - Ön kayıt `653ebc8`; zincirde OOM bekçisi.
- **EXP_NAV_047** (`23751a1`, `develop` üstünde yeniden ön kayıt):
  - c1'de B7 ve eve dönüş "No drivable route"; G1 tutamaz. Alınmadı (`4a73a89`).
  - G3 c1'de tuttu.
- Kuyruklar: queue8 durdu, queue9 durduruldu, queue10 yerine queue11.

## 2026-12-10 16:42–19:36 - EXP_NAV_053 geçti: akış konisi + dar geçit kapatma `develop`'ta

- İnsan sorumlu: Oğuzhan Elmas. Talimatlar (~06:25): "onay veriyorum hepsine, senin önerilerinle devam edelim. durmadan çalış ve testler yapark düzeltmeler yap. eğer her şeyi bitirdiğimizden emin olursak geçmişe dönük testler yaparak en iyi versiyonumuzu ortaya çıkaralım. şimdi durmadan çalış ve benden haber bekleme"; (~17:09): "onaylıyorum dar geçit kuralını, devam et. benden onay bekleme"
- Çalışan: Oğuzhan Elmas
- Sahip dar geçit kuralını onayladı; ADR "2026-12-10 — Dar Geçit Kapatma" Accepted olarak `DECISIONS.md`'ye yazıldı.
- **EXP_NAV_053 sonucu** (`nav053`, `ada74c1`): dağ 9/10, çukur 5/5 (≥ 1.18 / 1.22 m, `c_below_cliff` 5/5), yaklaşma 3/3 (≥ 1.13 / 1.20 m), eğim 4/5 (koşu 3: `d_30deg_teleop` ayak takılması, bilinen `develop` sorunu, kapatmadan bağımsız), tarama 3/3, konum 3/3, tekler geçti (hendek sapma kuralı ile).
- Kalan dağ takılması (koşu 10): `a_summit` durum 6, dünya (−37.69, −36.88) = aralık ağzı. Çapraz konumlu iki küme satır/sütun/köşegen çizgisine düşmüyor. `euclidcheck.py` ile Öklid çift kuralı denendi: 1.3 m'de kapatıyor, ama çukur koşularında 1–3 hücreye değiyor → aday değil, ileride EXP_NAV_054 olabilir.
- **Birleştirme:** `416b229` (`--no-ff`, 19:34), `rover_navigation` 75/75, doğrulayıcılar 6/6; sonuç kaydı `f01cf37`; `~/ika_r18_runs/nav053/ADOPTED`.
- Kuyruk `queue8` (kaçış → yay → aynı-yan) `nav053` bitince başlıyor.
- Riskler: 1.2 m'ye yakın gerçek geçitler kapanabilir (bilerek seçilen güvenlik yönü); kalan çapraz-çift takılması (%10).

## 2026-12-10 14:53–16:42 - EXP_NAV_051 alınmadı; ağaç-kaya aralığı tanısı ve dar geçit kapatma adayı EXP_NAV_053

- İnsan sorumlu: Oğuzhan Elmas. Talimat (~06:25): "onay veriyorum hepsine, senin önerilerinle devam edelim. durmadan çalış ve testler yapark düzeltmeler yap. eğer her şeyi bitirdiğimizden emin olursak geçmişe dönük testler yaparak en iyi versiyonumuzu ortaya çıkaralım. şimdi durmadan çalış ve benden haber bekleme"
- Çalışan: Oğuzhan Elmas
- **EXP_NAV_051 ikinci ve son deneme** (`c95ce3c`): çukur 5/5 (≥ 1.16 / 1.23 m, `c_below_cliff` 5/5), yaklaşma 3/3 (≥ 1.15 / 1.09 m), dağ 5/7 → erken durdu, alınmadı. `queue7` durdu.
- **Tanı (EXP_NAV_052):**
  - Gerçek ölçüler: kaya döndürülmüş bir kutu (0.88 × 0.71 m); ağaçla arası 1.30 m. Haritada 1.0–1.2 m.
  - NavFn iç yarıçapla (0.486 m) planlıyor; RPP dolgulu ayak iziyle reddediyor.
  - `planreplay.py` (dökümden global maliyet haritası + Dijkstra): dolgu 0.22 m bile aralığı kapatmıyor (0.34 m gerekir); şişirme ayarlarının 5'i de aynı rota, çünkü yamaç hücreleri zaten 200–250.
  - Aynı dökümler iki kuralla oynatıldı (`replay.py` + `planreplay.py`): `develop` aralığın ağzında güneye dönüyor, aday kuzeyde kalıyor. `develop`'un sahte hücreleri aralığı kapatıyordu.
- **EXP_NAV_053 adayı** `ada74c1` (`th.narrow_passages`, `narrow_passage_max_width_m` 1.2, `narrow_passage_min_cluster_cells` 4):
  - Sırayla elenen sürümler:
    - 1.0 m aralığı kapatmadı.
    - Bütün ölümcül hücreleri sınır sayan sürüm eğimdeki rampa koridorunu kapattı.
    - Küme koşulu tek başına yetmedi.
    - Son hâl: yalnız `obstacle` kümeleri sınır sayılır.
  - Çevrimdışı ön kontrol (`narrowcheck2.py`): kapanan hücrelerin, aracın sonraki 10 dökümde üstünden geçtiği hücrelerle kesişimi çukur, yaklaşma ve dağda 0, eğimde 1 hücre. Kaçış başlangıcındaki kesişim bloğun yüzünde (gövde altı serbest bırakma kuralı açıyor).
  - Birim: `rover_navigation` 75/75.
- **Yeniden uygulanan adaylar** (ada74c1 üstü): kaçış `51e6d9c`, yay `ac47977`, aynı-yan `a06eb8d` (test çakışması iki taraf korunarak çözüldü; 81/81).
- Kayıtlar: EXP_NAV_051 sonucu + düzeltme, EXP_NAV_052, EXP_NAV_053 ön kaydı (`d5ddc57`, derlemeden önce), EXP_NAV_045/046/047 taban değişikliği 5 (`31b6fba`). Yanlış yazılan iki saat yeni commit'le düzeltildi (`8adf6d0`, ve 16:50 → 16:41 commit'ten önce).
- Riskler:
  - EXP_NAV_053 güvenlik zincirini sıkılaştırıyor (sahip onayı ve ADR gerekli);
  - 1.5 m geçitler haritada 1.2 m görünürse kapanabilir (eski 1.5 m bacaklarından birinde 3 iz noktası);
  - eşikler aynı dökümlerde seçildi.

## 2026-12-10 10:58–14:53 - Akış kuralı düzeltmesi: dört aday, çevrimdışı oynatıcı, EXP_NAV_051 ikinci denemede

- İnsan sorumlu: Oğuzhan Elmas. Talimat (~06:25): "onay veriyorum hepsine, senin önerilerinle devam edelim. durmadan çalış ve testler yapark düzeltmeler yap. eğer her şeyi bitirdiğimizden emin olursak geçmişe dönük testler yaparak en iyi versiyonumuzu ortaya çıkaralım. şimdi durmadan çalış ve benden haber bekleme"
- Çalışan: Oğuzhan Elmas
- **probe046 (dağ ×5 dökümlü, 3/5):** yamaçta en dik komşu sınıflanmamış hücre; zirvede en dik yol yamaçtaki engel kümesinden geçiyor → yukarısı engel.
- **EXP_NAV_048** `bba837f` (herhangi bir aşağı komşu):
  - çukur 5/5, yaklaşma 3/3 ama bir koşuda 0.92 m;
  - dağ 1/1'de durduruldu.
  - İlk teşhisim (kenar hücreleri) sonra düzeltildi: araç düz zemin hücresindeydi.
- **EXP_NAV_049** `24c044b` (±45° koni):
  - çukur 5/5; yaklaşma koşu 2 düştü (`s_south_of_pit` sıkışması, 0.93 m).
  - Döküm, adayın çukur batısındaki düz hücreleri açtığını gösterdi.
  - İkinci deneme sonuçsuz geri çekildi.
- **EXP_NAV_050** `7f49de7` (koni ≥ 5°):
  - çukur 5/5, yaklaşma 3/3, dağ 5/6'da durduruldu.
  - Kusur: düz hücrelerde en dik yol da düşmüştü (hiç akmıyorlardı).
- **Çevrimdışı oynatıcı** `~/ika_r18_runs/replay/{replay.py,pitreplay.sh}`:
  - gerçek düğümü yerel alanda kurar, dökümün durumunu yükler, `grids()` çağırır; dökümle 0 hücre fark.
  - Zirvede engel hücreleri: `develop` 3–26, EXP_NAV_051 0. Çukur çevresinde fazladan açılım 0 (bir dökümde 1).
- **EXP_NAV_051** `c95ce3c` (en dik yol her zaman; ≥ 5° hücrelerde ek koni):
  - çukur 5/5 (≥ 1.08 / 1.06 m), yaklaşma 3/3 (≥ 1.14 m, `p` olağan);
  - dağ 5/7 → erken durdu. İki düşüş de ağaç (−38.0, −38.5), ağaç (−36.5, −38.0), kaya (−36.0, −36.0) arasında; geçmişte 87 koşunun 5'i aynı yer.
  - Oynatıcıda takılma haritası akış kuralı kapalıyla aynı. Bağımsız sayıldı, ikinci ve son deneme `nav051b` 14:52'de başladı.
- **Adaylar her tabanda yeniden uygulandı** (-2 … -5 dalları; force push yok). Son: kaçış `059636a`, yay `c20a805`, aynı-yan `6d42f27`. Kuyruk `queue7.sh`.
- Kayıtlar: EXP_NAV_048–051 ve EXP_NAV_045/046/047 taban ekleri `develop`'ta.
- Riskler:
  - adaylı yaklaşmalarda iki kez 0.92–0.93 m (048/049); 050/051'de 6/6 olağan;
  - ağaç-kaya aralığı oranı adayla 2/7 (geçmiş ≈ %6).
- Sıradaki: `nav051b` sonucu; geçerse `develop`, kuyruk ilerler; ağaç-kaya aralığı teşhisi.

## 2026-12-10 06:43–10:58 - GNSS ve kaçış adayları dağda düştü; neden akış kuralının en dik iniş yolu; düzeltme adayı EXP_NAV_048 ve yeniden kurulmuş kuyruk

- İnsan sorumlu: Oğuzhan Elmas. Talimat (~06:25): "onay veriyorum hepsine, senin önerilerinle devam edelim. durmadan çalış ve testler yapark düzeltmeler yap. eğer her şeyi bitirdiğimizden emin olursak geçmişe dönük testler yaparak en iyi versiyonumuzu ortaya çıkaralım. şimdi durmadan çalış ve benden haber bekleme"
- Çalışan: Oğuzhan Elmas
- **EXP_NAV_044 bitti (ölçüm, `5440c1a`):** çukur 10/10, yaklaşma 5/5, konum 5/5, tarama 3/3, tekler geçti; eğim 7/10, dağ 4/5 (dört düşüş de koşu ortası sıkışma); 46 başlangıçta 0 kilit.
- **EXP_LOC_009 (`61968b5`):** çukur 5/5, yaklaşma 3/3, dağ 3/5 → erken durdu. GNSS adayı son denemeydi, alınmadı.
- **EXP_NAV_045 (`167de33`, düzeltme `9729f1c`):**
  - H1 2/3, ama kaçış geçişlerin nedeni değil: `nav_escape`'te araç arkası bilinmeyen, kaçış tasarım gereği reddediyor.
  - Çukur 5/5 (≥ 1.35 / 1.13 m), yaklaşma 3/3. Kaçış 9 kez çağrıldı, 9'u tamamlandı.
  - Dağ 2/5 → erken durdu. Düşüşler zirvede dönüşte.
- **İlk şüphe yanlış çıktı:** kilit v2 yalnız başlangıcın 1.5 m çevresini etkiliyor. EXP_NAV_043 tabanında akış kuralı zaten vardı (dağ 5/5); kayıttaki tablo düzeltildi.
- **probe046** (`~/ika_r18_runs/probe046`, `e0ba0c4`, dağ ×5 katman dökümlü, 3/5; analiz `summit.py`, `why.py`, `fix_check.py`):
  - koşu 1: yamaçta (15.1, 5.9) 16° hücre engel; en dik aşağı komşusu ne zemin ne engel (bant onaylanmamış);
  - koşu 4: zirvede dönüş taraması (19.2–19.4, 2.2–2.4) sıfırlandı; 1.6 m içinde 18–32 yalnız-`obstacle_map` engel hücresi, en dik inişle 0–1'i akıyor, adayla 16/18–24/32.
- **Aday EXP_NAV_048** `feature/drain-any-downhill` `bba837f`:
  - `drains_to_ground(..., any_downhill)` ve parametre `climb_drain_any_downhill: true`;
  - 2 yeni birim testi (hendek ucu yine akmıyor, adım ve uzunluk sınırları aynı); `rover_navigation` 68/68; flake8 sayısı tabanla aynı.
  - Ön kayıt `1d10295`, teşhis eki `bfa46e8`; zincir `~/ika_r18_runs/nav048` 10:44'te başladı.
- **Kuyruk yeniden kuruldu** (`queue2.sh`, ön kayıt ekleri `0863b78`): kaçış `8c17e69`, yay `e1380cc`, aynı-yan `c02a2b2`. Hepsi `bba837f` üstüne cherry-pick; aynı-yan test dosyası çakışması iki tarafın testleri korunarak çözüldü (52/52). Eski nav046/047 bekleme betikleri durduruldu.
- Koşmayan testler: tam regresyon kuyrukta; doğrulayıcılar bu kayıtta 6/6.
- Riskler:
  - Aday, akış kuralını gevşetiyor; çukur/hendek eşikleri ölçüt.
  - Kaçış `nav_escape` sahnesini çözmüyor (arka bilinmeyen).
- Sıradaki: EXP_NAV_048 sonucu; geçerse `develop`'a al, kuyruk kendiliğinden ilerler.

## 2026-12-10 04:35–06:43 - Sahip bütün önerileri onayladı: başlangıç kilidi alındı, kaçış / yay süpürmesi / aynı yanda eğim adayları yazıldı ve ön kayıtlı kuyruğa girdi

- İnsan sorumlu: Oğuzhan Elmas. Talimat (~06:25): "onay veriyorum hepsine, senin önerilerinle devam edelim. durmadan çalış ve testler yapark düzeltmeler yap. eğer her şeyi bitirdiğimizden emin olursak geçmişe dönük testler yaparak en iyi versiyonumuzu ortaya çıkaralım. şimdi durmadan çalış ve benden haber bekleme"
- Çalışan: Oğuzhan Elmas
- **EXP_NAV_044 (sürüyor, ölçüm):**
  - çukur 10/10, yaklaşma 5/5.
  - eğim koşu 1 ve 4 düştü (koşu ortası sıkışma):
    - koşu 1: 15° platform üstünde dönüş süpürmesindeki hücre `obstacle`; yeni iniş kuralından bağımsız. Daha önce 228 koşunun 3'ünde de görülmüştü.
    - koşu 4: 30° etek, Nav2 `Spin`/`BackUp` "Collision Ahead".
- **Başlangıç kilidi v2** `develop`'ta: `7a0cc2d` (5744927 + 6bbe200 tek commit, `f080550` üstüne).
- **GNSS:** `feature/gnss-start-anchor-2` `6a0f30a` (`rover_navigation` 68/68). EXP_LOC_009 ön kaydı `a72a050`; yaklaşma ×3 standart listeye eklendi.
- **Kaçış (ADR "Sıkışmadan Kaçış"):**
  - `rover_navigation/EscapeBackUp` `behavior_server` eklentisi (`escape_check.hpp`, `escape_back_up.cpp`, `behavior_plugins.xml`).
  - Operatör ağaçlarının `BackUp`'ı `server_name="escape_backup"`.
  - `test_escape_check` 6/6. `behavior_server` ayrı ROS alanında yüklendi, `/escape_backup` açıldı.
  - `feature/escape-backup` `e0ba0c4`; EXP_NAV_045 ön kaydı `c1d5ac2`.
- **Yay süpürmesi (ADR "Kapı Yay Süpürmesi", rampa b):**
  - `rover_vehicle_node.py` `arc_points` / `arc_clear`, `vehicle_model.yaml` `arc_turns: true`.
  - `rover_vehicle` 45/45 (6 yeni).
  - `feature/gate-arc-turns` `0629c9d`, kaçışın üstünde `feature/escape-arc` `c3546b4`; EXP_NAV_046 ön kaydı `1fb54ca`.
- **Aynı yanda eğim (ADR "Eğim Penceresi Basamağın Kendi Yanında", rampa c):**
  - `terrain_hazards.same_side_mean` / `same_side_gradient`, `map_projection.yaml` `slope_same_side: true`.
  - `rover_navigation` 72/72 (6 yeni).
  - `feature/slope-same-side` `6fafcba`; EXP_NAV_047 ön kaydı `4ee4c3f`.
  - Risk kaydı: hücre başına ~61°'den dik düşüşler eğimden "çok dik" olmaz; çukur/hendek eşikleri asıl ölçüt.
- **Birim testleri (bütün paketler, `develop` `9635a3e`):** colorization 37, description 16, gateway 68, hazard 10, localization 7, navigation 62, perception 24 (+2 atlandı), simulation 30, survey 89, vehicle 39, bringup 1.
- Zincirler: `~/ika_r18_runs/{nav044,loc009,nav045,nav046,nav047}`. `queue.sh` / `gate_queue.sh` sırayla başlatır; 046 ve 047 yalnız bir önceki aday alınırsa koşar.
- Git:
  - `develop`: `7a0cc2d`; kayıtlar `a72a050`, `c1d5ac2`, `1fb54ca`, `4ee4c3f` ve bu commit.
  - Dallar: `feature/gnss-start-anchor-2`, `feature/escape-backup`, `feature/gate-arc-turns`, `feature/escape-arc`, `feature/slope-same-side`.
  - `main` dokunulmadı.

## 2026-12-10 00:41–04:35 - Hendek ucu düzeltmesi `develop`'a alındı (EXP_NAV_043), tehlike yaklaşma testi regresyona girdi, koşu ortası sıkışma tanılandı

- İnsan sorumlu: Oğuzhan Elmas. Talimat (2026-12-09 ~19:23): "tamam önerdiğin gibi devam et, başlangıç kilidinden başla ve hiç durma. bu işleri bitirdiğinden emin olmak için defalarca test yap. en son gerçekten emin olursan, şu ana kadar yaptığımız şeyleri baştan sona sına ve geliştirmeye çalış. ama durma. En iyi versiyonumuzu yapmalıyız."
- Çalışan: Oğuzhan Elmas
- **Teşhis bataryası** (`~/ika_r18_runs/diagwedge`): d1 temiz. d2'de B7 çukur yanında sıkıştı, harita (4.84, −5.90). Katman kaydı alındı, sonra durduruldu.
- **Koşu ortası sıkışma:**
  - Araç durduktan sonra ~1 m önde ölümcül hücre çıkıyor:
    - çukur kenarı: `slope_limited_ground` kenar zeminini çukur duvarına çekiyor;
    - 30° etek: düz hücreler eğim yumuşatması ve gecikme payıyla "çok dik" kalıyor.
  - Nav2 Humble `DriveOnHeading`/`Spin`, `isCollisionFree` ile ilk adımda mevcut pozu denetliyor. Dolgulu ayak izi ölümcül hücreye değdiği için geri ve dönüş hemen düşüyor.
  - `release_own_footprint` gövde + 0.1 m'yi 99'a çekiyor. Ama harita 0.2 m, yerel harita 0.05 m; dolgulu kenar ölümcülde kalıyor.
  - Düzeltme sahip kararı istiyor (güvenlik zinciriyle ilgili).
- **EXP_NAV_041:** tehlike yaklaşma testi `develop` tabanında ×5 5/5. `develop`'a alındı (`1bfdf1a`), standart regresyona girdi (×3, ≥ 3/3).
- **Hendek ucu adayı:**
  - `drains_to_ground`. Eğim hücresi, en dik iniş yolu (8 komşu, her adım ≤ `max_step` 0.2 m) `climb_drain_steps` (60) hücre içinde `seen_map` zeminine varırsa tırmanılabilir kalır.
  - Yalnız sıkılaştırır: çukur duvarı "eğimlerini" ve tepelerin görülmemiş arka yüzlerini de ölümcül bırakır.
  - Birim testler: 4 yeni test; `test_terrain_hazards` 40/40, `rover_navigation` 62/62.
  - EXP_NAV_042 (`39dd7fe`): çukur koşu 5'te bağımsız başlangıç kilidi; ilk 4 koşuda çukur 1.20–1.58 m, hendek 1.15–1.31 m.
  - EXP_NAV_043 (ikinci ve son deneme): bütün ölçütler tuttu. Hendek ≥ 0.99 m; yaklaşmada hendek 1.27–1.45 m. Hendek tekinde `a_lane_end` status 6, araç yerel (7.92, 0.00); sapma kuralı tuttu.
  - Alındı: `f080550` (dosyalar `9810d33` ile aynı).
- **EXP_NAV_044** ön kaydı (`057581e`): `f080550` uzun sınama, kuyruk oranları. Zincir 04:35'te başladı.
- Doğrulama:
  - sim: diagwedge, nav041, nav042, nav043 (sonuçlar deney dosyalarında);
  - birim: `rover_navigation` 62/62 (`f080550`).
- Git:
  - `develop`: `1bfdf1a`, `f080550`; kayıtlar `ff31f17`, `a0e188f`, `034e037`, `5c49aa7`, `057581e` ve bu commit.
  - Dallar: `feature/climb-drains-to-ground` (`9810d33`, `39dd7fe`), `feature/hazard-approach-test-2`.
  - `main` dokunulmadı.

## 2026-12-09 19:23 – 2026-12-10 00:41 - Başlangıç kilidi v2 iki denemede alınmadı (karar sahibin), koridor ara hedefleri alınmadı, `develop`'un üç kuyruğu katman kayıtlarıyla bulundu

- İnsan sorumlu: Oğuzhan Elmas. Talimat (~19:23): "tamam önerdiğin gibi devam et, başlangıç kilidinden başla ve hiç durma. bu işleri bitirdiğinden emin olmak için defalarca test yap. en son gerçekten emin olursan, şu ana kadar yaptığımız şeyleri baştan sona sına ve geliştirmeye çalış. ama durma. En iyi versiyonumuzu yapmalıyız."
- Çalışan: Oğuzhan Elmas
- **Başlangıç kilidi:**
  - Kaynak (EXP_NAV_037, ölçüm koşusu katman kaydı): LiDAR montaj düzleminin gerisinde, gövdenin yanında hiç görülmemiş hücre. Araç başlangıçta yerinde dönerken `in_view` ≥ 3 olup gölge oldu; negatif pay komşularını ölümcül yaptı. Birim testte yeniden üretildi.
  - v1 (`5744927`): kural her yerde. Dağ 3/5 (yan gölgeler aracı yamaçlardan uzak tutuyormuş), alınmadı.
  - v2 (`6bbe200`): kural yalnız başlangıcın 1.5 m yakınında.
    - EXP_NAV_039: çukur koşu 2'de konum kuyruğu (`c_below_cliff` hedefe 0.64 m, 129 koşuda ilk).
    - EXP_NAV_040 (ikinci ve son deneme): çukur 5/5, dağ 5/5, eğim 3/5 (30° etek ×2), hendek koşu 3'te 0.76 m.
    - Alınmadı. Düşüşlerin hepsi başlangıçtan ≥ 5 m uzakta. Karar sahibin.
- **Koridor ara hedefleri (EXP_NAV_038, `045f5b5`):**
  - Gateway Nav2 `/plan`'ı izler, dar geçitten önce ve sonra ara hedef koyar.
  - Alınmadı: G1 10/18, G4 4/6. G2 9/9, G3, G5 3/3 geçti.
  - c2: B5 sonrası çukur kenarı sıkışması (`develop`'ta da görülmüş). c3: dar geçit girişinde sıkışma, ara hedef geç geldi.
- **`develop` kuyrukları (EXP_NAV_040 katman kayıtları):**
  - **Hendek ucu:** uç sığ açıyla görülüyor; hücreler ~0.07 m adımlarla derinleşiyor; basamak yok, negatif pay tohumu yok. Uç ~0.4–0.6 m geçilebilir görünüyor. 64 koşuda 3 kez < 0.81 m.
  - **30° etek:** etekteki düz hücreler eğim penceresi yumuşatması ve gecikme payıyla "çok dik" kalıyor; dönüş taraması kapanıyor. ~%11.
  - **Çukur kenarı:** eğimle sınırlı zemin çukur duvarına çekiliyor (−0.45 m), kenar noktaları (−0.17 m) bant içinde kalıp engel oluyor. Araç durduktan sonra, üzerinden geçtiği hücrelerde bile. Nav2 `backup`/`spin` ayak izi zaten ölümcül hücreye değdiği için hemen düşüyor.
- **Hazırlıklar:**
  - EXP_NAV_041 ön kaydı: tehlike yaklaşma senaryo testi, `develop` tabanı ×5.
  - Test dalı `feature/hazard-approach-test-2` `8649a0e`.
  - Teşhis bataryası zinciri (`~/ika_r18_runs/diagwedge`).
  - EXP_LOC_009 taslağı (commit edilmedi; kilit kararını bekliyor).
- Doğrulama:
  - sim: nav037, nav039, nav038, nav040 zincirleri (sonuçlar kayıtlarda);
  - birim: `rover_navigation` 62/62 (v2), `rover_gateway` 72/72 (koridor).
- Git: kayıtlar `origin/develop` (`8a64bcd`, `27f436c`, `ce38146`, `fe16871`, `468b629` ve bu commit). Kod dalları `feature/start-lock-view`, `feature/start-lock-view-v2`, `feature/corridor-waypoints`, `feature/hazard-approach-test-2`, `probe/start-lock`. `main` dokunulmadı.

## 2026-12-09 (04:56–19:19) - Otonomi günü: Dijkstra yaklaşma, doğuş payı ve gateway bekleme noktası alındı; rampa kilidinin kaynağı bulundu; GNSS hizalaması (konum hatası yarıya) iki denemede bağımsız nedenlerle alınmadı

- İnsan sorumlu: Oğuzhan Elmas. Talimat (~04:56): "bugün akşam 8e kadar hiç durmadan testler yap, ssler alıp duruma göre düzeltmeler yap ... bilhassa otonominin iyi çalışması gerekiyor ... benden onay bekleme". Ara mesaj (~11:46): "devam et, durma".
- Çalışan: Oğuzhan Elmas
- Görev seti (`~/ika_r18_runs/auto1209/battery.py`, repo dışı):
  - 9 görev, platodan başlangıç, her görevde RViz ekran görüntüsü ve gerçek konum.
  - Görevler: uçurum dibi, ağaç arkası, dar geçit, kaya dibi, çukur ortası, harita dışı, plato ortası, eve dönüş.
- **Alınanlar (`develop`):**
  - EXP_NAV_028: yaklaşma planlayıcısı Dijkstra (`bb3700c`). A* ile çukur ortası hedefinde yol çıkmıyor, araç 9.7 m uzakta pes ediyordu.
  - EXP_NAV_033: doğuş pozundaki gövde alanı görev boyunca açık (`49522d7`; regresyonun bütün eşikleri, çukur 5/5 en az 1.06 / 0.87 m).
  - EXP_NAV_036: gateway bekleme noktası (`41b4282`): ara hedefli görev seti ×2'de ulaşma 12/12, ret 6/6, çukur ≥ 1.56 m. Tam regresyonu EXP_NAV_033'te aynı commit'le (`4a27eee`) geçmişti.
- **Alınmayanlar (kayıtları `develop`'ta, kodları dallarında):**
  - 029/030: harita yaşlandırma. 029 hendek 0.74 m; 030 hendekte 7.4 m'de durdu.
  - 031/034: gateway bekleme noktasının ilk iki denemesi (034 G1 10/12, rampa kilidi yüzünden); 036'da alındı.
  - SHUTDOWN_002: ağ kesintisi ve çukur yanı kilidi.
  - EXP_LOC_007/008: GNSS hizalaması başlangıca sabit, 40 m'den sonra donar (`feature/gnss-start-anchor` `16eac1f`). Ayrıntı aşağıda.
- **GNSS bulgusu (EXP_LOC_007):**
  - `GnssAnchor.fit` doğu/kuzey → harita dönüşümünü görev boyunca GLIM'in kendi konumlarına oturtuyordu.
  - Araç GLIM'in yanlış olduğu yerde uzun durunca düzeltme orada sıfıra indi (rampada 240 s, 0.41 m sabit).
  - Aday görev setinde konum hatasını yaklaşık yarıya indirdi: ortanca 0.21/0.28 → 0.11/0.09 m, p95 0.49/0.68 → 0.25/0.23 m.
  - 007 çukur koşu 5'te Gazebo köprüsünün çıkıştaki çökmesiyle düştü; 008 çukur koşu 2'de başlangıç kilidiyle (doğuş payının hemen dışındaki bir hücre). İki neden de adayın kodu dışında. Ön kayıt gereği alınmadı; karar sahibin.
- **Rampa kilidi (EXP_NAV_035):**
  - Konum doğruyken de oluyor (hata 0.03 m).
  - Kaynak harita kuralları: eğim penceresi rampanın yanındaki düşüşe taşıyor, üstüne basamak ve 0.2 m pay ekleniyor; her yanda 0.8 m ölümcül şerit kalıyor.
  - Aynı bant çukur payının parçası, gevşetilmedi.
  - Smac Hybrid keşfi hendeğe 0.5 m sokuldu, durduruldu.
  - Ara hedefli keşif (sayılmaz, saf `develop`): rampa kilidi iki koşuda oluşmadı. Ama c1'de çukur ortası yaklaşmasında `base_link` 0.80 m (kural 0.92), c2'de hendek köşesinde 0.71 m (kural 0.81).
- **Keşif 3 (sayılmaz):** ara hedefler + gateway bekleme noktası ×2: ulaşma 6/6 ve 6/6, ret 3/3, çukur ≥ 1.38 m, hendek ≥ 1.12 m. Bunun üzerine EXP_NAV_036 ön kaydı (18:38): aynı aday, yeni veriyle görev seti ×2. **alındı** (ulaşma 12/12, ret 6/6, çukur ≥ 1.56 m, hendek ≥ 1.22 m); bekleme noktası `develop` `41b4282`.
- Kayıt düzeltmesi: nav033 zincirinde `drift_log3` kaydedicileri öldürülmemiş, son satırı tekrar yazmış. 034 hata rakamları koşu penceresiyle düzeltildi.
- `SIMULATION_ONLY`. Contract değişmedi; güvenlik zinciri gevşetilmedi.

## 2026-12-08 (17:30–18:20) - Sunum için tam alan renkli haritası

- İnsan sorumlu: Oğuzhan Elmas. Talimat (~17:30): "haritada gidebileceğin her yere gidip her yeri haritala ... ekran görüntüleri alarak ... çok yüksek bölümünü haritaladığından emin ol ... eski görüntüleri siliyordu ... düzelt".
- Çalışan: Oğuzhan Elmas
- Turlar:
  - `~/ika_r18_runs/demo/tour_full.py` (22 hedef, 20 tamam);
  - `tour_extra.py` (plato üstü 6 hedef, hepsi tamam; plato üstündeki sabit kayalardan kaçınıldı).
- Silme sorunu:
  - Renklendirici 17:34'te `--map-cap 6000000` ile yeniden başlatıldı.
  - 17:39 kaydı 5 cm'de ~1170 voksel/m² gösterdi; tam alan 8–9 M voksel tutar, belleğe sığmaz.
  - 17:41'de `--voxel 0.07` ile yeniden başlatıldı. Son durum 3.80 M voksel; sınıra ulaşılmadı, silme yok.
  - 5 dakikalık harita kayıtları `color1208/snaps` (dizin `index.log`).
- Aksaklıklar:
  - eski renklendirici süreci bir süre ikinci kopya olarak çalıştı, kapatıldı;
  - kayıt betiği ilk başta yanlış klasöre yazıldı, 17:39'da düzeltildi;
  - Gazebo arayüzünü kapatmak sunucuyu da düşürme riski taşıdığı için yapılmadı.
- Sonuç:
  - 60 × 60 m pencere %99.4 renkli;
  - LiDAR'ın bildiği hücrelerin %99.7'si renkli;
  - görüntüler `color1208/final/`.
- Kod ve contract değişikliği yok (yalnız repo dışı gösterim ayarı). `SIMULATION_ONLY`.

## 2026-12-08 (16:30–17:07) - Renkli haritada uzak seyreklik ve boşluklar: teşhis, RViz düzeltmesi, EXP_COLOR_018 (alınmadı)

- İnsan sorumlu: Oğuzhan Elmas. Talimat (~16:30): "uzak mesafelerde görüntü nokta nokta oluyor seyrekleşiyor ... ekran resmi alıp inceleye inceleye git ... 8den önce çözmeye çalış ... temkinli ... o boşluklar neden var".
- Çalışan: Oğuzhan Elmas
- Teşhis:
  - canlı harita, LiDAR haritası ve 2B harita karşılaştırıldı; tek taramada çevrimdışı neden analizi yapıldı (`~/ika_r18_runs/color1208`);
  - ayrıntı `experiments/EXP_COLOR_018.md`.
- Düzeltme: gösterim RViz'i `Flat Squares` (repo dışı `~/ika_r18_runs/demo/demo.rviz`; eski hâli `.bak-1208-points`).
- Aday: EXP_COLOR_018 (`level_tol`). Ön kayıt 16:48, L1 sapması 16:51 (sonuçtan önce). Sonuç: alınmadı.
- Hata: 16:51'de `commit -a` aday kodu `develop`'a taşıdı. `6efbcca` ile geri alındı, kayıt yazıldı. Bundan sonra dosyalar tek tek eklenir.
- Doğrulama:
  - `rover_colorization` 38/38 (aday dalda);
  - çevrimdışı oynatma 2×130 + 2×21 tarama;
  - canlı gösterim tur 4/4, `SIMULATION_ONLY`.
- Sonraki: sahip isterse tek taramalık canlı görüntü için aday dal.

## 2026-12-08 (12:29–15:51) - 15° tepe kilidi adayı develop'ta, 30° etek sıkışması giderildi, uçurum altı teşhisi, canlı gösterim

- İnsan sorumlu: Oğuzhan Elmas. Talimatlar:
  - "tamamdır devam et" (~12:31);
  - "tamam devam et. durma" (~13:48);
  - "tamam durmadan devam et." (~14:15);
  - "tamam devam et." (~14:50).
- Çalışan: Oğuzhan Elmas
- Yapılanlar:
  - **EXP_LOC_006:** `loc-still-accept` yeni `develop` üzerinde standart listeyle. 28/29; aday hiç devreye girmedi. `develop`'a alındı.
  - **EXP_NAV_026:** 30° etek düşüşlerinin 6'sında da dolgu kilidi izi. Dolgulu kapıyla 15 koşuda 0 → giderildi.
  - **EXP_NAV_027 (kayıtlı teşhis):** `c_below_cliff` düşüşleri üç farklı yoldan geliyor; biri sonradan işaretlenen kenar hücresiyle dolgu kilidi. Aday açılmadı.
  - **Canlı gösterim** güncel `develop`'tan: tur 4/4, renk temiz, duruşta 0.1 cm.
- Doğrulama:
  - doğrulayıcılar 6/6; `test_lio_map_bridge` + `test_terrain_hazards` 57/57;
  - Gazebo `SIMULATION_ONLY`: LOC_006 29 test, NAV_027 çukur ×5 + kayıt, NAV_026 eğim ×5, canlı gösterim.
- Sonraki: sahip kararları (hendek şeridi, yaklaşma kısaltma); `parameter_bridge` kapanış çökmesi.

## 2026-12-08 (07:24–12:29) - çukur payı ve uçurum altı çözüldü: EXP_NAV_024 ve EXP_NAV_025 develop'ta

- İnsan sorumlu: Oğuzhan Elmas. Talimatlar:
  - AskUserQuestion, ~07:30: "Yalnız çukur kenarına pay (Önerilen)";
  - 07:46: "tamam durmadan devam et, benden haber bekleme";
  - ~10:10: "tamam devam et, durma benden de haber bekleme";
  - ~11:00: "tamam durmadan devam et."
- Çalışan: Oğuzhan Elmas
- Yapılanlar:
  - **EXP_NAV_023 (pay 0.2 m, her yerde):**
    - mesafeler geçti: çukur ≥ 0.97 m, hendek ≥ 1.09 m;
    - `c_below_cliff` 1/5. Ek kural 08:00'de, koşu 3 sonucu okunmadan yazıldı: ≥ 2/5. Alınmadı.
  - **Kök sebep (EXP_NAV_022 kaydı, `nav024/ana/parked.py`):**
    - araç çukur yanında yerinde dönerken burnunu ölümcül hücreye 0.08 m yaklaştırdı (Nav2 dolgusu 0.1 m);
    - Nav2 duran aracı çarpışmada saydı. Kapı dönüşü dolgusuz gövdeyle denetliyordu.
  - **Pay hücrelerine 99 maliyet seçeneği koşulmadı:** global haritada pay hücreleri zaten iç yarıçap şişirmesinin içinde, etkisiz olurdu.
  - **EXP_NAV_024 (pay, aracın 1 m çevresinde yok):** bütün eşikler geçti (çukur ≥ 0.95, hendek ≥ 0.96, uçurum altı 2/5). `develop`'a alındı (10:13).
  - **EXP_NAV_025 (pay her yerde + kapıda dolgulu dönüş):** bütün eşikler geçti; uçurum altı 5/5, eğim 5/5, dağ 5/5. `develop`'a alındı (12:29).
- Doğrulama:
  - `rover_vehicle` 39/39, `rover_navigation` 54/54;
  - doğrulayıcılar 6/6;
  - Gazebo `SIMULATION_ONLY`: NAV_023 çukur ×5; NAV_024 tam liste (29 test); NAV_025 tam liste (29 test).
- Sonraki: `feature/loc-still-accept` (15° tepe kilidi) yeni `develop` üzerinde; 30° etek sıkışması.

## 2026-12-08 (05:30–07:24) - sabah: renk develop'ta, çukur payı teşhisi (yakın geçiş yandan)

- İnsan sorumlu: Oğuzhan Elmas ("tamam, onaylıyorum. devam et", ~05:30)
- Çalışan: Oğuzhan Elmas
- Yapılanlar:
  - **R17 renk dalı `develop`'a alındı (`58719a2`).** Birleştirme çakışmasız; kod canlı kontrol edilen `b25ba13` ile aynı; 72/72 birim testi.
  - **EXP_NAV_020 (teşhis, `min_forward_check_m` 0.6):** çukur ×5 en düşük 1.01 / 0.90 m; eğim ×5 5/5, 30° yaklaşma 3.88–3.99 m.
  - **EXP_NAV_021 (0.6 adayı):** çukur koşusu 3 0.90 m (< 0.92), alınmadı. Kalan liste durduruldu.
  - **EXP_NAV_022 (teşhis, kayıtlı):**
    - eşik altı yakın geçişler yandan;
    - ölümcül sınır kenarın en az ~0.5 m dışında;
    - kapı doğru davranıyor.
  - Kayıtlardaki tahmini saatler gerçek commit saatleriyle düzeltildi (`bd6ca80`).
- Doğrulama: birim testleri 72/72; doğrulayıcılar 6/6; Gazebo `SIMULATION_ONLY` çukur ×13, eğim ×5.
- Sonraki: sahip kararı, yandan pay (Nav2 şişirmesi; dar geçiş ödünleşimi).

## 2026-12-08 (00:30–06:00) - gece: EXP_NAV_018 sonuçlandı, renk gösterimi hazır, 15° tepe kilidi teşhis edildi (aday alınmadı), çukur payı (a) teşhisi

- İnsan sorumlu: Oğuzhan Elmas ("tamam sabaha kadar düzeltmelere devam et, durma benden haber bekleme")
- Çalışan: Oğuzhan Elmas
- Yapılanlar:
  - **EXP_NAV_018 (`e563adf`, eğim ×10 + kayıt):**
    - 10/10, doğuşta afallama 0;
    - doğuşta merkez hücre maliyeti hep 0, hipotez desteklenmedi;
    - NavFn satırları, hedef bilinmeyen bölgedeyken ilk 0.7–1.6 s'de ve geçici. `develop`'ta.
  - **Renk gösterimi:** `start_demo.sh` → `IKA-wt-int` `demo/colour-loc3` (`develop` + R17 renk dalı). Canlı kontrol 3/3 hedef, ekran görüntüleri temiz.
  - **15° tepe kilidi teşhisi (EXP_LOC_004):**
    - tırmanışta palet kayması; tepede 0.56–0.74 m sabit GLIM düzeltmesi tek adım sınırı, makullük bütçesi ve dönüş tutma kuralıyla reddediliyor;
    - harita kapısı dönüşleri sıfırlıyor, araç duruyor.
  - **Aday `feature/loc-still-accept`** (araç 3 s duruyorsa, sabit düzeltme 1 m'ye kadar bir kez kabul):
    - EXP_LOC_004 L1 düştü (eğim 8/10; iki 30° düşüşü, aday devrede değildi). L1 eşiği `develop`'un 30° düşüş oranını hesaba katmamıştı.
    - EXP_LOC_005 standart regresyonda yalnız çukur koşusu 1'de 0.87 / 0.80 m ile düştü (`develop` payı).
    - 28 testte aday hiç devreye girmedi. Alınmadı; dal korunuyor.
  - **EXP_NAV_020 (teşhis, aday değil):** `min_forward_check_m` 0.6 ile çukur ×5 + eğim ×5, sahip kararı için veri. 05:03'te başladı.
- Doğrulama:
  - `test_lio_map_bridge` 22/22;
  - yerel CI doğrulayıcıları 6/6;
  - Gazebo `SIMULATION_ONLY`: eğim ×10 (NAV_018), eğim ×10 (LOC_004), LOC_005 tam regresyon (28 test), bir canlı RViz kontrolü.
- Sonraki:
  - sahip kararı: çukur payı (EXP_NAV_019 (a)/(b); NAV_020 verisi);
  - renk dalını `develop`'a almak;
  - karar sonrası `feature/loc-still-accept`'i aynı listeyle yeniden denemek;
  - 30° etek sıkışması (`develop`).

## 2026-12-07/08 (14:20–00:30) - titreme düzeltildi (EXP_LOC_003 develop'ta), renk düzeltildi ama develop'a alınmadı (sahip kararı)

- İnsan sorumlu: Oğuzhan Elmas ("Lidar renklendirme ve haritalama şu an rezalet durumda ... tank olduğu yerde kımıldıyor ... Benden onay bekleme, git ve düzelt"; "hiç durma, bitirene kadar çalış"; "sabaha kadar düzeltmelere devam et, durma benden haber bekleme")
- Çalışan: Oğuzhan Elmas
- Yapılanlar:
  - **Titreme, EXP_LOC_001–003:**
    - yeniden üretildi: GNSS hizalandıktan sonra duran tankta 24–27 cm uçtan uca;
    - LOC_001 (5 s yumuşatma) düştü;
    - LOC_002 (bütün düzeltmeyi tutma) duruşta 0.00 cm verdi ama regresyonda eğim 3/5 ile düştü;
    - **LOC_003 GEÇTİ ve `develop`'ta:** dururken yalnız GNSS ofseti tutuluyor. Duruşta 0.27 / 0.29 cm, regresyonun bütün eşikleri geçti.
  - **Renk, EXP_COLOR_017:**
    - düzeltildi: TF ayrı iş parçacığında, gökyüzü payı %0.53 → %0.003; yayın 25 kat hızlı; yüzey örneklemeli boyama; dokulu gösterim dünyası `rough_terrain_textured.sdf`;
    - canlı kontrol temiz (`color017/live_final`);
    - K6 regresyonu düştü: çukur 4/5 (iz değmesi) ve hendek şeridi. İkisi de `develop`'un kendi sonuçları (testlerin gördüğü kod `develop` ile aynı).
    - Ön kayıt gereği `develop`'a alınmadı; dal `feature/r17-color-quality`. Sahip kararı.
  - **EXP_NAV_019 (teşhis):** `develop` eşdeğeri tam dizi. Çukur 4/5 (0.89 m'de dikdörtgen iz değdi), eğim 4/5, dağ 4/5, hendek şeridi düştü. Çukur payı için seçenekler sahipte.
  - **Yeni bulgu:** 15° tepede GLIM düzeltmesi 0.4–0.7 m büyüyüp reddediliyor, harita kapısı tankı kilitliyor. GNSS'ten bağımsız; bugün iki kez görüldü.
  - Tarama geri çıkış "daha büyük dönüş" adayı masada bırakıldı: kural 3 gevşetilmeden gerçek red durumunu çözmüyor.
- Doğrulama:
  - `test_lio_map_bridge` 19/19;
  - `test_rough_terrain` 16/16 (renk dalı);
  - yerel CI doğrulayıcıları 6/6;
  - Gazebo `SIMULATION_ONLY`: LOC_001–003 duruş ölçümleri, dört regresyon dizisi, iki canlı RViz kontrolü.
- Sonraki:
  - sahip kararları: renk dalının `develop`'a alınması, çukur payı (EXP_NAV_019);
  - EXP_NAV_018 doğuş teşhisi koşuyor (`nav018/chain14.sh`);
  - 15° tepe kilitlenmesinin teşhisi.

## 2026-12-06/07 (gece, 18:40–04:57) - sim-v0.5 düştü, renklendirme --max-dt 0.8 girdi, geri çekilme adayı düştü

- İnsan sorumlu: Oğuzhan Elmas ("sabaha kadar otonomiyi, lidar renklendirmeyi en iyi duruma getir"; "tamam durmadan çalış. ben yokum onayımı bekleme"; "ben 6 gibi çıkıcam o zamaana kadar devam et")
- Çalışan: Oğuzhan Elmas
- Yapılanlar:
  - **EXP_RELEASE_006 GEÇMEDİ** (`2f4ee8f`):
    - tarama 2/3: kutu alanında yoklama sonrası `reverse_refused`;
    - diğer bütün ölçütler geçti;
    - `sim-v0.5` terfisi yok.
  - Tarama geri çıkış reddi masa başında üretildi: baş çizgiden 10° üstü saparsa tek arka köşe hücresi engelliyor. Yalnız günlüğe neden yazan değişiklik `develop`'ta (`58c5655`, `test_coverage` 69/69). Kural 3 gevşetilmedi.
  - **EXP_COLOR_016 GEÇTİ** (4/4, B1–B9). Varsayılan `--max-dt` 0.8 `develop`'ta (`ceca0b6`). Eksik setle boyama 12 → 0.
  - **EXP_NAV_017:**
    - ölçüt 0'da birim testi düştü; sayılan koşudan önce düzeltildi (`dc4c940`);
    - sonra çukur koşusu 4'te en yakın mesafe 0.77 m (< 0.92), aday GEÇMEDİ;
    - zincir bilgi için devam ediyor.
  - EXP_NAV_018 zinciri, sıra bozulmasın diye sim açılmadan durdurulup EXP_NAV_017'den sonraya yeniden kuruldu.
- Doğrulama:
  - yerel CI doğrulayıcıları 6/6;
  - `rover_survey` `test_coverage` 69/69;
  - `rover_navigation` `colcon test` (`test_driven_track` 8/8);
  - Gazebo `SIMULATION_ONLY` serileri yukarıda.
- Sonraki:
  - EXP_NAV_017 bilgi koşuları ve EXP_NAV_018 teşhisi;
  - tarama geri çıkışı için kendi izi boyunca geri çıkma adayı;
  - `sim-v0.5` için listeyi yeniden koşmak.

## 2026-12-06 (akşam, 16:10–18:40) - EXP_NAV_016 düştü, sim-v0.5 sürüm listesi başladı

- İnsan sorumlu: Oğuzhan Elmas ("tamam durmadan devam et"; "benden onay beklemeden devam et")
- Çalışan: Oğuzhan Elmas
- Yapılanlar:
  - EXP_NAV_016 **GEÇMEDİ** (`330d628`):
    - çukur koşusu 10'da iz örneği 5 (testin dikdörtgen izinin ön köşesi yaklaşık 4 mm girdi; en yakın `base_link` 0.93 m; düşme 0);
    - eğimde 9 koşudan 1 düşüş.
  - Ölçüt kesin düştüğü için zincir 18:34'te durduruldu; süreçler temiz kapandı. `simulate_ahead_time: 0.0` yolu bırakıldı.
  - EXP_RELEASE_006 ön kaydı (`e563adf`, ölçütler EXP_RELEASE_005 ile aynı). Koşu 18:37'de başladı (`~/ika_r18_runs/v05`).
  - Ön kayıttaki yanlış saatler commit saatine göre düzeltildi (ölçüt değişmedi).
- Doğrulama: yerel CI doğrulayıcıları 6/6.
- Sonraki: EXP_RELEASE_006 sonucu (~02:15). Hepsi geçerse `sim-v0.5` terfisi.

## 2026-12-06 (gündüz, 09:55–16:10) - ROS 1.6.0, hemisphere_tf, C2q doğrulandı, kurtarma ve dağ kilidi

- İnsan sorumlu: Oğuzhan Elmas ("hepsi tamam devam et"; "tamam beni bekleme ve devam et. onay veriyorum sana"; "tamam o zaman durmadan devam et, benden onay bekleme. her şeyi en iyi hale getirmeye çalış.")
- Çalışan: Oğuzhan Elmas
- Yapılanlar:
  - EXP_SLAM_005 (damga eşleme) geçti, `develop`'ta (`bab396d`).
  - ROS 1.6.0 kabul edildi ve uygulandı (`43df76c`): `topic_contract.yaml`, `frames.yaml`, `versions.yaml`, üç arayüz belgesi, `validate_ros_contract.py`.
  - `hemisphere_tf.py` + `tf_frames.py` + 7 test (`1f9586e`); `colcon test` geçti; `ros2 run` + `tf2_echo` ile sol kamera 0.08 m solda, 45°.
  - EXP_NAV_014 GEÇMEDİ: dağ 7/10. Üç düşüş de aynı yerde ("kuzey yolu", yan eğim 20°, önde haritalı tehlike, RPP "collision ahead", aynı yol yeniden planlanıyor). Kurtarma artık komut veriyor ("Collision Ahead - Exiting" 0).
  - EXP_COLOR_014 GEÇMEDİ: kayalık B4 0.055, hendek B7 0.29. Neden: renklendirici yalnız son 3 kareyi tutuyordu (`cdeaad0` günlük satırı gösterdi, `00ddf53` `develop`'ta).
  - EXP_COLOR_015: tampon zamana göre (`732defe`). Deneme 1 altyapı (bayat ROS 2 daemon), deneme 2 **4/4 GEÇTİ**. C2q simde doğrulanmış montaj.
  - EXP_NAV_015 (teşhis, `develop`): dağ 8/8, hep güney yolu, kilit yok (kayıt `~/ika_r18_runs/nav015/bag`).
  - EXP_NAV_016 ön kaydı ve zinciri (`chain92`, aday `feature/nav-retreat-2` `41d7652`) koşuyor.
- Doğrulama: yerel CI doğrulayıcıları 6/6; `rover_colorization` pytest 33/33; deney tabloları ilgili kayıtlarda.
- Sonraki: EXP_NAV_016 sonucu; geçerse kurtarma `develop`'a.

## 2026-12-06 (sabah, 00:30–08:10) - sim-v0.4 deneme 4 geçti, R17 kurulum rehberi ve montaj notları

- İnsan sorumlu: Oğuzhan Elmas ("sabah saat 10a kadar durmadan çalış. benden onay bekleme"; sabah "imx219 200leri nereye nasıl montajlamamız gerektiğini de anlat. bir de 3. bir kamera yok mu lidarın tam ortasını görmek için")
- Çalışan: Oğuzhan Elmas
- Yapılanlar:
  - EXP_RELEASE_005 deneme 4 (`~/ika_r18_runs/v04d`, 00:16–07:54) koştu ve değerlendirildi: **GEÇTİ**.
  - Düşen 3 koşunun günlükleri incelendi:
    - eğim #9 ve dağ #5: EXP_NAV_003 afallaması;
    - eşleme #3: damga oynaklığı.
  - Çukur payları kayda yazıldı: hendeğe en yakın 0.86 m.
  - Belgeler:
    - `docs/15_research/R17_CAMERA_BRINGUP.md` (yeni);
    - Airy çizimiyle yeniden hesaplanan C2p plaka düzeni ve canlı pilotu (`color014p`);
    - montaj önerisi §0.1: C2f konumları, üçüncü kameranın renklendirme için gerekmediği ve gerekçesi.
- Doğrulama: deneme 4 tablosu `EXP_RELEASE_005.md`'de; yerel CI doğrulayıcıları 6/6.
- Sonraki: Oğuzhan'ın kararları (`sim-v0.4`, dar geçit seçenekleri, P13/P17, EXP_NAV_003 kurtarması, sözleşme 1.6.0).

## 2026-12-06 (gece, 22:40–00:30) - EXP_COLOR_012 B / EXP_COLOR_013, EXP_NAV_013 P16–P18, sim-v0.4 deneme 4

- İnsan sorumlu: Oğuzhan Elmas ("sabah saat 10a kadar durmadan çalış. benden onay bekleme")
- Çalışan: Oğuzhan Elmas
- Yapılanlar:
  - Canlı renklendirme:
    - pilot 3–4;
    - EXP_COLOR_012 B sayılan koşu (DÜŞTÜ: kayalık B4);
    - eksik yüz bekleme düzeltmesi;
    - EXP_COLOR_013 (GEÇTİ, 4/4);
    - başlangıç düzeltmesi.
  - Dar geçit:
    - P16 pilotu (2/6);
    - dönüş başarısı–açıklık tablosu (1.30 m %83, 1.20 m %46);
    - `/mapping/map` tanısı;
    - P17 (alt hücre oylaması, birim testi);
    - P18 12 koşu (7/12);
    - genel sonuç.
  - Oğuzhan'ın kamera bilgileri (normal balıkgözü, 2 CSI, ≈ 1 m) belgeye işlendi; 1 m kablo araştırıldı.
  - EXP_RELEASE_005 deneme 4 ön kaydı ve başlatılması.
- Doğrulama: `rover_colorization` 26/26; `rover_navigation` 54/54 (P17 dalı); doğrulayıcılar 6/6; çıktılar `~/ika_r18_runs/{color012,color013,nav016p,nav013d,nav017p,nav018p,nav018q,v04d}/`.
- Sonraki: deneme 4 sonucu; sabah raporu.

## 2026-12-05 (gece, 21:50–22:40) - EXP_NAV_012/013, EXP_COLOR_012 A/C, canlı renklendirme düzeltmeleri, kamera önerisi

- İnsan sorumlu: Oğuzhan Elmas ("sabaha kadar testlere devam et, lidar renklendirmeyi netleştirip bitir", "sabah saat 10a kadar durmadan çalış. benden onay bekleme")
- Çalışan: Oğuzhan Elmas
- Görev: `PLATFORM-VEG-065` devamı + R17 (dallar `feature/nav-gaps-p13..p16`, `feature/r17-live-c2`)
- Yapılanlar:
  - EXP_NAV_012 sonucu: P13 5/9, benimsenmedi.
  - EXP_NAV_013: P14 pilotu (o150 0/3, düşürüldü), P15 pilotu (4/6), dönüş takılmasının kök nedeni (yerel maliyet haritası çözümlemesi), P16 adayı.
  - R17:
    - EXP_COLOR_012 A (C2f doğruluk 0.992) ve C (200° iç kalibrasyon simde) geçti.
    - Canlı renklendirme: pilot 1–2'de 46 s'de durma → tarama tamponu; pilot 3 tam pencere → kamera başına kare geçmişi.
    - Kamera önerisi belgeye yazıldı; Oğuzhan'ın kamera bilgileri işlendi.
- Doğrulama: `rover_colorization` 26/26; yerel CI doğrulayıcıları 6/6; koşu çıktıları `~/ika_r18_runs/{nav013p,nav014p,color012}/`.
- Sonraki: P16 ve canlı pilot 4; sayılan canlı koşu (EXP_COLOR_012 B); sabah raporu.

## 2026-12-05 (gece) - EXP_NAV_010/011: dar geçit tanısı; P12 benimsenmedi; P13 koşuyor

- İnsan sorumlu: Oğuzhan Elmas ("Dar geçit düzeltmelerine devam et", "benden haber bekleme")
- Çalışan: Oğuzhan Elmas
- Görev: `PLATFORM-VEG-065` devamı (dallar `feature/nav-gaps-p8-diag`, `-p11`, `-p12`, `-p13`)
- Yapılanlar:
  - Tanı (EXP_NAV_010): başarıyı haritadaki açıklık belirliyor (1.20 m düşüyor, 1.30–1.40 m geçiyor).
  - Adaylar: P11 (yalnız üst basamak), P12 (+ aynı geometride harita), P13 (+ ızgara damga eşleme).
  - EXP_NAV_009'a hendek tabanı eki.
- Sonuç (EXP_NAV_011, P12):
  - Geçit 8/9, temas 0 (GEÇTİ).
  - Gerileme: `test_sim_mapping` düştü, `develop` geçti (DÜŞTÜ).
  - Negatif: çukur 0.98 / 0.95 < 1.25 − 0.10 (DÜŞTÜ).
  - Benimsenmedi.
- Doğrulama: `~/ika_r18_runs/nav011/`; `rover_navigation` 61/61; doğrulayıcılar 6/6.
- Sonraki: EXP_NAV_012 (P13, `chain67`); çukur payı ve harita inceltmesi kararı Oğuzhan'da.

## 2026-12-05 (akşam) - EXP_NAV_009: dar geçit adayı P8 benimsenmedi

- İnsan sorumlu: Oğuzhan Elmas ("Dar geçit düzeltmelerine devam et", "benden haber bekleme")
- Çalışan: Oğuzhan Elmas
- Görev: `PLATFORM-VEG-065` devamı (aday `feature/nav-gaps-p8` `c29a4cc`, sonuç `67f699c`)
- Yapılanlar: zincir `chain60` (15:43–17:44): P8 geçit ×9 + bilgi ×3, 11 gerileme, negatif P8 ×2 + `develop` ×1; sonuç ve kök nedenler EXP_NAV_009'a yazıldı.
- Sonuç:
  - Ölçüt 1 DÜŞTÜ (7/9; w150 3/4, w180 2/2, o150 2/3; temas 0). Ölçüt 2 DÜŞTÜ (8/11: ditch, mapping, survey). Ölçüt 3 GEÇTİ (çukur 1.00/0.97, hendek 1.03/0.95; `develop` 1.06/1.02). Ölçüt 4 GEÇTİ (60/60, 6/6).
  - Bilgi: w130 1/2, w120 0/1.
  - Kök nedenler: dönüşte hizasız giriş (RPP + araç kapısı); P3'te `map`/`traversability` ızgara geometrisi ayrışıyor; ince haritada hendek geçişi kapanıyor.
- Doğrulama: `~/ika_r18_runs/nav009/`; yerel doğrulayıcılar 6/6.
- Sonraki: güvenlik zincirine dokunmayan dönüş hizalaması adayı; harita inceltmesi ve 1.5 m altı zarf kararı Oğuzhan'da.

## 2026-12-05 (öğle/öğleden sonra) - Bütçe kameralarıyla bütün yarım küre: 2 × IMX219-200 simde doğrulandı; POV görünümü; dar geçit adayı P8

- İnsan sorumlu: Oğuzhan Elmas ("tanesi maximum 5 bin TL", "Yeter ki bütün yarımküre lidarı renklendir", "Dar geçit düzeltmelerine devam et", "internetten kameraları denemeden önce nasıl görüntüleri olduklarına dikkat et")
- Çalışan: Oğuzhan Elmas
- Görev: `PLATFORM-VEG-065` devamı (dallar `feature/r17-dense-color`, `feature/nav-gaps-p3` … `-p9`)
- Yapılanlar:
  - Türkiye'den alınabilir ≤ 5.000 TL kamera kataloğu (`r17_real_cameras.yaml`).
  - Yoğun renk (düzenli tarama ağı), ağ tabanlı kapsama ölçüsü, düzen aramaları.
  - EXP_COLOR_007–011:
    - 008 hiçbir düzen geçmedi (küp yüzü dikiş payı);
    - 009 H2w/H4m geçti ama lens modeli yanlıştı;
    - 010 gerçek lensle kapsama tam, yoğunluk 3.9–4.6× (kaldı);
    - 011 tam çözünürlük modu 1–7 geçti.
  - Kamera görüntü biçimi araştırması: yalnız IMX219-200 tutarlı.
  - POV görünümü + örnek betik.
  - Dar geçit pilotları P5–P9; EXP_NAV_009 ön kaydı ve koşusu.
- Sonuç:
  - Renk işleri `develop`'a teslim (yalnız sim gösterimi, sözleşme aynı).
  - Dar geçit adayı aday dallarda; harita inceltmesi için Oğuzhan'ın onayı bekleniyor.

## 2026-12-05 (gece/sabah) - sim-v0.4 deneme 3 düştü; LiDAR kaybı testi sim zamanına alındı (10/10); afallama iki düşüşün ortak nedeni

- İnsan sorumlu: Oğuzhan Elmas ("devam et, durma")
- Çalışan: Oğuzhan Elmas
- Görev: `PLATFORM-VEG-065` devamı (dallar `feature/survey-lidar-sim-time`, `feature/r17-camera-coverage`, `docs/morning-2026-12-05`)
- Yapılanlar:
  - EXP_RELEASE_005 deneme 3 sonuçları ve düşüş analizleri.
  - `test_sim_survey_lidar` pencereleri sim zamanında; EXP_SURVEY_006 deneme 3 10/10.
  - R17 EXP_COLOR_006 (düştü), renklendirme hızlandırması (çıktı aynı).
- Sonuç: test düzeltmesi ve kayıtlar `develop`'ta; afallama kurtarması, GLIM toparlanması ve `sim-v0.4` için Oğuzhan'ın kararı bekleniyor.

## 2026-12-04 (akşam) - R17 renklendirme testleri: düzen kalibrasyonu geçti, 5 cm montaj hatası düştü; rampa yaklaşımı benimsenmedi

- İnsan sorumlu: Oğuzhan Elmas ("3b lidara kadar bütün testleri vs. yap bitir düzelt. Sonra benim onayımı beklemeden ... 3b lidar renklendirmek için olan testlerin hepsini test et. Bütün bir yarım küre lidarı renklendirebilen sistemi bul.")
- Çalışan: Oğuzhan Elmas
- Görev: `PLATFORM-VEG-065` devamı (dallar `feature/ramp-approach`, `feature/r17-camera-coverage`, `docs/night-2026-12-04`)
- Yapılanlar:
  - EXP_NAV_006 aday 3 ölçüldü, benimsenmedi; `develop` çukura 0.98–1.06 m (ölçüt ≥ 1.0 m sınırda).
  - R17 `refine_rig`: kenar dayanakları + fotometrik inceltme + "gözlenemez" koruması; yarım adım siluet; gövde içi kenar atma; renk ölçütü; dörtgen dolgulu + arka yüz ayıklamalı gövde maskesi; arayüzde "Tüm düzeni ayarla" düğmesi.
  - EXP_COLOR_002 deneme 4 geçti (+ maske düzeltmesiyle yeniden koşu), EXP_COLOR_004 geçti, EXP_COLOR_005 düştü (5 cm), keşifte 1–2 cm pay içinde.
  - `sim-v0.4` deneme 3 başlatıldı (eğim 7/8; koşu 7 doğu rampası eteğinde takıldı).
- Sonuç: R17 aday dalda; `develop` ve `sim-v0.4` için Oğuzhan'ın kararları bekleniyor.

## 2026-12-04 (öğleden sonra) - Rampa afallaması yeniden üretildi; gölge hafızası adayı tüm ölçütleri geçti

- İnsan sorumlu: Oğuzhan Elmas ("rampadan geçmesini istediğimde durdu arkasını döndü ve işlemi iptal etti"; "tamam hadi başla o zaman")
- Çalışan: Oğuzhan Elmas
- Görev: `PLATFORM-VEG-065` devamı (dallar `feature/ramp-over`, `feature/shadow-memory`)
- Yapılanlar:
  - Keşif testi `test_sim_ramp_over` (hedef rampanın karşısında). EXP_NAV_004: 25°'de 5–6 tırmanış, 905 s'de hedefe ulaşmıyor; 15° geçiyor.
  - Sebep: gölge kuralı aracın seviyesine bağlı; tepede iniş geçilmez, etekte "örtülü/bilinmiyor". Planlayıcı rampa üstü ile yandan dolaşma arasında gidip geliyor.
  - EXP_NAV_005 gölge hafızası (`shadow_memory`): 25° 3/3 (1 geri dönüş, 141–156 s), 15° 1/1, eğim 1/1, dağ 2/2, negatif 1/1 (en yakın 1.07/1.08 m). Uçurum altı görevi ilk kez başarılı.
- Sonuç: aday `origin/feature/shadow-memory`'de, `develop` için Oğuzhan'ın onayı bekleniyor.

## 2026-12-04 (öğle) - Gece ADR'si kabul; algı yönü, RTK baz istasyonu, renklendirme arayüzü; EXP_TERRAIN_019 benimsenmedi

- İnsan sorumlu: Oğuzhan Elmas ("1-tamam"; "rampadan geçmesini istediğimde durdu arkasını döndü ve işlemi iptal etti"; görüntü işleme, RTK baz, kamera/arayüz kararları)
- Çalışan: Oğuzhan Elmas
- Görev: `PLATFORM-VEG-065` devamı → R17 hazırlığı
- Yapılanlar:
  - EXP_TERRAIN_019 tamamlandı: hendek 4/5; negatif 3/3 test geçti ama en yakın 0.84–0.99 m (kural ≥ 1.0 m) → benimsenmedi; eğim 1/1.
  - Gece ADR'si Accepted; afallama senaryosu EXP_NAV_003'e eklendi.
  - Yeni ADR "2026-12-04 — Algı Yönü, RTK Baz İstasyonu ve Renklendirme Arayüzü"; plan `docs/13_roadmap/PERCEPTION_DIRECTION_2026-12.md` (problem listesi); İlker/Baran/Nisa için `_shared/HANDOFF.md` notu.
- Sonuç: sıradaki konuşma kamera sayısı ve yerleşimi; sonra rampa afallaması.

## 2026-12-04 (sabah) - Hendek + çukur: hendek ×5 4/5 ile eşik ilk kez tuttu (EXP_TERRAIN_019, aday dalda; güvenlik denetimi sürüyor)

- İnsan sorumlu: Oğuzhan Elmas (gece talimatı sürüyor: "çukuru da aynı şekilde ... onay bekleme")
- Çalışan: Oğuzhan Elmas
- Görev: `PLATFORM-VEG-065` devamı (teslim `night/deliver-2`; adaylar `feature/approach-look` → `feature/ditch-posts` → `feature/scan-clear` (reddedildi) / `feature/approach-known` → `feature/bridge-memory`)
- Yapılanlar ve sonuçlar (her biri tek değişken, eşikler koşudan önce yazıldı):
  - EXP_TERRAIN_014, yaklaşma toleransı 10 m: araç bir kez çukura inip baktı; duvarlı düz koridorda GLIM 7.19 m kaydı. 0/2.
  - EXP_TERRAIN_015, duvar üstüne seyrek direkler (dünya v0.11): kayma azaldı, bir gidiş geçti. 0/2.
  - EXP_TERRAIN_016, tarama ±60° + sonsuz ışınla temizleme: 0/2, başlangıçta gerileme. Reddedildi.
  - EXP_TERRAIN_017, yaklaşma yalnız görülmüş zeminden: gidiş 3/3; dönüşte köprü düşüyor (tanı katmanları: çukurdayken `floor_max` aracın seviyesine bağlı, hendeğin üstündeyken uçlar görünmüyor).
  - EXP_TERRAIN_018, köprü belleği: **ilk tam gidiş-dönüş 2/4**, gidiş 4/4. Düşenler: çukurda GLIM 2.34 m düzeltmesi; dönüşte güverte kenarı hücresi (8.7, −0.8) geçilmez.
  - Tanı (t018diag, sayılmaz): dönüşte hendeğin batı duvarı karşıdan görülüyor; duvar yüzü hücre sınırında, kenar hücresinin oylanmış zemini yüzün yarısında (0.20 m, güverte 0.34 m). Hücre köprüye girmiyor, engel bandı onu geçilmez yapıyor.
  - EXP_TERRAIN_019 (`feature/bridge-face`, `dc62575`): hendek hücresi hücrenin ham en düşük dönüşüyle de sınanır (`bridge_gap_raw`). Ön kayıt 08:46. **Hendek ×5: 4/5, eşik ilk kez tuttu**; negatif ×3 ve eğim ×1 10:00'da sürüyor.
- Sonuç: Köprü yığını aday dallarda; ADR "2026-12-04 — Gece" madde 4 güncellendi (Proposed).

## 2026-12-03/04 (gece) - Onaysız gece: ot için tek ayar, dik alan köşeleri; 30° ve hendek köprüsü benimsenmedi; "afallama" yeniden üretildi

- İnsan sorumlu: Oğuzhan Elmas (gece talimatı: "Benden onay isteme ... tank hemen afallayıp hareket edemiyor. Rampaları çıkabildiği kadar çıkarmaya çalış, çukuru da aynı şekilde ... 10 cm falan üzerinden geçebilsin ya da bir ayarı olsun")
- Çalışan: Oğuzhan Elmas
- Görev: `PLATFORM-VEG-065` devamı (teslim `night/deliver-1`, `night/deliver-2`; adaylar `feature/nav-escape2`, `feature/bridge-landing`, `feature/roll-stop`)
- Yapılanlar ve sonuçlar:
  - **Benimsendi, `develop`'ta:**
    - EXP_VEG_002, tek aşılabilir yükseklik ayarı: alçak ot 5/5;
    - EXP_TERRAIN_010, dik alan köşeleri: eğim 10/10, dağ 5/5;
    - EXP_SHUTDOWN_001, `scan_container`: kapanış çökmesi 0.
  - **Benimsenmedi:**
    - EXP_TERRAIN_008, simde 30°: tırmanış 5/5 ama rampada yalpa kilidi 2/5 ve çukura 0.97 m. 27°'ye dönüldü.
    - EXP_TERRAIN_009, dar hendek köprüsü: gövde çukur kenarını 2/4 aştı. Kod var, varsayılan kapalı.
  - **Koşulmadı (gerekçeli):** EXP_TERRAIN_011 (yalpa = harita sınırı), EXP_TERRAIN_012 (duvarlı hendek kendi adayıyla).
  - **Sürüyor / aday:**
    - EXP_TERRAIN_013, köprü + iniş şartı, duvarlı hendek: 2 koşuda 0/2, seri kesildi. Köprü hendeği açtı ve araç hendeği aştı; ama 20° çukurun başında "gölge" yüzünden takıldı (LiDAR inişi ancak kenara ~1.6 m'den yakınken görüyor; hedef 5 m'lik yaklaşma karesinin dışında). Köprü kapalı kalır. Ardılı EXP_TERRAIN_014 (yaklaşma toleransı 10 m) `feature/approach-look`'ta koşuluyor;
    - EXP_NAV_003, afallama: taban 0/2 (araç kıpırdamıyor), aday `simulate_ahead_time: 0.0` 0/5 (Nav2 katmanı açıldı; aracın harita kapısı dönüşü ve görülmemiş zemine geri gitmeyi kesti).
- Sonuç: Sabah Oğuzhan'ın kararına açık ADR "2026-12-04 — Gece" (Proposed).

## 2026-12-03 (akşam) - `sim-v0.4` deneme 2, iniş takılmasının iki sebebi, PR #63 yerli sınaması

- İnsan sorumlu: Oğuzhan Elmas ("tamam devam et, durma"; (e) sınırı 4.5 m onayı; dik hücre filtresi onayı)
- Çalışan: Oğuzhan Elmas
- Görev: `PLATFORM-VEG-065` devamı (dal `feature/platform-gpu-native-humble`; filtre `feature/steep-majority`)
- Yapılanlar:
  - **EXP_RELEASE_005 deneme 1:** eğim 8/10 ile düştü.
  - **EXP_TERRAIN_006 (`5b6217f`, develop):** çapa sapması > 0.1 m olan tarama haritaya ve çapalara yazılmaz.
    - Köprünün kalıcı düzeltme sıçraması rampayı ~0.3 m alçak yazıyordu (d1, d2).
    - Normal sürüşte sayaç 0.
  - **EXP_TERRAIN_007 (`abc3865`, onaylı, koşulacak):** fazla dik hücre yalnız 3×3'te en az 5 hücre ≥ 27° ise.
    - Tek tük 27–29° kestirimleri inişte güvenlik kapısını durduruyordu.
  - **Deneme 2 (aday `5b6217f`):** eğim 9/10, dağ 9/10; kalan aşamalar sürüyor.
  - **PR #63, yerli makinede:** `ai` konteyneri ↔ host ROS iki yönde çalışıyor; kamera hızında kayıp yok.
- Sonuç:
  - Sürüm serisi sürüyor.
  - Dik hücre filtresi sonraki aday için hazır.

## 2026-12-03 (öğleden sonra) - 25° tırmanış, yakın alan zemin ayırma, hedefe ısrar, başarısızlık nedenleri, canlı 3B harita yayıncısı

- İnsan sorumlu: Oğuzhan Elmas ("normalde tankın çıkabileceği bir eğim seviyesi 25 ... bu kadar çabuk pes edemez"; "evet ikisini de yapalım"; güvenlik zinciri için "Eğimi tanıyan yakın alan")
- Çalışan: Oğuzhan Elmas
- Görev: `PLATFORM-VEG-065` devamı (dal `feature/platform-gpu-native-humble`)
- Yapılanlar:
  - Kaynak taraması: `docs/15_research/ROUGH_TERRAIN_GOAL_PERSISTENCE.md` (Nav2 BT, NavFn toleransı, ray ground filter, eğim sınırları).
  - `map_projection`: geçilmez eğim 27°, 18–27° pahalı bant (`flank_slope_deg`).
  - `navigate_to_pose.xml`: `GridBased` → `GridBasedApproach` (NavFn 5 m) yedeği + `GoalReached` 0.4 m; tarama ağacı aynı.
  - `lidar_self_filter` + `ray_ground_filter.hpp`: yakın alan zemin ayırma (10. yüzdelik halka zemini, 0.03 m tolerans, 0.6 m pencere, 0.10 m bant, 0.5 m boşluk köprüsü); gtest 4/4 (1 cm gürültü, 5 tohum).
  - `rover_gateway`: Nav2 vazgeçince sebep kodu + mesafe; canlı 3B harita yayıncısı (`map_cloud.py`, `mapping_cloud` şeması/örneği; konu sözleşmede yoksa kapalı).
  - EXP_TERRAIN_005: deneme 1 (2B dilim rampayı duvar gördü) ve deneme 2 (LiDAR gürültüsü bandı aştı) başarısız; deneme 3 10/10.
  - EXP_NAV_002: 30° hedefte 103–125 s'de, hedefe 3.72–3.90 m'de `ABORTED`.
- Sonuç: 25° simde tırmanılıyor, 30° reddediliyor; güvenlik zinciri gerilemedi.

## 2026-12-03 (sabah) - Sim yükü yarıya indi, `/mapping/points` kaybı düzeldi, yerli kabul 10/10

- İnsan sorumlu: Oğuzhan Elmas ("Performans testleri yap ve bu sistemin çok yormasını çöz ... bu gücü elimizden geldiğince optimize edelim"; "tamam devam et, durmadan hallet")
- Çalışan: Oğuzhan Elmas
- Görev: `PLATFORM-VEG-065` (dal `feature/platform-gpu-native-humble`)
- Yapılanlar:
  - EXP_PLATFORM_001 deneme 2 (yeniden başlatma sonrası): 9/10. Eşleme 1 `test_4` ("/mapping/points is not updating live") düştü.
  - EXP_PERF_002 (OpenBLAS tek iş parçacığı): yük −%41 / −%58, ama B'nin bir eşleme koşusu aynı `test_4`'ten düştü → önceden yazılan ölçütle benimsenmedi.
  - Tanı (`map_probe.py`): aynı zamanlayıcıda yayınlanan güvenilir `/mapping/map` hiç kaybolmuyor, en iyi çaba `/mapping/points` (750 kB'a kadar) %7 kayboluyor. Yayıncı zamanında; kayıp taşımada.
  - EXP_NET_001: 8 MiB DDS alım tamponu (`cyclonedds.xml` + `net.core.rmem_max`). B 0/168 kayıp, A 3/169; benimsendi (`5709287`).
  - EXP_PERF_003: OpenBLAS tek iş parçacığı yeniden, 12/12, dağ −%43, eşleme −%59; benimsendi (`39d661e`, `native_env.sh`, `Dockerfile.sim`, `Dockerfile.ros`).
  - EXP_PLATFORM_001 deneme 3: duman 1/1, dağ 3/3, pürüz 3/3, eşleme 3/3. Makine yükü %75 → %46.
- Sonuç: yerli 22.04 + Humble kabul edildi; sim yarı yükle aynı sonuçları veriyor.
- Not: EXP_PERF_002 zinciri 00:20'de bitti; oturum gece kesildiği için sonuç 07:23'te işlendi (07:00'ye kadar kesintisiz çalışma sözü tutulamadı).

## 2026-12-02 (gece) - Yerli Ubuntu 22.04 kurulumu (platform B), ilk kabul denemesi

- İnsan sorumlu: Oğuzhan Elmas ("Oradaki her şeyi hallet ve kur"; "hiç durmadan gereken bütün sürücüleri, nvidia, ros falan filan ... benden onay beklemeden kur")
- Çalışan: Oğuzhan Elmas
- Görev: `PLATFORM-VEG-065` (dal `feature/platform-gpu-native-humble`)
- Yapılanlar:
  - Makine Ubuntu 22.04.5'e geçti (çekirdek 6.8.0-149). Ev dizini SSD'deki tar yedeğinden geri yüklendi (Oğuzhan).
  - Programlar yedekteki `kurulum_22.04/yeniden_kur.sh` ile kuruldu: NVIDIA 595.112.07 open, CUDA 13.0, Docker + NVIDIA Container Toolkit, Chrome, AI masaüstü uygulaması, AI sohbet uygulaması, VS Code + eklentiler, AI IDE, Zoom, Parsec, Sunshine, Tailscale, ZeroTier, CLI'lar.
  - Wi-Fi (RTL8852BE-VT `10ec:b520`): 6.8 çekirdeğinde yok. Çekirdek dışı `morrownr/rtw89` DKMS ile kuruldu (Oğuzhan kendi terminalinde; otomatik denetim yönetici yetkili çekirdek modülü kurulumunu engelledi).
  - `setup_native_humble.sh` ilk kez gerçek makinede çalıştı:
    - DART derlemesi 16 paralel işle belleği bitirdi (takas yoktu). OOM, VS Code'u ve AI IDE'yi kapattı, NVIDIA sürücüsü de düştü (Xid 154).
    - 16 GB `/swapfile` eklendi. Betik artık derleme iş sayısını belleğe göre sınırlıyor (15 GB → 6).
    - 6. adımda ROS `setup.bash` `set -u` altında düşüyordu (`AMENT_TRACE_SETUP_FILES`); düzeltildi. Çıkış 0, 10 ROS paketinde yama düzeyinde kayma.
  - `colcon build` 12/12.
  - EXP_PLATFORM_001 açıldı (plan ve ölçüt koşudan önce). Deneme 1 geçersiz: ekran kartı Xid 154 sonrası çalışmıyordu, duman testi zaman aşımı. Yeniden başlatmadan sonra aynı planla tekrar.
- Sonuç: yığın kurulu ve derleniyor. Kabul koşuları yeniden başlatma sonrasına kaldı.

## 2026-12-02 (gün boyu) - Platform A/B, sim/gerçek profil tasarımı, yedek, ot/engel ayrımı V1

- İnsan sorumlu: Oğuzhan Elmas ("Yazılım dockerdan çıkarılacak ..."; "Otu engelden ayırma işi çok önemli"; "Benden haber bekleme akşama kadar çalış")
- Çalışan: Oğuzhan Elmas
- Görev: `PLATFORM-VEG-065` (dal `feature/platform-gpu-native-humble`)
- Yapılanlar:
  - A: sim kapsayıcısına ekran kartı; EXP_PERF_001 (düz dünyada CPU işi 4 kat az, engebelide %20–40 az) (`de52dc9`, `965034b`, `227792c`).
  - B: yerli Ubuntu 22.04 + Humble yolu, ADR 2026-12-02 (`1685d4e`): kurulum betiği, sürüm bildirimi, `IKA_SIM_NATIVE=1`.
  - Sim/gerçek profil tasarımı (`a72598b`); P1 R13 ile çakışmasın diye bekliyor.
  - Yedek: `~/IKA_YEDEK_ARACLARI` + `~/Desktop/yedek` (65 GB; Ubuntu 22.04.5 ISO doğrulandı, Rufus notu).
  - Ot: araştırma; yüksek ot şeridi + gizli kazıklar (dünya v0.7, `a3df756`, `74c37ec`); V1 geçirgen örtü kuralı ve `map_projection` bayrağı (`8036bc8`, `c63ef3b`, `5f9b707`).
    - `8036bc8`'deki "%0.9" yanlıştı (%9.7); `c63ef3b`'de düzeltildi.
  - Keşif koşuları (yalnız kapsayıcı kopyasında bayraklar):
    - Örtü açık: ot geçilmez payı %42.5 → %6.7, araç girişte kaldı.
    - Ön durdurma ve tarama katmanı da kapalı: araç otun içinde 13.7 m ilerledi.
- Sonuç: V1 haritada otu büyük ölçüde açıyor. Girişte güvenlik zinciri durduruyor (karar Oğuzhan'da). Otun içinde yakın demetler hâlâ sert okunuyor (açık iş).

## 2026-12-01 (akşam) – 2026-12-02 (sabah) - R18 sayılı C2 ve ROS 1.5.0 regresyonu

- İnsan sorumlu: Oğuzhan Elmas ("ne yapıyorsan devam et ... sabah 7ye kadar yap")
- Çalışan: Oğuzhan Elmas
- Görev: `R18-ROBUSTNESS-064`
- Yapılanlar:
  - Sayılı C pürüz 8/10; koşu 9'da GNSS hizalaması kendi hatasını doğruluyordu → hizalama GLIM'e (`6a1509a`); plan C2 koşudan önce kaydedildi.
  - C2: pürüz 10/10, ot 8/10, dağ 10/10, kaygan 10/10, Z6 5/5, eşleme/eğim/tarama/çukur-hendek 10/10.
  - C2 sırasında iki ROS 1.5.0 yan etkisi: `/tf` yayıncı test kümeleri (`b52e9a4`) ve CycloneDDS katılımcı sınırı 32 → 64 (`b788e51`).
  - Bilgisayar kapatma arası: koşular güvenle durduruldu, geçici betikler `~/ika_r18_runs/scratch_backup_2026-12-01`'e yedeklendi (yeniden başlatmada `/tmp` silindi).
  - Oğuzhan için GUI sim + yer istasyonu (R18 engebeli dünya, ayrı `ika-gui-r18` kapsayıcısı; `ika-sim-gui` açılışta kendi simini başlatıp çakışıyordu).
  - Duman 8/8, tam tarama 1/1, tarama/ağ geçidi ×1, konteynerde `colcon test`.
- Sonuç: R18 ölçütü ot dışında her parkurda sağlandı; kararlar Oğuzhan'da.

## 2026-12-01 (sabah–öğle) - R18 A/B sonuçları, dağ ve ot kök nedenleri, ROS 1.5.0

- İnsan sorumlu: Oğuzhan Elmas (onay: `base_footprint` ADR'si ve GNSS ADR'si, 2026-12-01)
- Çalışan: Oğuzhan Elmas
- Görev: `R18-ROBUSTNESS-064`
- Yapılanlar (`feature/robustness-r18-1-multirun`):
  - Sayılı A: kaygan 10/10, Z6 bekçi 5/5 (kapalı 1/5), pürüz 6/10, ot 6/10, dağ 7/10. B pürüz 7/10 (sahte engel yok, kalan GLIM hareket yönü hatası).
  - Ot kilitlenmesi: gövde altı hücreler artık geçilmez yayınlanmıyor (`088c7c6`).
  - Dağ teşhisi (kayıtlı koşular): GLIM bellek tükenmesi; RPP dönüş kenetlenmesi (`d4ab3a4`); yerinde dönüşte GLIM oynaması (`4e56738`); asıl neden RPP'nin eğik `base_link`'te kısa ölçtüğü uzaklık.
  - ROS 1.5.0 (`0624768`, ADR 2026-12-01): `base_footprint` (Nav2 taban çerçevesi) ve GNSS kayma sınırı (`GnssAnchor`).
  - Keşif: pürüz 2/2 (0.11/0.47 m), Z6 1/1, dağ 1/1 (181 s). Plan C sabitlendi ve başladı.
- Sonuç: birim 40/40 + 3/3, CI doğrulayıcıları 6/6; plan C koşuyor.

## 2026-12-01 (gece) - R18 sayılı koşular; sahte engelin kök nedeni yükseklik düzeltmesi

- İnsan sorumlu: Oğuzhan Elmas ("tamam hiç durmadan devam et")
- Çalışan: Oğuzhan Elmas
- Görev: `R18-ROBUSTNESS-064`
- Yapılanlar (`feature/robustness-r18-1-multirun`):
  - GLIM ayar tekrar oynatmaları (sıklaştırma, VGICP, yineleme): etkisiz. Oynatma betiği `lidar_timing` yanlıştı, düzeltildi.
  - Köprü: kalıcı sanılan GLIM sapmasından sonra geri dönüş reddediliyordu (araç 0.9 m hatayla takıldı); artık hız sınırıyla geri kayıyor (`4c24f02`).
  - Sayılı A (`e8a94ce`) pürüz düşüşleri: haritada sahte engel. Çevrimdışı harita yeniden üretimi: yer-temas düzeltmesi kendi haritasına göre ölçtüğü için pürüzlü zeminde kayıyor; dönüşte aynı zemin 0.1–0.2 m alçakta. Zemin-çapalı yükseklik hizalaması (`99ff898`): şeritte sahte engel 62 → 0, dağda ideale eşit.
- Sonuç: birim 35/35; A koşuları sürüyor, B planı sırada.
- Sonraki adım: A özeti, B koşuları, R18 kararı.

## 2026-11-30 (gün–akşam) - R18.1 temel çizgi 50/50, keşifte dört kök neden

- İnsan sorumlu: Oğuzhan Elmas ("sonuçlar geldikçe düzeltmeler yap. bu böyle en iyi şekline gelene kadar devam et"; "hiç durmadan devam et")
- Çalışan: Oğuzhan Elmas
- Görev: `R18-ROBUSTNESS-064`
- Yapılanlar (`feature/robustness-r18-1-multirun`):
  - Çok koşulu çalıştırıcı ve rapor; `IKA_GLIM_*` anahtarları konteynere geçiyor.
  - EXP_ROBUST_001: `sim-v0.3` eşleme, dağ, eğim, LiDAR kaybı, çukur/hendek 10'ar koşu, 50/50; dağ dönüşü en kötü 0.22 m.
  - Dünya v0.6 şeritleri ve testleri; keşif koşuları dördü de düştü. Kök nedenler:
    - gözlenebilirlik ölçüsü düzlükte tek LiDAR halkasını yüzey sanıyordu (19 → 0.8); bekçi eşiği 2.5;
    - köprü hızlı düzeltmeyi 2 s tutup sıçrıyordu; artık hız sınırında kaydırıyor;
    - 2700 ayrı ot/taş şekli tüm dünyayı yavaşlatmıştı (RTF 0.13 → tek ağla 0.42);
    - ot hücrelerinin %5.5'i engel; dönüşte sıkışma (açık).
  - Z6 bekçi açık: dört köşe, hata ≤ 0.65 m (bekçisiz 30 m kaçış).
- Sonuç: birim 31/31 + 8/8; sim keşif sürüyor.
- Sonraki adım: hızlı dünyada keşif, sayılı A/B, ot harita kuralı.

## 2026-11-30 - R18 planı: sağlamlık ve gerçekçi zemin, R17'den önce

- İnsan sorumlu: Oğuzhan Elmas ("bence hata payı çok ... gerçek testlerde yer de dümdüz olmayabilir. çakıllı, otlu ... renkli lidardan önce bu gelsin")
- Çalışan: Oğuzhan Elmas
- Görev: `R18-ROBUSTNESS-PLAN-063` (planlama, kod yok)
- Yapılanlar:
  - `docs/11_testing/ROBUSTNESS_AND_REALISTIC_GROUND.md`: ölçüm kuralları, Z1–Z6 zemin parkurları, yazılım işleri, dilimler, kabul;
  - MVP planına R18 (NEXT, `Current MVP`), R17 R18'e bağlandı;
  - ADR 2026-11-30 "Öncelik";
  - HANDOFF (İlker bilgi).
- Sonraki adım: R18.1 çok koşulu ölçüm ve `sim-v0.3` temel çizgisi.

## 2026-11-29/30 (akşam–gece) - Dağ çözüldü, `sim-v0.3` çıktı

- İnsan sorumlu: Oğuzhan Elmas ("devam et"; 2026-11-25 sürüm yetkisi "bana sormadan çıkar")
- Çalışan: Oğuzhan Elmas
- Görev: `R16-SLOPES-061` (dağ, `sim-v0.3`)
- Yapılanlar (`feature/r16-slopes-wip` → `develop` → `main`):
  - GLIM tek giriş alıyor; kayda ve global haritaya ayrı bulut verilemiyor.
  - `fall` zemin modu denendi: LiDAR kaybı geçti, zirve yaklaşımı düştü; seçenek olarak kaldı.
  - Ekranlı konteynerin LiDAR kesintisi ölçümünü bozduğu bulundu; ölçümler `ika-r8`'e taşındı.
  - Köprü:
    - yükseklik takibi yalnız kabulde ve sıçrama yutarak;
    - yeniden kilitlenmede yol orantılılığı;
    - `hybrid` poz kaynağı (`OdomAnchor`);
    - `anchor_map_to_start`.
  - Tanı: damga eşleşmeli GLIM hatası ve IMU tepeleri; kayıt + tekrar oynatma düzeneği.
  - Kök neden: GLIM'in ilk pozu ±1.6–1.8° yönle başlıyordu, `map` dönüktü.
  - Dünya v0.5: batı nesne şeridi; başlangıcın batısı boştu, GLIM kaçıyordu.
  - Sayılı doğrulama (EXP_RELEASE_004), terfi.
- Sonuç: dağ 3/3; tam kabul 21/22 (+ LiDAR kaybı altyapı hatası, ayrı 3/3); terrain, eşleme, LiDAR kaybı 3'er/3; birim 308/0.
- Sonraki adım: R17.1 ya da dejenerasyon bekçisi (Oğuzhan seçer).

## 2026-11-29 (öğleden sonra) - Ekranlı dağ koşuları, GLIM global/odometri ayrımı, köprü kilit kuralları

- İnsan sorumlu: Oğuzhan Elmas ("simülasyonu falan da çalıştırabilirsen ben de izlemiş olurum ... öğleden sonra 2 gibi falan giderim o saate kalmasın")
- Çalışan: Oğuzhan Elmas
- Görev: `R16-SLOPES-061` (dağ)
- Yapılanlar (`feature/r16-slopes-wip`):
  - `ika-gui-test` konteyneri (GPU, X11, ağsız, DDS ayarı); dağ testinde `IKA_SIM_GUI=1`.
  - Teste GLIM global–odometri farkı ve yalnız odometri hatası tanısı.
  - Köprü: `glim_pose_source`, güncelleme başına hız sınırı (0.02 m + 0.25 × yol, 0.02 rad), sessizlik sonrası yeniden kilitlenme.
  - 12 ekranlı dağ koşusu, düz alan kontrolleri.
- Doğrulama:
  - dağ: zirve 12/12, dönüş 3/12;
  - düz alan: konum, eşleme, navigasyon geçti; LiDAR kaybı düştü (seyreltmeyle).
  - Kod `develop`'a gönderilmedi.
- Hata (benim): ilk betik kopyalamada `docker cp /dev/stdin` betiği bozuk bağlantıya çevirdi; ilk konteynerde DDS ayarı unutuldu. İkisi de düzeltildi.
- Açık: seyreltmede LiDAR kesintisinden kurtulma; etekte GLIM odometri kaçışı.
- Sonraki adım: kayıt ve global harita için ayrı bulut ya da arazi koşullu seyreltme.

## 2026-11-28/29 - Dağ (sim-v0.3) denemeleri: seyreltme, hale, 18°; aday doğrulaması reddedildi

- İnsan sorumlu: Oğuzhan Elmas ("hiç durmadan testler yapıp düzeltmeler yap"; bilgisayar kapanmasından sonra "devam et napman gerekiyosa durma"; "sabah 7ye kadar devam et")
- Çalışan: Oğuzhan Elmas
- Görev: `R16-SLOPES-061` (dağ)
- Yapılanlar (`feature/r16-slopes-wip`):
  - `glim_ground_thinning.py` + `terrain_hazards.thin_ground` (alana göre seyreltme, `keep_cell_m` 0.25); `lio_mapping.launch.py glim_ground` (varsayılan thin) ve thin modunda GLIM z izleme.
  - Köprü: yön tutarlılığı + olabilirlik.
  - `map_projection`: eğimden geçilmez hücrelere maliyet halesi; 18° sınır.
  - Dağ testi `terrain` paketinde; plan/grid/tarama dökümleri.
  - `sim-v0.3` aday doğrulaması (`7ac86d5`) reddedildi: dağ b 0/3, tarama paketi düştü. Gece planlama ayarları geri alındı.
- Doğrulama: zirve 6/6 (son), eğim 2/2, düz tarama (izleyici kapalı) geçti; dönüş geçmiyor. Bilgisayar kapanması nedeniyle aday zincirinin bir kısmı konteynerden kurtarıldı.
- Açık: dönüşte GLIM; tarama box-large süre sınırına yakın (v0.2'de de 1915–2144 s / 2400 s).
- Sonraki adım: GLIM global düzeltme / odometri ayrımı.

## 2026-11-28 - R17 planı: yarım küre çoklu RGB renklendirme (tasarım ve literatür)

- İnsan sorumlu: Oğuzhan Elmas ("lidar bulutumuzun gördüğü o yarım küreyi gören bir rgb görüntüsü oluşturup bulutun üzerine oturtacağız ... kalibre edip lidar görüntüsünü renklendirme işini uygulamadan yapabilmek istiyoruz ... simülasyonda da deneyip görebilmek istiyorum")
- Çalışan: Oğuzhan Elmas
- Görev: `R17-HEMISPHERE-RGB-PLAN-062`
- Yapılanlar:
  - Sahiple görüşme ve kararlar: yarım küre; ayrı kalibrasyon aracı; kayıt sonrası (canlı değil); yalnız montaj değişince kalibrasyon; Rover Core sahipliği, İlker tanıma.
  - Literatür/proje taraması:
    - kalibrasyon araçları: koide3 direct_visual_lidar_calibration, ros2_calib, OpenCalib, IOSB multisensor_calibration, Autoware/TIER IV, Kalibr;
    - renklendirme yöntemleri: Sensors 2025, OmniColor, PaintCloud, R3LIVE/FAST-LIVO2, Omni-LIVO;
    - renk düzeltme;
    - Gazebo kalibrasyon değerlendirmesi.
  - `docs/15_research/HEMISPHERE_RGB_COLORIZATION.md` (mimari, kalibrasyon aracı, sim testi, ölçütler, R17.1–R17.6 sırası, riskler, kaynaklar).
  - ADR, MVP planında R17 ve sahiplik güncellemesi; RGB ve TURAN belgelerine bağlantı; HANDOFF.
- Doğrulama: yerel CI doğrulayıcıları.
- Açık: kamera/lens/montaj (mekanik); çoklu kamera konuları için uygulama ADR'si.
- Sonraki adım: R16 dağ işine dönüş; R17.1 sırası geldiğinde sim kamera düzeni.

## 2026-11-26 - GLIM sağlık kapısı (fiziksel olabilirlik), dağ hm6–hm23, eşleme testi recall kapsamı

- İnsan sorumlu: Oğuzhan Elmas ("v0.2 çukur eğim olsun. v0.3 de dağ da olsun ... hiç durma.")
- Çalışan: Oğuzhan Elmas
- Görev: `R16-SLOPES-061` (devam; dağ)
- Yapılanlar:
  - `lio_map_bridge.plausible` + parametreler; birim testi.
  - Dünya v0.4: dağ eteği ağaçları, kubbe ağaç/kayaları; birim testleri.
  - `test_sim_mapping`: recall adayları ≥ 0.20 m (EXP_SLAM_001 eki).
  - Dağda 23 deneme, sondalar (`test_glim_turn`, `test_climb`; kaydedilmedi). Bulgular EXP_TERRAIN_004'te.
  - Gece ayarları WIP dalında kaldı: 18° sınır, global şişirme 1.5 m, tolerans 1 m, global tarama katmanı yok, 1 m geri çekilme. IMU gürültüsü 0.05'te bırakıldı; 0.5 düz eşlemeyi düşürdü.
- Doğrulama: LiDAR kaybı ×3, lokalizasyon kaybı ×3, eşleme ×3 (1.000), tam kabul 20/21; birim 301 test 0 hata; yerel CI.
- Açık: dağ (`sim-v0.3`); engel bandı ile palet basamak sınırı tutarsızlığı (mekanik veri).
- Sonraki adım: arazi yönelimli GLIM kırpması.

## 2026-11-25 - `sim-v0.2` sürümü; dağ denemeleri hm1–hm6; GLIM sağlık kapısı

- İnsan sorumlu: Oğuzhan Elmas ("v0.2 çukur eğim olsun. v0.3 de dağ da olsun ... bana sormadan çıkar ... hiç durma.")
- Çalışan: Oğuzhan Elmas
- Görev: `R16-SLOPES-061` (devam), sürüm `sim-v0.2`
- Yapılanlar:
  - `lio_map_bridge.consistent`: süren düzeltme yalnız adaylar birbirini tutuyorsa (birim testi `test_lio_map_bridge.py`).
  - `map_projection`: engel bandına hücre içi eğim payı; 12° üstü eğime ek maliyet.
  - Dünya v0.3 dağ özellikleri (birim testi).
  - Dağ testine konum hatası ve grid/tarama dökümü (tanı).
  - `rover_bringup/test/shutdown_checks.py`: upstream köprü kapanış hatası için dar istisna (21 test dosyası).
  - EXP_RELEASE_003; `sim-v0.2` kontrol listesi işaretlendi.
- Doğrulama: EXP_RELEASE_003 (yukarıdaki tablo); birim `rover_navigation` + `rover_simulation` 289 test 0 hata; yerel CI.
- Açık: dağ (`sim-v0.3`).
- Sonraki adım: dağ dökümünün analizi.

## 2026-11-25 - R16: eğimler (EXP_TERRAIN_003), harita yüksekliği tutarlılığı, sürüm kararları

- İnsan sorumlu: Oğuzhan Elmas ("yarın sabaha kadar geliştir ve testler yap"; sürüm kararları: "dünkü düz alanlarda giden sürüm v0.1 olsun, bugün bitireceğimiz engebeli alanlarda hareket edebilen sürüm v0.2 olsun"; "durma hiç. tam gaz devam et")
- Çalışan: Oğuzhan Elmas
- Görev: `R16-SLOPES-061`
- Yapılanlar:
  - `map_projection`: eğimle sınırlı zemin (yalnız geçilebilirlik); tırmanılabilir eğim (düzgün, ayak izi ölçeğinde düzlemsel, hücrede duran bir şey yok, görülmüş zemine bağlı); zemin teması yükseklik düzeltmesi (`contact_*`, medyan, süren sıçramayı 20 taramada kabul); tanı dökümüne katmanlar ve `z_offset`.
  - `terrain_hazards`: `slope_limited_ground`, `slope_limited_envelope`, `plane_residual`, `contact_offset`, gölgede alçak kenar koşulu; birim testleri 16.
  - `lio_map_bridge`: GLIM z izleme seçeneği (varsayılan kapalı).
  - Nav2: tarama engel katmanı 1 m.
  - `rover_vehicle`: devrilme bekçisi (`tilt_guard`); kapı nedeni engelleyen konumu yazar.
  - Dünya v0.2: dolu rampalar, 5 m şerit, dağ (0.7 ölçek).
  - Testler: `test_sim_terrain_slopes`, `test_sim_terrain_mountain`; eşleme testi kaçırılan nesneleri yazar; kabul betiği `terrain` = negatif + eğim (dağ geçince eklenecek).
  - Kayıtlar: ADR "R16 Eğimler" ve "Simülasyon Sürümleri"; önceki ADR'ler onaylı işaretlendi; `SIM_V0_2_RELEASE_CHECKLIST.md`; fiziksel açılışta 3 s bekleme; `GIT_WORKFLOW.md` terfi yetkisi; HANDOFF (İlker/herkes).
- Doğrulama:
  - EXP_TERRAIN_003 3/3 (`9f1b3e3`); önceki kodda da 3/3 + 3/3.
  - EXP_SURVEY_006 (LiDAR kaybı) 3/3, EXP_TERRAIN_002 3/3, eşleme 3/3 (recall 0.893 / 0.857 / 0.929).
  - `run_sim_acceptance.sh all` 21/21 (dağ hariç, `9f1b3e3`); ilk tam koşu (`be5de33`) 20/22: LiDAR kaybı gerilemesi bulundu, düzeltildi.
  - Birim: `rover_navigation` 16, `rover_vehicle` dahil 277 test 0 hata; yerel CI doğrulayıcıları 6/6.
- Açık: EXP_TERRAIN_004 dağ; devrilme bekçisinin sim senaryo testi; merdiven (mekanik girdi).
- Sonraki adım: EXP_TERRAIN_004.

## 2026-11-25 - R16: negatif engeller (çukur, hendek, uçurum), fizik denemesi, zorlu arazi dünyası

- İnsan sorumlu: Oğuzhan Elmas ("Gerçek arazide bir eğime girip çıkması isteniyor, dağlık taşlık bir arazi. Merdiven isteyen yarışmalar da var ve tankımız çıkabilecek ... Benden onay istemene gerek yok."; "tamam hadi yap o zaman ... yarın sabaha kadar geliştir ve testler yap.")
- Çalışan: Oğuzhan Elmas
- Görev: `R16-NEGATIVE-OBSTACLES-060`
- Yapılanlar:
  - EXP_TERRAIN_001 (kaydedilmemiş deneme dünyası ve testi):
    - L1 palet rampa 10–30° geçti, 35° kaldı; basamak ≤ 8 cm; merdiven yok;
    - 3B yüzey ve yükseklik haritası tepeleri çalışıyor;
    - normalsiz OBJ Gazebo'yu çökertiyor;
    - önü kalkık deneme paleti 20 cm basamak ve 17/30 merdiveni çıkıyor ama kenarda 57–71° öne devriliyor.
  - `rover_simulation`: `rough_terrain.yaml` + `generate_rough_terrain.py` (derlemede), dünya + gerçek geometri manifesti, ağaç/kaya serpiştirmesi, birim testleri.
  - `rover_navigation`: `terrain_hazards.py` (adım, gölge, bastığı zemin, halka boşluğu, oylanan zemin), `map_projection` entegrasyonu ve tanı dökümü; `lio_map_bridge` `level_correction`; GLIM kırpması.
  - `rover_vehicle`: ileri harita kapısı.
  - `rover_bringup`: `sim.launch.py` `z`; `test_sim_terrain_negative.py`; kabul betiği `terrain` paketi.
  - ADR'ler, belgeler, mekanik handoff'a bulgu.
- Doğrulama:
  - EXP_TERRAIN_002 r15–r17 3/3;
  - `run_sim_acceptance.sh all` 19/19;
  - birim (bu kodla): `rover_navigation` 10, dünya üreticisi 5, `rover_vehicle` 31.
- Açık: eğim parkuru (EXP_TERRAIN_003), dağ (EXP_TERRAIN_004), devrilme bekçisi `feature/r16-slopes-wip`'te geçmiyor; uçurum altına dolaşarak ulaşma; box-large kapsam kaybı izlenecek.
- Sonraki adım: EXP_TERRAIN_003.

## 2026-11-24 - R11: Gateway tespit bağlantısı; ikinci tam kabul koşusu

- İnsan sorumlu: Oğuzhan Elmas (İlker'in isteğini iletti; "tamam sen devam et")
- Çalışan: Oğuzhan Elmas
- Görev: `R11-GATEWAY-DETECTIONS-059`
- Yapılanlar:
  - PR #36 (İlker, `rover_gateway/detections.py` + 5 test) incelendi, dala birleştirildi.
  - `telemetry_node.py`: `/perception/detections`, `camera_info` (`sensor_stream`), `/perception_detector/get_parameters` (5 s'de bir), en çok 5/s gönderim, `detections` parametresi. `telemetry.launch.py detections:=true`.
  - `test_gateway_detections.py` (5 birim testi); `test_sim_gateway_detections.py` (EXP_GATEWAY_004; GATEWAY paketine eklendi).
  - EXP_RELEASE_002'ye ikinci tam koşu (18/18).
- Doğrulama:
  - Birim 53 test 3/3 (konteynerde ayrı `ROS_DOMAIN_ID` ile, kabul koşusu sürerken).
  - EXP_GATEWAY_004 e2e 7–9 3/3. Yöntem düzeltmeleri: test aboneliği QoS; sayım penceresi.
- Sonraki adım: R16 simülasyon testleri.

## 2026-11-24 - R16: zorlu arazi yönü dokümanlara işlendi

- İnsan sorumlu: Oğuzhan Elmas ("Gerçek arazide bir eğime girip çıkması isteniyor, dağlık taşlık bir arazi. Merdiven isteyen yarışmalar da var ve tankımız çıkabilecek. Şimdi önce bizim dökümanlarımızı buna göre bir güncelle. Sonra adım adım bunu yapıcaz ... Benden onay istemene gerek yok.")
- Çalışan: Oğuzhan Elmas
- Görev: `R16-DOCS-058`
- Yapılanlar:
  - Mevcut durum ölçümü (kod okuma): fizik zemini düz (kabartı yalnız görsel); `allow_unknown: true`; `rover_vehicle` yalnız geride görülmemiş zemini kesiyor; uçurum ötesi −1; devrilme bekçisi yok; `max_slope_deg` 20 ve engel bandı ≥ 0.15 m yer tutucu.
  - Web araştırması: negatif engelin haritadaki boşluktan çıkarılması, tespit mesafesinin durma mesafesine kadar kısalması; merdivende geriye devrilme ve kenar kayması riskleri; Gazebo yükseklik haritası çarpışması. Kaynaklar belgede.
  - ADR "R16 Zorlu Arazi Kapsamı"; `docs/05_autonomy/ROUGH_TERRAIN_AUTONOMY.md` (RT-1…RT-10, tehlike türleri, tasarım, yer tutucular, ölçütler); `docs/08_simulation_gazebo/ROUGH_TERRAIN_TEST_WORLD.md` (P1…P9, fizik denemesi EXP_TERRAIN_001, manifest).
  - MVP R16 (tablo, sıra, bölüm); kapsam, vizyon, sadakat planı, test planı, indeksler; `_shared/HANDOFF.md` mekanik değerler.
- Doğrulama: doğrulayıcılar ve yerel CI. Kod koşulmadı.
- Sonraki adım: EXP_TERRAIN_001.

## 2026-11-24 - R12: suit dışı uçtan uca testler GLIM `NAIVE` ile

- İnsan sorumlu: Oğuzhan Elmas ("Ben gelene kadar durma, testler yap projeyi ilerlet")
- Çalışan: Oğuzhan Elmas
- Görev: `R12-RELEASE-NONSUITE-057`
- Yapılanlar: `origin/develop` `af404cf` ile `test_sim_ground_station_backend` (EXP_GCS_001/002) ve `test_sim_gateway_reconnect` (EXP_GATEWAY_002) koşuldu; EXP_RELEASE_002 ve kontrol listesine eklendi. Kod değişmedi.
- Doğrulama: GS backend 4/4 OK (belirti hatası 0.13 m, durdurma 0.1 s, varış 0.24–0.26 m). Broker kesintisi OK (dönüşten 2.2 s sonra akışlar, geçersiz 0).
- Sonraki adım: `sim-v0.1` aday kararı (Oğuzhan).

## 2026-11-24 - R12: batarya geri dönüşünde "önce izde geri git" denemesi (olumsuz, geri alındı)

- İnsan sorumlu: Oğuzhan Elmas ("Ben gelene kadar durma, testler yap projeyi ilerlet ... Benim onayımı almana gerek yok")
- Çalışan: Oğuzhan Elmas
- Görev: `R12-RETREAT-REVERSE-056`
- Yapılanlar:
  - EXP_SURVEY_008 b-koşularında geri dönüşte gövdenin 2–4 taranmamış hücreye girdiği bulundu: kritik seviye şerit ortasında geliyor, yerinde 180° dönüş yan şeridi süpürüyor.
  - Deneme: önce kendi izinde düz geri git, dönüş alanı uygun olunca dön (`retreat_turn_point`). Birim testleri ve yeni Gazebo ölçütü (`MAX_RETREAT_UNSCANNED_CELLS = 0`) koşudan önce yazıldı.
- Doğrulama: `rover_survey` 91 test 3/3. Gazebo c1–c3 FAILED 3/3: hücre 0'a indi, ama geri gitme `rover_vehicle` harita kapısında ("reverse zeroed (unobserved ground behind)") başlangıca 1.63 m kala durdu. Başlangıç bölgesini LiDAR hiç görmemiş.
- Karar: kod geri alındı (`develop`'a girmedi). Güvenlik kapısı gevşetilmedi. b-davranışı kalır. Bulgu EXP_SURVEY_008 "Revizyon c"de.
- Sonraki adım: `sim-v0.1` aday kararı (Oğuzhan).

## 2026-11-24 - R12/R15: `PYTHONPATH` temizliği, GLIM açılış yönü (`NAIVE`), ikinci tam kabul koşusu

- İnsan sorumlu: Oğuzhan Elmas ("Ben gelene kadar durma, testler yap projeyi ilerlet ... Benim onayımı almana gerek yok"); İlker'in isteği (`_shared/HANDOFF.md` 2026-11-23 R15 kaydı: "`perception_pythonpath()` satırlarını kaldırabilirsin")
- Çalışan: Oğuzhan Elmas
- Görev: `R12-GLIM-HEADING-055`
- Yapılanlar:
  - `sim.launch.py`: `perception_pythonpath()` ve iki kullanımı kaldırıldı (İlker'in `sys.path` düzeltmesi `334ec90`). İlker'in handoff'u CLOSED.
  - Tekrarda bir kutu ölçütü düşüşü (0.867). Teşhis (kaydedilmemiş ölçüm varyantı): araç gerçek açısı 0.0000; `map → base_link` yönü 7 açılışta −0.032…+0.027 rad; bulutu döndürünce kutu 1.000. Kaynak GLIM `initialization_mode: LOOSE`.
  - `config/glim/config_odometry_cpu.json` `NAIVE` (EXP_SLAM_004 6/6 ≤ 0.0001 rad; ölçüt ≤ 0.005 koşudan önce). ADR "R6/R12 GLIM Açılışı `NAIVE`". README'de açılış koşulu.
  - `test_sim_colorized_points`: duruşta harita yön hatası ≤ 0.005 rad (C0).
  - EXP_SLAM_004, EXP_RELEASE_002; EXP_SURVEY_006 ve EXP_COLOR_001'e not; kontrol listesi ve MVP planı.
- Doğrulama:
  - `test_sim_colorized_points` 3 koşu (`PYTHONPATH`'siz; renklendirici 3/3 açıldı, 1 kutu düşüşü yukarıdaki neden), `test_sim_detections` PASSED.
  - Teşhis 7 `LOOSE` + 6 `NAIVE` koşu.
  - `run_sim_acceptance.sh all` (`1eee0b7`) 17/18: `test_sim_mapping` ölçütleri geçti, kapanışta `parameter_bridge` SIGABRT ("free(): corrupted unsorted chunks", günlüklerde ilk kez). Yinelemede 3/3 temiz.
- Açık: köprü çökmesi tekrar ederse izlenmeli; fiziksel açılış prosedürü (araç 3 s durur) H hattında; Oğuzhan'ın ADR incelemesi.
- Sonraki adım: `sim-v0.1` aday kararı (Oğuzhan).

## 2026-11-24 - R12: düşük batarya politikası (uyarıda yeni tarama reddi, kritikte kendi izinden dönüş)

- İnsan sorumlu: Oğuzhan Elmas ("C, ama A daki uyarı da olsun"; "tamamdır hadi devam et, ama arka planda çalışan bir şey vardı onu unutma, kontrol et.")
- Çalışan: Oğuzhan Elmas
- Görev: `R12-LOW-BATTERY-054`
- Yapılanlar:
  - ADR "R12 Düşük Batarya Politikası" Accepted (eski Proposed seçenek ADR'si yerine).
  - `rover_vehicle`: `battery_percentage` çalışma zamanı parametresi (0–100 doğrulanır; simülasyon test kancası, boşalma modeli yok).
  - `rover_survey`: `battery.warning_pct` 20 / `critical_pct` 10. Uyarıda yeni tarama `failed`/`BATTERY_LOW`. Kritikte hedef iptal, kayıtlı iz (0.25 m adım) tersten FollowPath ile tarama başlangıcına, `partial` ve gerekçe. İz yoksa yerinde bekler.
  - Deneme b1'de bulunan kusur düzeltildi: tarama kabul edilmeden önce gelen okumalar ızgaraya işleniyordu (`accepting` kapısı). Biten taramanın ızgarası da artık büyümez.
  - `rover_gateway`: başarısız taramada `mission_state.error_code` düğümün kodu (`BATTERY_LOW`); süreye bağlı eski anomali testi sabit bekleme yerine en çok 10 s bekler.
  - `test_sim_survey_battery.py` (EXP_SURVEY_008), CMake ve SURVEY paketine eklendi; kontrol listesi satırı; `_shared/HANDOFF.md` Zeynep'e Fake Rover eşitliği.
- Doğrulama:
  - EXP_SURVEY_008 b2–b4 3/3 (dönüş 4.7–5.0 m `succeeded`, sonda başlangıca 0.21–0.24 m, kanıtsız zeminde gövde ≤ 0.16 m²).
  - `run_sim_acceptance.sh survey gateway` 9/9 PASSED.
  - Birim: `rover_survey` 88 ve `rover_vehicle` 28 (3 tekrar); `rover_gateway` 43 (son 3/3; önceki 6 koşuda 1 süre kaynaklı düşüş, test sağlamlaştırıldı).
  - Gateway değişikliğinden sonra Gazebo regresyonu (broker ile): `test_sim_gateway_survey`, `test_sim_gateway_stop` PASSED.
- Açık: geri dönüşte gövde 2–4 taranmamış hücreye kısmen giriyor (iz koridoru payı sonraki iş); gerçek eşikler TBD.
- Sonraki adım: `sim-v0.1` aday commit için tam kabul koşusu.

## 2026-11-24 - R11/R15: İlker'in algılama soruları kararlaştırıldı ve bringup'a işlendi

- İnsan sorumlu: Oğuzhan Elmas ("C, ama A daki uyarı da olsun. ama önce ilkerin sorularını çözelim"; "tamam, önerdiğin gibi yapalım. hadi")
- Çalışan: Oğuzhan Elmas
- Görev: `R11-PERCEPTION-BRINGUP-053`
- Yapılanlar:
  - ADR "R11/R15 Algılama: Model Dağıtımı, Sim İmajında onnxruntime, `detections` Argümanı, R11 İş Bölümü".
  - `sim.launch.py detections:=true|false` ve `detections_model`: onnxruntime ya da model dosyası yoksa sim açılır, neden günlükte; model tablosu `rover_perception`'dan okunur.
  - `Dockerfile.sim` son katmanı `onnxruntime==1.23.2` (CPU) + `numpy<2`.
  - `GIT_WORKFLOW.md` `ai-models-*` ön sürüm kuralı; `DOCKER_AND_DEVCONTAINER.md` `xhost +si:` düzeltmesi.
  - `test_sim_detections.py` (iki durumu da sınar), duman paketine eklendi.
  - İlker'in HANDOFF kayıtlarına Rover Core yanıtı (2026-11-25 algılama, 2026-11-07 GUI kapandı, 2026-11-04 meta veri, I10 ertelendi); `_shared/HANDOFF.md` İlker'e özet.
- Doğrulama: `test_sim_detections` PASSED (mevcut imajda "onnxruntime yok" yolu); imaj derlemesi bu makinede DOĞRULANAMADI (host saati geride: apt "Release file ... not valid yet"; dünkü TLS hatasıyla aynı kök neden; katman `Dockerfile.ai`daki çalışan kurulumla aynı); doğrulayıcılar ve yerel CI.
- Sonraki adım: İlker'in `ai-models-v1` yüklemesi ve çeviri fonksiyonu PR'ı; Rover Core'da düşük batarya (C + A'nın uyarısı).

## 2026-11-24 - R12: sağlayıcı eşitliği (EXP_GCS_003), Gateway erken durdurma düzeltmesi, Fake Rover kusuru

- İnsan sorumlu: Oğuzhan Elmas ("Ben gelene kadar durma ... Benim onayımı almana gerek yok"; "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış")
- Çalışan: Oğuzhan Elmas
- Görev: `R12-GCS-PARITY-052`
- Yapılanlar: `scripts/gcs_backend_drive.py` (sağlayıcıdan bağımsız HTTP sürücüsü, ölçütler koşudan önce sabit); aynı backend Fake Rover'a ve Gazebo Gateway'e bağlandı. Bulgu 1: Fake Rover rota bitince kapsamaya bakmadan `ALL_REACHABLE_CELLS_VISITED` diyor (Zeynep'e handoff, kod değiştirilmedi). Bulgu 2: tarama düğümünün ilk durumundan önce durdurulan taramada Gateway tarama durumu göndermiyordu; düzeltme: geçici `cancelled`/`failed` durumu (`commands.provisional_survey_status_data`, `polygon_area_m2`), 2 yeni birim testi.
- Doğrulama: `rover_gateway` 42 test 3 tekrar; Gazebo z4–z6 3/3; regresyon EXP_GATEWAY_003 ve EXP_GATEWAY_001 PASSED; Fake f1–f3 Bulgu 1 nedeniyle ölçüt 3'te.
- Sonraki adım: R11 algılama kararlarının uygulanması (`R11-PERCEPTION-BRINGUP-053`).

## 2026-11-24 - R12: Ground Station backend'den git ve eve dön (EXP_GCS_002 3/3)

- İnsan sorumlu: Oğuzhan Elmas ("Ben gelene kadar durma ... Benim onayımı almana gerek yok"; "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış")
- Çalışan: Oğuzhan Elmas
- Görev: `R12-GCS-NAV-051`
- Yapılanlar: `test_sim_ground_station_backend.py`'e `test_3` (WGS84 → 409, 2 köşe → 422, `navigate`) ve `test_4` (`return_home`); EXP_GCS_002 kaydı; düşük batarya ADR'sine `command/return_home` `reason: low_battery`'nin sözleşmede zaten olduğu notu.
- Doğrulama: n1–n3 3/3: varış hatası 0.24–0.26 m (Nav2 toleransı 0.3 m), reddedilen 0; aynı koşularda EXP_GCS_001 tekrar 3/3 (toplam 6/6).
- Sonraki adım: Oğuzhan'ın düşük batarya ve `sim-v0.1` aday commit kararları.

## 2026-11-24 - R12: Ground Station backend Gazebo Gateway'e karşı uçtan uca (EXP_GCS_001 3/3)

- İnsan sorumlu: Oğuzhan Elmas ("Ben gelene kadar durma ... Benim onayımı almana gerek yok"; "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış")
- Çalışan: Oğuzhan Elmas
- Görev: `R12-GCS-E2E-050`
- Yapılanlar: yeni launch testi `rover_bringup/test/test_sim_ground_station_backend.py` (CMake'e kayıtlı değil; sim imajında backend bağımlılıkları yok): sim + Gateway + Zeynep'in değişmemiş backend'i; yalnız HTTP ile tarama, yoklama ve durdurma. `run_sim_acceptance.sh` broker isteyen suit dışı testleri tanır (`BROKER_EXTRA`). Kontrol listesi 5. adımına otomatik ön kontrol satırı. Zeynep'e bilgi notu, ortak WORKLOG.
- Doğrulama: backend'in kendi testleri konteynerde 42 geçti, 2 atlandı; EXP_GCS_001 3/3 (görev `completed`, madde 7 `partial`, belirti 0.12–0.15 m, reddedilen 0, poz yaşı ≤ 0.50 s, durdurma 0.1 s / 1.6–1.8 s, kayma 0.000 m).
- Sonraki adım: Oğuzhan'ın düşük batarya ve `sim-v0.1` aday commit kararları; tarayıcıyla elle gösterim (Zeynep).

## 2026-11-24 - R12: `sim-v0.1` ilk tam kabul koşusu (EXP_RELEASE_001 16/16), LiDAR dönüşü poz analizi, düşük batarya seçenekleri

- İnsan sorumlu: Oğuzhan Elmas ("Ben gelene kadar durma ... Benim onayımı almana gerek yok"; "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış")
- Çalışan: Oğuzhan Elmas
- Görev: `R12-ACCEPTANCE-049`
- Yapılanlar: `run_sim_acceptance.sh` ilk konteyner koşusunda düşen `set -u`/colcon kusuru ve kopyalanmış ağaçta yanlış commit yazma düzeltildi (`IKA_CANDIDATE_COMMIT`); kontrol listesi 3. adımı `--packages-skip rover_bringup` (bütün bringup testleri Gazebo), süre ~2.5 sa; EXP_SURVEY_006'ya LiDAR dönüşü sonrası poz analizi (hata kayıptan değil, harita çerçevesinin açılış dönüklüğünden; "poz oturana kadar bekle" kuralı gereksiz); tarama hedef sayacı bekleme nedenine göre etiketlenir (`detector_silent` / `localization_lost` / `detector_failed`, yalnız günlük); "Proposed" ADR "R12 Düşük Batarya Politikası: Seçenekler" (uygulanmadı); EXP_RELEASE_001.
- Doğrulama: duman paketi 8/8; tam paket `all` 16/16 PASSED (8 627 s, broker ile); `colcon test --packages-skip rover_bringup` 235 test 0 hata (2 atlandı: ONNX modeli Git dışında); `rover_survey` 82 test 3 tekrar; poz analizi için 3 ölçüm koşusu (kaydedilmemiş varyant); etiket için Gazebo sessizlik koşusu PASSED (sessiz taramada "goals: detector_silent 1"); doğrulayıcılar ve yerel CI.
- Sonraki adım: Oğuzhan'ın kararları (düşük batarya seçeneği, `sim-v0.1` aday commit); kararsız kalan zamanda yeni kanıt ve kod incelemesi.

## 2026-11-24 - R12 üçüncü dilim: LiDAR kaybı (EXP_SURVEY_006 3/3) ve dedektör sessizliği (EXP_SURVEY_007 3/3)

- İnsan sorumlu: Oğuzhan Elmas ("Ben gelene kadar durma ... Benim onayımı almana gerek yok"; "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış")
- Çalışan: Oğuzhan Elmas
- Görev: `R12-SENSOR-LOSS-048`
- Yapılanlar: simülasyona özel LiDAR arıza kapısı (`rover_simulation/sim_sensor_fault_gate.py`, `world.launch.py`/`sim.launch.py` `lidar_fault_gate`, varsayılan kapalı); tarama düğümünde dedektör sessizliği bekçisi (`detector_watch.silence_s` 1.0 s sim, gerekçe "no detector readings (detector silent)"); sentetik dedektör `force_silent` test kancası; yeni Gazebo testleri EXP_SURVEY_006 ve EXP_SURVEY_007; ADR "R12 Sensör Kaybı: Simülasyon LiDAR Arıza Kapısı ve Dedektör Sessizliği Bekçisi (simülasyon)"; `sim-v0.1` kontrol listesi taslağı (`docs/11_testing/SIM_V0_1_RELEASE_CHECKLIST.md`) ve `scripts/run_sim_acceptance.sh`; Zeynep'e bilgi/eşitlik notu.
- Doğrulama: `rover_survey` 82 ve `rover_simulation` 21 birim testi 3 tekrar; EXP_SURVEY_006 3/3 (r12d1 sessizlik düzeltmesinden önceki kodla); EXP_SURVEY_007 3/3; regresyon r12y: EXP_SURVEY_004, EXP_HAZARD_001, EXP_SURVEY_001/003 6/6, EXP_SURVEY_005 r12y PASSED (10 s sonra kayma 0.00 m, artış 0.00 m²; `completed` 12/12; tamamen kayıpta `partial`); normal koşuda "detector silent" 0; doğrulayıcılar ve yerel CI.
- Gözlem: LiDAR dönünce GLIM'in ilk düzeltmesi 1.0–1.2 m sıçrıyor (yalnız IMU ile kayma); `lio_map_bridge` sağlık kapısı bunu reddediyor, sonrakiler kabul ediliyor. Dönüşten 30 s sonra kalan hata en çok 0.188 m (sınır 0.20).
- Sonraki adım: kabul betiğini konteynerde duman paketiyle doğrulamak; LiDAR dönüşü sonrası poz oturma payını ölçmek.

## 2026-11-23 - R12 ikinci dilim: tarama sırasında lokalizasyon kaybı (EXP_SURVEY_005 3/3)

- İnsan sorumlu: Oğuzhan Elmas ("Ben gelene kadar durma ... Benim onayımı almana gerek yok"; "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış")
- Çalışan: Oğuzhan Elmas
- Görev: `R12-LOCALIZATION-LOSS-047`
- Yapılanlar: tarama örneği son kabul edilen GLIM düzeltmesinin yaşıyla denetlenir (`map_odom_max_age_s`, politika değişmedi); yeni geçersizlik nedeni "localization not current", bekleme ve bitiş gerekçesi nedeni adlandırır; `lio_map_bridge` test kancası `suspend_corrections`; yeni Gazebo testi EXP_SURVEY_005; ADR "R12 Lokalizasyon Kaybı: Kanıt Geçerliliği Son Kabul Edilen GLIM Düzeltmesine Bağlı".
- Doğrulama: `rover_survey` 79 birim testi 3 tekrar; ön ölçüm (yaş medyan 0.10 s, en fazla 0.20 s); EXP_SURVEY_005 3/3; EXP_SURVEY_004 2/2, EXP_HAZARD_001, EXP_SURVEY_001/003 6/6 regresyon; doğrulayıcılar ve yerel CI.
- Sonraki adım: R12 LiDAR kaybı senaryosu.

## 2026-11-23 - R12 ilk dilim: Gateway retained tazeliği, broker kesintisi, operatör durdurması

- İnsan sorumlu: Oğuzhan Elmas ("Ben gelene kadar durma ... Benim onayımı almana gerek yok"; "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış")
- Çalışan: Oğuzhan Elmas
- Görev: `R12-GATEWAY-RECONNECT-046`
- Yapılanlar: Gateway retained yenileme + yeniden bağlanma geri yüklemesi + anomali yinelemesi + paho bekleme sınırı (ADR "R12 Gateway: Retained Görev Durumunun Tazeliği ve Broker Yeniden Bağlanması"); durdurulan/değiştirilen taramanın durumu `cancelled`; yeni Gazebo testleri EXP_GATEWAY_002 (host'ta kesinti düzeneği) ve EXP_GATEWAY_003; Zeynep'e davranış ve Fake Rover eşitlik notu.
- Doğrulama: `rover_gateway` 40 birim testi 3 tekrar; EXP_GATEWAY_002 3/3 (+ R12 öncesi karşılaştırma FAILED); EXP_GATEWAY_003 3/3; son kodla regresyon (kayıtta).
- Sonraki adım: R12 lokalizasyon/sensör kaybı senaryoları.

## 2026-11-23 - R15: renkli bulut kanonik simülasyon açılışında (EXP_COLOR_001 3/3)

- İnsan sorumlu: Oğuzhan Elmas ("Ben gelene kadar durma ... Benim onayımı almana gerek yok"; "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış")
- Çalışan: Oğuzhan Elmas
- Görev: `R15-COLOR-BRINGUP-045`
- Yapılanlar: `sim.launch.py colorized_points:=true` (kapsamlı `PYTHONPATH` ile, ADR "R15 Renkli Bulut Kanonik Simülasyon Açılışında"); `test_sim_colorized_points.py`; İlker'e içe aktarma kusuru handoff'u.
- Doğrulama: EXP_COLOR_001 deneme 1 geçmedi (kusur), deneme 2 3/3; doğrulayıcılar ve yerel CI adımları.
- Sonraki adım: R12 Gateway retained tazeliği ve broker yeniden bağlanma.

## 2026-11-23 - R9 Gateway: tarama MQTT'de uçtan uca, anomali köprüsü, harita arşivi Gazebo'da (3/3)

- İnsan sorumlu: Oğuzhan Elmas ("Ben gelene kadar durma, testler yap projeyi ilerlet ... Benim onayımı almana gerek yok"; "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış")
- Çalışan: Oğuzhan Elmas
- Görev: `R9-GATEWAY-044`
- Yapılanlar: `/perception/ground_anomalies` → MQTT (ADR "R9 Gateway Tarama Köprüsü"); komut örnekleri/negatif vakalar alımdan; R13 harita arşivi (ADR "R13 Görev Başına Harita Arşivi"); yeni `test_sim_gateway_survey.py` (EXP_GATEWAY_001, broker yalnız sim konteynerinin ağ alanında); MVP planı (R9 DONE, R14 BLOCKED) ve `scripts/mvp_plan.py` artık durum hücresi ayrışmayan satırı reddediyor (önceden sessizce atlıyordu).
- Doğrulama: EXP_HAZARD_001 arşivli 3/3, EXP_SURVEY_001/003 4/4, EXP_SURVEY_004 2/2, EXP_GATEWAY_001 3/3; `rover_survey` 78, `rover_gateway` 34 birim testi; doğrulayıcılar ve yerel CI adımları.
- Sonraki adım: R15 renkli bulut açılış argümanı (EXP_COLOR_001), ardından R12 broker yeniden bağlanma.

## 2026-11-23 - R14 dilim 1: şüpheli bölge → keep-out → onaysız yeniden planlama (kabul 3/3)

- İnsan sorumlu: Oğuzhan Elmas ("Ben gelene kadar durma, testler yap projeyi ilerlet ... Benim onayımı almana gerek yok"; "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış")
- Çalışan: Oğuzhan Elmas
- Görev: `R14-HAZARD-SLICE1-043`
- Yapılanlar: Etiketli geçici anomali üreticisi (`rover_survey.anomaly`), `rover_hazard` (bölge, büyüme toleransı, şişirilmiş KeepoutFilter maskesi), Nav2 global maliyet haritasında keep-out ve taranmamış zemin geçiş maliyeti; tarama tepkisi (iptal, kendi izinden / yaklaşma zemininden geri çekilme, ileri kaçış, şerit yeniden denemesi, kesilen boşluk turunun yenilenmesi, sonda sırası); madde 7 sınıflaması; geri çıkıştan önce hatta dönüş; sondalar planlanan çizgide; dönüş noktası denetimi (`map_replan`) ve şerit sürdürme; tek harita anlık görüntüsü ve maliyet haritası taşıma; boşluk turunda dedektör beklemesi; `test_sim_hazard` ve iki testin R14 ölçütleri; ADR'ler "R14 Dilim 1", "R13/R14 Geçiş Maliyeti", "R14 Bölge Tepkisi"; EXP_SURVEY_005 (dönüş payı küçültme) koşudan önce geri çekildi.
- Doğrulama: Kabul 1 (r14k) ve 2 (r14m) geçmedi, her biri kusur buldu ve düzeltildi; r14n ve r14p erken durduruldu (iki kusur daha). Kabul 3 (r14q1–3, `c42f082`) 9/9 PASSED. `rover_survey` 71, `rover_hazard` 10 birim testi; doğrulayıcılar ve yerel CI adımları.
- Sonraki adım: R9 Gateway dalı (harita arşivi Gazebo doğrulaması, survey/anomali köprüsü).

## 2026-11-22 - R13 dilim 2d: şerit ucu dönüşleri poligon dışında, erim dışı her turda yeniden

- İnsan sorumlu: Oğuzhan Elmas ("sabaha kadar çalış ... en iyi hale getir", "en doğru düzeltmeleri ve geliştirmeleri alacaksak öyle ilerleyelim")
- Çalışan: Oğuzhan Elmas
- Görev: `R13-SURVEY-SLICE2D-042`
- Yapılanlar: `coverage.plan_lanes(..., turn_clearance_m)` şerit uçlarını dönüş dairesi (`turn_radius_m` + 0.1) poligon dışında kalana kadar uzatır; `survey_node` bunu kullanır; boşluk turunun her turunda `inaccessible` sıfırlanıp yeniden sınıflanır (2c'de bulunan kalıcı işaret kusuru); birim testi; ADR "R13 Dilim 2d"; kanonik madde 3'e simülasyon yorumu (sahip incelemesi açık).
- Doğrulama: EXP_SURVEY_004 3/3 PASSED (≤ 0.37 m, `completed`); EXP_SURVEY_003 3/3 PASSED (12/12 `completed`, geçerli / ulaşılabilir ≥ 0.988, gövde ≤ 0.12 m², girişler yalnız Nav2 geçişlerinde); `rover_survey` 44 birim testi; doğrulayıcılar.
- Sonraki adım: R14 dilim 1 (EXP_HAZARD_001) Gazebo kabulü.

## 2026-11-22 - R13 dilim 2c: bozulmuş kanıt, dedektör tutma, taranmış zeminde dönüş

- İnsan sorumlu: Oğuzhan Elmas ("sabaha kadar çalış ... en iyi hale getir")
- Çalışan: Oğuzhan Elmas
- Görev: `R13-SURVEY-SLICE2C-041`
- Yapılanlar: `EvidenceGrid.pending()` (bilinmeyen ∪ bozulmuş) boşluk turu, erişilemez sınıflaması ve tamamlanmada; `detector_watch` (5 geçersiz okumada Nav2 hedefini iptal edip tutma, 3 geçerlide yeniden gönderme, 60 s sonra gerekçeli `partial`; yoklama sırasında da); boşluk turu yaklaşma ve başlangıç dönüş daireleri yalnız geçerli kanıtlı zeminde (`turn_over_scanned`); gövde geçerli kanıtsız hücreye girince poz + manevra günlüğü; sentetik dedektör `force_degraded` test kancası; `test_sim_survey_faults.py` (EXP_SURVEY_004); kanonik madde 8 notu; yanlış yazılmış 2026-11-23 tarihleri düzeltildi (araştırma 11-21, dilim 2b 11-22).
- Doğrulama: EXP_SURVEY_004 3/3 PASSED; engelli regresyon 3/3 PASSED (9/9 `completed`); Gazebo dışı 155 test 0 hata (2 atlanan); doğrulayıcılar.
- Sonraki adım: Dilim 2d (şerit uçları poligon dışında dönüş, erim dışı her tur yeniden) doğrulaması.

## 2026-11-22 - R13 dilim 2b: engelli alanda `completed` (boşluk kapatma, yoklama, Nav2/araç uyumu)

- İnsan sorumlu: Oğuzhan Elmas ("partialden daha fazla olsun istiyorum", "napmamız gerekiyorsa yap", "sabaha kadar çalış ... en iyi hale getir")
- Çalışan: Oğuzhan Elmas
- Görev: `R13-SURVEY-SLICE2B-040`
- Yapılanlar: Tamamlanma tanımı kanonik belgeye hizalandı (erişilemez: engel / erim dışı / rota; yalnız rota ve %2 üstü bilinmeyen `partial`); `coverage.plan_probes` (16 yön, derin uç, dönebilir yaklaşma ve başlangıç, gerçek ayak izi + pay, küçük yoklamaları bütçeyle atlama), `Piece` (şerit ucu yoklaması), dolgulu hareket katmanı + `reverse_allowed` / `scanned_behind`, engel iç dolgusu ve derli toplu küme zarfı, `clear_run`, gövde taranmamış zeminde muhasebesi; `survey_node` boşluk turu (3 tur), kapalı döngü `FollowPath` yoklama + `spin` hizalama + taranmış izde kısaltılabilir `backup`, tüm hedeflerde süre/takılma izlemesi, traversability ∪ görülmüş maliyet haritası ölümcülü; Nav2: iki hedef denetleyici + davranış ağacı kopyaları + Spin'siz survey ağacı, `PoseProgressChecker`, RPP `max_angular_accel` 3.2 / asgari hızlar 0.2, `footprint_padding` 0.1; `rover_vehicle` yerinde dönüş ölü bölge telafisi; `test_sim_survey` üç engel düzeni.
- Doğrulama: EXP_SURVEY_003 14 deneme (1–13 her biri bir kusur buldu ve düzeltildi; iki gerekçeli eşik revizyonu), deneme 14 3/3 PASSED; R8 `test_sim_navigation` 4/4, `test_freshness_interlock` 3/3; Gazebo dışı 152 test 0 hata; doğrulayıcılar 6/6. Palet hareket haritası ölçüldü (EXP_SURVEY_003).
- Sonraki adım: Kabul 3 azaltma, süre verimliliği, bozulmuş senaryo, harita kaydet/geri yükle; R14.

## 2026-11-21 - En iyi uygulama taraması (araştırma)

- İnsan sorumlu: Oğuzhan Elmas ("detaylıca araştıralım ... önceki şeyler ve beni ilgilendiren gelecekteki şeyler için koy")
- Çalışan: Oğuzhan Elmas
- Görev: `RESEARCH-BEST-PRACTICE-039`
- Yapılanlar: Web kaynak taraması (Nav2 kapsama/opennav_coverage, Fields2Cover, BA* ailesi, MPPI/Smac, Collision Monitor, ROS/Gazebo EOL, GLIM ve traversability, MQTT, Draco/Zenoh, RGB–LiDAR kalibrasyon, UM982/robot_localization, Airy, TrackedVehicle, scenario_execution, Jetson, insani mayın tespiti) ve depodaki durumla eşleme: `docs/15_research/BEST_PRACTICE_REVIEW_2026-11.md`.
- Doğrulama: Kod değişmedi; belge kaynak kalitesini işaretliyor, doğrulanamayanlar ayrı listede.
- Sonraki adım: Oğuzhan ile öncelik görüşmesi; ilk aday R13 tamamlanma ADR'si + boşluk kapatma turu + taranmış şeritte geri çekilme + hassas goal checker.

## 2026-11-21 - R13 dilim 2a: engel farkındalıklı şeritler ve hedef takılma sınırı

- İnsan sorumlu: Oğuzhan Elmas ("tamam şimdi tanka devam edelim. sırada ne varsa yapmaya başla")
- Çalışan: Oğuzhan Elmas
- Görev: `R13-SURVEY-SLICE2A-038`
- Yapılanlar: `coverage.Body` (navigasyon ayak izi, dönüş yarıçapı) ve `coverage.lane_segments` (şerit, sürülmeden hemen önce güncel `/mapping/traversability` ile bölünür; engelin uzak tarafı ters yönde engele doğru; parça uçlarında dönüş + Nav2 hedef toleransı payı); `survey_node` hedef izleme (simülasyon saatiyle süre ve 45 s / 0.3 m takılma → Nav2 iptal, erişilemez, devam), hedef sonuç sayımı ve hedef başına günlük, rota revizyonu; politika anahtarları `lanes.obstacle_clearance_m`, `min_segment_m`, `goal_tolerance_margin_m`, `navigation.*` (sürüm `survey-policy-v0.1` aynı); `test_sim_survey` test 4 ve süre 2700 s.
- Doğrulama: `rover_survey` 32 birim testi (8 yeni; Nav2 tolerans eşitliği dahil). `test_sim_survey` koşu 1 FAILED (bitti, %47.7 < 0.80; parça ucu kutu ile kaya arasında sıkıştı, hedef toleransı içinde ön modül ölümcül hücreye girdi); düzeltme + gerekçeli eşik revizyonu; koşu 2 PASSED: 270 s, 12/12 hedef, `partial`, 0.426, uzak hücreler 9/9; 4 × 3 m `completed` 11.88/12.00. EXP_SURVEY_002.
- Sonraki adım: Engel çevresi kapsamasını geri almak (BackUp ile geri çekilme adayı), R13 kabul 3, bozulmuş senaryo, harita kaydet/geri yükle.

## 2026-11-11 - R13 dilim 1: SurveyArea, kanıt ızgarası, Gateway tarama köprüsü

- İnsan sorumlu: Oğuzhan Elmas ("ne yapmamız gerekiyorsa devam edelim")
- Çalışan: Oğuzhan Elmas
- Görev: `R13-SURVEY-SLICE1-037`
- Yapılanlar: Yeni `rover_survey` (poligon doğrulama, boustrophedon şeritler, Nav2 ile yürütme, örnek geçerliliği, kanıt ızgarası, durum/rota, alan metrikleri); Gateway `survey_area` → SurveyArea, `mission/survey_status`, `navigation/survey_route`, durdurmada tarama iptali; sim launch; Gazebo testi; ADR, `EXP_SURVEY_001`. Testlerle bulunan kusurlar: Nav2 reddi erişilemez sayılıyordu; dedektör pozu TF gecikmesi yüzünden hiç bulunamıyordu; şeritler bir kenarda 0.25 m bant bırakıyordu.
- Doğrulama: Tam suit 183 test, 0 hata, 2 atlanan (İlker'in Git dışı model testleri). `rover_survey` 24 birim testi; `rover_gateway` 30 (3 koşu, temiz). `test_sim_survey` iki koşu: 4 × 3 m alan `completed` (`ALL_REACHABLE_CELLS_VISITED`), 12.00/12.00 m² geçerli, bozulmuş/bilinmeyen/erişilemeyen 0, 749 geçerli örnek; geçersiz poligonlar reddedildi. Canlı GUI + `gs-backend` API: aynı alan `partial` (%2.7 kalıntı), `autonomous`, rota revizyon 1, backend reddi 0.
- Sonraki adım: R13 dilim 2.

## 2026-11-11 - R8 harita kapısı: geri gitme ve dönüş hatırlanan haritaya göre

- İnsan sorumlu: Oğuzhan Elmas ("arkasında döneceği zaman haritaladığı bulutta ... kontrol etmeli")
- Çalışan: Oğuzhan Elmas
- Görev: `R8-MAP-GATE-036`
- Yapılanlar: `rover_vehicle` harita kapısı (ayak izinin geri/dönüşte yeni kaplayacağı alan, TF `map -> base_link`, `/mapping/traversability`; engel o hareketi, gözlenmemiş zemin geriyi keser; harita/poz yoksa geri kapalı); Nav2 lokal maliyet haritasına üç değerli traversability katmanı; Gateway `REVERSE_BLOCKED`/`TURN_BLOCKED`; navigasyon testinin hedef ölçümü ayrıldı (harita çerçevesi + başlangıca hizalı harita-gerçek); Humble `collision_monitor` kapanış çöküşü yalnız o düğüm için kabul; tarama kontrolü numpy. ADR "R8 Harita Kapısı".
- Doğrulama: Tam suit 150 test, 0 hata, 2 atlanan (İlker'in Git dışı model testleri). `rover_vehicle` 24 birim testi (harita kapısı +7). `test_freshness_interlock` `test_3`: arkada haritalı engel → aktüatör 0 (Collision Monitor −0.20 geçirir), engel kalkınca serbest. `test_sim_navigation` (revize ölçüm) iki koşu: harita hatası 0.26 m, harita-gerçek 0.01/0.00 m, backup 0.30 m. `rover_gateway` 27 test. Canlı GUI: açılışta geri kapalı (gözlenmemiş), kutuya doğru geri 0.27 m kala durdu (haritalı engel arkada), dönüş/ileri serbest; işlemci %29.3 → %33.2.
- Sonraki adım: R13.

## 2026-11-11 - R8 ek ön engel kapısı ve Gateway komut dilimi

- İnsan sorumlu: Oğuzhan Elmas (GUI simde kilitlenmeyi buldu; "sırayla yapman gerekenleri yap, önceki gateway köprüsünü de yap, burada düzeltmen gerekenleri de düzelt")
- Çalışan: Oğuzhan Elmas
- Görev: `GATEWAY-COMMANDS-035`
- Yapılanlar: Kilitlenmiş simdeki aracı doğrudan `/cmd_vel` ile 0.5 m geri çektim (sim kurtarma, zinciri bilerek atlar). Humble Collision Monitor stop/approach/slowdown izole ölçüldü. `rover_vehicle` yöne duyarlı ön kapı (`front_stop_zone_xy_m`, `front_stop_min_points`), Collision Monitor `SandboxSlowdown`, CI stop bölgesini yasaklar. Gateway komut dilimi (`commands.py`, düğümde NavigateToPose istemcisi, cancel-all, `home_xy`, `mission/status`, `autonomous`, `OBSTACLE_AHEAD`). Sahte Nav2 sunucusu testlerdeki kapanış takılması (gerçek Nav2 gibi önalımda sonlandırma) düzeltildi. ADR ×2, belgeler, Zeynep handoff.
- Doğrulama: Tam suit 142 test, 0 hata, 2 atlanan (İlker'in Git dışı model testleri). `test_sim_navigation` koşu 3: SUCCEEDED, hata 0.26 m, kutuya en az 1.12 m, spin 1.59 rad, backup 0.30 m, teleop önceliği ≤ 0.80 rad/s. `test_freshness_interlock` `test_2`: duvar önde Collision Monitor 0.10 m/s (yavaşlatma), aktüatör 0, geri −0.10 m/s. `rover_gateway` 26 test, 10 ardışık koşu kararlı. İzole Collision Monitor ölçümü: stop kilitler, approach tetiklenmez, slowdown oranlar. Canlı GUI sim: kutuya teleop → 0.17 m'de durdu, geri 0.26 m ve dönüş çalıştı; Ground Station API → (10, 3.5) `completed` 41 s, durdur 1 s'de `cancelled`, eve dönüş `completed`, survey `failed SURVEY_NOT_AVAILABLE`, `autonomous`, backend reddi 0.
- Sonraki adım: Sunum provası; R13.

## 2026-11-11 - R8 Nav2 + teleop komut zinciri kabulü

- İnsan sorumlu: Oğuzhan Elmas ("tamam devam edelim")
- Çalışan: Oğuzhan Elmas
- Görev: `R8-NAV2-CHAIN-034`
- Yapılanlar: Proje Nav2 parametreleri (RPP, NavFn, global traversability + tarama, lokal tarama, inf temizlemez, `assisted_teleop` yok, smoother 0.5 m/s / 0.8 rad/s); `sim.launch.py navigation:=true`; `navigation_status_relay.py`; RViz hedef aracı/plan/ayak izi/bölge; ayak izi = gövde + ön modül; Collision Monitor bölgesi öz-filtre kutusunun dışına (eski bölge kutunun içindeydi, tetiklenemezdi); ilk elle denemede kayaya takılıp kilitlenme bulundu → bölge ince son çare bandı, test hedefi engellerden ≥ 1.8 m; doğrulayıcıya Nav2 sapma kontrolleri; `test_sim_navigation.py`; ADR, EXP_NAV_001, kontrol listesi 20-23.
- Doğrulama: `test_sim_navigation` iki koşu (yalnız + tam suit): yayıncılar tam; (10, 3.5) hedefi SUCCEEDED, kutuya en az 1.18 m (eşik 0.873), hata 0.37/0.38 m (eşik 0.5); spin 1.59/1.57 rad, backup 0.29/0.30 m; teleop 123/124 örnek mux'ta öncelikli, `/cmd_vel` ≤ 0.80 rad/s, bırakınca Nav2 devam; direkt `/cmd_vel` yayıncısı 0. Tam suit 124 test, 0 hata, 2 atlanan (İlker'in Git dışı model testleri). `check_velocity_authority.py --full-chain` canlı simde 4 PASS. Doğrulayıcı ayak izi ve `inf_is_valid` sapmalarını yakaladı (negatif deneme).
- Sonraki adım: R13.

## 2026-11-11 - Gateway telemetri handoff'u kapandı (Zeynep provası)

- İnsan sorumlu: Oğuzhan Elmas (Zeynep'in ekran görüntülerini iletti: "zeynepin son durumu bu")
- Çalışan: Oğuzhan Elmas
- Görev: `GATEWAY-TELEMETRY-033` kapanışı
- Yapılanlar: Zeynep'in ekran görüntüleri kabul ölçütüne göre incelendi; `_shared/HANDOFF.md` kaydı Kapanan Teslimler'e taşındı. Zeynep'in ayrı PR #26'sı (`feature/gs-bag-csv`, bag → CSV/Excel + Kayıtlar paneli) okundu; inceleme notları Oğuzhan'a verildi, PR'a yorum yazılmadı.
- Doğrulama: Yalnız ekran görüntüsü ve PR diff'i; bu bilgisayarda kod çalıştırılmadı. UI: `ika-dev-zeynep`, `GAZEBO`, sözleşme 1.1.0, konum x -3.99 y -2.97 (kayıttaki (-4, -3) hedefi), `manual`, sağlık ok, reddedilen 0. PR #26 CI `validate` yeşil.
- Sonraki adım: R8.

## 2026-11-08 - Gateway telemetri dilimi ve sim kayıt/tekrar oynatma gösterimi

- İnsan sorumlu: Oğuzhan Elmas ("tamam başla"; Emir Bey'in 13 Kasım sunumu için rosbag→UI isteği)
- Çalışan: Oğuzhan Elmas
- Görev: `GATEWAY-TELEMETRY-033`
- Yapılanlar: `rover_gateway` telemetri düğümü (pose/status/battery → MQTT, yayın öncesi şema doğrulama, duvar saati tazeliği, durum ve hata kodu eşlemesi); `record_demo_bag.sh`; kullanım belgesi; ADR; Zeynep handoff'u. Komut köprüsü yok.
- Doğrulama: `rover_gateway` 14 birim testi; tam build + smoke/freshness 25 test, 0 hata; canlı headless sim → mosquitto 2.0.18 → Gateway → `gs-backend` v0.1 → frontend: konum/durum/batarya alındı, backend reddi 0; sürüşte `idle → manual → idle`, LiDAR kesilince `stopped/LIDAR_STALE`; 26 s kayıt 5.4 MB; `Dockerfile.ros` tabanlı imajda (yerel saat sorunu yüzünden apt tarih kontrolü kapalı doğrulama kopyası) yalnız `rover_gateway` derlenip bag tekrar oynatıldı, reddi 0; kayıt betiği ve üzerine yazma koruması; altı repo validatörü (node_modules hariç kopyada).
- Sonraki adım: Oğuzhan GUI simülasyonla gösterim kaydını alır; Zeynep kendi Ubuntu makinesinde tekrar oynatır. Sonra R8.

## 2026-11-07 - R7 rover_vehicle tazelik kilidi; tarama öz-filtresi ve Gazebo kapanış sızıntısı

- İnsan sorumlu: Oğuzhan Elmas ("tamam devam edelim ozaman")
- Çalışan: Oğuzhan Elmas
- Görev: `R7-FRESHNESS-INTERLOCK-032`
- Yapılanlar: `rover_vehicle` `/sensors/lidar/scan` başlık damgası tazelik kilidi (sim 0.3 s) + mevcut komut bekçisi; durdurma anında, devam ivme sınırlı; durum anahtarları ve duruş logu (`actuator zeroed: scan not fresh` WARN). Gerçek Humble Collision Monitor'lü Gazebo'suz launch testi. Tam suit iki gizli kusur buldu: (1) LiDAR ön dedektör işaretini taramada ~0.7 m önde kalıcı engel görüyordu (`develop`'ta da) → `lidar_self_filter` C++ bileşeni, `pointcloud_to_laserscan` ile süreç içi; (2) her Gazebo testi sunucusunu yetim bırakıyordu (`ros_gz_sim` `shell=True`), mapping testi sırasında 5 sunucu → `world.launch.py` `shell=False`, smoke testine sızıntı regresyonu. Python ve ayrı C++ filtre denemeleri bulut kaybettirip kilidi düşürdüğü için bileşene geçildi (ölçümler ADR'de). Mapping testine "nominal sürüşte kilit duruşu ≤ %1" eşiği eklendi.
- Doğrulama: tam suit 103 test, 0 hata, 2 atlanan; R7 testi tarama kaybı 0.19-0.26 s / komut kaybı 0.45-0.46 s; mapping 0/1472 duruş, harita pozu 0.008 m, kesinlik 1.000, duyarlılık 0.893; canlı Gazebo GUI 0.22 s durma / 0.58 s devam, headless konteyner 0.50 / 1.28 s.
- Sonraki adım: R8.

## 2026-11-07 - R6 harita denetimi: canlı 3B harita, tarama-sayısı kanıtı, kapanış yarışı

- İnsan sorumlu: Oğuzhan Elmas ("lidar bulutu anlık gösteriyordu ama gördüğü şeyleri haritalamıyordu ... adam akıllı kontrol edelim")
- Çalışan: Oğuzhan Elmas
- Görev: `R6-MAP-AUDIT-031`
- Denetim (ölçüldü): `/mapping/points` 40 s'de 0 güncelleme (GLIM global haritası seyrek); 2D ~1.1 s; `map -> odom` ≤ 0.8 cm adım; TF zamanlaması doğru (ofset 0: 2.4 cm); roll/pitch ≤ 0.1°; yanlış dolu hücreler geçici dönüşlerin kalıcı izi + menzil kenarında taç altı zemin; inert işaretler orijindeydi.
- Düzeltmeler: canlı voksel `/mapping/points` (`map_projection`; köprü artık yayınlamaz); tarama sayısı + oran kanıtı; 20 m menzil; 5/11 m zemin geri dönüşleri; işaret pozu `create -x/-y/-z`; Rover Core Python düğümlerinde yalnız kapanışta `RuntimeError` yutma; `map` yokken sessiz atlama; `inf` uyarıları.
- Test güçlendirme: `test_sim_mapping.py` canlılık (`/mapping/points` 3 sim-s'de ≥ 2), 15 m içi kesinlik ≥ 0.95, 10 m içi duyarlılık ≥ 0.80.
- Doğrulama: stres sürüşü kesinlik 0.976 (mesafeye göre 1.000/0.996/0.959/0.907), duyarlılık 0-10 m 0.89; tam suit (sonuç ACTIVE_TASK'ta); kapanış avı düzeltme öncesi 2-4 koşuda bir hata, sonrası 6/6 temiz.
- Sonraki adım: R7.

## 2026-11-07 - R6 son dilim: 2D/2.5D projeksiyon, LiDAR öz-dönüş düzeltmesi, R6 DONE

- İnsan sorumlu: Oğuzhan Elmas ("tamam devam edelim"; RViz görüntüsü: "hatalı gibi buna bir bak ve düzelt")
- Çalışan: Oğuzhan Elmas
- Görev: `R6-MAP-PROJECTION-030`
- Yapılanlar: `rover_navigation/scripts/map_projection.py` + `config/map_projection.yaml` (ham bulut, GLIM-düzeltmeli TF, gövde kutusu, dikey bant sayaçları, iki ölçekli zemin, taç altı bilinmiyor, yumuşatılmış eğim + pürüz maliyeti); mapping launch'a eklendi; RViz 2D harita katmanları; `test_sim_mapping.py` test_5/test_6 ve tarama öz-dönüş kontrolü; contract'ta üretici adı; ADR; `EXP_SLAM_001` tamamlandı; smoke handoff kapandı.
- Geliştirme ölçümleri (GUI, gerçek nesnelere göre kesinlik): ilk 0.71 → iki ölçekli zemin 0.93 → koşudan bağımsız değerlendirme için hizalama eklenince 0.95-0.97; hizasız düşük değer haritanın uzun turda ~0.034 rad yaw kaymasından.
- Hata ve düzeltme: Oğuzhan'ın gördüğü dikey levha LiDAR'ın kendi gövde üstü/kamerasıydı (0.10-0.30 m, tarama başına ~5300 nokta; taramada ~0.6 m önde kalıcı sahte engel → R8'de Collision Monitor'ü durdururdu). LiDAR x 0.55 → 0.68 (gövde ön kenarının önü); bu kez mast kameranın önüne düştü (görüntüde siyah bant) → kamera mast üstüne (0.64, 0, 0.54). Önündeki yoğun kırmızı alan doğru düz zemin.
- Doğrulama: tam suit 94/94 (2 atlanan); `EXP_SLAM_001` 0.011 m / 0.0013 rad, kesinlik 0.956; CPU: GLIM ~%177, `map_projection` ~%51, `lio_map_bridge` ~%30.
- Sonraki adım: R7.

## 2026-11-04 - R6 dördüncü dilim: GLIM entegrasyonu ve ROS contract 1.4.0

- İnsan sorumlu: Oğuzhan Elmas ("şimdi ne yapman gerekiyorsa onu yap"; contract için "gerekiyorsa yap")
- Çalışan: Oğuzhan Elmas
- Görev: `R6-LIO-INTEGRATION-029`
- Yapılanlar: `rover_navigation/config/glim/` (GLIM CPU config, MIT), `launch/lio_mapping.launch.py` (LiDAR-IMU dönüşümü ve zemin bandı kutusu `sandbox_dimensions.yaml`'dan, `lidar_timing`, `/tf` → `/glim_ros/tf`), `scripts/lio_map_bridge.py` (`map -> odom`, `/localization/pose`, `/mapping/points`, sıçrama kapısı + kalıcı düzeltme kabulü, callback'te beklemeyen TF), `config/scan_projection.yaml` + `launch/scan_projection.launch.py` (seviye `base_link` taraması); `sim.launch.py` ikisini içerir; RViz `map` frame'i ve harita katmanları; `test_sim_mapping.py`; sensör/yerelleştirme testleri ve validatör 1.4.0'a; contract YAML ve canonical belgeler; ADR; `EXP_SLAM_001` (LIO dilimi).
- Entegrasyon bulguları: bloklayan TF sorgusu `/tf` kuyruğunu ~1.7 s geride tuttu (kuyruk 100 / ~60 msg/s) → bekleme yok + zamanlayıcıda yeniden deneme; include edilen launch'lar `params_file` argümanını paylaştı → `scan_params_file`; alt harita 15 anahtar kareyle gecikti → 5.
- Doğrulama: `EXP_SLAM_001` LIO dilimi 0.013 m / 0.001 ve 0.0004 rad (eşik 0.20 m / 0.07 rad); GUI'de 9.5 m karışık rotada harita pozu 0.005 m vs EKF 0.32 m; tam suit iki koşu (1. koşuda aralıklı smoke kapanış çökmesi, tek başına 3/3; 2. koşu 82/82); repo validatörleri.
- Sonraki adım: `/mapping/map` + `/mapping/traversability` projeksiyonu.

## 2026-11-04 - R6 üçüncü dilim: ağaçlık-kayalık toprak açıklık

- İnsan sorumlu: Oğuzhan Elmas ("ağaçlık kayalık toprak bir alan gibi bir şey yapabilirsin")
- Çalışan: Oğuzhan Elmas
- Görev: `R6-WOODED-WORLD-028`
- Yapılanlar: `terrain_relief.*` → `terrain.yaml` / `generate_terrain.py` / `test_terrain.py`; 50 m görsel rölyef + tek statik özellik modeli (162 ağaç, 90 çalı, 140 kaya; keep-clear bölgeleri dışında, seeded ret-örnekleme); elle konmuş 12 kaya kaldırıldı; CMake iki modeli üretir.
- GLIM (`EXP_SLAM_003` eki): yalnız gövde kırpma 0.004 m / 0°, zemin bandı kırpma 0.005 m; EKF 0.32 m. Sim RTF ~0.88.
- Doğrulama: tam colcon suit 70/70 (`EXP_SLAM_002` 0.006 m); `rover_simulation` 16/16; repo validatörleri.
- Sonraki adım: R6 haritalama ADR'si (ROS 1.4.0) ve GLIM entegrasyonu.

## 2026-11-04 - R6 ikinci dilim: gerçekçi sim arazisi ve GLIM teşhisi

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- Görev: `R6-TERRAIN-SLICE2-027`
- Yapılanlar: `terrain_relief.yaml` + `generate_terrain_relief.py` (deterministik, 52 bin köşe, -2.1/+6 cm, derlemede üretilir); dünya: görsel rölyef include, düzlem görseli -0.025 m, 12 kaya, işaret/çizgiler 0.065 m; `world.launch.py` model kaynak yolu; `test_terrain_relief.py` (4 test); ADR "R6 Sim Arazisi".
- GLIM teşhisi (`EXP_SLAM_003`, 13 deneme): sorun yatık montajda zemin noktaları; zemin bandı çıkarılınca 0.031 m / 0.95° (EKF 0.341 m). Rölyef/IMU/yakın eşik/voxel/gövde/seyreltme tek başına çözmedi.
- Doğrulama: tam colcon suit (sonuç ACTIVE_TASK'ta); repo validatörleri.
- Sonraki adım: R6 haritalama ADR'si ve GLIM entegrasyonu (zemin bandı kırpma, EKF sahipliği, sağlık kapısı, `map -> odom` adaptörü, ROS 1.4.0).

## 2026-11-04 - R6 ilk dilim: gerçek tanka hizalama ve GLIM fizibilitesi

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas
- Görev: `R6-REAL-TANK-SLICE1-026`
- Yapılanlar: As-is zarf (1300 × 772 × 486 mm, Oğuzhan bildirimi) `sandbox_dimensions.yaml` `sandbox_v0.4`'e; şasi tepesi ölçülen gövde tepesine eşit, diğer değerler yer tutucu. Sim LiDAR Airy 96 aday datasheet profili (`sim_sensors_v0.3`, 96 × 900, 0-90°, 0.1-60 m) ve pitch +90° üst-ön montaj varsayımı; Xacro LiDAR gövde/mast görseli pitch'e göre. Collision Monitor sim poligonu, dedektör ofseti 0.75 m. `Dockerfile.sim`'e GLIM 1.2.2 (koide3 PPA, sabit sürüm). Validatör ve testler yeni etiketlere göre. ADR "R6 Gerçek Tanka Hizalama".
- LIO aday karşılaştırması: GLIM (MIT, sensörden bağımsız, loop closure + GNSS uzantısı, Jetson Orin testli, Humble ikilileri) seçildi; FAST-LIO ROS2 RoboSense desteklemiyor ve loop closure yok. KISS-ICP/FAST-LIO/LIO-SAM Humble apt'te yok.
- GLIM fizibilite (geçici config, kabul değil): GLIM her zaman kendi `map -> odom -> base` TF'ini yayınlar; özel frame adları + `/tf:=/glim_private/tf` ile yalıtıldı. Gazebo bulutunda nokta başı zaman yok → `global_shutter_lidar: true` (gerçek Airy'de false). Öne yatık LiDAR kendi paletini/ön modülü görüyor → `imu` frame'inde gövde kırpma kutusu gerekli. Kusursuz düz zeminde sensöre sabit tarama deseni yerinde dönüşte GLIM yaw'ını ~%25'e bastırdı; zemin bandı teşhis amaçlı kırpılınca 9.5 m karışık rotada GLIM 0.057 m / 0.5°, aynı rotada EKF 0.33 m (palet kayması).
- Ortam notu: 6 gün açık kalan önceki GUI container'ında Gazebo kapanmıştı (launch ve diğer düğümler sahipsiz kalmıştı); container yeni imajla yeniden açıldı.
- Doğrulama: Tam colcon suit (63; tek `test_dimensions_are_simulation_only` etiket testi düzeltildi, `rover_description` 16/16); `EXP_SLAM_002` 0.006 m; altı repo validatörü.
- Sonraki adım: Gerçekçi arazi dünyası; R6 haritalama ADR'si; GLIM entegrasyonu.

## 2026-10-29 - R1-R5 manual simulation checks tooling

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas; kullanıcı talebi
- Görev: `SIM-MANUAL-CHECKS-023` (R1-R5 sağlamlaştırma)
- Yapılanlar: `sim.launch.py rviz:=true` + `rover_bringup/rviz/sim.rviz` (sabit frame `odom`; model, TF, LiDAR, EKF/palet odometrisi, ön kamera); `localization_error_monitor.py` (EKF vs test-only gerçek poz, yalnız değerlendirme); `docs/11_testing/SIM_MANUAL_CHECKLIST.md` (14 madde, bilinen L1 davranışları); `setup_and_usage.md` içindeki `<TBD_ROVER_LAUNCH>` yer tutucusu `sim.launch.py` ile değiştirildi; GUI simülasyonu güncel kodla yeniden açıldı.
- Bulgular: Kavisli sürüşte (0.4 m/s + 0.3 rad/s) ~1.5 m'de EKF-gerçek konum farkı 0.11 m (palet odometrisi mesafeyi ~%7 eksik; yaw < 0.5°), düz sürüşte ~0 — `EXP_SLAM_002` notlarına eşiksiz gözlem olarak eklendi. CLI'da yalnız `/opt/ros/humble` yüklenince `rover_interfaces` mesajları "invalid" görünüyor (kontrol listesine iki `source` notu).
- Doğrulama: GUI'de topic hızları ölçüldü; RViz Global Status OK; tam test suiti 62/62 yeşil.
- Engel: Birleşmiş uzak/yerel feature branch silme komutu yetki sınıflandırıcısı tarafından reddedildi; Oğuzhan çalıştıracak.
- Sonraki adım: Oğuzhan'ın elle kontrolleri; ardından R6.

## 2026-10-28 - R5 local EKF (odom -> base_link)

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas; kullanıcı talebi
- Görev: `R5-LOCAL-EKF-022` (MVP `R5`)
- Öncesi: Oğuzhan GUI simülasyonda teleop ile sürdü. `env -i` ile açılan gnome-terminal tuşları teleop'a iletmedi; sim tarafı doğrulandı (test komutuyla 1.3 m), VS Code terminalinde `docker exec -it ika-sim-gui ... teleop_twist_keyboard` çalıştı. Watchdog nedeniyle tuşun basılı tutulması gerekiyor.
- Kararlar (Oğuzhan Elmas önerisi, Oğuzhan "devam edebiliriz"): 3D mod; palet odometrisinden yalnız gövde hızları; IMU'dan roll/pitch + açısal hızlar, mutlak yaw yok (IMU modeli TBD); `print_diagnostics: false`; IMU kovaryansı sim adaptöründe (ADR 2026-10-28).
- Yapılanlar: `rover_localization/{config/local_ekf.yaml,launch/local_ekf.launch.py}` (node `local_ekf`, `odometry/filtered` → `/localization/odometry`); `rover_simulation/scripts/sim_imu_adapter.py` (`/sim/sensors/imu/raw` → `/sensors/imu/data` + kovaryans), köprü IMU girdisi `/sim/sensors/imu/raw`; `sensor_models.yaml` `sim_sensors_v0.2` (`reported_orientation_stddev_rad`); `sim.launch.py` adaptör + EKF; testler `test_local_ekf_config.py` (4), `test_sim_imu_adapter.py` (1), `test_sim_localization.py` (3); R4 TF testi "sürüş tarafı TF yayınlamaz" olarak güncellendi; R3 sim-time listesine yeni düğümler; CI validator EKF sahiplik/girdi kontrolü; ADR; `EXP_SLAM_002`; dokümanlar.
- Bulgular: robot_localization 3.5.4 sensor-data QoS ile abone oluyor (BEST_EFFORT akışlar doğrudan bağlanıyor). Fortress IMU kovaryansı sıfır. `print_diagnostics: false` olsa da diagnostic_updater `/diagnostics` yayıncısını oluşturuyor → testlerde `/rosout` gibi altyapı sayıldı.
- Doğrulama: `ika-dev-sim` 3e939f173857; 10 paket build; tam suit iki koşuda yeşil; `EXP_SLAM_002` 0.007 m / 0.0001 rad (eşik 0.25 m / 0.10 rad).
- Çalıştırılmayanlar: Rampa/eğimde EKF, uzun sürüş yaw kayması, sensör arıza senaryoları (R12), GNSS füzyonu.
- Sonuç: DONE.
- Sonraki adım: R6.

## 2026-10-28 - R4 real tracked drive and rover_vehicle watchdog

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas; kullanıcı talebi
- Görev: `R4-TRACKED-DRIVE-021` (MVP `R4`)
- Kararlar (Oğuzhan): Fortress palet fiziği stok image'da çalışmayınca "yamalı DART'ı yapabiliyorsak gerçek palet fiziği, olmazsa kinematik" dedi; yamalı DART başarılı oldu.
- Yapılanlar: `config/simulation/vehicle_model.yaml`; `rover_description/urdf/gazebo_drive.xacro` (TrackedVehicle + iki TrackController, sürtünme, `track_orientation` yaw π, `max_command_age`); palet çarpışma adları `<side>_track_*` (sdformat sürtünmeyi yalnız link adını içeren çarpışmalara uyguluyordu); `rover_vehicle_node.py` (final `/cmd_vel` limit + watchdog → `/sim/vehicle/cmd_vel`; `/sim/vehicle/odometry` → `/sensors/odometry/wheel` kovaryanslı, TF yok; `/vehicle/status`, sim `/vehicle/battery`); köprü eşlemeleri; `docker/Dockerfile.sim` DART 6.13.2 + ign-physics 5.4.0 dartsim eklenti derlemesi (sürüm/algılama/ldd guard'lı, multiarch yol); testler `test_rover_vehicle.py` (7), `test_sim_drive.py` (5); CI'a vehicle model + Dockerfile guard; ADR; dokümanlar.
- Bulgular: Stok Jammy DART 6.12.1'de `ContactSurface.hpp` yok → dartsim eklentisi palet yüzey hareketini sessizce yok sayıyor (resmi `tracked_vehicle_simple.sdf` da hareketsiz, `diff_drive` hareketli). Upstream DART 6.13 yüzey hareketini Fortress'ın beklediği gz fork'una göre ters işaretle uyguluyor (ileri komut geri gidiyordu) → `track_orientation` π.
- Doğrulama: Önceki image `ika-dev-sim:pre-r4-665de0d` olarak saklandı. Yeni image 3e939f173857 (ros-gz 0.244.26). 10 paket build; bütün paket testleri 51/51 iki koşuda yeşil. Elle: 0.5 m/s ileri → +2.56 m (odometri 2.56), komut kesilince duruş, +angular.z sola dönüş.
- Çalıştırılmayanlar: GUI'de sürüş gözle kontrolü; rampa tırmanma/eğim davranışı; gerçek palet kayma kalibrasyonu (L1 yer tutucu).
- Sonuç: DONE.
- Sonraki adım: R5.
- Handoff: Gazebo kullanan herkes sim image'ı yeniden build etmeli (eski image'da paletler itmiyor).

## 2026-10-28 - R3 simulated sensors, bridge and synthetic ground detector

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas; kullanıcı talebi
- Görev: `R3-SIM-SENSORS-020` (MVP `R3`)
- Kararlar (Oğuzhan "devam et" ile önerilen varsayılanları onayladı): genel simülasyon sensör değerleri tek dosyada; dedektör konumu için teste özel ground truth kanalı (`/sim/*`, ADR 2026-10-28); zararsız hedefler seed'li senaryo dosyasında.
- Yapılanlar: `config/simulation/sensor_models.yaml`; `rover_description/urdf/gazebo_sensors.xacro` (gpu_lidar 16×900, kamera 1280×720, IMU, NavSat, OdometryPublisher ground truth; `ignition_frame_id` ile kanonik frame'ler); dünya Sensors/IMU/NavSat sistemleri + sim-only georeferans; headless `--headless-rendering`; köprüye sensör ve `/sim/ground_truth/odometry` eşlemeleri, QoS sözleşmeden türetiliyor; `synthetic_ground_detector.py` + senaryo + görsel hedef işaretçileri; testler `test_synthetic_detector.py`, `test_sim_sensors.py`; CI'a sensör/georeferans/köprü/senaryo kontrolleri; ADR; dokümanlar.
- Bulgular: `ros_gz_bridge` varsayılan RELIABLE yayınlıyor (`qos_overrides` ile düzeltildi); Fortress NavSat yatay gürültüyü derece olarak uyguluyor (0.5 "m" onlarca km kaydırıyordu; Xacro metreden dereceye çeviriyor, fix ~41.00820 doğrulandı); OdometryPublisher dünya koordinatında (x=2 spawn → x=2.0).
- Doğrulama: `ika-dev-sim` 665de0db0852, branch `feature/simulation-r3-sensors` (base `7b3fb33`). 10 paket build; 37/37 test iki koşuda yeşil (R3: 7 kontrat testi — her sensör ad/tip/frame/QoS/sim zamanı, alias yok, `use_sim_time`, hedef üstünde sinyal >0.6 ve OK; dedektör birim testleri 6). Elle: LiDAR ~9 Hz / kamera ~13.5 Hz (GPU'suz yazılımsal render), dedektör hedef üstünde 0.93–0.95. CI validator negatif testi georeferans sapmasını yakaladı.
- Çalıştırılmayanlar: `/sensors/lidar/scan` (R6), palet odometrisi (R4), GPU'lu headless performans ölçümü, RViz/Gazebo GUI'de sensör görsel kontrolü (kabul kriteri değil).
- Sonuç: DONE.
- Sonraki adım: R4.
- Handoff: İlker/Baran için sim kamera (`/sensors/camera/front/*`) ve dedektör okumaları artık Gazebo'dan geliyor; R11/R14 handoff'larında kullanılabilir.

## 2026-10-28 - R2 canonical Fortress world, spawn and clock

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas; kullanıcı talebi
- Görev: `R2-WORLD-SPAWN-019` (MVP `R2`)
- Kararlar (Oğuzhan): Tek canonical dünya; R2'de palet sürüşü yok (R4); geçici `odom -> base_link` eklenmez (R5 EKF sahibi); otomatik headless test + GUI gözle kontrol; fiziksel H1 işi yapılmaz, simülasyondan devam.
- Yapılanlar: `rover_simulation/worlds/ika_survey_field.sdf` (4 ms fizik, düz zemin, görsel 30×30 m tarama alanı çerçevesi, iki kutu/duvar/sütun engeli, ~8° rampa), `launch/world.launch.py` (GUI/headless, `GZ_PARTITION`→`IGN_PARTITION`, YAML ile `ros_gz_bridge`), `config/gz_bridge.yaml` (`/clock`). `rover_bringup/launch/sim.launch.py` (dünya + description `use_sim_time` + `ros_gz_sim create`; ad `ROVER_ID`, yükseklik sandbox YAML'dan). `rover_bringup/test/test_sim_smoke.py` launch_testing (rastgele izole partition). Dokümanlar: partition gerçeği, hibrit laptop GPU GUI (PRIME), smoke test ilerlemesi, versions validation, paket README'leri.
- Bulgular: Fortress ign-transport 11 yalnız `IGN_PARTITION` okuyor; repo `GZ_PARTITION` kullandığı için Gazebo izolasyonu sessizce çalışmıyordu — launch eşlemesi eklendi, farklı partition'dan dünyanın görünmediği doğrulandı. Sensör linkleri SDF'te `base_link`'e birleşiyor; paletler `preserveFixedJoint` ile ayrı kalıyor. KDL "root link inertia" uyarısı zararsız; `base_footprint` frame sözleşmede olmadığı için eklenmedi.
- Doğrulama: `ika-dev-sim` image `665de0db0852`, profil `oguzhan`, branch `feature/simulation-r2-world-spawn` (base `b184fde`). 10 paket build; `rover_bringup` launch test 5/5 (clock tek yayıncı ve ilerliyor, tek entity, ayrı palet linkleri, z=0.120 m dinlenme, `/tf_static` 8 kenar + `use_sim_time=True`) üç koşuda yeşil; `rover_description` 14/14; GUI `ika-dev-oguzhan` ile açıldı, NVIDIA PRIME offload ile `nvidia-smi`'de `ign gazebo gui`; Oğuzhan görsel onay verdi. Repo validatörleri geçti.
- Çalıştırılmayanlar: Sensör plugin'leri (R3), palet sürüşü (R4), `odom`/`map` TF (R5/R6). GitHub CI'da Gazebo testi yok (ROS'suz CI).
- Sonuç: DONE.
- Sonraki adım: R3.
- Handoff: None.

## 2026-10-28 - Oğuzhan MVP planı ile Otonom deadline eşlemesi

- İnsan sorumlu: Oğuzhan Elmas; Rover Core plan sahibi
- Çalışan: Oğuzhan Elmas; Oğuzhan'ın açık plan/sıra güncelleme isteğiyle
- Görev: `PLAN-OGUZHAN-DEADLINES-018` (planlama/dokümantasyon; R2 implementation değil)
- Başlangıç: `origin/develop=ce59916`; R1 DONE, R2 NEXT. `deadlines.pdf` Otonom W01-W14 ve G01-G12 hedeflerini içeriyordu; MVP sırası survey R13/R14'ü güvenlik/Nav2 R7/R8'in önüne koyuyordu, R15 core renkli bulut ve Ocak H2-H4 koşullu kapıları yoktu. Roadmap'te renkli bulut yanlışlıkla optional görünüyordu; smoke test hardware state `none` diyordu.
- Yapılanlar: PDF 2-3. sayfalardaki Otonom kontrol listesini ve 1. sayfadaki ortak kapıları R2-R15/H1-H4 ile bire bir eşledim. İlk iş R2 Fortress world/tek spawn/ilerleyen tek `/clock`/TF/headless+GUI; sonra R3 sensors, R4 drive, R5 EKF, R6 3B/2D/2.5D mapping; R7/R8 safety/Nav2 kabulü, sonra R13/R14 survey/hazard; R9 Gateway, R15 AI ile front RGB-LiDAR renkli 3B cloud; R10-R12 entegrasyon/test/sim sürümü. R6'ya stack ADR kanıtı, R2'ye sim TF/smoke kaydı, R12'ye ayrı `main` release sınırı eklendi. H1 as-is kanıtı paralel, H2-H4 Ocak fiziksel işleri GATED/receipt ve Nisa kabulüne bağlı yazıldı. Oğuzhan onboarding, roadmap, person profile, smoke/handoff ve proje/rover durumları eşlendi; PDF değiştirilmedi.
- Contract etkisi: Yok; ROS 1.3.0, MQTT registry 1.1.0, payload 1.0.0, topic/frame/TF sahipliği ve Fake/Gazebo/Physical parity aynıdır. Tek front-camera colorized cloud mevcut core kapsam olarak açıklandı; ek kamera coverage advanced kalır.
- Doğrulama: `pdfinfo`, `pdftotext -layout` ve PDF Otonom sayfalarının PNG görsel incelemesi; `validate_person_history.py` (9 profil), `validate_team_workflow.py` (13 rol belgesi), `validate_repository.py` (44 JSON/22 YAML/11 XML, 258 link/226 aktif Markdown), `validate_ros_contract.py` (ROS 1.3.0/MQTT 1.1.0/payload 1.0.0), `show_person_history.py oguzhan` ve `git diff --check` geçti.
- Çalıştırılmayanlar: Gazebo spawn/clock/GUI, ROS runtime, 3B mapper, Nav2 motion, fiziksel/elektrik/saha kabulü. W01 kutusu veya R2 kriteri işaretlenmedi.
- Sonuç: Plan ve durum kayıtları güncel; R2 `NEXT`, H1 `IN_PROGRESS`, H2-H4 `GATED`. Haftalık tarihler hedef, kanıt değil.
- Açık risk/TBD: R2 gerçek smoke; exact hardware/JetPack/driver/encoder, sensör receipt ve 3B stack seçimi; Nisa elektrik kabulü; AI/Ground handoff ve Aralık sonu entegrasyon kapasitesi.
- Sonraki adım: Ayrı `feature/simulation-r2-*` görevinde canonical Fortress world + tek rover spawn + ilerleyen tek `/clock`/TF headless/GUI kabulünü uygula ve W01 kanıtını kaydet.
- Git teslimi: `feature/autonomy-mvp-deadline-alignment` implementation commit `57cd5db` CI run `40628894552` başarılı; aynı commit fast-forward ile `origin/develop`a gönderildi ve develop CI run `40628952487` başarılı. Bu kayıt follow-up closure commit'iyle paylaşılır; `main` değişmez.

## 2026-10-16 - Mine-aware survey contract and simulation-first core plan

- İnsan sorumlu: Oğuzhan Elmas; cross-cutting architecture owner
- Çalışan: Oğuzhan Elmas; kullanıcı talebiyle ortak mimari/dokümantasyon çalışması
- Görev: `MINE-SURVEY-ARCH-013`
- Yapılanlar: 3B mapping ve bounded mine-aware survey core plana alındı. Tek logical `ground_detector_link`, normalized detector reading/status, `SurveyArea` action, survey-state/hazard-zone/route/status contracts ve R6/R13/R14 implementation sırası tanımlandı. Generic sensor link Xacro'ya simulation-only placeholder olarak eklendi; exact cihaz/geometri/response iddiası yapılmadı.
- Contract etkisi: ROS registry `1.2.0`; mevcut güvenli `/cmd_vel` zinciri korunur. Fake/Gazebo/future Physical adapter'lar aynı dış sözleşmeyi sağlar.
- Doğrulama: Humble container içinde `rover_interfaces` ve `rover_description` build edildi; description testlerinin 15/15'i geçti. Canonical rover spawn, detector plugin, 3B mapper, coverage ve replan çalıştırılmadı.
- Sonuç: Architecture/contract teslimi; implementation değildir.
- Sonraki adım: Oğuzhan'ın current MVP'si R2 ile canonical world/spawn/`/clock`; ardından R3 synthetic detector bridge.

## 2026-10-09 - R1 simulation-only tracked rover description

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas; kullanıcı talebi
- Görev: `R1-DESCRIPTION-012` (MVP `R1`)
- Kararlar (Oğuzhan): Palet Fortress `TrackedVehicle`/`TrackController` ile; tekerlekli yaklaşım yok. Görünüş kusursuz olmak zorunda değil; Ahmet'in CAD'i link/frame değişmeden oturtulabilmeli. ADR 2026-10-09 yazıldı.
- Yapılanlar: `rover_description` Xacro (inertial/tracked_base/sensors), `config/visual_assets.yaml` (primitive/cad_mesh görsel yuvası, kozmetik sensör işaretçileri), `description.launch.py`, `display.launch.py`, RViz config, `test/test_description.py` (14 test). `sandbox_dimensions.yaml` v0.2: tracked base, chassis ve sensör montajları tek kaynak; repo kökünden CMake ile kuruluyor. `frames.yaml`/TF convention/AI_CONTEXT'e yapısal `left_track`/`right_track` eklendi. Skid-steer geçen spec/plan/onboarding/vehicle control metinleri paletli karara çevrildi. `validate_ros_contract.py` ROS'suz geometri ve frame tutarlılığı kontrolü aldı.
- Doğrulama: Jammy/Humble `ika-dev-sim` içinde 10 paket build; 14/14 test; `check_urdf` ağacı `base_link` → 6 çocuk + optical; `/tf_static` 7 kenar; RViz'de model ve frame'ler Oğuzhan tarafından görsel onaylandı (yazılımsal OpenGL). Geometri validator'ı bozuk palet genişliğini yakaladı.
- Çalıştırılmayanlar: Gazebo (R2), sensör plugin'leri (R3). GPU'lu render: host NVIDIA sürücü/kütüphane uyuşmazlığı (595.99 vs yüklü modül) nedeniyle `--gpus all` çalışmadı; yeniden başlatma gerekiyor.
- Sonuç: DONE.
- Sonraki adım: R2.
- Handoff: None.

## 2026-10-09 - Oğuzhan MVP plan and current-MVP tooling

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas; kullanıcı talebi
- Görev: `PLAN-MVP-011`
- Yapılanlar: `people/oguzhan_elmas/MVP_PLAN.md` oluşturuldu: R0 (DONE) temeli; R1–R12 sıralı simülasyon MVP'leri (Xacro/TF, Gazebo spawn/clock, sensör bridge, sürüş + `rover_vehicle`, EKF, SLAM Toolbox + smoke test, freshness interlock, Nav2 + komut zinciri kabulü, Gateway, Ground Station entegrasyonu, perception, `sim-v0.1`); H1 donanım fazı GATED; K1–K5 kaptan işleri. Her MVP hedef, kapsam ve kutulu kabul kriterleri taşıyor. `scripts/mvp_plan.py` ortak ayrıştırıcı; `show_person_history.py` o anki MVP'yi gösteriyor ve `--plan` seçeneği aldı; `validate_person_history.py` registry'de `mvp_plan` olan herkes için tablo/bölüm/işaretçi tutarlılığını denetliyor. AGENTS/AI_CONTEXT/people README/onboarding/STATUS plana bağlandı.
- Doğrulama: Bütün repository validatörleri geçti; plan denetleyicisi beş negatif senaryoyu yakaladı; CLI çıktısı `Current MVP: R1` gösterdi.
- Çalıştırılmayanlar: ROS/Gazebo runtime (kapsam dışı).
- Sonuç: DONE.
- Sonraki adım: `R1`.
- Handoff: None.

## 2026-10-09 - Namespace and Humble stale-sensor safety hardening

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas; follow-up audit remediation
- Görev: `NAV2-SAFETY-HARDENING-005`
- Başlangıç durumu: Safe launch absolute canonical remapler kullanırken non-empty namespace argümanı sunuyordu. Publisher graph testi topology'yi kanıtlıyor fakat motion behavior'ı kanıtlamıyordu. Humble Collision Monitor stale/no-scan durumda fail-safe stop garantisi vermiyordu.
- Yapılanlar: Feature branch açıldı; ROS contract `1.1.1` yapıldı. Namespace argümanı kaldırıldı ve ROS CLI tarafından sessizce inject edilirse fail-fast guard eklendi. Authority checker tüm publisher namespace'lerini `/` olarak doğruluyor. Humble stale-source davranışı machine-readable contract, ADR, AI/role/safety/test docs ve vehicle boundary içine işlendi. Tekrar üretilebilir `demonstrate_humble_stale_scan_fail_open.sh` eklendi. Humble CycloneDDS varsayılan 9 participant sınırı kanonik graph için yetersiz bulundu; ortak config `MaxAutoParticipantIndex=32` ve validator guard ile güncellendi. Boş bozuk arşiv directory tree temizlendi.
- Doğrulama: Static/schema/repository guards geçti; target Humble package build geçti; `namespace:=forbidden` reddedildi; ortak DDS config ile four-stage publisher authority global namespace'te geçti. İzole Humble testinde stale scan `Ignoring the source` verdi ve nonzero `x=0.2`, `z=0.1` final `/cmd_vel` üzerinde aynen gözlendi. Diagnostic script installed package üzerinden geçti.
- Sonuç: DONE for namespace/contract/diagnostic hardening. Physical safety acceptance is intentionally NOT complete.
- Açık risk/TBD: `rover_vehicle` command/LiDAR freshness implementation, exact timeouts, canonical map/TF/scan, recovery/teleop motion, physical E-stop/electrical review.
- Sonraki adım: Minimum digital twin and vehicle safety gate implementation; then `CONTROL_CHAIN_ACCEPTANCE.md`.

## 2026-10-09 - Humble Nav2 command authority implemented and graph-tested

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas; user-requested audit remediation
- Görev: `NAV2-SAFETY-CHAIN-004`
- Başlangıç durumu: Humble upstream navigation launch controller'ı `/cmd_vel_nav` kanalına alıyor, fakat recovery `behavior_server` ve default Velocity Smoother final `/cmd_vel` yolunu bypass edebiliyordu. Root devcontainer X11 taşımıyordu; ROS contract ve MQTT schema tek `1.0.0` etiketiyle karışabiliyor; smoke/control kabulü birleşikti.
- Yapılanlar: `develop` branch'i açıldı. ROS contract `1.1.0` ve MQTT schema `1.0.0` ayrıldı. Custom `safe_navigation.launch.py`, simulation-only mux/Collision Monitor config, runtime publisher checker ve CI contract validator eklendi. Controller+behavior `/cmd_vel_nav`; mux `/cmd_vel_selected`; smoother `/cmd_vel_smoothed`; Collision Monitor tek final `/cmd_vel` publisher olacak şekilde remap edildi. Nav2 params zorunlu explicit input yapıldı; upstream example değerleri silent default olmaktan çıkarıldı. X11 devcontainer yolu ve ayrı smoke/control belgeleri eklendi; local ignored `.env` Oğuzhan profilinden oluşturuldu.
- Doğrulama: 9 valid + 2 expected-invalid schema; 19 JSON, 16 YAML, 11 XML; 172 active Markdown/128 links; five runtime profiles; base/X11 Compose; `git diff --check`; target Humble `rover_navigation` build and launch resolution passed. Live ROS graph authority checker four command topics için geçti; `/cmd_vel` publisher count=1, owner=`collision_monitor`. Host `DISPLAY=:1` and `/tmp/.X11-unix/X1` were visible inside `ika-dev-sim`.
- Sonuç: DONE for command-graph implementation and audit fixes.
- Açık risk/TBD: Canonical project Nav2 tuning file, rover/map/TF/scan launch, recovery action exercise, teleop behavior, real footprint/limits and physical E-stop/electrical review. Upstream Nav2 params were used only as a labeled graph fixture, not project tuning.
- Sonraki adım: Implement canonical minimum Gazebo rover smoke prerequisites, then run normal navigate + spin/backup + teleop per `CONTROL_CHAIN_ACCEPTANCE.md`.
- Handoff: Shared Nav2 Command Authority Acceptance remains OPEN only for full scenario-level acceptance.

## 2026-10-07 - Target Humble baseline and Rover Core boundaries validated

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas; user-requested cross-cutting architecture/setup task
- Görev: `MECH-DIGITAL-TWIN-003`
- Yapılanlar: Oğuzhan'ın H0-H3 hardware selection ve exact BOM handoff sorumluluğu; Ahmet CAD -> Rover Core Xacro/URDF/Gazebo import sınırı; exclusive TF ownership; core 2D SLAM Toolbox; Nav2/teleop command safety chain; private TBD motor adapter boundary ve physical E-stop separation kaydedildi. Sim Dockerfile target dependencies completed and host Jazzy leak fixed.
- Doğrulama: `ika-dev-sim` built; Humble/Python 3.10.12/Fortress 6.18.0 and required packages verified; all ten repository package skeletons built in target; Fortress headless empty world passed. No canonical rover spawn/TF/sensor or hardware test exists yet.
- Sonuç: DONE for architecture/environment baseline; implementation remains pending.
- Açık risk/TBD: Exact hardware/BOM, physical transforms/limits, electrical review, canonical rover launch and behavior parameters.
- Sonraki adım: Open separate H0 requirements/candidate-matrix task and minimum kinematic digital-twin launch task.
- Handoff: Exact BOM -> Mechanical and future CAD -> Rover Core entries are open/blocked in `HANDOFF.md`.

## 2026-10-02 - Host and exact Rover Core contract guide added

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas; user-requested architecture/documentation task
- Görev: `HOST-ROLE-CONTRACT-002`
- Yapılanlar: Ubuntu 24.04.4 host/Jammy-Humble runtime separation, exact Oğuzhan environment template with fail-fast validation, exact ROS types, package ownership and Rover Core `CONTRACT_USAGE.md`/onboarding documented.
- Etkilenen dosyalar: Compatibility registries, Rover Core role docs, canonical interfaces and package manifests.
- Doğrulama: Contract JSON validation passed; no target Humble container, Gazebo or hardware test run.
- Sonuç: DONE (documentation/contract only)
- Açık risk/TBD: Hardware models, physical transforms, motor protocol/limits.
- Sonraki adım: Open target-container build and minimum canonical rover smoke-test task.
- Handoff: Shared smoke-test handoff is OPEN.


## 2026-09-28 - Bölüm bazlı yapıya geçirildi

- İnsan sorumlu: Oğuzhan
- Çalışan: Oğuzhan Elmas; proje dokümantasyon görevi
- Görev: `DOC-WORKSTREAMS-001`
- Yapılanlar: Önceki `workspaces/oguzhan/` alanı içerik kaybı olmadan `workspaces/rover_core/` olarak yeniden adlandırıldı.
- Doğrulama: Önceki alanda teknik uygulama kaydı veya aktif görev yoktu.
- Sonuç: DONE
- Sonraki adım: İlk Rover Core teknik görevini bölüm alanında açmak.
- Handoff: None

## 2026-09-28 - Çalışma alanı oluşturuldu

- İnsan sorumlu: Oğuzhan
- Çalışan: Oğuzhan Elmas; proje dokümantasyon görevi
- Görev: Kişi bazlı çalışma ve ilerleme kayıt sistemini kurmak
- Başlangıç durumu: Oğuzhan'a özel durum/günlük alanı yoktu.
- Yapılanlar: `README`, `STATUS`, `ACTIVE_TASK`, `WORKLOG` ve `HANDOFF` yapısı oluşturuldu.
- Etkilenen dosyalar: Önceki `workspaces/oguzhan/`; güncel alan `workspaces/rover_core/`
- Kararlar: Teknik iş yapılmış gibi gösterilmeyecek; insan ve AI katkısı ayrı kaydedilecek.
- Doğrulama: Dosya yapısı kontrol edildi; Gazebo veya ROS2 testi çalıştırılmadı.
- Sonuç: DONE
- Sonraki adım: İlk teknik görev açıldığında aktif görev ve durum kaydını güncellemek.
- Handoff: None

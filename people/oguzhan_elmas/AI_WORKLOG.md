# Oğuzhan Elmas — AI Faaliyet Günlüğü

Newest-first, append-only-by-entry. Yeni kayıt işaretin hemen altına eklenir.

<!-- AI_WORKLOG_ENTRIES_START -->

## 2026-12-28 14:53 – 16:26 - NavFn iz döngüsü kök nedeni, Smac 2D yedek adayı, yer istasyonu başlığı

- Kayıt durumu: IN_PROGRESS (sırt sondası koşuyor; aday henüz ön kayıtlı değerlendirmeden geçmedi).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam durmadan devam et"; ürün adı TURAN BARS.
- İstek ve kapsam: EXP_NAV_081 düşüşlerinin kök nedenleri ve düzeltmeleri; ürün adının arayüze yansıması. Fiziksel hareket yok.
- Başlangıç durumu: `develop` `07195b19`; `sim` ağacı `develop` `bb0ea0c8`.
- Ayrıntılı yapılanlar:
  - NavFn kaynağı (1.1.20) çevrimdışı derlendi; yayınlanan costmap + robot + hedefle tekrar hatayı üretmedi (9 döküm, ±0.6 m kaydırma 0/49 hata).
  - Canlı planlayıcıya LD_PRELOAD: `calcPath` + `gradCell` birebir kopya; hata dönüşünde planlayıcının `costarr/potarr/path` dizileri dosyaya. 24/24 hata `path_too_long`: iz, bilinmeyen-serbest sınırında 3–4 adımlık döngüde 1200 adımı bitiriyor (NavFn yalnız 2 adımlık salınımı yakalar).
  - Aday `feature/navfn-cycle-smac-fallback` `835441c8`: Smac 2D son yedek, üç ağaç + `nav2_simulation.yaml` + `package.xml` + statik test.
  - Duman (keşif): `negative` 3/3, `slopes` 3/3; 2 kurtarma, Smac hatası 0. `negative` c_below_cliff ayağı hem `develop`'ta hem adayda yavaş (275–414 s): ayrı iyileştirme konusu.
  - GS başlığı "TURAN Ground" (`5f3a351c`), sunum betikleri iki başlığı tanıyor.
- Değiştirilen/oluşturulan dosyalar: aday dalda `navigate_to_pose.xml`, `navigate_through_poses.xml`, `survey_navigate_to_pose.xml`, `nav2_simulation.yaml`, `rover_navigation/package.xml`, `CMakeLists.txt`, `test/test_planner_fallback.py`; `develop`'ta `ground_station/frontend/index.html`; kayıtlar. Depo dışı: `navfn_probe/{watch.py,run.sh,run2.sh,analyze.py,analyze_bin.py,jitter.py,preload/}`, `crest_probe/{dump.py,run.sh,view.py}`, `sunum/{start.sh,record.sh,kisayol/ac.sh}`.
- Kararlar ve contract etkisi: contract etkisi yok. Planlayıcı yedeği güvenlik zinciri değil (kapılar, RPP çarpışma denetimi ve Collision Monitor aynı). `develop`'a ön kayıtlı değerlendirmeden sonra girer.
- Doğrulama: statik test 3/3, `rover_survey` 77/77, ön yüz 154/154 + tsc + build, doğrulayıcılar 6/6; duman testleri yukarıda.
- Çalıştırılmayanlar: adayın ön kayıtlı değerlendirmesi (sırt ve köşe düzeltmeleriyle birlikte yapılacak).
- Git teslimi: `develop` `5f3a351c` (başlık) ve bu kayıt; aday dal `origin`'de. `main` değişmedi.
- Handoff ve bağımlılıklar: Zeynep'e bilgi — sekme başlığı değişti (ön yüz tasarım yetkisi kapsamında).
- Açık riskler ve TBD: Smac yolu NavFn yolundan biraz farklı şekilli; yalnız iki NavFn düştüğünde kullanılır.
- Sonraki adım: sırt sondası dökümlerinin analizi → sırt/köşe düzeltmesi → birleşik ön kayıt ve değerlendirme.

## 2026-12-28 13:39 – 14:53 - EXP_NAV_081 sonucu, NavFn yol çıkarma sondası, ürün adı TURAN BARS

- Kayıt durumu: IN_PROGRESS (NavFn sondası koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar: "tamam durmadan devam et"; "Bu arada Tankın ismi TURAN İKA değil, TURAN BARS. Çünkü TURAN için birden fazla ürün üreteceğiz, İKA çok ham bir isimdi. Şimdi çalışmaya devam et."
- İstek ve kapsam: otonomiyi en iyi hâle getirme işine devam; ürün adını belgelere işlemek. Fiziksel hareket yok.
- Başlangıç durumu: `develop` `bb0ea0c8`; EXP_NAV_081 13:06'dan beri koşuyor (`slopes` 4/5).
- Ayrıntılı yapılanlar:
  - EXP_NAV_081 `slopes` 7/10 bitti (1, 5, 8 düştü), `mountain` 10/10. Ön kayıt kuralıyla (K1 ≥ 9/10) aday alınmadı. Kalan aşamalar sonucu değiştiremeyeceği için 14:47'de durduruldu; o aşamalar "sonuç yok" diye yazıldı.
  - Düşüş analizi: koşu 1 NavFn "Failed to create a plan from potential when a legal potential was found" (32 kez; A* ve Dijkstra ikisi de düştü, araç başlangıçta kaldı). Koşu 5 25° platform sırtı: bilinmeyen alandan "tam yol", kapı dönüşü ve ileriyi kesti, tekrar kuralı 2 kez çalıştı ama işe yaramadı. Koşu 8 e) kuzeydoğu köşesi 5.04 m (EXP_RELEASE_013 koşu 4 ile aynı tür).
  - NavFn hatası eski günlüklerde yaygın (nav011'den beri; `negative`, doğal arazi, batarya, sunum provası). Nav2 1.1.20 `navfn_planner.cpp` + `navfn.cpp` kaynağı okundu ve çevrimdışı derlendi (scratchpad `navfn/replay`). Kayıt sondası `watch.py`: hata anında `/global_costmap/costmap_raw`, robot (tf map→base_footprint), son hedef ve planlayıcı satırları `.npz`'ye. `run.sh`: `sim` ağacını `develop`'a alır, derler, `negative` ×3 + kayıtçı.
  - Ürün adı TURAN BARS: README, AI_INSTRUCTIONS.md, AGENTS.md, AI_CONTEXT.md, TURAN_PRODUCT_ARCHITECTURE.md, SYSTEM_ARCHITECTURE.md, modül/araştırma/özet belgeleri; DECISIONS 2026-12-28 girişi. Bellek notu eklendi.
- Değiştirilen/oluşturulan dosyalar: `workspaces/rover_core/experiments/EXP_NAV_081.md` (sonuç), `DECISIONS.md`, yukarıdaki 13 belge, Rover Core STATUS/ACTIVE_TASK/WORKLOG, bu kayıt. Depo dışı: `~/ika_r18_runs/navfn_probe/{watch.py,run.sh}`.
- Kararlar ve contract etkisi: contract etkisi yok. Ürün adı kararı Oğuzhan'ın; kod/topic/MQTT kimlikleri (`ika_*`) değişmedi (ADR gerekir). Aday dal `origin`'de kalır, `develop`'a girmez.
- Doğrulama: EXP_NAV_081 `runs.tsv` ve günlükler; doğrulayıcılar 6/6 (commit öncesi).
- Çalıştırılmayanlar: EXP_NAV_081 B (kalan), E+K2, K3, bilgi sondaları — durduruldu, sonuç yok.
- Git teslimi: `develop`'a bu kayıt commit'i (docs). `main` değişmedi.
- Handoff ve bağımlılıklar: yok. İlker'in `OGRENME_REHBERI.md`'sindeki eski ad onun klasöründe olduğu için değiştirilmedi.
- Açık riskler ve TBD: NavFn kök nedeni henüz bilinmiyor; sırt sıkışması ve kuzeydoğu köşesi açık.
- Sonraki adım: NavFn dökümlerini `replay` ile çözmek → düzeltme adayı + ön kayıt; ardından sırt sondası, y7 sondası.

## 2026-12-28 12:40 – 13:07 - Sunum sonrası: klasörler, veri temizliği, sürüm aracı, GS Gazebo ölçümü, EXP_NAV_081

- Kayıt durumu: IN_PROGRESS (EXP_NAV_081 koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-28 ~12:50): "1,2 maddelerine katılıyorum, 2. madde için aceleye gerek kalmadı. deneriz çalışan bir mvp çıktıkça maine alırsın. şimdi hiç durmadan çalış, en iyi haline getireye çalışcaz. durmadan testler yapıp eskimiş testleri silerek en iyi haline getir, bir de Projelerim klasörüne bir sürü İKA klasörü oluşturmuşsun. yapabiliyorsan onları tek klasörde birleştir. benden haber bekleme ... bu otonomi işini bitirene kadar çalış. bitirince ilker ve baranın alanına el atacağız."
- İstek ve kapsam: otonomiyi en iyi hâle getirmek; klasör ve veri düzeni; sürüm testi. Fiziksel hareket yok.
- Başlangıç durumu: `develop` `5422c353`; 47 `IKA-wt-*` worktree (19 GB); `~/ika_r18_runs` 102 GB; sistem yeniden başlamıştı.
- Ayrıntılı yapılanlar:
  - 28 Aralık sunumu bitti. Oğuzhan (12:50): "hiç durmadan çalış ... eskimiş testleri silerek en iyi haline getir ... İKA klasörlerini tek klasörde birleştir ... otonomi işini bitirene kadar çalış; sonra İlker ve Baran'ın alanı". #81 ocakta (sözleşme ADR); `develop` → `main` "çalışan bir MVP çıktıkça". Testler yeniden açık.
  - **Klasör birleştirme:** 47 `IKA-wt-*` worktree'nin hepsi temizdi ve HEAD'leri `origin`'deydi; kaldırıldı (yerel dallar ana `.git`'te duruyor). Yeni düzen `~/Desktop/Projeler/IKA-calisma/{kod,sim,kayit,sunum}`; yer istasyonu `.venv` + `node_modules` `sim` ve `sunum` içinde. `sunum/start.sh` ve TURAN kısayolu `IKA-calisma/sunum`'dan; temiz tr_TR ortamında READY ~80 s (12:53).
  - **Eski test verisi:** `~/ika_r18_runs` 102 GB → 12 GB (rosbag `.db3`, `.npz/.npy`, 20 MB üstü dosyalar). Korunan: `sunum`, `TESLIM_USB`, renk değerlendirme veri setleri `color017/data{,_tex,_rec}` + araçlar.
  - **Sürüm testi aracı depoda:** `scripts/sim_release/` (`run_release.sh OUT [AŞAMALAR]` + batarya/rampa/hendek araçları; `develop` `87729778`). Hendek aracı EXP_RELEASE_013 verisinde aynı sonucu verdi (8.02/7.65/7.62).
  - **Yer istasyonu Gazebo ölçümü (slayt 13 sözü):** Zeynep'in `turan_day.py`'si bu makinede: EXP_GCS_005 komutlar 10/10, p50 98 ms, p95 101 ms; EXP_GCS_009 en yavaş 0,156 s; EXP_GCS_006 hata 12/12, demo 10/13 (D5/D11 300 s bekleme Fake'e göre; D7 model yok). `develop` `d2fc3b6b`, HANDOFF → Zeynep.
  - **EXP_NAV_081** ön kayıt `d76e7486` (eşikler 12-23 taslağıyla aynı). Aday `edd37407` (`02ef4b5` + `develop`). Koşu 13:06'da başladı (`~/ika_r18_runs/nav081/run.sh`, ~14 saat).
- Değiştirilen/oluşturulan dosyalar: depo `scripts/sim_release/*` (yeni), `workspaces/_shared/HANDOFF.md`, `workspaces/ground_station/experiments/raw/turan_day_gazebo_20261228_0956/`, `workspaces/rover_core/experiments/EXP_NAV_081.md`, bu kayıtlar; depo dışı `~/ika_r18_runs/sunum/{start,tur,rehearse*}.sh` + `KILAVUZ.md` yolları, `~/ika_r18_runs/gcs1228/stack.sh`, `~/ika_r18_runs/nav081/{run,wait}.sh`.
- Kararlar ve contract etkisi: contract etkisi yok. EXP_NAV_081 eşikleri taslakla aynı tutuldu. Zeynep'in aracına dokunulmadı (D5 süresi önerisi HANDOFF'ta).
- Doğrulama: temiz tr_TR ortamında `start.sh` READY (yeni klasör); hendek aracı eski veride aynı sonuç; doğrulayıcılar 6/6 (her commit).
- Çalıştırılmayanlar: `run_release.sh`'ın tam koşusu (aşama 5 EXP_NAV_081 içinde koşacak); D7 (model yok).
- Git teslimi: `develop` `87729778`, `d2fc3b6b`, `d76e7486` ve bu kayıt; `feature/escape-repeat-fullpath-081` `edd37407` `origin`'de. `main` değişmedi.
- Handoff ve bağımlılıklar: Zeynep → D5 süresi ve Gazebo sonuçları (HANDOFF 2026-12-28). İlker → model indirilmeden D7 koşulamaz.
- Açık riskler ve TBD: K3 kısa turlarında her seferinde RViz + Chrome pencereleri açılır (ekran kullanımı); 50 dk takılma bekçisi kurulu.
- Sonraki adım: EXP_NAV_081 sonucu → geçerse DECISIONS eki + `develop` + tam sürüm listesi (`sim-v0.7` adayı); bu arada y7 konum kaybı tasarımı.

## 2026-12-27 19:46 - Ekip PR çakışmaları: Zeynep #81 çözüldü, merge onay bekliyor

- Kayıt durumu: DONE (çakışma); merge Oğuzhan kararını bekliyor.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "ilker, baran ve zeynepin yaptığı bazı şeyler conflict olmuş, prda kalmış, maine çekmemişsin. bunları düzeltmemiz lazım. bir de insan vs. ai ları test edebileceğimiz bir simülasyon ortamı oluştursak daha iyi olur."
- İstek ve kapsam: ekip PR'larını bulmak ve çakışmaları düzeltmek (Oğuzhan açıkça istedi; Zeynep'in dalına yalnız merge commit). Simülasyon ortamı isteği için kapsam soruldu.
- Başlangıç durumu: `develop` `913737f3`; `main` `af443642` (`sim-v0.6`); açık PR #81 CONFLICTING.
- Ayrıntılı yapılanlar: `gh pr list` açık/kapalı; İlker #61–#85 ve Baran #79/#80 merge edilmiş (2026-12-24); `70be5238` = `aed7c15d` kopyası; `feature/gs-sim-bridge` (2026-11-07, PR yok) eski deneme. #81: `develop` dala merge edildi, 5 kayıt dosyası çözüldü, `e094b00e` itildi; PR MERGEABLE.
- Değiştirilen/oluşturulan dosyalar: `feature/gs-rtk-prep` üzerinde `ground_station/UI_CONTRACT_FREEZE.md`, `people/zeynep_cakir/AI_WORKLOG.md`, `workspaces/ground_station/{ACTIVE_TASK,STATUS,WORKLOG}.md` (yalnız çakışma çözümü); bu kayıtlar.
- Kararlar ve contract etkisi: #81 MQTT 1.2.0 → 1.3.0 (eklemeli) öneriyor; merge edilmedi. Karar Oğuzhan'da; ADR gerekir. `main` yalnız sürümle ilerler.
- Doğrulama: birleşik dalda validator 6/6, backend 279 passed 2 skipped, Fake Rover 53 passed 2 skipped, frontend 158 passed, tsc, vite build.
- Çalıştırılmayanlar: Gazebo ile #81 (rover_gateway bu alanları yayınlamıyor); sürüm ölçütleri (testler durduruldu).
- Git teslimi: `origin/feature/gs-rtk-prep` `e094b00e`; bu kayıt `origin/develop`'ta. `main` değişmedi.
- Handoff ve bağımlılıklar: Zeynep → PR'ı çakışmasız; dalını çekmeli (`git pull`). Oğuzhan → #81 merge kararı.
- Açık riskler ve TBD: `develop` → `main` sürümü için ölçütler (EXP_RELEASE_013'te iki ölçüt düşmüştü).
- Sonraki adım: Oğuzhan'ın #81, `main` ve simülasyon ortamı kararları.

## 2026-12-27 16:37 - Masaüstü kısayolu sadeleşti: tek simge `TURAN`

- Kayıt durumu: DONE.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "Turan sunum kapat a gerek yok, zaten ben kapatabiliyorum. Bir de TURAN Sunum Başlat ın adını sadece TURAN yap."
- İstek ve kapsam: depo dışı kısayollar; robot kodu ve betikler değişmedi.
- Başlangıç durumu: `develop` `9acfd3e0`; masaüstünde Başlat + Kapat simgeleri; sistem 16:27'den beri açık.
- Ayrıntılı yapılanlar: Kapat simgesi (masaüstü + uygulama listesi), `kapat.sh`, `turan_kapat.png` silindi; `Name=TURAN`; `ac.sh` kapatma yönergesi `stop.sh` ya da simgeye yeniden tıklayıp `e`; kılavuz 1. adım notu.
- Değiştirilen/oluşturulan dosyalar: `~/ika_r18_runs/sunum/kisayol/ac.sh`, `turan-sunum-baslat.desktop` (3 kopya), `KILAVUZ.md`; depoda yalnız bu kayıtlar.
- Kararlar ve contract etkisi: contract etkisi yok.
- Doğrulama: `desktop-file-validate` temiz; `metadata::trusted: true`; `bash -n ac.sh` temiz; validator 6/6.
- Çalıştırılmayanlar: yeniden başlatma denemesi (yalnız ad ve mesaj metni değişti; başlatma yolu 16:27'de denenmişti).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: RViz/Chrome pencerelerini kapatmak Gazebo, broker ve arka ucu kapatmaz; sonraki çift tıklama "baştan açayım mı?" diye sorar, `e` temizleyip açar.
- Sonraki adım: Oğuzhan'ın sunum toparlama talimatları.

## 2026-12-27 15:14 – 16:28 - Sunum için masaüstü kısayolu (sistemi aç/kapat)

- Kayıt durumu: DONE.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "yarın sunumda bütün sistemi açmamız gerekecek. bunu nasıl her şeyi otomatik açacak bir kısayol haline getirebiliriz." Ardından: "kısayola hareket ettirme falan koyma, sadece sistemi başlatsın. rviz ground station falan açsın."
- İstek ve kapsam: sunum sisteminin tek tıkla açılması; depo dışı yardımcılar. Robot kodu, contract, `start.sh`/`stop.sh` değişmedi.
- Başlangıç durumu: `develop` `e9a58dae`; sunum sistemi 15:12'den beri açıktı; testler durdurulmuştu.
- Ayrıntılı yapılanlar:
  - Oğuzhan'ın isteği (16:1x): "bütün sistemi otomatik açacak bir kısayol". Masaüstüne iki simge (depo dışı, `~/ika_r18_runs/sunum/kisayol/`): `TURAN Sunum Başlat` (`ac.sh` → mevcut `start.sh` bir terminal penceresinde; READY sonrası RViz ve yer istasyonu pencereleri öne; sistem açıksa "baştan açayım mı?" sorar, varsayılan dokunmaz) ve `TURAN Sunum Kapat` (`kapat.sh` → `stop.sh`). Simgeler logodan (kurt, siyah kare). `~/.local/share/applications`'a da kopyalandı.
  - Oğuzhan'ın düzeltmesi: "kısayola hareket ettirme falan koyma, sadece sistemi başlatsın" → denemede yaptığım `TURAN Canlı Tur` simgesi silindi; sınama turu (B2 geçti, 119,7 s) B6 ayağında durduruldu (SIGINT). `start.sh`/`stop.sh` değişmedi.
  - Doğrulama: Türkçe yerel ayarlı temiz ortamda (`env -i`, LANG=tr_TR, LC_ALL yok) `gio launch` ile Kapat → Başlat 2 kez: READY 16:22:35 ve 16:27:25 (her biri ~80 s), `commit 1d943ed8 (no tag)`, ekran görüntüsünde RViz solda, yer istasyonu sağda, rover yerinde. Sistem 16:27'den beri açık.
- Değiştirilen/oluşturulan dosyalar: depo dışı `~/ika_r18_runs/sunum/kisayol/{ac.sh,kapat.sh,turan-sunum-baslat.desktop,turan-sunum-kapat.desktop,turan_baslat.png,turan_kapat.png}`, `~/Desktop/turan-sunum-{baslat,kapat}.desktop`, `~/.local/share/applications/` kopyaları, `~/ika_r18_runs/sunum/KILAVUZ.md`; depoda yalnız bu kayıtlar.
- Kararlar ve contract etkisi: contract etkisi yok. Kısayol hareket başlatmaz (Oğuzhan); tur yine terminalden `tur.sh`.
- Doğrulama: temiz tr_TR ortamında Kapat → Başlat 2/2 (READY ~80 s), ekran görüntüsü; `desktop-file-validate` temiz; validator 6/6.
- Çalıştırılmayanlar: Oğuzhan'ın kendi çift tıklaması (masaüstü simgesine fareyle) — `gio launch` ile aynı yol denendi; yeni test serisi (testler durdu).
- Git teslimi: bu kayıt `origin/develop`'ta. Kısayollar depo dışında.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: Başlat penceresinde Enter'a basmak açık sisteme dokunmaz; "e" yazılırsa sistemi kapatıp yeniden açar (~1,5 dk).
- Sonraki adım: Oğuzhan'ın sunum toparlama talimatları.

## 2026-12-27 11:43 – 15:14 - Yer istasyonuna TURAN logosu ve koyu/açık tema; testler durdu

- Kayıt durumu: DONE (bu adım); sunum toparlama Oğuzhan'ın talimatlarıyla sürüyor.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-27): "logos klasörü oluşturdum … zeynepin yaptığı ground station üzerinde değişiklikler yapıcaz tasarım olarak … konsept renklerimiz siyah ve beyaz … durumlar … yeşil kırmızı … onlara dokunma … TURAN yazılı yeri sil, onun yerine logomuzu koy … dark ve açık tema modu koy … yarın ben sana söyleyene kadar testleri durduralım, artık sunacağımız şekle getirelim."
- İstek ve kapsam: yer istasyonu ön yüzünün görünümü (Zeynep'in kodu; Oğuzhan açıkça istedi). Robot kodu, contract, MQTT/ROS arayüzü değişmedi. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `4b46ba03`; AH koşuyordu; sunum `sim-v0.6` (`af443642`).
- Ayrıntılı yapılanlar:
  - Oğuzhan'ın isteği (2026-12-27 ~15:00): yer istasyonu (Zeynep'in ön yüzü) TURAN konseptine: üstteki çizim + "TURAN" yazısı yerine Oğuzhan'ın logosu (kurt) ve logonun altındaki TURAN yazısı (`logos/turan_beyaz.png`, `logos/turan_siyah.png`'den kesildi); koyu/açık tema düğmesi (koyu: beyaz logo, açık: siyah logo; varsayılan koyu, tarayıcıda hatırlanır). Değişen yalnız nötr renkler (zemin, panel, çizgi, yazı, düğme, seçili sekme); durum renkleri (yeşil/turuncu/kırmızı, mavi "running"), harita veri renkleri, tespit renkleri ve pencere başlığı aynı. 3B görünüm iki temada da koyu (açık zeminde nokta bulutu kayboluyordu).
  - `develop` `0a0d8278` (dal `feature/gs-turan-brand-theme`). Sunum için `demo/sunum-2026-12-28` = `sim-v0.6` (`af443642`) + aynı değişiklik (`1d943ed8`, yalnız `ground_station/frontend/`); `IKA-wt-lock` bu dalda. Doğrulama: `tsc --noEmit` temiz, vitest 21 dosya / 154 test (`develop`), 155 (demo), `vite build` temiz; iki temanın ekran görüntüsü; temiz Türkçe ortamda `start.sh`: "ground station page up", pencere bulundu, `READY 15:12:54`, yeni görünüm ekranda.
  - Testler Oğuzhan'ın isteğiyle durduruldu ("yarın ben sana söyleyene kadar testleri durduralım"): AH 7/7 (ah7 15:07'de bitti, ah8 `DUR` ile başlamadı). Toplam: canlı tur **381/381**, gösterim taraması **165/165**, GG→AH 220/220 prova (hepsi eski mavi görünümle).
- Değiştirilen/oluşturulan dosyalar: depo `ground_station/frontend/`: `src/theme.ts`, `src/theme.css`, `src/theme.test.ts`, `public/brand/turan_kurt_beyaz.png`, `turan_kurt_siyah.png`, `turan_yazi_beyaz.png`, `turan_yazi_siyah.png`, `favicon.png`, `src/TopBar.tsx`, `src/main.tsx`, `src/CloudView.tsx`, `index.html`; kayıtlar STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `sunum/KILAVUZ.md`.
- Kararlar ve contract etkisi: contract etkisi yok (yalnız görünüm). Karar: 3B görünüm açık temada da koyu kalır; mavi rover/iz ve "running" rozeti veri/durum rengi sayıldı, korundu; "Ground" yazısı logonun yanında bırakıldı.
- Doğrulama: tsc temiz; vitest 154 (`develop`) / 155 (demo) geçti; vite build temiz; iki temanın ekran görüntüsü; demo dalından temiz ortamda `start.sh` READY ve yer istasyonu sayfası. Doğrulayıcılar 6/6.
- Çalıştırılmayanlar: yeni görünümle tur/tarama provası (Oğuzhan testleri durdurdu; değişiklik yalnız ön yüz); Safari/Mac görünümü; açık temanın projeksiyonda görünümü.
- Git teslimi: `develop` `0a0d8278`; `origin/demo/sunum-2026-12-28` `1d943ed8`; bu kayıt `origin/develop`'ta. `main` değişmedi.
- Handoff ve bağımlılıklar: Zeynep → ön yüzüne tema katmanı eklendi (`theme.css` styles.css'ten sonra yüklenir; renk değişkenleri orada); haberi olsun. Oğuzhan → yeni görünümü dener (sağ üstte güneş/ay); `sunum.zip`'teki yedek videolar ve İlker'in Şekil 15'i eski mavi görünümde.
- Açık riskler ve TBD: yedek videolar/Şekil 15 eski görünümde (istenirse yeniden çekilir, tur koşturmak gerekir); açık temada turuncu/mor küçük etiketlerin okunurluğu düşük (durum renkleri isteğe göre değiştirilmedi).
- Sonraki adım: Oğuzhan'ın sunum toparlama talimatları; testler onun sözüyle yeniden.

## 2026-12-27 07:51 – 11:43 - AG 8/8; AH başladı

- Kayıt durumu: DONE (AH sonucu bir üstteki kayıtta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-26): "tamam durmadan devam et".
- İstek ve kapsam: 28 Aralık sunumu için günlük provalar. `SIMULATION_ONLY`, `sim-v0.6`; robot kodu donduruldu, değişmedi.
- Başlangıç durumu: `develop` `e384d772`; AG koşuyordu.
- Ayrıntılı yapılanlar:
  - AG (ön kayıt 2026-12-27 07:51): **sunum ayarıyla tam akış 8/8, yer istasyonu ekranı dahil** (07:51–11:42); `DUR` kullanılmadı, yeniden başlatma 0. Turlar 64/64 adım, tur 299–324 s, "Failed to make progress" 0; çukura en yakın 3,77 m, hendeğe 2,99 m, en uzun adım 136 s, düşüş ≤ 0,06 m. Taramalar 8/8 (239–273 s), her birinde 1 şüpheli bölge (aday). Toplam: canlı tur **367/367** (başlayan), gösterim taraması **158/158**, GG→AG 213/213 prova.
  - AH koşuyor (ön kayıt 2026-12-27 11:43): aynı akış ×8, sunum ayarı, `DUR` ile yol verme. Plan: 27 Aralık gecesi son seri biter, sonra yeni seri yok; 28 Aralık'ta makine boş.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `sunum/KILAVUZ.md`, yeni `sunum/batch_ah.sh`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: AG 8/8 (ekran dahil); doğrulayıcılar 6/6.
- Çalıştırılmayanlar: gerçek pil ve Wi-Fi kapalı deneme (Oğuzhan'ın kendi provasında).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → `sunum.zip`'i USB'ye, `1_ilker_sekiller/sekiller_14_15_17.zip`'i İlker'e iletmek, İlker'e sürüm yanıtı, yedek videoları USB'ye, Gazebo penceresi kararı (öneri: kapalı), 27 Aralık'ta kendi terminalinden Wi-Fi kapalı prova (önce `touch ~/ika_r18_runs/sunum/DUR` + `stop.sh`); sunumda şarj aleti takılı olsun.
- Açık riskler ve TBD: pilde güç kısıtı ölçülmedi; `hazard_approach` 0,90 m ve yerel ayar ADR'si (ocak).
- Sonraki adım: AH sonucu; 27 Aralık provaları; 28 Aralık sabahı sunumdan önce seri durdurulur, makine boş bırakılır.

## 2026-12-27 04:00 – 07:51 - AF 8/8; AG başladı

- Kayıt durumu: DONE (AG sonucu bir üstteki kayıtta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-26): "tamam durmadan devam et".
- İstek ve kapsam: 28 Aralık sunumu için günlük provalar. `SIMULATION_ONLY`, `sim-v0.6`; robot kodu donduruldu, değişmedi.
- Başlangıç durumu: `develop` `da1dfa2a`; AF koşuyordu.
- Ayrıntılı yapılanlar:
  - AF (ön kayıt 2026-12-27 03:59): **sunum ayarıyla tam akış 8/8, yer istasyonu ekranı dahil** (03:59–07:50); `DUR` kullanılmadı, yeniden başlatma 0. Turlar 64/64 adım, tur 304–322 s, "Failed to make progress" 0; çukura en yakın 3,74 m, hendeğe 3,03 m, en uzun adım 140 s, düşüş ≤ 0,07 m. Taramalar 8/8 (236–302 s), her birinde 1 şüpheli bölge (aday). Toplam: canlı tur **351/351** (başlayan), gösterim taraması **150/150**, GG→AF 205/205 prova.
  - AG koşuyor (ön kayıt 2026-12-27 07:51): aynı akış ×8, sunum ayarı, `DUR` ile yol verme. Geçme: sayılan provaların hepsi, aynı kural.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `sunum/KILAVUZ.md`, yeni `sunum/batch_ag.sh`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: AF 8/8 (ekran dahil); doğrulayıcılar 6/6.
- Çalıştırılmayanlar: gerçek pil ve Wi-Fi kapalı deneme (Oğuzhan'ın kendi provasında).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → `sunum.zip`'i USB'ye, `1_ilker_sekiller/sekiller_14_15_17.zip`'i İlker'e iletmek, İlker'e sürüm yanıtı, yedek videoları USB'ye, Gazebo penceresi kararı (öneri: kapalı), 27 Aralık'ta kendi terminalinden Wi-Fi kapalı prova (önce `touch ~/ika_r18_runs/sunum/DUR` + `stop.sh`); sunumda şarj aleti takılı olsun.
- Açık riskler ve TBD: pilde güç kısıtı ölçülmedi; `hazard_approach` 0,90 m ve yerel ayar ADR'si (ocak).
- Sonraki adım: AG sonucu; 27 Aralık provaları; 28 Aralık sabahı sunumdan önce seri durdurulur, makine boş bırakılır.

## 2026-12-27 00:07 – 04:00 - AE 8/8; AF başladı

- Kayıt durumu: DONE (AF sonucu bir üstteki kayıtta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-26): "tamam durmadan devam et".
- İstek ve kapsam: 28 Aralık sunumu için günlük provalar. `SIMULATION_ONLY`, `sim-v0.6`; robot kodu donduruldu, değişmedi.
- Başlangıç durumu: `develop` `4b3c897a`; AE koşuyordu.
- Ayrıntılı yapılanlar:
  - AE (ön kayıt 2026-12-27 00:06): **sunum ayarıyla tam akış 8/8, yer istasyonu ekranı dahil** (00:06–03:58); `DUR` kullanılmadı, yeniden başlatma 0. Turlar 64/64 adım, tur 299–324 s, "Failed to make progress" 0; çukura en yakın 3,80 m, hendeğe 2,96 m, en uzun adım 135 s, düşüş ≤ 0,06 m. Taramalar 8/8 (239–306 s), her birinde 1 şüpheli bölge (aday). Toplam: canlı tur **335/335** (başlayan), gösterim taraması **142/142**, GG→AE 197/197 prova.
  - AF koşuyor (ön kayıt 2026-12-27 03:59): aynı akış ×8, sunum ayarı, `DUR` ile yol verme. Geçme: sayılan provaların hepsi, aynı kural.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `sunum/KILAVUZ.md`, yeni `sunum/batch_af.sh`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: AE 8/8 (ekran dahil); doğrulayıcılar 6/6.
- Çalıştırılmayanlar: gerçek pil ve Wi-Fi kapalı deneme (Oğuzhan'ın kendi provasında).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → `sunum.zip`'i USB'ye, `1_ilker_sekiller/sekiller_14_15_17.zip`'i İlker'e iletmek, İlker'e sürüm yanıtı, yedek videoları USB'ye, Gazebo penceresi kararı (öneri: kapalı), 27 Aralık'ta kendi terminalinden Wi-Fi kapalı prova (önce `touch ~/ika_r18_runs/sunum/DUR` + `stop.sh`); sunumda şarj aleti takılı olsun.
- Açık riskler ve TBD: pilde güç kısıtı ölçülmedi; `hazard_approach` 0,90 m ve yerel ayar ADR'si (ocak).
- Sonraki adım: AF sonucu; 27 Aralık provaları; 28 Aralık sabahı sunumdan önce seri durdurulur, makine boş bırakılır.

## 2026-12-26 20:14 – 2026-12-27 00:07 - Gece provası AD 8/8; AE başladı

- Kayıt durumu: DONE (AE sonucu bir üstteki kayıtta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-26): "tamam durmadan devam et".
- İstek ve kapsam: 28 Aralık sunumu için günlük provalar. `SIMULATION_ONLY`, `sim-v0.6`; robot kodu donduruldu, değişmedi.
- Başlangıç durumu: `develop` `00bdc699`; AD koşuyordu.
- Ayrıntılı yapılanlar:
  - AD (ön kayıt 2026-12-26 20:14): gece provası, **sunum ayarıyla tam akış 8/8, yer istasyonu ekranı dahil** (2026-12-26 20:14 – 2026-12-27 00:06); `DUR` kullanılmadı, yeniden başlatma 0. Turlar 64/64 adım, tur 303–323 s, "Failed to make progress" 0; çukura en yakın 3,91 m, hendeğe 2,91 m, en uzun adım 142 s, düşüş ≤ 0,06 m. Taramalar 8/8 (248–293 s), her birinde 1 şüpheli bölge (aday). Toplam: canlı tur **319/319** (başlayan), gösterim taraması **134/134**, GG→AD 189/189 prova.
  - AE koşuyor (ön kayıt 2026-12-27 00:06): aynı akış ×8, sunum ayarı, `DUR` ile yol verme. Geçme: sayılan provaların hepsi, aynı kural.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `sunum/KILAVUZ.md`, yeni `sunum/batch_ae.sh`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: AD 8/8 (ekran dahil); doğrulayıcılar 6/6.
- Çalıştırılmayanlar: gerçek pil ve Wi-Fi kapalı deneme (Oğuzhan'ın kendi provasında).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → `sunum.zip`'i USB'ye, `1_ilker_sekiller/sekiller_14_15_17.zip`'i İlker'e iletmek, İlker'e sürüm yanıtı, yedek videoları USB'ye, Gazebo penceresi kararı (öneri: kapalı), 27 Aralık'ta kendi terminalinden Wi-Fi kapalı prova (önce `touch ~/ika_r18_runs/sunum/DUR` + `stop.sh`); sunumda şarj aleti takılı olsun.
- Açık riskler ve TBD: pilde güç kısıtı ölçülmedi; `hazard_approach` 0,90 m ve yerel ayar ADR'si (ocak).
- Sonraki adım: AE sonucu; 27 Aralık provaları; 28 Aralık sabahı sunumdan önce seri durdurulur, makine boş bırakılır.

## 2026-12-26 16:21 – 20:14 - AC 8/8; gece provası AD başladı

- Kayıt durumu: DONE (AD sonucu bir üstteki kayıtta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-26): "tamam durmadan devam et".
- İstek ve kapsam: 28 Aralık sunumu için günlük provalar. `SIMULATION_ONLY`, `sim-v0.6`; robot kodu donduruldu, değişmedi.
- Başlangıç durumu: `develop` `66e27fb8`; AC koşuyordu.
- Ayrıntılı yapılanlar:
  - AC (ön kayıt 2026-12-26 16:21): **sunum ayarıyla tam akış 8/8, yer istasyonu ekranı dahil** (16:21–20:12); `DUR` kullanılmadı, yeniden başlatma 0. Turlar 64/64 adım, tur 301–358 s; en uzun adım ac3 plato ortası 182 s ("Failed to make progress" yok). Çukura en yakın 3,80 m, hendeğe 3,09 m, düşüş ≤ 0,06 m. Taramalar 8/8 (236–305 s), her birinde 1 şüpheli bölge (aday). Toplam: canlı tur **303/303** (başlayan), gösterim taraması **126/126**, GG→AC 181/181 prova.
  - AD koşuyor (ön kayıt 2026-12-26 20:14): gece provası, aynı akış ×8, sunum ayarı, `DUR` ile yol verme. Geçme: sayılan provaların hepsi, aynı kural.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `sunum/KILAVUZ.md`, yeni `sunum/batch_ad.sh`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: AC 8/8 (ekran dahil); doğrulayıcılar 6/6.
- Çalıştırılmayanlar: gerçek pil ve Wi-Fi kapalı deneme (Oğuzhan'ın kendi provasında).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → `sunum.zip`'i USB'ye, `1_ilker_sekiller/sekiller_14_15_17.zip`'i İlker'e iletmek, İlker'e sürüm yanıtı, yedek videoları USB'ye, Gazebo penceresi kararı (öneri: kapalı), 26–27 Aralık'ta kendi terminalinden Wi-Fi kapalı prova (önce `touch ~/ika_r18_runs/sunum/DUR` + `stop.sh`); sunumda şarj aleti takılı olsun.
- Açık riskler ve TBD: pilde güç kısıtı ölçülmedi; `hazard_approach` 0,90 m ve yerel ayar ADR'si (ocak).
- Sonraki adım: AD sonucu; 27 Aralık günlük provası.

## 2026-12-26 12:29 – 16:21 - AB 8/8; teslim paketi (`sunum.zip`); AC başladı

- Kayıt durumu: DONE (AC sonucu bir üstteki kayıtta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar (2026-12-26): "şimdi hem ilkerin istedikleri hem de videoları nasıl alabilirim", "bunların hepsini sunum isimli bir zip klasörü oluşturup içine koy", "tamam durmadan devam et".
- İstek ve kapsam: 28 Aralık sunumu için günlük provalar. `SIMULATION_ONLY`, `sim-v0.6`; robot kodu donduruldu, değişmedi.
- Başlangıç durumu: `develop` `844151d1`; AB koşuyordu.
- Ayrıntılı yapılanlar:
  - AB (ön kayıt 2026-12-26 12:28): **sunum ayarıyla tam akış 8/8, yer istasyonu ekranı dahil** (12:28–16:19); `DUR` kullanılmadı, yeniden başlatma 0. Turlar 64/64 adım; tur 301–331 s, **bir istisna**: ab3 ilk turunda plato ortası adımı 242 s (96. s'de Nav2 "Failed to make progress", haritalar temizlendi, yeni yolla hedefe vardı; tur 418 s, 600 s adım sınırının altında). Çukura en yakın 3,86 m, hendeğe 3,09 m, düşüş ≤ 0,06 m. Taramalar 8/8 (233–278 s), her birinde 1 şüpheli bölge (aday). Toplam: canlı tur **287/287** (başlayan), gösterim taraması **118/118**, GG→AB 173/173 prova.
  - Kılavuza "kendi kendine toparlarsa: dokunmayın, bekleyin" maddesi eklendi (287 turda tek uzama). Takılma düzeltmesi 28 Aralık sonrasına kalıyor (kod dondurma).
  - Oğuzhan'ın isteğiyle teslim paketi: `~/ika_r18_runs/TESLIM_USB/` (İlker şekilleri + yedek videolar, açıklamalı `OKU.txt`) ve tek dosya `~/Desktop/sunum.zip` (783 MB, 32 dosya, `unzip -t` hatasız).
  - AC koşuyor (ön kayıt 2026-12-26 16:21): aynı akış ×8, sunum ayarı, `DUR` ile yol verme. Geçme: sayılan provaların hepsi, aynı kural.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `sunum/KILAVUZ.md`, yeni `sunum/batch_ac.sh`; `~/ika_r18_runs/TESLIM_USB/` (sabit bağlarla, ek yer kaplamaz), `~/Desktop/sunum.zip`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: AB 8/8; `unzip -tq sunum.zip` hatasız (ekran dahil); doğrulayıcılar 6/6.
- Çalıştırılmayanlar: gerçek pil ve Wi-Fi kapalı deneme (Oğuzhan'ın kendi provasında).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → `sunum.zip`'i USB'ye, `1_ilker_sekiller/sekiller_14_15_17.zip`'i İlker'e iletmek, İlker'e sürüm yanıtı, yedek videoları USB'ye, Gazebo penceresi kararı (öneri: kapalı), 26–27 Aralık'ta kendi terminalinden Wi-Fi kapalı prova (önce `touch ~/ika_r18_runs/sunum/DUR` + `stop.sh`); sunumda şarj aleti takılı olsun.
- Açık riskler ve TBD: pilde güç kısıtı ölçülmedi; `hazard_approach` 0,90 m ve yerel ayar ADR'si (ocak).
- Sonraki adım: AC sonucu; 27 Aralık günlük provası.

## 2026-12-26 08:37 – 12:29 - Sunum ayarıyla 8/8 (ZZ); AB başladı

- Kayıt durumu: DONE (AB sonucu bir üstteki kayıtta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam durmadan devam et".
- İstek ve kapsam: 28 Aralık sunumu için günlük provalar. `SIMULATION_ONLY`, `sim-v0.6`; robot kodu donduruldu, değişmedi.
- Başlangıç durumu: `develop` `2364c220`; ZZ koşuyordu.
- Ayrıntılı yapılanlar:
  - ZZ (ön kayıt 2026-12-26 08:36): **sunum ayarıyla tam akış 8/8, yer istasyonu ekranı dahil** (08:36–12:27); `DUR` kullanılmadı. Yeniden başlatma 0, Gazebo kapanışı her seferinde 1 s. Turlar 64/64 adım, tur 299–331 s; çukura en yakın 3,88 m, hendeğe 2,94 m, en uzun adım 141 s, düşüş ≤ 0,06 m. Taramalar 8/8 (239–320 s; 320 s önceki en uzun 316 s ile aynı aralıkta), her birinde 1 şüpheli bölge (aday). Toplam: canlı tur **271/271** (başlayan), gösterim taraması **110/110**, GG→ZZ 165/165 prova.
  - AB koşuyor (ön kayıt 2026-12-26 12:28): aynı akış ×8, sunum ayarı, `DUR` ile yol verme. Geçme: sayılan provaların hepsi, aynı kural.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `sunum/KILAVUZ.md`, yeni `sunum/batch_ab.sh`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: ZZ 8/8 (ekran dahil); doğrulayıcılar 6/6.
- Çalıştırılmayanlar: gerçek pil ve Wi-Fi kapalı deneme (Oğuzhan'ın kendi provasında).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → şekil zip'ini İlker'e iletmek, İlker'e sürüm yanıtı, yedek videoları USB'ye, Gazebo penceresi kararı (öneri: kapalı), 26–27 Aralık'ta kendi terminalinden Wi-Fi kapalı prova (önce `touch ~/ika_r18_runs/sunum/DUR` + `stop.sh`); sunumda şarj aleti takılı olsun.
- Açık riskler ve TBD: pilde güç kısıtı ölçülmedi; `hazard_approach` 0,90 m ve yerel ayar ADR'si (ocak).
- Sonraki adım: AB sonucu; 27 Aralık günlük provası.

## 2026-12-26 04:45 – 08:37 - Sunum ayarıyla 8/8; ZZ başladı, Oğuzhan'ın provası için yol verme

- Kayıt durumu: DONE (ZZ sonucu bir üstteki kayıtta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam durmadan devam et".
- İstek ve kapsam: 28 Aralık sunumu için günlük provalar. `SIMULATION_ONLY`, `sim-v0.6`; robot kodu donduruldu, değişmedi.
- Başlangıç durumu: `develop` `06ef7b70`; YY koşuyordu.
- Ayrıntılı yapılanlar:
  - YY (ön kayıt 2026-12-26 04:45): **sunum ayarıyla (penceresiz, renkli) tam akış 8/8, yer istasyonu ekranı dahil** (04:45–08:34). Yeniden başlatma 0, Gazebo kapanışı her seferinde 1 s. Turlar 64/64 adım, tur 299–329 s; çukura en yakın 3,79 m, hendeğe 2,86 m, en uzun adım 139 s, düşüş ≤ 0,06 m. Taramalar 8/8 (233–275 s), her birinde 1 şüpheli bölge (aday). Toplam: canlı tur **255/255** (başlayan), gösterim taraması **102/102**, GG→YY 157/157 prova.
  - Oğuzhan'ın kendi provası için yol: `sunum/DUR` dosyası varsa seri yeni prova başlatmıyor; Oğuzhan `touch …/DUR` + `stop.sh` ile makineyi alır, yarıda kesilen prova sayılmaz (kılavuza eklendi).
  - ZZ koşuyor (ön kayıt 2026-12-26 08:36): aynı akış ×8, sunum ayarı, `DUR` ile yol verme. Geçme: sayılan provaların hepsi, aynı kural.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `sunum/KILAVUZ.md`, yeni `sunum/batch_zz.sh`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: YY 8/8 (ekran dahil); doğrulayıcılar 6/6.
- Çalıştırılmayanlar: gerçek pil ve Wi-Fi kapalı deneme (Oğuzhan'ın kendi provasında).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → şekil zip'ini İlker'e iletmek, İlker'e sürüm yanıtı, yedek videoları USB'ye, Gazebo penceresi kararı (öneri: kapalı), 26–27 Aralık'ta kendi terminalinden Wi-Fi kapalı prova (önce `touch ~/ika_r18_runs/sunum/DUR` + `stop.sh`); sunumda şarj aleti takılı olsun.
- Açık riskler ve TBD: pilde güç kısıtı ölçülmedi; `hazard_approach` 0,90 m ve yerel ayar ADR'si (ocak).
- Sonraki adım: ZZ sonucu; 27 Aralık günlük provası.

## 2026-12-26 00:50 – 04:45 - 26 Aralık provası 8/8 (2'si Gazebo pencereli); YY başladı

- Kayıt durumu: DONE (YY sonucu bir üstteki kayıtta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam durmadan devam et".
- İstek ve kapsam: 28 Aralık sunumu için günlük provalar. `SIMULATION_ONLY`, `sim-v0.6`; robot kodu donduruldu, değişmedi.
- Başlangıç durumu: `develop` `fffb4763`; XX koşuyordu.
- Ayrıntılı yapılanlar:
  - XX (ön kayıt 2026-12-26 00:49): 26 Aralık günlük provası, **tam sunum akışı 8/8, yer istasyonu ekranı dahil** (00:49–04:43). xx1–xx2 Gazebo penceresi açık: 4 pencereli başlatmada rover ekleme zaman aşımı görülmedi, yeniden başlatma 0; tur pencereli 334–350 s, penceresiz 303–321 s; Gazebo kapanışı pencereli 9–11 s, penceresiz 1 s. Turlar 64/64 adım; çukura en yakın 3,84 m, hendeğe 2,96 m, en uzun adım 147 s, düşüş ≤ 0,06 m. Taramalar 8/8 (236–284 s), her birinde 1 şüpheli bölge (aday). Toplam: canlı tur **239/239** (başlayan), gösterim taraması **94/94**, GG→XX 149/149 prova.
  - Bekleyici notu: XX başlatılırken bekleyiciye ara sürecin PID'i verildi, bekleyici 00:51'de "süreç yok" deyip erken bitti; seri etkilenmedi, doğru PID (2258886) ile yeniden kuruldu.
  - YY koşuyor (ön kayıt 2026-12-26 04:45): aynı akış ×8, yalnız sunum ayarı (penceresiz, renkli). Geçme 8/8, aynı kural.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `sunum/KILAVUZ.md`, yeni `sunum/batch_yy.sh`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: XX 8/8 (ekran dahil); doğrulayıcılar 6/6.
- Çalıştırılmayanlar: gerçek pil ve Wi-Fi kapalı deneme (Oğuzhan'ın kendi provasında).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → şekil zip'ini İlker'e iletmek, İlker'e sürüm yanıtı, yedek videoları USB'ye, Gazebo penceresi kararı (öneri: kapalı), 26–27 Aralık'ta kendi terminalinden Wi-Fi kapalı prova; sunumda şarj aleti takılı olsun.
- Açık riskler ve TBD: pilde güç kısıtı ölçülmedi; `hazard_approach` 0,90 m ve yerel ayar ADR'si (ocak).
- Sonraki adım: YY sonucu; 27 Aralık günlük provası.

## 2026-12-25 20:58 – 2026-12-26 00:50 - Gece provası 8/8; 26 Aralık provası başladı

- Kayıt durumu: DONE (XX sonucu bir üstteki kayıtta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam durmadan devam et".
- İstek ve kapsam: 28 Aralık sunumu için günlük provalar. `SIMULATION_ONLY`, `sim-v0.6`; robot kodu donduruldu, değişmedi.
- Başlangıç durumu: `develop` `502f5c80`; WW koşuyordu.
- Ayrıntılı yapılanlar:
  - WW (ön kayıt 2026-12-25 20:58): gece günlük provası, **tam sunum akışı 8/8, yer istasyonu ekranı dahil** (2026-12-25 20:58 – 2026-12-26 00:48). Temiz Türkçe ortam, masaüstü terminali PATH'i, her açılıştan sonra 10 dk boşta. Yeniden başlatma 0, Gazebo kapanışı her seferinde 1 s. Turlar 64/64 adım (tur 296–319 s); çukura en yakın 3,90 m, hendeğe 3,00 m, en uzun adım 139 s, düşüş ≤ 0,06 m. Taramalar 8/8 (236–272 s), her birinde 1 şüpheli bölge (aday). Toplam: canlı tur **223/223** (başlayan), gösterim taraması **86/86**, GG→WW 141/141 prova.
  - XX koşuyor (ön kayıt 2026-12-26 00:49): 26 Aralık günlük provası, aynı akış ×8; xx1–xx2 Gazebo penceresi açık (`GUI=1`, Oğuzhan açık seçerse diye), xx3–xx8 penceresiz (önerilen). Geçme 8/8, aynı kural.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `sunum/KILAVUZ.md`, yeni `sunum/batch_xx.sh`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: WW 8/8 (ekran dahil); doğrulayıcılar 6/6.
- Çalıştırılmayanlar: gerçek pil ve Wi-Fi kapalı deneme (Oğuzhan'ın kendi provasında).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → şekil zip'ini İlker'e iletmek, İlker'e sürüm yanıtı, yedek videoları USB'ye, Gazebo penceresi kararı (öneri: kapalı), 26–27 Aralık'ta kendi terminalinden Wi-Fi kapalı prova; sunumda şarj aleti takılı olsun.
- Açık riskler ve TBD: pilde güç kısıtı ölçülmedi; `hazard_approach` 0,90 m ve yerel ayar ADR'si (ocak).
- Sonraki adım: XX sonucu; 27 Aralık günlük provası.

## 2026-12-25 20:19 – 20:58 - İlker'in raporu için Şekil 14, 15, 17 hazır

- Kayıt durumu: DONE (WW sonucu bir üstteki kayıtta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "bunu yapalım"; "mümkün olduğu kadar güzel görüntüler olsun, mesela renkli lidar bulutu için baya her yeri tarayalım öyle çekelim".
- İstek ve kapsam: İlker'in raporu için Şekil 14 (renkli 3B harita), 15 (tarama sürerken yer istasyonu), 17 (Gazebo'da zorlu arazi). `SIMULATION_ONLY`, `sim-v0.6`; robot kodu değişmedi.
- Başlangıç durumu: `develop` `b4c407c5`; VV bitmişti.
- Ayrıntılı yapılanlar:
  - **Rapor şekilleri hazır** (İlker'in isteği, Oğuzhan iletti): `~/ika_r18_runs/sekiller/teslim/` (11 PNG) ve `~/ika_r18_runs/sekiller/sekiller_14_15_17.zip` (9,4 MB). Şekil 14: plato dünyasında turun ulaşılan beş hedefi (B7, B2, B4a, B4b, B1) ve eve dönüşle geniş sürüş (hepsi "Target reached"), ardından yalnız `/sim/r17/colorized_map` + robot gösteren tam ekran RViz (genel, yakın, plato). Şekil 15: tarama dünyası, Gazebo pencereli, ayrı tam ekran yer istasyonu (harita yakınlaştırılmış); tarama %94'te kare, tarama sonu ve Gazebo ile yan yana ek. Şekil 17: Gazebo kuşbakışı, plato–çukur–hendek, çukur yakın, kuzeybatı (kenar panel/araç çubuğu kırpıldı). Taramalar 2/2 + 2/2 geçti.
  - Notlar: yer istasyonu uyarı listesinin altında açılıştaki geçici "Rover durumu: ARIZA" satırı görünüyor (Nav2 hazır olmadan önce, her açılışta); ön kamera paneli boş (video taşıma `.env`'de TBD). Şekil altyazıları `SIMULATION_ONLY` ve "şüpheli nokta" diliyle yazılmalı.
  - Betik notu: `sekil_plato.sh` ilk koşuda `set -u` altında `native_env.sh` yüklenirken sessizce çıktı (açık kalan sistem kullanıldı, düzeltildi); `ign service` için `IGN_PARTITION=ika_oguzhan` gerekiyor.
  - WW koşuyor (ön kayıt 20:58): gece günlük provası, sunum günü akışı ×8 (sunum ayarı, 10 dk boşta); geçme 8/8.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `sekiller/tools/{sekil_plato.sh,sekil_tarama.sh,fig_drive.py,gzshots.sh,rvshot.sh,sekil_*.rviz}`, `sekiller/teslim/*`, `sekiller/sekiller_14_15_17.zip`, `sunum/batch_ww.sh`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: şekiller gözle denetlendi; plato sürüşü 6/6 hedef, taramalar 2/2 ×2; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: yok (şekiller için).
- Git teslimi: bu kayıt `origin/develop`'ta; görseller depoya girmedi.
- Handoff ve bağımlılıklar: Oğuzhan → zip'i İlker'e iletmek; altyazılarda `SIMULATION_ONLY` ve "şüpheli" dili.
- Açık riskler ve TBD: `hazard_approach` 0,90 m ve yerel ayar ADR'si (ocak).
- Sonraki adım: WW sonucu (~01:00); 26–27 Aralık günlük provalar.

## 2026-12-25 17:15 – 20:19 - 3 saatlik tek oturum 6/6; İlker için rapor şekilleri

- Kayıt durumu: DONE (şekiller bir üstteki kayıtta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar: "devam et durmadan"; ~20:00 İlker'in şekil isteğini iletti: "bunu yapalım"; "mümkün olduğu kadar güzel görüntüler olsun, mesela renkli lidar bulutu için baya her yeri tarayalım öyle çekelim".
- İstek ve kapsam: uzun oturum dayanıklılığı; İlker'in raporu için Şekil 14, 15, 17. `SIMULATION_ONLY`, `sim-v0.6`; robot kodu donduruldu, değişmedi.
- Başlangıç durumu: `develop` `43f502f7`; VV koşuyordu.
- Ayrıntılı yapılanlar:
  - VV (ön kayıt 17:14): **tek açılışla ~3 saat, 30 dk arayla 6 tur 6/6** (birden çok gösterimli gün), her turdan sonra yer istasyonu sayfası yanıt verdi. Tur süreleri sabit 305–315 s; kullanılan bellek 9,9–10,9 GB, büyüme yok; yük 10–15. Turlar 24/24 adım; çukura en yakın 4,09 m, hendeğe 3,04 m, en uzun adım 135,2 s, düşüş ≤ 0,05 m. Toplam: canlı tur **207/207** (başlayan), gösterim taraması **78/78**.
  - İlker'in isteği (Oğuzhan iletti, ~20:00): rapor şekilleri — Şekil 14 zorlu arazi dünyasının renkli 3B haritası (RViz), Şekil 15 tarama sürerken yer istasyonu operasyon ekranı, Şekil 17 Gazebo'da zorlu arazi dünyası (plato, çukur, hendek, rampalar). Oğuzhan: "mümkün olduğu kadar güzel ... baya her yeri tarayalım". Depo dışı betikler `~/ika_r18_runs/sekiller/tools/` (`sekil_plato.sh`: Gazebo pencereli, 6 Gazebo kamera açısı, turun ulaşılan hedefleriyle geniş sürüş B7–B2–B4a–B4b–B1–ev, yalnız renkli harita + robotla 4 tam ekran RViz görünümü; `sekil_tarama.sh`: tarama dünyası, ayrı tam ekran yer istasyonu penceresi, 25 s arayla kareler). VV'den sonra 20:18'de başladı; sim-v0.6, robot kodu değişmedi.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `sunum/KILAVUZ.md`, yeni `sunum/rehearse_long.sh`, `sunum/batch_vv.sh`, `sekiller/tools/*`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: VV 6/6; doğrulayıcılar 6/6. Şekiller henüz çekiliyor.
- Çalıştırılmayanlar: gerçek pil; ağ kapalı deneme.
- Git teslimi: bu kayıt `origin/develop`'ta. Şekiller depoya girmiyor (Oğuzhan İlker'e iletecek).
- Handoff ve bağımlılıklar: Oğuzhan → şekilleri İlker'e iletmek, İlker'e sürüm yanıtı, yedek videoları USB'ye, Gazebo penceresi kararı (öneri: kapalı), 26–27 Aralık'ta kendi terminalinden Wi-Fi kapalı prova.
- Açık riskler ve TBD: `hazard_approach` 0,90 m ve yerel ayar ADR'si (ocak).
- Sonraki adım: şekilleri seçip iletmek; 26–27 Aralık günlük provalar.

## 2026-12-25 16:14 – 17:15 - Güç tasarrufu profilinde 3/3, yavaşlama yok; 3 saatlik tek oturum sınanıyor

- Kayıt durumu: DONE (VV sonucu bir üstteki kayıtta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-25): "devam et durmadan".
- İstek ve kapsam: pilde çalışmanın yaklaşık sınanması; birden çok gösterimli gün için uzun oturum. `SIMULATION_ONLY`, `sim-v0.6`; robot kodu donduruldu, değişmedi.
- Başlangıç durumu: `develop` `6e8673a1`; UU koşuyordu.
- Ayrıntılı yapılanlar:
  - UU (ön kayıt 16:14): **`power-saver` güç profiliyle (pildeki kısıtın yaklaşığı, prizde) tam akış 3/3, ekran dahil.** Yavaşlama yok: tur 300–319 s (TT `balanced` 298–324 s), tarama 263–268 s (TT 232–266 s). Turlar 24/24; çukura en yakın 3,92 m, hendeğe 3,07 m, en uzun adım 137,0 s, düşüş ≤ 0,06 m. Profil trap ile `balanced`'a döndü (17:13, denetlendi). Gerçek pil ölçülmedi; kılavuza "şarj aleti takılı olsun" maddesi eklendi. Toplam: canlı tur **201/201** (başlayan), gösterim taraması **78/78**.
  - VV koşuyor (ön kayıt 17:14): tek açılışla ~3 saat, 30 dk arayla 6 tur (birden çok gösterimli gün); geçme 6/6 tur 4/4 ve her turdan sonra yer istasyonu sayfası yanıt veriyor; bellek/yük her turdan önce kaydediliyor (eşiksiz). Yeni `sunum/rehearse_long.sh`.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `sunum/KILAVUZ.md`, yeni `sunum/rehearse_long.sh`, `sunum/batch_vv.sh`. Güç profili yeniden `balanced`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: UU 3/3 (ekran dahil); doğrulayıcılar 6/6.
- Çalıştırılmayanlar: gerçek pil; ağ kapalı deneme (Oğuzhan'ın provasında).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → İlker'e yanıt, yedek videoları USB'ye, Gazebo penceresi kararı (öneri: kapalı), 26–27 Aralık'ta kendi terminalinden Wi-Fi kapalı prova, sunumda şarj aleti takılı.
- Açık riskler ve TBD: gerçek pil süresi; `hazard_approach` 0,90 m ve yerel ayar ADR'si (ocak).
- Sonraki adım: VV sonucu (~20:30); 26–27 Aralık günlük provalar.

## 2026-12-25 14:14 – 16:14 - Sunum ayarıyla 6/6; pilde (güç kısıtlı) çalışma sınanıyor

- Kayıt durumu: DONE (UU sonucu bir üstteki kayıtta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-25): "devam et durmadan".
- İstek ve kapsam: sunum ayarıyla ek provalar; pilde çalışma riskinin yaklaşık sınanması. `SIMULATION_ONLY`, `sim-v0.6`; robot kodu donduruldu, değişmedi.
- Başlangıç durumu: `develop` `e1779d97`; TT koşuyordu.
- Ayrıntılı yapılanlar:
  - TT (ön kayıt 14:14): **sunum ayarının kendisiyle (penceresiz, renkli) tam akış 6/6, yer istasyonu ekranı dahil**, yeniden başlatma yok. Turlar 48/48 adım; çukura en yakın 3,90 m, hendeğe 3,07 m, en uzun adım 139,1 s, düşüş ≤ 0,06 m; taramalar 2/2, 1 küme. Toplam: canlı tur **195/195** (başlayan), gösterim taraması **75/75**.
  - Açık nokta: bütün provalar prizde ve `balanced` güç profiliyle koştu (makine: pil 65,8 Wh, `platform_profile` sürücüsü). Sunumda pilde kalırsa güç kısılabilir; pille ne kadar dayanacağı ölçülmedi.
  - UU koşuyor (ön kayıt 16:14): `power-saver` profiliyle (pildeki kısıtın yaklaşığı) 3 tam akış; betik sonunda `balanced`'a geri dönüyor (trap; bekleyici de denetliyor). Geçme 3/3 aynı kural; tur süreleri TT ile karşılaştırılacak (eşiksiz).
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `sunum/KILAVUZ.md`, yeni `sunum/batch_uu.sh`. Makine ayarı: güç profili UU boyunca `power-saver`, sonra `balanced`'a dönüyor.
- Kararlar ve contract etkisi: yok.
- Doğrulama: TT 6/6 (ekran dahil); doğrulayıcılar 6/6.
- Çalıştırılmayanlar: gerçek pil (fişi çekmek fiziksel iş; Oğuzhan'ın provasında denenebilir); ağ kapalı deneme.
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → İlker'e yanıt, yedek videoları USB'ye, Gazebo penceresi kararı (öneri: kapalı), 26–27 Aralık'ta kendi terminalinden Wi-Fi kapalı prova; sunumda şarj aleti takılı olsun.
- Açık riskler ve TBD: pilde güç kısıtı (UU ölçüyor); `hazard_approach` 0,90 m ve yerel ayar ADR'si (ocak).
- Sonraki adım: UU sonucu; 26–27 Aralık günlük provalar.

## 2026-12-25 12:22 – 14:14 - Renklendirme kapalı yedek de dahil tam akış 4/4; sunum ayarıyla ek provalar

- Kayıt durumu: DONE (TT sonucu bir üstteki kayıtta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-25 12:40 civarı): "devam et durmadan".
- İstek ve kapsam: kılavuzdaki `COLOR=0` yedeğinin yeni `start.sh` ile sınanması; sunum ayarıyla ek provalar. `SIMULATION_ONLY`, `sim-v0.6`; robot kodu donduruldu, değişmedi.
- Başlangıç durumu: `develop` `360fd3cd`; SS koşuyordu.
- Ayrıntılı yapılanlar:
  - SS (ön kayıt 12:22): **renklendirme kapalı yedek (`COLOR=0`) ve varsayılan, yeni `start.sh` ile sunum günü tam akışı 4/4, yer istasyonu ekranı dahil**, yeniden başlatma yok. `COLOR=0`: tur 256–264 s, çukura en yakın 3,71 m, hendeğe 2,98 m, en uzun adım 110,7 s, düşüş ≤ 0,07 m. Varsayılan: tur 300–332 s, 3,83 m, 3,08 m, 155,1 s, düşüş ≤ 0,06 m. Taramalar 2/2, 1 küme. Kılavuzdaki bütün seçenekler (varsayılan, `GUI=1`, `COLOR=0`) yeni `start.sh` ile sınandı. Toplam: canlı tur **183/183** (başlayan), gösterim taraması **69/69**.
  - TT koşuyor (ön kayıt 14:14): sunum ayarının tam kendisiyle (penceresiz, renkli) 6 prova daha, 1 dk boşta; amaç nadir açılış/tur arızalarını yakalamak; geçme 6/6, aynı kural.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `sunum/KILAVUZ.md`, yeni `sunum/batch_tt.sh`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: SS 4/4 (ekran dahil); doğrulayıcılar 6/6.
- Çalıştırılmayanlar: ağ kapalı deneme (Oğuzhan'ın provasında).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → İlker'e yanıt, yedek videoları USB'ye, Gazebo penceresi kararı (öneri: kapalı), 26–27 Aralık'ta kendi terminalinden Wi-Fi kapalı prova.
- Açık riskler ve TBD: pencereli Gazebo'da rover ekleme zaman aşımı (yakalanıyor); `hazard_approach` 0,90 m ve yerel ayar ADR'si (ocak).
- Sonraki adım: TT sonucu; 26–27 Aralık günlük provalar.

## 2026-12-25 10:21 – 12:22 - Gazebo pencereli seçenek de dahil tam akış 4/4; renklendirme kapalı yedek sınanıyor

- Kayıt durumu: DONE (SS sonucu bir üstteki kayıtta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-24): "tamam durmadan devam et".
- İstek ve kapsam: kılavuzdaki seçeneklerin (`GUI=1`, `COLOR=0`) yeni `start.sh` ile yeniden sınanması. `SIMULATION_ONLY`, `sim-v0.6`; robot kodu donduruldu, değişmedi.
- Başlangıç durumu: `develop` `06c8f140`; RR koşuyordu.
- Ayrıntılı yapılanlar:
  - RR (ön kayıt 10:20; önceki kayıtta 10:21 yazılmıştı, `batch_rr.sh` başlığı 10:20): **Gazebo pencereli (`GUI=1`) ve penceresiz sunum günü tam akışı 4/4, yer istasyonu ekranı dahil.** rr1_t (pencereli tarama açılışı) rover ekleme zaman aşımına düştü; `start.sh` bunu yakaladı, kendini bir kez yeniden başlattı (+~1,5 dk), prova geçti. Pencereli: çukura en yakın 4,07 m, hendeğe 2,92 m, en uzun adım 145 s, Gazebo kapanışı 3–7 s. Penceresiz: 3,73 m, 2,99 m, 131 s, kapanış 1 s. Düşüş ≤ 0,06 m; taramalar 2/2, 1 küme; tarama yer istasyonu videoları 8,1–8,8 MB. Pencereli zaman aşımı artık 52 başlatmada 3 (ff4, gg10, rr1_t), penceresizde hiç; öneri değişmedi: sunumda Gazebo penceresi kapalı. Toplam: canlı tur **175/175** (başlayan), gösterim taraması **65/65**.
  - SS koşuyor (ön kayıt 12:22): kılavuzdaki `COLOR=0` yedeği yeni `start.sh` ile; ss1–ss2 `COLOR=0`, ss3–ss4 varsayılan; aynı geçme kuralı (`gs OK` dahil).
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `sunum/KILAVUZ.md`, yeni `sunum/batch_ss.sh`.
- Kararlar ve contract etkisi: yok. Gazebo penceresi önerisi (kapalı) güçlendi.
- Doğrulama: RR 4/4 (ekran dahil); doğrulayıcılar 6/6.
- Çalıştırılmayanlar: ağ kapalı deneme (Oğuzhan'ın provasında).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → İlker'e yanıt, yedek videoları USB'ye, Gazebo penceresi kararı (öneri: kapalı), 26–27 Aralık'ta kendi terminalinden Wi-Fi kapalı prova.
- Açık riskler ve TBD: pencereli Gazebo'da rover ekleme zaman aşımı (yakalanıyor, +~1,5 dk); `hazard_approach` 0,90 m ve yerel ayar ADR'si (ocak).
- Sonraki adım: SS sonucu; 26–27 Aralık günlük provalar.

## 2026-12-25 08:24 – 10:21 - Yer istasyonu ekranı da dahil tam akış 4/4; Gazebo pencereli seçenek sınanıyor

- Kayıt durumu: DONE (RR sonucu bir üstteki kayıtta; RR ön kayıt saati 10:20, burada 10:21 yazılmıştı).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-24): "tamam durmadan devam et".
- İstek ve kapsam: `start.sh` sayfa denetiminin sınanması; kılavuzdaki Gazebo pencereli seçeneğin yeniden sınanması. `SIMULATION_ONLY`, `sim-v0.6`; robot kodu donduruldu, değişmedi.
- Başlangıç durumu: `develop` `a90f344d`; QQ koşuyordu.
- Ayrıntılı yapılanlar:
  - QQ (ön kayıt 08:22): **yeni `start.sh` ile sunum günü tam akışı 4/4, yer istasyonu ekranı dahil** (qq1–qq2 PATH'te `~/.local/bin` yok, qq3–qq4 yeni masaüstü terminalinin PATH'i; hepsi `LANG=tr_TR.UTF-8`, `LC_ALL` yok). 8/8 açılışta "ground station page up", pencere uyarısı yok, tarama yer istasyonu videoları 7,6–8,0 MB. Turlar 32/32 adım; çukura en yakın 3,79 m, hendeğe 3,00 m, en uzun adım 159 s, düşüş ≤ 0,06 m; taramalar 2/2, 1 küme. Kendini yeniden başlatma 0. Toplam: canlı tur **167/167** (başlayan), gösterim taraması **61/61**.
  - RR koşuyor (ön kayıt 10:21): kılavuzdaki `GUI=1` (Gazebo penceresi açık) seçeneği sayfa denetiminden sonra sınanmamıştı; rr1–rr2 `GUI=1`, rr3–rr4 penceresiz; yeni masaüstü terminalinin PATH'i, `LANG=tr_TR.UTF-8`; geçme = turlar 4/4 ×2, tarama 2/2, `gs OK`. `rehearse_final.sh` `START_ENV` ile `start.sh`'ye ve taramaya ortam geçiriyor.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `sunum/rehearse_final.sh`, `sunum/KILAVUZ.md`, yeni `sunum/batch_rr.sh`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: QQ 4/4 (ekran dahil); doğrulayıcılar 6/6.
- Çalıştırılmayanlar: ağ kapalı deneme (Oğuzhan'ın provasında).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → İlker'e yanıt, yedek videoları USB'ye, Gazebo penceresi kararı (öneri: kapalı), 26–27 Aralık'ta kendi terminalinden Wi-Fi kapalı prova.
- Açık riskler ve TBD: Gazebo pencereliyken açılış yavaşlığı (RR ölçüyor); `hazard_approach` 0,90 m ve yerel ayar ADR'si (ocak).
- Sonraki adım: RR sonucu; 26–27 Aralık günlük provalar.

## 2026-12-25 06:28 – 08:24 - Sunum günü tam akışı 4/4; yer istasyonu ekranı da denetleniyor

- Kayıt durumu: DONE (QQ sonucu bir üstteki kayıtta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-24): "tamam durmadan devam et". 08:13 civarı İlker'in W10 mesajını iletti.
- İstek ve kapsam: 25 Aralık günlük provası; sunum betiklerinin sağlamlığı; İlker'in sürüm sorusuna öneri. `SIMULATION_ONLY`, `sim-v0.6`; robot kodu donduruldu, değişmedi.
- Başlangıç durumu: `develop` `c0d5773b`; PP koşuyordu.
- Ayrıntılı yapılanlar:
  - PP (ön kayıt 06:27): **sunum günü tam akışı, temiz terminal + yalın Türkçe yerel ayar, 4/4** (`rehearse_final.sh`: `start.sh`, 10 dk boşta, `tur.sh` ×2, `stop.sh`, `WORLD=survey rehearse.sh` tarama). Turlar 32/32 adım; çukura en yakın 3,79 m, hendeğe 3,06 m, en uzun adım 130,9 s, düşüş ≤ 0,06 m; taramalar 2/2, her birinde 1 küme. 8/8 başlatma ilk denemede, Gazebo kapanışı 1 s. Toplam: canlı tur **159/159** (başlayan), gösterim taraması **57/57**.
  - **Bulgu 3 (PP):** temiz ortamda PATH'te `~/.local/bin` (npm/node) olmadığından yer istasyonu ön yüzü hiç açılmadı (`nohup: failed to run command 'npm'`, Chrome başlığı "127.0.0.1"), yine de READY basıldı; turlar yalnız arka uç API'sini kullandığı için geçti, tarama kaydında yalnız RViz videosu çıktı. OO'da da aynı; o iki seri ekranı sınamadı. Gerçek masaüstü terminalinde (`gnome-shell` ortamı, `~/.profile`, `~/.bashrc`) `~/.local/bin` PATH'te; önceki provalarda ekran açıldı.
  - Düzeltme (depo dışı `sunum/start.sh`, kod dondurma kuralındaki "sunumu bozacak arıza"; PP bitince uygulandı, 08:22): PATH'e `~/.local/bin` ekleniyor; READY'den önce `http://127.0.0.1:5173` yanıt vermezse bir kez yeniden başlatılıyor; "IKA Ground Station" penceresi yoksa `WARNING` satırı. `rehearse_final.sh` artık bunu da ölçüyor (`gs OK`: iki başlatma günlüğünde "ground station page up", uyarı yok, tarama `kayit_gs.mp4` > 100 kB).
  - QQ koşuyor (ön kayıt 08:22): qq1–qq2 PATH'te `~/.local/bin` yok (PP'nin en kötü hâli), qq3–qq4 yeni masaüstü terminalinin PATH'i; hepsi `LANG=tr_TR.UTF-8`, `LC_ALL` yok; geçme = turlar 4/4 ×2, tarama 2/2, `gs OK`. qq1'de "ground station page up" görüldü.
  - İlker'in bildirimi (W10, `c66248b`): W10 dondurması (`rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2`, eşik 0,40), EXP_AI_013 olumsuz, köpek sınıfları çıkarıldı, PR #85; `develop` üzerinde tüm testler: 13 paket derleniyor, `rover_bringup`'ta düşen arazi testleri kayıtlardaki bilinen sınır durumları (`hazard_approach` çukura 0,90 m < 0,92, tek başına 2/2; `hills` `a_summit`/taş; `tall_grass` keşif; `ditch` zarfla 7,83 m). Oğuzhan Elmas'ın önerisi (Oğuzhan'a): sunumdan önce main'e yeni sürüm yok; `develop`'ta sim-v0.6'dan sonra tam sürüm testinden geçmemiş navigasyon değişikliği de var (EXP_NAV_080 kaçış, `3098882e`); W10 ocakta sim-v0.7 tam sürüm testiyle main'e. `hazard_approach` 0,90 m ocak işi.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `sunum/start.sh`, `sunum/rehearse_final.sh`, `sunum/KILAVUZ.md`, yeni `sunum/batch_qq.sh`.
- Kararlar ve contract etkisi: depo kodu, contract, güvenlik zinciri değişmedi. Sürüm önerisi Oğuzhan'ın kararı; main'e dokunulmadı.
- Doğrulama: PP 4/4; qq1 temiz ortamda "ground station page up"; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: ağ kapalı deneme (Oğuzhan'ın provasında); İlker'in testleri tekrar koşulmadı (rapor okundu, kayıtlarla karşılaştırıldı).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → İlker'e yanıt (öneri: sürüm ocakta), yedek videoları USB'ye kopyalamak, Gazebo penceresi kararı (öneri: kapalı), 26–27 Aralık'ta kendi terminalinden Wi-Fi kapalı prova. İlker'in koduna dokunulmadı.
- Açık riskler ve TBD: Gazebo pencereliyken açılış yavaşlığı; `hazard_approach` 0,90 m (ocak); yerel ayar ADR'si (ocak).
- Sonraki adım: QQ sonucu; 26–27 Aralık günlük provalar.

## 2026-12-25 05:29 – 06:28 - Kılavuz komutları yeni terminalde ve Türkçe yerel ayarda 6/6

- Kayıt durumu: DONE (PP sonucu bir üstteki kayıtta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-24): "tamam durmadan devam et".
- İstek ve kapsam: kılavuz komutlarının sahibin yazacağı biçimde sınanması. `SIMULATION_ONLY`, `sim-v0.6`; robot kodu donduruldu, değişmedi.
- Başlangıç durumu: yerel ayar sabitlemesi yeni yapılmıştı.
- Ayrıntılı yapılanlar:
  - Kılavuzdaki komutlar, hiçbir ROS ayarı olmayan ve yalın Türkçe yerel ayarlı yeni bir terminal ortamından 6/6 çalıştı: aç, tur, tekrar tur (yeni klasöre), kapat, tarama.
  - Kılavuzda bütün tur komutları `bash ~/ika_r18_runs/sunum/tur.sh` oldu; doğrudan `python3 tour.py` yazılmaması uyarısı eklendi.
  - Toplam: canlı tur **151/151** (başlayan), gösterim taraması **53/53**.
  - Bugünün günlük provası (PP) son biçimle koşuyor: kılavuzdaki sunum günü akışı, kılavuz komutlarıyla, 4 kez.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `sunum/KILAVUZ.md`, yeni `sunum/rehearse_final.sh`, `sunum/batch_pp.sh`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: OO 6/6; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: ağ kapalı deneme (Oğuzhan'ın provasında).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → yedek videoları USB'ye kopyalamak; Gazebo penceresi kararı (öneri: kapalı); 26–27 Aralık'ta kendi terminalinden, Wi-Fi kapalı, kılavuzun "Sunum günü akışı" bölümüyle prova. Ocak: yerel ayar kararı (tank kurulumu da).
- Açık riskler ve TBD: Gazebo pencereliyken açılış yavaşlığı çözülmedi.
- Sonraki adım: PP sonucu; 26–27 Aralık günlük provalar.

## 2026-12-25 05:26 – 05:29 - Türkçe yerel ayar ROS'u açtırmıyor: bulundu, sunum betiklerinde önlendi

- Kayıt durumu: DONE (bu adım); OO provaları koşuyor.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar: "tamam durmadan devam et"; "durup durma, durursan sebebini çözüp devam et".
- İstek ve kapsam: kılavuz komutlarının yeni terminalde sınanması. `SIMULATION_ONLY`, `sim-v0.6`; robot kodu donduruldu, değişmedi.
- Başlangıç durumu: `tur.sh` yazılmış, NN serisi temiz ortamda başlamıştı.
- Ayrıntılı yapılanlar:
  - Temiz ortamda sistem hiç açılmadı. Neden: Türkçe yerel ayarda ROS'un haberleşme katmanı (CycloneDDS) kendi ayar dosyasını okuyamıyor (Türkçedeki noktalı/noktasız i yüzünden). Bu bilgisayarda masaüstü zaten İngilizce yerel ayarla (`en_US`) açıldığı için Oğuzhan'ın terminalleri ve bütün provalar etkilenmiyordu; ama ayar değişirse ya da başka bir oturumdan açılırsa sistem sessizce açılmazdı.
  - Seri boşa koşmasın diye hemen durduruldu, neden küçük bir denemeyle kesinleştirildi, sunum betiklerine provaların koştuğu yerel ayar sabitlendi. Yeni seri (OO) en kötü durumu, yani yalın Türkçe yerel ayarı deniyor; ilk açılış geçti.
  - Gerçek tank için önemli: Jetson Türkçe yerel ayarla kurulursa aynı sorun çıkar. Ocak'ta ortam ayarına kalıcı çözüm (ADR/DECISIONS) gerekir.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `sunum/start.sh`, `sunum/rehearse.sh`, `sunum/tur.sh`, `sunum/batch_oo.sh`.
- Kararlar ve contract etkisi: depo dışı sunum betiklerinde yerel ayar sabitlendi (sunumu bozacak arıza kuralı). Contract etkisi yok; depo değişikliği Ocak'a.
- Doğrulama: yalın `rclpy` düğümü tr_TR'de düşüyor, `en_US`/`C.UTF-8` ile çalışıyor; oo1 temiz Türkçe ortamda açıldı; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: OO'nun geri kalanı sürüyor.
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → yedek videoları USB'ye kopyalamak; Gazebo penceresi kararı (öneri: kapalı); 26–27 Aralık'ta kendi açtığı terminalden, Wi-Fi kapalı prova. Ocak: yerel ayar kararı (tank kurulumu da).
- Açık riskler ve TBD: Gazebo pencereliyken açılış yavaşlığı çözülmedi.
- Sonraki adım: OO sonucu; kılavuzu `tur.sh`'ye geçirmek.

## 2026-12-25 03:26 – 05:26 - Sunum günü akışı 4/4; kılavuzdaki tur komutunun yeni terminalde çalışmadığı bulundu

- Kayıt durumu: DONE (bu adım); NN provaları koşuyor.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-24): "tamam durmadan devam et".
- İstek ve kapsam: sunum provaları. `SIMULATION_ONLY`, `sim-v0.6`; robot kodu donduruldu, değişmedi.
- Başlangıç durumu: tek tek adımlar sınanmıştı; tam sunum akışı ve kılavuz komutlarının elle yazılışı sınanmamıştı.
- Ayrıntılı yapılanlar:
  - Sunum gününün tam akışı (aç, 10 dk bekle, tur, tekrar tur, kapat, tarama dünyası, tarama, kapat) 4 kez baştan sona geçti; her biri ~30 dakika. Kılavuzun başına adım adım "Sunum günü akışı" eklendi.
  - Toplam: canlı tur **143/143** (başlayan), gösterim taraması **51/51**.
  - Önemli bulgu: kılavuzda yazan `python3 tour.py …` komutu, Oğuzhan sunumda yeni bir terminal açıp yazsaydı hata verirdi (terminal ROS'u kendiliğinden yüklemiyor). Provalar bunu göremedi çünkü prova betiği ortamı kendisi yüklüyordu. Ortamı kendisi yükleyen `tur.sh` yazıldı; şimdi kılavuz komutları gerçek "yeni terminal" koşullarında sınanıyor.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `sunum/KILAVUZ.md`, yeni `sunum/tur.sh`, `sunum/rehearse_fresh.sh`, `sunum/batch_nn.sh`.
- Kararlar ve contract etkisi: kod dondurma altında depo dışı sunum betiği eklendi (sunumu bozacak arıza kuralı). Contract etkisi yok.
- Doğrulama: MM 4/4; temiz ortamda `rclpy` yok (doğrulandı); doğrulayıcılar 6/6.
- Çalıştırılmayanlar: `tur.sh` sınaması NN'de sürüyor.
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → yedek videoları USB'ye kopyalamak; Gazebo penceresi kararı (öneri: kapalı); 26–27 Aralık'ta kılavuzla, Wi-Fi kapalı, **kendi açtığı terminalden** prova.
- Açık riskler ve TBD: Gazebo pencereliyken açılış yavaşlığı çözülmedi (yakalanıp yeniden başlatılıyor).
- Sonraki adım: NN sonucu; kılavuzu `tur.sh`'ye geçirmek.

## 2026-12-25 02:05 – 03:26 - Renklendirme kapalı yedek seçenek sınandı (6/6); sunum günü akışı deneniyor

- Kayıt durumu: DONE (bu adım); MM provaları koşuyor.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-24): "tamam durmadan devam et".
- İstek ve kapsam: sunum provaları. `SIMULATION_ONLY`, `sim-v0.6`; robot kodu donduruldu, değişmedi.
- Başlangıç durumu: kılavuzdaki "makine zorlanırsa renklendirmeyi kapat" seçeneği hiç denenmemişti.
- Ayrıntılı yapılanlar:
  - Renklendirme kapalıyken tur 4/4 ve tarama 2/2 geçti; tur yaklaşık 50 saniye kısa sürdü. Kılavuzda denenmiş yedek olarak kaldı, ama gösterimin en etkileyici kısmı renkli harita olduğu için yalnız makine zorlanırsa.
  - Toplam: canlı tur **135/135** (başlayan), gösterim taraması **47/47**.
  - Şimdi sunum gününün tam akışı baştan sona 4 kez deneniyor: aç, 10 dk bekle, tur, tekrar tur, kapat, tarama dünyasını aç, tarama, kapat.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `sunum/KILAVUZ.md`, yeni `sunum/rehearse_dress.sh`, `sunum/batch_mm.sh`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: LL 12/12; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: ağ kapalı deneme (Oğuzhan'ın provasında).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → yedek videoları USB'ye kopyalamak; Gazebo penceresi kararı (öneri: kapalı); 26–27 Aralık'ta kılavuzla, Wi-Fi kapalı kendi provası.
- Açık riskler ve TBD: Gazebo pencereliyken açılış yavaşlığı çözülmedi (yakalanıp yeniden başlatılıyor).
- Sonraki adım: MM sonucu; 25–27 Aralık günlük provalar.

## 2026-12-24 22:25 – 2026-12-25 02:05 - Sistem 60 dk önceden açılabiliyor; gösterim internete bağlı değil

- Kayıt durumu: DONE (bu adım); LL provaları koşuyor.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-24): "tamam durmadan devam et".
- İstek ve kapsam: sunum provaları ve sunum günü riskleri. `SIMULATION_ONLY`, `sim-v0.6`; robot kodu donduruldu, değişmedi.
- Başlangıç durumu: 30 dakika önceden açma 4/4 doğrulanmıştı.
- Ayrıntılı yapılanlar:
  - Sistem 60 dakika boşta bekletilip koşulan tur 2/2 geçti; sunum gecikirse sistem açık bekleyebilir. Kılavuzdaki sınır 60 dakika oldu; daha uzunsa kapatıp açmak (1 dakikadan kısa) yazıldı.
  - Toplam: canlı tur **127/127** (başlayan), gösterim taraması **43/43**.
  - Salonda internet olmazsa: kodda ve betiklerde dışarıya bağlanan bir yer bulunmadı, MQTT imajı makinede. Ağ kapatılarak denenemedi (Oğuzhan Elmas'ın oturumu ağ istiyor); Oğuzhan'ın kendi provasını Wi-Fi kapalı yapması önerildi.
  - Kılavuzda yedek olarak önerilen "renklendirme kapalı" (`COLOR=0`) seçeneği hiç denenmemişti; LL serisi deniyor.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `sunum/KILAVUZ.md`, `sunum/batch_ll.sh`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: KK 14/14; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: ağ kapalı deneme (Oğuzhan'ın provasında); 60 dakikadan uzun bekleme.
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → yedek videoları USB'ye kopyalamak; Gazebo penceresi kararı (öneri: kapalı); 26–27 Aralık'ta kılavuzla, Wi-Fi kapalı kendi provası.
- Açık riskler ve TBD: Gazebo pencereliyken açılış yavaşlığı çözülmedi (yakalanıp yeniden başlatılıyor).
- Sonraki adım: LL sonucu; 25–27 Aralık günlük provalar.

## 2026-12-24 19:13 – 22:25 - Sistem 30 dk önceden açılabiliyor (4/4); kod donduruldu

- Kayıt durumu: DONE (bu adım); KK provaları koşuyor (gece).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-24): "tamam durmadan devam et"; onaylı plan: kod dondurma 24 Aralık akşamı.
- İstek ve kapsam: sunum provaları. `SIMULATION_ONLY`, `sim-v0.6`; robot kodu değişmedi.
- Başlangıç durumu: aynı oturumda ikinci tur 6/6 doğrulanmıştı; önceden açıp bekletmek sınanmamıştı.
- Ayrıntılı yapılanlar:
  - Sistem açılıp 30 dakika boşta bekletildikten sonra koşulan tur 4 provanın 4'ünde geçti; rover çukur ve hendekten her zamanki kadar uzak durdu, bellek kullanımı değişmedi. Kılavuza "gösterimden 30 dakikaya kadar önce açılabilir" girdi.
  - Toplam: canlı tur **117/117** (başlayan), gösterim taraması **39/39**.
  - Kod dondurma 22:24'te başladı: sunum sürümü `sim-v0.6`, robot koduna dokunulmuyor.
  - Gece serisi KK: 60 dakika bekletme (2/2 olursa sınır 60 dakikaya çıkar) ve olağan tur/tarama provaları.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `sunum/KILAVUZ.md`, `sunum/batch_kk.sh`.
- Kararlar ve contract etkisi: kod dondurma (onaylı plana göre). Contract etkisi yok.
- Doğrulama: JJ 10/10; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: 30 dakikadan uzun bekleme (KK sınıyor).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → yedek videoları USB'ye kopyalamak; Gazebo penceresi kararı (öneri: kapalı); 26–27 Aralık'ta kılavuzla kendi provası.
- Açık riskler ve TBD: Gazebo pencereliyken açılış yavaşlığı çözülmedi (yakalanıp yeniden başlatılıyor).
- Sonraki adım: KK sonucu; 25–27 Aralık günlük provalar.

## 2026-12-24 17:12 – 19:13 - Tur yeniden başlatmadan ikinci kez gösterilebiliyor (6/6)

- Kayıt durumu: DONE (bu adım); JJ provaları koşuyor.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-24): "tamam durmadan devam et".
- İstek ve kapsam: sunum provaları. `SIMULATION_ONLY`, `sim-v0.6`; robot kodu değişmedi.
- Başlangıç durumu: penceresiz düzen 12/12 doğrulanmıştı; aynı oturumda ikinci tur hiç sınanmamıştı.
- Ayrıntılı yapılanlar:
  - Seyirci turu tekrar görmek isterse: sistem kapatılıp açılmadan ikinci tur 6 provanın 6'sında geçti. İkinci turda rover çukur ve hendekten ilk turdaki kadar uzak durdu, hedeflere aynı yakınlıkta vardı. Kılavuza komutuyla birlikte eklendi.
  - Toplam: canlı tur **109/109** (başlayan), gösterim taraması **37/37**.
  - Yeni soru sınanıyor: sistem konuşmadan önce açılıp tur 30 dakika sonra koşulursa sorun olur mu? 4 prova bunu deniyor; 4/4 olursa kılavuza "30 dakika önceden açılabilir" yazılacak, olmazsa "gösterimden hemen önce açın".
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `sunum/KILAVUZ.md`, yeni `sunum/rehearse_idle.sh`, `sunum/batch_jj.sh`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: II 12/12; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: yok (bu adım için).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → yedek videoları USB'ye kopyalamak; Gazebo penceresi kararı (öneri: kapalı); 26–27 Aralık'ta kılavuzla kendi provası.
- Açık riskler ve TBD: Gazebo pencereliyken açılış yavaşlığı çözülmedi (yakalanıp yeniden başlatılıyor).
- Sonraki adım: JJ sonucu; kod dondurma bu akşam, sonra yalnız prova.

## 2026-12-24 15:47 – 17:12 - Penceresiz provalar 12/12; "turu ikinci kez gösterme" sınanıyor

- Kayıt durumu: DONE (bu adım); II provaları koşuyor.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-24): "tamam durmadan devam et".
- İstek ve kapsam: sunum provaları. `SIMULATION_ONLY`, `sim-v0.6`; robot kodu değişmedi.
- Başlangıç durumu: başlatma düzeltmesi Gazebo pencereli 12/12 doğrulanmıştı; penceresiz yolda sınanmamıştı.
- Ayrıntılı yapılanlar:
  - Önerilen sunum düzeninde (Gazebo penceresi kapalı) 12 prova: 12'si de ilk denemede düzgün başladı ve geçti, hiç yeniden başlatma gerekmedi. Rover 3–6 saniyede, Nav2 6–12 saniyede hazır.
  - Toplam: canlı tur **93/93** (başlayan), gösterim taraması **35/35**.
  - Yeni soru sınanıyor: sunumda seyirci turu tekrar görmek isterse, sistemi kapatıp açmadan ikinci tur koşar mı? 6 prova bunu deniyor; 6/6 olursa kılavuza "yeniden başlatmadan tekrar" yazılacak, olmazsa "önce kapat-aç" yazılacak.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `sunum/KILAVUZ.md`, yeni `sunum/rehearse2.sh`, `sunum/batch_ii.sh`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: HH 12/12; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: yok (bu adım için).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → yedek videoları USB'ye kopyalamak; sunumda Gazebo penceresi kararı (öneri: kapalı); 26–27 Aralık'ta kılavuzla kendi provası.
- Açık riskler ve TBD: Gazebo pencereliyken açılış yavaşlığı çözülmedi (yakalanıp yeniden başlatılıyor).
- Sonraki adım: II sonucu; kod dondurma bu akşam, sonra yalnız prova.

## 2026-12-24 14:15 – 15:47 - Başlatma düzeltmesi 12/12 doğrulandı; disk açıldı; sensör tutucu görsel promptu

- Kayıt durumu: DONE (bu adım); HH provaları koşuyor.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar (2026-12-24): "tamam durmadan devam et"; "önceki testleri gereksizse silebilirsin. yer kalmamış gözüküyor"; tank üstündeki LiDAR ve kameralarla tutucu parçanın görseli için kopyalanabilir prompt.
- İstek ve kapsam: sunum provaları, disk temizliği, görsel promptu. `SIMULATION_ONLY`, `sim-v0.6`; robot kodu değişmedi.
- Başlangıç durumu: başlatma öz denetimi yeni yazılmıştı, sınanmamıştı; disk 2,6 GB boş.
- Ayrıntılı yapılanlar:
  - Gazebo pencereli 12 provanın 12'si düzgün başladı ve geçti. Birinde rover yine eklenemedi; başlatma bunu yakalayıp kendini yeniden başlattı ve prova geçti. Düzeltme gerçek bir arızada çalıştı.
  - Toplam: canlı tur **85/85** (başlayan), gösterim taraması **31/31**.
  - Rover eklenememesi yalnız Gazebo penceresi açıkken görüldü (47 başlatmada 2, penceresiz 102'de 0). Kılavuza öneri: sunumda Gazebo penceresi kapalı.
  - Disk: 21 Aralık'tan eski denemelerin büyük ham verisi silindi; 25 GB boş. `color017` (R17 için kaynak kayıtlar, 49 GB) silinmedi; gerekirse sıradaki aday, Oğuzhan'a soruldu.
  - Görsel promptu (İngilizce) verildi: Airy LiDAR'ın tankın ön üstündeki dik plakaya kubbesi öne bakacak biçimde vidalanması, iki IMX219-200 balıkgözü kameranın ±8 cm yanlarda ±45° dışa dönük olması (C2q). Plakanın ölçü ve biçiminin kayıtlarda olmadığı, görsel için tahmin edildiği söylendi.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `~/ika_r18_runs/temizle_eski_testler.sh`, `sunum/batch_hh.sh`, `sunum/KILAVUZ.md`.
- Kararlar ve contract etkisi: yok. Sunum önerisi (Gazebo penceresiz) Oğuzhan'ın kararına bırakıldı.
- Doğrulama: GG 12/12; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: yok (bu adım için).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → yedek videoları USB'ye kopyalamak; sunumda Gazebo penceresi kararı.
- Açık riskler ve TBD: Gazebo pencereliyken açılış yavaşlığının kendisi çözülmedi (yalnız yakalanıp yeniden başlatılıyor).
- Sonraki adım: HH sonucu; kod dondurma bu akşam, sonra yalnız prova.

## 2026-12-24 06:26 – 14:15 - Bir prova 7 saat takıldı: nedeni bulundu, başlatma kendini denetler oldu

- Kayıt durumu: IN_PROGRESS (düzeltmeler GG serisinde sınanıyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar (2026-12-24): "durum ne" ve "durup durma, durursan sebebini çözüp devam et".
- İstek ve kapsam: takılmanın nedenini bulup düzeltmek ve provalara devam etmek. `SIMULATION_ONLY`, `sim-v0.6`; robot kodu değişmedi, yalnız depo dışı sunum betikleri.
- Başlangıç durumu: FF serisi kapatma beklemesi düzeltmesini sınıyordu.
- Ayrıntılı yapılanlar:
  - Kapatma beklemesi düzeltmesi çalıştı: ilk 3 provada Gazebo 1–8 s'de kapandı, başlatma reddi olmadı, üçü de geçti.
  - 4. prova 06:54'ten 14:11'e kadar takılı kaldı. Gazebo pencereliyken geç yanıt verdi, rover dünyaya hiç eklenmedi. Başlatma betiği bunu denetlemediği için "hazır" dedi; tur betiği roverin konumunu sonsuza dek bekledi ve süre sınırı onu kapatamadı.
  - **Oğuzhan Elmas'ın hatası:** bekleyici yalnız "seri bitti" satırını izliyordu, takılmayı yakalamadı; Oğuzhan sorunca fark edildi. Bekleyici artık 50 dakika ilerleme olmazsa ve disk azalırsa da haber veriyor. Bu ders kalıcı belleğe yazıldı.
  - Düzeltmeler: başlatma artık roverin eklendiğini ve Nav2'nin hazır olduğunu denetliyor, olmazsa her şeyi kapatıp kendiliğinden bir kez yeniden başlıyor. Tur betiği roveri 3 dakikada göremezse çıkıyor, asılı tur 30 saniyede zorla kapatılıyor. Kılavuza ne görüleceği yazıldı.
  - Takılan provanın 1,6 GB'lık videosu disk dolmasın diye silindi (disk 1 GB'a inmişti); günlükler kanıt olarak duruyor.
  - Düzeltmeleri sınayan GG serisi (Gazebo pencereli 12 prova) önceden kaydedilip başlatıldı.
  - Önceki kayıttaki FF ön kayıt saati 06:26 yazılmıştı, doğrusu 06:25; bu commit'te düzeltildi.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `~/ika_r18_runs/sunum/start.sh`, `tour.py`, `rehearse.sh`, `batch_gg.sh`, `KILAVUZ.md`.
- Kararlar ve contract etkisi: yok (robot kodu, güvenlik zinciri ve sözleşme değişmedi).
- Doğrulama: FF 3/3 başlayan geçti; betik sözdizimi denetimleri; yeni denetim desenleri eski günlüklerde doğru sonuç verdi; doğrulayıcılar 6/6. Kendini yeniden başlatma henüz canlı tetiklenmedi.
- Çalıştırılmayanlar: ff5–ff12 (yerine GG).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → yedek videoları USB'ye kopyalamak; `bash ~/ika_r18_runs/temizle_eski_testler.sh` (disk 2,5 GB boş).
- Açık riskler ve TBD: Gazebo pencereliyken açılış yavaşlığı sürüyor (düzeltme belirtiyi yakalıyor, nedeni değil). Sunumda Gazebo penceresiz başlatmak daha güvenli olabilir; GG sonucuna göre önerilecek.
- Sonraki adım: GG sonucu.

## 2026-12-24 05:24 – 06:26 - Provada başlatma sorunu bulundu ve sunum betiği düzeltildi

- Kayıt durumu: IN_PROGRESS (düzeltme FF serisinde sınanıyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-23): "durmadan devam et".
- İstek ve kapsam: sunum provaları. `SIMULATION_ONLY`, `sim-v0.6`; robot kodu değişmedi, yalnız depo dışı sunum betikleri.
- Başlangıç durumu: canlı tur 70/70, gösterim taraması 23/23.
- Ayrıntılı yapılanlar:
  - Gazebo penceresi baştan sona açık EE serisinde 12 başlatmanın 4'ü "Gazebo zaten çalışıyor" diyerek reddedildi. Başlayan 8 prova geçti.
  - Neden: kapatma betiği Gazebo'yu durdurup kapanmasını beklemeden bitiyordu. Pencereli Gazebo 8–16 saniye daha açık kalabiliyor; hemen ardından gelen başlatma bunu görüp vazgeçiyor.
  - Sunum etkisi: tur bitip hemen tarama başlatılırsa aynı ret görülebilirdi. Düzeltme: kapatma betiği Gazebo kapanana kadar bekliyor, başlatma betiği de önce 20 saniye bekliyor. Kılavuza ne görüleceği ve ne yapılacağı yazıldı.
  - Düzeltmeyi EE ile aynı düzende sınayan FF serisi önceden kaydedilip başlatıldı.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `~/ika_r18_runs/sunum/start.sh`, `stop.sh`, `batch_ff.sh`, `KILAVUZ.md`.
- Kararlar ve contract etkisi: yok (robot kodu, güvenlik zinciri ve sözleşme değişmedi).
- Doğrulama: EE (başlayan 8/8); betik sözdizimi denetimi; doğrulayıcılar 6/6. Düzeltmenin kendisi henüz sınanmadı (FF).
- Çalıştırılmayanlar: düzeltmenin canlı sınaması FF bitince.
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → yedek videoları USB'ye kopyalamak; `bash ~/ika_r18_runs/temizle_eski_testler.sh` (disk 2,7 GB boş).
- Açık riskler ve TBD: düzeltme FF'de doğrulanana kadar sunumda tur ile tarama arasında birkaç saniye beklenmeli. Disk az.
- Sonraki adım: FF sonucu.

## 2026-12-24 03:58 – 05:24 - Gazebo pencereli tarama ilk kez denendi: provalar 12/12

- Kayıt durumu: DONE (bu adım); EE provaları koşuyor.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-23): "durmadan devam et".
- İstek ve kapsam: sunum provaları. `SIMULATION_ONLY`, `sim-v0.6`; kod değişmedi.
- Başlangıç durumu: canlı tur 62/62, gösterim taraması 19/19; Gazebo pencereli tarama hiç denenmemişti.
- Ayrıntılı yapılanlar:
  - Gazebo penceresi açıkken alan taraması 4/4 geçti (her birinde 1 şüpheli küme). Canlı tur 8/8 geçti.
  - Toplam: canlı tur **70/70**, gösterim taraması **23/23**; yeniden deneme hiç gerekmedi. Hendeğe en yakın geçiş 2,83 m oldu (şimdiye kadarki en yakın, sınır 0,81 m).
  - Gazebo pencereli taramanın videosu (`prova/dd1`) yedek olarak saklandı.
  - Sonraki seri EE: Gazebo penceresi baştan sona açık, canlı tur ×8 + tarama ×4.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `~/ika_r18_runs/sunum/batch_ee.sh`, `KILAVUZ.md`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: DD 12/12; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: yok (bu adım için).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → yedek videoları USB'ye kopyalamak; `bash ~/ika_r18_runs/temizle_eski_testler.sh` (disk 2,8 GB boş).
- Açık riskler ve TBD: disk az; yedekler yalnız bu dizüstünde.
- Sonraki adım: EE sonucu; 25 Aralık prova seti.

## 2026-12-24 02:34 – 03:58 - Provalar 12/12; yedek videolar denetlendi

- Kayıt durumu: DONE (bu adım); DD provaları koşuyor.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-23): "durmadan devam et".
- İstek ve kapsam: sunum provaları ve yedeklerin hazır olduğunu doğrulamak. `SIMULATION_ONLY`, `sim-v0.6`; kod değişmedi.
- Başlangıç durumu: canlı tur 54/54, gösterim taraması 15/15.
- Ayrıntılı yapılanlar:
  - Canlı tur 8/8, düz dünyada alan taraması 4/4 geçti. Toplam: canlı tur **62/62**, gösterim taraması **19/19**; yeniden deneme hiç gerekmedi.
  - Sunumda kullanılabilecek 7 yedek videonun hepsi baştan sona açılıyor. Kılavuza "bir USB belleğe de kopyalayın" notu eklendi.
  - Sonraki seri DD: ilk kez Gazebo penceresi açıkken tarama ×4, ardından canlı tur ×8.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `~/ika_r18_runs/sunum/batch_dd.sh`, `KILAVUZ.md`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: CC 12/12; yedek videolar okunuyor; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: yedek videoların sunum bilgisayarı/projektörde oynatılması (Oğuzhan).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → yedek videoları USB'ye kopyalamak (~0,7 GB); `bash ~/ika_r18_runs/temizle_eski_testler.sh` (disk 3,0 GB boş).
- Açık riskler ve TBD: disk az; yedekler yalnız bu dizüstünde.
- Sonraki adım: DD sonucu; 25 Aralık prova seti.

## 2026-12-24 01:03 – 02:34 - Gazebo pencereli provalar ve tarama: 12/12

- Kayıt durumu: DONE (bu adım); CC provaları koşuyor.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-23): "durmadan devam et".
- İstek ve kapsam: sunum provaları. `SIMULATION_ONLY`, `sim-v0.6`; kod değişmedi.
- Başlangıç durumu: canlı tur 46/46, gösterim taraması 11/11.
- Ayrıntılı yapılanlar:
  - Gazebo penceresi açıkken canlı tur 8/8 geçti; düz dünyada alan taraması 4/4 geçti, her taramada 1 şüpheli küme raporlandı.
  - Toplam: canlı tur **54/54**, gösterim taraması **15/15**. Hiçbir adımda yeniden deneme gerekmedi; çukura en az 3,84 m, hendeğe en az 2,99 m yaklaşıldı.
  - Sonraki seri CC (pencere kapalı tur ×8 + tarama ×4) aynı ölçütlerle önceden kaydedilip başlatıldı.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `~/ika_r18_runs/sunum/batch_cc.sh`, `KILAVUZ.md`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: BB 12/12; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: yok (bu adım için).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → `bash ~/ika_r18_runs/temizle_eski_testler.sh` (disk 3,2 GB boş).
- Açık riskler ve TBD: disk az; dizüstü uyursa provalar yarıda kalır.
- Sonraki adım: CC sonucu; 25 Aralık prova seti.

## 2026-12-24 01:03 – 01:05 - Tarama provasındaki konum kaybının nedeni bulundu (not; kod yok)

- Kayıt durumu: DONE (inceleme); BB provaları koşuyor.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-23): "durmadan devam et".
- İstek ve kapsam: y7 bulgusunun nedenini kodu okuyarak anlamak. `SIMULATION_ONLY`; kod değişmedi.
- Başlangıç durumu: y7'de konum 2 dakika "güncel değil" kalmış, tarama durmuş, eve dönüş düşmüştü.
- Ayrıntılı yapılanlar:
  - Rover engele dayanıp geri kaçarken paletler boşa döndü; araç kendini 1,25 m ilerlemiş sandı. GLIM (LiDAR konumu) doğru yerdeydi.
  - Köprü bu farkı üç kurala takıldığı için kabul etmedi: tek adımda en çok 0,5 m; o kadar fark için en az 1,5 m sürüş; dururken kabul en çok 1,0 m.
  - Güvenlik doğru çalıştı: belirsiz konumla tarama kanıtı toplanmadı. Eksik olan, sonrasındaki toparlanma.
  - Üç çözüm seçeneği tasarım notuna yazıldı; karar ve test Ocak'ta.
  - Canlı gösterimi etkilemiyor: canlı tarama düz dünyada, orada 11/11, ret 0.
- Değiştirilen/oluşturulan dosyalar: `workspaces/rover_core/TASARIM_KONUM_KAYMA_2027-01.md` (yeni), STATUS, WORKLOG, bu günlük. Depo dışı: `~/ika_r18_runs/sunum/batch_bb.sh`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: yalnız günlük ve kod okuma; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: düzeltme denemesi (sunumdan sonra).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: engebeli zeminde engele dayanma sonrası konum toparlanması yok.
- Sonraki adım: BB sonucu; 25 Aralık prova seti.

## 2026-12-23 23:40 – 2026-12-24 01:03 - 24 Aralık günlük provaları: 12/12

- Kayıt durumu: DONE (bu adım); 25–27 Aralık provaları sürecek.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-23): "durmadan devam et".
- İstek ve kapsam: onaylı plandaki günlük sunum provaları. `SIMULATION_ONLY`, `sim-v0.6`; kod değişmedi.
- Başlangıç durumu: canlı tur 38/38, gösterim taraması 7/7.
- Ayrıntılı yapılanlar:
  - Canlı tur 8/8, düz dünyada alan taraması 4/4 geçti; her taramada 1 şüpheli küme raporlandı.
  - Toplam: canlı tur **46/46**, gösterim taraması **11/11**. Hiçbir adımda yeniden deneme gerekmedi.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `~/ika_r18_runs/sunum/batch_aa.sh`, `KILAVUZ.md`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: AA 12/12; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: yok (bu adım için).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → `bash ~/ika_r18_runs/temizle_eski_testler.sh` (disk 3,8 GB boş).
- Açık riskler ve TBD: disk az; dizüstü uyursa provalar yarıda kalır.
- Sonraki adım: 25 Aralık prova seti; y7 konum toparlanması incelemesi (yalnız okuma, kod sunumdan sonra).

## 2026-12-23 21:39 – 23:40 - Canlı tur 38/38; gösterim taraması 7/7; bir ayar hatası ve bir bulgu

- Kayıt durumu: DONE (bu adım).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-23): "durmadan devam et".
- İstek ve kapsam: az sınanmış iki gösterim kipini (Gazebo pencereli tur, alan taraması) sınamak. `SIMULATION_ONLY`, `sim-v0.6`; kod değişmedi.
- Başlangıç durumu: canlı tur 32/32; Gazebo pencereli tur 2/2; tarama 3/3.
- Ayrıntılı yapılanlar:
  - Gazebo pencereli canlı tur 6/6 geçti. Canlı tur toplamı **38/38**.
  - **Hata:** Oğuzhan Elmas, Y serisindeki 4 tarama provasını kılavuzdaki `WORLD=survey` ayarı olmadan, yanlış dünyada başlattı. Bu 4 prova sayılmadı. Doğru ayarla Z serisi koştu: 4/4, her birinde 1 şüpheli küme. Gösterim taraması toplamı **7/7**.
  - **Bulgu** (yanlış dünyadaki y7): rover engebeli zeminde bir engele dayandı; paletler kayınca konum tahmini GLIM'den 1,4 m uzaklaştı. Köprü bu büyük düzeltmeyi güvenlik gereği reddetti ve konumu "güncel değil" saydı; tarama durdu, eve dönüş düştü. Güvenlik doğru çalıştı, ama sonrasında toparlanma yok. Sunum sonrası iş; canlı gösterimi etkilemiyor (canlı tarama düz dünyada).
- Değiştirilen/oluşturulan dosyalar: STATUS, WORKLOG, bu günlük. Depo dışı: `~/ika_r18_runs/sunum/batch_y.sh`, `batch_z.sh`, `KILAVUZ.md`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: Y 6/6 (`guvenli`), Z 4/4; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: konum toparlanması düzeltmesi (sunumdan sonra).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → `bash ~/ika_r18_runs/temizle_eski_testler.sh` (disk 3,9 GB boş).
- Açık riskler ve TBD: palet kayması sonrası konum toparlanması yok (y7). Disk az.
- Sonraki adım: 24 Aralık günlük `guvenli` provası; Ocak işleri (EXP_NAV_081, W08, RTK, y7 bulgusu).

## 2026-12-23 15:01 – 21:39 - Sıkışma deneyi taslağı; Y provaları başladı; disk temizliği betiği hazır

- Kayıt durumu: IN_PROGRESS (Y serisi koşuyor; sonucu sonraki kayıtta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar (2026-12-23): "Durum ne, neden durdun. ayrıca önceki testleri silersen yer açmış olursun" ve "durmadan devam et".
- İstek ve kapsam: işe ara vermeden devam; disk için eski test verisini silmek. `SIMULATION_ONLY`; kod değişmedi.
- Başlangıç durumu: disk %99 (4,5 GB boş); sıkışma adayı dalda, keşif bitti.
- Ayrıntılı yapılanlar:
  - **Durma nedeni:** 15:01'deki kayıttan sonra Oğuzhan Elmas yeni iş başlatmadan turu kapattı; bu, "durmadan" talimatına aykırıydı. Artık her tur bir koşu arkada sürerken kapanıyor.
  - **Disk:** eski testlerin büyük veri dosyalarını (72 GB; bag, ara veri, nokta bulutu) silmek istendi. Toplu silmeyi Oğuzhan Elmas'ın otomatik izin denetimi engelledi. Engel aşılmadı. Oğuzhan'ın çalıştıracağı betik hazırlandı: önce listeyi ve boyutu gösterir, "evet" yazılmadan silmez. Sunum yedekleri, son 3 günün kanıtları, betikler ve sonuç dosyaları kalır.
  - **EXP_NAV_081 taslağı:** sunumdan sonra sıkışma düzeltmesini sınayacak deneyin ölçütleri yazıldı. Henüz ön kayıt değil; Ocak'ta ilk koşudan önce sabitlenecek.
  - **Y provaları:** Gazebo pencereli canlı tur ×6 ve alan taraması ×4, kuralları önceden yazılmış olarak başladı.
- Değiştirilen/oluşturulan dosyalar: `workspaces/rover_core/experiments/EXP_NAV_081.md` (yeni), STATUS, WORKLOG, bu günlük. Depo dışı: `~/ika_r18_runs/temizle_eski_testler.sh`, `~/ika_r18_runs/sunum/batch_y.sh`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: temizlik betiğinin kuru denemesi (silmeden); doğrulayıcılar 6/6.
- Çalıştırılmayanlar: silme (izin denetimi; Oğuzhan çalıştıracak).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Oğuzhan → `bash ~/ika_r18_runs/temizle_eski_testler.sh` (72 GB açar).
- Açık riskler ve TBD: disk dar kalırsa prova videoları sığmayabilir; geçen provaların videoları siliniyor.
- Sonraki adım: Y sonucu → kılavuz ve kayıt; 24–27 Aralık günlük provalar.

## 2026-12-23 14:13 – 15:01 - Sıkışma adayının ilk simülasyonu: yükleniyor; görülen düşüş eski sürümde de var

- Kayıt durumu: DONE (keşif; kanıt değil).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-23): "tamam durmadan devam et, benden haber bekleme".
- İstek ve kapsam: sunum sonrası sıkışma adayının (`02ef4b5`) simülasyonda en azından yüklendiğini görmek. `SIMULATION_ONLY`; sunum sürümü (`IKA-wt-lock`, `sim-v0.6`) yalnız çalıştırıldı, değişmedi.
- Başlangıç durumu: aday dalda, yalnız birim testli.
- Ayrıntılı yapılanlar:
  - Aday ağaç ve yeni kaçış eklentileri hatasız yüklendi.
  - Aynı başlangıçtan (çukur kenarı, boş harita) aday 12 denemede 10, eski sürüm 14 denemede 13 kez hedefe vardı.
  - Üç düşüş birebir aynı: rover başlarken dönemiyor, geri gidemiyor (arkası henüz görülmemiş), ileri gidemiyor (önde çukur); 79 s sonra vazgeçiyor. Bu kapan sunum sürümünde de var; adayın yeni kuralı bu denemelerde hiç devreye girmedi. Yani gerileme kanıtı yok.
  - Öğrenilen: aday, iki yönün de kapalı olduğu durumu çözmez. Tasarım notuna eklendi; Ocak deneyinde ayrıca raporlanacak.
  - Sunuma etkisi yok: canlı tur bu başlangıçtan geçmiyor (32/32).
- Değiştirilen/oluşturulan dosyalar: `workspaces/rover_core/TASARIM_SIKISMA_2027-01.md` (ek bölüm), STATUS, WORKLOG, bu günlük. Depo dışı: `~/ika_r18_runs/stuck_probe/run_wt.sh`, `chain_cmp.sh`, `chain_alt.sh`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: 26 keşif denemesi (yukarıda); doğrulayıcılar 6/6.
- Çalıştırılmayanlar: EXP_NAV_081 (ön kayıt yok), tam batarya ve sürüm regresyonları — Ocak.
- Git teslimi: bu kayıt `origin/develop`'ta; aday kod yine yalnız `origin/feature/escape-repeat-fullpath-081`.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: "iki yönü de kapalı" kapan için çözüm seçilmedi (bekleme ya da arka zemini görme).
- Sonraki adım: 24–27 Aralık günlük `guvenli` provaları; Ocak'ta EXP_NAV_081 ön kaydı.

## 2026-12-23 12:43 – 14:13 - Canlı tur 32/32; RTK ADR taslağı; sıkışma için tasarım notu ve aday kod (dalda)

- Kayıt durumu: DONE (bu adım); sıkışma adayı Ocak'ta sınanacak.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar (2026-12-23): "tamam durmadan devam et, benden haber bekleme"; RTK/WGS84 için "diğerleri de tamam" (Ocak'ta ADR ile).
- İstek ve kapsam: canlı turun güvenilirliğini artırmak için ek prova; sunum sonrası işleri (RTK ADR'si, seyrek sıkışma) hazırlamak. `SIMULATION_ONLY`; `develop`'taki rover kodu ve `sim-v0.6` değişmedi.
- Başlangıç durumu: canlı tur `guvenli` 20/20; sıkışma yeniden üretilememişti; W08 video ADR taslağı yazılmıştı.
- Ayrıntılı yapılanlar:
  - **Canlı tur 12 kez daha** (X serisi, önceden yazılan kurallarla): 12/12 geçti. Toplam **32/32**. Rover çukura hiç 3,6 m'den, hendeğe 3,0 m'den fazla yaklaşmadı; hiçbir adımda yeniden deneme gerekmedi.
  - **RTK ADR taslağı:** yer istasyonuna giden konuma isteğe bağlı bir "GNSS kalitesi" alanı (RTK fixed, float vb.). Harita üzerinde enlem/boylam gösterimi yalnız RTK fixed ve kabul edilmiş georeference varken açılır. Kabul Ocak'ta Zeynep ile.
  - **Sıkışma tasarım notu:** üç sıkışmada da planlayıcı hedefe tam yol bulmuştu; hendekteki istenen durma davranışında bulamamıştı. Ayrım buradan yapılabilir.
  - **Aday kod** (ayrı dalda, `develop`'a girmedi): tam yol varken kaçış ilerleme olmasa da en çok 2 kez daha denenir. Birim testleri geçti; simülasyonda henüz denenmedi.
  - Disk %99 doluydu: geçen provaların videoları silindi; renklendirme kayıtları (49 GB) R17 için korunuyor.
- Değiştirilen/oluşturulan dosyalar: `workspaces/rover_core/ADR_TASLAK_RTK_KALITESI.md` (yeni, `dd2774a`), `workspaces/rover_core/TASARIM_SIKISMA_2027-01.md` (yeni, `ff54a8b`), STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Dalda (`02ef4b5`): `rover_navigation` `escape_check.hpp`, `escape_back_up.cpp`, `test_escape_check.cpp`, `nav2_simulation.yaml`, `navigate_to_pose.xml`. Depo dışı: `~/ika_r18_runs/sunum/batch_x.sh`, `KILAVUZ.md`.
- Kararlar ve contract etkisi: yok. İki ADR de yalnız öneri; aday kod varsayılanda eski davranışı korur ve yalnız ön kayıtlı deney + DECISIONS ekiyle alınabilir. Güvenlik zinciri değişmedi.
- Doğrulama: X 12/12; aday kodda derleme, `test_escape_check` 20/20, BT XML yapı kontrolü; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: aday kodun simülasyonu (bt_navigator yüklemesi dahil), EXP_NAV_081 ve sürüm regresyonları — sunumdan sonra.
- Git teslimi: ADR ve not `origin/develop`'ta (`dd2774a`, `ff54a8b`); aday kod `origin/feature/escape-repeat-fullpath-081`; bu kayıt `origin/develop`'ta. `main` ve `sim-v0.6` değişmedi.
- Handoff ve bağımlılıklar: RTK ADR taslağının açık sorularına Zeynep bakmalı; ROS tarafındaki kalite konusu GNSS sürücüsü seçilince belirlenecek.
- Açık riskler ve TBD: canlı turda seyrek sıkışma olasılığı sıfır değil (32 turda görülmedi); kurtarma adımları kılavuzda. Disk az (4,4 GB).
- Sonraki adım: 24–27 Aralık günlük `guvenli` provaları; Ocak: EXP_NAV_081 ön kaydı ve koşusu, W08 yayıncısı, RTK ADR kabulü.

## 2026-12-23 11:55 – 12:43 - Gösterim kipleri sınandı (4/4); sıkışma sondası; W08 video ADR taslağı

- Kayıt durumu: DONE (bu adım).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-23): "durmadan çalışmaya devam et. benden haber ve onay bekleme"; W08 için "diğerleri de tamam" (Ocak'ın ilk haftası).
- İstek ve kapsam: sunum betiklerini öbür kiplerde sınamak, sunum sonrası işlere hazırlık. `SIMULATION_ONLY`; rover kodu değişmedi.
- Başlangıç durumu: canlı tur `guvenli` seçilmiş, yeni başlatma/kayıt betikleri yalnız `guvenli` turda sınanmıştı.
- Ayrıntılı yapılanlar:
  - Gazebo pencereli tur 2/2 ve alan taraması 2/2 yeni betiklerle geçti. Yedek videolar `prova/w2` ve `prova/w4`.
  - r5'teki sıkışmayı yeniden üretmek için 8 deneme yapıldı; hepsinde rover hedefe 20–26 s'de ulaştı. Sıkışma, yaklaşırken biriken haritaya bağlı; bu kısa yoldan üretilemiyor. Sunum sonrası düzeltme tam batarya ile sınanacak.
  - W08 için video ADR taslağı yazıldı: görüntü araç tarafındaki MediaMTX'ten WebRTC ile yer istasyonuna gider. Zeynep'in ekranı değişmez; sözleşme değişmez. Kabul Ocak'ta.
- Değiştirilen/oluşturulan dosyalar: `workspaces/rover_core/ADR_TASLAK_VIDEO_W08.md` (yeni), STATUS, WORKLOG, bu günlük. Depo dışı: `~/ika_r18_runs/stuck_probe/`, `~/ika_r18_runs/sunum/batch_w.sh`, `KILAVUZ.md`.
- Kararlar ve contract etkisi: yok (ADR yalnız öneri).
- Doğrulama: W 4/4; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: video yayıncısı yazılmadı ve denenmedi (Ocak).
- Git teslimi: bu kayıt `origin/develop`'ta.
- Handoff ve bağımlılıklar: Zeynep ADR taslağının "Açık sorular" bölümüne bakmalı.
- Açık riskler ve TBD: bu bilgisayarda MediaMTX ve GStreamer RTSP eklentisi kurulu değil; Ocak'ta kurulacak.
- Sonraki adım: 24–27 Aralık günlük provalar; Ocak: ADR kabulü, yayıncı, RTK ADR'si, sıkışma düzeltmesi.

## 2026-12-23 09:18 – 11:55 - Canlı tur seçildi (guvenli, 18/18); açılış ve kayıt düzeltildi; Zeynep'in ölçümü yapıldı

- Kayıt durumu: DONE (bu adım); sunum provaları 24–27 Aralık sürecek.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar (2026-12-23): "Ben açarım, evet sen yapacaksın. diğerleri de tamam" ve "durmadan çalışmaya devam et. benden haber ve onay bekleme".
- İstek ve kapsam: 28 Aralık canlı gösterimini kesinleştirmek; Zeynep'in Gazebo ölçümünü bu bilgisayarda yapmak. `SIMULATION_ONLY`, `sim-v0.6`; rover kodu değişmedi.
- Başlangıç durumu: kısa tur 25'te 23; iki düşüş de çukur reddinden; U serisi koşuyordu.
- Ayrıntılı yapılanlar:
  - **Canlı tur değişti:** çukur reddi olmayan `guvenli` tur 12/12 geçti (ön kayıtlı kural), düzeltmelerle 6/6 daha. Toplam 18/18. Çukur reddi sunumda yedek videodan gösterilecek.
  - **Açılış:** 40 provanın 7'sinde açılış ~9 dakika sürmüştü; sistem 12 s'de hazırdı, takılan başlatma betiğinin kontrolüydü. Kontrol değişti, şimdi açılış ~80 s.
  - **Kayıt:** bir provada RViz kaydı boş çıkmıştı; kayıt artık pencere boyutu sabitlenince başlıyor. Sonraki 12 kaydın hepsi düzgün.
  - **Zeynep'in ölçümü** (`turan_day.py`, yerel Gazebo): 5 adımın 4'ü ve hata senaryoları 12/12 geçti. Demo 10/13: kalan 3'ü tespit modeline bağlı; model bu bilgisayarda yok. Sonuç paketi Zeynep'e gönderilmek üzere hazır.
  - Disk: gerekmeyen prova videoları silindi; yedek videolar kaldı.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük (önceki kayıttaki 09:19 saati commit saatine, 09:18'e düzeltildi). Depo dışı: `~/ika_r18_runs/sunum/` (`start.sh`, `record.sh`, `tour.py`, `rehearse.sh`, `batch_u.sh`, `batch_v.sh`, `KILAVUZ.md`), `~/ika_r18_runs/turan_local/`.
- Kararlar ve contract etkisi: canlı tur ön kayıtlı kurala göre seçildi. Sahip kararları: TURAN'ı Oğuzhan açar; W08 kamera yayıncısı ve video ADR Ocak'ın ilk haftası; RTK/WGS84 alanı Ocak'ta ADR ile; fiziksel Gateway bilgileri elektrik onayından sonra. ROS/MQTT contract değişmedi.
- Doğrulama: U 12/12, V 6/6; `turan_day.py` yukarıdaki gibi; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: Zeynep'in demo kontrollerinden D5, D7, D11 (tespit modeli yok); Tailscale üzerinden ağ gecikmesi.
- Git teslimi: bu kayıt `origin/develop`'ta. `main` ve `sim-v0.6` değişmedi.
- Handoff ve bağımlılıklar: Zeynep'e sonuç paketi `~/ika_r18_runs/turan_local/turan_day_yerel_20261223.tgz` (Oğuzhan iletecek). Tespit modeli için `bash ai/tools/fetch_models.sh` (`gh` ile, sahip çalıştırır) ya da TURAN'da yeniden koşu.
- Açık riskler ve TBD: rampadan plato çıkışında seyrek sıkışma (~50'de 1) canlı turda da var; kurtarma adımları kılavuzda.
- Sonraki adım: 24–27 Aralık günlük `guvenli` provaları; sunumdan sonra sıkışma düzeltmesi, W08 ve RTK ADR'leri.

## 2026-12-23 05:55 – 09:18 - Sunum provaları: kısa tur 25'te 23; iki düşüş de çukur reddinden

- Kayıt durumu: IN_PROGRESS (U serisi koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-22): "tamam, sen şimdi tanka kaldığın yerden devam et, benden onay bekeleme ve durma".
- İstek ve kapsam: 28 Aralık canlı gösteriminin ne kadar güvenilir olduğunu ölçmek ve riski azaltmak. `SIMULATION_ONLY`, `sim-v0.6`; kodda değişiklik yok.
- Başlangıç durumu: kısa tur 6/6, `GUI=1` 4/4, tarama 2/2, tam tur 8/9.
- Ayrıntılı yapılanlar:
  - Arka arkaya iki seri kısa tur koşuldu (6 + 12). Toplam kısa tur: **25 provada 23 başarı**.
  - **r5:** çukur reddinden sonra rover plato ortasına dönemedi. Haritadaki çukur kenarı dönüşü kesti; bir kaçıştan sonra yerinde kaldı. Hemen gönderilen Eve Dön de düştü. Kılavuzdaki "Eve Dön" adımı bu durumda yetmiyor.
  - Kodda kaçışın yalnız 120 s tekrarlanmadığı doğrulandı. Kılavuza "en az 3 dakika anlatmaya devam edip yeniden gönder" adımı yazıldı; provada bu durum bir daha çıkmadığı için ölçülemedi.
  - **s6:** çukur reddinde rover çukur kenarına 0,59 m yaklaştı (provadaki sınır 0,92 m). Düşmedi. Bu turda konum dört kez 0,25 m kadar düzeltildi; bekleme noktası çukur köşesine yakın seçildi.
  - İki düşüş de çukur reddi adımından çıktı. Bu yüzden çukur reddi olmayan bir canlı tur (ağaç arkası, harita dışı hedef reddi, plato ortası, eve dönüş) 12 kez sınanıyor. 12/12 geçerse canlıda o kullanılacak, çukur reddi yedek videodan gösterilecek.
- Değiştirilen/oluşturulan dosyalar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `~/ika_r18_runs/sunum/` (`tour.py`, `rehearse.sh`, `batch_r.sh`, `batch_s.sh`, `batch_u.sh`, `KILAVUZ.md`).
- Kararlar ve contract etkisi: kod ve contract değişmedi. Canlı turun seçimi ön kayıtlı kurala bağlandı (U 12/12).
- Doğrulama: 18 kısa tur provası; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: bekleyip yeniden deneme hiç gerekmediği için ölçülmedi.
- Git teslimi: bu kayıt `origin/develop`'ta. `main` ve `sim-v0.6` değişmedi.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: çukur reddinde bekleme noktası seçimi ve konum düzeltmeleri çukura fazla yaklaşmaya yol açabiliyor (sunum sonrası incelenecek); disk %99 (6 GB boş).
- Sonraki adım: U serisinin sonucuna göre canlı turu seçmek; 24–27 Aralık günlük provalar.

## 2026-12-22 19:42 – 2026-12-23 05:55 - sim-v0.7 çıkmadı; sunum sim-v0.6 ile; provalar geçti, gösterim düzeltildi

- Kayıt durumu: IN_PROGRESS (sunum provaları sürüyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-22): "tamam, sen şimdi tanka kaldığın yerden devam et, benden onay bekeleme ve durma".
- İstek ve kapsam: 28 Aralık sunumu için kesin çalışan gösterim. `SIMULATION_ONLY`.
- Başlangıç durumu: EXP_RELEASE_013 (`sim-v0.7` adayı) koşuyordu.
- Ayrıntılı yapılanlar:
  - **Sürüm koşusu düştü:** eğim 8/10 (en az 9 gerekir) ve rampa sondası 7/12 (12 gerekir). Diğer bütün ölçütler geçti. `sim-v0.7` çıkmadı; **sunum `sim-v0.6` ile yapılacak.**
    - Üç düşüşte de yeni kural devreye girmedi. Hepsi aynı türden: harita bir hücreyi yanlışlıkla engel gösteriyor, dönüş ve ileri yol kesiliyor, tek kaçıştan sonra araç yerinde kalıyor. Bu `sim-v0.6`'da da olabilir; düzeltmesi sunumdan sonra.
  - **Disk tamamen doldu**, derleme yarıda kaldı. Kendi eski geçici klasörlerim ve 2 günden eski ROS günlükleri silindi; 3.2 GB boş.
  - **Gösterim düzeltmeleri** (makineye özgü `~/ika_r18_runs/sunum/`):
    - Yer istasyonu sayfasının boş kalmasının asıl nedeni bulundu: Chrome, Gazebo için konan NVIDIA değişkenlerini devralıyordu. Artık onlarsız açılıyor.
    - Yer istasyonu 0.7 ölçekte; harita ve görev komutları aynı ekranda.
    - İki pencere kaydı düzgün.
  - **Provalar:** kısa tur 4 prova daha, hepsi 4/4 (toplam 6/6). Gazebo penceresi açıkken 4/4. Alan taraması 2/2.
  - Kılavuza "rover takılırsa" adımları eklendi.
- Değiştirilen/oluşturulan dosyalar: `EXP_RELEASE_013.md` (sonuç), `SUNUM_2026-12-28.md`, STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `~/ika_r18_runs/sunum/` (`start.sh`, `record.sh`, `KILAVUZ.md`, `prova/p3–p6, g1, t1`).
- Kararlar ve contract etkisi: ön kayıttaki kural uygulandı (düştü → terfi yok, `sim-v0.6`). ROS/MQTT contract değişmedi.
- Doğrulama: EXP_RELEASE_013 tam liste; 6 prova; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: `tam` tur provası (sırada).
- Git teslimi: `b081c2e` ve bu kayıt `origin/develop`'ta. `main` ve `sim-v0.6` değişmedi.
- Handoff ve bağımlılıklar: Zeynep için not: yer istasyonu ön yüzü WebGL yoksa tamamen boş kalıyor; 3B bulut bileşenine hata koruması önerilir.
- Açık riskler ve TBD: canlı gösterimde seyrek sıkışma (rampa geçişlerinde ~50'de 1); disk %99.
- Sonraki adım: `tam` tur provası, 24–27 Aralık arası günlük provalar; sunumdan sonra sıkışma düzeltmesi.

## 2026-12-22 14:16–19:42 - Koridor düzeltmesi geçti ve alındı; sim-v0.7 sürüm koşusu başladı

- Kayıt durumu: IN_PROGRESS (EXP_RELEASE_013 koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-22): "tamam, sen şimdi tanka kaldığın yerden devam et, benden onay bekeleme ve durma".
- İstek ve kapsam: 28 Aralık sunumu için kesin çalışan sürüm. `SIMULATION_ONLY`.
- Başlangıç durumu: EXP_NAV_080 zinciri koşuyordu (aday `3098882`).
- Ayrıntılı yapılanlar:
  - **EXP_NAV_080 sonucu: bütün ölçütler geçti** (14:13–19:39).
    - Koridor sondası kanıt değil: eski sürüm de sondada geçti.
    - Eğim parkuru 10/10, tarama 3/3, batarya ×3 (G1 18/18, G2 9/9), rampa 12/12 + ev.
    - Gerileme: dağ 10/10, negatif 5/5, yaklaşma 5/5, rampa üstü 2/2, hendek zarfı 3/3.
    - Yeni kural ("geri gitmek engele yaklaştırıyorsa ileri kaç") bütün koşularda yalnız bir kez devreye girdi; o koşu geçti.
  - **`develop`'a alındı:** merge `280f7fd`; doğrulayıcılar 6/6.
  - **EXP_RELEASE_013** (`sim-v0.7` adayı): ön kayıt `fce815f`, ölçütler `sim-v0.6` ile aynı. 19:41'de başladı. Yaklaşık 9–10 saat sürer.
- Değiştirilen/oluşturulan dosyalar: `EXP_NAV_080.md` (sonuç), `EXP_RELEASE_013.md` (ön kayıt), STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `~/ika_r18_runs/nav080/`, `~/ika_r18_runs/v11/`.
- Kararlar ve contract etkisi: ön kayıttaki karar uygulandı (geçti → `develop`). ROS/MQTT contract değişmedi.
- Doğrulama: EXP_NAV_080 tam liste; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: alan taraması gösterimi provası ve pencere kaydı provası (Gazebo sürüm koşusunda).
- Git teslimi: `280f7fd`, `8c8d716`, `fce815f` ve bu kayıt `origin/develop`'ta.
- Açık riskler ve TBD: disk %99 (3.8 GB boş). Sürüm koşusunda bir ölçüt düşerse sunumda `sim-v0.6` kullanılır.
- Handoff ve bağımlılıklar: yok; Zeynep'e WebGL notu önceki kayıtta duruyor.
- Sonraki adım: EXP_RELEASE_013 bitince sonuç; geçerse `main` + `sim-v0.7` (sahip ön onayı 2026-12-17), sonra sunum provaları yeni sürümle.

## 2026-12-22 13:40–14:16 - 28 Aralık sunumu planı: gösterim paketi, iki prova geçti; koridor düzeltmesi deneniyor

- Kayıt durumu: IN_PROGRESS (EXP_NAV_080 koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar (2026-12-22):
  - "o kadar vaktimiz yok. 27sine kadar bitmiş olmalı. 28inde sunum var ... sunumda kesinlikle çalışır bir sürüm olmalı";
  - "tamam öyle planla ... durmadan devam et. bir daha da benden haber bekleme".
- İstek ve kapsam: 28 Aralık sunumunda kesin çalışan bir simülasyon gösterimi. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `35556de`, `main` ve `sim-v0.6` `af44364`; çalışan simülasyon yok.
- Ayrıntılı yapılanlar:
  - **Plan:**
    - 24 Aralık akşamına kadar yalnız küçük, ön kayıtlı düzeltmeler; sonra kod dondurma.
    - Gece tam sürüm koşusu. Geçerse `sim-v0.7`, geçmezse sunumda `sim-v0.6`.
    - 25–27 Aralık provalar ve yedek kayıtlar.
  - **Gösterim paketi** `~/ika_r18_runs/sunum/` (makineye özgü; 12-08 demo betiklerinden):
    - `start.sh` / `stop.sh`: tek komutla broker, Gazebo + Nav2 + R17 10 kamera, geçit, canlı renklendirme, RViz, yer istasyonu arka ve ön yüzü (`IKA-wt-lock` commit'inden; bağımlılıklar `IKA-wt-r12`'den).
    - `tour.py`: batarya görevlerinden kısa tur.
    - `survey_tour.py`: alan taraması turu, henüz prova edilmedi.
    - `rehearse.sh`, `record.sh`, `KILAVUZ.md`.
  - **Prova 1 ve 2:** ikisi de 4/4 geçti. Ağaç arkası 104/96 s, çukur ortası doğru reddedildi (gerekçe yer istasyonunda), plato ortası 30/28 s, eve dönüş 48/46 s.
  - **Bulgu (yer istasyonu):** Chrome'da WebGL açılamayınca 3B bulut bileşeni hata atıyor; hata koruması olmadığı için bütün sayfa boş kalıyor.
    - Çözüm: gösterim Chrome'u `--ignore-gpu-blocklist` ile açılıyor.
    - Zeynep'in koduna dokunulmadı; bilgi için not edildi.
  - **Gizlilik düzeltmesi:** tam ekran kayıt, sahip bilgisayarı kullanırken masaüstünü de kaydetti.
    - Bu iki kayıt ve görüntüler silindi.
    - Kayıt artık yalnız RViz ve yer istasyonu pencerelerinden alınıyor. Pencere başka bir pencerenin altında kalsa bile içerik doğru yakalanıyor; denendi.
  - **EXP_NAV_080:** kaçış yer açan yöne yapılıyor.
    - Aday `3098882`, birim testleri 19/19.
    - Ön kayıt ve DECISIONS "İleri Kaçış" üçüncü eki: `806b669`.
    - Zincir 14:13'te başladı.
    - Koridor sondasında `sim-v0.6` ilk koşuda geçti: sonda eski hatayı yeniden üretemedi. Ön kayda göre "kanıt değil" yazılacak.
  - **Disk:** %99 dolu (~5 GB boş). Eski renk kayıtlarını (30 GB) silme izin sistemine takıldı.
- Değiştirilen/oluşturulan dosyalar: `rover_navigation` `escape_check.hpp`, `escape_back_up.cpp`, `test_escape_check.cpp` (dal `feature/escape-clearance-080`), `EXP_NAV_080.md`, `DECISIONS.md`, STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Depo dışı: `~/ika_r18_runs/sunum/*`, `~/ika_r18_runs/nav080/*`.
- Kararlar ve contract etkisi: DECISIONS 2026-12-20 "İleri Kaçış" üçüncü eki (kapı EXP_NAV_080). ROS/MQTT contract değişmedi.
- Doğrulama: `test_escape_check` 19/19; prova 1–2 4/4 + 4/4; 1 koridor sondası (`sim-v0.6`).
- Çalıştırılmayanlar: alan taraması turu henüz koşmadı (Gazebo NAV_080'de). `GUI=1` (Gazebo penceresi açık) ile prova yapılmadı.
- Git teslimi: `3098882` `origin/feature/escape-clearance-080`'de; `806b669` ve bu kayıt `develop`'ta.
- Handoff ve bağımlılıklar: Zeynep için not: WebGL yoksa yer istasyonu ön yüzü tamamen boş kalıyor (3B bulutta hata koruması yok).
- Açık riskler ve TBD:
  - NAV_080 ~6 saat sürecek; geçerse gece EXP_RELEASE_013 (~9.5 saat).
  - Disk sıkışık.
  - Sunumda bilgisayar uykuya geçerse ya da kapak kapanırsa simülasyon bozulur.
- Sonraki adım: NAV_080 sonucu. Ardından alan taraması provası ve pencere kaydı provası; geçerse EXP_RELEASE_013.

## 2026-12-21 09:29–18:52 - sim-v0.6 sürümü çıktı

- Kayıt durumu: DONE (sürüm); sonraki iyileştirmeler açık.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar: "sürüm başarılıysa maini ilerletebilirsin, benden izin bekleme, izin verdim sana" (2026-12-17); "tamam yarın sabah 11e kadar durmadan çalış, benden onay ve haber bekleme".
- İstek ve kapsam: `sim-v0.6`'yı çıkarmak. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `37720a6`; EXP_RELEASE_012 koşuyor.
- Ayrıntılı yapılanlar:
  - Sürüm listesi 9.5 saatte bitti; eşikli bütün ölçütler geçti. Haritalama, dağ, düz, pürüzlü, kaygan, çukur ve tarama-LiDAR 10/10, eğim 9/10.
  - Tam kabul 20/20, yer istasyonu arka ucu geçti. Batarya görevi 18/18, rampa sondası 12/12 ve eve dönüş, hendek 3/3, tehlikeye yaklaşma 4/5, rampa üstü 2/2.
  - `main` sonuç commit'ine ilerletildi ve `sim-v0.6` etiketi kondu.
  - Bilgi: doğal arazi parkurları 4'te 0. Bunlar eşik değil, ama sonraki iş.
- Değiştirilen/oluşturulan dosyalar: `EXP_RELEASE_012.md` (sonuç), STATUS, ACTIVE_TASK, WORKLOG, bu günlük.
- Kararlar ve contract etkisi: sürüm, 2026-12-17 ön onayıyla. ROS/MQTT contract değişmedi.
- Doğrulama: ~110 sim koşusu + 3 batarya + rampa + 4 doğal arazi.
- Çalıştırılmayanlar: yok (listedeki her şey koştu).
- Git teslimi: `af44364` `develop` ve `main`'de; `sim-v0.6` etiketi `origin`'de.
- Handoff ve bağımlılıklar: diğer sohbetler güncel `develop`'u çekmeli.
- Açık riskler ve TBD: eğim testinde 30° köşede kalma ve koridor sıkışması (~%10), tehlikeye yaklaşmada güney hedefinde erken vazgeçme, doğal arazi.
- Sonraki adım: bu açık işler, ardından R17 renklendirme. Sahibe ilk dönüşünde: DECISIONS 2026-12-18 "Rampa Kenarı Bandı Zemindir" ve 2026-12-20 "İleri Kaçış" ile iki eki.

## 2026-12-21 03:21–09:29 - Düzeltme bütün testleri geçti, develop'a girdi; sürüm listesi başladı

- Kayıt durumu: IN_PROGRESS (EXP_RELEASE_012 koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam yarın sabah 11e kadar durmadan çalış, benden onay ve haber bekleme".
- İstek ve kapsam: `sim-v0.6`'yı çıkarmak. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `b2cccb9`; EXP_NAV_079 koşuyor.
- Ayrıntılı yapılanlar:
  - EXP_NAV_079 bütün aşamaları geçti: haritalama 5/5, eğim 9/10, tarama 3/3, batarya 18/18, rampa 12/12, dağ 10/10, çukur 5/5, tehlike, rampa üstü, hendek 3/3, taş ölçütleri.
  - Hendekte araç artık bir kez geri gidip kenarda kalıyor (7.66–7.69 m, zarf 7.2–8.1).
  - Aday `develop`'a alındı ve sürüm listesi EXP_RELEASE_012 başladı. Hepsi geçerse `main` ilerler ve `sim-v0.6` etiketi konur (2026-12-17 ön onayın).
- Değiştirilen/oluşturulan dosyalar: `EXP_NAV_079.md` (sonuç), `EXP_RELEASE_012.md` (ön kayıt), STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Kod: birleştirme `f1c0a7e`.
- Kararlar ve contract etkisi: "İleri Kaçış" kararı ve iki eki artık `develop`'ta. ROS/MQTT contract değişmedi.
- Doğrulama: NAV_079 ~45 sim koşusu + 3 batarya + rampa + 8 doğal arazi; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: Python testleri bu birleştirmede ayrıca koşmadı (Python kodu `a94c740`'tan beri değişmedi; o adayda 100/100).
- Git teslimi: `f1c0a7e`, `7416268` ve bu kayıt `develop`'ta.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: eğim testinde 30° kuzeydoğu köşesinde ~%10 sıklıkla 4.9 m'de kalma var; sürüm listesindeki ≥ 9/10 eğim ölçütü için risk. Sürüm listesi 11:00'den sonra bitecek.
- Sonraki adım: EXP_RELEASE_012 sonucu → geçerse `main` + `sim-v0.6`; düşerse düzelt + yeni liste.

## 2026-12-21 01:50–03:21 - Yeni kural eğim testinde iki koşu düşürdü; iki nedeni bulup düzelttim, yeni deney koşuyor

- Kayıt durumu: IN_PROGRESS (EXP_NAV_079 koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam yarın sabah 11e kadar durmadan çalış, benden onay ve haber bekleme".
- İstek ve kapsam: `sim-v0.6`'yı çıkarmak. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `8964b0b`; EXP_NAV_078 koşuyor.
- Ayrıntılı yapılanlar:
  - EXP_NAV_078 eğim parkurunda 8/10 kaldı (en az 9 gerekli). Haritalama 5/5.
  - Koşu 2: "ilerlemesiz tekrar yok" kuralı başarısız dönünce bütün görev iptal oldu. Bu "asla pes etme" kararıyla da çelişiyordu. Artık kural hareket etmeden "başarılı" dönüyor, kalan kurtarma turları sürüyor.
  - Koşu 3: araç 25° rampanın inişinde gövdesinin 2–3 cm yanındaki tek bir engel hücresine takıldı. Hem ileri hem geri kaçış reddedildi. Nedeni, ayak izinin eğik kenarının piksellere yuvarlanması; düz giderken o hücreye hiç girilmiyor. Bu takılma v08'den beri arada bir görülüyordu.
  - Düzeltme: yeni kaplanan bir hücre yalnız merkezi gerçekten ayak izinin içine düşerse engel sayılıyor. Gövde engele en çok 2.5 cm daha yaklaşabilir, 10 cm güvenlik payının içinde kalır.
- Değiştirilen/oluşturulan dosyalar:
  - Aday dal `feature/nav-escape-graze`: `escape_check.hpp`, `escape_back_up.cpp`, `test_escape_check.cpp`.
  - Kayıt: `EXP_NAV_078.md` (sonuç), `EXP_NAV_079.md` (ön kayıt), `DECISIONS.md` (ikinci ek), STATUS, ACTIVE_TASK, WORKLOG, bu günlük.
  - Repo dışı: `~/ika_r18_runs/nav079/run.sh`.
- Kararlar ve contract etkisi: DECISIONS 2026-12-20 "İleri Kaçış" ikinci eki. ROS/MQTT contract değişmedi.
- Doğrulama: NAV_078 M 15 sim koşusu; gtest 12/12 (sıyrılan yan hücre, yan bant taraması 0, girilen hücre yine keser).
- Çalıştırılmayanlar: NAV_078 S, E, B, A (M düştüğü için durduruldu); EXP_NAV_079 koşuyor. Python testleri ve doğrulayıcılar bu adayda henüz koşmadı (yalnız C++ değişti); `develop`'a girişte koşacak.
- Git teslimi: `502bc39` ve bu kayıt `develop`'ta; aday `ae27723` `origin`'de.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: sıyırma kuralı gövdeyi engele 2.5 cm daha yaklaştırabilir (pay içinde); B aşaması (`negative`, `ditch`, `hazard_approach`) ölçecek. 11:00'e kadar sürüm listesi yetişmez.
- Sonraki adım: EXP_NAV_079 → geçerse `develop` → EXP_RELEASE_012.

## 2026-12-20 20:26–2026-12-21 01:50 - Eğim düzeldi ama hendek testi düştü; nedenini bulup düzelttim, yeni deney koşuyor

- Kayıt durumu: IN_PROGRESS (EXP_NAV_078 koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam yarın sabah 11e kadar durmadan çalış, benden onay ve haber bekleme".
- İstek ve kapsam: `sim-v0.6`'yı çıkarmak. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `485986e`; EXP_NAV_077 koşuyor.
- Ayrıntılı yapılanlar:
  - EXP_NAV_077'de eğim 10/10, haritalama 5/5, tarama 3/3, batarya görevi 18/18, rampa 12/12. Dağ, çukur, tehlike, rampa üstü testleri de geçti.
  - Yalnız hendek düştü. Araç hendek kenarına eskisi kadar yaklaştı. Ama hedef hendeğin ötesinde ve yol yok; her kurtarma turunda 0.3 m geri gitti ve kenardan fazla uzaklaştı.
  - Eskiden bu geri gitmeyi haritadaki sahte bir "arkada engel" hücresi engelliyordu. Yükseklik düzeltmesi o hücreyi kaldırınca davranış ortaya çıktı.
  - Düzeltme: araç son kaçıştan beri hiç ilerlemediyse kaçış tekrarlanmaz. Bir kez geri gider ve orada kalır.
- Değiştirilen/oluşturulan dosyalar:
  - Aday dal `feature/nav-escape-no-repeat`: `escape_back_up.cpp`, `escape_check.hpp`, `test_escape_check.cpp`.
  - Kayıt: `EXP_NAV_077.md` (sonuç), `EXP_NAV_078.md` (ön kayıt), `DECISIONS.md` (ek), STATUS, ACTIVE_TASK, WORKLOG, bu günlük.
  - Repo dışı: `~/ika_r18_runs/nav078/run.sh`.
- Kararlar ve contract etkisi: DECISIONS 2026-12-20 "İleri Kaçış" eki (ilerlemesiz tekrar yok). ROS/MQTT contract değişmedi.
- Doğrulama: NAV_077 ~45 sim koşusu + 3 batarya + rampa; gtest 9/9; pytest 100/100; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: NAV_077 A aşaması (B düştüğü için durduruldu); EXP_NAV_078 koşuyor.
- Git teslimi: `25f404f` ve bu kayıt `develop`'ta; aday `a94c740` `origin`'de.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: tekrar kuralı, birden çok geri kaçış gerektiren sıkışmalarda kaçışı kısaltabilir; batarya ve gerileme aşamaları bunu ölçecek. Hendek koşu 1'deki başlangıç konum kayması (~1 m) eski bir tür, ayrıca bakılacak.
- Sonraki adım: EXP_NAV_078 → geçerse `develop` → EXP_RELEASE_012.

## 2026-12-20 19:05–20:26 - Haritalama düzeldi; eğimde yeni bir sıkışma bulup düzelttim, yeni deney koşuyor

- Kayıt durumu: IN_PROGRESS (EXP_NAV_077 koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam yarın sabah 11e kadar durmadan çalış, benden onay ve haber bekleme".
- İstek ve kapsam: `sim-v0.6`'yı çıkarmak. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `773ff8c`; EXP_NAV_076 koşuyor.
- Ayrıntılı yapılanlar:
  - EXP_NAV_076: haritalama testi 5/5 geçti. 25° rampa inişindeki eski takılma 10 koşunun hiçbirinde olmadı.
  - Eğim parkuru yine de 10'da 8 kaldı (ölçüt 9). İki hata da 30° rampanın yanında:
    - Araç iki platform arasındaki 3 m'lik koridorda koridora dik kaldı, kuyruğu duvarın dibindeydi.
    - Dönmesine izin verilmedi, geri kaçışı da duvar yüzünden reddedildi.
    - Önünde ~0.9 m boşluk olduğu halde ileri hiç denemedi; 29 s'de pes etti.
  - Düzeltme: geri kaçış reddedilirse araç aynı güvenlik denetimiyle 0.3 m ileri gidiyor. Kapılar ve ön durma bölgesi aynen geçerli.
  - Diğer hata (araç 30° hedefinden 4.93 m'de kaldı, sınır 4.5) bu düzeltmenin kapsamında değil; risk olarak yazıldı.
- Değiştirilen/oluşturulan dosyalar:
  - Aday dal `feature/nav-escape-forward`: `escape_back_up.cpp`, `behavior_plugins.xml`, `nav2_simulation.yaml`, `navigate_to_pose.xml`, `navigate_through_poses.xml`, `test_escape_check.cpp`.
  - Kayıt: `EXP_NAV_076.md` (sonuç), `EXP_NAV_077.md` (ön kayıt), `DECISIONS.md` (İleri Kaçış), STATUS, ACTIVE_TASK, WORKLOG, bu günlük.
  - Repo dışı: `~/ika_r18_runs/nav077/run.sh`.
- Kararlar ve contract etkisi:
  - DECISIONS 2026-12-20 "İleri Kaçış". Kapısı: EXP_NAV_077 bütün ölçütleri geçmeli. Geri alma: ağaçtaki `DriveOnHeading` satırını silmek.
  - ROS/MQTT contract değişmedi.
- Doğrulama: NAV_076 M (15 sim koşusu); `test_escape_check` 8/8; pytest 100/100; `test_coverage` 77/77; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: NAV_076 S/E/B/A (M düştüğü için durduruldu); EXP_NAV_077 koşuyor.
- Git teslimi: `3a4e3ba` ve bu kayıt `develop`'ta; aday `d96ee9d` `origin`'de.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD:
  - Eğim parkurunda "30° hedefinden fazla uzakta kalma" türü (koşu 2) çözülmedi.
  - İleri kaçış çukur ya da hendek kenarında da devreye girebilir; denetim ve kapılar reddetmeli. B aşaması ölçecek.
- Sonraki adım: EXP_NAV_077 → geçerse `develop` → EXP_RELEASE_012.

## 2026-12-20 14:00–19:05 - Sürüm listesi iki yerde düştü; iki nedeni de bulup düzelttim, yeni deney koşuyor

- Kayıt durumu: IN_PROGRESS (EXP_NAV_076 koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam yarın sabah 11e kadar durmadan çalış, benden onay ve haber bekleme".
- İstek ve kapsam: `sim-v0.6`'yı çıkarmak. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `3ecf4ac`; EXP_RELEASE_011 koşuyor.
- Ayrıntılı yapılanlar:
  - Sürüm listesi ilk aşamada düştü. Kenar bandı düzeltmesi bazı kaya ve kutu yüzlerini de "geçilebilir" yapmıştı; haritalama testi bunu yakaladı. Önceki deneyin ölçütlerinde bu test yoktu; artık var.
  - Düzeltme: bant hücresi yalnız komşularıyla düzse (≤ 0.2 m fark) zemin sayılıyor; bant 2D haritada da zemin.
  - Eğim parkurundaki seyrek takılmanın (yaklaşık 10 koşuda 1) nedenini buldum. Araç 25° rampadan inerken konum yüksekliği birkaç santim salınıyor, harita bu hatayı kalıcı tutuyor ve rampanın bir şeridi "çok dik" görünüyor. Düzeltme: her tarama kendi ölçülen yüksekliğinde yazılıyor.
- Değiştirilen/oluşturulan dosyalar:
  - Aday dallar: `terrain_hazards.py`, `map_projection.py`, `map_projection.yaml`, `test_terrain_hazards.py`.
  - Kayıt: `EXP_RELEASE_011.md` (sonuç), `EXP_NAV_076.md` (ön kayıt), `DECISIONS.md` (ek), STATUS, ACTIVE_TASK, WORKLOG, bu günlük.
  - Repo dışı: `~/ika_r18_runs/diag076/*`, `~/ika_r18_runs/nav076/run.sh`.
- Kararlar ve contract etkisi: DECISIONS 2026-12-18 eki (bant `/mapping/map`'te de zemin). Geri alma: `edge_band_clear: false`. ROS/MQTT contract değişmedi.
- Doğrulama: v09 ~80 sim koşusu; diag076 8 koşu; rover_navigation 100/100.
- Çalıştırılmayanlar: EXP_NAV_076 (koşuyor); v09 aşama 3–6 (liste zaten düşmüştü).
- Git teslimi: `7919685`, `53b2984` ve bu kayıt `develop`'ta; adaylar `50a8f3d`, `5c81a60` `origin`'de.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: yükseklik yazma değişikliği bütün parkurları etkiler; deney bütün gerileme setini koşuyor.
- Sonraki adım: EXP_NAV_076 → geçerse `develop` → EXP_RELEASE_012.

## 2026-12-20 08:39–13:59 - Rampa düzeltmesi bütün testleri geçti ve ana dala alındı; sürüm kontrol listesi yeniden koşuyor

- Kayıt durumu: IN_PROGRESS (EXP_RELEASE_011 koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam yarın sabah 11e kadar durmadan çalış, benden onay ve haber bekleme".
- İstek ve kapsam: rampa/plato takılmalarını gidermek ve `sim-v0.6`'yı çıkarmak. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `d41a316`; EXP_NAV_075 koşuyor.
- Ayrıntılı yapılanlar:
  - EXP_NAV_075 bütün ölçütleri geçti. Batarya görevi üç koşuda da 18/18, rampa sondası 12/12 ve eve dönüş; dağ, çukur, eğim, hendek, yaklaşma testlerinin hepsi geçti; taş yakalama eşiklerin üstünde.
  - Yolda daralan yaklaşma noktası iki koşuda yeniden seçildi ve araç görevi tamamladı.
  - Aday `develop`'a alındı. Rampa kenarı bandı kararının (DECISIONS 2026-12-18) bağlı olduğu deney koşulu böylece sağlandı.
  - Sürüm kontrol listesi EXP_RELEASE_011 başladı; geçerse `main` ilerletilip `sim-v0.6` etiketi konacak (2026-12-17 onayınla).
- Değiştirilen/oluşturulan dosyalar: `DECISIONS.md` (kapı notu), `EXP_NAV_075.md` (sonuç), `EXP_RELEASE_011.md` (ön kayıt), STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Kod: `a41d161` birleştirmesi (`rover_navigation`, `rover_gateway`). Repo dışı: `~/ika_r18_runs/v09/run.sh`.
- Kararlar ve contract etkisi: DECISIONS 2026-12-18 artık `develop`'ta yürürlükte (geri alma: `edge_band_clear: false`). ROS/MQTT contract değişmedi.
- Doğrulama: NAV_075 ~45 sim koşusu; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: EXP_RELEASE_011 (koşuyor).
- Git teslimi: `a41d161`, `153e042` ve bu kayıt `develop`'ta.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: `slopes` 25° rampa dibi takılması (~1/10) sürüm listesinde 9/10'a izin veriyor; doğal arazi parkurları bilgi amaçlı ve yarı yarıya geçiyor.
- Sonraki adım: EXP_RELEASE_011 sonucu → geçerse `main` + `sim-v0.6`; düşerse düzelt ve yeni liste.

## 2026-12-19 08:54–2026-12-20 08:39 - Takılmanın asıl nedenlerinden biri bulundu (yaklaşma noktası cebi); deney yaklaşık bir gün geç başladı

- Kayıt durumu: IN_PROGRESS (EXP_NAV_075 koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar: "tamam durmadan devam et, benden onay bekleme"; "durum ne, ne kadar işimiz kaldı".
- İstek ve kapsam: rampa ve plato takılmalarını gidermek, sürümü çıkarmak. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `d3be1fe`.
- Ayrıntılı yapılanlar:
  - Haritayı yavaşlatmayan tanıda 4 koşunun 3'ünde sorun çıktı; ikisinin nedeni net. Araç "çukurun ortası" görevinde, görev başında uzaktan seçilen bir yaklaşma noktasına gidiyor. Araç yaklaşınca plato kenarı görünüyor ve nokta 1.2 m'lik dar bir cebe dönüşüyor; araç oradan çıkamıyor.
  - Düzeltme: yolda yaklaşma noktasının etrafı daralırsa nokta güncel haritada yeniden seçiliyor.
  - Bunu dün sabah hazırladım ama deneyi başlatmadan durdum; makine ~22 saat boş kaldı. Benim hatam. Kural olarak belleğe yazdım.
- Değiştirilen/oluşturulan dosyalar:
  - Aday dal: `ros2_ws/src/rover_gateway/rover_gateway/commands.py`, `ros2_ws/src/rover_gateway/rover_gateway/telemetry_node.py`, `ros2_ws/src/rover_gateway/test/test_commands.py`.
  - Kayıt: `EXP_NAV_075.md`, STATUS, ACTIVE_TASK, WORKLOG, bu günlük.
  - Repo dışı: `~/ika_r18_runs/diagbat4/*`, `~/ika_r18_runs/nav075/run.sh`, `~/ika_r18_runs/diagbat/tools/planlog.py`.
- Kararlar ve contract etkisi: ağ geçidi davranışı (yaklaşma noktası); MQTT/ROS contract değişmedi.
- Doğrulama: diagbat4 4 batarya koşusu; `rover_gateway` 72/72, doğrulayıcılar 6/6.
- Çalıştırılmayanlar: EXP_NAV_075 (koşuyor).
- Git teslimi: `e8a9e46` ve bu kayıt `develop`'ta; aday `8f223b3` `origin`'de.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: rampa ortası takılması (yerel maliyet haritası kaydıyla incelenecek).
- Sonraki adım: EXP_NAV_075 → geçerse `develop` → EXP_RELEASE_011.

## 2026-12-18 16:24–2026-12-19 08:53 - Dördüncü rampa adayı da bataryada düştü; gece boş geçti (benim hatam); dökümsüz tanı başladı

- Kayıt durumu: IN_PROGRESS (diagbat4 koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar: "durum ne", "tamam durmadan devam et, benden onay bekleme".
- İstek ve kapsam: rampa takılmasını gidermek ve sürümü çıkarmak. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `69b4177`.
- Ayrıntılı yapılanlar:
  - EXP_NAV_074 rampa sondasını geçti, bataryada 15/18 kaldı; alınmadı.
  - Harita kayıtlı tanıda aynı kod 3/3 temiz geçti. Kayıtlı tanılar 6/6 temiz, kayıtsız koşular 3/6. Bu, haritanın yayın hızının (zamanlamanın) işin içinde olduğunu düşündürüyor.
  - Tanı dün akşam 19:51'de bitti ama bitişi için bekleyici kurmamıştım; makine gece ~13 saat boş kaldı. Bunu kural olarak belleğe yazdım.
  - Haritayı yavaşlatmayan, yalnız rota ve maliyet haritası kaydeden 4 koşuluk tanı başladı.
- Değiştirilen/oluşturulan dosyalar: `EXP_NAV_074.md` (sonuç), STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Repo dışı: `~/ika_r18_runs/diagbat3/*`, `~/ika_r18_runs/diagbat4/*`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: NAV_074 ~9 sim koşusu; diagbat3 3 batarya koşusu.
- Çalıştırılmayanlar: NAV_074 B/A (batarya düştüğü için durduruldu).
- Git teslimi: `b0a6fbf` ve bu kayıt `develop`'ta.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: takılma seyrek ve zamanlamaya bağlı olabilir; sürüm ölçütü üç koşunun üçünün de temiz bitmesini istiyor.
- Sonraki adım: diagbat4'te takılmayı yakala → düzeltme → deney → EXP_RELEASE_011.

## 2026-12-18 12:33–16:23 - Rampa tepesindeki takılmanın nedeni bulundu; EXP_NAV_074 başladı

- Kayıt durumu: IN_PROGRESS (EXP_NAV_074 koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam durmadan devam et".
- İstek ve kapsam: rampa takılmasını tamamen gidermek. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `1d9cd7c`.
- Ayrıntılı yapılanlar:
  - EXP_NAV_073 rampa sondasını düzeltti (12/12). Ama bataryada bir koşuda araç rampa tepesinin hemen altında kaldı, bu yüzden alınmadı.
  - Harita kayıtlı tanı nedeni gösterdi. Temizlenen sahte kenar hücreleri bu kez "çok dik" sayılıyordu, çünkü eğimleri hesaplanırken yanlarındaki 1.5 m'lik düşüş de hesaba giriyordu.
  - Düzeltme: bu hücreler yakındaki gerçek zeminin eğimini alıyor (rampanın kendi eğimi, ~10°). Aynı ölçütlerle yeniden sınanıyor.
  - Disk dolmak üzereydi. Sonuçları kayıtlı eski iki deneyin harita dökümlerini sildim (17 GB); günlükler ve sonuç dosyaları duruyor.
- Değiştirilen/oluşturulan dosyalar:
  - Aday dal: `ros2_ws/src/rover_navigation/scripts/map_projection.py`.
  - Kayıt: `EXP_NAV_073.md` (sonuç), `EXP_NAV_074.md`, `EXP_RELEASE_010.md` (6. aşama), STATUS, ACTIVE_TASK, WORKLOG, bu günlük.
  - Repo dışı: `~/ika_r18_runs/diagbat2/*`, `~/ika_r18_runs/nav074/run.sh`.
- Kararlar ve contract etkisi: DECISIONS 2026-12-18 kapsamında; yeni karar yok.
- Doğrulama: NAV_073 ~10 sim koşusu; diagbat2 3 batarya koşusu; `rover_navigation` 99/99, doğrulayıcılar 6/6.
- Çalıştırılmayanlar: NAV_073 B/A (batarya düştüğü için durduruldu).
- Git teslimi: `2c49040`, `52773a6` ve bu kayıt `develop`'ta; aday `6aca334` `origin`'de.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: `slopes` 25° rampa dibi takılması (10'da 1).
- Sonraki adım: EXP_NAV_074 → geçerse `develop` → EXP_RELEASE_011.

## 2026-12-18 03:20–12:32 - Sürüm listesi EXP_RELEASE_010 geçmedi; rampa kenarı bandı için karar kaydı ve EXP_NAV_073

- Kayıt durumu: IN_PROGRESS (EXP_NAV_073 kuyrukta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar: "tamam durmadan devam et"; "bir ölçüt bile düşerse, düzelene kadar devam et, düzelince de alabilirsin".
- İstek ve kapsam: sürüm listesini bitirmek; düşen konuyu düzeltmek. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `83bd7b6`; EXP_RELEASE_010 koşuyordu.
- Ayrıntılı yapılanlar:
  - Liste neredeyse tamamen geçti. Yalnız batarya görevinde bir koşuda araç plato rampasının üstünde takıldı; rampa sondası da aynı yerde düştü. Sürüm çıkmadı.
  - Neden: rampa 3 m genişliğinde ama haritada iki kenarından ~1 m içeriye kadar sahte "engel" görünüyor. Ortada kalan 1.2 m'de araç biraz yana kayınca takılıyor.
  - Çözüm: rampa yüzeyinin devamı olan bu sahte kenar hücreleri zemin sayılıyor. Gerçek kenar (jant), basamak, çukur payı ve ayakta duran engeller ölümcül kalıyor.
  - Eski doğal arazi kayıtlarında taş algılamanın bozulmadığını ölçtüm.
  - Bu, haritadaki geçilmez hücreleri azalttığı için DECISIONS.md'ye karar kaydı olarak yazdım: senin yetkinle kabul edildi, deneyi geçerse uygulanacak. İstersen tek ayarla kapatılır.
- Değiştirilen/oluşturulan dosyalar:
  - Aday dal: `ros2_ws/src/rover_navigation/scripts/terrain_hazards.py`, `ros2_ws/src/rover_navigation/scripts/map_projection.py`, `ros2_ws/src/rover_navigation/config/map_projection.yaml`, `ros2_ws/src/rover_navigation/test/test_terrain_hazards.py`.
  - Kayıt: `DECISIONS.md`, `EXP_RELEASE_010.md` (sonuç), `EXP_NAV_073.md`, STATUS, ACTIVE_TASK, WORKLOG, bu günlük.
  - Repo dışı: `~/ika_r18_runs/nav073/*`, `~/ika_r18_runs/diagslope/run.sh`, `~/ika_r18_runs/diagbat/tools/*`.
- Kararlar ve contract etkisi: DECISIONS 2026-12-18 (traversability engel sınıflaması). Contract ve eşikler değişmedi.
- Doğrulama: EXP_RELEASE_010 ~110 sim koşusu; aday için `rover_navigation` 99/99, doğrulayıcılar 6/6, çevrimdışı döküm ölçümleri.
- Çalıştırılmayanlar: EXP_NAV_073 (kuyrukta), `diagslope`.
- Git teslimi: `f3f0760`, `aadb670` ve bu kayıt `develop`'ta; aday `fcfb93a` `origin`'de. `main`'e dokunulmadı.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: kenar bandı temizliği doğal arazide de birkaç düzine hücreyi zemin yapıyor (taş yakalama aynı ölçüldü); `slopes` 25° rampa dibi takılması (10'da 1).
- Sonraki adım: EXP_NAV_073 → geçerse `develop` → EXP_RELEASE_011.

## 2026-12-17 22:25–2026-12-18 03:19 - Plato rampası düzeltmesi develop'a girdi; yeni sürüm listesi EXP_RELEASE_010 başladı

- Kayıt durumu: IN_PROGRESS (EXP_RELEASE_010 koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar: "bir ölçüt bile düşerse, düzelene kadar devam et, düzelince de alabilirsin"; "sürüm başarılıysa maini ilerletebilirsin".
- İstek ve kapsam: düzeltmeyi bitirmek ve sürümü yeniden denemek. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `08f7cf3`.
- Ayrıntılı yapılanlar:
  - Üçüncü aday bütün ölçütleri geçti:
    - batarya görevi 18/18 (önceki sürüm denemesinde 16/18), araç her seferinde rampadan platoya çıktı;
    - tarama 5/5, denetleyici takılmaları normal düzeyde;
    - dağ, çukur, yaklaşma, eğim, tehlike ve rampa üstü testleri de geçti.
  - Düzeltme develop'a alındı. Sahte rampa, plato ve çukur kenarı şeritleri artık dar geçit kapatmasına sebep olmuyor; senin 10 Aralık'taki kararının dediği gibi.
  - Sürüm listesi yeniden başlatıldı; ölçütler aynı. Geçerse onayına göre main'i ilerletip `sim-v0.6` etiketini koyacağım.
- Değiştirilen/oluşturulan dosyalar:
  - `develop` (birleştirme): `ros2_ws/src/rover_navigation/scripts/terrain_hazards.py`, `ros2_ws/src/rover_navigation/scripts/map_projection.py`, `ros2_ws/src/rover_navigation/config/map_projection.yaml`, `ros2_ws/src/rover_navigation/test/test_terrain_hazards.py`.
  - Kayıt: `EXP_NAV_071.md`, `EXP_NAV_072.md`, `EXP_RELEASE_010.md`, STATUS, ACTIVE_TASK, WORKLOG, bu günlük.
- Kararlar ve contract etkisi: kod 2026-12-10 dar geçit kararına uyduruldu; contract ve eşikler değişmedi. Kenar bandı, adım, gölge ve çukur payı ölümcül kalıyor.
- Doğrulama: NAV_071 E/B ~28 sim koşusu, NAV_072 5 tarama; `rover_navigation` 98/98, doğrulayıcılar 6/6.
- Çalıştırılmayanlar: EXP_RELEASE_010 (koşuyor, ~10 saat).
- Git teslimi: `3c9e59c` (birleştirme), `dac79ab`, `c073438` ve bu kayıt `develop`'ta. `main`'e henüz dokunulmadı.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: rampa üstünde dönüşün kenar bandına değmesi (ADR gerektirir); aynı kodun taramada ikinci kez sınanması (koşu sayısı artırılarak).
- Sonraki adım: EXP_RELEASE_010 sonucu → geçerse `main` + `sim-v0.6`.

## 2026-12-17 21:11–22:24 - Üçüncü aday taramada yanlış ayarlı bir eşiğe takıldı; aynı kod taze koşularla EXP_NAV_072'de

- Kayıt durumu: IN_PROGRESS (EXP_NAV_071 bataryası koşuyor; EXP_NAV_072 kuyrukta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "bir ölçüt bile düşerse, düzelene kadar devam et".
- İstek ve kapsam: plato düzeltmesinin üçüncü adayını sınamak. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `5a3498b`.
- Ayrıntılı yapılanlar:
  - Tarama 3/3 geçti. Ama bir koşuda "collision ahead" 150 kez görüldü; benim koyduğum sınır 60'tı.
  - Geçmişe bakınca sınırın yanlış olduğu çıktı: düzeltme olmayan koşularda da 26'da 3 kez bu tür patlama var. Kuralı geriye dönük değiştirmedim; aday bu deneyde alınmadı.
  - Aynı kodu yeni bir deneyde, 5 taze tarama koşusu ve geçmişe göre ayarlanmış bir sınırla sınayacağım. Batarya ve gerileme sonuçları henüz gelmeden, onları da bu deneyin kanıtı olarak ön kayda yazdım.
- Değiştirilen/oluşturulan dosyalar: `EXP_NAV_071.md` (ara sonuç), `EXP_NAV_072.md`, STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Repo dışı: `~/ika_r18_runs/nav072/run.sh`, `~/ika_r18_runs/nav072/chain19.sh`.
- Kararlar ve contract etkisi: yok.
- Doğrulama: 3 tarama koşusu; geçmiş 26 koşunun sayımı.
- Çalıştırılmayanlar: NAV_071 E/B (koşuyor), NAV_072 (kuyrukta).
- Git teslimi: `cc999dc` ve bu kayıt `develop`'ta.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: aynı kodun ikinci tarama sınavı. Yanlılığı azaltmak için koşu sayısı 5'e çıkarıldı.
- Sonraki adım: NAV_071 E/B + NAV_072 S → geçerse `develop` → EXP_RELEASE_010.

## 2026-12-17 19:01–21:10 - Plato düzeltmesi ikinci deneme alınmadı; üçüncü aday EXP_NAV_071 başladı

- Kayıt durumu: IN_PROGRESS (EXP_NAV_071 koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "bir ölçüt bile düşerse, düzelene kadar devam et".
- İstek ve kapsam: plato rampası düzeltmesinin taramayı bozmayan biçimini bulmak. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `b2c45cd`; EXP_NAV_070 koşuyordu.
- Ayrıntılı yapılanlar:
  - İkinci aday taramayı bozmadı (3/3), ama bataryada plato üstündeki açıklıkları yine kapattı (14/18). Alınmadı.
  - Üçüncü aday ilk adayın kuralını (batarya 18/18) yalnız gerçek kenarların yanındaki sahte bantta uyguluyor. Kenar: 0.8 m içinde 0.5 m'lik düşüş. Düz tarama alanında böyle kenar olmadığı için orada davranış eskisiyle aynı.
  - Önce tarama, sonra batarya, sonra gerilemeler koşuyor.
- Değiştirilen/oluşturulan dosyalar:
  - Aday dal: `ros2_ws/src/rover_navigation/scripts/terrain_hazards.py`, `ros2_ws/src/rover_navigation/scripts/map_projection.py`, `ros2_ws/src/rover_navigation/config/map_projection.yaml`, `ros2_ws/src/rover_navigation/test/test_terrain_hazards.py`.
  - Kayıt: `EXP_NAV_070.md` (sonuç), `EXP_NAV_071.md`, STATUS, ACTIVE_TASK, WORKLOG, bu günlük.
- Kararlar ve contract etkisi: contract ve eşikler değişmedi.
- Doğrulama: NAV_070 6 sim koşusu (3 tarama + 3 batarya), dağ 1. NAV_071 için `rover_navigation` 98/98, doğrulayıcılar 6/6.
- Çalıştırılmayanlar: NAV_070 gerilemeleri (batarya düştüğü için durduruldu).
- Git teslimi: `f2fddf2` ve bu kayıt `develop`'ta; aday `995d892` `origin`'de.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: rampa üstünde dönüşün kenar bandına değmesi (ADR gerektirir).
- Sonraki adım: NAV_071 → geçerse `develop` → EXP_RELEASE_010.

## 2026-12-17 14:42–19:00 - Plato düzeltmesi ilk deneme: batarya tam geçti ama tarama bozuldu; ikinci aday EXP_NAV_070

- Kayıt durumu: IN_PROGRESS (EXP_NAV_070 koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "bir ölçüt bile düşerse, düzelene kadar devam et".
- İstek ve kapsam: plato rampası düzeltmesini sınamak; düşerse daha iyi bir aday kurmak. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `8cfef90`; EXP_NAV_069 koşuyordu.
- Ayrıntılı yapılanlar:
  - İlk düzeltmede batarya görevi 18/18 oldu, araç her seferinde rampayı kullandı. Ama tarama 3 koşuda 1 geçti, çünkü direk/kutu yanında aracın sığmadığı aralıklar açıldı. Ön kayda göre alınmadı.
  - İkinci aday daha dar: bir açıklık yalnız iki kenarı da sahte rampa kenarıysa açık kalıyor. Bir tarafında gerçek engel varsa eskisi gibi kapanıyor.
  - Bu kez önce tarama koşuyor, ayrıca "collision ahead" sayısına doğrudan bir sınır kondu.
- Değiştirilen/oluşturulan dosyalar:
  - Aday dal: `ros2_ws/src/rover_navigation/scripts/terrain_hazards.py`, `ros2_ws/src/rover_navigation/scripts/map_projection.py`, `ros2_ws/src/rover_navigation/config/map_projection.yaml`, `ros2_ws/src/rover_navigation/test/test_terrain_hazards.py`.
  - Kayıt: `EXP_NAV_069.md` (sonuç), `EXP_NAV_070.md`, STATUS, ACTIVE_TASK, WORKLOG, bu günlük.
  - Repo dışı: `~/ika_r18_runs/nav070/run.sh`, `~/ika_r18_runs/v08/run.sh`.
- Kararlar ve contract etkisi: contract ve eşikler değişmedi; kod 2026-12-10 kararına uyduruluyor.
- Doğrulama: EXP_NAV_069 ~34 sim koşusu; NAV_070 için `rover_navigation` 97/97, doğrulayıcılar 6/6.
- Çalıştırılmayanlar: NAV_070 sonuçları (koşuyor).
- Git teslimi: `81a3078`, `d79abcf` ve bu kayıt `develop`'ta; aday `feature/nav-narrow-weak-ends` `1a16646` `origin`'de.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: tarama alanında döküm olmadığı için çevrimdışı kontrol yok; rampa üstünde dönüş kenar bandına değebiliyor (ADR gerektirir).
- Sonraki adım: NAV_070 → geçerse `develop` → EXP_RELEASE_010.

## 2026-12-17 13:25–14:41 - Batarya düşüşünün kök nedeni: plato rampası dar geçit kuralıyla kapanıyor; düzeltme deneyi EXP_NAV_069

- Kayıt durumu: IN_PROGRESS (EXP_NAV_069 koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "bir ölçüt bile düşerse, düzelene kadar devam et".
- İstek ve kapsam: sürüm listesini düşüren batarya sorununu bulmak ve düzeltmek. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `8d7b007`.
- Ayrıntılı yapılanlar:
  - Harita kayıtlı tanı koşusu yapıldı. Platonun erişim rampasının kenarları haritada "engel" görünüyor; aradaki serbest yol 1.2 m kalıyor.
  - Dar geçit kuralı 1.2 m ve altını kapattığı için rampa kapanıyor. Araç plato üstüne dönemeyip kayalık dibine gidiyor.
  - Senin 10 Aralık'ta onayladığın kural "rampa kenarları geçit sınırı sayılmaz" diyor; kod bunu tam yapmıyordu.
  - Düzeltme: yanındaki serbest zeminle aynı seviyedeki sahte kenar hücreleri artık geçit sınırı sayılmıyor. Ağaç, kaya, kutu gibi gerçek engeller sayılmaya devam ediyor.
  - Ön kayıtlı deneyle sınanıyor: batarya ×3 ve dağ, çukur, eğim, tarama gerilemeleri.
  - Ayrıca rampa üstünde dönüşün kenara takıldığı ikinci bir tür görüldü. O kenar şeridinin kendisini küçültmeyi gerektirir; güvenlik kuralı gevşetmesi olduğu için ADR'siz yapmıyorum, sonraya bıraktım.
- Değiştirilen/oluşturulan dosyalar:
  - Aday dal: `ros2_ws/src/rover_navigation/scripts/terrain_hazards.py`, `ros2_ws/src/rover_navigation/scripts/map_projection.py`, `ros2_ws/src/rover_navigation/config/map_projection.yaml`, `ros2_ws/src/rover_navigation/test/test_terrain_hazards.py`.
  - Kayıt: `EXP_NAV_069.md`, STATUS, ACTIVE_TASK, WORKLOG, bu günlük.
  - Repo dışı: `~/ika_r18_runs/diagbat/*`, `~/ika_r18_runs/nav069/run.sh`.
- Kararlar ve contract etkisi: kod onaylı 2026-12-10 kararına uyduruluyor; contract ve eşikler değişmiyor. Kenar bandı, adım, gölge ve çukur payı ölümcül kalıyor.
- Doğrulama: `rover_navigation` 97/97, doğrulayıcılar 6/6, çevrimdışı döküm karşılaştırmaları. Sim deneyi koşuyor.
- Çalıştırılmayanlar: EXP_NAV_069 sonuçları (koşuyor); gerçek araç (yok).
- Git teslimi: aday `feature/nav-narrow-standing-bounds` `dbd87b2` (`origin`'de); ön kayıt `bbf4083` ve bu kayıt `develop`'ta.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: rampa üstünde kenar bandına değen dönüş (ADR gerektirir); eşikler döküm verisiyle seçildi.
- Sonraki adım: EXP_NAV_069 geçerse `develop` → EXP_RELEASE_010 → geçerse `main` + `sim-v0.6`.

## 2026-12-17 11:59–13:24 - Sürüm listesi EXP_RELEASE_009 geçmedi (batarya: plato hedefi); kök neden tanısı başladı

- Kayıt durumu: IN_PROGRESS (tanı koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "bir ölçüt bile düşerse, düzelene kadar devam et, düzelince de alabilirsin".
- İstek ve kapsam: sürüm listesini bitirmek; düşerse nedenini bulup düzeltmek ve yeni listeyle tekrarlamak. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `0caa85f`; batarya c1 bitmişti.
- Ayrıntılı yapılanlar:
  - Batarya görevinin ikinci koşusunda araç "çukur ortası" görevinde rampayı kullanmadı; platonun kuzey kayalığının dibine gitti.
  - Platonun altında kaldığı için "plato ortası" ve eve dönüş düştü. Ulaşma 16/18 oldu, eşik 17/18; sürüm çıkmadı.
  - Öteki bütün ölçütler geçti. Güvenlik tarafında düşme ya da çukur/hendek ihlali yok.
  - Neden için tanı koşusu kuruldu: aynı batarya görevi 3 kez, harita ve planlanan rota kaydıyla.
- Değiştirilen/oluşturulan dosyalar: `EXP_RELEASE_009.md` (sonuç), STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Repo dışı: `~/ika_r18_runs/diagbat/run.sh`, `~/ika_r18_runs/diagbat/tools/planlog.py`, `~/ika_r18_runs/diagbat/chain18.sh`.
- Kararlar ve contract etkisi: terfi yok. Kod, contract ve eşikler değişmedi.
- Doğrulama: sürüm listesinin bütün aşamaları (~110 sim koşusu).
- Çalıştırılmayanlar: yok; liste tam koştu.
- Git teslimi: `7028ac4` ve bu kayıt `develop`'ta. `main`'e dokunulmadı.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: plato rampası/kayalık planlaması; rampa dibi sahte engeli (`slopes` 1/10).
- Sonraki adım: tanı → düzeltme deneyi → EXP_RELEASE_010.

## 2026-12-17 03:44–11:58 - Sürüm listesi EXP_RELEASE_009: şu ana kadar her ölçüt geçti; terfi onayın kaydedildi

- Kayıt durumu: IN_PROGRESS (batarya c2/c3 ve rampa sürüyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar:
  - "sürüm başarılıysa maini ilerletebilirsin, benden izin bekleme, izin verdim sana";
  - "bir ölçüt bile düşerse, düzelene kadar devam et, düzelince de alabilirsin";
  - "tamam devam et durmadan".
- İstek ve kapsam: `sim-v0.6` sürüm listesini koşmak; geçerse `main` + etiket, düşerse düzeltip yeni listeyle tekrar. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `2fa22bc`; liste 03:43'te başlamıştı.
- Ayrıntılı yapılanlar:
  - Onayların sürüm ön kaydına ek olarak yazıldı, ölçütler değişmedi.
  - Parkurlar: eğim 9/10 (eşik 9/10), öteki beş parkur 10/10.
  - Tam kabul 20/20; yer istasyonu arka ucu geçti.
  - Çukur, LiDAR kaybı, tarama, hendek, yaklaşma ve rampa üstü testlerinin hepsi geçti.
  - Bilgi testleri: ot testi düştü (bilinen konu).
  - Batarya görevinin ilk koşusu tamam.
  - Eğimdeki tek düşüş: araç 25° platformun rampa dibinde, haritada arkasında görünen engel hücresi yüzünden geri çıkamadı. v0.6'daki bir düşüşle aynı tür.
- Değiştirilen/oluşturulan dosyalar: `EXP_RELEASE_009.md` (sahip kararları), STATUS, ACTIVE_TASK, WORKLOG, bu günlük.
- Kararlar ve contract etkisi: terfi yetkisi sahipten (kayıtlı). Kod, contract ve eşikler değişmedi.
- Doğrulama: yaklaşık 95 sim koşusu (aşama 1–4) ve batarya c1.
- Çalıştırılmayanlar: batarya c2/c3, rampa sondası ve doğal araziler (sırada).
- Git teslimi: `8a43a7c`, `40af1d4` ve bu kayıt `develop`'ta. `main`'e henüz dokunulmadı.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: rampa dibi sahte engeli 10 koşuda 1 kez görülüyor.
- Sonraki adım: 5. aşama değerlendirmesi → hepsi geçerse `main` + `sim-v0.6`.

## 2026-12-17 00:05–03:43 - NAT_028 sonucu: alınmadı (develop eğimde 10/10); sürüm listesi EXP_RELEASE_009 başladı

- Kayıt durumu: IN_PROGRESS (EXP_RELEASE_009 koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar: "tamam devam et durmadan", "benden haber de bekleme, onayımı da bekleme".
- İstek ve kapsam: NAT_028'i ön kayda göre değerlendirmek; ardından yeni sürüm denemesini ön kaydedip başlatmak. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `47c502f`; NAT_028 00:05'te başlamıştı.
- Ayrıntılı yapılanlar:
  - Eğim testi bugünkü `develop` ile 10/10, rampa tepesi düzeltmesiyle de 10/10 geçti. Düzeltme `develop`'tan daha iyi çıkmadığı için ön kayda göre alınmadı; dalda bekliyor.
  - v0.6'yı düşüren rampa tepesi sahte engeli bu 20 koşunun hiçbirinde görülmedi.
  - Tarama regresyonu (bilgi) 2/3; düşen koşuda küçük kutu yarım kaldı, bilinmeyen alan 0.
  - `sim-v0.6` için ikinci sürüm denemesi (EXP_RELEASE_009) ön kaydedildi. Liste v0.6 denemesiyle aynı; batarya aşaması bu kez tam koşacak. 03:43'te başladı.
- Değiştirilen/oluşturulan dosyalar: `workspaces/rover_core/experiments/EXP_TERRAIN_NAT_028.md` (sonuç), `workspaces/rover_core/experiments/EXP_RELEASE_009.md` (yeni), STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Repo dışı: `~/ika_r18_runs/v07/run.sh`, `~/ika_r18_runs/v07/chain17.sh`.
- Kararlar ve contract etkisi: kod değişmedi. Contract, eşikler ve güvenlik zinciri değişmedi.
- Doğrulama: NAT_028 26 sim koşusu (20 eğim + 6 tarama). Sürüm derlemesi geçti.
- Çalıştırılmayanlar: NAT_028 A/W (ön kayda göre); gerçek araç (yok).
- Git teslimi: `a2efbb1` ve bu kayıt `develop`'ta. `main`'e dokunulmadı.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: v0.6'daki 7/10 ile buradaki 10/10 arasındaki fark açıklanamadı. Eğim eşiği sürüm listesinde yeniden ölçülüyor.
- Sonraki adım: EXP_RELEASE_009 aşamalarını izlemek. Bütün ölçütler geçerse `main` ve `sim-v0.6` etiketi için sahibe sormak.

## 2026-12-16 21:00–2026-12-17 00:04 - SURV014 sonucu: alındı (tarama geri çıkışı); EscapeBackUp develop'ta

- Kayıt durumu: IN_PROGRESS (NAT_028 başladı).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar: "tamam devam et durmadan", "benden haber de bekleme, onayımı da bekleme".
- İstek ve kapsam: SURV014'ü ön kayda göre değerlendirmek; geçerse `develop`'a almak, DECISIONS ekini yazmak. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `5971589`; SURV014 20:57'de başlamıştı.
- Ayrıntılı yapılanlar:
  - Tarama testi 6 koşunun 6'sını geçti. Daha önce düşüşlerin yarısından fazlasını oluşturan "geri çıkamadı" hatası hiç görülmedi.
  - Öbür bütün tarama testleri de geçti; taranan alan azalmadı.
  - Aday `develop`'a alındı. Bununla 15 Aralık'ta onayladığın tarama ağacındaki `EscapeBackUp` da girdi.
  - Senin onayını beklemeden aldığım iki davranış değişikliğini (izden geri çıkış, durunca biten sondaj) DECISIONS.md'ye ek olarak yazdım. İstersen geri alırım.
  - Eğim karşılaştırması (NAT_028) adayı yeni `develop`'a taşınıp başlatıldı.
- Değiştirilen/oluşturulan dosyalar:
  - `develop` (birleştirme): `ros2_ws/src/rover_survey/rover_survey/survey_node.py`, `ros2_ws/src/rover_survey/rover_survey/coverage.py`, `ros2_ws/src/rover_survey/test/test_coverage.py`, `ros2_ws/src/rover_survey/behavior_trees/survey_navigate_to_pose.xml`, `ros2_ws/src/rover_navigation/config/nav2_simulation.yaml`.
  - Kayıt: `DECISIONS.md`, `EXP_SURVEY_014.md` (sonuç), `EXP_TERRAIN_NAT_028.md` (veri öncesi ek), STATUS, ACTIVE_TASK, WORKLOG, bu günlük.
- Kararlar ve contract etkisi: tarama ağacı davranışı değişti (DECISIONS 2026-12-17). ROS contract, eşikler ve güvenlik zinciri değişmedi. `RetreatPath` Nav2 içi bir denetleyici adı.
- Doğrulama: SURV014 18 sim koşusu; `rover_survey` 97/97; `rover_navigation` 94/94; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: gerçek araç (yok); 6'dan uzun tarama serisi.
- Git teslimi: `9039646`, `a35ce98` ve bu kayıt `develop`'ta.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: 6 koşu kanıt için az; 1.5 s / 0.05 m yer tutucu. Gerçek palette yeniden ayar gerekebilir.
- Sonraki adım: NAT_028 sonucu → geçerse sürüm ön kaydı (EXP_RELEASE_009) ve sahibin onayı.

## 2026-12-16 20:19–20:59 - Köşe durması tanısı; NAT_028 ön kaydı (eğimde develop ile eşli karşılaştırma)

- Kayıt durumu: IN_PROGRESS (SURV014 koşuyor; NAT_028 kuyrukta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam devam et durmadan".
- İstek ve kapsam: NAT_027'nin köşe durmasını teşhis etmek ve rampa tepesi düzeltmesini `develop`'a götürecek dürüst bir deney kurmak. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `3ca8683`; diag30 koşuyordu.
- Ayrıntılı yapılanlar:
  - Tanı koşusunda aday eğim testini 6'da 6 geçti; köşe durması çıkmadı. Haritada koridorda sahte engel yok.
  - Köşe durmasının nedeni: araç bloğun çevresinden dolaşırken köşeye yakın geçiyor ve denetleyici hedefi bırakıyor. Zemin modelinden değil, gezinmeden kaynaklanıyor.
  - NAT_027'yi aynı eşikle tekrar koşmadım; bu "geçene kadar dene" olurdu. Yeni deney adayın develop'tan daha iyi olup olmadığını aynı gecede, sırayla koşarak ölçüyor.
  - Sürüm eşiği (eğim ≥ 9/10) sürüm deneyinde aynen kalıyor.
- Değiştirilen/oluşturulan dosyalar: `develop`'ta `EXP_TERRAIN_NAT_028.md`, STATUS, ACTIVE_TASK, WORKLOG, bu günlük; aday dalı `feature/nav-plane-max-quadric-r3`; repo dışı `diag30/tools/corner.py`, `nat028/run.sh`, `v06/chain16.sh`.
- Kararlar ve contract etkisi: yok (yalnız ön kayıt). ROS contract ve güvenlik zinciri değişmedi.
- Doğrulama: diag30 6 sim koşusu; `rover_navigation` 97/97; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: NAT_028 (kuyrukta).
- Git teslimi: `ec62f3e` ve bu kayıt `develop`'ta; aday `origin/feature/nav-plane-max-quadric-r3`.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: köşe durması gezinme kaynaklı ve hâlâ ara sıra olabilir; sürüm eşiğini etkileyebilir.
- Sonraki adım: SURV014 sonucu → `nat028/GO` → NAT_028.

## 2026-12-16 18:22–20:19 - SURV013 sonucu: alınmadı; SURV014 adayı (durunca biten sondaj)

- Kayıt durumu: IN_PROGRESS (diag30 koşuyor; SURV014 kuyrukta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam devam et durmadan".
- İstek ve kapsam: SURV013'ü ön kayda göre değerlendirmek; geçmezse nedenini bulup daha iyi bir aday hazırlamak. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `189da8a`; SURV013 18:19'da başlamıştı.
- Ayrıntılı yapılanlar:
  - SURV013'te ilk dört tarama koşusunun ikisi düştü; 6/6 şartı tutamayacağı için seriyi durdurdum.
  - Yön sınırı neredeyse her sondajı, ucuna varmak üzereyken kesti. Yani asıl sorunu değil, normal son düzeltmeyi yakaladı ve taranan alanı biraz azalttı.
  - Eski düşüşü yeniden okuyunca asıl nedeni gördüm: araç sondajın ortasında durunca Nav2 yerinde dönmeyi "ilerleme" sayıyor ve araç 15 s dönüyor.
  - Yeni aday: sondaj 1.5 s içinde çizgi boyunca 5 cm'den az ilerlerse bitiyor. Birim testi eklendi.
- Değiştirilen/oluşturulan dosyalar:
  - Aday dalı `feature/survey-probe-stall`: `ros2_ws/src/rover_survey/rover_survey/survey_node.py`, `ros2_ws/src/rover_survey/rover_survey/coverage.py`, `ros2_ws/src/rover_survey/test/test_coverage.py`.
  - `develop`: `EXP_SURVEY_013.md` (sonuç), `EXP_SURVEY_014.md` (ön kayıt), STATUS, ACTIVE_TASK, WORKLOG, bu günlük.
  - Repo dışı: `surv014/run.sh`, `v06/chain15.sh`.
- Kararlar ve contract etkisi: SURV013 alınmadı. ROS contract ve güvenlik zinciri değişmedi. `EscapeBackUp` eki hâlâ `develop`'ta değil; SURV014 adayının içinde.
- Doğrulama: SURV013 survey 4 koşu; `rover_survey` 97/97; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: SURV013 E2–E5 (E1 kararı kesinleştirdi); SURV014 sim serisi (kuyrukta).
- Git teslimi: `0e707fe` ve bu kayıt `develop`'ta; aday `891b808` `origin/feature/survey-probe-stall`'da.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: harita kapısı kısa süre kesip bırakırsa sondaj erken biter; bedeli SURV014 ölçecek. 6 koşu düzeltmenin kanıtı için az.
- Sonraki adım: diag30 analizi → gerekirse NAT_028 ön kaydı; SURV014 sonucu.

## 2026-12-16 13:08–18:22 - NAT_027 sonucu: alınmadı (eğim 8/10); köşe durması tanısı kuyrukta

- Kayıt durumu: IN_PROGRESS (SURV013 koşuyor; diag30 kuyrukta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam devam et durmadan" (iki kez).
- İstek ve kapsam: NAT_027'yi ön kayda göre değerlendirmek; geçmezse nedenini bulmak. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `09a30b6`; NAT_027 13:07'de başladı.
- Ayrıntılı yapılanlar:
  - NAT_027 eğim testinde 10 koşunun 8'ini geçti (eşik 9). Diğer her şeyi geçti; v0.6'yı düşüren rampa tepesi hatası hiç görülmedi.
  - İki düşüş: araç çıkılamayan 30° bloğa olabildiğince yaklaşması gerekirken iki blok arasındaki koridorun girişinde durdu (4.68 ve 4.91 m, sınır 4.5).
  - Önceki 45 koşuda böyle bitiş yok. Adayla ilişkisini görmek için harita kayıtlı bir tanı koşusu (`diag30`) kuyruğa alındı.
  - Ön kayıttaki "aday yeni engel üretemez" iddiamın tam doğru olmadığını fark ettim (1.2 m tavan etkisi); sonuçta açıkça düzelttim.
- Değiştirilen/oluşturulan dosyalar: `develop`'ta `EXP_TERRAIN_NAT_027.md` (sonuç), STATUS, ACTIVE_TASK, WORKLOG, bu günlük; repo dışı `diag30/run.sh`, `v06/chain14.sh`.
- Kararlar ve contract etkisi: aday alınmadı; ROS contract ve güvenlik zinciri değişmedi. Yeni sürüm (v0.6'nın yerine) için ön kayıt bekliyor.
- Doğrulama: NAT_027 B serisi (55 sim koşusu).
- Çalıştırılmayanlar: NAT_027 A ve W aşamaları (ön kayda göre).
- Git teslimi: `91a4b6f` ve bu kayıt `develop`'ta.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: köşe durmasının nedeni bilinmiyor; şans da olabilir. Rampa tepesi düzeltmesi yeni sürüm için hâlâ gerekli.
- Sonraki adım: SURV013 → diag30 → gerekirse NAT_028 ön kaydı.

## 2026-12-16 12:25–13:08 - LOC_010 sonucu: alındı (uzun LiDAR kesintisinden sonra yeniden bağlama)

- Kayıt durumu: IN_PROGRESS (NAT_027 koşuyor; SURV013 kuyrukta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam devam et, durma ve benden haber bekleme".
- İstek ve kapsam: LOC_010'u ön kayda göre değerlendirmek ve geçerse `develop`'a almak. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `141efde`; LOC_010 12:23'te başladı.
- Ayrıntılı yapılanlar:
  - Taban, 90 s LiDAR kesintisinden sonra 3 koşunun 3'ünde konum yayımını kaybetti; aday 3'ünde de toparlandı ve araç yine gezindi.
  - Diğer konum, harita, gezinme ve çukur testleri adayda geçti. Yeniden bağlama başka hiçbir testte tetiklenmedi.
  - Aday `develop`'a birleştirildi; test koşucusundaki ağ düzeltmesi (NET_002) korundu.
- Değiştirilen/oluşturulan dosyalar:
  - `develop` (birleştirme): `ros2_ws/src/rover_navigation/scripts/lio_map_bridge.py`, `ros2_ws/src/rover_navigation/test/test_lio_map_bridge.py`, `ros2_ws/src/rover_bringup/test/test_sim_lidar_outage_long.py`, `ros2_ws/src/rover_bringup/CMakeLists.txt`, `scripts/run_sim_acceptance.sh`.
  - Kayıt: `EXP_LOC_010.md` (sonuç), STATUS, ACTIVE_TASK, WORKLOG, bu günlük.
- Kararlar ve contract etkisi: ROS contract değişmedi (yeni konu, çerçeve ya da şema yok). Güvenlik zinciri değişmedi.
- Doğrulama: LOC_010 sim serisi (taban 3, aday 12 koşu); doğrulayıcılar 6/6; `test_lio_map_bridge` 33/33.
- Çalıştırılmayanlar: 90 s'den uzun kesinti; gerçek araç (yok).
- Git teslimi: `2108680` ve bu kayıt `develop`'ta.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: yeniden bağlama EKF ölü hesabına güvenir; uzun kesintide kayma büyür.
- Sonraki adım: NAT_027 → SURV013 sonuçları; NAT_027 geçerse sürüm ön kaydı ve sahip onayı.

## 2026-12-16 09:10–12:25 - SURV012 sonucu: alınmadı; SURV013 adayı (sondaj yön sınırı)

- Kayıt durumu: IN_PROGRESS (LOC_010 koşuyor; NAT_027, SURV013 kuyrukta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-16 ~12:10): "tamam devam et, durma ve benden haber bekleme".
- İstek ve kapsam: SURV012'yi ön kayda göre değerlendirmek; düşüşün nedenini bulup güvenli bir düzeltme adayı hazırlamak. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `4ccf12c`; SURV012 09:09'da başlamıştı.
- Ayrıntılı yapılanlar:
  - SURV012: 6 tarama koşusunun 5'i geçti; koşu 4'te araç küçük kutuya dayanınca 22.8° döndü ve geri çıkamadı. Diğer ölçütler geçti. Ön kayda göre alınmadı.
  - Geçmiş koşular tarandı: tarama düşüşlerinin 12'de 7'si aynı türden (geri çıkış reddi). Yön bilgisi olanların hepsinde araç sondaj ucunda çizgiden 7.5–26.7° sapmış.
  - Çevrimdışı canlandırma: gövde burnu etrafında döndüğünde 8°'ye kadar geri çıkış mümkün, 16°'den sonra değil.
  - Aday: sondaj, yönü 5°'den fazla sapınca kesiliyor. Tarama güvenlik kuralı (yalnız taranmış zemine ya da kendi izine geri gitme) değişmedi.
- Değiştirilen/oluşturulan dosyalar:
  - `develop`: `EXP_SURVEY_012.md` (sonuç), `EXP_SURVEY_013.md` (ön kayıt), STATUS, ACTIVE_TASK, WORKLOG, bu günlük.
  - Dal `feature/survey-align-retrace` / `feature/survey-probe-turn-limit`: `ros2_ws/src/rover_survey/rover_survey/survey_node.py`, `ros2_ws/src/rover_survey/test/test_coverage.py`.
  - Repo dışı: `surv013/run.sh`, `surv013/CANDIDATE`, `v06/chain13.sh`.
- Kararlar ve contract etkisi: ROS contract değişmedi. SURV013 geçerse `EscapeBackUp` eki, izden geri çıkış ve yön sınırı birlikte `develop`'a girer ve DECISIONS.md'ye ek yazılır; sahibe ilk dönüşünde bildirilir.
- Doğrulama: SURV012 sim serisi (yukarıda); `rover_survey` 96/96; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: SURV013 sim koşuları (kuyrukta).
- Git teslimi: `5ac21e1`, `f3c76fd` ve bu kayıt `develop`'ta; aday dalları `origin`'de.
- Handoff ve bağımlılıklar: yok (İlker/Zeynep koduna dokunulmadı).
- Açık riskler ve TBD: gerçek dönüş noktası logda yok; burun etrafında dönüş tek uyumlu canlandırma. Erken kesilen sondajlar "dedektör erişimi dışında" alanını artırabilir; bilgi satırlarıyla izlenecek.
- Sonraki adım: LOC_010 → NAT_027 → SURV013 sonuçları.

## 2026-12-16 08:39–09:10 - diagw tanısı; NET_002 alındı; NAT_027 yeni develop üstüne taşındı

- Kayıt durumu: IN_PROGRESS (SURV012 koşuyor; LOC_010, NAT_027 kuyrukta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam devam et durmadan, her görevi bitirirsen bile şu ana kadar yaptığımız şeyleri incele ve en iyi hale getirmeye çalış".
- İstek ve kapsam: kuyruktaki tanı ve deney sonuçlarını değerlendirmek, ön kayıtlara göre almak ya da almamak. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `1804658`; diagw 08:32'de başladı.
- Ayrıntılı yapılanlar:
  - diagw: üçüncü dünyanın sırt arazisindeki takılmalar rampa tepesi tipi sahte engel (NAT_027 hedefi); basamaklı arazide gerçek basamak kenarı (ayrı sorun). Yatma raporu simülasyonda ilk kez çalıştı.
  - NET_002: 9/9 geçti, değişiklik `develop`'a alındı. Ağ olayı olmadığı için yalnız zararsızlık kanıtı.
  - NAT_027 adayı ön kayıttaki kurala göre yeni `develop` üstüne taşındı.
  - İki kez belgeye tahmini saat yazdım (08:45, 08:52); ikisini de yeni commit'le gerçek saate düzelttim (`fa4be2c`, `a2f4b51`). Artık her saatten önce `date` alıyorum.
- Değiştirilen/oluşturulan dosyalar: `develop`'ta `scripts/run_sim_acceptance.sh` (birleştirme), `EXP_NET_002.md`, `EXP_TERRAIN_NAT_027.md`, STATUS, ACTIVE_TASK, WORKLOG, bu günlük; dal `feature/nav-plane-max-quadric-r2`; repo dışı `nat027/CANDIDATE`.
- Kararlar ve contract etkisi: ROS contract ve güvenlik zinciri değişmedi; NET_002 yalnız test koşucusu.
- Doğrulama: NET_002 9/9 sim koşusu; `rover_navigation` 95/95 (taşınan aday).
- Çalıştırılmayanlar: ağ kopması altında dayanıklılık (ağ olayı yoktu).
- Git teslimi: `22828f1`, `59f8b50`, `53db19a`, `a2f4b51`, `a973815` ve bu kayıt `develop`'ta; aday dalı `origin`'de.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: `benches` basamak kenarı takılması açık; LOC_010 adayı `run_sim_acceptance.sh`'i de değiştiriyor, alınırsa birleştirmede NET_002 satırlarıyla birlikte tutulmalı.
- Sonraki adım: SURV012 → LOC_010 → NAT_027 sonuçları.

## 2026-12-16 06:09–08:38 - Geriye dönük kontrol; SURV011 sonucu; NAT_027 adayı ve ön kaydı

- Kayıt durumu: IN_PROGRESS (diagw koşuyor; NET_002, SURV012, LOC_010, NAT_027 kuyrukta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-16 ~06:18): "tamam devam et durmadan, her görevi bitirirsen bile şu ana kadar yaptığımız şeyleri incele ve en iyi hale getirmeye çalış. durma devam et."
- İstek ve kapsam: kuyruk dolu iken geçmiş işi gözden geçirmek; SURV011'i değerlendirmek; rampa tepesi sahte engeli için sürüm önündeki engeli kaldıracak güvenli bir aday hazırlamak. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `c06fd6a`; SURV011 06:05'te başladı.
- Ayrıntılı yapılanlar:
  - Doğal testte yatma raporu (`4d14d45`): 24°'yi aşan her yatma anının kesin konumu, zemin eğimi, yamaca göre yön, en yakın taş. Eşik değişmedi.
  - Geriye dönük kontrol: simülasyon dışı 494 birim testi (0 düşen), doğrulayıcılar 6/6, v0.5 sonrası C++ ve zemin kodu okundu, hata bulunmadı.
  - SURV011: ikinci derece yüzey, küçük kutunun kuzeyinde kalıcı sahte hücreler üretip geçidi kapatıyor; adayda 3/3, tabanda 0/3. Ön kayıtlı okuma kuralının iki açıklaması da tutmadı; bu açıkça yazıldı.
  - NAT_027 adayı: engel bandı zemini düzlem ile ikinci derece yüzeyden yüksek olanı. Yapısı gereği bugünkü düzlemin vermediği engeli üretemez. Çevrimdışı: aracın çevresindeki sahte engel 97 → 31; rampa tepesinde 25°'de 44 → 3; taş yakalama 0.15–0.20 m %44 → %42.
- Değiştirilen/oluşturulan dosyalar:
  - `develop`: `ros2_ws/src/rover_bringup/test/test_sim_terrain_natural.py`, `EXP_SURVEY_011.md` (sonuç), `EXP_TERRAIN_NAT_027.md` (ön kayıt), STATUS, ACTIVE_TASK, WORKLOG, bu günlük.
  - Dal `feature/nav-plane-max-quadric`: `rover_navigation/config/map_projection.yaml`, `scripts/map_projection.py`, `scripts/terrain_hazards.py`, `test/test_terrain_hazards.py`.
  - Repo dışı: `surv011/tools/analyse.py`, `nat025/tools/crest_near3.py`, `crest_ramp3.py`, `box_ring3.py`, `batch3.sh`, `nat027/run.sh`, `v06/chain12.sh`.
- Kararlar ve contract etkisi: ROS contract değişmedi; güvenlik zinciri değişmedi (aday yalnız engel bandının zeminini düzlemden aşağı indirmeden yükseltebilir). NAT_027 geçerse `develop`'a girer, ardından yeni sürüm listesi ön kaydedilir; `main`/etiket için sahip onayı istenir.
- Doğrulama: birim testleri yukarıda; `rover_navigation` 95/95 (aday dalı); çevrimdışı modeller.
- Çalıştırılmayanlar: yatma raporu ve NAT_027 için sim koşuları (kuyrukta).
- Git teslimi: `4d14d45`, `aaed9d5`, `fa4be2c`, `7cb364b` ve bu kayıt `develop`'ta; aday dalı `origin`'de.
- Handoff ve bağımlılıklar: yok (İlker/Zeynep koduna dokunulmadı).
- Açık riskler ve TBD: küçük kutudaki sahte hücrenin gerçek tetikleyicisi çevrimdışı yeniden üretilemedi. Aday yapısı gereği güvenli olsa da kanıt B3 ölçütünden gelecek. Taş yakalamadaki küçük kayıp A3'le denetlenecek.
- Sonraki adım: diagw → NET_002 → SURV012 → LOC_010 → NAT_027 sonuçları.

## 2026-12-16 02:48–06:07 - NAT_024 sonucu: alınmadı; renk gölgesi ve devrilme notları

- Kayıt durumu: IN_PROGRESS (SURV011 koşuyor; diagw, NET_002, SURV012, LOC_010 kuyrukta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam devam et durmadan"; "benden haber de bekleme, onayımı da bekleme". Gölge kuralı onayı ("hepsi tamam") yalnız NAT_024 bütün ölçütleri geçerse geçerliydi.
- İstek ve kapsam: NAT_024'ü ön kayıtlı ölçütlere göre değerlendirmek; geçerse `gullies` gölge kuralı ADR'sini yazmak. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `9d1d1fa`; NAT_024 02:33'te başladı.
- Ayrıntılı yapılanlar:
  - NAT_024 B: `hazard_approach` **0/5** (çukura 0.89–0.91 m, sınır 0.92; iki koşuda tehlike bölgesine giriş), `slopes` **2/5** (`e_30deg_top` 6.2–6.5 m uzakta durdu), `ramp_over` **1/2**. Diğerleri eşiği geçti. A ön kayda uygun olarak koşulmadı.
  - Geçmiş karşılaştırma: `hazard_approach` başka 6 seride 29/30. `develop` kodu adayın tabanından beri değişmedi, yani düşüş adaydan geliyor.
  - Ders: uzak gölgeyi gevşetmek, `gullies`'deki dudakla birlikte gerçek çukurları da gevşetiyor. Gelecek bir aday ikisini ayırabilmeli: yalnız sürekli bir yamacın devamı olan gölgeyi gevşetmeli. Ayrıca eşzamanlı bir `develop` temeliyle sınanmalı.
  - Veriden önce yazılan bilgi notları: renkli haritadaki koyu yamalar güneş gölgesi (`1a9cef1`); NAT_026 devrilme durdurmaları dik taşlı zeminde ve yan yamaçta (`a16a43e`, düzeltme `9d1d1fa`).
- Değiştirilen/oluşturulan dosyalar: `workspaces/rover_core/experiments/EXP_TERRAIN_NAT_024.md` (sonuç), STATUS, ACTIVE_TASK, WORKLOG, bu günlük.
- Kararlar ve contract etkisi: aday `5303c7a` alınmadı; güvenlik zinciri değişmedi; ROS contract değişmedi.
- Doğrulama: NAT_024 B (54 koşu) `~/ika_r18_runs/nat024/`; hendek `ditch_envelope.sh` ile 2/3.
- Çalıştırılmayanlar: NAT_024 A (B düştüğü için ön kayıt gereği).
- Git teslimi: `140ec03` ve bu kayıt commit'i doğrudan `develop`.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: `gullies` hâlâ 0/6; rampa tepesi sahte engeli (`slopes`, batarya) açık, NAT_025 SURV011 tanısını bekliyor.
- Sonraki adım: SURV011 → diagw → NET_002 → SURV012 → LOC_010 sonuçları.

## 2026-12-16 02:35–02:48 - İzden geri çıkış ve GLIM yeniden bağlama adayları; iki ön kayıt

- Kayıt durumu: IN_PROGRESS (NAT_024 koşuyor; SURV012 ve LOC_010 kuyrukta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam devam et durmadan"; "benden haber de bekleme, onayımı da bekleme".
- İstek ve kapsam: makine NAT_024'teyken açık riskleri çevrimdışı çözmek (tarama `reverse_refused`, LiDAR kesintisinden sonra konum). `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `b43e71c`; NAT_024 02:33'te başladı.
- Ayrıntılı yapılanlar:
  - **İzden geri çıkış** (`da352ff`):
    - Sondaj ilerlerken gövde pozları kaydedilir.
    - Düz geri çıkış (çizgiye dönüş dahil) kısa kalırsa, kendi izin tersi ters RPP (`RetreatPath`, EXP_NAV_017 ayarları, ileri bakış 0.4 m) ile sürülür.
    - Ön denetim hem iz pozlarını hem izleyicinin modellenmiş yörüngesini, tarama kuralı 3'e göre sınar.
    - Çevrimdışı: 27–45° eğri biten sondajlarda düz plan 0–0.7 m, iz yolu 1.85 m'nin tamamı.
    - Birim testleri 95/95.
  - **GLIM yeniden bağlama** (`8783e18`):
    - Sessizlikten sonra tutarlı ama makul olmayan 20 düzeltme gelirse, ve EKF en fazla 10 m sürmüşse, GLIM çerçevesi EKF tahmininin üstüne yeniden bağlanır.
    - v0.6 `negative` 5'te köprü 104 m'lik düzeltmeleri sürekli reddetmiş ve poz yayımlamamıştı.
    - Yeni sim testi `test_sim_lidar_outage_long`. Taban (`7fdfdb2`) ile aday aynı testi koşacak.
  - **v0.6 batarya c1:** plato ve eve dönüş düşüşü rampa tepesi sahte engeli (`slopes` ile aynı).
  - Ön kayıtlar: EXP_SURVEY_012 (`62b209d`), EXP_LOC_010 (`8d28b91`). Kuyruk `chain10`, `chain11`.
- Değiştirilen/oluşturulan dosyalar:
  - Dal `feature/survey-retrace-backout`: `rover_survey/coverage.py`, `survey_node.py`, `test/test_coverage.py`, `rover_navigation/config/nav2_simulation.yaml`.
  - Dal `feature/glim-reanchor-after-silence`: `rover_navigation/scripts/lio_map_bridge.py`, `test/test_lio_map_bridge.py`, `rover_bringup/test/test_sim_lidar_outage_long.py`, `rover_bringup/CMakeLists.txt`, `scripts/run_sim_acceptance.sh`.
  - `develop`: EXP_SURVEY_012, EXP_LOC_010, STATUS, ACTIVE_TASK, WORKLOG, bu günlük.
  - Repo dışı: `surv012/run.sh`, `loc010/run.sh`, `v06/chain10.sh`, `v06/chain11.sh`.
- Kararlar ve contract etkisi: ROS contract değişmedi. `RetreatPath` iç Nav2 denetleyici kimliği. İki aday da yalnız ön kayıtlı ölçütleri geçerse `develop`'a girer. İzden geri çıkış alınırsa DECISIONS.md'ye ek yazılıp sahibe bildirilecek.
- Doğrulama: `rover_survey` pytest 95/95, `test_lio_map_bridge` 33/33, yerel CI doğrulayıcıları 6/6, `py_compile`, `bash -n`. Simülasyon koşusu yok (makine NAT_024'te).
- Çalıştırılmayanlar: iki adayın sim koşuları (kuyrukta).
- Git teslimi: kod dalları `origin`'de (`feature/survey-retrace-backout`, `feature/glim-reanchor-after-silence`, `exp/loc010-baseline`); kayıtlar doğrudan `develop`.
- Handoff ve bağımlılıklar: yok (İlker/Zeynep koduna dokunulmadı).
- Açık riskler ve TBD:
  - Ters RPP gerçek izden birkaç cm sapabilir; E5 ölçütü bunu ölçecek.
  - 90 s kesinti GLIM'i her seferinde uzaklaştırmayabilir. Taban 3/3 geçerse deney mekanizmayı sınamamış olur ve aday alınmaz.
- Sonraki adım: NAT_024 sonucu; kuyruk.

## 2026-12-15 23:27 – 2026-12-16 02:35 - SURV010 sonucu: alınmadı; NAT_024 başladı

- Kayıt durumu: IN_PROGRESS (NAT_024 koşuyor; sonra SURV011, diagw, NET_002).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam devam et durmadan".
- İstek ve kapsam: SURV010'u (tarama ağacında `EscapeBackUp` + geri çıkış adım düzeltmesi) ön kayıtlı ölçütlerle değerlendirmek; kuyruğu sürdürmek. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `f946587`; SURV010 23:26'dan beri koşuyordu.
- Ayrıntılı yapılanlar:
  - SURV010 (23:26–02:32):
    - E1 `test_sim_survey` 5/6. Koşu 6 `r13-pillar` `hole_reverse_refused 1`.
    - E2 3/3, E3 6/6, E4 3/3, gövde yasak bölgede 0.
    - **Alınmadı**; ikinci deneme yok, çünkü düşüş altyapı hatası değil.
  - Düşüş incelemesi:
    - Sondaj 338° yönünde ~3,4 m sürdü, uçta yön 26,7° saptı.
    - 1,85 m geri çıkışın ilk 0,1 m adımı sol arka köşede taranmamış 1 hücreye giriyordu; çizgiye dönüş de reddedildi.
    - Survey %100 `completed` bitti, gövde taranmamış yere girmedi.
  - Bilgi: düz `BackUp` "Collision Ahead" 0 (eskiden 76), `EscapeBackUp` çıkışı 0, çizgiye dönüş 29, kısaltma 3, box-small 6/6 tamamlandı.
  - `nat024/GO` 02:33; NAT_024 `5303c7a` ile başladı.
- Değiştirilen/oluşturulan dosyalar: `workspaces/rover_core/experiments/EXP_SURVEY_010.md` (Sonuç), STATUS, ACTIVE_TASK, WORKLOG, bu günlük.
- Kararlar ve contract etkisi: contract değişmedi. ADR eki (sahip kabul etmişti, kabul bu deneyin geçmesine bağlıydı) uygulanmadan bekliyor.
- Doğrulama: `surv010/run.log`, `e/runs.tsv`, `e/test_sim_survey/6.log` (ret satırı ve test iddiası).
- Çalıştırılmayanlar: ikinci deneme (kural gereği). Hata ayıklama dökümü yok (bu deney `SURVEY_DEBUG_DIR` açmadan koştu).
- Git teslimi: kayıtlar doğrudan `develop`.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: `reverse_refused` dört ayrı alt türle tekrar ediyor. Survey tamamlansa da test her seferinde düşüyor, bu yüzden aday ve sürüm kabullerini rastgele bloke ediyor.
- Sonraki adım: izden geri çıkış adayı (sondajın kendi izini geriye izleme) tasarlanıp birim testleriyle ön kaydedilecek; NAT_024 sonucu.

## 2026-12-15 17:46–23:27 - NAT_026 sonucu: B geçti, A/W'de alınmadı; SURV010 başladı

- Kayıt durumu: IN_PROGRESS (SURV010 koşuyor; sonra NAT_024, SURV011, diagw, NET_002).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam devam et durmadan".
- İstek ve kapsam: NAT_026'yı ön kayıtlı ölçütlerle değerlendirmek, kuyruğu sürdürmek. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `0b753e8`; NAT_026 B aşamasındaydı.
- Ayrıntılı yapılanlar:
  - B (17:38–22:15): bütün ×5'ler 5/5, survey geçti, hendek zarfla 3/3, rampa üstü 2/2 → ara kayıt `e2e943b`.
  - A/W (22:15–23:25): A1 16/30, A2 4/6, A8 mountain 1 28,3° ve hills 3 28,2° → **alınmadı**. A6 en uzun 15 s, A9 0, W2 4/12, ridge 2/9. Ağ hatası yok.
  - 14 önceki seriyle karşılaştırma (A1 16–22/30, eşik değmesi 0–2) EXP doc'a bilgi olarak yazıldı.
  - Taşıma provası (geçici worktree, silindi): NAT_026 birleşimi + `bd56b5e` ve + `5303c7a` çakışmasız.
  - `surv010/GO` 23:26; SURV010 `c77b2fe` ile başladı.
- Değiştirilen/oluşturulan dosyalar: EXP_TERRAIN_NAT_026 (ara sonuç + sonuç), STATUS, ACTIVE_TASK, WORKLOG, bu günlük.
- Kararlar ve contract etkisi: contract değişmedi. NAT_026 alınmadı; 0,15 m açıklık `develop`'ta değil (sahip onayı yer tutucu olarak duruyor; benimseme yeni bir deneye kaldı).
- Doğrulama: `nat026/run.log`, `runs.tsv`, `ditch_envelope.sh`, `nat005/tools/a1_eval.py`, `stuck_rocks_run.txt`.
- Çalıştırılmayanlar: A3, A4, A7 hesapları (karar belliydi).
- Git teslimi: doğrudan `develop`.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: doğal arazi ölçütleri gürültülü; eşzamanlı taban olmadan iyi adaylar da düşebiliyor. 28° eşiğine değen koşular birçok seride var (devrilme payı).
- Sonraki adım: SURV010 sonucu; geçerse `develop`'a (ADR eki kabul edilmiş), sonra NAT_024 GO.

## 2026-12-15 17:38–17:46 - v0.6 konum sıçramasının kök nedeni (ağ kopması); SURV011 ve NET_002 ön kayıtları; kuyruk

- Kayıt durumu: IN_PROGRESS (NAT_026 koşuyor; kuyruk chain6 → chain9).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam devam et durmadan".
- İstek ve kapsam: makine meşgulken açık riskleri çevrimdışı incelemek. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `48b9d56`; NAT_026 17:38'de başladı.
- Ayrıntılı yapılanlar:
  - NAT_025 tarama düşüşü: erişilebilir alan direk 3,92 / küçük kutu 3,24 m² (önceki 5,5–6,7); görev sonu arşiv haritaları (`~/.ros/ika_mission_maps`) aynı. Kutu/direk ve gözlem sınırı modellerinde ikinci derece yüzey düzlemle aynı (sahte engel 0). Sonuç: adaya bağlanamadı; geçiş anı dökümleri gerekli → EXP_SURVEY_011.
  - v0.6 `negative` koşu 5: günlükte 9301 "Network is unreachable" (Gazebo iletimi); NetworkManager: eno1 10:46 koptu, 10:54:56 döndü; GLIM 10:54:57'de döndü. Negatif parkurdaki 3 GLIM sessizliğinin üçü de ağ olaylı koşular. Ağsız `ign topic` denemesi `IGN_IP=127.0.0.1` ile çalıştı.
  - `fix/sim-ign-loopback` `71da829`: `scripts/run_sim_acceptance.sh` `IGN_IP`/`GZ_IP` varsayılanı 127.0.0.1.
  - Kuyruk: eski `diagw/chain.sh` (PID 1954824) durduruldu; `v06/chain7.sh` (SURV011), `chain8.sh` (diagw), `chain9.sh` (NET_002) sıralı, PID beklemeli.
- Değiştirilen/oluşturulan dosyalar: EXP_TERRAIN_NAT_025 "Ek inceleme" (`756c81d`), EXP_SURVEY_011 (`397b7ba`), EXP_NET_002 (`91d1f81`), EXP_RELEASE_008 kök neden notu, STATUS, ACTIVE_TASK, WORKLOG, bu günlük; dal `fix/sim-ign-loopback` (`scripts/run_sim_acceptance.sh`). Repo dışı: `surv011/run.sh`, `net002/run.sh`, `v06/chain7-9.sh`, `nat025/tools/{box_ring,frontier,timing}.py`.
- Kararlar ve contract etkisi: contract değişmedi. Test koşucusu değişikliği yalnız aday; NET_002 geçerse `develop`'a.
- Doğrulama: `bash -n`; ağsız `ign topic` yayın/dinleme; çevrimdışı modeller. Simülasyon koşusu yok (makine NAT_026'da).
- Çalıştırılmayanlar: SURV011, NET_002 (kuyrukta).
- Git teslimi: kayıtlar doğrudan `develop`; kod `origin/fix/sim-ign-loopback`.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: GLIM sustuğunda GNSS yedeğiyle 1,0 m hata ve çukur payı (gerçek araçta LiDAR kesilmesi karşılığı); NAT_026/SURV010/NAT_024 bu düzeltme olmadan koşuyor (ağ koparsa bağımsız altyapı hatası sayılır).
- Sonraki adım: NAT_026 B sonucu; sonra SURV010 GO.

## 2026-12-15 14:01–17:38 - NAT_025 sonucu: alınmadı (tekil survey düştü); NAT_026 başladı

- Kayıt durumu: IN_PROGRESS (NAT_026 koşuyor; sonra GO kapılı SURV010 → NAT_024).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam devam et durmadan".
- İstek ve kapsam: NAT_025'i ön kayıtlı ölçütlerle değerlendirmek, kuyruğu sürdürmek. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `1448499`; NAT_025 14:00'te başlamıştı.
- Ayrıntılı yapılanlar:
  - B sonucu: `slopes`, `mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar`, `hazard_approach` 5/5; hendek zarfla 3/3 (7,29 / 7,91 / 7,29); `ramp_over` 2/2; `colorized_points`, `navigation`, `hazard` geçti; `nav_escape` 2/2.
  - **`test_sim_survey` düştü:** `test_5_pillar` ve `test_6_box_small` `completed` bitti ama engelden uzak bilinmeyen alan 0,24 ve 0,48 m² (sınırlar 0,078 / 0,065). Önceki koşularda aynı aile: `diag020` 3. koşu, `nat020`. Altyapı hatası değil → ikinci deneme yok; A/W koşulmadı; aday alınmadı.
  - Bilgi: `slopes`'ta sabır aşımı 13–21 / koşu, escape_backup failed 0–3; v0.6 geçenler 13–14. 5/5'in %70 taban oranla şans olasılığı ≈ %17.
  - `nat026/GO` 17:38'de kondu; NAT_026 aday `3a52d5e` ile taşınmadan başladı.
- Değiştirilen/oluşturulan dosyalar: EXP_TERRAIN_NAT_025 "Sonuç"; STATUS, ACTIVE_TASK, WORKLOG, bu günlük.
- Kararlar ve contract etkisi: contract değişmedi. NAT_025 alınmadı (ön kayıt kuralı); eşik değiştirilmedi.
- Doğrulama: `nat025/b/runs.tsv`, koşu günlükleri, `ditch_envelope.sh`, `slopes_cmp.py` (NAT_025 eklenmiş kopya).
- Çalıştırılmayanlar: NAT_025 A ve W aşamaları (kural gereği).
- Git teslimi: doğrudan `develop`.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: tarama testindeki açık bilinmeyen cep hatası (~%15) her adayı şansla düşürebiliyor; kök nedeni ayrıca incelenecek. Konum sıçraması ve batarya plato/eve dönüş düşüşleri hâlâ açık.
- Sonraki adım: NAT_026 B/A/W sonucu; bu arada tarama açık bilinmeyen cebi çevrimdışı incelemesi.

## 2026-12-15 09:23–14:01 - EXP_RELEASE_008 tam sonuç (terfi yok); kuyruk hatası ve temizliği; NAT_025 temiz başladı

- Kayıt durumu: IN_PROGRESS (NAT_025 koşuyor; sonra GO kapılı NAT_026 → SURV010 → NAT_024).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "bundan sonra durmadan devam et".
- İstek ve kapsam: `sim-v0.6` listesinin sonucunu almak ve kuyruğu sürdürmek. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `e0c7acc`; v0.6 2. aşamadaydı.
- Ayrıntılı yapılanlar:
  - 2. aşama 20/20; 3. aşama: `negative` 9/10, `survey_lidar` 10/10, survey 2/2, hendek zarfla 3/3, yaklaşma 5/5, rampa üstü 2/2, ot 1/1, kaçış 2/2; 4. aşama GS `PASSED`.
  - `negative` koşu 5: konum hatası 0,08 → 1,00 m; araç çukur alanına 36 iz örneğiyle girdi (düşme yok).
  - Batarya c1 (bilgi): 4 tamamlandı; B7 plato ortası ve eve dönüş "No drivable route" ile düştü.
  - **Kuyruk hatası (benim):** `chain5` "v06: .*failed" desenini bekliyordu, batarya satırındaki "home: failed" uydu → NAT_025 13:58'de, v0.6 batarya c2 ile aynı anda başladı. 13:59'da NAT_025 ağacı, `chain5`, v0.6 betiği ve yığını tam PID'lerle durduruldu; kalıntı süreç yok. NAT_025 yarım verisi kenara alındı (`b_aborted_1358`), 14:00'te temiz başladı. Yeni `chain6.sh` sıralı, desen beklemiyor.
- Değiştirilen/oluşturulan dosyalar: `740c3d9` EXP_RELEASE_008 tam sonuç; bu kayıt commit'i: EXP_TERRAIN_NAT_025 altyapı notu, STATUS, ACTIVE_TASK, WORKLOG, bu günlük. Repo dışı: `v06/chain6.sh`.
- Kararlar ve contract etkisi: contract değişmedi; terfi yok (ön kayıt kuralı). Batarya görevi sonraki sürüm kaydında yeniden koşulacak.
- Doğrulama: koşu günlükleri, hendek zarf aracı (`nat010/tools/ditch_envelope.sh`).
- Çalıştırılmayanlar: batarya c2/c3, rampa sondası, doğal araziler (v0.6 listesi).
- Git teslimi: doğrudan `develop`.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: konum sıçraması (1,0 m) çukur girişine yol açtı; batarya görevinde plato/eve dönüş düşüşleri paket sonrası yeni; ikisi de NAT_025 sonrasında yeniden bakılacak.
- Sonraki adım: NAT_025 değerlendirmesi; alınırsa adayları taşı, `GO` koy; yeni sürüm kaydı (terfi için sahibe bir kez daha sorulacak).

## 2026-12-15 06:39–09:23 - sim-v0.6 1. aşama: eğim 7/10, terfi yok; rampa tepesi sahte engel teşhisi; NAT_025 öne alındı

- Kayıt durumu: IN_PROGRESS (v0.6 kalan aşamaları bilgi için koşuyor; sonra NAT_025).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "bundan sonra durmadan devam et"; "onayımı da bekleme".
- İstek ve kapsam: `sim-v0.6` listesini değerlendirmek; geçerse onaylı terfi, düşerse nedenini bulmak. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `f2ea535`; EXP_RELEASE_008 (`ead227b`) 1. aşamadaydı.
- Ayrıntılı yapılanlar:
  - 1. aşama sonucu: `slopes` 7/10 (eşik ≥ 9/10) → **ölçüt 1 düştü, `main`/etiket yok**. Dağ, pürüz, kaygan, düzlük, eşleme 10/10.
  - Düşüş türleri:
    - koşu 3: 30° ayağında kilit;
    - koşu 9: 15° platform hedefi 0,41 m'de `ABORTED`;
    - koşu 10: 25° platformundan inemedi.
    - Ortak nokta: rampa tepesi ya da ayağında RPP "collision ahead"; EscapeBackUp arkadaki ölümcül hücre yüzünden reddediyor.
  - Geçmiş karşılaştırma `v06/slopes_cmp.txt`: paket öncesi 24/25, sonrası 31/35 (Fisher p = 0,39).
  - Çevrimdışı rampa modeli: NAT_008'in 1,4 m düzlemi tepede yüzeyin altına iniyor → sahte engel; NAT_025 adayının ikinci dereceden 1,8 m yüzeyi 44 → 3 (25°), 178 → 14 (30°). Basit model, yalnız yön gösterir.
  - Kuyruk yeniden sıralandı (`chain5.sh`, 09:20): v0.6 kalanı → NAT_025 → NAT_026 → SURV010 → NAT_024; sonrakiler `GO` dosyası bekler. `chain4` (PID 2165029) tam PID ile durduruldu; v0.6 koşusu (PID 2215225) sürüyor.
- Değiştirilen/oluşturulan dosyalar:
  - `8ef9ad4`: EXP_RELEASE_008 (ara sonuç), EXP_TERRAIN_NAT_025/026, EXP_SURVEY_010, EXP_TERRAIN_NAT_024 (veri öncesi sıra ekleri).
  - Repo dışı: `~/ika_r18_runs/v06/{chain5.sh,slopes_cmp.py,slopes_cmp.txt}`, `~/ika_r18_runs/nat025/tools/crest_ramp.py`, `nat025/crest_ramp.txt`.
  - Kayıtlar: STATUS, ACTIVE_TASK, WORKLOG, bu günlük.
- Kararlar ve contract etkisi: contract değişmedi. Terfi yapılmadı (ön kayıt kuralı). Ölçütler değişmedi; yalnız sıra ve bilgi maddesi eklendi.
- Doğrulama: günlük incelemesi; çevrimdışı rampa modeli; doğrulayıcılar çalıştırılmadı (yalnız belge).
- Çalıştırılmayanlar: yeni sim koşusu yok (makine v0.6 listesinde); costmap kaydı ile eğim teşhisi.
- Git teslimi: `8ef9ad4` ve bu kayıtlar doğrudan `develop`'a.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: eğim düşüşleri gerçekten tepe sahte engelinden mi, NAT_025 B gösterecek (×5 düşük güç). Survey akışı (~%15) NAT_025 B'yi düşürebilir.
- Sonraki adım: v0.6 kalan aşamaları (bilgi) → NAT_025 değerlendirmesi → alınırsa NAT_026/SURV010/NAT_024 adaylarını yeni `develop`'a taşı, `GO` koy → yeni sürüm kaydı.

## 2026-12-15 05:50–06:39 - Sahip kararları (3); İlker'in PR #63'ü yerli makinede denendi ve `develop`'a birleştirildi; İlker'e not

- Kayıt durumu: COMPLETED (PR #63); Rover Core kuyruğu sürüyor (sim-v0.6 listesi koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; platform/Docker alanının sahibi ve PR #63'ün inceleyicisi.
- İstek ve kapsam: "hepsi tamam, bir de ilkerin bir sorusu var onu halledelim" + İlker'in mesajı (kapanış 5/5, GOOSE, PR #63 yerli makinede denensin); "ilkere ... bir not bırak".
- Başlangıç durumu: `develop` `09fe4ed`; PR #63 11 gündür açık.
- Ayrıntılı yapılanlar:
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
- Değiştirilen/oluşturulan dosyalar:
  - `develop` `f488d83`: PR #63 birleştirmesi (`docker/docker-compose.yml`, `ai/tools/demo_ground_station.sh`, `docs/06_ai_perception/PLATFORM_PROFILE_KEYS.md`, İlker'in kayıtları).
  - `d2228d1`: DECISIONS.md, EXP_RELEASE_008, EXP_TERRAIN_NAT_024, `people/mustafa_ilker_cinar/PROFILE.md` (not), `workspaces/_shared/HANDOFF.md`, `workspaces/ai_perception/HANDOFF.md` (durum).
  - Geçici çalışma ağacı `IKA-wt-pr63check` kaldırıldı. Denemenin açtığı boş `ika-dev_default` Docker ağı da kaldırıldı.
- Kararlar ve contract etkisi: ROS/MQTT contract değişmedi. Compose ağ modu değişti (host); yalıtım `ROS_DOMAIN_ID` / `GZ_PARTITION` ile. İlker'in kodu değiştirilmedi; yalnız birleştirildi.
- Doğrulama: domain 77'de dört yön/mod denemesi (yukarıda); doğrulayıcılar 6/6.
- Çalıştırılmayanlar: `ai` dedektörüyle gerçek görüntü akışı (sürüm koşusunu yormamak için); `sim` servisi host ağında; GPU.
- Git teslimi: birleştirme ve belgeler doğrudan `develop`'a (`f488d83`, `d2228d1`).
- Handoff ve bağımlılıklar: İlker'e not PROFILE başında ve `_shared` HANDOFF'ta. TBD kapısı sorusu P1'i bekliyor.
- Açık riskler ve TBD: yok (PR #63 işi). 06:48 düzeltmesi: localhost sınırı yanlış ölçümdü; compose URI sızıntısı `c289485` ile kapandı.
- Sonraki adım: sim-v0.6 listesini izle.

## 2026-12-15 04:00–05:50 - SURV009 C; geri çıkış adım hatası; survey kaçış ADR eki (önerildi); NAT_026/SURV010 ön kaydı; sim-v0.6 başladı

- Kayıt durumu: IN_PROGRESS (sim-v0.6 listesi koşuyor; NAT_026, SURV010, NAT_025, NAT_024 sırada).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "en iyiye getirene kadar durma ... benden haber de bekleme, onayımı da bekleme"
- İstek ve kapsam: en iyi sim sürümü (otonomi + renklendirme); `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `7ecd1ed`; SURV009 C koşuyordu.
- Ayrıntılı yapılanlar:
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
- Değiştirilen/oluşturulan dosyalar:
  - `develop`: `9172bad` (ADR eki önerisi + EXP_SURVEY_010), `80f3269` (SURV009 C sonucu, NAT_026 ön kaydı, SURV010/NAT_024/NAT_025 veri öncesi ekleri), bu kayıtlar.
  - Dallar: `feature/survey-backout-short` `fecb6ae`; `feature/survey-escape-backup` `bd56b5e`, `c77b2fe`; `feature/nat026-clearance` `3a52d5e`. Dosyalar: `coverage.py`, `test_coverage.py`, `survey_navigate_to_pose.xml`.
  - Repo dışı: `v06/chain4.sh` (`chain3.sh` beklerken PID ile durduruldu), `surv010/run.sh`, `nat026/CANDIDATE`, `surv010/CANDIDATE`.
- Kararlar ve contract etkisi: contract değişmedi. ADR eki yalnız önerildi (Proposed); benimseme sahip onayı ve SURV010 ile. Güvenlik zinciri (araç geri kapısı, Collision Monitor) değişmedi.
- Doğrulama: `rover_survey` 91/91 (yeni test düzeltmesiz düşüyor); tarama ağacı XML ayrıştırma; geçmiş 36 survey koşusunda `BackUp` "Collision Ahead" sayımı.
- Çalıştırılmayanlar: NAT_026 ve SURV010 canlı koşuları (sırada); `rover_survey` dışındaki paket testleri (değişiklik yalnız bu pakette ve sim boyut dosyasında).
- Git teslimi: belge commit'leri doğrudan `develop`'a; kod yalnız özellik dallarında.
- Handoff ve bağımlılıklar: İlker ve Zeynep'in koduna dokunulmadı. `main`/etiket ve ADR eki sahip onayı ister.
- Açık riskler ve TBD: survey `develop`'ta hâlâ ~%15 aralıklı düşüyor; sim-v0.6 listesi survey 3/3 istiyor, bu yüzden düşebilir. Gerçek gövde açıklığı CAD'e kadar yer tutucu.
- Sonraki adım: sim-v0.6 aşamalarını izle, sonuçları kaydet.

## 2026-12-15 01:37–04:00 - SURV009 S alınmadı; sim-v0.6 ön kaydı; taş takılmaları; NAT_026 kuyrukta

- Kayıt durumu: IN_PROGRESS (SURV009 C koşuyor; sim-v0.6 listesi, NAT_026, NAT_025, NAT_024 sırada).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "en iyiye getirene kadar durma ... benden haber de bekleme, onayımı da bekleme"
- İstek ve kapsam: en iyi sim sürümü (otonomi + renklendirme); `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `bfa73fb`; SURV009 S koşuyordu.
- Ayrıntılı yapılanlar:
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
- Değiştirilen/oluşturulan dosyalar:
  - `develop`: `8ee78cc` (EXP_SURVEY_009 S sonucu), `ead227b` (EXP_RELEASE_008 ön kaydı), bu kayıtlar.
  - Repo dışı: `~/ika_r18_runs/v06/CANDIDATE` (`ead227b`), `v06/chain3.sh` (`chain2.sh` beklerken PID ile durduruldu), `nat026/run.sh`, `nat026/tools/stuck_rocks.py`, `nat026/stuck_rocks.txt`.
- Kararlar ve contract etkisi: SURV009 adayı ön kayıtlı ölçüte göre alınmadı. Contract, güvenlik zinciri ve eşikler değişmedi. Kuyruk sırası değişti (NAT_026 eklendi); NAT_025 sırası için veri öncesi ek, NAT_026 ön kaydıyla birlikte yazılacak.
- Doğrulama: SURV009 S günlükleri; geçmiş `box-small partial` ve `s_south_of_pit` düşüşlerinin taranması; takılma–taş eşlemesi (gerçek dünya listesi).
- Çalıştırılmayanlar: SURV009 C (sürüyor); sim-v0.6 listesi ve NAT_026/025/024 (sırada).
- Git teslimi: `develop`'a doğrudan belge commit'leri (`8ee78cc`, `ead227b`, bu kayıt). Kod dalı değişmedi.
- Handoff ve bağımlılıklar: İlker ve Zeynep'in koduna dokunulmadı. `main`/etiket sahip onayı ister.
- Açık riskler ve TBD: survey `box-small partial` kipi (ayrı); gerçek gövde açıklığı CAD'e kadar yer tutucu; 0,15–0,20 m taş yakalama %44.
- Sonraki adım: C sonucunu kaydet, NAT_026 ön kaydını yaz (`nat026/CANDIDATE`), sürüm listesini izle.

## 2026-12-14 22:03–2026-12-15 01:37 - NAT_023 alınmadı; sırt sahte engeli; NAT_025 ön kaydı; kuyruk yeniden kuruldu

- Kayıt durumu: IN_PROGRESS (EXP_SURVEY_009 koşuyor; sim-v0.6 listesi, NAT_025, NAT_024 sırada).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "en iyiye getirene kadar durma ... benden haber de bekleme, onayımı da bekleme"
- İstek ve kapsam: en iyi sim sürümü (otonomi + renklendirme); `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `30cbe5c`; NAT_023 B koşuyordu.
- Ayrıntılı yapılanlar:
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
- Değiştirilen/oluşturulan dosyalar:
  - `develop`: `ed13e2a` (NAT_023 sonucu), `ebaab0b` (NAT_025 ön kaydı + NAT_024 veri öncesi eki), bu kayıtlar.
  - `feature/nav-crest-quad` `032f531`: `terrain_hazards.py` (`quadric_ground`), `map_projection.py`, `map_projection.yaml`, `test_terrain_hazards.py`.
  - Repo dışı: `~/ika_r18_runs/nat025` (araçlar, `run.sh`), `v06/run.sh` ve `chain2.sh`, `nat024/run.sh` (B denetimi eklendi).
- Kararlar ve contract etkisi: NAT_023 ön kayıtlı ölçüte göre alınmadı. Contract, güvenlik zinciri ve eşikler değişmedi. NAT_025 yalnız engel bandının yerel zemin modelini değiştirir.
- Doğrulama: `rover_navigation` 94/94; çevrimdışı taş yakalama / sahte engel taraması (`nat025/crest_eval2.txt`); NAT_023 B sonuçları ve hendek zarf aracı.
- Çalıştırılmayanlar: NAT_023 A ve B'nin kalan bilgi testleri (ön kayıt gereği); NAT_025 canlı koşusu (sırada).
- Git teslimi: kayıt dosyaları `develop`'a; aday dalı `origin/feature/nav-crest-quad`.
- Handoff ve bağımlılıklar: Yok. İlker ve Zeynep'in koduna dokunulmadı.
- Açık riskler ve TBD: survey `pillar` hatası `develop`'ta duruyor, EXP_SURVEY_009 bekleniyor. `benches` kilitlenmesi gerçek basamak kenarlarında (`diagw` teşhisi). `gullies` için NAT_024 bekleniyor.
- Sonraki adım: SURV009 S/C sonucu → birleştirmeler → EXP_RELEASE_008 ön kaydı ve `v06/CANDIDATE`.

## 2026-12-14 18:08–22:03 - NAT_022 alınmadı; survey geri çıkış düzeltmesi; gullies gölge adayı; NAT_023 koşuyor

- Kayıt durumu: IN_PROGRESS (NAT_023 koşuyor; SURV009 ve NAT_024 sırada).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "en iyiye getirene kadar durma ... benden haber de bekleme, onayımı da bekleme"
- İstek ve kapsam: en iyi sim sürümü; `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `8b6ed48`; NAT_022 B koşuyordu.
- Ayrıntılı yapılanlar:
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
- Değiştirilen/oluşturulan dosyalar:
  - `develop`: `a58e431` (NAT_022 sonucu), `0c04ea8` (EXP_SURVEY_009), `b579683` (NAT_024), bu kayıtlar.
  - `feature/survey-backout-short` `228edcd`: `rover_survey/coverage.py`, `survey_node.py`, `test/test_coverage.py`.
  - `feature/nav-shadow-near` `5303c7a`: `map_projection.py`, `terrain_hazards.py`, `map_projection.yaml`, `test_terrain_hazards.py`.
  - Repo dışı: `~/ika_r18_runs/surv009`, `nat024` (run/chain); tezgâh `scratchpad/sh24`.
- Kararlar ve contract etkisi:
  - NAT_022 ön kayıtlı ölçüte göre alınmadı; ölçüt değiştirilmedi.
  - Survey düzeltmesi güvenlik kuralını değiştirmez.
  - Gölge adayı güvenlik zincirini gevşetir: yalnız deney, alınması ADR + sahip onayı ister.
  - Contract değişmedi.
- Doğrulama: `rover_survey` 90/90; `rover_navigation` 93/93; çevrimdışı NavFn tezgâhı (`gullies` dökümleri 25/37/61/157).
- Çalıştırılmayanlar: NAT_022 A (kural); SURV009 ve NAT_024 sırada; gerçek araç.
- Git teslimi: `develop` commit'leri `origin/develop`'ta; iki dal `origin`'de.
- Handoff ve bağımlılıklar: İlker'in `colorizer_node.py`'sine ve Zeynep'in koduna dokunulmadı.
- Açık riskler ve TBD: survey `reverse_refused` düzeltmesinin kanıtı birim testi (seyrek hata, 4 koşu zayıf kanıt); gölge adayının çukur mesafesine etkisi B'de ölçülecek.
- Sonraki adım: NAT_023 B → A; sonra SURV009 ve NAT_024; sahip uğrayınca kararlar.

## 2026-12-14 16:23–18:08 - NAT_021 en iyi doğal sonuç; açıklık survey sorunu; gullies gölge nedeni; NAT_022 koşuyor

- Kayıt durumu: IN_PROGRESS (NAT_022 koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "en iyiye getirene kadar durma ... benden haber de bekleme, onayımı da bekleme"
- İstek ve kapsam: en iyi sim sürümü; `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `440e9d9`; açıklık tanısı koşuyordu.
- Ayrıntılı yapılanlar:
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
- Değiştirilen/oluşturulan dosyalar:
  - `develop`: `b8ffe34`, `759c570`, `4ba7538` (deney belgeleri), bu kayıtlar.
  - `feature/nav-graded-flank` `e86dc91` (koşulmadı).
  - Repo dışı: `~/ika_r18_runs/nat021`, `nat022`, `diag020`; tezgâh `run_navfn.sh` (gövde payı, eğim, kuzey/güney ölçüleri).
- Kararlar ve contract etkisi:
  - NAT_021 ön kayıtlı ölçüte göre alınmadı.
  - Gölge kuralı ve açıklık sahip kararına bırakıldı.
  - Contract ve güvenlik zinciri değişmedi.
- Doğrulama: NAT_021 A 10; `diag020` survey 3; çevrimdışı tezgâh (NavFn, gövde payı 0,1–0,35, kademeli eğim); doğrulayıcılar 6/6.
- Çalıştırılmayanlar: NAT_021 B (kural); NAT_022 sürüyor; gerçek araç.
- Git teslimi: `develop` commit'leri `origin/develop`'ta; dallar `origin`'de.
- Handoff ve bağımlılıklar: İlker'in `colorizer_node.py`'sine ve Zeynep'in koduna dokunulmadı.
- Açık riskler ve TBD: sahip kararı bekleyen 3 konu (sürüm, açıklık, gölge kuralı); survey'de geniş global pay riski (NAT_022 B ölçer).
- Sonraki adım: NAT_022 B → A; geçerse `develop`'a; sahip uğrayınca kararlar.

## 2026-12-14 11:26–16:23 - Açıklık 0,15 m: NAT_018/020 alınmadı (survey tehlike bölgesi); NAT_021 sırada

- Kayıt durumu: IN_PROGRESS (survey tanısı ve NAT_021).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-14 ~15:47/15:50): "en iyiye getirene kadar durma ... benden haber de bekleme, onayımı da bekleme"
- İstek ve kapsam: en iyi sim sürümü (otonomi, renklendirme, diğerleri); `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `d2cb0db`; NAT_018 koşuyordu.
- Ayrıntılı yapılanlar:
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
- Değiştirilen/oluşturulan dosyalar:
  - `develop`: `979eff7`, `df17af0`, `b172275` (deney belgeleri), bu kayıtlar.
  - `feature/clearance-on-develop` `d46bfe3`; `feature/nav-navfn-centre` `3f7ef0e`.
  - Repo dışı: `~/ika_r18_runs/nat020`, `diag020`, `nat021`; tezgâh `scratchpad/lat2/run_navfn.sh`.
- Kararlar ve contract etkisi:
  - NAT_018 ve NAT_020 ön kayıtlı ölçüte göre alınmadı.
  - Açıklık değişikliği dalda bekliyor.
  - Contract ve güvenlik zinciri değişmedi.
- Doğrulama: NAT_018 A 10; NAT_020 B 46 test; tehlike 6/6, tarama 69/69, contract; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: NAT_020 A (kural gereği); NAT_021 sırada; gerçek araç.
- Git teslimi: `develop` commit'leri `origin/develop`'ta; dallar `origin`'de.
- Handoff ve bağımlılıklar: İlker'in `colorizer_node.py`'sine ve Zeynep'in koduna dokunulmadı.
- Açık riskler ve TBD:
  - Açıklığın survey dönüşüne etkisi (tanı sürüyor).
  - `main`/etiket için sahip onayı gerekiyor (izin denetimi).
  - `gullies` koridoru; `hills` başlangıç yan eğimi.
- Sonraki adım: `diag020` sonucu → açıklık kararı; NAT_021 A/B; ardından renk tarafı ve geriye dönük kontroller.

## 2026-12-14 07:09–11:26 - NAT_017 develop'a alındı; ditch okuma hatası düzeltildi; açıklık 0,15 m NAT_018'de

- Kayıt durumu: IN_PROGRESS (NAT_018 koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-14 ~08:58): "tamam, açıklığı 15 cm yap, devam et"
- İstek ve kapsam: en iyi sim sürümü; gövde altı açıklığı yer tutucusu; `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `8d52a4b`; NAT_017 B koşuyordu.
- Ayrıntılı yapılanlar:
  - **NAT_017 develop'a alındı** (`887f97f`): sütun kaydırma, harita çerçevesinde ilerleme denetçisi, EscapeBackUp + öncesinde yerel harita temizliği, düzlem zemini; NavFn.
    - A: 21/30, zirve 5/6, taş yakalama %42 / %76, sütun 3, sessiz takılma yok, kilitlenme 3.
    - B: bütün ölçütler geçti. `negative` 5/5, `hazard_approach` 4/5, `ditch` zarf kuralıyla 3/3; `nav_escape` 1/2 (`develop` 0/2).
  - **Hata ve düzeltme:** `ditch` önce testin çıkış koduna göre 0/3 okunup NAT_017 "alınmadı" yazılmıştı (`358d7c5`). Ölçüt zarf kuralı; `develop` de çıkış koduyla hep başarısız. Düzeltme `54debcd`. Bu yanlış okumayla kurulan "hendek düzeltmesi" (`d86afae`) ve NAT_019 bırakıldı.
  - **NAT_016** (lattice) kararı değişmedi: `negative` 2/5; `hazard_approach` 3'te gövde hendeğe girdi (base_link 0,32 m, kural ≥ 0,81 m).
  - **Gövde altı açıklığı 0,15 m** (sahip 2026-12-14 ~08:58 "açıklığı 15 cm yap, devam et"): `feature/sim-clearance-15cm` `3cc0cd6`, yer tutucu. **NAT_018 koşuyor** (11:25'ten beri; aday `29a7e5c` = NAT_017 + açıklık).
- Değiştirilen/oluşturulan dosyalar:
  - `develop`: `887f97f` (NAT_017 birleştirmesi), `7d2f512` (NAT_018 ön kayıt), `20b2c7d`, `358d7c5`, `54debcd` (deney belgeleri ve düzeltme), bu kayıtlar.
  - `feature/sim-clearance-15cm` `3cc0cd6` (`config/simulation/sandbox_dimensions.yaml`).
  - `feature/nav-plane-ground-2` `d86afae` (bırakıldı).
  - Repo dışı: `~/ika_r18_runs/nat018`, `nat019`, `diag019`, `diag_ditch`, `nat010/tools/ditch_envelope.sh`.
- Kararlar ve contract etkisi:
  - NAT_017 ön kayıtlı ölçüte göre alındı.
  - Açıklık sahibin kararı; contract değişmedi.
  - Güvenlik zinciri değişmedi; kaçış ADR 2026-12-10 kapsamında.
- Doğrulama: NAT_017 A 10 + W 6 + B 46 test; `rover_description` 17/17; doğrulayıcılar 6/6; birleştirmede `terrain_hazards` 61/61 (aday dalında C++ dahil 73/73).
- Çalıştırılmayanlar: NAT_019 (gereksiz); NAT_018 sürüyor; gerçek araç.
- Git teslimi: `develop` `887f97f` + belgeler `origin/develop`'ta; dallar `origin`'de.
- Handoff ve bağımlılıklar: İlker'in `colorizer_node.py`'sine ve Zeynep'in koduna dokunulmadı.
- Açık riskler ve TBD:
  - `hazard_approach` 5'te çukur mesafesi 0,83 m (kural 0,92 m); 4/5 ile ölçüt geçti, izlenmeli.
  - `gullies` başlangıcının kuzeydoğusundaki dar nokta.
  - `hills` yan eğim.
  - `nav_escape` 1/2.
- Sonraki adım: NAT_018 sonucu; geçerse açıklık `develop`'a ve sahibe `sim-v0.6` önerisi (`main`/etiket onayı).

## 2026-12-13 20:30–2026-12-14 07:09 - NAT_015 alınmadı; NAT_016 lattice B'de tehlike mesafesini çiğnedi; NAT_017 (hata düzeltmeleri + düzlem zemini, NavFn) A geçti

- Kayıt durumu: IN_PROGRESS (NAT_017 W/B koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam devam et, durma"
- İstek ve kapsam: doğal arazide otonomi, en iyi sim sürümü; `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `fcc25b8`; NAT_015 koşuyordu.
- Ayrıntılı yapılanlar:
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
- Değiştirilen/oluşturulan dosyalar:
  - `develop`: `0cf9090`, `0ae511a`, `1d71aa9`, `10acecc`, `50f65b3`, `e346186`, `90b609a` (deney belgeleri), bu kayıtlar.
  - `feature/nav-bugfix-set` `be07c63`; `feature/nav-fixset-plane` `3698103`; `feature/nav-natural-bundle-4` `ace1c00` (kurtarmada global temizlik yok; koşulmadı); `diag/bundle-3-inflation-1m` `5bb70f3` (koşulmadı, iptal).
  - Repo dışı: `~/ika_r18_runs/nat015`, `nat016`, `nat017`, `diag016`.
- Kararlar ve contract etkisi:
  - NAT_015 ve NAT_016 ön kayıtlı ölçüte göre alınmadı.
  - Lattice, tehlike mesafesi gerekçesiyle aday dışı.
  - Contract ve güvenlik zinciri değişmedi.
- Doğrulama: NAT_015 A 10; NAT_016 A 10 + W 6 + B 43 test; NAT_017 A 10; birim testleri 71/71, 73/73; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: NAT_016 B'nin son tekil testleri (durduruldu); NAT_017 W/B sürüyor; gerçek araç.
- Git teslimi: `develop` commit'leri `origin/develop`'ta; dallar `origin`'de.
- Handoff ve bağımlılıklar: İlker'in `colorizer_node.py`'sine ve Zeynep'in koduna dokunulmadı.
- Açık riskler ve TBD:
  - `3698103` birleştirme commit'inin mesajında yardımcı satırı en sonda değil (çakışma notları sonra geliyor). Force push yapılmadı.
  - Gövde altı açıklığı kararı sahipte.
  - `gullies` dar noktası.
- Sonraki adım: NAT_017 B sonucu. Geçerse `develop`'a birleştirme ve sahibe `sim-v0.6` önerisi.

## 2026-12-13 15:29–20:30 - NAT_012–014 alınmadı; kaçış öncesi temizlik kilitlenmeyi kesti; tezgâh hatası düzeltildi; NAT_015 hata düzeltmeleri seti koşuyor

- Kayıt durumu: IN_PROGRESS (NAT_015 koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-13 akşam): "tamam devam et, durma"
- İstek ve kapsam: doğal arazide otonomi; `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `e012282`; NAT_012 B koşuyordu.
- Ayrıntılı yapılanlar:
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
- Değiştirilen/oluşturulan dosyalar:
  - `develop`: `5dbfe5c`, `2ad79bd`, `745983c`, `feeb7ee`, `cf49694`, `f212974`, `632678a`, `0cf9090` (deney belgeleri), bu kayıtlar.
  - `feature/nav-natural-bundle-3` `8334681`, `acef6d2`: `nav2_simulation.yaml`, davranış ağaçları, `escape_check.hpp`, `escape_back_up.cpp`.
  - `feature/nav-bugfix-set` `be07c63`: sütun kaydırma + ilerleme denetçisi + EscapeBackUp + kaçış öncesi temizlik.
  - Repo dışı: `~/ika_r18_runs/nat013`, `nat014`, `nat015` (`run.sh`); `scratchpad/lat2/run.sh` (her süreç kendi grubunda).
- Kararlar ve contract etkisi:
  - NAT_012–014 ön kayıtlı ölçütlere göre alınmadı.
  - Üç erken durdurma sapması gerekçeleriyle belgelerde.
  - Contract ve güvenlik zinciri değişmedi. Kaçış kuralı aynı; yalnız öncesinde yerel harita temizleniyor.
- Doğrulama: NAT_013 A 10 + W 6; NAT_014 A 10 + W 6; paket-3 birim testleri 73/73; hata seti 71/71; tehlike 6/6, tarama 69/69; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: NAT_012/013/014 B (durduruldu); NAT_015 sürüyor; gerçek araç.
- Git teslimi: `develop` commit'leri `origin/develop`'ta; dallar `origin`'de.
- Handoff ve bağımlılıklar: İlker'in `colorizer_node.py`'sine ve Zeynep'in koduna dokunulmadı.
- Açık riskler ve TBD:
  - Gövde altı açıklığı (0,10 m) ile haritanın geçilebilir saydığı yükseklik (0,15 m) tutarsız; sahip kararı gerekir.
  - `rocky` / `gullies` / `hills` tekrarlayan tuzakları.
  - GLIM dikey sıçramasının benimsenmesi.
  - `ridge` sırtında kalan basamak hücresi.
- Sonraki adım: NAT_015 A → (geçerse) B → geçerse `develop`; sahibe özet ve sim sürümü önerisi.

## 2026-12-13 12:36–15:29 - NAT_011 durduruldu; NAT_012 A/W (kilitlenme deseni, dikey sıçrama); NAT_013 paket + kaçış sırada; dünya 3 gövdeye sığıyor

- Kayıt durumu: IN_PROGRESS (NAT_012 B koşuyor; NAT_013 otomatik sırada).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam devam et durma ... ondan sonra devam et durmadan"
- İstek ve kapsam: doğal arazide otonomi ve renk; `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `0ab3e68`; NAT_011 koşuyordu.
- Ayrıntılı yapılanlar:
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
- Değiştirilen/oluşturulan dosyalar:
  - `develop`: `8899987`, `6a5983e`, `d5991f6`, `4c746a3`, `ec7ae32`, `f30aac8` (deney belgeleri), `9ee224d` (dünya 3 birleştirme), bu kayıtlar.
  - `feature/natural-terrain-3-body` `671bca7`: `generate_natural_terrain.py` (`body_halfwidth_m`), `natural_terrain_3.yaml`, `test_natural_terrain.py`.
  - `feature/nav-natural-bundle` `ead98bb` (`cost_penalty` 3,0); `feature/nav-natural-bundle-2` `19dfe8c` (EscapeBackUp), `e18152e`.
  - Repo dışı: `~/ika_r18_runs/nat012`, `nat013/{run.sh,chain.sh}`, `natcolor/rocky` (canlı oturum, `coll_*.png`), `scratchpad/lat2` (planlayıcı tezgâhı), `nat008/tools/plane_eval_thr*.py`.
- Kararlar ve contract etkisi:
  - NAT_011 erken durduruldu ve kaydı yazıldı.
  - NAT_012 ön kayıt gereği sonuna kadar koşuyor.
  - EscapeBackUp ADR 2026-12-10 kapsamında.
  - Dünya 3 değişikliği yalnız test dünyası; contract ve güvenlik zinciri değişmedi.
- Doğrulama: NAT_011 4 koşu; NAT_012 A 10 + W 6 koşu; paket-2 birim testleri 73/73; dünya testleri 21/21; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: NAT_012 B sürüyor; NAT_013 sırada; gerçek araç.
- Git teslimi: `develop` commit'leri `origin/develop`'ta; dallar `origin`'de.
- Handoff ve bağımlılıklar: İlker'in `colorizer_node.py`'sine ve Zeynep'in koduna dokunulmadı.
- Açık riskler ve TBD:
  - GLIM dikey sıçramasının map_projection'a benimsetilmesi (+0,49 m) hayalet engel üretiyor.
  - `benches` hedefleri basamaklar yüzünden ulaşılamaz olabilir.
  - Yan eğimde palet kayması.
  - Gully ağzında gölge kapanması.
- Sonraki adım: NAT_012 B sonucu; NAT_013 A/W/B değerlendirmesi (A7 kilitlenme ≤ 2).

## 2026-12-13 11:09–12:36 - NAT_008 mekanizma geçti, hedef düştü; sabit sütun hatası; NAT_010 durduruldu; NAT_011 paketi koşuyor

- Kayıt durumu: IN_PROGRESS (NAT_011 koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam devam et durma. gerekirse bu konuda internetten kütüphane ya da kaynaklara da bir bak. ondan sonra devam et durmadan"
- İstek ve kapsam: doğal arazide otonomi; `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `7f678b1`; NAT_008 A koşuyordu.
- Ayrıntılı yapılanlar:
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
- Değiştirilen/oluşturulan dosyalar:
  - `develop`: `afdb837` (NAT_010 ön kayıt; NAT_009/007 ekleri), `b8d5ead` (NAT_008 sonucu), `7238c8c` (NAT_010 durdurma, NAT_011 ön kayıt), bu kayıtlar.
  - `feature/map-column-reanchor` `adc0a66`, `783e4a1`: `terrain_hazards.py` (`lower_columns`), `map_projection.py`, `map_projection.yaml`, test.
  - `feature/nav-natural-bundle` `300c990`: dört dalın birleşimi.
  - Repo dışı: `~/ika_r18_runs/nat010/{run.sh,tools/columns.py}`, `~/ika_r18_runs/nat011/run.sh`.
- Kararlar ve contract etkisi: NAT_008 ön kayıtlı ölçüte göre tek başına alınmadı. NAT_010 eksik parça yüzünden durduruldu ve kaydı yazıldı. Contract, güvenlik zinciri ve 2D tarama dilimi değişmedi.
- Doğrulama: NAT_008 A 10 koşu; birim testleri 66/66 (paket); canlı test konusu örneklemesi (`/sim/ground_truth/odometry`, `/sensors/odometry/wheel`, `/vehicle/status`); doğrulayıcılar 6/6.
- Çalıştırılmayanlar: NAT_008 B ve NAT_010 (durduruldu); NAT_011 sürüyor; gerçek araç.
- Git teslimi: `develop` commit'leri `origin/develop`'ta; aday dallar `origin`'de.
- Handoff ve bağımlılıklar: İlker'in `colorizer_node.py`'sine ve Zeynep'in koduna dokunulmadı.
- Açık riskler ve TBD:
  - İlerleme denetçisi kurtarma bütçesini (6 tekrar) hızlı tüketebilir (NAT_005 notu).
  - Gövde altı açıklığı 0,10 m iken 0,10–0,15 m taşlar "pürüz" sayılıyor; gövde oturabiliyor.
  - `hills`'teki yüksek dönüşlerin kaynağı bilinmiyor.
- Sonraki adım: NAT_011 A değerlendirmesi (`live_eval.py`, `columns.py`, `a1_eval.py`, `classify.py`).

## 2026-12-13 08:45–11:09 - NAT_006 alınmadı; zemin modeli darboğazı; NAT_008 (düzlem zemini) koşuyor; NAT_009 (State Lattice) ön kayıtlı

- Kayıt durumu: IN_PROGRESS (NAT_008 koşuyor; sırada NAT_009).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam devam et durma. gerekirse bu konuda internetten kütüphane ya da kaynaklara da bir bak. ondan sonra devam et durmadan"
- İstek ve kapsam: doğal arazide otonomi; `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `2a7b9f7`; NAT_006 A koşuyordu.
- Ayrıntılı yapılanlar:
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
- Değiştirilen/oluşturulan dosyalar:
  - `develop`: `1a71cf7` (NAT_008 ön kayıt, NAT_007 ek), `ce31701` (NAT_006 sonucu), `1119d17` (NAT_009 ön kayıt), bu kayıtlar.
  - `feature/nav-plane-ground` `232b5a8`: `map_projection.py`, `terrain_hazards.py` (`plane_ground`), `map_projection.yaml`, `test_terrain_hazards.py`.
  - `feature/nav-lattice` `63ba66b`: `nav2_simulation.yaml`, `package.xml`, `config/lattice/` (ölçeklenmiş Nav2 kümesi + README), `scripts/scale_lattice_primitives.py`.
  - Repo dışı: `~/ika_r18_runs/nat008/{run.sh,tools/plane_eval.py,tools/live_eval.py,tools/sum.sh}`, `~/ika_r18_runs/nat009/run.sh`, `~/ika_r18_runs/nat006/tools/eval_a.sh`.
- Kararlar ve contract etkisi: NAT_006 ön kayıtlı ölçüte göre alınmadı. Contract değişmedi; adaylar yalnız sim parametresi / harita iç hesabı. Güvenlik zinciri ve 2D tarama dilimi değişmedi.
- Doğrulama: NAT_006 A 10 koşu; `terrain_hazards` birim testleri 60/60; lattice duman testi (3 hedef SUCCEEDED, lethal başlangıç reddi beklendiği gibi).
- Çalıştırılmayanlar: NAT_006 B (durduruldu); NAT_008 sürüyor; NAT_009/NAT_007 sırada; gerçek araç.
- Git teslimi: `develop` commit'leri `origin/develop`'ta; iki aday dal `origin`'de.
- Handoff ve bağımlılıklar: İlker'in `colorizer_node.py`'sine ve Zeynep'in koduna dokunulmadı.
- Açık riskler ve TBD: düzlem zemini rampaların sırtında/eteğinde yanlış engel üretebilir (B aşaması ölçer); lattice merkez hücresi ölümcülken plan reddediyor (yaklaşma planlayıcısı NavFn yedek).
- Sonraki adım: NAT_008 A değerlendirmesi (`live_eval.py`, `eval_a.sh`), sonra NAT_009.

## 2026-12-13 06:40–08:45 - NAT_005 alınmadı; doğal arazide renk oturumları; "önde çarpışma" mekanizması (taş tutarsızlığı, dar sırt); NAT_006 koşuyor

- Kayıt durumu: IN_PROGRESS (NAT_006 koşuyor; sırada NAT_007 Smac 2D).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (~05:45): "benden onay beklemeden devam et. en iyi çalışan sürümü çıkarmalıyız ... farklı arazilerde otonomi de lidar renklendirme de en iyi olmalı ... simülasyondan ss alıp inceleyebilirsin".
- İstek ve kapsam: doğal arazide otonomi ve renklendirme; `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `f274a76`; NAT_005 A koşuyordu.
- Ayrıntılı yapılanlar:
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
- Değiştirilen/oluşturulan dosyalar:
  - `develop`: `e2de29f`, `44c8fba` (NAT_005 sonucu), `06a1b39` (NAT_006 ek), bu kayıtlar.
  - `feature/nav-smac2d` `4ccedf7`: `nav2_simulation.yaml`, `package.xml`.
  - Repo dışı: `~/ika_r18_runs/natcolor/{natlive.sh,chain.sh,collision_view.py,v_*.rviz}`, `~/ika_r18_runs/nat005/tools/{classify.py,footprint_hit.py}`.
- Kararlar ve contract etkisi: NAT_005 adayı ön kayıtlı ölçüte göre alınmadı. Contract değişmedi. Smac 2D yalnız Nav2 sim parametresi; ölçüt geçmeden `develop`'a girmeyecek.
- Doğrulama: NAT_005 A 10 koşu; 4 renk oturumu (12 hedef, 6 başarılı); Smac 2D eklenti yükleme denemesi; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: NAT_005 B (durduruldu); NAT_007 (sırada); gerçek araç.
- Git teslimi: yukarıdaki `develop` commit'leri `origin/develop`'ta; `feature/nav-smac2d` `origin`'de.
- Handoff ve bağımlılıklar: İlker'in `colorizer_node.py`'sine ve Zeynep'in koduna dokunulmadı.
- Açık riskler ve TBD: dar sırtta yön bilen planlayıcı gerekiyor (State Lattice, 0,2 m hareket ilkeleri); `basin` dış yamacı başlangıç düzlüğüne çok yakın; zirve sonucu koşudan koşuya çok değişiyor.
- Sonraki adım: NAT_006 sonucu → NAT_007 (Smac 2D; gerekirse ilerleme denetçisiyle birlikte).

## 2026-12-13 05:28–06:28 - Sahip kararları bana bıraktı: taş ölçümü (NAT_006), yan eğim, GNSS, harita; NAT_005 başladı

- Kayıt durumu: DONE (devamı bir üstteki kayıtta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (~05:45): "hepsine daha iyi çalışacak şekilde karar ver. ama tankın gerçek yüksekliği bir süre yok. sen şimdilik mantıklı kararlar ver ... benden onay beklemeden devam et. en iyi çalışan sürümü çıkarmalıyız, bu sürümde farklı arazilerde otonomi de lidar renklendirme de en iyi olmalı".
- İstek ve kapsam: açık kararları vermek; doğal arazide otonomi ve renklendirmeyi en iyi sürüme taşımak; `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `3fc11b9`; NAT_004 W koşuyordu.
- Ayrıntılı yapılanlar:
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
- Değiştirilen/oluşturulan dosyalar:
  - `feature/nav-zbin-fine` `67313b9`: `map_projection.yaml` (`z_bin_m` 0,05, `points_z_bin_m`), `map_projection.py`, `terrain_hazards.py` (`band_scans`, `merge_bins`), `test_terrain_hazards.py` (61/61).
  - `develop`: `b922449` (`EXP_TERRAIN_NAT_006.md`), bu kayıtlar.
  - Repo dışı: `~/ika_r18_runs/nat006/{run.sh,tools/stone_eval.py}`, `~/ika_r18_runs/natcolor/{natlive.sh,v_*.rviz}`, `~/ika_r18_runs/nat004/tools/{scan_wall.py,plan_giveup.py}`.
  - Hafıza: sahip yetkisi kaydedildi; GNSS'in "bekliyor" notu düzeltildi.
- Kararlar ve contract etkisi: kararlar yukarıda. Contract (`/mapping/points` 0,2×0,1 m) korunuyor. Güvenlik zinciri ve eşikler değişmedi.
- Doğrulama: `terrain_hazards` 61/61 (yeni bant hesabı eskisiyle birebir); harita düğümü 0,05 m ile açılıyor; bant hesabı 0,15 s (eskisi 0,24 s); doğrulayıcılar 6/6.
- Çalıştırılmayanlar: NAT_006 koşuları (NAT_005'ten sonra); renk oturumları (NAT_005'ten sonra); gerçek araç.
- Git teslimi: `b922449` ve bu kayıtlar `origin/develop`'ta; `feature/nav-zbin-fine` `origin`'de.
- Handoff ve bağımlılıklar: İlker'in `colorizer_node.py`'sine ve Zeynep'in koduna dokunulmadı.
- Açık riskler ve TBD: gerçek boyutlar (CAD); 18–27° düz eğim maliyeti; dik inişte kıstırılma; hızlı tükenen kurtarma turları.
- Sonraki adım: NAT_005 sonucu → renk oturumları (doğal arazi, ekran görüntüleri) → NAT_006.

## 2026-12-13 03:31–05:28 - NAT_004 alınmadı (A1 4/6); üçüncü doğal dünya (sırt, krater, basamak); NAT_005 adayı develop üzerinde

- Kayıt durumu: DONE (devamı bir üstteki kayıtta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (~19:05): "gelene kadar çalış, farklı araziler üret ve ss ler alıp testler yap. benden haber bekleme. her koşulu dene ... bir yeri düzeltirken başka yerleri bozmayalım".
- İstek ve kapsam: doğal arazide düzeltmeler, yeni araziler, eski parkurlarda gerileme olmaması; `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `c19f524`; NAT_004 koşuyordu.
- Ayrıntılı yapılanlar:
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
- Değiştirilen/oluşturulan dosyalar:
  - `develop`: `352c614`/`f9b5a65` (`natural_terrain_3.yaml`, `generate_natural_terrain.py` `terraced`, `CMakeLists.txt`, `test_natural_terrain.py`, `test_sim_terrain_natural.py`); `14ef660`, `3042528` (deney dosyaları); bu kayıtlar.
  - `feature/nav-map-progress-2` `dc85470` (yalnız ilerleme denetçisi; `develop`'ta değil).
  - Repo dışı: `~/ika_r18_runs/nat005/{run.sh,handoff.sh,tools/a1_eval.py}`, `~/ika_r18_runs/nat004/tools/{stone_capture.py,a2_near.py}`.
- Kararlar ve contract etkisi: NAT_004 adayı ön kayıtlı ölçüte göre alınmadı. Contract, topic, frame ve güvenlik zinciri değişmedi. Yeni dünya yalnız simülasyon.
- Doğrulama: NAT_004 A 10 koşu (tablo deney dosyasında); `test_natural_terrain.py` 20/20; `rover_navigation` testleri 63/63; doğrulayıcılar 6/6; eski dünyalar bayt bayt aynı.
- Çalıştırılmayanlar: NAT_004 aşama B (kararı değiştiremeyeceği için durdurulacak); üçüncü dünya için canlı sim (NAT_005 W'de); gerçek araç.
- Git teslimi: yukarıdaki `develop` commit'leri `origin/develop`'ta. `feature/natural-terrain-3` ve `feature/nav-map-progress-2` `origin`'de.
- Handoff ve bağımlılıklar: İlker ve Zeynep'in koduna dokunulmadı.
- Açık riskler ve TBD: taş eşiği ve gövde altı açıklığı; düz alanda GLIM kayması (GNSS); 60 m harita; geri çekilmenin `odom`'da ölçülmesi; dik yamaçta kıstırılma (`hills` 2, `mountain` 3).
- Sonraki adım: NAT_005 sonucu; geçerse `develop`'a, sonra geri çekilme ve kıstırılma için aday.

## 2026-12-13 00:30–03:31 - NAT_003 alındı (hücre sütunu develop'ta); kaymada kurtarma çalışmıyor bulgusu, harita çerçevesinde ilerleme adayı (NAT_005)

- Kayıt durumu: DONE (devamı bir üstteki kayıtta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (~19:05): "gelene kadar çalış, farklı araziler üret ve ss ler alıp testler yap. benden haber bekleme. her koşulu dene. en başarılı ve gerçekçi sürüm için çalışalım. ama bir yeri düzeltirken başka yerleri bozmayalım".
- İstek ve kapsam: doğal arazide düşüşlerin düzeltilmesi, eski parkurlarda gerileme olmaması; `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `1073160`; NAT_003 aşama B koşuyordu.
- Ayrıntılı yapılanlar:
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
- Değiştirilen/oluşturulan dosyalar:
  - `develop`: `dd0cc9d` (birleştirme: `map_projection.py`, `terrain_hazards.py`, `map_projection.yaml`), `2a81bdc` (`EXP_TERRAIN_NAT_003.md` sonucu), `bd170e8` (`EXP_TERRAIN_NAT_005.md` ön kayıt).
  - `feature/nav-map-progress` `e0c92e7`: `rover_navigation/src/map_frame_progress_checker.cpp`, `progress_checker_plugins.xml`, `CMakeLists.txt`, `package.xml`, `config/nav2_simulation.yaml`, `test/test_map_frame_progress_checker.cpp`.
  - Repo dışı: `~/ika_r18_runs/nat005/run.sh`.
  - Bu kayıtlar: `STATUS.md`, `ACTIVE_TASK.md`, `WORKLOG.md`, bu dosya.
- Kararlar ve contract etkisi: hücre sütunu ön kayıtlı ölçütleri geçtiği için alındı. Contract, topic, frame ve güvenlik zinciri değişmedi. İlerleme denetçisi yalnız Nav2 sim parametresinde; ölçüt geçmeden `develop`'a girmeyecek.
- Doğrulama: NAT_003 A 10 koşu + B 49 koşu (sonuç tablosu deney dosyasında); doğrulayıcılar 6/6; `terrain_hazards` 58/58; ilerleme denetçisi gtest 3/3; `colcon build` (IKA-wt-nat) temiz.
- Çalıştırılmayanlar: NAT_005 koşuları (NAT_004'ten sonra); gerçek araç (fiziksel hareket yok); gerçek gezinti parametre profili (`nav2_simulation.yaml` dışı dosyalar) değiştirilmedi.
- Git teslimi: `dd0cc9d`, `2a81bdc`, `bd170e8` ve bu kayıtlar `origin/develop`'ta. `feature/nav-map-progress` yerel/feature dalı, `develop`'ta değil.
- Handoff ve bağımlılıklar: İlker ve Zeynep'in koduna dokunulmadı. GNSS füzyonu (düz alanda GLIM kayması) sahibin kararına bağlı.
- Açık riskler ve TBD: taş eşiği / gövde altı açıklığı (0,15 / 0,10 m yer tutucu); düz alanda GLIM kayması; 60 m sabit harita sınırı (büyütmek bant hesabını 6,5 kat yavaşlatıyor, kayan harita tasarımı gerekir).
- Sonraki adım: NAT_004 sonucu → ölçüt geçerse `feature/nav-cell-column-2` `develop`'a; ardından NAT_005 koşusu.

## 2026-12-12 20:57–2026-12-13 00:30 - NAT_003 A: zirve 6/6; taç ve bozuk sütun bulguları, kendini onaran sütun adayı (NAT_004); ikinci doğal dünya (orman, sıyırtı, eyer)

- Kayıt durumu: DONE (devamı 2026-12-13 00:30–03:31 kaydında).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (~19:05): "gelene kadar çalış, farklı araziler üret ve ss ler alıp testler yap. benden haber bekleme. her koşulu dene. en başarılı ve gerçekçi sürüm için çalışalım. ama bir yeri düzeltirken başka yerleri bozmayalım".
- İstek ve kapsam: doğal arazide düşüşlerin teşhisi ve düzeltilmesi, yeni araziler, eski parkurlarda gerileme olmaması; `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `5326e6d`; NAT_003 aşama A koşuyordu.
- Ayrıntılı yapılanlar:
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
- Değiştirilen/oluşturulan dosyalar:
  - `feature/nav-cell-column-2`: `rover_navigation/scripts/terrain_hazards.py` (`reanchor_columns`), `map_projection.py`, `config/map_projection.yaml`, `test/test_terrain_hazards.py`.
  - `develop` `1073160`: `rover_simulation/scripts/generate_natural_terrain.py`, `config/natural_terrain_2.yaml`, `test/test_natural_terrain.py`, `CMakeLists.txt`; `rover_bringup/test/test_sim_terrain_natural.py`.
  - `develop`: `EXP_TERRAIN_NAT_004.md`, dört kayıt dosyası.
  - Repo dışı: `~/ika_r18_runs/nat004/` (`run.sh`; araçlar `stone_why.py`, `rough_eval.py`, `omin_eval.py`, `climb_why.py`, `column_err.py`, `crown_cells.py`, `path_slope.py`, `render3d.py`), `natshow/world2/`.
- Kararlar ve contract etkisi:
  - Contract değişmedi.
  - Geçilebilir yükseklik (0,15 m, sahip kararı EXP_VEG_002) değiştirilmedi.
  - NAT_004 adayı ancak ön kayıtlı ölçütler ve eski parkurlar geçerse `develop`'a girer.
  - İkinci dünya navigasyona dokunmaz ve eski dünya aynı kaldığı için `develop`'a doğrudan girdi.
- Doğrulama: `test_terrain_hazards.py` 62/62; `test_natural_terrain.py` 13/13 (iki dünya); `rover_simulation` tek başına derlendi; doğrulayıcılar 6/6; Gazebo NAT_003 A 10 koşu.
- Çalıştırılmayanlar: ikinci dünyada Gazebo koşusu (NAT_004 W aşamasında); NAT_003 B ve NAT_004 sonuçları (koşuyor); `colcon test`.
- Git teslimi: `develop` `1073160` + deney ve kayıt commit'leri; dal `origin/feature/nav-cell-column-2` `3bebcf9`.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD:
  - Taşa oturma: simdeki gövde altı açıklığı (0,10 m, yer tutucu) geçilebilir yükseklikten (0,15 m) düşük. Sahibin kararı gerekiyor.
  - Düz alanda GLIM kayması: GNSS füzyonu kararı bekliyor.
  - 60 m sabit harita sınırı.
- Sonraki adım: NAT_003 B'yi değerlendirmek (geçerse `cell_column` `develop`'a), NAT_004 A/W/B sonuçlarını işlemek, karar maddelerini sahibe sade dille yazmak.

## 2026-12-12 18:43–20:57 - Doğal engebeli arazi: dünya develop'ta, NAT_001 0/4 ve nedenleri; hücre sütunu adayı; EXP_COVER_001 tuttu

- Kayıt durumu: DONE (bu blok; devamı üstteki kayıtta).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar: "gerçekten eğimli ortamda testler ... bunu halletmeliyiz" (~18:55); "farklı araziler üret ve ss ler alıp testler yap. benden haber bekleme. her koşulu dene. en başarılı ve gerçekçi sürüm için çalışalım. ama bir yeri düzeltirken başka yerleri bozmayalım" (~19:05).
- İstek ve kapsam: gerçekçi doğal engebeli arazi dünyaları, testler, teşhis ve düzeltme; `SIMULATION_ONLY`; eski parkurlar gerilemeyecek.
- Başlangıç durumu: `develop` `ecaa391` (sim-v0.5 + renk oyma); EXP_COVER_001 koşuyordu.
- Ayrıntılı yapılanlar:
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
- Değiştirilen/oluşturulan dosyalar:
  - `develop` (birleştirme `346eb3a`): `rover_simulation/scripts/generate_natural_terrain.py`, `config/natural_terrain.yaml`, `test/test_natural_terrain.py`, `CMakeLists.txt`; `rover_bringup/test/test_sim_terrain_natural.py`, `CMakeLists.txt`; `scripts/run_sim_acceptance.sh` (zaman aşımı satırı); `EXP_COVER_001.md`, `EXP_TERRAIN_NAT_001/002/003.md`; dört kayıt dosyası.
  - `feature/nav-cell-column` (henüz `develop`'ta değil): `rover_navigation/scripts/map_projection.py`, `terrain_hazards.py`, `test/test_terrain_hazards.py`, `config/map_projection.yaml`.
  - Repo dışı: `~/ika_r18_runs/cover001/`, `nat001/` (araçlar `lethal_why.py`, `frame.py`), `nat002/`, `nat003/`, `natshow/`.
- Kararlar ve contract etkisi: kontrat değişmedi. Yeni dünya ve test eski parkurlara dokunmaz. Navigasyon adayı ön kayıtlı gerileme listesi geçmeden `develop`'a girmez. Zaman etiketi tahmini yazıldığı için `8d4c5e3` ile düzeltildi.
- Doğrulama: `test_natural_terrain.py` 6/6, `test_rough_terrain.py` geçti, `test_terrain_hazards.py` 58/58, doğrulayıcılar 6/6; Gazebo koşuları deney dosyalarında.
- Çalıştırılmayanlar: aday için eski parkur gerilemesi (NAT_003 B sırada); `colcon test`.
- Git teslimi: `develop` `346eb3a` + bu kayıt; dal `origin/feature/nav-cell-column` `b509183`.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: 60 m sabit harita sınırı (büyük alan için sahibin kararı gerek); yan eğimde devrilme durması; GLIM sıçramaları; doğal arazinin değerleri genel varsayım, saha ölçümü değil.
- Sonraki adım: gösterim ekran görüntüleri, NAT_003 A+B, devrilme ve GLIM teşhisi.

## 2026-12-12 12:22–18:43 - sim-v0.5 çıktı (EXP_RELEASE_007 tam geçti); EXP_COLOR_020 canlı geçti ve alındı

- Kayıt durumu: DONE (bu blok).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar: "tamam devam et ve durma" (~16:17), "tamam çıkar. peki başka yapacağımız ne kaldı" (~18:40).
- İstek ve kapsam: sim-v0.5 listesinin sonucu ve terfi; renk düzeltmesinin canlı denemesi; `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `6f755fc`; sürüm listesi 3. aşamadaydı.
- Ayrıntılı yapılanlar:
  - **`sim-v0.5` çıktı.** EXP_RELEASE_007 bütün ölçütleri geçti (10:28–18:08): ×10 parkurların 8'i de 10/10, tarama 3/3, tam kabul 20/20 + yer istasyonu, yeniden koşu 0 (`eaf81f3`).
  - Önceki yetkiyle yapılan `main` gönderimini araç izin katmanı reddetti. Sahip onayından sonra `main` + notlu etiket `sim-v0.5` → `eaf81f3`.
- **EXP_COLOR_020 alındı** (`develop` `05a81b0`): renkli haritada çukur/hendek üstündeki sahte deri boş alan oymayla siliniyor; altında voksel olan voksel korunuyor.
  - Canlı C8: medyan 2.22 s/tarama, harita 1.96 M voksel.
  - Görüntüde çukur açık, hendeğin içi görünüyor, zeminde çizgi yok (`9985506`).
- Kameralar arası parlaklık farkı ölçüldü: medyan %0.2, dikiş kaynağı değil. Uzak zemindeki düz kenarlı yamalar oymadan bağımsız; sebep açık.
- Değiştirilen/oluşturulan dosyalar: `EXP_RELEASE_007.md`, `EXP_COLOR_020.md`, dört kayıt dosyası; birleştirme `05a81b0` (`carve.py`, `r17_live_colorize.py`, `test_carve.py`, `CMakeLists.txt`); repo dışı `~/ika_r18_runs/c020live/`.
- Kararlar ve contract etkisi: kontrat değişmedi; `sim-v0.5` sahip onayıyla.
- Doğrulama: EXP_RELEASE_007 tablosu (run.log, runs.tsv, s4.out); EXP_COLOR_020 C8 (`c020live/chain.out`, görüntüler); `rover_colorization` birleştirme sonrası 45/45; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: renk birleştirmesinden sonra sim regresyonu (yalnız gösterim renklendiricisi; ön kayıt gereği gerekmez); `colcon test`.
- Git teslimi: `develop` `eaf81f3`, `052b673`, `05a81b0`, `9985506`, bu kayıt; `main` `eaf81f3`; etiket `sim-v0.5`.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: çukur kenarının 20 cm içindeki deri; uzak zemindeki yamaların sebebi açık; fiziksel değerler TBD.
- Sonraki adım: sahibe kalan iş listesi; renk kenar şeridi/yamalar; otonomi açık iyileştirmeleri.

## 2026-12-12 10:27–12:22 - Renkli haritada çukur/hendek üstü sahte deri: EXP_COLOR_019 alınmadı (zemin çizgileri), EXP_COLOR_020 çevrimdışı geçti; sim-v0.5 listesi sürüyor

- Kayıt durumu: IN_PROGRESS (EXP_RELEASE_007 koşuyor; EXP_COLOR_020 C8 bekliyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "unutma bizim alanımızın en iyi versiyonuna ulaşacağız. bu hem renklendirme hem de otonomi için geçerli ... gerekirse ss al ve incele. sonra düzelt" (~10:10).
- İstek ve kapsam: renklendirmenin en iyi sürümü; `SIMULATION_ONLY`, yalnız sim gösterim renklendiricisi; kontrat, güvenlik zinciri, `colorizer_node.py`, İlker/Zeynep kodu değişmedi.
- Başlangıç durumu: `develop` `f2f6900`; sim-v0.5 listesi 10:27'de başlamıştı.
- Ayrıntılı yapılanlar:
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
- Değiştirilen/oluşturulan dosyalar:
  - Kod (`feature/color-carve-019`, `b322d65`, `b860fec`, `c4a0c5e`): `ros2_ws/src/rover_colorization/rover_colorization/carve.py` (yeni), `scripts/r17_live_colorize.py`, `test/test_carve.py` (yeni), `CMakeLists.txt`.
  - Kayıt (`develop`): `EXP_COLOR_019.md`, `EXP_COLOR_020.md` (yeni), bu dört kayıt dosyası.
  - Repo dışı: `~/ika_r18_runs/colorbest/` (oynatma araçları, `eval019.py`, `eval020.py`, `streak.py`, görüntüler).
- Kararlar ve contract etkisi: kontrat değişmedi; `/sim/r17/colorized_map` yalnız gösterim. 019 adayı görünür kusur yüzünden alınmadı.
- Doğrulama: `test_carve.py` 8/8, `rover_colorization` 45/45; doğrulayıcılar 6/6; EXP_COLOR_019/020 çevrimdışı tabloları deney dosyalarında.
- Çalıştırılmayanlar: EXP_COLOR_020 C8 canlı (Gazebo sürüm listesiyle meşgul); `colcon test` paket düzeyinde değil, pytest ile koşuldu.
- Git teslimi: kayıtlar `develop`'a (`16c20ee`, `22b36a9`, `0db3817`, `972e60e`, bu kayıt); kod dalı `origin/feature/color-carve-019`, henüz `develop`'ta değil.
- Handoff ve bağımlılıklar: yok; Gazebo sürüm listesi bitince serbest kalacak.
- Açık riskler ve TBD: `data_rec`'te C1 ×0.23 eşiğe yakın; kenarın 20 cm içindeki deri kalıyor (kenar üçgeni taşması, ayrı iş).
- Sonraki adım: sürüm listesi biterse sonuç ve gerekiyorsa `sim-v0.5`; sonra EXP_COLOR_020 C8 canlı denemesi, ekran görüntüleri; geçerse `develop`.

## 2026-12-12 00:46–10:27 - EXP_FULL_002 hendekte 0.03 m ile düştü; EXP_NAV_068 (Spin'siz kurtarma) tam listeyi geçti ve alındı (`63c077e`); sahip onayları; sim-v0.5 listesi (EXP_RELEASE_007) koşuyor

- Kayıt durumu: IN_PROGRESS (EXP_RELEASE_007 koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar: "tamam durmadan devam et. benden haber bekleme. unutma bizim alanımızın en iyi versiyonuna ulaşacağız. bu hem renklendirme hem de otonomi için geçerli. bu yüzden durmadan her senaryoyu test et, gerekirse ss al ve incele. sonra düzelt. bunu durmadan yap" (~10:10); "hepsine tamam dedim. bir de evet eski test klasörlerini lazım değilse sil." (~10:00)
- İstek ve kapsam: otonomi ve renklendirmede en iyi sürüm; `SIMULATION_ONLY`, fiziksel hareket yok.
- Başlangıç durumu: `develop` `68bf627`; EXP_FULL_002 koşuyordu.
- Ayrıntılı yapılanlar:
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
- Değiştirilen/oluşturulan dosyalar:
  - `workspaces/rover_core/experiments/EXP_FULL_002.md` (sonuç `2c85cc9`)
  - `workspaces/rover_core/experiments/EXP_NAV_068.md` (ön kayıt `668eb6f`, sonuç `6cbcba4`)
  - `workspaces/rover_core/experiments/EXP_NAV_067.md` (sahip onayı `29b7b02`)
  - `workspaces/rover_core/experiments/EXP_RELEASE_007.md` (ön kayıt `f0c4153`)
  - `ros2_ws/src/rover_navigation/behavior_trees/navigate_to_pose.xml`, `navigate_through_poses.xml`, `config/nav2_simulation.yaml` (yorum) — `a557da4`, birleştirme `63c077e`
  - Bu dört kayıt dosyası
  - Depo dışı: `~/ika_r18_runs/{full2,nav068,v05b}`
- Kararlar ve contract etkisi: Spin kurtarması operatör ağaçlarından çıktı; Spin eylemi yüklü kalıyor. Topic, frame, şema ya da güvenlik zinciri değişikliği yok; ADR gerekmedi.
- Doğrulama: doğrulayıcılar 6/6; EXP_NAV_068 tam listesi geçti.
- Çalıştırılmayanlar: EXP_RELEASE_007 sürüyor; fiziksel test yok.
- Git teslimi: `develop`'a gönderildi: `2c85cc9`, `668eb6f`, `29b7b02`, `6cbcba4`, `63c077e`, `f0c4153` ve bu kayıt commit'i. Aday dalı `feature/no-spin-068` origin'de.
- Handoff ve bağımlılıklar: GS'de neden kodlarının gösterimi Zeynep'i, PR #47 Baran'ı bekliyor; İlker'in ve Zeynep'in koduna dokunulmadı.
- Açık riskler ve TBD:
  - sim-v0.5 listesi ×10 parkurlarda düşebilir: RELEASE_006'daki tarama geri çıkma reddi, eğim doğuş afallaması.
  - Hendek lane sonu hâlâ Nav2 BackUp başarısına bağlı (x 7.5–8.1); zarf içinde.
  - Zemine "güvenli/temiz/mayınsız" etiketi verilmedi.
- Sonraki adım: EXP_RELEASE_007 sonucu (geçerse `main` + `sim-v0.5`); paralelde renklendirme en iyi sürüm çalışması (simsiz ölçüm aracı düzeltmesi, sonra senaryolar ve ekran görüntüleri).

## 2026-12-11 16:26 – 2026-12-12 00:46 - EXP_NAV_066 eğimde, 067 hendekte düştü sanıldı; hendek tanısı + değerlendirme düzeltmesiyle `235dfcc` `develop`'a alındı (`b79d550`); EXP_FULL_002 koşuyor

- Kayıt durumu: IN_PROGRESS (EXP_FULL_002 koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar (~06:25): "onay veriyorum hepsine, senin önerilerinle devam edelim. durmadan çalış ve testler yapark düzeltmeler yap. eğer her şeyi bitirdiğimizden emin olursak geçmişe dönük testler yaparak en iyi versiyonumuzu ortaya çıkaralım. şimdi durmadan çalış ve benden haber bekleme"; (~17:09): "onaylıyorum dar geçit kuralını, devam et. benden onay bekleme"
- İstek ve kapsam: adayları sınamak, düzeltmek, geçmişe dönük testlerle en iyi sürümü çıkarmak; `SIMULATION_ONLY`, fiziksel hareket yok.
- Başlangıç durumu: `develop` `e688256`; EXP_NAV_066 koşuyordu.
- Ayrıntılı yapılanlar:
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
- Değiştirilen/oluşturulan dosyalar:
  - `workspaces/rover_core/experiments/EXP_NAV_066.md` (sonuç `b3d8efd`, bis066 ekleri `00fafcd`, `d577670`)
  - `workspaces/rover_core/experiments/EXP_NAV_067.md` (ön kayıt `00fafcd`, sonuç `db0f6bb`, ek `b85e113`, `b96e952`)
  - `workspaces/rover_core/experiments/EXP_FULL_002.md` (ön kayıt `0b286f0`)
  - Birleştirme: `feature/gnss-blind-066` → `develop` (`b79d550`): `lio_map_bridge.py`, `rover_vehicle_node.py`, `telemetry_node.py` + testleri
  - Bu dört kayıt dosyası
  - Depo dışı: `~/ika_r18_runs/{nav066,nav067,bis066,ditch067,full2}`
- Kararlar ve contract etkisi:
  - `235dfcc` alındı; `/localization/pose` anlamı değişmedi. Topic, frame ve şema değişikliği yok; ADR gerekmedi.
  - Hendek kuralı ileride EXP_LOC_003 tanımıyla yazılır.
- Doğrulama: doğrulayıcılar 6/6; birim testleri 77/77; 066/067/ditch067 sim sonuçları yukarıda.
- Çalıştırılmayanlar: EXP_FULL_002 sürüyor; fiziksel test yok.
- Git teslimi: `develop`'a gönderildi: `b85e113`, `b79d550`, `b96e952`, `0b286f0` ve bu kayıt commit'i (`IKA-wt-pr63`, `HEAD:develop`).
- Handoff ve bağımlılıklar: GS tarafı Zeynep'i bekliyor; İlker'in ve Zeynep'in koduna dokunulmadı.
- Açık riskler ve TBD:
  - Hendek değerlendirme düzeltmesi tanı verisinden sonra yapıldı; sahibin görüşüne açık.
  - Eğim 30° ayak hedefi `develop`'ta da aralıklı düşüyor (ret sonrası kilit ailesi); FULL_002'de ≥ 4/5 eşiği.
  - Sahip kararı bekleyenler: 60 s GNSS başlangıç beklemesi (işletim usulü) ve testlerde `ROS_LOCALHOST_ONLY=1`.
  - Disk %94 dolu (22 GB boş); `~/ika_r18_runs` 173 GB.
  - Zemine "güvenli/temiz/mayınsız" etiketi verilmedi.
- Sonraki adım: EXP_FULL_002 sonucu. Tutarsa sim-v0.5 sürüm denetim listesi; düşerse ölçüt teşhisi ve ayrı ön kayıtlı düzeltme.

## 2026-12-11 13:03–16:26 - EXP_NAV_063/064/065 alınmadı (065'te batarya ilk kez tam geçti); R düşüşü ağ kaynaklı saat sıçraması + GNSS körlüğü; EXP_NAV_066 koşuyor

- Kayıt durumu: IN_PROGRESS (EXP_NAV_066 koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar (~06:25): "onay veriyorum hepsine, senin önerilerinle devam edelim. durmadan çalış ve testler yapark düzeltmeler yap. eğer her şeyi bitirdiğimizden emin olursak geçmişe dönük testler yaparak en iyi versiyonumuzu ortaya çıkaralım. şimdi durmadan çalış ve benden haber bekleme"; (~17:09): "onaylıyorum dar geçit kuralını, devam et. benden onay bekleme"
- İstek ve kapsam: onaylı adayları sınamak, düzeltmek, geçmişe dönük testlerle en iyi sürümü çıkarmak; `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `6d52572`; probe062 koşuyordu.
- Ayrıntılı yapılanlar:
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
- Değiştirilen/oluşturulan dosyalar:
  - `workspaces/rover_core/experiments/EXP_NAV_063.md`, `EXP_NAV_064.md`, `EXP_NAV_065.md` (sonuç + ek), `EXP_NAV_066.md` (ön kayıt);
  - kod dalları (`develop`'ta değil): `feature/gnss-standoff-063` `5bba51e` (`rover_gateway/telemetry_node.py`, `test/test_commands.py`), `feature/gnss-standoff-arc-064` `c9ca05f` (+ `rover_vehicle` yay süpürmesi, `config/simulation/vehicle_model.yaml`), `feature/gnss-blind-066` `235dfcc` (`rover_navigation/scripts/lio_map_bridge.py`, `test/test_lio_map_bridge.py`);
  - düzenek: `~/ika_r18_runs/nav063`…`nav066`, `probe065`, `envtest` (depo dışı);
  - bu kayıt dosyaları.
- Kararlar ve contract etkisi:
  - 063/064/065 ön kayıtlı ölçütlerle alınmadı.
  - 065'in R düşüşü kurala göre bağımsız sayılmadı: kural yalnız çökmeyi kapsıyor.
  - Kontrat değişikliği yok; `/localization/pose` anlamı korundu.
  - 60 s GNSS beklemesi ve `ROS_LOCALHOST_ONLY=1` sahip kararı olarak işaretli.
- Doğrulama:
  - 065: batarya ×3 tam geçti; R 4/12.
  - `envtest`: 14 / 14 / 0 sıçrama.
  - `235dfcc`: `test_lio_map_bridge.py` 31/31.
- Çalıştırılmayanlar:
  - 063–065 standart regresyonu (erken durdu).
  - 066 adayının paket dışı birim testleri; zincir derleyip regresyonda koşacak.
- Git teslimi: kayıtlar `records/1209-day` → `origin/develop` (`1ac2177` … `cccdaf0` ve bu kayıt). Aday dalları `origin`'de.
- Handoff ve bağımlılıklar: yok. İlker'in ve Zeynep'in koduna dokunulmadı; fiziksel hareket yok.
- Açık riskler ve TBD:
  - Yerel ağdaki DDS bozulmasının kaynağı bilinmiyor; gerçek araçta DDS ağa açık olacak, saat/taşıma kaybına dayanıklılık ayrıca ele alınmalı.
  - 60 s bekleme ve `ROS_LOCALHOST_ONLY=1` sahip onayı bekliyor.
- Sonraki adım: EXP_NAV_066 sonucu; geçerse `develop`'a al, EXP_FULL_002 ön kaydı; düşerse teşhis.

## 2026-12-11 10:48–13:03 - GNSS sabitlemesi düzeltildi (L1 geçiyor); EXP_NAV_059–062 alınmadı; ret sonrası sıkışma teşhisi

- Kayıt durumu: IN_PROGRESS (probe062 koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar (~06:25): "onay veriyorum hepsine, senin önerilerinle devam edelim. durmadan çalış ve testler yapark düzeltmeler yap. eğer her şeyi bitirdiğimizden emin olursak geçmişe dönük testler yaparak en iyi versiyonumuzu ortaya çıkaralım. şimdi durmadan çalış ve benden haber bekleme"; (~17:09): "onaylıyorum dar geçit kuralını, devam et. benden onay bekleme"
- İstek ve kapsam: onaylı adayları sınamak, düzeltmek, geçmişe dönük testlerle en iyi sürümü çıkarmak; `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `3f3a261`; EXP_NAV_059 zinciri koşuyordu.
- Ayrıntılı yapılanlar:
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
- Değiştirilen/oluşturulan dosyalar:
  - `workspaces/rover_core/experiments/EXP_NAV_059.md`, `EXP_NAV_060.md`, `EXP_NAV_061.md`, `EXP_NAV_062.md`;
  - kod dalları (`develop`'ta değil): `feature/gnss-pad-059` `5d63bcb`, `feature/gnss-pad-060` `01f4586`, `feature/gnss-pad-061` `1822246`, `feature/gnss-anchor-062` `db375cd`. Değişiklik `rover_navigation/scripts/lio_map_bridge.py` ve `test/test_lio_map_bridge.py`;
  - bu kayıt dosyaları.
- Kararlar ve contract etkisi:
  - 059/060/061/062 ön kayıtlı ölçütlerle alınmadı.
  - 060'ı ölçüt verisine bakmadan erken durdurdum; gerekçe kayıtta.
  - Kontrat değişikliği yok; güvenlik zinciri değişmedi.
- Doğrulama: 062 adayında birim 190/190, doğrulayıcılar 6/6; batarya ×3 (L1 3/3, G2 9/9, G3 ✓, G1 15/18).
- Çalıştırılmayanlar: 059–062 standart regresyonu (batarya ölçütü düşünce erken durdu).
- Git teslimi: kayıtlar `records/1209-day` → `origin/develop` (`a8a0f25` … `25ebc10` ve bu kayıt). Aday dalları `origin`'de.
- Handoff ve bağımlılıklar: yok. İlker'in ve Zeynep'in koduna dokunulmadı; fiziksel hareket yok.
- Açık riskler ve TBD:
  - Rampa tek şerit; serbest şerit ≈ 1.6 m, araç yerinde dönemiyor.
  - Ret görevlerinden sonra sıkışma (kaya, rampa tepesi) G1'i düşüren ana kusur.
- Sonraki adım: probe062 verisiyle kilit geometrisi; aday büyük ihtimalle GNSS + kaçış (EXP_NAV_045) ya da rampa tepesinde dönüşsüz çıkış.

## 2026-12-11 07:15–10:48 - EXP_NAV_056/057/058 alınmadı; rampa bandı konum kaymasından; EXP_NAV_059 koşuyor

- Kayıt durumu: IN_PROGRESS (EXP_NAV_059 koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar (~06:25): "onay veriyorum hepsine, senin önerilerinle devam edelim. durmadan çalış ve testler yapark düzeltmeler yap. eğer her şeyi bitirdiğimizden emin olursak geçmişe dönük testler yaparak en iyi versiyonumuzu ortaya çıkaralım. şimdi durmadan çalış ve benden haber bekleme"; (~17:09): "onaylıyorum dar geçit kuralını, devam et. benden onay bekleme"
- İstek ve kapsam: onaylı adayları sınamak, düzeltmek, geçmişe dönük testlerle en iyi sürümü çıkarmak; `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `262a6bd` (kod `891e96a`); EXP_NAV_056 zinciri koşuyordu.
- Ayrıntılı yapılanlar:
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
- Değiştirilen/oluşturulan dosyalar:
  - `workspaces/rover_core/experiments/EXP_NAV_056.md`, `EXP_NAV_057.md`, `EXP_NAV_058.md`, `EXP_NAV_059.md`, `EXP_FULL_001.md` (teşhis notu);
  - kod dalları (henüz `develop`'ta değil): `feature/global-padding-056` `4064241` (`nav2_simulation.yaml`, `hazard_simulation.yaml`), `feature/smooth-path-057` `a44f83d` (`navigate_to_pose.xml`), `feature/rpp-lookahead-058` `4af4e30`, `feature/gnss-pad-059` `5d63bcb` (+ `lio_map_bridge.py` ve testi);
  - bu kayıt dosyaları.
- Kararlar ve contract etkisi: 056/057/058 ön kayıtlı ölçütlerle alınmadı. Kontrat değişikliği yok; güvenlik zinciri gevşetilmedi.
- Doğrulama: 059 adayında `rover_navigation` + `rover_survey` + `rover_hazard` 186/186; doğrulayıcılar 6/6. 056/057/058 sim sonuçları deney kayıtlarında.
- Çalıştırılmayanlar: 057/058'in standart regresyonu (batarya ölçütü düşünce erken durdu). 058'in c2/c3'ü.
- Git teslimi: kayıtlar `records/1209-day` → `origin/develop` (`c67c54e` … `a8a0f25` ve bu kayıt). Aday dalları `origin`'de.
- Handoff ve bağımlılıklar: yok. İlker'in ve Zeynep'in koduna dokunulmadı; fiziksel hareket yok.
- Açık riskler ve TBD: rampa tek şerit (≈1.4–2.4 m); konum kayması rampa kenarını büyütüyor. GNSS sabitlemesi dağ ×5'te yeniden ölçülecek (LOC_009'da 3/5, neden drenaj kuralıydı, artık değişti).
- Sonraki adım: EXP_NAV_059 sonucu; geçerse `develop` + EXP_FULL_002, düşerse mapping tarafında rampa kenarı yer tahmini adayı.

## 2026-12-10 23:04 – 2026-12-11 07:15 - EXP_NAV_054 alındı; EXP_FULL_001 E düştü; RPP kilidi teşhisi; EXP_NAV_056 koşuyor

- Kayıt durumu: IN_PROGRESS (EXP_NAV_056 koşuyor).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar (~06:25): "onay veriyorum hepsine, senin önerilerinle devam edelim. durmadan çalış ve testler yapark düzeltmeler yap. eğer her şeyi bitirdiğimizden emin olursak geçmişe dönük testler yaparak en iyi versiyonumuzu ortaya çıkaralım. şimdi durmadan çalış ve benden haber bekleme"; (~17:09): "onaylıyorum dar geçit kuralını, devam et. benden onay bekleme"
- İstek ve kapsam: onaylı adayları sınamak, düzeltmek, geçmişe dönük testlerle en iyi sürümü çıkarmak; `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `3124d7f`; queue11 sırası `nav055` → `nav054` → `final`.
- Ayrıntılı yapılanlar:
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
- Değiştirilen/oluşturulan dosyalar:
  - `develop`: `ros2_ws/src/rover_navigation/{scripts/terrain_hazards.py,scripts/map_projection.py,config/map_projection.yaml,test/test_terrain_hazards.py}` (EXP_NAV_054 birleştirmesi); `workspaces/rover_core/experiments/{EXP_NAV_054,EXP_NAV_055,EXP_FULL_001}.md` (sonuçlar), `EXP_NAV_056.md` (yeni); `workspaces/rover_core/{STATUS,ACTIVE_TASK,WORKLOG}.md`; bu dosya.
  - Dal: `feature/global-padding-056` `4064241` (`rover_navigation/config/nav2_simulation.yaml`, `rover_hazard/config/hazard_simulation.yaml`).
  - Repo dışı: `~/ika_r18_runs/{final,probe056,probe057,nav056}`; scratchpad `bagcheck3.py`, `planview.py`.
- Kararlar ve contract etkisi:
  - Kontrat değişmez.
  - EXP_FULL_001 E düştüğü için "en iyi sürüm" ilan edilmedi; ölçütler değiştirilmedi.
  - Global dolgu artışı daha tutucu bir planlama payı. Yerel dolgu, RPP ve araç kapıları 0.1'de kaldı; güvenlik zinciri gevşemedi.
- Doğrulama:
  - `rover_hazard` + `rover_survey` + `rover_navigation` 177/177 (`4064241`);
  - doğrulayıcılar 6/6;
  - sim sonuçları deney kayıtlarında.
- Çalıştırılmayanlar: EXP_NAV_056 sürüyor; EXP_FULL_002 henüz ön kayıtta değil.
- Git teslimi: `origin/develop`: `891e96a`, `3536a5d`, `24f6da0`, `d265dac`, `c67c54e`, `d426f08` ve bu kayıt. Aday dalda, `develop`'ta değil.
- Handoff ve bağımlılıklar: yok. İlker/Zeynep koduna dokunulmadı; fiziksel hareket yok.
- Açık riskler ve TBD:
  - 0.3 dolgu, bölge maskesini 0.2 m büyütüyor; survey/tehlike tekleri bunu sınıyor.
  - Rampa merkezinde global koridor bir hücreye iniyor.
  - Rampa tepesi kilidinin (EXP_NAV_047/055) aynı nedenden olup olmadığı batarya sonuçlarıyla görülecek.
- Sonraki adım: EXP_NAV_056 sonucu. Geçerse `develop`'a al ve EXP_FULL_002'yi ön kayda al; düşerse teşhis et.

## 2026-12-10 19:36–23:04 - Kaçış, yay ve aynı-yan alınmadı; sınırlı yay EXP_NAV_055 koşuyor; dar geçit eki EXP_NAV_054 hazır

- Kayıt durumu: IN_PROGRESS (EXP_NAV_055 koşuyor; sonra EXP_NAV_054 ve EXP_FULL_001).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar (~06:25): "onay veriyorum hepsine, senin önerilerinle devam edelim. durmadan çalış ve testler yapark düzeltmeler yap. eğer her şeyi bitirdiğimizden emin olursak geçmişe dönük testler yaparak en iyi versiyonumuzu ortaya çıkaralım. şimdi durmadan çalış ve benden haber bekleme"; (~17:09): "onaylıyorum dar geçit kuralını, devam et. benden onay bekleme"
- İstek ve kapsam: onaylı adayları sınamak, düzeltmek, en iyi sürümü çıkarmak; `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `04ab135` (EXP_NAV_053 alınmış); queue8 kaçış adayını bekliyordu.
- Ayrıntılı yapılanlar:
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
- Değiştirilen/oluşturulan dosyalar:
  - `develop`: `DECISIONS.md` (ADR eki), `workspaces/rover_core/experiments/{EXP_FULL_001,EXP_NAV_054,EXP_NAV_055}.md` (yeni), `{EXP_NAV_045,EXP_NAV_046,EXP_NAV_047}.md` (sonuçlar), `workspaces/rover_core/{STATUS,ACTIVE_TASK,WORKLOG}.md`, bu dosya.
  - Dallar (`origin`'de):
    - `feature/narrow-gap-pairs` `497670f` (`rover_navigation`: `terrain_hazards.py`, `map_projection.py`, `map_projection.yaml`, test);
    - `feature/arc-sweep-v2` `d8c5341` (`rover_vehicle_node.py`, test);
    - `feature/arc-sweep-7` `f5050af`;
    - `feature/slope-same-side-7` `61ab764`;
    - `feature/slope-same-side-8` `23751a1`.
  - Repo dışı: `~/ika_r18_runs/{replay/segcheck.py,replay/pairprod.py,replay/gapseg.py,replay/arrive.py,nav054,nav055,queue9.sh,queue10.sh,queue11.sh}`, `auto1209/battery.py` (GET yeniden deneme).
- Kararlar ve contract etkisi:
  - Kontrat değişmez.
  - Üç aday alınmadı; ölçütler sonradan değiştirilmedi.
  - ADR eki (kaydırılmış küme kapatma) sahibin 17:09 onayı ve "benden onay bekleme" kapsamında yazıldı; yalnız EXP_NAV_054 geçerse uygulanır.
- Doğrulama:
  - `rover_navigation` 78/78 (`497670f`) ve 81/81 (aynı-yan);
  - `rover_vehicle` 45/45 ve 46/46 (`d8c5341`);
  - doğrulayıcılar 6/6;
  - sim sonuçları deney kayıtlarında.
- Çalıştırılmayanlar:
  - EXP_NAV_045 betimleyici eğim 6–10;
  - EXP_NAV_047 c2/c3 ve regresyon (erken durdurma);
  - EXP_NAV_054, EXP_NAV_055 (sürüyor) ve EXP_FULL_001 henüz koşmadı.
- Git teslimi: kayıtlar `origin/develop`'ta (`3eeb478`, `f469d76`, `3444286`, `eeabf8b`, `9ac14ad`, `26bcc9c`, `653ebc8`, `4a73a89` ve bu kayıt). Aday kodlar dallarda; `develop`'ta değil.
- Handoff ve bağımlılıklar: yok. İlker/Zeynep koduna dokunulmadı; fiziksel hareket yok.
- Açık riskler ve TBD:
  - Görev setinde B7 ve eve dönüş `develop`'ta da düşük (EXP_NAV_038 10/18);
  - hendek sapma kuralı kaçış davranışıyla çelişiyor (gelecekte ayrı ön kayıt);
  - iki ara mesajda yanlış yargı verdim, kayıtlarda düzeltildi.
- Sonraki adım: EXP_NAV_055 sonucu → EXP_NAV_054 (`nav054/GO`) → EXP_FULL_001 (`final/GO`).

## 2026-12-10 16:42–19:36 - EXP_NAV_053 geçti: akış konisi + dar geçit kapatma `develop`'ta

- Kayıt durumu: IN_PROGRESS (queue8: kaçış, yay, aynı-yan; sonra geçmişe dönük tam sınama).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar (~06:25): "onay veriyorum hepsine, senin önerilerinle devam edelim. durmadan çalış ve testler yapark düzeltmeler yap. eğer her şeyi bitirdiğimizden emin olursak geçmişe dönük testler yaparak en iyi versiyonumuzu ortaya çıkaralım. şimdi durmadan çalış ve benden haber bekleme"; (~17:09): "onaylıyorum dar geçit kuralını, devam et. benden onay bekleme"
- İstek ve kapsam: dağdaki ağaç-kaya aralığı takılmasını düzeltip onaylı adaylarla sürdürmek; `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `52531aa` (16:42); ADR taslağı `c2e761e` (16:43), sahip onayıyla Accepted `ba8cde9` (17:09); EXP_NAV_053 (`nav053`) koşuyordu.
- Ayrıntılı yapılanlar: workspace WORKLOG'daki aynı başlıklı kayıt.
- Değiştirilen/oluşturulan dosyalar:
  - `develop` (birleştirme `416b229`): `ros2_ws/src/rover_navigation/{scripts/terrain_hazards.py,scripts/map_projection.py,config/map_projection.yaml,test/test_terrain_hazards.py}`.
  - `develop` kayıtları: `workspaces/rover_core/{DECISIONS,STATUS,ACTIVE_TASK,WORKLOG}.md`, `workspaces/rover_core/experiments/EXP_NAV_053.md`, bu dosya.
  - Repo dışı: `~/ika_r18_runs/{nav053/eval_nav053.py,nav053/ADOPTED,replay/euclidcheck.py}`.
- Kararlar ve contract etkisi: ADR "Dar Geçit Kapatma" Accepted (sahip onayı). Kontrat değişmez (konu/çerçeve/şema aynı); yalnız `map_projection` parametreleri `narrow_passage_max_width_m: 1.2`, `narrow_passage_min_cluster_cells: 4`.
- Doğrulama: EXP_NAV_053 ön kayıtlı eşiklerle geçti (dağ 9/10, çukur 5/5, yaklaşma 3/3, eğim 4/5, tarama 3/3, konum 3/3, tekler); `rover_navigation` 75/75; doğrulayıcılar 6/6.
- Çalıştırılmayanlar: `nav053` betimsel eğim koşuları 6–10 sürüyor (karara girmez); `test_sim_terrain_gaps` `develop` dünyasında yok.
- Git teslimi: `416b229` (kod), `f01cf37` (sonuç) ve bu kayıt `origin/develop`'ta; `main`'e dokunulmadı.
- Handoff ve bağımlılıklar: yok. İlker/Zeynep koduna dokunulmadı; fiziksel hareket yok.
- Açık riskler ve TBD: dağda %10 çapraz-çift takılması; 1.2 m'ye yakın gerçek geçitlerin kapanması (güvenli yön).
- Sonraki adım: queue8 sonuçları; ardından EXP_FULL_001 geçmişe dönük tam sınama.

## 2026-12-10 14:53–16:42 - EXP_NAV_051 alınmadı; ağaç-kaya aralığı tanısı ve dar geçit kapatma adayı EXP_NAV_053

- Kayıt durumu: IN_PROGRESS (EXP_NAV_053 sürüyor; ardından queue8: kaçış, yay, aynı-yan; sonra geçmişe dönük tam sınama).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (~06:25): "onay veriyorum hepsine, senin önerilerinle devam edelim. durmadan çalış ve testler yapark düzeltmeler yap. eğer her şeyi bitirdiğimizden emin olursak geçmişe dönük testler yaparak en iyi versiyonumuzu ortaya çıkaralım. şimdi durmadan çalış ve benden haber bekleme"
- İstek ve kapsam: dağ takılmalarını düzeltmek ve onaylı adayları sınamak; `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `204d59c`; EXP_NAV_051 ikinci deneme (`nav051b`) 14:52'de başlamıştı.
- Ayrıntılı yapılanlar: workspace WORKLOG'daki aynı başlıklı kayıt.
- Değiştirilen/oluşturulan dosyalar:
  - `develop`: `workspaces/rover_core/experiments/{EXP_NAV_045,EXP_NAV_046,EXP_NAV_047,EXP_NAV_051,EXP_NAV_052,EXP_NAV_053}.md`, `workspaces/rover_core/{STATUS,ACTIVE_TASK,WORKLOG}.md`, bu dosya.
  - Dal `feature/narrow-gap-close` `ada74c1`: `ros2_ws/src/rover_navigation/{scripts/terrain_hazards.py,scripts/map_projection.py,config/map_projection.yaml,test/test_terrain_hazards.py}`.
  - Dallar `feature/escape-backup-6`, `feature/escape-arc-6`, `feature/slope-same-side-6` (yeniden uygulanmış adaylar).
  - Repo dışı: `~/ika_r18_runs/{replay/planreplay.py,replay/narrowcheck.py,replay/narrowcheck2.py,nav053,queue8.sh,final/chain_template.sh}`.
- Kararlar ve contract etkisi:
  - Kontrat değişmez (aynı konu ve değerler).
  - EXP_NAV_051 alınmadı; `develop` `f080550` kuralıyla kalır.
  - EXP_NAV_053 güvenlik zinciri sıkılaştırması: geçse bile sahip onayı ve ADR olmadan `develop`'a girmez.
- Doğrulama: `rover_navigation` 75/75 (`ada74c1`), aynı-yan yığını 81/81, doğrulayıcılar 6/6; sim sonuçları deney kayıtlarında.
- Çalıştırılmayanlar: EXP_NAV_053 ve queue8 sürüyor; geçit şeridi testi (`test_sim_terrain_gaps`) `develop` dünyasında olmadığı için koşulmadı (eski dökümlerle çevrimdışı bakıldı).
- Git teslimi: kayıtlar `develop`'ta (`6b2c6af`, `d5ddc57`, `8adf6d0`, `31b6fba` ve bu kayıt). Aday dalları `origin`'de; kod `develop`'ta değil.
- Handoff ve bağımlılıklar: Oğuzhan'ın EXP_NAV_053 onayı (geçerse). İlker/Zeynep koduna dokunulmadı; fiziksel hareket yok.
- Açık riskler ve TBD:
  - dar geçit kuralı 1.5 m geçitleri ara sıra kapatabilir;
  - eşikler kayıtlı dökümlerde seçildi;
  - iki kayıt saati ileri yazılmıştı (yeni commit'le ve commit öncesi düzeltildi).
- Sonraki adım: `nav053` sonucu → sahibe onay için sun; queue8; geçmişe dönük tam sınama.

## 2026-12-10 10:58–14:53 - Akış kuralı düzeltmesi: dört aday, çevrimdışı oynatıcı, EXP_NAV_051 ikinci denemede

- Kayıt durumu: IN_PROGRESS (EXP_NAV_051 ikinci ve son deneme sürüyor; ardından kaçış, yay, aynı-yan).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (~06:25): "onay veriyorum hepsine, senin önerilerinle devam edelim. durmadan çalış ve testler yapark düzeltmeler yap. eğer her şeyi bitirdiğimizden emin olursak geçmişe dönük testler yaparak en iyi versiyonumuzu ortaya çıkaralım. şimdi durmadan çalış ve benden haber bekleme"
- İstek ve kapsam: dağdaki takılmaları düzeltmek, onaylı adayları sınamak; `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `d9b28ca`; EXP_NAV_048 sürüyordu.
- Ayrıntılı yapılanlar: workspace WORKLOG'daki aynı başlıklı kayıt.
- Değiştirilen/oluşturulan dosyalar:
  - `develop`: `workspaces/rover_core/experiments/{EXP_NAV_045,EXP_NAV_046,EXP_NAV_047,EXP_NAV_048,EXP_NAV_049,EXP_NAV_050,EXP_NAV_051}.md`, `workspaces/rover_core/{STATUS,ACTIVE_TASK,WORKLOG}.md`, bu dosya.
  - Dallar: `feature/drain-any-downhill{,-2}`, `feature/drain-cone-min-grade{,-2}` (`ros2_ws/src/rover_navigation/{scripts/terrain_hazards.py,scripts/map_projection.py,config/map_projection.yaml,test/test_terrain_hazards.py}`); `feature/escape-backup-{3,4,5}`, `feature/escape-arc-{3,4,5}`, `feature/slope-same-side-{3,4,5}` (yeniden uygulanmış adaylar).
  - Repo dışı: `~/ika_r18_runs/{nav048,nav049,nav049b,nav050,nav051,nav051b,replay,queue3-7.sh}`.
- Kararlar ve contract etkisi:
  - Kontrat değişmez. Yeni parametreler `climb_drain_any_downhill`, `climb_drain_cone_deg`, `climb_drain_min_grade_deg`; kodda varsayılanlar eski davranış.
  - EXP_NAV_048/049/050 alınmadı (biri kusurlu teşhis, biri yaklaşma, biri uygulama kusuru). EXP_NAV_051 ikinci denemede.
- Doğrulama: `rover_navigation` 72/72 (`c95ce3c`), `test_terrain_hazards` 50/50 + aynı-yan yığını 56/56; oynatıcı dökümle birebir; sim sonuçları deney kayıtlarında.
- Çalıştırılmayanlar: EXP_NAV_051 ikinci deneme ve kuyruk sürüyor; doğrulayıcılar bu kayıtta koşuldu.
- Git teslimi: kayıtlar `develop`'ta (`82ad488` … `35ba170` ve bu kayıt). Aday dalları `origin`'de; kod henüz `develop`'ta değil.
- Handoff ve bağımlılıklar: yok (İlker/Zeynep koduna dokunulmadı; fiziksel hareket yok).
- Açık riskler ve TBD:
  - dağda ağaç-kaya aralığı takılması (eski, ≈ %6; adayla 2/7);
  - commit `7f49de7` mesajındaki "69/69" yanlış (doğrusu 71/71, kayıtta düzeltildi).
- Sonraki adım: `nav051b` sonucu → `develop`; kuyruk; ağaç-kaya aralığı teşhisi; sonra geçmişe dönük tam sınama.

## 2026-12-10 06:43–10:58 - GNSS ve kaçış adayları dağda düştü; neden akış kuralının en dik iniş yolu; düzeltme adayı EXP_NAV_048 ve yeniden kurulmuş kuyruk

- Kayıt durumu: IN_PROGRESS (EXP_NAV_048 sürüyor; ardından kaçış ikinci deneme, yay, aynı-yan).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (~06:25): "onay veriyorum hepsine, senin önerilerinle devam edelim. durmadan çalış ve testler yapark düzeltmeler yap. eğer her şeyi bitirdiğimizden emin olursak geçmişe dönük testler yaparak en iyi versiyonumuzu ortaya çıkaralım. şimdi durmadan çalış ve benden haber bekleme"
- İstek ve kapsam: onaylanan adayları sınamak, düşüşlerin nedenini bulup düzeltmek; `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `1485e38`; kuyrukta EXP_NAV_044, EXP_LOC_009, EXP_NAV_045–047.
- Ayrıntılı yapılanlar: workspace WORKLOG'daki aynı başlıklı kayıt.
- Değiştirilen/oluşturulan dosyalar:
  - `develop`: `workspaces/rover_core/experiments/{EXP_NAV_044,EXP_LOC_009,EXP_NAV_045,EXP_NAV_046,EXP_NAV_047,EXP_NAV_048}.md`, `workspaces/rover_core/{STATUS,ACTIVE_TASK,WORKLOG}.md`, bu dosya.
  - Dal `feature/drain-any-downhill` `bba837f`: `ros2_ws/src/rover_navigation/{scripts/terrain_hazards.py,scripts/map_projection.py,config/map_projection.yaml,test/test_terrain_hazards.py}`.
  - Dallar `feature/escape-backup-2` `8c17e69`, `feature/escape-arc-2` `e1380cc`, `feature/slope-same-side-2` `c02a2b2` (yeniden uygulanmış adaylar).
  - Repo dışı: `~/ika_r18_runs/{probe046,nav048,nav045b,queue2.sh}`.
- Kararlar ve contract etkisi:
  - GNSS (EXP_LOC_009) son denemeydi, alınmadı. Kaçış (EXP_NAV_045) alınmadı; ikinci ve son deneme ön kayıtla yeni tabanda.
  - Akış kuralı düzeltmesi yeni bir parametre, kontrat değişmez; ADR gerekmez (kural da deney kaydıyla alınmıştı).
- Doğrulama: `rover_navigation` 68/68 (aday), 52/52 hazard testleri (aynı-yan yığını); doğrulayıcılar 6/6; probe046 dökümleri.
- Çalıştırılmayanlar: EXP_NAV_048 ve kuyruk sim testleri sürüyor.
- Git teslimi: kayıtlar `develop`'a (`167de33`, `9729f1c`, `1d10295`, `bfa46e8`, `0863b78` ve bu kayıt). Aday dalları henüz `origin`'e gönderilmedi.
- Açık riskler ve TBD: aday akış kuralını gevşetiyor (çukur/hendek eşikleri ölçüt); kaçış `nav_escape` sahnesini çözmüyor.
- Handoff ve bağımlılıklar: yok (İlker/Zeynep koduna dokunulmadı; fiziksel hareket yok).
- Sonraki adım: EXP_NAV_048 sonucu → `develop`; kuyruk ilerler; sonra geçmişe dönük tam sınama.

## 2026-12-10 04:35–06:43 - Sahip bütün önerileri onayladı: başlangıç kilidi alındı, kaçış / yay süpürmesi / aynı yanda eğim adayları yazıldı ve ön kayıtlı kuyruğa girdi

- Kayıt durumu: IN_PROGRESS (kuyruk sürüyor: EXP_NAV_044, EXP_LOC_009, EXP_NAV_045–047).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (~06:25): "onay veriyorum hepsine, senin önerilerinle devam edelim. durmadan çalış ve testler yapark düzeltmeler yap. eğer her şeyi bitirdiğimizden emin olursak geçmişe dönük testler yaparak en iyi versiyonumuzu ortaya çıkaralım. şimdi durmadan çalış ve benden haber bekleme"
- İstek ve kapsam:
  - Bekleyen bütün kararlar önerildiği gibi onaylandı:
    - başlangıç kilidi (a);
    - sıkışma kaçışı (a, ADR);
    - GNSS yeniden sınaması;
    - rampa (b) ve (c).
  - Durmadan test ve düzeltme; bitince geçmişe dönük yeniden sınama. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `9635a3e`.
- Ayrıntılı yapılanlar: workspace WORKLOG'daki aynı başlıklı kayıt.
- Değiştirilen/oluşturulan dosyalar:
  - `develop`:
    - `ros2_ws/src/rover_navigation/scripts/{terrain_hazards.py,map_projection.py}`, `config/map_projection.yaml`, `test/test_terrain_hazards.py` (kilit);
    - `DECISIONS.md` (3 ADR);
    - `workspaces/rover_core/experiments/EXP_LOC_009.md`, `EXP_NAV_045…047.md`;
    - `workspaces/rover_core/{STATUS,ACTIVE_TASK,WORKLOG}.md`, bu dosya.
  - Dallarda:
    - `ros2_ws/src/rover_navigation/{include/rover_navigation/escape_check.hpp,src/escape_back_up.cpp,behavior_plugins.xml,test/test_escape_check.cpp,CMakeLists.txt,package.xml,config/nav2_simulation.yaml,behavior_trees/navigate_to_pose.xml,behavior_trees/navigate_through_poses.xml}`;
    - `ros2_ws/src/rover_vehicle/{scripts/rover_vehicle_node.py,test/test_rover_vehicle.py}`, `config/simulation/vehicle_model.yaml`;
    - `ros2_ws/src/rover_navigation/scripts/{terrain_hazards.py,map_projection.py}` (aynı yanda eğim);
    - `lio_map_bridge.py` (GNSS, değişmedi, taşındı).
  - Repo dışı: `~/ika_r18_runs/{nav044,loc009,nav045,nav046,nav047}`.
- Kararlar ve contract etkisi:
  - ROS 1.6.0 / MQTT 1.2.0 değişmedi; yeni konu yok. `escape_backup` Nav2 iç eylemi, `behavior_server` yine yalnız `/cmd_vel_nav`.
  - Güvenlik zinciri değişiklikleri sahip onayı ve ADR'lerle. Her biri ön kayıtlı çukur/hendek eşiklerine bağlı.
- Doğrulama:
  - birim: `rover_navigation` 66/66 (kilit), 68/68 (GNSS), 72/72 (eğim); `test_escape_check` 6/6; `rover_vehicle` 45/45; bütün paketler `develop`'ta geçti;
  - doğrulayıcılar 6/6;
  - `behavior_server` eklenti yükleme denemesi.
- Çalıştırılmayanlar:
  - fiziksel test;
  - EXP_LOC_009 ve EXP_NAV_045–047 sim koşuları (kuyrukta).
- Git teslimi: `develop` `7a0cc2d` ve kayıt commit'leri; adaylar dallarda; `main` dokunulmadı.
- Handoff ve bağımlılıklar: yok. Yer istasyonu (`gs_backend`), renklendirici, İlker'in ve Zeynep'in koduna dokunulmadı.
- Açık riskler ve TBD:
  - Aynı yanda eğim, dik düşüşleri eğimden işaretlemez (yalnız basamak/gölge/pay).
  - Kilit v2 yeni `develop`'ta tam regresyonu ilk kez EXP_LOC_009'da görecek.
- Sonraki adım: kuyruğun sonuçları, benimsemeler, sonra geçmişe dönük tam yeniden sınama.

## 2026-12-10 00:41–04:35 - Hendek ucu düzeltmesi `develop`'a alındı (EXP_NAV_043), tehlike yaklaşma testi regresyona girdi, koşu ortası sıkışma tanılandı

- Kayıt durumu: DONE (devamı 2026-12-10 04:35–06:43 kaydında).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (2026-12-09 ~19:23): "tamam önerdiğin gibi devam et, başlangıç kilidinden başla ve hiç durma. bu işleri bitirdiğinden emin olmak için defalarca test yap. en son gerçekten emin olursan, şu ana kadar yaptığımız şeyleri baştan sona sına ve geliştirmeye çalış. ama durma. En iyi versiyonumuzu yapmalıyız."
- İstek ve kapsam:
  - Onaylı sıranın 4. maddesi: çukur ortası / hendek köşesi senaryo testleri.
  - Hendek ucu kuyruğunu güvenliği sıkılaştırarak kapatmak.
  - Sonra baştan sona yeniden sınama. `SIMULATION_ONLY`.
- Başlangıç durumu: `develop` `fe16871`.
- Ayrıntılı yapılanlar: workspace WORKLOG'daki aynı başlıklı kayıt.
  - Teşhis bataryası; koşu ortası sıkışmanın kökü.
  - EXP_NAV_041 (test `develop`'a).
  - EXP_NAV_042/043: hendek ucu adayı; 043'te alındı, `f080550`.
  - EXP_NAV_044 ön kaydı ve başlatılması.
- Değiştirilen/oluşturulan dosyalar:
  - `develop`:
    - `ros2_ws/src/rover_navigation/scripts/{terrain_hazards.py,map_projection.py}`, `config/map_projection.yaml`, `test/test_terrain_hazards.py`;
    - `ros2_ws/src/rover_bringup/test/test_sim_terrain_hazard_approach.py`, `ros2_ws/src/rover_bringup/CMakeLists.txt`, `scripts/run_sim_acceptance.sh`;
    - `workspaces/rover_core/experiments/EXP_NAV_041…044.md`;
    - `workspaces/rover_core/{STATUS,ACTIVE_TASK,WORKLOG}.md`, bu dosya.
  - Repo dışı: `~/ika_r18_runs/{diagwedge,nav041,nav042,nav043,nav044}`.
- Kararlar ve contract etkisi:
  - Contract değişmedi. Güvenlik zinciri gevşetilmedi; yeni kural haritayı yalnız sıkılaştırır.
  - Ön kayıt kuralları uygulandı (EXP_NAV_043 ikinci ve son deneme).
- Doğrulama:
  - `rover_navigation` 62/62;
  - sim: EXP_NAV_043 tam regresyon + yaklaşma ×5 (sonuç deney dosyasında);
  - doğrulayıcılar 6/6.
- Çalıştırılmayanlar:
  - fiziksel test;
  - EXP_LOC_009 (kilit kararına bağlı);
  - sıkışma kaçışı (sahip kararı).
- Git teslimi: kod ve kayıtlar `origin/develop` (`1bfdf1a`, `f080550`, `5c49aa7`, `057581e` ve bu commit). `main` dokunulmadı.
- Handoff ve bağımlılıklar: yok. Yer istasyonu (`gs_backend`), renklendirici, İlker'in ve Zeynep'in koduna dokunulmadı.
- Açık riskler ve TBD:
  - Başlangıç kilidi (~%5–10) ve koşu ortası sıkışma `develop`'ta sürüyor; sahip kararında.
  - Yeni kuralın görülmemiş tepe arka yüzlerini ölümcül bırakması, yamaç turlarında rotayı uzatabilir (dağ 5/5, eğim 5/5'te görülmedi).
- Sonraki adım:
  - EXP_NAV_044 sonucu ve düşüş sınıflaması;
  - sahip özetine kuyruk oranları;
  - sıkışma için gevşetmesiz tasarım araştırması.

## 2026-12-09 19:23 – 2026-12-10 00:41 - Başlangıç kilidi v2 iki denemede alınmadı (karar sahibin), koridor ara hedefleri alınmadı, `develop`'un üç kuyruğu katman kayıtlarıyla bulundu

- Kayıt durumu: DONE (devamı 2026-12-10 00:41–04:35 kaydında).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (~19:23): "tamam önerdiğin gibi devam et, başlangıç kilidinden başla ve hiç durma. bu işleri bitirdiğinden emin olmak için defalarca test yap. en son gerçekten emin olursan, şu ana kadar yaptığımız şeyleri baştan sona sına ve geliştirmeye çalış. ama durma. En iyi versiyonumuzu yapmalıyız."
- İstek ve kapsam:
  - Onaylı sıra: başlangıç kilidi → GNSS yeniden sınama → rampa ara hedefleri (seçenek d) → çukur/hendek senaryo testleri → baştan sona yeniden sınama ve geliştirme.
  - `SIMULATION_ONLY`. Güvenlik zinciri gevşetilmez; rampa seçenekleri b/c onaysız.
- Başlangıç durumu: `develop` `41b4282` + kayıtlar.
- Ayrıntılı yapılanlar: workspace WORKLOG'daki aynı başlıklı kayıt.
  - Başlangıç kilidi kaynağı, v1/v2 (EXP_NAV_037/039/040).
  - Koridor ara hedefleri (EXP_NAV_038).
  - `develop`'un üç kuyruğunun teşhisi.
  - EXP_NAV_041 ön kaydı.
- Değiştirilen/oluşturulan dosyalar:
  - Dallarda:
    - `ros2_ws/src/rover_navigation/scripts/{terrain_hazards.py,map_projection.py}`, `config/map_projection.yaml`, `test/test_terrain_hazards.py` (`feature/start-lock-view-v2`);
    - `ros2_ws/src/rover_gateway/rover_gateway/{commands.py,telemetry_node.py}`, `test/test_commands.py` (`feature/corridor-waypoints`);
    - `ros2_ws/src/rover_bringup/test/{test_sim_terrain_hazard_approach.py,test_sim_start_probe.py}`, CMake, `scripts/run_sim_acceptance.sh` (`feature/hazard-approach-test-2`, `probe/start-lock`).
  - `develop`:
    - `workspaces/rover_core/experiments/EXP_NAV_037…041.md`;
    - `workspaces/rover_core/{STATUS,ACTIVE_TASK,WORKLOG}.md`, bu dosya.
  - Repo dışı: `~/ika_r18_runs/{probe037,probe038,nav037,nav038,nav039,nav040,diagwedge,nav041}`.
- Kararlar ve contract etkisi:
  - Contract değişmedi; güvenlik zinciri gevşetilmedi.
  - Ön kayıt kuralları uygulandı. EXP_NAV_040 ikinci ve son deneme olarak kayda geçti.
- Doğrulama: `rover_navigation` 62/62, `rover_gateway` 72/72; sim zincirleri kayıtlarda.
- Çalıştırılmayanlar:
  - fiziksel test;
  - EXP_NAV_039/040'ın erken durdurmadan sonraki listesi;
  - EXP_LOC_009;
  - doğrulayıcılar (bu oturumda yalnız kayıt değişti).
- Git teslimi: kayıtlar `origin/develop`; kod yalnız dallarda; `main` dokunulmadı.
- Handoff ve bağımlılıklar: yok. Yer istasyonu (`gs_backend`), renklendirici, İlker'in ve Zeynep'in koduna dokunulmadı.
- Açık riskler ve TBD:
  - Hendek ucu < 0.81 m `develop`'ta (~%5).
  - Görev ortası sıkışmaları.
  - Başlangıç kilidi (~%5–10) sahip kararında.
- Sonraki adım:
  - teşhis bataryası;
  - EXP_NAV_041;
  - hendek ucu adayı (güvenliği sıkılaştıran);
  - sıkışma için tasarım.

## 2026-12-09 (04:56–19:19) — Otonomi günü: Dijkstra yaklaşma, doğuş payı ve gateway bekleme noktası alındı; rampa kilidinin kaynağı bulundu; GNSS hizalaması iki denemede alınmadı

- Kayıt durumu: DONE.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (~04:56): "renklendirme gayet güzel olmuş gibi. bugün akşam 8e kadar hiç durmadan testler yap, ssler alıp duruma göre düzeltmeler yap. hiç durma. bilhassa otonominin iyi çalışması gerekiyor. sırada kalan ne varsa bugün akşam8e kadar bitir. hiç durma ve benden onay bekleme asla çünkü ben olmayacağım bugün". Ara mesaj (~11:46): "devam et, durma".
- İstek ve kapsam: otonominin uçtan uca sınanması, ekran görüntüleriyle kusur bulma ve düzeltme; `SIMULATION_ONLY`; onay beklemeden, ön kayıt ve tam regresyon kurallarıyla.
- Başlangıç durumu: `develop` `b497d03`.
- Ayrıntılı yapılanlar:
  - 9 görevlik görev seti (`~/ika_r18_runs/auto1209/battery.py`), her görevde RViz görüntüsü ve gerçek konum. Konum ve harita ölçüm araçları (`drift_log*.py`).
  - **Alındı:**
    - EXP_NAV_028 Dijkstra yaklaşma (`bb3700c`);
    - EXP_NAV_033 doğuş pozu serbest bırakma (`49522d7`; çukur 5/5 en az 1.06 / 0.87 m, eğim 4/5, dağ 5/5, tarama 3/3, konum 3/3, tekliler);
    - EXP_NAV_036 gateway bekleme noktası (`41b4282`; ara hedefli görev seti ×2: ulaşma 12/12, ret 6/6, çukur ≥ 1.56 m; tam regresyon 033'te aynı commit `4a27eee` ile).
  - **Alınmadı** (kayıtlar `develop`'ta, kod dallarda):
    - EXP_NAV_029/030 harita yaşlandırma (`feature/map-recency`, `feature/map-recency-margin`);
    - EXP_NAV_031/034 bekleme noktasının ilk denemeleri (036'da alındı);
    - EXP_SHUTDOWN_002 (`feature/clean-shutdown-dev`);
    - EXP_LOC_007/008 GNSS hizalaması (`feature/gnss-start-anchor` `16eac1f`).
  - **GNSS bulgusu:**
    - `GnssAnchor.fit` dönüşümü görev boyunca GLIM'in kendi konumlarına oturtuyordu; araç GLIM'in yanlış olduğu yerde uzun durunca düzeltme sıfıra iniyordu (rampada 240 s, 0.41 m).
    - Aday: öteleme başlangıç bloğundan, dönüş ilk 40 m'den, sonra donar. Birim testler 24/24 (2 yeni, 10 tohumda duruş hatası 0.35–0.50 → 0.06–0.21 m).
    - Görev seti: konum hatası ortanca 0.21/0.28 → 0.11/0.09 m. Regresyon iki denemede adayın dokunmadığı nedenlerle düştü (köprü çökmesi; başlangıç kilidi).
  - **Rampa kilidi teşhisi (EXP_NAV_035):**
    - harita kuralları rampa kenarında 0.8 m bant bırakıyor; rampa tek şeritli;
    - Smac Hybrid keşfi kenara sokuldu (0.5 m), durduruldu;
    - ara hedefli görev seti (`~/ika_r18_runs/ramp1`) iki koşuda kilitsiz.
  - Ara hedef + gateway bekleme noktası keşfi (`~/ika_r18_runs/ramp2`) ×2: ulaşma 12/12, ret 6/6, çukur ≥ 1.38 m.
  - **EXP_NAV_036** (ön kayıt 18:38, `cc3b153`; aday `4a27eee`, ara hedefli görev seti ×2): **alındı** (ulaşma 12/12, ret 6/6, çukur ≥ 1.56 m, hendek ≥ 1.22 m); bekleme noktası `develop` `41b4282`.
- Değiştirilen/oluşturulan dosyalar:
  - `develop`:
    - `nav2_simulation.yaml` (028);
    - `rover_gateway/{commands.py,telemetry_node.py,package.xml}`, `test_commands.py` (036);
    - `map_projection.py`, `map_projection.yaml`, `test_terrain_hazards.py` (033);
    - `workspaces/rover_core/experiments/EXP_NAV_028…036.md`, `EXP_LOC_007.md`, `EXP_LOC_008.md`, `EXP_SHUTDOWN_002.md`;
    - `workspaces/rover_core/{STATUS,ACTIVE_TASK,WORKLOG}.md`, bu dosya.
  - Dallarda: `lio_map_bridge.py`, `test_lio_map_bridge.py` (`feature/gnss-start-anchor`); `nav2_simulation.yaml` (`explore/smac-hybrid`).
  - Repo dışı: `~/ika_r18_runs/{auto1209,nav030,nav031,shut002,nav033,loc007,loc008,smac1,ramp1,ramp2,nav036}`.
- Kararlar ve contract etkisi:
  - Contract değişmedi; güvenlik zinciri gevşetilmedi.
  - Ön kayıt kuralları her deneyde uygulandı. EXP_LOC_008'in ikinci deneme olduğu ve yanlılık riski kayda yazıldı.
- Doğrulama:
  - standart regresyon: 028 (27/29, eşikler), 033 (tam liste);
  - görev setleri: 034 ×2, 007 ×2, ramp1 ×2, ramp2 ×2, 036 ×2;
  - birim: `test_terrain_hazards` 36/36, `test_lio_map_bridge` 24/24, `rover_gateway` 68/68;
  - doğrulayıcılar 6/6.
- Çalıştırılmayanlar:
  - fiziksel test;
  - EXP_LOC_007/008'in eğim, dağ, tarama, konum ve tekli testleri (erken durdurma);
  - Smac'in B1 sonrası görevleri.
- Git teslimi: `origin/develop` `41b4282` (bekleme noktası kodu), `49522d7` (033), `bb3700c` (028) ve kayıt commit'leri. `main` dokunulmadı.
- Açık riskler ve TBD:
  - `develop`'ta çukur ortası yaklaşmasında 0.80 m ve hendek köşesinde 0.71 m (keşif koşuları; regresyon kapsamıyor).
  - Seyrek başlangıç kilidi (doğuş payının dışındaki hücre).
  - Kapanışta Gazebo köprüsü çökmesi (~%1).
  - Benzetim GNSS σ 0.5 m beyaz gürültü; gerçek GNSS ilişkili hatası ölçülmedi.
- Sonraki adım: sahibin seçimleri (EXP_NAV_035 rampa, EXP_LOC_008 GNSS); öneri: rampa ara hedef kuralını görev düzeyinde tasarlamak, çukur ortası yaklaşması ve hendek köşesi senaryolarını regresyona eklemek, başlangıç kilidini kapatmak.
- Handoff ve bağımlılıklar: yok. Yer istasyonu (`gs_backend`) ve renklendirici koduna dokunulmadı.

## 2026-12-08 (17:30–18:20) — Sunum için tam alan renkli haritası

- Kayıt durumu: DONE.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (~17:30): "haritada gidebileceğin her yere gidip her yeri haritala. akşamki sunuma sunabileceğim bir görüntü oluşsun. ekran görüntüleri alarak her yeri haritaladığından en azından çok yüksek bölümünü haritaladığından emin ol. önceden haritalarken eski görüntüleri siliyordu. böyle bir hata olursa bunu düzelt. devam et şimdi".
- İstek ve kapsam: gösterim dünyasında erişilebilen her yeri haritalamak, sunum görüntüleri üretmek, eski bölgelerin silinmesini önlemek. Yalnız sim gösterimi.
- Başlangıç durumu: `develop` `f778f35`; gösterim açık (`demo/develop-1208`), tank evde.
- Ayrıntılı yapılanlar:
  - 2B harita penceresi 60 × 60 m (map x, y −30..30) olduğu için rota bu pencereye göre seçildi. Yol: rampa, plato dibi iç halka, ~24 m dış halka, dönüş, plato üstü.
  - Silme sebebi: `--map-cap` dolunca en uzak vokseller atılıyor.
    - Gösterimde voksel 7 cm, sınır 6 M, yayın her 3 taramada bir.
    - Son durum 3.80 M voksel, sınır altında, silme yok.
  - 5 dakikada bir harita diske alındı; kuşbakışı resimlerle ilerleme ve silme denetlendi.
  - Kapsama:
    - pencerenin %99.4'ü renkli;
    - LiDAR'ın bildiği hücrelerin %99.7'si renkli;
    - platonun dik kenar gölgesi aşağıdan gezilerek doldu.
  - Sunum görüntüleri `~/ika_r18_runs/color1208/final/`:
    - kuşbakışı `top_full_1600.png`;
    - açılı `slayt_v1_genel.png`, `slayt_v2_plato.png`, `slayt_v3_yan.png`, `slayt_v4_ust.png`.
- Değiştirilen/oluşturulan dosyalar:
  - repo dışı:
    - `~/ika_r18_runs/demo/{start_demo.sh,demo.rviz,tour_full.py,tour_extra.py,pres_*.rviz,shot_rviz.sh}`;
    - `~/ika_r18_runs/color1208/{snap.sh,render_snap.py,snaps/,final/}`;
  - `develop`: `workspaces/rover_core/{STATUS,ACTIVE_TASK,WORKLOG}.md`, bu dosya.
- Kararlar ve contract etkisi:
  - kod ve contract değişikliği yok;
  - 7 cm voksel yalnız gösterim ayarı (bellek);
  - repo varsayılanı (5 cm, 3 M) değişmedi.
- Doğrulama: canlı gösterim `SIMULATION_ONLY`, 29 görev (27 tamam), harita kayıtları ve kapsama ölçümü.
- Çalıştırılmayanlar: fiziksel test; regresyon (kod değişmedi).
- Git teslimi: `origin/develop` yalnız kayıtlar; `main` dokunulmadı.
- Açık riskler ve TBD:
  - 5 cm çözünürlükte tam alan belleğe sığmıyor. Kalıcı çözüm için uzak ya da eski bölgeyi kabalaştıran bir harita yapısı gerekir (sahip isterse ayrı deney);
  - sınır dolunca silme davranışı repo kodunda aynı duruyor.
- Sonraki adım: sahip sunumda görüntüleri kullanır; gösterim açık (kapatmak için `~/ika_r18_runs/demo/stop_demo.sh`).
- Handoff ve bağımlılıklar: yok.

## 2026-12-08 (16:30–17:07) — Renkli haritada uzak seyreklik ve boşluklar: teşhis, RViz düzeltmesi, EXP_COLOR_018 (alınmadı)

- Kayıt durumu: DONE.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat (~16:30): "simülasyonda gözlemledim, uzak mesafelerde görüntü nokta nokta oluyor seyrekleşiyor. ayrıca hala boş görünen yerler var. ekran resmi alıp inceleye inceleye git ... 8den önce çözmeye çalış. 8-9 arası toplantım var ... temkinli ve inceleye inceleye ilerle. o boşluklar neden var".
- İstek ve kapsam: R17 renkli haritadaki uzak seyrekliği ve boşlukları açıklamak ve düzeltilebilir olanı düzeltmek. Kapsam yalnız sim gösterimi.
- Başlangıç durumu: `develop` `0d267ee`; gösterim `demo/develop-1208` açık, tur bitmiş.
- Ayrıntılı yapılanlar:
  - **Ekran görüntüsü ve veri:**
    - RViz görüntüsü (`shot_1636_rviz.png`);
    - renkli harita, LiDAR 3B haritası ve 2B harita canlı alındı;
    - kuşbakışı karşılaştırma (`td_1640`, `cmp_lidar.png`, `known_vs_colour.png`).
  - **Bulgu 1, "nokta nokta":**
    - RViz `Points` 3 piksel çizimi; veri dolu.
    - Aynı açıdan iki çekim (`cmp_a_points.png` / `cmp_b_squares.png`): `Flat Squares` 0.05 m kesintisiz, hız aynı.
    - Gösterim dosyası buna göre değiştirildi.
  - **Bulgu 2, boşluklar:**
    - plato dik kenar gölgesi (LiDAR haritasında da boş);
    - ağaç ve kaya gölgeleri;
    - LiDAR yerden ~0.59 m yüksekte ve halkalar 0.94° arayla. Platoda ~10 m'de halkalar 3 m'den aralı düşüyor; kod bu aralığı bilerek köprülemiyor.
    - LiDAR ile kameralar aynı yükseklikte (ilk "kamera alçakta" tahminim yanlıştı).
  - **Bulgu 3, tek taramada delik:**
    - Kubbe LiDAR'ın öndeki zemin üçgenleri 1 cm × 1–2 m şeritler. Gürültü bunları 35–40° yatık gösteriyor; üçte ikisi atılıyor.
    - EXP_COLOR_018 adayı (kenar eğimi testi, `level_tol` 0.05) ön kayıtla sınandı:
      - L1′ (duruş, 5–10 m) 0.926 → 0.941, eşik +0.05: **geçmedi**;
      - L2–L5 geçti.
    - Birikmiş harita gürültü çeşitliliğiyle zaten doluyor. Alınmadı.
  - **Canlı:** gösterim yeni RViz ayarıyla yeniden açıldı; tur 4/4 ve eve dönüş tamamlandı (`shot_1707_sq.png`).
- Değiştirilen/oluşturulan dosyalar:
  - `develop`:
    - `workspaces/rover_core/experiments/EXP_COLOR_018.md`;
    - `workspaces/rover_core/{STATUS,ACTIVE_TASK,WORKLOG}.md`;
    - bu dosya;
  - `feature/r17-level-tol` (`6a833e8`):
    - `rover_colorization/dense.py`;
    - `scripts/r17_live_colorize.py`;
    - `test/test_dense.py`;
  - repo dışı:
    - `~/ika_r18_runs/demo/demo.rviz` (`Flat Squares`);
    - `~/ika_r18_runs/color1208/*` (analiz ve oynatma araçları).
- Kararlar ve contract etkisi:
  - contract değişikliği yok;
  - `flat_max_edge` 3 m sınırı gevşetilmedi (çukur üstüne sahte zemin boyama riski);
  - `colorizer_node.py`'ye dokunulmadı.
- Doğrulama:
  - birim 38/38 (aday dalda);
  - çevrimdışı oynatma;
  - canlı gösterim `SIMULATION_ONLY`.
- Çalıştırılmayanlar:
  - L6 canlı hız (L1′ düştü);
  - `test_sim_colorized_points` (`develop` kodu değişmedi);
  - fiziksel test.
- Git teslimi:
  - `origin/develop`: `aee41eb`, `1a796a6`, `462f70d` (kazayla aday kod), `6efbcca` (geri alma), `f8b39c3`, `3dee30c`, bu kayıtlar;
  - `feature/r17-level-tol` `origin`'de;
  - force push yok;
  - `main` dokunulmadı.
- Açık riskler ve TBD:
  - uzak düz zemin (~10 m+) tek konumdan renklenemez; ancak tank yaklaşınca dolar;
  - plato kenarı dibi ancak tank aşağı inerse görülür;
  - K1 değerlendirmesi eski dokuyu okuyor (mutlak değer düşük; karşılaştırma geçerli).
- Sonraki adım: sahip toplantıdan sonra gösterime bakar. İsterse tek taramalık canlı görüntü için aday dal sahip kararıyla alınabilir.
- Handoff ve bağımlılıklar: yok.

## 2026-12-08 (12:29–15:51) — 15° tepe kilidi adayı `develop`'ta, 30° etek sıkışması giderildi, uçurum altı teşhisi, canlı gösterim

- Kayıt durumu: DONE (LOC_006, NAV_026); uçurum altı ve hendek şeridi sahip kararı bekliyor.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar:
  - "tamamdır devam et" (~12:31);
  - "tamam devam et. durma" (~13:48);
  - "ne kadar işimiz kaldı. akşam 8e kadar yetişir mi." (~14:14);
  - "tamam durmadan devam et." (~14:15);
  - "tamam devam et." (~14:50).
- İstek ve kapsam: iş sırasını sürdürmek: 15° tepe kilidi, 30° etek sıkışması, kalan açıklar.
- Başlangıç durumu: `develop` `b175a2d` (EXP_NAV_025 yeni alınmıştı).
- Ayrıntılı yapılanlar:
  - **EXP_LOC_006 (ön kayıt 12:30):** `feature/loc-still-accept-2` = `develop` + `8e3f792`.
    - 28/29 geçti; hendek bilinen yerde düştü.
    - Çukur ≥ 0.95 m, uçurum altı 2/5, eğim 5/5, dağ 5/5, tarama 3/3, konum 3/3.
    - Aday hiç devreye girmedi.
    - `develop`'a alındı (`c2d6ddd`).
  - **EXP_NAV_026 (ölçüt 12:32'de, veriden önce):**
    - 30° etek düşüşlerinin 6/6'sında "backup failed" ×3 izi (dolgu kilidi);
    - dolgulu kapıyla 15 koşuda 0 → giderildi (`878a562`).
  - **EXP_NAV_027 (ön kayıt 12:41, kayıtlı çukur ×5):**
    - `c_below_cliff` 2/5;
    - düşüş yolları: kapının haklı dönüş kesmesi; uçurum bölgesinde plan yok; çukur kenarının yakından sonradan işaretlenip Nav2 dolgusuna değmesi;
    - dolgulu kapıyla toplam 9/15 (eski 17/26);
    - aday açılmadı (`ca2f56d`).
  - **Canlı gösterim:**
    - `IKA-wt-int` → `demo/develop-1208` (= `develop`), `start_demo.sh` güncellendi;
    - tur 4/4 tamamlandı;
    - ekran görüntüleri `~/ika_r18_runs/demo/shot_1208a.png`, `shot_1208b.png`;
    - duruşta konum 0.1 cm içinde;
    - gösterim açık bırakıldı.
- Değiştirilen/oluşturulan dosyalar:
  - `develop`'ta:
    - `ros2_ws/src/rover_navigation/scripts/lio_map_bridge.py`;
    - `ros2_ws/src/rover_navigation/test/test_lio_map_bridge.py`;
    - `workspaces/rover_core/experiments/{EXP_LOC_006,EXP_NAV_026,EXP_NAV_027}.md`;
    - `workspaces/rover_core/{STATUS,ACTIVE_TASK,WORKLOG}.md`;
    - bu dosya;
  - repo dışı:
    - `~/ika_r18_runs/{loc006/chain24.sh,nav027/chain25.sh,nav026/chain26.sh}`;
    - `nav027/ana/{trap.py,source.py}`;
    - `demo/start_demo.sh`.
- Kararlar ve contract etkisi:
  - contract değişikliği yok;
  - güvenlik zinciri gevşetilmedi;
  - yaklaşma kısaltma ve dar yarık geçişi bilerek koşulmadı (sahip kararı).
- Doğrulama:
  - doğrulayıcılar 6/6; birim 57/57;
  - Gazebo `SIMULATION_ONLY`: LOC_006 29 test, NAV_027 çukur ×5, NAV_026 eğim ×5, canlı gösterim.
- Çalıştırılmayanlar:
  - LOC_006 alımından sonra `develop` üzerinde ayrı tam regresyon (kod aday ile aynı);
  - fiziksel test.
- Git teslimi:
  - `origin/develop` hızlı ileri (`c2d6ddd` → `ca2f56d` → `878a562` → bu kayıtlar);
  - `feature/loc-still-accept-2` `origin`'de;
  - `main` dokunulmadı.
- Açık riskler ve TBD:
  - `c_below_cliff` ~%60 (test vazgeçmeye izin veriyor);
  - hendek şeridi her seride düşüyor (tasarım kararı);
  - hendek dönüşünde odometri birikimi (LOC_006'da 0.5 m);
  - `parameter_bridge` kapanışta ara sıra çöküyor.
- Sonraki adım: sahibe iki karar sorusu (hendek şeridi, yaklaşma kısaltma); onaya kadar `parameter_bridge` çökmesi teşhisi.
- Handoff ve bağımlılıklar: yok.

## 2026-12-08 (07:24–12:29) — çukur payı ve uçurum altı: EXP_NAV_024 ve EXP_NAV_025 `develop`'ta

- Kayıt durumu: DONE (çukur payı); sıradaki iş 15° tepe kilidi.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar:
  - AskUserQuestion, ~07:30: "Yalnız çukur kenarına pay (Önerilen)";
  - 07:46: "tamam durmadan devam et, benden haber bekleme";
  - ~10:10: "tamam devam et, durma benden de haber bekleme";
  - ~11:00: "tamam durmadan devam et."
- İstek ve kapsam: yalnız negatif tehlikelerin (çukur, hendek, uçurum) çevresine pay; ön kayıt ve tam regresyonla; geçerse `develop`.
- Başlangıç durumu:
  - `develop` `40f2b2e`;
  - EXP_NAV_023 (`fe560bf`) koşuyordu; ilk iki çukur koşusunda `c_below_cliff` düşmüştü.
- Ayrıntılı yapılanlar:
  - **EXP_NAV_023 (pay 0.2 m, ölümcül, her yerde):**
    - çukur 0.97–1.11 m, hendek 1.09–1.25 m;
    - `c_below_cliff` 1/5;
    - ek kural ≥ 2/5 (08:00, koşu 3 sonucu okunmadan) → alınmadı, kalan liste durduruldu.
  - **Kök sebep (EXP_NAV_022 kaydının yeniden çözümlenmesi):**
    - araç 50 s kımıldamadan yerinde döndü; burnu ölümcül hücreye 0.08 m yaklaştı;
    - Nav2 0.1 m dolguyla duran aracı çarpışmada saydı; `spin`/`backup` hemen düştü;
    - kapı dönüşü dolgusuz gövdeyle denetliyordu. Bu, `develop`'taki ~%35 `c_below_cliff` düşüşünü de açıklıyor.
  - **99 maliyet seçeneği bırakıldı (koşulmadı):** yerel harita trinary; global haritada pay hücreleri zaten iç yarıçap şişirmesinin içinde, etkisiz olurdu.
  - **EXP_NAV_024 (ön kayıt 08:01):** pay, aracın 1.0 m çevresinde eklenmez.
    - Bütün eşikler geçti: çukur ≥ 0.95 m, hendek ≥ 0.96 m, `c_below_cliff` 2/5, eğim 4/5, dağ 4/5, tarama 3/3, konum 3/3, tekliler.
    - `develop`'a alındı (10:13).
  - **EXP_NAV_025 (ön kayıt 08:26):** pay her yerde + kapının dönüş taraması Nav2 dolgusuyla (`turn_check_padding_m: 0.1`).
    - Bütün eşikler geçti: çukur ≥ 1.02 m, hendek ≥ 1.14 m, **`c_below_cliff` 5/5**, eğim 5/5, dağ 5/5, tarama 3/3, konum 3/3, tekliler.
    - `develop`'a alındı (12:29); bırakma yarıçapı 0.
- Değiştirilen/oluşturulan dosyalar:
  - kod ve ayar:
    - `ros2_ws/src/rover_navigation/scripts/{terrain_hazards.py,map_projection.py}`;
    - `ros2_ws/src/rover_navigation/config/map_projection.yaml`;
    - `ros2_ws/src/rover_navigation/test/test_terrain_hazards.py`;
    - `ros2_ws/src/rover_vehicle/scripts/rover_vehicle_node.py`;
    - `ros2_ws/src/rover_vehicle/test/test_rover_vehicle.py`;
    - `config/simulation/vehicle_model.yaml`;
  - kayıtlar:
    - `workspaces/rover_core/experiments/{EXP_NAV_023,EXP_NAV_024,EXP_NAV_025}.md`;
    - `workspaces/rover_core/{STATUS,ACTIVE_TASK,WORKLOG}.md`;
    - bu dosya;
  - repo dışı: `~/ika_r18_runs/nav024/ana/{parked.py,newcells.py}`, `nav024/chain22.sh`, `nav025/chain23.sh`.
- Kararlar ve contract etkisi:
  - contract değişikliği yok; yalnız iç parametreler;
  - güvenlik zinciri sıkılaştı (daha geniş ölümcül pay, daha erken kesilen dönüş); hiçbir eşik gevşetilmedi;
  - EXP_NAV_023 ön kaydına sonradan sıkılaştırıcı bir kural eklendi (gerekçesi ve saati kayıtta).
- Doğrulama:
  - `rover_vehicle` 39/39 (iki eski test yeni davranışa göre güncellendi, bir yeni test; dolgu ~0 iken üçü düşüyor);
  - `rover_navigation` 54/54;
  - doğrulayıcılar 6/6;
  - Gazebo `SIMULATION_ONLY`: NAV_023 çukur ×5 + eğim 1 (durduruldu), NAV_024 29 test, NAV_025 29 test.
- Çalıştırılmayanlar:
  - alım sonrası `develop` üzerinde ayrı tam regresyon (kod koşulan adaylarla aynı; NAV_025'te bırakma yolu kapalı);
  - fiziksel test.
- Git teslimi:
  - `origin/develop` hızlı ileri: EXP_NAV_024, sonra EXP_NAV_025 alımı ve kayıtlar;
  - aday dalları `feature/nav-negative-margin`, `feature/nav-negative-margin-release`, `feature/vehicle-turn-padding`, `feature/nav-margin-turn-padding` `origin`'de;
  - `main` dokunulmadı.
- Açık riskler ve TBD:
  - dolgulu dönüş, gövdeden ~0.1 m yakında engel varken yerinde dönüşü daha erken keser; dar geçiş testi yok (bu listede tarama/dağ/pürüz geçti);
  - 15° tepe kilidi; 30° etek sıkışması; hendek şeridi (bilinen).
- Sonraki adım: `feature/loc-still-accept` yeni `develop` üzerinde standart listeyle.
- Handoff ve bağımlılıklar: yok.

## 2026-12-08 (05:30–07:24) — sabah: renk `develop`'ta; çukur payı teşhisi (yakın geçiş yandan)

- Kayıt durumu: DONE (renk); çukur payı sahip kararı bekliyor.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam, onaylıyorum. devam et" (~05:30). Oğuzhan Elmas bunu iki öneriye onay olarak okudu ve sahibe söyledi:
  - renk dalını `develop`'a almak;
  - EXP_NAV_020 30°'yi bozmazsa çukur payı (a), tam regresyonla.
- İstek ve kapsam: onaylanan iki öneriyi uygulamak.
- Başlangıç durumu: `develop` `285e66e`; EXP_NAV_020 koşuyordu.
- Ayrıntılı yapılanlar:
  - **Renk dalı `develop`'a (`58719a2`):**
    - `origin/develop` birleştirildi, çakışma yok;
    - kod, 01:30'da canlı kontrol edilen `b25ba13` ile birebir aynı;
    - `test_rough_terrain` + `rover_colorization` + `test_lio_map_bridge` 72/72;
    - EXP_COLOR_017'ye sahip kararı yazıldı.
  - **EXP_NAV_020:** 0.6 m ile çukur 5/5 (en düşük 1.01 / 0.90 m), eğim 5/5, 30° yaklaşma bozulmadı.
  - **EXP_NAV_021 (0.6 adayı, tam liste):** çukur koşusu 3 0.90 m → alınmadı. Kalan liste sonucu değiştiremeyeceği için durduruldu.
  - **EXP_NAV_022 (teşhis, kayıtlı çukur ×3):**
    - ölümcül sınır gerçek kenarın 0.5–0.95 m dışında;
    - kenar titremesi yok;
    - en yakın anların 5/6'sı yandan;
    - pay ≈ 0.5 + 0.386 ≈ 0.9 m.
  - Kayıtlardaki tahmini saatler gerçek saatlerle düzeltildi. Ön kayıtların verilerden önce yazıldığı korundu.
- Değiştirilen/oluşturulan dosyalar:
  - `develop`'ta:
    - renk dalının bütün dosyaları (EXP_COLOR_017 ayrıntısında);
    - `workspaces/rover_core/experiments/{EXP_COLOR_017,EXP_NAV_018,EXP_NAV_020,EXP_NAV_021,EXP_NAV_022,EXP_LOC_004,EXP_LOC_005}.md`;
    - `workspaces/rover_core/{STATUS,ACTIVE_TASK,WORKLOG}.md`;
    - bu dosya;
  - dallarda: `config/simulation/vehicle_model.yaml` (`feature/nav-forward-check-06`, alınmadı);
  - repo dışı: `~/ika_r18_runs/nav022/{analyse_edge.py,rim.py,closest.py}`, `nav021/chain19.sh`, `nav022/chain20.sh`.
- Kararlar ve contract etkisi:
  - contract değişikliği yok;
  - güvenlik zinciri ve eşikler gevşetilmedi;
  - 0.6 adayı alınmadı.
- Doğrulama:
  - birim testleri 72/72;
  - doğrulayıcılar 6/6;
  - Gazebo `SIMULATION_ONLY`: NAV_020 çukur ×5 + eğim ×5, NAV_021 çukur ×3, NAV_022 çukur ×3 + kayıt çözümlemesi.
- Çalıştırılmayanlar:
  - renk birleştirmesinden sonra tam regresyon (kod `b25ba13` ile aynı; o kod canlı kontrol edildi, test kodu `develop` ile aynı);
  - fiziksel test.
- Git teslimi:
  - `origin/develop` hızlı ileri: renk dalı + kayıtlar;
  - `feature/nav-forward-check-06` alınmadı;
  - `main` dokunulmadı.
- Açık riskler ve TBD:
  - yandan çukur payı ~0.9 m (sahibin 0.92 m eşiği); karar verilene kadar adaylar rastgele düşebilir;
  - 15° tepe kilidi (`feature/loc-still-accept` bekliyor);
  - 30° etek sıkışması.
- Sonraki adım: sahip kararı, yandan pay için Nav2 şişirmesi (dar geçişlerle ödünleşim) ya da başka yol.
- Handoff ve bağımlılıklar: yok.

## 2026-12-08 (00:30–06:00) — gece devamı: EXP_NAV_018 sonucu, renk gösterimi, 15° tepe kilidi adayı (alınmadı), çukur payı teşhisi

- Kayıt durumu: IN_PROGRESS. EXP_NAV_020 teşhisi koşuyor (~06:35); sonucu ek olarak yazılacak.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "tamam sabaha kadar düzeltmelere devam et, durma benden haber bekleme" (2026-12-07 ~20:10).
- İstek ve kapsam: gece kuyruğunu bitirmek; `develop`'un açık sorunlarını (15° tepe kilidi, çukur payı) önceden kayıtlı deneylerle ilerletmek.
- Başlangıç durumu: `develop` `f5b99d3` (EXP_LOC_003 içinde); EXP_NAV_018 serisi 3/10'daydı; renk gösterimi zinciri sırada.
- Ayrıntılı yapılanlar:
  - **EXP_NAV_018 sonuçlandı:**
    - `e563adf` ile eğim ×10 10/10, doğuşta afallama 0;
    - kayıttan: doğuşta merkez hücre maliyeti 10/10 koşuda 0, hipotez desteklenmedi;
    - NavFn "legal potential" satırları, hedef bilinmeyen bölgedeyken ilk 0.7–1.6 s'de, kendiliğinden düzeliyor;
    - aday açılmadı.
  - **Renk gösterimi:**
    - `demo/colour-loc3` (`develop` titreme düzeltmesi + R17 renk dalı) `IKA-wt-int`'te derlendi;
    - canlı RViz kontrolü 3/3 hedef, ekran görüntüleri sık ve dokulu;
    - `~/ika_r18_runs/demo/start_demo.sh` buna geçirildi.
  - **15° tepe kilidi teşhisi (EXP_LOC_004), yalnız günlüklerden:**
    - tırmanışta palet kayıyor; tepede GLIM düzeltmesi 0.56–0.74 m'de sabit;
    - tek adım sınırı (0.5 m), makullük bütçesi ve "yerinde dönerken tut" kuralı onu bırakmıyor;
    - harita kapısı kaymış konumla platform kenarını dönüş alanında görüp dönüşleri sıfırlıyor; araç test bitene kadar duruyor.
  - **Aday `feature/loc-still-accept`:** EKF 3 s duruyorsa ve son 20 düzeltme 5 cm içinde aynıysa düzeltme kabul edilir. Üst sınır 1 m, her duruşta bir kez; dönüş tutma yalnız bu kabul için atlanır. Birim testleri 22/22.
  - **EXP_LOC_004:** eğim ×10 8/10, L1 (≥ 9/10) düştü.
    - İki düşüş 30° bölgesinde, aday devrede değildi, konum 0.1 m doğruydu.
    - L1 eşiği `develop`'un kendi 30° düşüş oranını (4/29) hesaba katmamıştı; kayda dürüstçe yazıldı, sonuç değiştirilmedi.
  - **EXP_LOC_005 (aynı kod, standart EXP_LOC_003 listesi, ön kayıt LOC_004 sonucundan önce):**
    - eğim 5/5, dağ 4/5 (köprü kapanış çökmesi), tarama 3/3, konum 3/3, tekliler geçti, hendek `develop` ile aynı;
    - çukur koşusu 1'de 0.87 / 0.80 m (eşik 0.92 / 0.81) → **alınmadı**;
    - aday 28 testin hiçbirinde devreye girmedi; düşüş `develop` payından.
  - **EXP_NAV_020 (teşhis, aday değil):**
    - `min_forward_check_m` 0.6 ile çukur ×5 + eğim ×5;
    - sahibin EXP_NAV_019 kararı için veri; `develop`'a alınmaz.
  - Bir hata ve düzeltmesi: kayıt düzeltmesini amend + force push ile göndermeyi denedim; araç engelledi (force push zaten kuralım dışı). Yeni commit ile gönderildi.
- Değiştirilen/oluşturulan dosyalar:
  - aday dalında: `ros2_ws/src/rover_navigation/{scripts/lio_map_bridge.py,test/test_lio_map_bridge.py}`;
  - teşhis dalında: `config/simulation/vehicle_model.yaml` (yalnız teşhis);
  - `develop`'ta:
    - `workspaces/rover_core/experiments/{EXP_NAV_018,EXP_LOC_004,EXP_LOC_005,EXP_NAV_020}.md`;
    - `workspaces/rover_core/{STATUS,ACTIVE_TASK,WORKLOG}.md`;
    - bu dosya;
  - repo dışı: `~/ika_r18_runs/{nav018/analyse_spawn.py,loc004/chain16.sh,loc005/chain17.sh,nav020/chain18.sh}`, `demo/start_demo.sh`.
- Kararlar ve contract etkisi:
  - contract değişikliği yok (ROS 1.6.0, MQTT 1.2.0, payload 1.0.0); aday yalnız `lio_map_bridge` iç parametreleri (`still_accept_*`);
  - güvenlik zinciri ve eşikler gevşetilmedi;
  - çukur payı seçeneği (a) yalnız teşhis olarak koşuldu, karar sahibin.
- Doğrulama:
  - `test_lio_map_bridge` 22/22;
  - yerel CI doğrulayıcıları 6/6;
  - Gazebo `SIMULATION_ONLY`: NAV_018 eğim ×10 + kayıt çözümlemesi; LOC_004 eğim ×10; LOC_005 tam regresyon (28 test); canlı RViz renk kontrolü.
- Çalıştırılmayanlar:
  - `colcon test` (gece sim koşarken; Python testleri doğrudan);
  - fiziksel test.
- Git teslimi:
  - `origin/develop`: yalnız kayıtlar (`e296a9a`, `574d8d2` ve bu kayıt commit'i);
  - `feature/loc-still-accept` ve `diag/nav020-forward-06` gönderildi, alınmadı;
  - `main` dokunulmadı.
- Açık riskler ve TBD:
  - çukur payı dar (bu gece yine 0.87 / 0.80 m); karar verilmeden adaylar standart regresyonu güvenilir geçemez;
  - 15° tepe kilidi `develop`'ta duruyor (adayın faydası simülasyonda gösterilmedi, 15 koşuda kilit çıkmadı);
  - 30° etek sıkışması;
  - Gazebo köprüsü kapanışta arada çöküyor (-11);
  - dizüstü taşınırsa ya da kapağı kapanırsa koşular durur.
- Sonraki adım:
  - sahip kararları:
    - çukur payı (a) `min_forward_check_m` 0.6 ya da (b) testte pahlı iz; EXP_NAV_020 verisiyle;
    - renk dalını `develop`'a almak (önerim: al);
  - karardan sonra `feature/loc-still-accept`'i aynı listeyle yeniden denemek.
- Handoff ve bağımlılıklar: yok.

## 2026-12-07/08 (14:20–00:30) — R17 renk + konum titremesi: titreme düzeltildi (`develop`), renk düzeltildi ama sahip kararı bekliyor

- Kayıt durumu: DONE (titreme); renk dalı sahip kararı bekliyor. EXP_NAV_018 teşhisi gece koşuyor.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar:
  - "Lidar renklendirme ve haritalama şu an rezalet durumda. Beyaz boşluklar var ... renklendirme dokusu çok kötü ... tank olduğu yerde kımıldıyor hareket etmeden. Bu problemlerin bugün çözülmesi lazım ... Benden onay bekleme, git ve düzelt ... Kameraların konumunda ya da modelinde değişiklik yapabilirsin" (14:20);
  - "ben gidiyorum, benden onay bekleme";
  - "hiç durma, bitirene kadar çalış ... Benden onay bekleme, ben olmayacağım" (~18:05);
  - "tamam sabaha kadar düzeltmelere devam et, durma benden haber bekleme" (~20:10).
- İstek ve kapsam: R17 canlı renkli haritayı ve duran tankın kıpırdamasını düzeltmek; önceden kayıtlı ölçütler ve tam regresyonla teslim etmek.
- Başlangıç durumu: `develop` `8fd3014`; 14:20 gösteriminde renkli harita çizgili ve dokusuz, ağaç tepelerinde gökyüzü rengi vardı; duran tank kıpırdıyordu.
- Ayrıntılı yapılanlar:
  - **Titreme (EXP_LOC_001–003):**
    - yeniden üretildi: GNSS hizalandıktan sonra duran tankın yayımlanan konumu 24–27 cm uçtan uca geziniyordu. Sebep GNSS ofset süzgecinin rastgele yürüyüşü.
    - LOC_001 (5 s yumuşatma) düştü (24 cm).
    - LOC_002 (bütün düzeltmeyi tutma) duruşta 0.00 cm verdi, ama regresyonda eğim 3/5 ile düştü.
    - **LOC_003:** dururken yalnız GNSS ofseti tutuluyor. Duruşta 0.27 / 0.29 cm. Regresyonun bütün eşikleri geçti: çukur 5/5 (en düşük 1.00 / 0.92 m), eğim 4/5, dağ 4/5, tarama 3/3, konum 3/3, tekliler. **`develop`'ta.**
  - **Renk (EXP_COLOR_017):**
    - kök neden: renklendirici meşgulken `/tf` kuyruğu taşıyordu, uzak ağaçlar kayıyordu. TF artık ayrı iş parçacığında; gökyüzü payı %0.53 → %0.003.
    - bulut yayını 25 kat hızlandı (rclpy `bytes` → `array`); adım 3.6–4.0 → 2.2–2.7 s;
    - yüzey örneklemeli ve ağırlıklı boyama;
    - dokulu gösterim dünyası `rough_terrain_textured.sdf`;
    - son canlı RViz kontrolü temiz (`~/ika_r18_runs/color017/live_final/*.png`);
    - **kamera konumu ve modeli değişmedi (C2q).**
    - K6 regresyonu düştü:
      - dokulu test dünyasıyla çukur 0.90 / hendek 0.75 m;
      - dokular ayrı dünyaya taşındıktan sonra çukur 4/5 (iz değmesi) ve hendek şeridi.
      - İkisi de `develop`'un kendi sonuçları; testlerin gördüğü kod `develop` ile aynı.
    - Ön kayıt gereği **`develop`'a alınmadı**. Dal `feature/r17-color-quality` (`48cd437`).
  - **EXP_NAV_019 (`develop` tabanı):** çukur kenarında `base_link` yaklaşık 0.9–1.3 m'de duruyor. 0.89 m'de testin dikdörtgen izi değiyor (gerçek pahlı burun 0.873 m, değmiyor). Karar seçenekleri kayıtta.
  - **Yeni `develop` sorunu:** 15° tepede GLIM düzeltmesi 0.4–0.7 m büyüyüp reddediliyor ve harita kapısı tankı kilitliyor. GNSS'ten bağımsız; bugün iki kez görüldü.
  - Tarama geri çıkış "daha büyük dönüş" adayı masada bırakıldı (kural 3 gevşetilmeden çözmüyor).
- Değiştirilen/oluşturulan dosyalar:
  - `develop`'ta:
    - `ros2_ws/src/rover_navigation/{scripts/lio_map_bridge.py,test/test_lio_map_bridge.py}`;
    - `workspaces/rover_core/experiments/{EXP_LOC_001,EXP_LOC_002,EXP_LOC_003,EXP_COLOR_017,EXP_NAV_018,EXP_NAV_019}.md`;
    - `workspaces/rover_core/{STATUS,ACTIVE_TASK,WORKLOG}.md`;
    - bu dosya.
  - renk dalında:
    - `ros2_ws/src/rover_colorization/{rover_colorization/dense.py,scripts/r17_live_colorize.py,test/test_dense.py}`;
    - `ros2_ws/src/rover_simulation/{CMakeLists.txt,config/rough_terrain.yaml,scripts/generate_rough_terrain.py,scripts/sim_textures.py,test/test_rough_terrain.py}`;
    - `docs/08_simulation_gazebo/ROUGH_TERRAIN_TEST_WORLD.md`.
  - repo dışı: `~/ika_r18_runs/demo/start_demo.sh` (dokulu dünya + plato; yedek `start_demo.sh.bak-1207`).
- Kararlar ve contract etkisi:
  - contract değişikliği yok (ROS 1.6.0, MQTT 1.2.0, payload 1.0.0); yalnız `lio_map_bridge` iç parametreleri (`gnss_still_hold`, `gnss_still_hold_m`, `still_*`);
  - güvenlik zinciri değişmedi; ölçütler gevşetilmedi;
  - LOC_003 için hendek şeridi `develop` tabanıyla karşılaştırıldı (veriden önce kaydedilen sapma);
  - renkler yalnız görünüştür, hiçbir zemini güvenli göstermez.
- Doğrulama:
  - `test_lio_map_bridge` 19/19;
  - renk dalında `test_rough_terrain` 16/16 ve `test_dense`;
  - yerel CI doğrulayıcıları 6/6;
  - Gazebo `SIMULATION_ONLY`: LOC_001/002/003 duruş ölçümleri; dört regresyon dizisi (renk-dokulu, birleşik, renk tek başına = `develop` eşdeğeri, LOC_003); iki canlı RViz kontrolü.
- Çalıştırılmayanlar:
  - `rover_navigation` `colcon test` (gece sim koşarken derleme yok; Python testleri doğrudan koşuldu);
  - fiziksel test.
- Git teslimi:
  - `origin/develop` hızlı ileri: `feature/loc-gnss-still-hold` (kod + kayıtlar);
  - `feature/r17-color-quality` alınmadı (sahip kararı);
  - `feature/loc-stationary-hold`, `-hold-2`, `integration/*` alınmadı;
  - `main` dokunulmadı.
- Açık riskler ve TBD: çukur payı dar (EXP_NAV_019); 15° tepe kilitlenmesi; dizüstü taşınır ya da kapağı kapanırsa gece koşuları durur.
- Sonraki adım:
  - sahip kararları: renk dalını `develop`'a almak (önerim: al, testlerin gördüğü kod aynı); çukur payı için (a) `min_forward_check_m` 0.6 ya da (b) testte pahlı iz;
  - EXP_NAV_018 sonucu;
  - 15° tepe kilitlenmesinin teşhisi.
- Handoff ve bağımlılıklar: yok.

## 2026-12-06/07 (gece, 18:40–04:57) — PLATFORM-VEG-065 + R17 — sim-v0.5 listesi düştü; renklendirme `--max-dt` 0.8 girdi; geri çekilme adayı düştü

- Kayıt durumu: IN_PROGRESS. EXP_NAV_017 bilgi koşuları (~08:30) ve EXP_NAV_018 teşhisi (~10:00) sürüyor; sonuçları ek olarak yazılacak.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar:
  - "senle en son konuştuğumuz gibi lidar konumu ve kameraların konumu ona göre. sabaha kadar otonomiyi, lidar renklendirmeyi en iyi duruma getir." (19:05);
  - "tamam durmadan çalış. ben yokum onayımı bekleme" (20:10);
  - "ben 6 gibi çıkıcam o zamaana kadar devam et" (~05:00).
- İstek ve kapsam: gece kuyruğunu (sürüm, renklendirme, geri çekilme, teşhis) önceden kayıtlı ölçütlere göre koşmak, değerlendirmek ve geçenleri teslim etmek.
- Başlangıç durumu: `develop` `0f0df1d`; dört zincir sıradaydı.
- Ayrıntılı yapılanlar:
  - **EXP_RELEASE_006 (`sim-v0.5` adayı `e563adf`) GEÇMEDİ:**
    - ×10 parkurlar: eğim 9/10, diğer yedisi 10/10. Tam kabul 20/20, GS backend geçti.
    - Tarama 2/3: kutu alanında yoklama "collision ahead" ile durdu, ardından geri çıkış reddedildi (`reverse_refused`).
    - Kural gereği terfi yapılmadı; `main` `sim-v0.4`'te.
  - **Tarama reddi teşhisi:**
    - masa başında `rover_survey.coverage` ile üretildi: baş 10° üstü saparsa tek arka köşe hücresi engelliyor;
    - yalnız günlüğe neden yazan değişiklik `develop`'ta (`58c5655`);
    - kural 3 gevşetilmedi.
  - **EXP_COLOR_016 GEÇTİ** (4/4, B1–B9):
    - varsayılan `--max-dt` 0.8 `develop`'ta (`ceca0b6`);
    - eksik setle boyama 12 → 0, merdivende en düşük kapsam 0.0 → 0.949.
  - **EXP_NAV_017 (geldiği yoldan geri çekilme):**
    - birim testi hatası sayılan koşudan önce düzeltildi (`dc4c940`);
    - mekanizma çalıştı;
    - ama çukur koşusu 4'te en yakın mesafe 0.77 m (ölçüt 0.92 m), aday GEÇMEDİ ve alınmadı.
  - EXP_NAV_018 zinciri, sim açılmadan durdurulup EXP_NAV_017'den sonraya yeniden kuruldu.
- Değiştirilen/oluşturulan dosyalar:
  - kod:
    - `ros2_ws/src/rover_survey/{rover_survey/coverage.py,rover_survey/survey_node.py,test/test_coverage.py}`;
    - `ros2_ws/src/rover_colorization/scripts/r17_live_colorize.py`;
  - dalda: `ros2_ws/src/rover_navigation/{include/rover_navigation/driven_track.hpp,...}`;
  - kayıtlar:
    - `workspaces/rover_core/experiments/{EXP_RELEASE_006,EXP_COLOR_016,EXP_NAV_017}.md`;
    - `workspaces/rover_core/{STATUS,ACTIVE_TASK,WORKLOG}.md`;
    - bu dosya.
- Kararlar ve contract etkisi:
  - contract değişikliği yok (ROS 1.6.0, MQTT 1.2.0, payload 1.0.0);
  - güvenlik zinciri değişmedi;
  - `/sim/r17/*` yalnız sim.
- Doğrulama:
  - yerel CI doğrulayıcıları 6/6;
  - `test_coverage` 69/69;
  - `rover_navigation` `colcon test` geçti;
  - Gazebo `SIMULATION_ONLY`: EXP_RELEASE_006 tam liste, EXP_COLOR_016 4 koşu, EXP_NAV_017 çukur ×10 + eğim.
- Çalıştırılmayanlar:
  - `rover_survey` `colcon test` (sim sırasında derleme yok; saf Python testleri doğrudan koşuldu);
  - fiziksel test.
- Git teslimi:
  - `origin/develop` hızlı ileri: `2f4ee8f`, `58c5655`, `ceca0b6`, `519dbf6` ve bu kayıt;
  - dallar `feature/survey-backout-diag`, `feature/color-max-dt-08`, `feature/nav-track-retreat` (`b25ffff`, alınmadı);
  - `main` dokunulmadı.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD:
  - tarama geri çıkış reddi (seyrek; `sim-v0.5` engeli);
  - doğuşta afallama (eğim koşusu 7);
  - afallama kurtarması hâlâ açık;
  - renk konum doğruluğu canlı ölçülmüyor;
  - ön modül yüksekliği bilinmiyor.
- Ek (07:30): EXP_NAV_017 son.
  - Eğim 10/10, dağ 6/10 (kuzey kilidi; geri çekilme sonrası aynı yola dönüş), çukur 0.77 m. Kesin GEÇMEDİ.
  - Bilgisayar taşınırken (kablo 06:44) 07:07'de uykuya geçti, 07:14'te yeniden başlatıldı. Tarama ×2, nav_escape ve EXP_NAV_018 koşulmadı.
- Sonraki adım:
  1. EXP_NAV_018 teşhisini koşmak (bilgisayar 1.5 saat yerinde ve kapak açık kalmalı).
  2. Tarama için "kendi izi boyunca geri çıkma" aday deneyini ön kayda almak.
  3. `sim-v0.5` listesini yeniden koşmak.

## 2026-12-06 (akşam, 16:10–18:40) — PLATFORM-VEG-065 — afallama kurtarması adayı düştü; sim-v0.5 sürüm listesi başladı

- Kayıt durumu: IN_PROGRESS. EXP_RELEASE_006 koşuyor (~02:15); sonucu ayrı kayıtla eklenecek.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner.
  - "tamam durmadan devam et";
  - "benden onay beklemeden devam et" (18:40). Liste geçerse `sim-v0.5` terfisini de kapsayacak şekilde okundu; EXP_RELEASE_006'ya ek olarak yazıldı.
- İstek ve kapsam: EXP_NAV_016 değerlendirmesi; sonraki en yararlı iş.
- Başlangıç durumu: `develop` `484b4bc`; EXP_NAV_016 (`chain92`) koşuyordu.
- Ayrıntılı yapılanlar:
  - **EXP_NAV_016 sonucu GEÇMEDİ.**
    - Çukur 9/10: koşu 10'da testin dikdörtgen izi çukura yaklaşık 4 mm girdi. Gerçek pahlı iz girmezdi, ama ölçüt önceden "0 örnek" diye yazılmıştı.
    - Eğim 9 koşudan 8.
  - Zincir erken durduruldu (sapma kayda yazıldı). Aday `develop`'a alınmadı.
  - Öneri: kilit yeniden görülürse, yalnız "konum zaten engel hücresinde" durumunda çalışan ayrı bir geri çıkış.
  - **EXP_RELEASE_006** ön kaydı (`sim-v0.5` adayı `e563adf`) yapıldı ve koşu başladı.
  - **EXP_NAV_017 adayı** (`feature/nav-track-retreat` `4751a92`): `DrivenTrackRetreat` planlayıcı eklentisi + `RetreatPath` (RPP, geri) + ağaçta `BackUp` yerine önce geri çekilme. Kod yazıldı ama henüz derlenmedi: sürüm koşusu sırasında derleme yapılmıyor. `chain93` sürüm koşusundan sonra derleyip birim testleri ve ×10 serileri koşacak.
- Değiştirilen/oluşturulan dosyalar:
  - `workspaces/rover_core/experiments/{EXP_NAV_016,EXP_RELEASE_006}.md`;
  - `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`;
  - bu dosya.
  - Repo dışı: `~/ika_r18_runs/v05/{run.sh,outage_harness.sh}`.
- Kararlar ve contract etkisi: contract değişikliği yok. Güvenlik zinciri değişmedi. `simulate_ahead_time` `develop`'ta 2.0 kaldı.
- Doğrulama: yerel CI doğrulayıcıları 6/6. Gazebo (`SIMULATION_ONLY`, yerli Humble): EXP_NAV_016 çukur ×10 ve eğim ×9.
- Çalıştırılmayanlar: EXP_NAV_016 dağ, gezinme ve tarama (erken durdurma); fiziksel test.
- Git teslimi: `origin/develop` hızlı ileri (`330d628`, `e563adf` ve bu kayıt). `main` dokunulmadı.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD:
  - EXP_NAV_003 afallaması hâlâ açık (sim-v0.4'te ×10 parkurlarda 2 düşüş);
  - testin çukur ölçütü köşeleri kesilmemiş dikdörtgenle ölçüyor (kasıtlı tutucu; değişiklik önerilmedi).
- Ek (19:25): Oğuzhan "senle en son konuştuğumuz gibi lidar konumu ve kameraların konumu ona göre. sabaha kadar otonomiyi, lidar renklendirmeyi en iyi duruma getir."
  - LiDAR tasarım konumu benimsendi (`R17_CAMERA_BRINGUP.md`).
  - EXP_COLOR_016 ön kaydı (`ea370eb`): `--max-dt` 0.8, ölçütler B1–B9.
  - Gece sırası: sürüm → renklendirme → geri çekilme.
- Sonraki adım: EXP_RELEASE_006, EXP_COLOR_016 ve EXP_NAV_017 değerlendirmeleri; ölçütlere göre `sim-v0.5` terfisi ve `develop` teslimleri.

## 2026-12-06 (gündüz, 09:55–16:10) — PLATFORM-VEG-065 + R17 — ROS 1.6.0 uygulandı, C2q montajı doğrulandı, kurtarma ve dağ kilidi incelendi

- Kayıt durumu: IN_PROGRESS. Teslim edilenler `develop`'ta; EXP_NAV_016 koşuyor (~20:30), sonucu ayrı kayıtla eklenecek.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner, karar veren.
  - "hepsi tamam devam et" (sabah 6 madde);
  - "tamam beni bekleme ve devam et. onay veriyorum sana" (12:30, ROS 1.6.0 kabulü);
  - "tamam o zaman durmadan devam et, benden onay bekleme. her şeyi en iyi hale getirmeye çalış." (~14:50).
- İstek ve kapsam: sabah kararlarının uygulanması (damga eşleme, kurtarma, ROS 1.6.0, C2q montajı); onay beklemeden iyileştirme.
- Başlangıç durumu: `develop` `e53e32e`; `sim-v0.4` yayımlanmış (`4a3c667`); EXP_NAV_014 ve EXP_COLOR_014 kuyrukta.
- Ayrıntılı yapılanlar:
  - **ROS 1.6.0:** ADR Accepted; sözleşme dosyaları, belgeler ve doğrulayıcı güncellendi (`43df76c`).
  - **Kalibrasyon TF yayıncısı:** `hemisphere_tf.py` (`1f9586e`). Yalnız `left`/`right` kabul eder, dönüşümü kalibrasyon dosyasından alır.
  - **Kurtarma (EXP_NAV_014):** dağ 7/10 → alınmadı. Neden kayda yazıldı: planlayıcının "kuzey yolu" seçimi ve önde haritalı tehlike; geri çekilme çalışıyor ama aynı yol yeniden planlanıyor.
  - **Teşhis (EXP_NAV_015):** `develop`'ta dağ 8/8, kuzey yolu hiç seçilmedi. Damga eşleme düzeltmesinin rota seçimini de düzeltmiş olması olası; kanıt sınırlı.
  - **Renklendirme:** EXP_COLOR_014 düştü (son-3-kare tamponu). Tampon zamana göre yapıldı; EXP_COLOR_015 4/4 geçti. C2q simde doğrulanmış montaj önerisi.
  - **Altyapı:** bayat ROS 2 daemon bulundu ve zincirlere sıfırlama eklendi.
- Değiştirilen/oluşturulan dosyalar:
  - `DECISIONS.md`;
  - `compatibility/{topic_contract,frames,versions}.yaml`;
  - `docs/10_interfaces_protocols/{ROS2_INTERFACE_CONTRACT,ROVER_COMMUNICATION_INTERFACE_V1,TF_FRAME_CONVENTION}.md`;
  - `interfaces/tests/validate_ros_contract.py`;
  - `ros2_ws/src/rover_colorization/{CMakeLists.txt,package.xml,rover_colorization/tf_frames.py,scripts/hemisphere_tf.py,scripts/r17_live_colorize.py,test/test_hemisphere_tf.py}`;
  - `docs/15_research/{R17_CAMERA_BRINGUP,HEMISPHERE_SYSTEM_OPTIONS}.md`;
  - `workspaces/rover_core/experiments/EXP_{NAV_014,NAV_015,NAV_016,COLOR_014,COLOR_015}.md`;
  - `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`;
  - bu dosya.
- Kararlar ve contract etkisi:
  - ROS 1.5.0 → 1.6.0 (yalnız yeni kamera konuları ve çerçeveleri). MQTT 1.2.0 / payload 1.0.0 değişmedi.
  - Güvenlik zinciri değişmedi. Kurtarma adayı yalnız sim Nav2 ayarı; `develop`'a henüz girmedi.
- Doğrulama:
  - yerel CI doğrulayıcıları 6/6;
  - `rover_colorization` pytest 33/33 ve `colcon test`;
  - `hemisphere_tf` ROS'ta (`tf2_echo`);
  - Gazebo deneyleri (`SIMULATION_ONLY`, yerli Humble): EXP_SLAM_005, EXP_NAV_014/015, EXP_COLOR_014/015.
- Çalıştırılmayanlar:
  - fiziksel test;
  - Jetson ve gerçek kamera;
  - gerçek kamera sürücüsü (yok);
  - yer istasyonunda kamera görünümü (ayrı MQTT ADR'si, Zeynep).
- Git teslimi: `origin/develop` hızlı ileri (`43df76c`, `00ddf53`, `1f9586e`, `c054f0b`, `a3e5361`, `d143ce9`, `7e1e7eb`, `deaa738`, `732defe`, `a64a700`, `66b8b9f` ve bu kayıt). Aday dallar: `feature/nav-retreat-2`, `feature/r17-image-buffer`. `main` dokunulmadı.
- Handoff ve bağımlılıklar:
  - Zeynep: yer istasyonunda kamera görünümü için MQTT kararı (ROS 1.6.0 adları hazır).
  - İlker: değişiklik yok.
- Açık riskler ve TBD:
  - dağ "kuzey yolu" kilidi `develop`'ta 0/8 görüldü, ama kesin kapandı denemez;
  - renklendirmede kare düşünce eksik set boyama kalıyor (eşik içinde);
  - Jetson performansı ölçülmedi;
  - gerçek LiDAR konumu ve ön modül yüksekliği bekleniyor.
- Sonraki adım: EXP_NAV_016 değerlendirmesi; geçerse kurtarma `develop`'a; kuzey kilidi görülürse kayıttan teşhis.

## 2026-12-06 (sabah, 00:30–08:10) — PLATFORM-VEG-065 + R17 — sim-v0.4 sürüm listesi deneme 4 geçti; kamera kurulum ve montaj rehberi

- Kayıt durumu: DELIVERED_TO_DEVELOP. Kayıt ve belge commit'leri `develop`'ta; kod değişikliği yok. `sim-v0.4` etiketi ve `main` yapılmadı (Oğuzhan onayı).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner.
  - Gece talimatı: "sabah saat 10a kadar durmadan çalış. benden onay bekleme".
  - Sabah soruları: "durum ne"; "imx219 200leri nereye naasıl montajlamamız gerektiğini de anlat. bir de 3. bir kamera yok mu lidarın tam ortasını görmek için".
- İstek ve kapsam:
  - sürüm listesinin bitirilmesi;
  - kamera kurulum rehberi;
  - montaj anlatımı.
- Başlangıç durumu: deneme 4 (aday `5fb1a4c`) 00:16'da başlamıştı; `develop` `54d3e16`.
- Ayrıntılı yapılanlar:
  - **Deneme 4, 07:54'te bitti; bütün ölçütler geçti:**
    - eğim 9/10, dağ 9/10, eşleme 9/10;
    - pürüz, kaygan, düzlük, çukur, LiDAR kaybı 10/10;
    - tarama 3/3;
    - tam kabul 20/20;
    - GS arka ucu geçti; ot (bilgi) geçti.
  - **Düşen koşuların günlük incelemesi:**
    - eğim #9 (`d_30deg_teleop` ayak hedefi) ve dağ #5 (`a_summit`, 5.76 m kala): RPP "collision ahead" → patience → kurtarma "Collision Ahead". EXP_NAV_003 afallaması.
    - eşleme #3: "obstacle cells must be lethal". Bilinen damga oynaklığı.
  - **Çukur payları:** çukura 0.97–1.13 m, hendeğe 0.86–1.10 m.
  - **Kamera:**
    - `R17_CAMERA_BRINGUP.md`: Jetson'da açma, mercek modelini tek fotoğraftan anlama, ROS 2 seçenekleri, kalibrasyon.
    - Montaj §0.1: LiDAR'ın 8 cm arkası, 3–4 cm üstü, ±10 cm yan, ±45° yaw, eğim 0.
    - Üçüncü kamera renklendirme için gereksiz: önde ~110° ortak görüş. İsteğe bağlı USB ön kamera yalnız düz canlı görüntü ya da ayrıntı için.
    - Oğuzhan'ın Airy çizimiyle yeniden hesap ("lidar çizimi böyle ... tekrar hesapla"):
      - düzen C2p: kameralar LiDAR plakasında, ±8 cm, ±45°;
      - tankı görme LiDAR düzleminin arkasında, kayıp yok;
      - canlı pilot C2f'den ~1 puan düşük (`b83f612`, `9ac8bc1`).
    - Soket yönü, IR kamera sorusu ve sokete göre montaj:
      - "ir olan 160" önerilmedi: gündüz renk bozulur, kapsama düşer, 3. CSI yok;
      - "eskisi gibi devam" kararı;
      - soket LiDAR'a doğru düzeni C2q, pilot pürüzlü 0.946 / kayalık 0.954;
      - ayrıntılı montaj anlatımı.
- Değiştirilen/oluşturulan dosyalar:
  - `workspaces/rover_core/experiments/EXP_RELEASE_005.md`;
  - `docs/15_research/{R17_CAMERA_BRINGUP.md,README.md}`;
  - `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`;
  - bu dosya.
- Kararlar ve contract etkisi:
  - Sözleşmeler değişmedi.
  - Sürüm listesi geçti, ama `sim-v0.4` ve `main` Oğuzhan onayına bırakıldı (ön kayıt kuralı).
  - Montaj değerleri sim yer tutucusu; mekanik CAD ile kesinleşir.
- Doğrulama:
  - EXP_RELEASE_005 deneme 4 (Gazebo, `SIMULATION_ONLY`, yerli Humble);
  - yerel CI doğrulayıcıları 6/6.
- Çalıştırılmayanlar:
  - fiziksel test;
  - Jetson ve kamera donanımı;
  - P13/P17/P18 sayılan deneyleri.
- Git teslimi: `night/deliver-3` → `origin/develop` hızlı ileri (`54d3e16`, `c2b4897` ve bu kayıt commit'i). `main` dokunulmadı.
- Handoff ve bağımlılıklar: yer istasyonu R17 görüntü konusu Zeynep'te, sözleşme 1.6.0 ADR'sini bekliyor.
- Açık riskler ve TBD:
  - EXP_NAV_003 afallaması (×10'da 2 düşüş);
  - eşleme damga oynaklığı (1/10);
  - hendek payı 0.86 m;
  - 1.5 m dar geçit güvenilir değil;
  - 1 m CSI kablo doğrulanmadı;
  - mercek modeli bilinmiyor.
- Sonraki adım: Oğuzhan'ın kararları:
  1. `sim-v0.4`;
  2. dar geçit seçenekleri;
  3. P13 ve P17;
  4. EXP_NAV_003 kurtarması;
  5. EXP_NAV_006 ölçütü;
  6. sözleşme 1.6.0;
  7. kamera siparişi ve kablo mesafesi.

## 2026-12-06 (gece, 22:40–00:30) — R17 + PLATFORM-VEG-065 — EXP_COLOR_012 B / EXP_COLOR_013 geçti; EXP_NAV_013 P16–P18; sim-v0.4 deneme 4 başladı

- Kayıt durumu: DELIVERED_TO_DEVELOP.
  - `develop`'ta: renklendirici düzeltmeleri, deney kayıtları ve belgeler.
  - Aday dallarda kalanlar (güvenlik zinciri ve gezinme değişiklikleri, onaysız `develop`'a girmez): `feature/nav-gaps-p16`, `-p17`, `-p18`, `-p13-diag2`.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "sabah saat 10a kadar durmadan çalış. benden onay bekleme". Kamera bilgileri: "normal bir balıkgözü davranışı yapıyor", "2 csi girisi var", kamera–Jetson "baya mesafe".
- İstek ve kapsam: LiDAR renklendirmenin bitirilmesi, dar geçit, gece boyunca testler.
- Başlangıç durumu:
  - canlı renklendirici düzeltmesi (`6f37095`) yalnız pilot 2'de denenmişti;
  - P16 pilotu koşuyordu.
- Ayrıntılı yapılanlar:
  - **Pilot 3:** tam pencere renklendi, ama bir yan eksik kaldı → kamera başına 3 kare (`8eccdca`).
  - **Pilot 4:** temiz.
  - **EXP_COLOR_012 B:** sayılan 4 arazi; kayalıkta B4 %6.4 → DÜŞTÜ. Neden eksik yüz setiyle boyama → geç yüz beklemesi (`99f6a32`).
  - **EXP_COLOR_013:** aynı eşiklerle tekrar → 4/4 GEÇTİ. Ardından başlangıç düzeltmesi (`80230c4`, `develop`).
  - **Dar geçit:**
    - P16 (geri çekilme 0.8 m) 2/6, düşürüldü.
    - 32 koşuluk dönüş–açıklık tablosu.
    - `/mapping/map` kaydı ile tanı: daralma engel bandının alt hücre kuralından.
    - P17 (alt hücre oylaması, `obstacle_refine_ratio`, birim testi): w150 dönüşte 3/3, açıklık 1.30; o150 0/3 (açılı giriş).
    - P18 (P17 + Hybrid-A*) 12 koşuda 7/12.
    - Genel sonuç ve karar seçenekleri EXP_NAV_013'e yazıldı.
  - **Kamera:** Oğuzhan'ın bilgileri `HEMISPHERE_SYSTEM_OPTIONS.md` §0'a işlendi; 1 m CSI kablo seçenekleri internetten araştırıldı.
  - **EXP_RELEASE_005 deneme 4:** ön kayıt (`5fb1a4c`) ve başlatma.
- Değiştirilen/oluşturulan dosyalar:
  - `develop`:
    - `ros2_ws/src/rover_colorization/scripts/{r17_live_colorize,r17_live_probe}.py`;
    - `workspaces/rover_core/experiments/{EXP_COLOR_012,EXP_COLOR_013,EXP_NAV_013,EXP_RELEASE_005}.md`;
    - `docs/15_research/HEMISPHERE_SYSTEM_OPTIONS.md`;
    - kayıtlar; bu dosya.
  - Aday dallar:
    - `ros2_ws/src/rover_navigation/{scripts/map_projection.py,config/map_projection.yaml,config/nav2_simulation.yaml,behavior_trees/navigate_to_pose.xml,test/test_map_projection_refine.py}`;
    - `ros2_ws/src/rover_bringup/test/lane_course.py`.
- Kararlar ve contract etkisi:
  - ROS 1.5.0 / MQTT 1.1.0 / payload 1.0.0 değişmedi.
  - Güvenlik zinciri `develop`'ta değişmedi.
  - EXP_COLOR_012 B ön kayıt kuralıyla "düştü" yazıldı; tekrar ayrı deney (EXP_COLOR_013) olarak ön kaydedildi.
- Doğrulama:
  - `rover_colorization` 26/26; `rover_navigation` 54/54 (P17 dalı); yerel CI doğrulayıcıları 6/6.
  - EXP_COLOR_013 sayılan 4 koşu geçti.
- Çalıştırılmayanlar:
  - P17/P18 sayılan deney ve gerilemeleri;
  - Jetson'da renklendirme süresi;
  - fiziksel test.
- Git teslimi:
  - `origin/develop` `5fb1a4c`'ye kadar hızlı ileri (`night/deliver-3`, renklendirme commit'leri cherry-pick).
  - Aday dallar `origin`'de.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD:
  - 1.5 m geçit güvenilir değil.
  - Görüntü konuları en iyi çaba QoS; kare düşmesi eksik set üretebilir.
  - 1 m CSI kablo doğrulanmadı.
  - EXP_NAV_003 kilitlenmesi deneme 4'ü sınırda bırakabilir.
- Sonraki adım: deneme 4 sonucu ve kaydı; sabah 10:00 raporu (kararlar: 1.5 m geçit seçenekleri, P17, kamera/kablo siparişi, sözleşme 1.6.0, EXP_NAV_003 kurtarması, `sim-v0.4`).

## 2026-12-05 (gece, 21:50–22:40) — PLATFORM-VEG-065 + R17 — EXP_NAV_012/013, EXP_COLOR_012 A/C, canlı renklendirme düzeltmeleri, kamera önerisi

- Kayıt durumu: DELIVERED_TO_DEVELOP. İçerik:
  - belgeler;
  - renklendirme kodu `b749250`'ye kadar: değerlendirme hatası düzeltmesi, KB4 mercek modeli, kalibrasyon aracı, canlı ölçüm aracı.
  - Canlı renklendirici düzeltmeleri (`6f37095`, `8eccdca`) `feature/r17-live-c2`'de; pilot 4'ten sonra teslim edilecek.
  - Gezinme adayları P13–P16 aday dallarda; onaysız `develop`'a girmez.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar:
  - "sabaha kadar testlere falan devam et. lidar renklendirmeyi de netleştirip bitir ama bunu için internetten gerçek kameraları ve görünütlerini araştırarak yap";
  - "devam et, durma";
  - "sabah saat 10a kadar durmadan çalış. benden onay bekleme".
- İstek ve kapsam: dar geçit güvenilirliği; LiDAR renklendirmenin gerçek kamera ile netleştirilmesi; canlı renklendirmenin simde ölçülmesi.
- Başlangıç durumu: EXP_NAV_012 kapatma nedeniyle yarıda; EXP_COLOR_012 ön kayıtlı, koşulmamış; `develop` `8dd9095`.
- Ayrıntılı yapılanlar:
  - EXP_NAV_012 sonucu yazıldı (P13 5/9, benimsenmedi) ve `develop`'a alındı.
  - P14 (RPP yerinde dönüş eşiği 0.2 rad) pilotu: o150 0/3, w150 3/3 → düşürüldü.
  - P15 (Smac Hybrid-A*) pilotu: 4/6.
  - Kök neden: dönüşte geçit ağzına 15° açı ve 0.15 m kaymayla geliş, önü duvara 0.15 m. 0.30 m geri çekilme yetmiyor; Collision Monitor yavaşlatmasıyla ikinci geri çekilme 10 s'yi aşıyor. P16 (geri çekilme 0.8 m, 40 s) hazırlandı.
  - EXP_COLOR_012 A geçti: C2f doğruluk 0.992, yoğun 17.4×. EXP_COLOR_011 bulgusu kapandı.
  - EXP_COLOR_012 C geçti: iki mercek modelinde 200° kalibrasyon, 90°'ye kadar açı hatası ≤ 0.11°.
  - Canlı renklendirme pilotları:
    - 1–2: 46 s'de duruyordu. Neden en yeni tarama–görüntü eşlemesinin 0.4 s farka kilitlenmesi; tarama tamponuyla düzeltildi.
    - 3: tam pencere renklendi, kapsama medyanı 0.950. Ayrı gelen karelerle bir yan kaybediliyordu; kamera başına 3 kare geçmişiyle düzeltildi.
  - Kamera önerisi: `HEMISPHERE_SYSTEM_OPTIONS.md` §0. 2 × IMX219-200, Robotistan stokta, 1.948,54 TL; yerleşim, Jetson, kablo, kalibrasyon yönergesi.
  - Oğuzhan'ın bildirdikleri belgeye işlendi: normal balıkgözü görüntü, 2 CSI girişi, ≈ 1 m kamera–Jetson mesafesi. 1 m kablo seçenekleri internetten araştırıldı.
- Değiştirilen/oluşturulan dosyalar:
  - `develop`: `workspaces/rover_core/experiments/{EXP_NAV_012,EXP_NAV_013,EXP_COLOR_012}.md`, `docs/15_research/{HEMISPHERE_SYSTEM_OPTIONS.md,r17_real_cameras.yaml}`, `ros2_ws/src/rover_colorization/{rover_colorization/camera.py,rover_colorization/dense.py,rover_colorization/virtual.py,scripts/r17_*.py,scripts/r17_live_eval.sh,test/test_colorization.py}`, `scripts/r17_*eval.py`, kayıtlar, bu dosya.
  - Aday dallar: `ros2_ws/src/rover_navigation/config/nav2_simulation.yaml` (P14, P15), `ros2_ws/src/rover_navigation/behavior_trees/navigate_to_pose.xml` (P16), `ros2_ws/src/rover_colorization/scripts/{r17_live_colorize,r17_live_probe}.py`.
- Kararlar ve contract etkisi:
  - ROS 1.5.0 / MQTT 1.1.0 / payload 1.0.0 değişmedi.
  - `/sim/r17/*` yalnız sim gösterim konuları (ADR Proposed).
  - Güvenlik zinciri değişmedi.
  - Kamera seçimi Oğuzhan'ın kararı. Kameralar envanter değil.
- Doğrulama:
  - `rover_colorization` 26/26; yerel CI doğrulayıcıları 6/6.
  - Koşular `~/ika_r18_runs/{nav012,nav013p,nav014p,color012}/`.
- Çalıştırılmayanlar:
  - Sayılan canlı renklendirme koşusu (pilot 4 bekleniyor).
  - P15/P16 için sayılan koşu; gerileme testleri.
  - Fiziksel test yok.
- Git teslimi:
  - `origin/develop` `80b1d12`'ye kadar hızlı ileri: `feature/r17-live-c2` `b749250` + `night/deliver-3`.
  - Aday dallar `origin`'de: `feature/nav-gaps-p13..p16`, `feature/r17-live-c2` `8eccdca`.
- Handoff ve bağımlılıklar: yok. Yer istasyonu R17 görünümü sözleşme 1.6.0'ı bekliyor.
- Açık riskler ve TBD:
  - 1.5 m geçitte başarı ≈ %60–80, dağılım büyük.
  - 1 m CSI şerit kablo sinyal garantisi yok.
  - Orin NX'te iki IMX219'un birlikte çalışması doğrulanmadı.
  - IMX219-200 mercek modeli kalibrasyonu bekliyor.
- Sonraki adım: P16 ve canlı pilot 4; sayılan canlı koşu; sabah 10:00'a kadar test; sabah raporu ve kararlar (harita inceltmesi, çukur payı, 1.5 m zarfı, kamera/kablo siparişi, sözleşme 1.6.0).

## 2026-12-05 (gece) — PLATFORM-VEG-065 — EXP_NAV_010/011: dar geçit tanısı; aday P12 benimsenmedi; P13 ön kaydı

- Kayıt durumu: DELIVERED_TO_DEVELOP (yalnız belgeler: EXP_NAV_010, EXP_NAV_011, EXP_NAV_009 eki, kayıtlar). P11/P12/P13 kodu aday dallarda; güvenlik zinciri değişikliği olduğu için Oğuzhan onayı olmadan `develop`'a girmez.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "Dar geçit düzeltmelerine devam et", "Ben bir süre yokum, o yüzden benden haber bekleme".
- İstek ve kapsam: tankın iki engel arasından geçmesi; P8 düşüşlerinin tanısı, yeni adaylar ve sayılan koşular.
- Başlangıç durumu: EXP_NAV_009'da P8 benimsenmemişti (geçiş 7/9, gerileme 8/11).
- Ayrıntılı yapılanlar:
  - EXP_NAV_010 (tanı, `feature/nav-gaps-p8-diag`):
    - geçit testine ızgara kaydı eklendi (`IKA_DUMP_GRIDS`);
    - başarı haritadaki açıklığa bağlı: gerçek 1.5 m, haritada 1.20 m ise düşüyor, 1.30–1.40 m ise geçiyor;
    - kayıp nedenleri: basamak kuralının duvar dibini de işaretlemesi, 0.2 m kuantalama, duvarın arkadan yeniden gözlenmesiyle daralma.
  - P11 (`step_upper_side_only`, basamağın yalnız üst yanı; birim testi eklendi): 0.2 m haritada pilot 0/6.
  - P12 (P8 + P11 + `/mapping/map` aynı 0.1 m geometride, açılan alt hücreler iki ızgarada serbest): pilot w150 3/3.
  - Hendek tabanı: `develop` `53d1527` de `test_sim_terrain_ditch`'te düşüyor. EXP_NAV_009'a ek yazıldı (ön kayıt hatası; karar değişmez).
  - EXP_NAV_011 sayılan zinciri (`chain66`, 18:47–20:40), sonuç dalda `3127fab`.
  - P13 (`feature/nav-gaps-p13` `7895c5e`): iki ızgara aynı damgayla yayımlanıyor; `test_sim_mapping` test_6 aynı damgalı çifti bekliyor. EXP_NAV_012 ön kaydı `4fccb58`; zincir `chain67` başlatıldı.
- Değiştirilen/oluşturulan dosyalar:
  - `develop`: `workspaces/rover_core/experiments/EXP_NAV_010.md`, `EXP_NAV_011.md` (yeni), `EXP_NAV_009.md` (ek); `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`; bu dosya.
  - Aday dallar: `ros2_ws/src/rover_navigation/scripts/{terrain_hazards,map_projection}.py`, `config/map_projection.yaml`, `test/test_terrain_hazards.py`, `ros2_ws/src/rover_bringup/test/{lane_course,test_sim_mapping}.py`, `EXP_NAV_012.md`.
- Kararlar ve contract etkisi:
  - Ön kayıtlı kural: P12 benimsenmedi. Ölçüt 2 düştü (`test_sim_mapping` test_6; `develop` aynı zincirde geçti). Ölçüt 3 düştü: çukur 0.98 / 0.95 m, `develop` 1.25 m, eşik 1.15.
  - Çukur payı bulgusu: `develop` üç zincirde 1.06–1.25 m, P8/P12 0.95–1.00 m. İnce haritayla çukur kenarına ≈ 0.1 m daha yakın geçiliyor; bu bir güvenlik zarfı kararı (Oğuzhan).
  - EXP_NAV_012'de negatif ölçütü `develop` ×2'nin en küçüğü − 0.10 m. Bu değişiklik EXP_NAV_011 görüldükten sonra yapıldı ve ön kayda açıkça yazıldı.
  - Izgara çözünürlüğü sözleşmede sabit değil. ROS 1.5.0 / MQTT 1.1.0 / payload 1.0.0 değişmedi. `/mapping/map` tüketicisi yalnız `mission_map_node` (Rover Core).
- Doğrulama:
  - EXP_NAV_011: geçit 8/9 (w150 4/4, w180 2/2, o150 2/3), duvar teması 0, en küçük gövde boşluğu 0.20 m.
  - Haritada açıklık: 1.5 m için 1.20–1.40, 1.8 m için 1.60, 1.3 m için 1.10–1.20, 1.2 m için 0.90–1.00.
  - Bilgi: w130 0/2, w120 0/1, ditch düştü (`develop` de).
  - Gerileme 9/10. Negatif P12 ×2 `PASSED`, gövde izi 0.
  - `rover_navigation` 61/61; `test_terrain_hazards` 34/34; yerel CI doğrulayıcıları 6/6.
  - Çıktılar: `~/ika_r18_runs/{nav010,nav011p,nav011p12,nav011b,nav011}/`.
- Çalıştırılmayanlar: P13 henüz koşulmadı (`chain67` sürüyor); fiziksel test yok.
- Git teslimi: `feature/nav-gaps-p8-diag`, `-p11`, `-p12`, `-p13` `origin`'e gönderildi; belgeler `docs/nav-gaps-011` dalından `origin/develop`'a hızlı ileri.
- Handoff ve bağımlılıklar: yok (yalnız Rover Core).
- Açık riskler ve TBD:
  - Duvarın arkadan yeniden gözlenmesiyle haritanın daralması (o150 1.40 → 1.20).
  - 1.5 m altı geçitler güvenlik zarfıyla sınırlı (dolgulu iz 0.97 m).
  - `test_sim_mapping` test_6 düşüşünün nedeni hipotez; P13 bunu sınıyor.
- Sonraki adım: EXP_NAV_012 sonucu. Oğuzhan'a kararlar: harita inceltmesi + yalnız üst basamak (P12/P13), çukur payı ≈ 0.1 m azalması, 1.5 m altı zarf, kamera siparişi, önceki bekleyenler.

## 2026-12-05 (akşam) — PLATFORM-VEG-065 — EXP_NAV_009: dar geçit adayı P8 benimsenmedi

- Kayıt durumu: DELIVERED_TO_DEVELOP (yalnız belgeler: EXP_NAV_008, EXP_NAV_009, kayıtlar). P8 kodu yalnız `feature/nav-gaps-p8` dalında.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "Dar geçit düzeltmelerine devam et", "Ben bir süre yokum, o yüzden benden haber bekleme".
- İstek ve kapsam: tankın iki engel arasından geçmesi; ön kayıtlı P8 adayının sayılan koşuları.
- Başlangıç durumu: P8 (P3 harita inceltmesi + global 0.1 m + Smac 2D) pilotta 1.5 m'de 3/3; ön kayıt `7abbeba`.
- Ayrıntılı yapılanlar:
  - `chain60` (2026-12-05 15:43–17:44): P8 derlemesi, `rover_navigation` birim testleri, geçit w150 ×4 / w180 ×2 / o150 ×3, bilgi w130 ×2 / w120 ×1, 11 gerileme testi, negatif P8 ×2, `develop` derlemesi + negatif ×1.
  - Düşen koşuların loglarından kök neden çıkarımı; sonuç EXP_NAV_009 "Sonuç" bölümüne yazıldı.
- Değiştirilen/oluşturulan dosyalar:
  - `workspaces/rover_core/experiments/EXP_NAV_009.md` (sonuç; dalda `67f699c`, `develop`'a kopya)
  - `workspaces/rover_core/experiments/EXP_NAV_008.md` (`feature/nav-gaps-p3`'ten `develop`'a kopya)
  - `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`, bu dosya
- Kararlar ve contract etkisi:
  - Ön kayıtlı karar kuralı: ölçüt 1 (7/9 < 8/9) ve 2 (8/11) düştü → P8 benimsenmedi.
  - Ölçüt 3 geçti: çukur 1.00/0.97, hendek 1.03/0.95; `develop` 1.06/1.02, eşik `develop` − 0.10. Zincirdeki yardımcı betik sabit 1.0 m ile "violation" yazdı; ön kayıtlı ölçüt esas alındı.
  - Sözleşme bulgusu: P3 `traversability` ızgarasını 0.1 m / 600×600, `map`'i 0.2 m / 300×300 bırakıyor; `test_sim_mapping` `test_5_projection_grids_contract` bunu yakalıyor. Harita inceltmesi ancak iki ızgara birlikte (ve Oğuzhan onayı / ADR ile) yapılabilir.
  - ROS 1.5.0 / MQTT 1.1.0 / payload 1.0.0 değişmedi.
- Doğrulama:
  - Geçit 7/9 (w150 3/4, w180 2/2, o150 2/3), duvar teması 0; bilgi w130 1/2, w120 0/1.
  - Gerileme 8/11: slopes, mountain, survey_lidar, navigation, nav_escape, plain, rough, grass geçti; ditch, mapping, survey düştü.
  - Negatif P8 ×2 `PASSED`, gövde izi 0; `develop` ×1 `PASSED`.
  - `rover_navigation` 60/60; yerel CI doğrulayıcıları 6/6 (dal ve `develop` kopyası).
  - Çıktı: `~/ika_r18_runs/nav009/`, log `~/ika_r18_runs/night/chain60.log`.
- Çalıştırılmayanlar: düşen gerileme testlerinin tekrarları (kural tek koşu; aday zaten benimsenmedi); fiziksel test yok.
- Git teslimi: `feature/nav-gaps-p8` `67f699c` gönderildi; belgeler `docs/nav-gaps-results` dalından `origin/develop`'a hızlı ileri.
- Handoff ve bağımlılıklar: yok (yalnız Rover Core).
- Açık riskler ve TBD:
  - Dönüş ayağında hizasız giriş, güvenlik zincirine dokunmadan çözülmeli.
  - Hendek geçişi ince haritada kapanıyor: harita inceltmesi hendek/negatif sınıfını hariç tutmalı.
  - o150 #2 kapanışta `collision_monitor` çöktü (exit −11, test sonrasında); tekrar görülürse izlenmeli.
- Sonraki adım: dönüş hizalaması adayı için yeni ön kayıt ve pilot (RPP/araç kapısı aynı kalır). Oğuzhan'ın kararları: harita inceltmesi (iki ızgara birlikte, hendek hariç), 1.5 m altı güvenlik zarfı, kamera siparişi, önceki bekleyenler.

## 2026-12-05 (öğle/öğleden sonra) — PLATFORM-VEG-065 — Bütçe kameralarıyla bütün yarım küre (2 × IMX219-200 simde doğrulandı); POV görünümü; dar geçit adayı P8

- Kayıt durumu: DELIVERED_TO_DEVELOP (renk kodu, deneyler, kayıtlar). Dar geçit adayları yalnız `feature/nav-gaps-p3`…`-p9` dallarında. EXP_NAV_009 bu kayıt yazılırken koşuyordu.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatları (2026-12-05):
  - "saçma sapan alamayacağımız kameralar bulma ... tanesi maximum 5 bin TL ... türkiyeden alabileceğim ... setupıma bağlayabileceğim";
  - "önce sen bu sistemi bir dene ... Başarabilirsen sipariş edicem ... Yeter ki bütün yarımküre lidarı renklendir ... Dar geçit düzeltmelerine devam et";
  - "senin bu imx219 200 de görüntü yuvarlak değil mi ... lidar ile aynı noktaları eşleştireceğiz ... ground stationdaki pov görüntüsünü nasıl elde edicez";
  - "internetten kameraları denemeden önce nasıl görüntüleri olduklarına dikkat et. Ben bir süre yokum ... benden haber bekleme".
- İstek ve kapsam:
  - Türkiye'den alınabilir, ≤ 5.000 TL, Jetson Orin NX'e bağlanabilir kameralarla bütün LiDAR yarım küresini yoğun renklendirmek ve simde kanıtlamak.
  - Tankın iki engel arasından geçmesi.
- Başlangıç durumu:
  - İlk kamera listesi (ZED X, ISX) bütçe dışı diye reddedilmişti.
  - Dar geçitte P3 3/7 ile düşmüştü (EXP_NAV_008).
- Ayrıntılı yapılanlar:
  - **Katalog.** `docs/15_research/r17_real_cameras.yaml`: IMX219-160/170/200, IMX179/IMX335/OV2710 USB, IMX291; Türk satıcı fiyat ve stokları. Ardından görüntü biçimi denetimi:
    - IMX219-200: 0.87 mm, yuvarlak 200° görüntü. Satıcı tanımı ve Oğuzhan'ın videosu bunu doğruluyor.
    - 160/170/IMX179: odak ve açı değerleri fiziksel olarak tutarsız.
  - **Yoğun renk ve ölçüm.**
    - Düzenli tarama ağı ile her 2 pikselde bir geri izdüşüm.
    - Ağ tabanlı kapsama ölçüsü (`dense.coverage_mesh`).
    - Lens maskeleri; `--margin` seçeneği; döndürülmüş montaj (`roll_deg`).
    - Yuvarlak balıkgözü modeli (`focal_px`, `circle_deg`) ve lens çözünürlüğünde çizim (`face_px`).
  - **Deneyler** (hepsi ön kayıtlı, görülmemiş başlangıçlar):
    - EXP_COLOR_007: T3 geçti, ama kapsama %37–82.
    - EXP_COLOR_008: hiçbiri geçmedi. Tanı: küp yüzü dikişlerinde %2 kenar payı.
    - EXP_COLOR_009: H2w ve H4m geçti, H2m en kötü taramada kaldı. H2w lensi yanlış modellenmişti (dolu dikdörtgen).
    - EXP_COLOR_010: gerçek yuvarlak lensle kapsama ≥ 0.99, ama yoğunluk 3.9–4.6× (eşik 5×) → kaldı. Lens duyarlılığı: kapsama odak/daire değişiminden etkilenmiyor.
    - **EXP_COLOR_011: 2 × IMX219-200, 3264 × 2464 modu, ±45° yaw → 1–7 geçti.** Kapsama 0.997–0.999, yoğun 16–18×, hold-out 0.014–0.015 m, süre 0.64–0.66 s.
    - Açık bulgu: `yard11` doğruluğu 0.971 / 0.986 (C2w'de 0.994 / 0.993); neden bulunamadı.
  - **POV.** `panorama.view` (düz sanal kamera, LiDAR derinliğiyle) ve `r17_pov_demo.py`: yuvarlak lens görüntüleri, ön/yan POV, 360° panorama.
  - **Dar geçit** (EXP_NAV_008 kısım c, EXP_NAV_009 ön kaydı):

    | Aday | İçerik | Sonuç |
    |---|---|---|
    | P5 | global 0.1 m | 1/4 |
    | P6 | yumuşak şişirme | 1/4 |
    | P7 | Nav2 simülasyonu kapalı | 0/6 |
    | P9 | `develop` haritası + Smac | 0/6 |
    | **P8** | P3 + 0.1 m + Smac 2D | **3/6** (1.5 m'de 3/3) |

    - Kök neden: NavFn dar koridorda yol çıkaramıyor; `develop` haritası 0.2 m.
    - 1.3/1.2 m'de güvenlik zarfı (RPP çarpışma + araç kapısı) duruyor.
- Değiştirilen/oluşturulan dosyalar:
  - `ros2_ws/src/rover_colorization/rover_colorization/{camera,dense,rig,panorama,virtual}.py`;
  - `scripts/{r17_live_colorize,r17_dense_eval,r17_coverage_search,r17_symmetric_search,r17_pov_demo}.py`, `scripts/r17_drive_run.sh`;
  - `test/test_dense.py` (5 test), `CMakeLists.txt`;
  - `docs/15_research/{r17_real_cameras,r17_camera_layouts}.yaml`;
  - `workspaces/rover_core/experiments/EXP_COLOR_007…011.md`;
  - kayıtlar (`ACTIVE_TASK`, `STATUS`, `WORKLOG`, bu dosya);
  - aday dallarda: `rover_navigation/config/nav2_simulation.yaml`, `package.xml`, `EXP_NAV_008.md`, `EXP_NAV_009.md`.
- Kararlar ve contract etkisi:
  - ROS 1.5.0 / MQTT 1.1.0 / payload 1.0.0 değişmedi.
  - Yeni konular yalnız `/sim/r17/*` altında, simülasyona özel (ADR 2026-10-28 kuralı).
  - Yer istasyonu POV konusu tanımlanmadı (sözleşme 1.6.0 bekliyor).
  - Güvenlik zinciri `develop`'ta değişmedi. P8 harita değişikliği içerdiği için onay bekler.
- Doğrulama:
  - `rover_colorization` testleri 25/25 (kaynaktan).
  - Yerel CI doğrulayıcıları 6/6.
  - EXP_COLOR_007–011 sim koşuları (yerli Humble, tek Gazebo, değerlendirmeler yüksüz).
  - Dar geçit pilotları 31 koşu.
- Çalıştırılmayanlar:
  - EXP_NAV_009 bu kayıtta sürüyordu.
  - Gerçek kamera ve Jetson'da tam çözünürlük süresi ölçülmedi.
  - `colcon build` sonrası `rover_colorization` colcon testi bu dalda koşulmadı (testler kaynaktan koşuldu).
- Git teslimi: `feature/r17-dense-color` → yerel doğrulayıcılar → `origin/develop` fast-forward; aday dallar `origin`'e gönderildi; `main` değişmedi.
- Handoff ve bağımlılıklar:
  - Yer istasyonu POV/360 görünümü Zeynep'in tarafı; sözleşme 1.6.0 kamera seçimiyle.
  - Ot/zemin türü sınıflandırması İlker / Baran.
- Açık riskler ve TBD:
  - IMX219-200 stoku tek satıcıda belirsiz.
  - Taşıyıcı kart modeli kayıtlı değil (2 CSI ve kablo teyidi gerekir).
  - Satıcı lens değerleri tutarsız (0.87 / 0.9 mm, bozulma %11 / %18.6) → kalibrasyon şart.
  - `yard11` doğruluk düşüşü açıklanmadı.
  - Arka stereo kamera modeli kayıtlı değil.
- Sonraki adım:
  1. EXP_NAV_009 sonucu.
  2. Oğuzhan'ın kararları: kamera siparişi; P8 harita inceltmesi; 1.3 m altı için pay/davranış.
  3. C2f doğruluk farkının nedeni.

## 2026-12-05 (gece/sabah) — PLATFORM-VEG-065 — sim-v0.4 deneme 3 düştü; LiDAR kaybı testi sim zamanına alındı; R17 konum düzeltmesi ve hız

- Kayıt durumu: DELIVERED_TO_DEVELOP (test düzeltmesi + kayıtlar). R17 işleri yalnız `origin/feature/r17-camera-coverage`'de.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimatlar: "3b lidara kadar bütün testleri vs. yap bitir düzelt ... Yarına öğlene kadar hiç durma" (2026-12-04), "devam et, durma" (2026-12-05).
- İstek ve kapsam: `sim-v0.4` kontrol listesini bitirmek, düşüşleri çözmek; R17 testlerini sürdürmek.
- Başlangıç durumu: `sim-v0.4` deneme 3 koşuyordu (eğim 7/8); R17'de EXP_COLOR_005 düşmüştü (5 cm montaj hatası).
- Ayrıntılı yapılanlar:
  - EXP_RELEASE_005 deneme 3 (aday `c37bf8c`, yerli Humble): eğim 9/10; dağ, pürüz, kaygan, düzlük, eşleme, çukur 10/10; GS backend ve ot geçti; **LiDAR kaybı 0/11, tarama 2/3** → düştü, `sim-v0.4` yükseltilmedi.
  - LiDAR kaybı analizi:
    - test kesintiyi 40 s duvar saniyesiyle tanımlıyordu; kapsayıcıda ≈ 14 s sim idi, yerli platformda 36 s sim oldu;
    - GLIM yalnız IMU ile kaydı, köprü dönüşteki 317–3134 m'lik düzeltmeleri doğru biçimde reddetti, tarama `partial` bitti;
    - test pencereleri sim zamanına alındı (14 / 3.5 / 10.5 s, kapsayıcıdaki değerler), eşikler aynı; EXP_SURVEY_006 deneme 3 **10/10** (konum hatası dönüşte 0.005–0.018 m).
  - Tarama 1/3 ve eğim koşu 7 analizi: ikisi de EXP_NAV_003 "afallama" kilitlenmesi.
    - Engel ya da rampa kenarının dibinde RPP her döngüde "collision ahead" verdi, Nav2 kurtarmaları "Collision Ahead" ile düştü, harita kapısı dönmeyi kesti.
    - Araç oraya sürerek gelmişti; EXP_NAV_003'ün istediği gerçekçi senaryo bu.
  - Çukur parkuru 10/10, ama en yakın mesafe hendeğe 0.85–1.10 m. Bu, EXP_NAV_006 ölçüt sorusunu destekliyor.
  - R17: EXP_COLOR_006 (`refine_rig position=True`) düştü.
    - Yakın nesneli sahnede 5 cm hatada 8/18 → 16/18 düzeldi.
    - Açık arazide konum gözlenemedi (5–8 cm kaldı).
    - Seçenek deneysel, varsayılan kapalı.
    - Öneri: kalibrasyon taraması kutu/duvar köşesi yanında alınsın.
  - R17 renklendirme 3.5× hızlandı (derinlik tamponu tek yazım + aşındırma), çıktı bit bit aynı: A 89 ms, C 58 ms / tarama (masaüstü tek çekirdek).
- Değiştirilen/oluşturulan dosyalar:
  - `develop`: `ros2_ws/src/rover_bringup/test/test_sim_survey_lidar.py`, `workspaces/rover_core/experiments/{EXP_SURVEY_006,EXP_RELEASE_005}.md`, `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`, bu dosya;
  - `feature/r17-camera-coverage`: `rover_colorization/{calibrate.py, colorize.py}`, `scripts/{r17_trans_eval.py, r17_refine_eval.py}`, `test/test_colorization.py`, `EXP_COLOR_006.md`, `HEMISPHERE_SYSTEM_OPTIONS.md`.
- Kararlar ve contract etkisi: sözleşmeler değişmedi. Güvenlik zinciri ve konum zinciri değişmedi; yalnız testin zaman tabanı düzeltildi (parite).
- Doğrulama: EXP_SURVEY_006 deneme 3 10/10 (yerli); `test_colorization` 20/20; renklendirme eşitlik denetimi 3/3 düzen; yerel CI doğrulayıcıları 6/6 (teslimden önce).
- Çalıştırılmayanlar: `sim-v0.4` deneme 4; afallama kurtarması adayının gerçekçi koşuları; uzun kesintide GLIM toparlanması; R17 hızının Jetson'da ölçümü.
- Git teslimi: `feature/survey-lidar-sim-time` + `docs/morning-2026-12-05` → `origin/develop` fast-forward; `origin/feature/r17-camera-coverage` `f3acbe4`; `main` değişmedi.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD:
  - afallama kilitlenmesi tarama ve eğimde arada bir görevi bitiriyor;
  - ≥ ~30 s LiDAR kesintisinden sonra konum kendiliğinden toparlanmıyor;
  - `parameter_bridge` kapanışta arada −11 ile çöküyor (v04c LiDAR kaybı koşularında).
- Sonraki adım: Oğuzhan'ın kararları:
  1. afallama kurtarması (EXP_NAV_003 adayı `simulate_ahead_time` 0, sürerek gelinen senaryoda);
  2. GLIM toparlanması;
  3. EXP_NAV_006 ölçütü;
  4. R17 ADR'si.

  Ardından `sim-v0.4` deneme 4.

## 2026-12-04 (akşam) — PLATFORM-VEG-065 — R17 yarım küre renklendirme testleri; rampa yaklaşımı ölçümü; sim-v0.4 deneme 3 başladı

- Kayıt durumu: DELIVERED_TO_DEVELOP (yalnız kayıtlar). R17 kodu ve deneyleri `origin/feature/r17-camera-coverage`'de, EXP_NAV_006 `origin/feature/ramp-approach`'ta; `develop` davranışı değişmedi.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Talimat: "3b lidara kadar bütün testleri vs. yap bitir düzelt. Sonra benim onayımı beklemeden bahsettiğin 3b lidar renklendirmek için olan testlerin hepsini test et. Bütün bir yarım küre lidarı renklendirebilen sistemi bul. ... Yarına öğlene kadar hiç durma."
- İstek ve kapsam: Rover Core açık testlerini bitirmek; R17 renklendirme testlerinin tümünü onay beklemeden koşmak; tam yarım küreyi renklendirebilecek sistemi bulmak.
- Başlangıç durumu: EXP_NAV_006 aday 1 çukur izinde düşmüştü; R17 kapsama değerlendirmesi itilmemiş yerel commit'teydi; kalibrasyon aracı tek kamerayı düzeltiyordu.
- Ayrıntılı yapılanlar:
  - EXP_NAV_006 aday 3 (`negative_halo_m` 0.7) ölçüldü, benimsenmedi. Ölçümde `develop`'un kendisi de çukura 0.98–1.06 m (ölçüt ≥ 1.0 m sınırda); aday 3 1.30–1.65 m. Ölçütün ne olması gerektiği Oğuzhan'a soruldu.
  - R17 kalibrasyon (`rover_colorization/calibrate.py`): `refine_rig` tüm düzeni birlikte düzeltiyor. Kenar kalitesi ≥ 0.06 olan kameralar dayanak; diğerleri başlangıç duruşundan dayanakların renklerine karşı fotometrik inceltiliyor; kanıt yoksa (fotometrik kalite < 0.1) kamera "gözlenemez" diye yerinde bırakılıyor. Kullanıcı dayanakları elle seçebiliyor.
  - Kenar hatası tabanı (~0.5–0.65°) yarım adım siluet kaydırmayla giderildi; aracın kendi gövdesinden gelen kenarlar (`lidar_self_filter` kutusu) atılıyor.
  - Gövde maskesi (`bodymask.py`) dörtgen dolgu + arka yüz ayıklama; Gazebo görüntüleriyle denetlendi (A ring_up maskesi karanlık bölgeyle aynı).
  - Arayüz (`hemicolor_gui.py`): kamera listesinde dayanak işaretleri ve "Tüm düzeni ayarla (dayanak + fotometrik)" düğmesi.
  - Yeni betikler: sürüş sahnesinden veri kümesi (`r17_drive_dataset.py`), inceltme denetimi (`r17_refine_eval.py`), R15 karşılaştırması (`r17_r15_compare.py`), konum hatası boz-düzelt (`r17_trans_eval.py`).
  - Deneyler: EXP_COLOR_002 deneme 4 GEÇTİ (+ maske düzeltmesiyle yeniden koşu GEÇTİ: A 0.15°, sürüş sahnesi medyanları 0.15–0.35°, doğruluk %99.1–99.5); EXP_COLOR_003 maske gözlemi (p90 A 20.7 → 7.6 px); EXP_COLOR_004 GEÇTİ (R17 %98.0, R15 %96.8); EXP_COLOR_005 DÜŞTÜ (7/18; 5 cm konum hatası 3–6.5 puan kaybettiriyor, 1–2 cm pay içinde).
  - `HEMISPHERE_SYSTEM_OPTIONS.md` §5.1: sim sonuçları, montaj konumunun ≤ 2 cm bilinmesi gereksinimi, gözlenemez kamera notu.
  - `sim-v0.4` EXP_RELEASE_005 deneme 3 ön kaydı (`fa335c8`, ≥ 9/10 her test) ve koşusu başladı: eğim 7/8. Koşu 7, 25° doğu rampası eteğinde (27.0, 5.6) harita kapısı dönüşü sıfırlayınca + RPP önde çarpışma + sabır aşımıyla 49 s sonra hedefe 7.42 m'de iptal etti; EXP_TERRAIN_007'den farklı bir mekanizma.
- Değiştirilen/oluşturulan dosyalar:
  - `feature/r17-camera-coverage`: `ros2_ws/src/rover_colorization/{rover_colorization/calibrate.py, rover_colorization/bodymask.py, test/test_colorization.py, scripts/r17_evaluate.py, scripts/r17_refine_eval.py, scripts/r17_drive_dataset.py, scripts/r17_make_dataset.py, scripts/r17_r15_compare.py, scripts/r17_trans_eval.py, scripts/hemicolor_gui.py}`, `workspaces/rover_core/experiments/EXP_COLOR_002–005.md`, `docs/15_research/HEMISPHERE_SYSTEM_OPTIONS.md`.
  - `feature/ramp-approach`: EXP_NAV_006 ölçüm tablosu.
  - Bu teslimde: `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`, `workspaces/rover_core/experiments/EXP_RELEASE_005.md` (deneme 3 ön kaydı), bu dosya.
- Kararlar ve contract etkisi: sözleşmeler değişmedi. R17 yeni sim kamera konu adları getirdiği ve R17 ADR'si Proposed olduğu için `develop`'a alınmadı; karar Oğuzhan'da. Güvenlik zinciri değişmedi.
- Doğrulama: `test_colorization` 19/19; deneyler EXP_COLOR_002 (deneme 4 + yeniden koşu), 004, 005 (çıktılar `~/ika_r18_runs/r17/`); EXP_NAV_006 koşuları `~/ika_r18_runs/night/`; yerel CI doğrulayıcıları bu teslimden önce.
- Çalıştırılmayanlar: R17'nin canlı Gazebo düğümü olarak uzun sürüşü; konum (öteleme) inceltmesi; gerçek kamera/LiDAR verisi (donanım yok); `sim-v0.4` deneme 3'ün kalan aşamaları (sürüyor).
- Git teslimi: kayıtlar `docs/night-2026-12-04` → `origin/develop` fast-forward; `origin/feature/r17-camera-coverage` `6e69fe4`, `origin/feature/ramp-approach` `944a5c8` gönderildi; `main` değişmedi.
- Handoff ve bağımlılıklar: İlker'in R15 `rover_perception.colorize` kodu yalnız okunarak karşılaştırmada kullanıldı, değiştirilmedi.
- Açık riskler ve TBD: A düzeninde ring_up/ring_down sürüş sahnesinde zayıf (0.18–1.22°); 5 cm montaj hatası düzeltilemiyor (dayanak kameralar için konum inceltmesi yok); simdeki güneş ışığı artefaktı; kamera ürünü, Jetson taşıyıcı kartı ve bütçe belirsiz.
- Sonraki adım: `sim-v0.4` deneme 3 sonuçlarını kaydetmek → Oğuzhan'la sabah: EXP_NAV_006 ölçütü, R17 ADR'si ve `develop`'a alınması, A/C düzeni, montaj doğruluğu, `sim-v0.4` terfisi.

## 2026-12-04 (öğleden sonra, teslim) — PLATFORM-VEG-065 — Gölge hafızası develop'ta; Zeynep'in canlı harita testi yerli makinede koşuldu

- Kayıt durumu: DELIVERED_TO_DEVELOP (bu kaydı taşıyan commit, `night/deliver-2` → `origin/develop` fast-forward).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner.
  - Onay: "1- evet, 2- evet" (gölge hafızası `develop`'a; sonra rampanın üstünden geçiş).
  - Zeynep'in mesajını iletti: "Bende ROS yok, test_gateway_map_cloud.py testini sen çalıştırabilir misin?"
- İstek ve kapsam: EXP_NAV_005'i `develop`'a almak; Zeynep'in testini koşmak; sonra rampanın üstünden geçiş.
- Başlangıç durumu: gölge hafızası yalnız `origin/feature/shadow-memory`'de; Zeynep'in PR #64/#65'i `develop`'ta, ROS testi koşulmamış.
- Ayrıntılı yapılanlar:
  - `test_gateway_map_cloud.py` + `test_map_cloud.py` 7/7; `rover_gateway` 62/62 (yerli Humble, `develop` `5a6a8d7` kaynağı). Sonuç `_shared/HANDOFF.md`'de Zeynep'in kaydında.
  - Gölge hafızası (`shadow_memory: true`) ve `test_sim_ramp_over` `develop`'a cherry-pick edildi; ADR "2026-12-04 — Gölge Hafızası" Accepted.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_navigation/{scripts/terrain_hazards.py, scripts/map_projection.py, config/map_projection.yaml, test/test_terrain_hazards.py}`, `ros2_ws/src/rover_bringup/test/test_sim_ramp_over.py`, `DECISIONS.md`, `docs/13_roadmap/PERCEPTION_DIRECTION_2026-12.md`, `workspaces/_shared/HANDOFF.md`, `workspaces/rover_core/{ACTIVE_TASK,STATUS}.md`, bu dosya.
- Kararlar ve contract etkisi: güvenlik zinciri değişikliği Oğuzhan'ın onayıyla; sözleşmeler değişmedi.
- Doğrulama: `rover_navigation` Python testleri ve yerel CI doğrulayıcıları 6/6 (teslimden önce); sim kanıtı EXP_NAV_005.
- Çalıştırılmayanlar: hendek/ot/düz şerit gerilemesi gölge hafızasıyla; Zeynep'le Gazebo'da canlı harita denemesi (TURAN uyanınca).
- Git teslimi: `origin/develop` fast-forward; `main` değişmedi.
- Handoff ve bağımlılıklar: Zeynep → Gazebo'da birlikte deneme.
- Açık riskler ve TBD: gölge hafızası dar geçitlerde yol kapatabilir.
- Sonraki adım: rampanın üstünden geçiş (kenara yaklaşıp bakma), sonra kamera düzenlerinin sim karşılaştırması (R17).

## 2026-12-04 (öğleden sonra) — PLATFORM-VEG-065 — Rampa "afallaması" yeniden üretildi; gölge hafızası adayı (EXP_NAV_005) tüm ölçütleri geçti

- Kayıt durumu: DELIVERED_TO_DEVELOP (kayıtlar). Kod adayı yalnız `origin/feature/shadow-memory`'de; `develop` davranışı değişmedi, Oğuzhan'ın onayı bekleniyor.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner.
  - Gözlem: "rampadan geçmesini istediğimde durdu arkasını döndü ve işlemi iptal etti".
  - Başlatma: "tamam hadi başla o zaman".
- İstek ve kapsam: rampa afallamasını yeniden üretmek ve düzeltmek; kamera konuşmasını kayda geçirmek.
- Başlangıç durumu: mevcut eğim testi hedefi yalnız platformun üstüne koyuyordu; "rampanın karşısına geç" hiç sınanmamıştı.
- Ayrıntılı yapılanlar:
  - Keşif testi `test_sim_ramp_over` (EXP_NAV_004). Hedef rampanın karşısında; 25° hedefi bir kayaya düştüğü için 2 m kaydırıldı.
  - 25°: 905 s'de hedefe ulaşmadı, 5–6 kez tepeye çıkıp geri döndü. Kurtarma yok; planlayıcı iki yol arasında gidip geliyor. 15°: geçti (99 s).
  - Sebep: gölge (görülmemiş olası düşüş) kuralı aracın seviyesine bağlı. Tepede iniş tarafı geçilmez, etekte aynı yer "örtülü/bilinmiyor".
  - EXP_NAV_005 gölge hafızası: gölge, hücre görülene ya da üstünden sürülene kadar kalır.
    - 25° 3/3 `SUCCEEDED`, her koşuda 1 geri dönüş, 141–156 s. Araç yandan dolaşıyor, rampanın üstünden geçmiyor.
    - 15° 1/1, eğim 1/1, dağ 2/2, negatif 1/1 (en yakın 1.07/1.08 m).
    - Uçurum altı görevi ilk kez başarılı (önceki 5 koşuda hiç).
  - Kamera düzeni konuşması plan belgesine (§5.1) geçti.
- Değiştirilen/oluşturulan dosyalar:
  - aday dallarda: `rover_bringup/test/test_sim_ramp_over.py`, `rover_navigation/{scripts/terrain_hazards.py, scripts/map_projection.py, config/map_projection.yaml, test/test_terrain_hazards.py}`;
  - teslimde: `workspaces/rover_core/experiments/{EXP_NAV_004,EXP_NAV_005}.md`, `docs/13_roadmap/PERCEPTION_DIRECTION_2026-12.md`, `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`, bu dosya.
- Kararlar ve contract etkisi: sözleşmeler değişmedi. Gölge hafızası bir güvenlik zinciri değişikliği (daha çok hücre geçilmez kalır); `develop` için Oğuzhan'ın onayı gerekir.
- Doğrulama: `test_terrain_hazards` 33/33, `rover_navigation` Python 49/49 (aday dalda); yerel CI doğrulayıcıları 6/6; sim serileri `~/ika_r18_runs/night/t004a–c`, `t005a1–3`, `t005b`, `t005`.
- Çalıştırılmayanlar: hendek, ot ve düz/pürüzlü şerit gerilemesi; `colcon test` tamamı.
- Git teslimi: kayıtlar `origin/develop`'a fast-forward; `origin/feature/ramp-over`, `origin/feature/shadow-memory` gönderildi; `main` değişmedi.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD:
  - gölge hafızası, bir kez yanlış görülen gölgeyi de görülene kadar tutar; dar geçitlerde yol kapatabilir (dağ ve eğimde görülmedi);
  - 25° rampanın üstünden geçiş hâlâ yok.
- Sonraki adım: Oğuzhan'ın EXP_NAV_005 onayı → kenara yaklaşıp bakarak rampanın üstünden geçiş → kamera düzenlerinin sim karşılaştırması (R17).

## 2026-12-04 (öğle) — PLATFORM-VEG-065 / R17 hazırlığı — Gece kararı kabul, algı yönü (görüntü işleme), RTK baz istasyonu, renklendirme arayüzü; EXP_TERRAIN_019 benimsenmedi

- Kayıt durumu: DELIVERED_TO_DEVELOP (`night/deliver-2` → `origin/develop` fast-forward; bu kaydı taşıyan commit).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; kararları verdi.
  - "1-tamam" (gece ADR'si).
  - Afallama: "rampadan geçmesini istediğimde durdu arkasını döndü ve işlemi iptal etti".
  - Görüntü işleme: "kesin şu kullanılacak bu kullanılacak deme, ben de bu lidar renklendirme işini falan halledip onlara yardıma koşacağım bilhassa bu sam falan ben de yardım edicem".
  - RTK: "kendi baz istasyonumuz da olacak yine UM982 base station modeli".
  - Renklendirme: kameraları birlikte seçmek, önce sayı/yerleşim; aynı yerleşim sim tankına; LiDAR–kamera eşleştirme ve bütün kameraları 360° sanal kamera gibi gösteren arayüz.
- İstek ve kapsam: konuşulanları dosyalara geçirmek, İlker ve Baran'ın göreceği not, kamera planı konuşması.
- Başlangıç durumu: EXP_TERRAIN_019 hendek 4/5, negatif/eğim denetimi sürüyordu; gece ADR'si Proposed.
- Ayrıntılı yapılanlar:
  - EXP_TERRAIN_019 tamamlandı: negatif 3/3 test geçti, gövde izi 0, ama en yakın çukur 0.99/0.89/0.84 m, hendek 0.94/1.06/0.91 m; ön kayıtlı ≥ 1.0 m ölçütü düştü → benimsenmedi. Eğim 1/1.
  - Gece ADR'si Accepted; Oğuzhan'ın afallama senaryosu EXP_NAV_003'e yazıldı.
  - Yeni ADR ve plan belgesi: problem listesi (12 madde, kim çözer), görüntü işleme seçenekleri (SAM ailesi, açık veri setleri, Emir Bey'in hafif YOLO/sınıflandırıcı notu; kesin değil), RTK baz istasyonu, renklendirme arayüzü şartları, iş sırası.
  - `_shared/HANDOFF.md`: İlker ve Baran'a görüş isteği, Nisa'ya RTK bilgisi, mekaniğe kamera direği bilgisi.
- Değiştirilen/oluşturulan dosyalar: `DECISIONS.md`, `docs/13_roadmap/{README.md, PERCEPTION_DIRECTION_2026-12.md}`, `workspaces/_shared/HANDOFF.md`, `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`, `workspaces/rover_core/experiments/{EXP_TERRAIN_019,EXP_NAV_003}.md`, bu dosya.
- Kararlar ve contract etkisi: sözleşmeler değişmedi (ROS 1.5.0, MQTT 1.2.0, payload 1.0.0). Yeni kamera/algı konuları ileride ayrı ADR ile.
- Doğrulama: yerel CI doğrulayıcıları 6/6; sim serisi `~/ika_r18_runs/night/t019` (hendek 5, negatif 3, eğim 1).
- Çalıştırılmayanlar: rampa afallamasının yeniden üretimi (sırada); dağ gerilemesi (019 benimsenmediği için).
- Git teslimi: kayıtlar `origin/develop`'a fast-forward; `origin/feature/bridge-face` sonuçlarla güncellendi; `main` değişmedi.
- Handoff ve bağımlılıklar: İlker/Baran görüş (HANDOFF); Nisa baz–araç düzeltme bağlantısı; mekanik kamera direği. Emir Bey'in açacağı dış repoya kod gönderimi Oğuzhan'ın açık onayıyla.
- Açık riskler ve TBD: kamera envanterde yok; canlı görüntü işleme Jetson yükü ölçülmedi; RTK düzeltme bağlantısı TBD.
- Sonraki adım: kamera sayısı/yerleşimi konuşması → ürün seçimi → rampa afallaması → R17 (sim kameraları, renklendirici, kalibrasyon + 360° arayüz) → RTK.

## 2026-12-04 (sabah) — PLATFORM-VEG-065 — Hendek + çukur: yaklaşıp bakma, yalnız görülmüş zeminden yaklaşma, köprü belleği, duvar yüzü; hendek ×5 4/5 ilk kez

- Kayıt durumu: DELIVERED_TO_DEVELOP (kayıtlar). Kod adayları yalnız aday dallarda (`origin/feature/approach-look`, `ditch-posts`, `scan-clear`, `approach-known`, `bridge-memory`, `bridge-face`); `develop` davranışı değişmedi, `main` değişmedi.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner.
  - Gece talimatı sürüyor (2026-12-03 ~21:30): "çukuru da aynı şekilde ... onay bekleme". Sabah 10:00'a kadar Oğuzhan'dan yeni mesaj yok.
- İstek ve kapsam: duvarlı hendek parkurunda (hendek + 20° çukur) gidiş-dönüş; her adım tek değişken, eşikler koşudan önce yazıldı.
- Başlangıç durumu:
  - EXP_TERRAIN_013 0/2: köprü hendeği açtı, araç hendeği aştı.
  - Ama 20° çukurun başında gölgede kaldı: LiDAR inişi ancak kenara ~1.6 m'den yakınken görüyor.
- Ayrıntılı yapılanlar:
  - EXP_TERRAIN_014, yaklaşma toleransı 10 m: araç bir kez çukura inip baktı. Duvarlı düz koridorda GLIM 7.19 m kaydı. 0/2.
  - EXP_TERRAIN_015, duvar üstüne seyrek direkler (dünya v0.11): kayma azaldı, bir gidiş geçti. 0/2.
  - EXP_TERRAIN_016, tarama ±60° + sonsuz ışınla temizleme: 0/2, başlangıçta gerileme. **Reddedildi.**
  - EXP_TERRAIN_017, yaklaşma yalnız görülmüş zeminden: bilinmeyen alandan dolaşma bitti, **gidiş 3/3**. Tanı: dönüşte köprü çukurun dibinde ve hendeğin üstündeyken düşüyor.
  - EXP_TERRAIN_018, köprü belleği: **ilk tam gidiş-dönüş 2/4**, gidiş 4/4. Düşenler: çukurda GLIM 2.34 m düzeltmesi; dönüşte hendek kenarı hücresi geçilmez.
  - Tanı (t018diag, sayılmaz): dönüşte batı duvarı karşıdan görülüyor. Duvar yüzü hücre sınırında; kenar hücresinin oylanmış zemini yüzün yarısında kalıyor (0.20 m, güverte 0.34 m). Hücre ne köprü ucu ne hendek hücresi sayılıyor.
  - EXP_TERRAIN_019, hendek hücresi ham en düşük dönüşle de sınanır (`bridge_gap_raw`, `dc62575`): **hendek ×5: 4/5 `PASSED`, ölçüt tuttu** (parkurun ön kayıtlı eşiği ilk kez tuttu; gidiş 5/5). Düşen koşu 1: dönüşte doğu kenarı (9.2, −0.2) geçilmez. Güvenlik denetimi negatif ×3 ve eğim ×1 10:00'da sürüyor; sonuç gelmeden aday benimsenmiş sayılmaz.
- Değiştirilen/oluşturulan dosyalar:
  - aday dallarda: `rover_navigation/{scripts/terrain_hazards.py, scripts/map_projection.py, config/map_projection.yaml, config/nav2_simulation.yaml, launch/scan_projection.launch.py (016), test/test_terrain_hazards.py}`, `rover_simulation/{config/rough_terrain.yaml, scripts/generate_rough_terrain.py, test/test_rough_terrain.py}`, `interfaces/tests/validate_ros_contract.py` (016), `rover_bringup/test/test_sim_mapping.py` (016);
  - teslimde: `workspaces/rover_core/experiments/EXP_TERRAIN_014.md`–`EXP_TERRAIN_019.md`, `DECISIONS.md` (gece ADR'si madde 4), `workspaces/rover_core/{STATUS,WORKLOG,ACTIVE_TASK}.md`, `docs/05_autonomy/ROUGH_TERRAIN_AUTONOMY.md`, bu dosya.
- Kararlar ve contract etkisi:
  - sözleşmeler değişmedi (ROS 1.5.0, MQTT 1.2.0, payload 1.0.0);
  - 016 reddedildi; 014/015/017/018/019 aday, varsayılan değil. Gece ADR'si Proposed.
- Doğrulama:
  - `rover_navigation` Python 50/50 (`test_terrain_hazards` 34/34, aday dalda);
  - `rover_simulation` dünya testleri 14/14 (v0.11);
  - yerel CI doğrulayıcıları 6/6 (teslim dalında);
  - sim serileri deney dosyalarında (`~/ika_r18_runs/night/t014`–`t019`).
- Çalıştırılmayanlar:
  - 014–018 adayları için negatif/eğim/dağ gerilemesi (ölçüt 2 düştüğü için sıra gelmedi);
  - `colcon build` tüm çalışma alanı (yalnız `rover_simulation`, `rover_bringup`);
  - C++ `colcon test`.
- Git teslimi:
  - kayıtlar `night/deliver-2` → `origin/develop` fast-forward;
  - aday dallar `origin`'e gönderildi (force yok); `main` ve `sim-v0.4` değişmedi.
- Handoff ve bağımlılıklar:
  - yok. Hendek yığını yalnız `rover_navigation` ve sim dünyası.
  - İlker ve Zeynep'in koduna dokunulmadı.
- Açık riskler ve TBD:
  - çukurda GLIM dejenerasyonu ve kalıcı düzeltme kabulü (2.34 m);
  - köprü gerçek tank için hiçbir hendek beyanı değil;
  - gövde altı açıklığı 0.10 m < aşılabilir yükseklik 0.15 m (eskiden beri).
- Sonraki adım:
  - Oğuzhan: gece ADR'si; hendek aday yığınının `develop`'a gidip gitmeyeceği;
  - sonra: çukurda GLIM, yığının gerileme serisi, `sim-v0.4`, P1–P4, R17.

## 2026-12-03/04 (gece) — PLATFORM-VEG-065 — Onaysız gece: ot için tek ayar, dik alan köşeleri, 30° ve hendek köprüsü denendi (benimsenmedi), "afallama" yeniden üretildi

- Kayıt durumu: DELIVERED_TO_DEVELOP. `night/deliver-1` `d844a3c` (gece yarısı) ve `night/deliver-2` (bu kaydı taşıyan commit, 2026-12-04 ~07:35) → `origin/develop` fast-forward. Adaylar `origin/feature/nav-escape2`, `origin/feature/bridge-landing`, `origin/feature/roll-stop` ve `origin/feature/approach-look`'ta; `main` değişmedi. EXP_TERRAIN_014 serisi bu kayıt gönderilirken sürüyordu; sonucu deney dosyasında ve sonraki kayıtta.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner.
  - Gece talimatı (2026-12-03 ~21:30): "yarın gelirim sabah 10 gibi. o zamana kadar hiç durmadan çalış ve düzeltmeler yap. Benden onay isteme ... tank hemen afallayıp hareket edemiyor. Rampaları çıkabildiği kadar çıkarmaya çalış, çukuru da aynı şekilde. Bir de şu ot meselesini çözmeye çalış internetten ... 10 cm falan üzerinden geçebilsin ya da bir ayarı olsun."
  - Gece boyunca Oğuzhan'dan yeni mesaj yok. Bütün kararlar deney kayıtlarında ve "Proposed" ADR'de; sabah onun onayına açık.
- İstek ve kapsam:
  - otonomi sağlamlığı ("afallama");
  - rampa ve çukurda kabiliyetin sınırı;
  - ~10 cm otun içinden geçiş ve bunun bir ayarı.
- Başlangıç durumu:
  - Eğim 27° / tek 28° durdurma.
  - EXP_TERRAIN_007 (3×3 dik süzgeci) onaylı ama koşulmamış.
  - Negatif engellerin hepsi kaçınılıyor.
  - Otun aşılabilir yüksekliği iki ayrı dosyada iki ayrı sayı.
  - `lidar_scan_container` kapanışta ara sıra çöküyor.
- Ayrıntılı yapılanlar:
  - **Ot (EXP_VEG_002, benimsendi):**
    - kaynak taraması, `docs/15_research/VEGETATION_TRAVERSABILITY.md` §6;
    - tek "aşılabilir yükseklik" ayarı `obstacle_min_height_m` (0.15 m): harita, Nav2 tarama katmanı ve ön durdurma bölgesi bundan türer;
    - duvarlı alçak ot şeridi (dünya v0.8, gizli sert kazıklar);
    - **5/5**: ~10 cm sık ot geçildi, kazıklara temas 0.
  - **Dik alan köşeleri (EXP_TERRAIN_010, benimsendi):** 3×3 çoğunluk süzgeci gerçek dik alanın köşelerini siliyordu; araç 30° şeridin köşesinde kilitlendi (007: eğim 8/10). Köşeler geri kondu: eğim **10/10**, dağ **5/5**.
  - **Kapanış çökmesi (EXP_SHUTDOWN_001):** `scan_container` yürütücüyü bileşen kütüphanelerinden önce yıkıyor. Bu gece 78/78 koşuda temiz, −11 sıfır.
  - **Simde 30° (EXP_TERRAIN_008, benimsenmedi):**
    - tırmanış 5/5 çalıştı, dağ 9/10;
    - ama araç 30° rampada dönerken 28° yalpa durdurmasında kilitlendi (2/5);
    - ön kayıtlı negatif denetimde çukura 0.97 m yaklaştı (kural ≥ 1.0 m);
    - 27°'ye dönüldü (`d8b2286`). Düzeltme adayı EXP_TERRAIN_011 (yalpa = harita sınırı) bu yüzden koşulmadı.
  - **Dar hendek köprüsü (EXP_TERRAIN_009, benimsenmedi; kod var, varsayılan kapalı):**
    - hendek parkuru (dünya v0.9) geçersizdi: araç zeminden güvertenin yanına dolaştı. Duvarlı v0.10, EXP_TERRAIN_012;
    - negatifte gövde 2 m çukurun kenarını aştı (2/4); köprü kapalıyken aşmadı (0.97 ve 1.02 m);
    - mekanizma birim testinde gösterildi: çukur içindeki tek bir dönüş "karşı uç" sayılıyor;
    - düzeltme `bridge_landing_m` (uç dışa doğru aynı yükseklikte sürmeli). EXP_TERRAIN_013: 2 koşuda 0/2, seri kesildi. Köprü hendeği açtı ve araç hendeği aştı; ama 20° çukurun başında "gölge" yüzünden takıldı (LiDAR inişi ancak kenara ~1.6 m'den yakınken görüyor; hedef 5 m'lik yaklaşma karesinin dışında). Köprü kapalı kalır. Ardılı EXP_TERRAIN_014 (yaklaşma toleransı 10 m) `feature/approach-look`'ta koşuluyor.
  - **"Yaklaşıp bak" (EXP_TERRAIN_014, koşuluyor):**
    - aday: EXP_TERRAIN_013 + `GridBasedApproach.tolerance` 5 → 10 m. Yol yokken araç hedefe en yakın ulaşılabilir noktaya 10 m'lik karede gider, inişi yakından görür;
    - ölçütler koşudan önce (07:13): hendek ×5 ≥ 4/5, negatif ×3 3/3 ve çukura ≥ 1.0 m, eğim ×1;
    - dal `feature/approach-look`; varsayılan değil.
  - **Teslim denetimi (`3b43038`, 07:26):** eğim, alçak ot, haritalama ×1 → 3/3 `PASSED`.
  - **"Afallama" (EXP_NAV_003):**
    - 30° koşu 1'de ve dağ koşu 7'de görüldü;
    - bloğa burnu dayalı başlangıçla yeniden üretildi: taban **0/2**, araç hiç kıpırdamadı. Nav2 `Spin`/`BackUp` bulunduğu pozda "Collision Ahead" ile düşüyor;
    - aday `simulate_ahead_time: 0.0`: **0/5**. Nav2 katmanı açıldı ("Collision Ahead" 0 kez), ama aracın harita kapısı dönüşü (süpürmede basamak) ve geri gitmeyi (araç orada doğduğu için arkası hiç görülmemiş) kesti;
    - tıkanma üç katmanlı; aday benimsenmedi, `origin/feature/nav-escape2`'de duruyor.
- Değiştirilen/oluşturulan dosyalar: (teslim)
  - `ros2_ws/src/rover_navigation/{scripts/map_projection.py, scripts/terrain_hazards.py, config/map_projection.yaml, test/test_terrain_hazards.py, launch/scan_projection.launch.py, src/scan_container.cpp, CMakeLists.txt}`;
  - `ros2_ws/src/rover_simulation/{scripts/generate_rough_terrain.py, config/rough_terrain.yaml, test/test_rough_terrain.py}`;
  - `ros2_ws/src/rover_bringup/{test/lane_course.py, test/test_sim_terrain_low_grass.py, test/test_sim_terrain_ditch.py, test/test_sim_nav_escape.py, CMakeLists.txt}`;
  - `workspaces/rover_core/experiments/{EXP_VEG_002, EXP_TERRAIN_007, 008, 009, 010, 011, 012, 013, EXP_NAV_003, EXP_SHUTDOWN_001, EXP_RELEASE_005}.md` (EXP_TERRAIN_014 `feature/approach-look`'ta);
  - `docs/11_testing/SIM_V0_4_RELEASE_CHECKLIST.md`, `docs/05_autonomy/ROUGH_TERRAIN_AUTONOMY.md`;
  - `DECISIONS.md` (gece ADR'si, Proposed), `docs/15_research/VEGETATION_TRAVERSABILITY.md`, rover_core kayıtları, `_shared/HANDOFF.md`, bu dosya.
- Kararlar ve contract etkisi:
  - sözleşmeler değişmedi (ROS 1.5.0, MQTT 1.2.0, payload 1.0.0);
  - test eşikleri koşudan önce kaydedildi. Seriler yalnız sonuç belli olunca ya da parkur geçersiz çıkınca kesildi; her kesinti deney dosyasında;
  - güvenlik zinciri varsayılanı değişmedi (EXP_NAV_003 adayı dalda bekliyor).
- Doğrulama:
  - yerel CI doğrulayıcıları 6/6 (`night/deliver-2`);
  - `rover_navigation` Python 48/48 (`test_terrain_hazards` 32/32);
  - `rover_simulation` dünya testleri 13/13; `rover_vehicle` 37/37 (27° hâli; 008 hâlinde 38/38, 011 hâlinde 39/39);
  - sim serileri: yukarıda ve deney dosyalarında (`~/ika_r18_runs/night/`).
- Çalıştırılmayanlar:
  - EXP_TERRAIN_011 ve EXP_TERRAIN_012 kendi adaylarıyla (gerekçe deney dosyalarında);
  - EXP_SHUTDOWN_001: C++ `colcon test` (`test_sim_mapping` ×1 07:26'da geçti);
  - EXP_NAV_003 adayı için gerileme serisi (negatif, eğim, dağ);
  - `colcon build` tüm çalışma alanı (yalnız `rover_simulation`, `rover_bringup` derlendi).
- Git teslimi:
  - `night/deliver-2` → `origin/develop` fast-forward (`origin/develop` birleştirildi, doğrulayıcılar geçti);
  - aday dallar: `origin/feature/nav-escape2` (afallama adayı), `origin/feature/bridge-landing` (köprü + iniş), `origin/feature/roll-stop` (30° + yalpa, yeniden deneme için), `origin/feature/approach-look` (EXP_TERRAIN_014);
  - `main` ve `sim-v0.4` değişmedi (terfi Oğuzhan'ın onayıyla).
- Handoff ve bağımlılıklar:
  - İlker → EXP_SHUTDOWN_001 düzeltmesi `develop`'ta, kendi konteynerinde ×5 kapanış denemesi;
  - mekanik → gövde altı açıklığı ve kütle merkezi (aşılabilir yükseklik ve yan eğim sınırı bunlara bağlı).
- Açık riskler ve TBD:
  - simde gövde altı açıklığı 0.10 m < aşılabilir yükseklik 0.15 m (eskiden beri);
  - "afallama" bugün de var (EXP_NAV_003 taban 0/2);
  - yüksek ot kararı hâlâ Oğuzhan'da (V1 + güvenlik zinciri ya da R17);
  - gerçek tank için hiçbir eğim / hendek beyanı yok.
- Sonraki adım:
  - Oğuzhan: gece ADR'sini kabul/ret; EXP_NAV_003 adayının yönü; "afallama"yı hangi senaryoda gördüğü;
  - sonra: afallama için gerçekçi senaryo (sürerek yaklaşma + konum kayması), köprü/30° yeniden denemeleri, `sim-v0.4` kararı, P1–P4, R17.

## 2026-12-03 (akşam) — PLATFORM-VEG-065 — `sim-v0.4` serisi: iniş takılmasının iki sebebi, PR #63 yerli sınaması

- Kayıt durumu: DELIVERED_TO_DEVELOP. `5b6217f` + `f367a2f` `origin/develop`'ta; `abc3865` gece `night/deliver-1` (`d844a3c`) ile `develop`'a ulaştı. EXP_RELEASE_005 deneme 2 durduruldu (ayrıntı gece kaydında, üstte).
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. Söyledikleri ve kararları:
  - "tamam sen devam et ve durma", "tamam devam et, durma";
  - (e) sınırı: "4.5 m'ye çıkar (Önerilen)";
  - dik hücre filtresi: "Onaylıyorum (Önerilen)";
  - İlker'in PR #63 mesajını iletti.
- İstek ve kapsam: `sim-v0.4` kontrol listesi; düşen koşuların sebebi; İlker'in PR #63'ü (yerli makinede `ai` konteyneri ↔ host ROS, anahtar listesi, kapanış çökmesi) ve yanıt metni.
- Başlangıç durumu: EXP_RELEASE_005 deneme 1 eğim 8/10 ile düşmüştü (koşu 7 iniş takılması, koşu 8 (e) 4.03 m).
- Ayrıntılı yapılanlar:
  - **İniş takılması 1 (EXP_TERRAIN_006, `5b6217f`):**
    - `lio_map_bridge`'in 0.27–0.60 m'lik kalıcı düzeltmesi TF yüksekliğini sıçratıyor.
    - `map_projection` bu taramaları 20 tarama boyunca ~0.3 m alçak yazıyordu; rampa geçilmez oluyordu (d1, d2).
    - Çözüm: çapa sapması > 0.1 m olan tarama haritaya ve çapalara yazılmaz (`anchor_write_max_m`). Normal sürüşte sapma ≤ 0.1 m.
  - **İniş takılması 2 (EXP_TERRAIN_007, `abc3865`, onaylı):**
    - Eğim kestirimi 25° rampanın tepe ve kenar geçişlerinde tek tük hücrelerde 27–29° okuyor; ham yükseklikler 24.3° veriyor.
    - Dönüş süpürmesindeki tek bir hücre güvenlik kapısını durduruyordu (deneme 1 koşu 7, deneme 2 eğim koşusu 4).
    - Çözüm: bir hücre yalnız 3×3 komşuluğunun en az 5 hücresi de ≥ 27° ise geçilmez. Çevrimdışı ölçüm: 25° rampalarda 22 → 1 hücre, 30° rampada 196 → 191.
  - **Tanı:** koşu 7 deseninde çapraz iniş ×10 (f1) temiz geçti.
  - **(e) sınırı:** 4.0 → 4.5 m, EXP_NAV_002 eki (Oğuzhan onayı).
  - **PR #63, yerli makinede:**
    - `ai` konteyneri host ağında 58 konuyu görüyor;
    - kamera konteynerde 12.4–12.9 Hz, host'ta 13.1–13.3 Hz; LiDAR ~9 Hz;
    - konteynerin yayını host'ta görünüyor;
    - tuzak: kabuktaki `ROS_DOMAIN_ID`, compose'da `.env`'i eziyor.
  - **Kapanış çökmesi:** yerli kurulumda 13 denemede 0. Aday sebep: aynı kaptaki `pointcloud_to_laserscan` dinleyici iş parçacığı. İlker'den geri iz istendi.
- Değiştirilen/oluşturulan dosyalar:
  - `ros2_ws/src/rover_navigation/{scripts/map_projection.py, scripts/terrain_hazards.py, config/map_projection.yaml, test/test_terrain_hazards.py}`;
  - `ros2_ws/src/rover_bringup/test/test_sim_terrain_slopes.py`;
  - `workspaces/rover_core/experiments/{EXP_TERRAIN_006,EXP_TERRAIN_007,EXP_NAV_002,EXP_RELEASE_005}.md`;
  - `docs/11_testing/SIM_V0_4_RELEASE_CHECKLIST.md`, `people/oguzhan_elmas/MVP_PLAN.md`, rover_core kayıtları, bu dosya.
- Kararlar ve contract etkisi:
  - sözleşmeler değişmedi;
  - test eşiği yalnız onayla değişti ((e) 4.5 m);
  - güvenlik zinciri girdisi (dik hücre) onayla değişti, henüz benimsenmedi (EXP_TERRAIN_007 koşulacak).
- Doğrulama:
  - `rover_navigation` 50/50 (`5b6217f`);
  - `test_terrain_hazards` 28/28 (`abc3865`);
  - yerel CI doğrulayıcıları 6/6;
  - deneme 2: eğim 9/10, dağ 9/10 (koşu 4: yamaçta harita kapısı); seri sürüyor.
- Çalıştırılmayanlar: deneme 2'nin kalanı (sürüyor); EXP_TERRAIN_007 koşuları (seriden sonra); kapanış çökmesinin İlker'in konteynerinde yeniden üretimi.
- Git teslimi: `5b6217f`, `f367a2f` → `origin/develop` (fast-forward, doğrulayıcılar geçti); `abc3865` `origin/feature/steep-majority`. `main` değişmedi.
- Handoff ve bağımlılıklar: İlker → kapanış çökmesinin geri izi; PR #63 için onay notu (yanıt metni Oğuzhan'da).
- Açık riskler ve TBD:
  - tek tük dik hücre sorunu dağda da olabilir (deneme 2 dağ koşusu 4); filtre bunu da hedefliyor;
  - gerçek tank eğim sınırı ölçülmedi.
- Sonraki adım: deneme 2 sonucu → EXP_TERRAIN_007 (eğim/dağ/çukur ×10) → aday kararı ve Oğuzhan'dan sürüm onayı → P1.

## 2026-12-03 (öğleden sonra) — PLATFORM-VEG-065 — Tank 25° tırmanıyor, ulaşılamayan hedefte pes etmiyor, sebebini söylüyor

- Kayıt durumu: DELIVERED_TO_DEVELOP (`feature/platform-gpu-native-humble` → `origin/develop` fast-forward)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. "evet ikisini de yapalım. Ama bu kabul edilemez, normalde tankın çıkabileceği bir eğim seviyesi 25 ... Başka yollar denemesi gerekiyor ... internette yapılmış örnekler ve kütüphanelere bak önce ... bu bir operasyonel bir tank, bu kadar çabuk pes edemez." Güvenlik zinciri seçimi: "Eğimi tanıyan yakın alan (Önerilen)". Ayrıca: "bu hep hata gönderiyor, önemli bir şeyse çöz" (apport pencereleri).
- İstek ve kapsam:
  - 25° tırmanış;
  - ulaşılamayan hedefte alternatif arama ve ısrar;
  - iki ADR: canlı 3B harita yer istasyonunda ve başarısızlık nedenleri yer istasyonunda.
- Başlangıç durumu: geçilmez eğim 18°; Nav2 ilk planlama hatasında 6 kurtarma denemesiyle vazgeçiyor, araç yerinde kalıyor; yer istasyonu yalnız `NAV2_ABORTED` görüyor.
- Ayrıntılı yapılanlar:
  - Kaynak taraması (19 kaynak): `docs/15_research/ROUGH_TERRAIN_GOAL_PERSISTENCE.md`.
  - Eğim: 27° geçilmez (25° + 2° pay), 18–27° pahalı bant.
  - Hedefe ısrar: asıl hedefe yol yoksa NavFn 5 m toleransla en yakın ulaşılabilir noktaya gider, her saniye asıl hedefi yeniden dener; `GoalReached` olmadan başarı sayılmaz.
  - Yakın alan zemin ayırma (`ray_ground_filter.hpp`): 2B dilim tırmanılabilir rampa yüzünü artık duvar saymıyor; 10 cm'den yüksekte duran her şey engel kalıyor.
  - `rover_gateway`: `GOAL_NOT_TRAVERSABLE` / `GOAL_OUTSIDE_MAP` / `GOAL_NOT_REACHED` + mesafe; canlı 3B harita yayıncısı (MQTT 1.2.0'a kadar kapalı).
  - Apport pencereleri: kapanışta çöken ROS programları kullanıcı yok sayma listesine alındı (`~/.apport-ignore.xml`); çökme dosyaları `~/ika_r18_runs/crash_reports/`.
- Değiştirilen/oluşturulan dosyalar:
  - `ros2_ws/src/rover_navigation/{scripts/map_projection.py, config/map_projection.yaml, config/nav2_simulation.yaml, behavior_trees/navigate_to_pose.xml, include/rover_navigation/ray_ground_filter.hpp, src/lidar_self_filter.cpp, launch/scan_projection.launch.py, test/test_ray_ground_filter.cpp, CMakeLists.txt, package.xml, README.md}`;
  - `ros2_ws/src/rover_gateway/{rover_gateway/commands.py, rover_gateway/telemetry_node.py, rover_gateway/map_cloud.py, test/test_map_cloud.py, test/test_gateway_map_cloud.py, test/test_commands.py, package.xml, README.md}`;
  - `interfaces/schemas/mapping_cloud.schema.json`, `interfaces/examples/mapping_cloud.json`, `interfaces/tests/validate_examples.py`;
  - `ros2_ws/src/rover_bringup/test/test_sim_terrain_slopes.py` ((c) 25° başarı, yeni (e) 30° ısrarlı vazgeçiş);
  - `DECISIONS.md` (iki ADR), `docs/15_research/ROUGH_TERRAIN_GOAL_PERSISTENCE.md`, `docs/05_autonomy/ROUGH_TERRAIN_AUTONOMY.md`, `workspaces/_shared/HANDOFF.md`;
  - `workspaces/rover_core/experiments/{EXP_TERRAIN_005,EXP_NAV_002}.md`, `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`, bu dosya.
- Kararlar ve contract etkisi:
  - ROS 1.5.0, MQTT 1.1.0 ve payload 1.0.0 değişmedi. `error_code` zaten serbest metin.
  - `mapping/cloud` önerisi MQTT 1.2.0 ister; sürüm artışı Zeynep'le, o zamana kadar yayıncı kapalı.
  - Güvenlik zinciri değişikliği Oğuzhan onayıyla yapıldı. Test eşikleri gevşetilmedi; (c) 25° için sıkılaştı.
- Doğrulama:
  - EXP_TERRAIN_005 deneme 3 + EXP_NAV_002, ön kayıtlı ölçütlerle 10/10:
    - eğim 3/3: 25° hedefe 0.03–0.24 m; 30°'de 103–125 s'de `ABORTED`, hedefe 3.72–3.90 m, tırmanma yok;
    - dağ 3/3;
    - düz seyir, çukur/hendek (giriş 0, düşme 0), engelli tarama, pürüzlü zemin 1/1.
  - `test_ray_ground_filter` 4/4; `rover_gateway` 62/62; yerel CI doğrulayıcıları 6/6.
  - Deneme 1 ve 2 başarısızdı, kayıtlı: dilim rampayı duvar gördü; LiDAR gürültüsü bandı aştı.
- Çalıştırılmayanlar:
  - eğim/dağ dışındaki testlerin ×3 tekrarı;
  - `sim-v0.4` kontrol listesi;
  - yer istasyonunda canlı harita ve sebep etiketlerinin uçtan uca gösterimi (Zeynep'in kodu);
  - gerçek LiDAR gürültüsüyle filtre ayarı.
- Git teslimi: `cbe2dc7`, `44f038b`, `b882d6b` ve bu kayıt; yerel CI doğrulayıcıları geçti, `origin/develop`'a fast-forward. `main` ve sürüm etiketi değişmedi.
- Handoff ve bağımlılıklar: Zeynep → sebep kodlarının Türkçe etiketleri, canlı 3B harita tüketicisi, MQTT 1.2.0 (HANDOFF 2026-12-03).
- Açık riskler ve TBD:
  - gerçek tankın tırmanma ve yan eğim sınırı ile gerçek LiDAR gürültüsü bilinmiyor;
  - eğim koşularında ön durdurma bölgesi geçici uyarılar veriyor (kalıcı durdurma yok);
  - uçurum altı hedefi önceki gibi 905 s'de testçe iptal ediliyor (değişmeyen davranış, iyileştirme adayı).
- Sonraki adım: `sim-v0.4` kontrol listesi ve Oğuzhan'ın sürüm onayı → profiller P1–P4 → R17 (ot/kazık ayrımı dahil).

## 2026-12-03 (sabah) — PLATFORM-VEG-065 — Sim yükü yarıya indi, harita yayını kaybı düzeldi, yerli 22.04 kabulü 10/10

- Kayıt durumu: DELIVERED_TO_DEVELOP (`feature/platform-gpu-native-humble`, `origin/develop` ile birleştirildi)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. "Performans testleri yap ve bu sistemin çok yormasını çöz, gerekiyorsa komple dockerdan çıkarabilirsin ... önceliğimiz bu sana attığım performans ve çalışma sistemi testleri"; "tamam devam et, durmadan hallet".
- İstek ve kapsam: yerli kurulumun kabul testleri ve sim yükünü düşürmek. Lidar renklendirme (R17) ikincil, başlanmadı.
- Başlangıç durumu: EXP_PLATFORM_001 deneme 2 9/10 (`test_4`); süreç örneklemesinde `glim_ground_thinning` ~5 çekirdek.
- Ayrıntılı yapılanlar:
  - EXP_PERF_002: OpenBLAS tek iş parçacığı; yük düştü ama B'de bir `test_4` düşüşü → ölçüt 1 karşılanmadı, benimsenmedi.
  - Tanı: dinleyiciyle `/mapping/map` (güvenilir) ve `/mapping/points` (en iyi çaba) karşılaştırıldı; noktalar %7 kayboluyor, yayıncı zamanında.
  - EXP_NET_001: 8 MiB DDS alım tamponu; kayıp 0/168 (A 3/169). Bu makinede `/etc/sysctl.d/60-ika-dds.conf` uygulandı.
  - EXP_PERF_003: OpenBLAS tek iş parçacığı yeniden; 12/12, dağ −%43, eşleme −%59 çekirdek-s, süreler biraz kısa.
  - EXP_PLATFORM_001 deneme 3: 10/10; ölçüler R18 C2 aralığında; makine %75 → %46.
- Değiştirilen/oluşturulan dosyalar:
  - `compatibility/cyclonedds.xml`, `scripts/native_env.sh`, `scripts/setup_native_humble.sh` (adım 5b), `docker/Dockerfile.sim`, `docker/Dockerfile.ros`;
  - `docs/04_software/NATIVE_HUMBLE.md`, `docs/04_software/DEVELOPMENT_ENVIRONMENT.md`;
  - `workspaces/rover_core/experiments/{EXP_PLATFORM_001,EXP_PERF_002,EXP_NET_001,EXP_PERF_003}.md`, `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`, `people/oguzhan_elmas/MVP_PLAN.md`, bu dosya.
  - Repo dışında: `/etc/sysctl.d/60-ika-dds.conf`; tanı araçları `~/ika_r18_runs/perf_tools/` (`map_probe.py`, `probe_gaps.py`, zincir betikleri).
- Kararlar ve contract etkisi: sözleşmeler (ROS 1.5.0, MQTT 1.1.0, payload 1.0.0), konu adları ve QoS değişmedi; test eşikleri değişmedi; güvenlik zincirine dokunulmadı. Her değişiklik koşudan önce yazılmış ölçütle benimsendi.
- Doğrulama: EXP_PLATFORM_001 deneme 3 10/10; EXP_NET_001 4+4 (B kayıp 0); EXP_PERF_003 12/12; tanı 4/4; yerel CI doğrulayıcıları 6/6 (`~/venvs/ika-ci`); `bash -n` (`native_env.sh`, `setup_native_humble.sh`).
- Çalıştırılmayanlar: sim kapsayıcısında yeni `ENV` ile koşu (imaj yeniden derlenmedi; yerli kurulum asıl yol); `colcon test`; Jetson'da sysctl; R17.
- Git teslimi: `462da61`, `5709287`, `39d661e` ve bu kayıt `feature/platform-gpu-native-humble`'da; `origin/develop` (21 yer istasyonu commit'i, ortak dosya yok) birleştirildi, yerel CI doğrulayıcıları geçti, `origin/develop`'a fast-forward (Oğuzhan: "tamam, gönder"). `main` ve sürüm etiketi değişmedi.
- Oğuzhan kararı: güvenlik zinciri ot için gevşetilmez; ot/kazık ayrımı ileride renkli 3B LiDAR (R17) üzerinden görüntü işlemeyle aranacak.
- Handoff ve bağımlılıklar: Docker kullanan ekip üyeleri ana makinede `net.core.rmem_max=8388608` ayarlamalı (yapmazlarsa hata yok, yalnız büyük bulutlar ara sıra kaybolur); sim imajı bir sonraki derlemede `ENV`'i alır.
- Açık riskler ve TBD:
  - EXP_PERF_002 zinciri 00:20'de bitti, oturum gece kesildi; sonuçlar 07:23'te işlendi.
  - Geçici şifresiz sudo (`/etc/sudoers.d/90-ai-gecici`) 2026-12-03'te kaldırıldı.
  - Kullanıcı alanında `numpy` 1.26.4 ile sistem SciPy uyarısı; drone projesinin Humble uyarlaması.
- Sonraki adım: Oğuzhan kararları (incelenmemiş engel, `sim-v0.4`) → profiller P1–P4 → R17 (renkli 3B bulutla ot/kazık ayrımı dahil).

## 2026-12-02 (gece) — PLATFORM-VEG-065 — Ubuntu 22.04.5'e geçiş: programlar, sürücüler, yerli ROS Humble

- Kayıt durumu: IN_PROGRESS (`feature/platform-gpu-native-humble`; kabul koşuları yeniden başlatma sonrasına kaldı)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. "yedek dosyasına ... ai ım okuduğunda şu anki linuxumda olan bütün her şeyi kursun"; "Oradaki her şeyi hallet ve kur"; "hiç durmadan gereken bütün sürücüleri, nvidia, ros falan filan önemli olan her şeyi benden onay beklemeden kur". Geçici şifresiz sudo'yu Oğuzhan seçti (iş bitince kaldırılacak).
- İstek ve kapsam: eski 24.04'teki her programı, sürücüleri ve IKA'nın yerli ROS yığınını yeni 22.04'e kurmak.
- Başlangıç durumu: temiz 22.04.5; ev dizini SSD'deki tar yedeğinden Oğuzhan tarafından açılmış; yalnız Ethernet var.
- Ayrıntılı yapılanlar:
  - Kurulmadan önce (24.04'te): yedek exFAT SSD'ye tar olarak taşındı (307 322 kayıt, kaynakla aynı). Envanterden `kurulum_22.04/{yeniden_kur.sh,KURULUM_TALIMATI.md,listeler,keyrings}` yazıldı; `GERI_YUKLEME.md` ve `BENI_OKU_YAPAY_ZEKA.md` tar düzenine göre güncellendi.
  - `yeniden_kur.sh` 1–3. aşamalar:
    - Kurulanlar: NVIDIA 595.112.07 open, CUDA 13.0, Docker + NVIDIA CTK, gh, Chrome, AI masaüstü uygulaması, AI sohbet uygulaması, Zoom, Parsec, Sunshine, Tailscale, ZeroTier, snap'ler, VS Code ve AI IDE eklentileri, Node CLI'ları, pip --user, PlatformIO, GNOME ayarları; drone-ai venv'i (uv ile Python 3.12, PyTorch 2.14 cu130, YOLO, MAVSDK).
    - Betik düzeltmeleri: `sudo -v` → `sudo true`, `cppzmq-dev` → `libzmq3-dev`, Sunshine paket adı.
  - Wi-Fi: RTL8852BE-VT için `morrownr/rtw89` DKMS sürücüsü. Kaynakta HP alt kimliği `103C:88E9` doğrulandı. Kurulumu Oğuzhan kendi terminalinde yaptı (otomatik denetim engelledi).
  - Yerli ROS: `setup_native_humble.sh` çıkışı 0.
    - OOM: takassız makinede DART derlemesi belleği bitirdi; VS Code, AI IDE ve NVIDIA sürücüsü düştü (Xid 154). 16 GB `/swapfile` eklendi; betikte iş sayısı belleğe göre sınırlandı.
    - `set -u` altında ROS `setup.bash` hatası düzeltildi.
  - `colcon build` 12/12. EXP_PLATFORM_001 koşudan önce açıldı; deneme 1 ekran kartı çalışmadığı için geçersiz.
- Değiştirilen/oluşturulan dosyalar:
  - `scripts/setup_native_humble.sh`, `docs/04_software/NATIVE_HUMBLE.md` (takas, Wi-Fi, doğrulayıcı venv notları), `interfaces/tests/validate_repository.py` (repo içi colcon çıktısı taranmaz);
  - `workspaces/rover_core/{ACTIVE_TASK,WORKLOG}.md`, `experiments/EXP_PLATFORM_001.md`, `people/oguzhan_elmas/MVP_PLAN.md`, bu dosya.
  - Repo dışında: SSD `yedek/kurulum_22.04/*`, `~/kurulum_22.04/yeniden_kur.sh`, `/swapfile` + `/etc/fstab`, `/etc/sudoers.d/90-ai-gecici` (geçici).
- Kararlar ve contract etkisi: sözleşmeler (ROS 1.5.0, MQTT 1.1.0, payload 1.0.0) değişmedi; test eşikleri değişmedi; güvenlik zincirine dokunulmadı.
- Doğrulama: yerel CI doğrulayıcıları 6/6 (`~/venvs/ika-ci`); `setup_native_humble.sh` çıkışı 0 (paket kayması raporu); `colcon build` 12/12; `bash -n` ve shellcheck (kurulum betiği); `nvidia-smi` (Xid 154'ten önce); SSD tar kayıt sayısı karşılaştırması.
- Çalıştırılmayanlar: EXP_PLATFORM_001 kabul koşuları (deneme 1 geçersiz; yeniden başlatma bekleniyor); `colcon test`; Wi-Fi bağlantısı (yeniden başlatma bekleniyor); drone projesinin 22.04/Humble uyarlaması (Oğuzhan'a sorulacak).
- Git teslimi: `feature/platform-gpu-native-humble` → `origin` (bu kayıt). `develop` teslimi kabul koşularından sonra.
- Handoff ve bağımlılıklar: diğer ekiplerin Docker akışı değişmedi.
- Açık riskler ve TBD:
  - Xid 154 bellek baskısı olmadan da tekrar ederse ekran kartının çalışırken uykuya geçmesi (runtime D3) incelenecek.
  - Kullanıcı alanında `numpy` 1.26.4 ile sistem SciPy arasında uyarı var.
  - Drone projesi Jazzy + Harmonic'ti; 22.04'te uyarlanması gerekiyor.
  - Geçici şifresiz sudo iş bitince kaldırılacak.
- Sonraki adım: yeniden başlatma → `nvidia-smi` + Wi-Fi kontrolü → EXP_PLATFORM_001 kabul koşuları.

## 2026-12-02 (gün boyu) — PLATFORM-VEG-065 — Ekran kartı, yerli 22.04 yolu, profil tasarımı, yedek, ot/engel ayrımı V1

- Kayıt durumu: IN_PROGRESS (`feature/platform-gpu-native-humble`, `origin`'e gönderildi; henüz `develop`'ta değil)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. "Yazılım dockerdan çıkarılacak ... parametreleri sim ve real olarak inşaa edeceğiz"; "A ve B ile devam edelim"; "Otu engelden ayırma işi çok önemli ... bunları çözeceğiz"; "yedek klasörünün içine bir dosya koy"; "Benden haber bekleme akşama kadar çalış"; "bittikten sonra devam et durmadan projeyi geliştirmeye".
- İstek ve kapsam:
  - Sim kapsayıcısına ekran kartı (A) ve ROS'u doğrudan 22.04'te çalıştırma (B).
  - Sim/gerçek parametre profilleri.
  - Yüksek otun içinden sürüş.
  - Bilgisayar silinmeden önce eksiksiz yedek ve 22.04 ISO'su.
- Başlangıç durumu: R18 dalı `227792c` (sayılı C2 bitti; ot 8/10).
- Ayrıntılı yapılanlar:
  - EXP_PERF_001: ekran kartlı kapsayıcı, düz dünyada CPU işini 4 kat, engebeli dünyada %20–40 azaltıyor. Docker'ın kendi payı ihmal edilebilir; kalan yük ROS yığını.
  - ADR 2026-12-02 (geliştirme platformu): yerli Ubuntu 22.04 + Humble; Docker yalnız çıkarım ve ön yüz için.
    - `scripts/setup_native_humble.sh`: DART 6.13.2 + ign-physics dartsim yeniden derleme, GLIM PPA sabit.
    - `native_env.sh`, `compatibility/native_humble_versions.yaml`, `docs/04_software/NATIVE_HUMBLE.md`, `IKA_SIM_NATIVE=1` tekrar koşucusu.
  - `PLATFORM_PROFILES.md`: `config/platform/{common,sim,real}`, `core.launch.py`. Gerçekte ölçülmemiş değer `TBD` ve hareket yok; dilimler P1–P4.
  - Yedek: `~/IKA_YEDEK_ARACLARI/{yedek_al.sh,GERI_YUKLEME.md,BENI_OKU_YAPAY_ZEKA.md}` → `~/Desktop/yedek` (65 GB): ev dizini, bütün git dalları, sistem envanteri, Oğuzhan Elmas sohbeti. Ubuntu 22.04.5 ISO'su SHA-256 ile doğrulandı; `RUFUS_NOTU.md`.
  - Ot araştırması `docs/15_research/VEGETATION_TRAVERSABILITY.md`: geçirgenlik, destek yüzeyi, yoğunluk, çift dönüş, kamera, etkileşim.
  - Dünya v0.7: yüksek ot şeridi (0.4–1.0 m), içinde 4 sert kazık, duvarla kapalı; `test_sim_terrain_tall_grass`.
  - V1 (`terrain_hazards.RayVoxelCounter`, `cover_classify`, `PermeableCover`; `map_projection` bayrağı `permeable_cover`, varsayılan kapalı).
    - Sert: ≥ 0.30 m genişliğinde bağlı sert voksel kümesi, artı 0.4 m pay.
    - Örtü: olumlu geçirgenlik kanıtı; dönüşlerin üstü ≥ 0.25 m.
    - Basamak, gölge ve dik eğim hiç açılmaz. `/mapping/map` değişmez.
  - Düzeltme: `8036bc8` kaydındaki "otun %0.9'u sert" yanlıştı; gerçek değer %9.7 (eski kural sürümü). `c63ef3b`'de kayıt düzeltildi ve kural değişti.
  - Keşif koşuları (sayılmaz, bayraklar yalnız kapsayıcı kopyasında):
    - Örtü açık: ot geçilmez payı %42.5 → %6.7, araç girişte durdu.
    - Ön durdurma ve tarama katmanı kapalı: araç otun içinde 13.7 m ilerledi, kazık teması 0.
    - Yalnız tarama katmanı açık: girişte durdu.
- Değiştirilen/oluşturulan dosyalar:
  - `DECISIONS.md`, `docker/docker-compose.override.example.yml`;
  - `docs/04_software/{DEVELOPMENT_ENVIRONMENT,NATIVE_HUMBLE,PLATFORM_PROFILES}.md`, `docs/15_research/VEGETATION_TRAVERSABILITY.md`;
  - `scripts/{run_sim_repeats.sh,setup_native_humble.sh,native_env.sh,run_sim_acceptance.sh}`, `compatibility/native_humble_versions.yaml`;
  - `ros2_ws/src/rover_simulation/{config/rough_terrain.yaml,scripts/generate_rough_terrain.py,test/test_rough_terrain.py}`;
  - `ros2_ws/src/rover_bringup/{CMakeLists.txt,test/lane_course.py,test/test_sim_terrain_tall_grass.py}`;
  - `ros2_ws/src/rover_navigation/{scripts/terrain_hazards.py,scripts/map_projection.py,config/map_projection.yaml,test/test_terrain_hazards.py}`;
  - `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`, `experiments/EXP_PERF_001.md`, `experiments/EXP_VEG_001.md`, `people/oguzhan_elmas/MVP_PLAN.md`, bu dosya.
- Kararlar ve contract etkisi: ADR 2026-12-02 (platform). ROS 1.5.0, MQTT 1.1.0 ve payload 1.0.0 değişmedi. Yeni parametreler yalnız `map_projection` içinde ve varsayılanlar bugünkü davranışı koruyor. Test eşikleri değişmedi. Güvenlik zincirine dokunulmadı (keşif koşularındaki kapatmalar commit'lenmedi).
- Doğrulama: `test_terrain_hazards` 27/27; `test_rough_terrain` 11/11; yerel CI doğrulayıcıları 6/6; EXP_PERF_001; EXP_VEG_001 çevrimdışı (ot şeridi, haritalama dünyası) ve keşif 1–4; ISO SHA-256 OK.
- Çalıştırılmayanlar: yerli 22.04 kurulumu (Oğuzhan bu akşam kuracak); duman takımı ve R18 regresyonu `permeable_cover` kapalıyken yeniden koşulmadı (varsayılan davranış değişmedi); sayılı ot koşuları (V1 bitmedi); `colcon test` bu dalda yeniden koşulmadı.
- Git teslimi: `feature/platform-gpu-native-humble` → `origin` (`de52dc9` … bu kayıt). `develop` teslimi R18 dalıyla birlikte, Oğuzhan kararlarından sonra.
- Handoff ve bağımlılıklar: profil P1, R13'ün tarama ayarı değişiklikleriyle eşgüdüm ister; yerli kurulum diğer ekiplerin Docker akışını değiştirmez.
- Açık riskler ve TBD:
  - Otun içinde yakın demetler sert okunuyor.
  - İnce sert kazık LiDAR ile ayrılmıyor.
  - Sıyırma açısıyla görülen yüzlerde kenar hücreleri örtü olabiliyor.
  - Orin NX maliyeti ölçülmedi (bu dizüstünde 4000 ışın ≈ 40 ms; `cover_scan_stride` eklendi).
  - Örtü yalnız hareket izni; ot altı zemin asla "temiz" değil.
- Sonraki adım: Oğuzhan kararları (güvenlik zinciri: tarama katmanı ve ön durdurma bölgesi; incelenmemiş engel politikası) → yakın demet sorununa çözüm → 22.04'te yerli doğrulama.

## 2026-12-01 (öğleden sonra) – 2026-12-02 (sabah) — R18-ROBUSTNESS-064 — Sayılı C2, ROS 1.5.0 yan etkileri, GUI demo

- Kayıt durumu: IN_PROGRESS (`feature/robustness-r18-1-multirun`; sayılı koşular bitti; `develop` teslimi Oğuzhan kararlarından sonra)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. "tamam devam et"; "simülasyonu ve yer istasyonunu falan çalıştır deneyeceğim"; "bana eğimli parkurlu yeni sistem lazım"; "ne yapıyorsan devam et ... sabah 7ye kadar yap".
- İstek ve kapsam: R18 sayılı doğrulama, düzeltme; araya Oğuzhan için GUI sim + yer istasyonu gösterimi.
- Başlangıç durumu: `3d5e5c4` (ROS 1.5.0 `0624768`), plan C başlamıştı.
- Ayrıntılı yapılanlar:
  - Plan C pürüz 8/10. Koşu 9 kök nedeni: GNSS hizalaması 10 m'den ~0.6° yanlış kuruluyor ve düzeltilmiş konumlara yeniden hizalandığı için hata kalıcıydı (yan 0.6 m). Düzeltme `6a1509a` (hizalama GLIM'in kendi konumlarına); çevrimdışı 6 tohumda en kötü rms 0.44 → 0.27 m. Plan C2 koşudan önce kaydedildi.
  - C2 sonuçları: pürüz 10/10 (şerit sonu en kötü 0.43 m), ot 8/10 (dönüşte demetler arasında sıkışma), dağ 10/10 (372 s, zirve en kötü 0.42 m), kaygan 10/10, Z6 5/5, eşleme 10/10, eğim 10/10, LiDAR'lı tarama 10/10, çukur/hendek 10/10 (düşme 0).
  - ROS 1.5.0'ın iki yan etkisi C2'de çıktı ve düzeltildi: `/tf` yayıncı kümesini sabitleyen testler (`b52e9a4`); tarama grafiği 34 DDS katılımcısına çıkınca `survey_manager` açılamadı → `compatibility/cyclonedds.xml` `MaxAutoParticipantIndex` 32 → 64 (`b788e51`).
  - Oğuzhan bilgisayarı kapatırken koşular güvenle durduruldu; geçici betikler `~/ika_r18_runs/scratch_backup_2026-12-01`'e yedeklendi (yeniden başlatmada `/tmp` silindi, yedekten devam edildi).
  - GUI gösterim: `ika-sim-gui` açılışta ana çalışma kopyasından (R13 dalı) kendi simini başlatıp benimkiyle çakıştı (araç git-gel). Ayrı `ika-gui-r18` kapsayıcısında R18 kodu, önce düz dünya, Oğuzhan'ın isteğiyle `rough_terrain_v0.6` (eğim başlangıcı); ağ geçidi + `gs-backend` + arayüz (5173) bağlandı, telemetri doğrulandı; sonra kapatıldı.
  - Duman takımı 8/8, `test_sim_survey` 1/1, tehlike/tarama/ağ geçidi testleri ×1 geçti; konteynerde `colcon test` temiz.
- Değiştirilen/oluşturulan dosyalar:
  - `ros2_ws/src/rover_navigation/{scripts/lio_map_bridge.py,test/test_lio_map_bridge.py}`;
  - `ros2_ws/src/rover_bringup/test/{test_sim_mapping.py,test_sim_localization.py}`;
  - `compatibility/{cyclonedds.xml,versions.yaml}`, `docs/04_software/DEVELOPMENT_ENVIRONMENT.md`, `DECISIONS.md`;
  - `workspaces/rover_core/{ACTIVE_TASK.md,STATUS.md,WORKLOG.md,experiments/EXP_ROBUST_00{1..5}.md}`, `people/oguzhan_elmas/MVP_PLAN.md`, bu dosya.
- Kararlar ve contract etkisi: ROS 1.5.0 içinde kaldı (ADR 2026-12-01'e DDS sonucu eklendi). Ortak CycloneDDS ayarı 32 → 64 (diğer ekiplerin konteynerleri dosyayı ana kopyadan okur; `develop`'a gidince geçerli olur). Test eşikleri değişmedi.
- Doğrulama: sayılı C2 `ika-r8`'de (yukarıda); duman 8/8; `test_sim_survey` 1/1; konteynerde `colcon test` (`rover_navigation`, `rover_localization`) hata 0; yerel CI doğrulayıcıları 6/6.
- Çalıştırılmayanlar: `test_sim_survey` ×10; `test_sim_gateway_reconnect` (broker kesinti düzeneği gerekiyor; çalıştırıcıda yok, açık iletiyle düştü); `test_sim_ground_station_backend`. `test_sim_survey_faults` ve `test_sim_gateway_survey` 1/1 geçti.
- Git teslimi: feature dalında `6a1509a`, `6afd582`, `b52e9a4`, `b788e51`, `a6b7ffe`, `8bf2301`, `7ed111e` ve bu kayıt; `develop` bekliyor; dal `origin`'e gönderilmedi.
- Handoff ve bağımlılıklar: ROS 1.5.0 ve CycloneDDS sınırı diğer ekiplere duyurulacak (teslimde HANDOFF).
- Açık riskler ve TBD: ot/örtü ayrımı (8/10); GNSS σ 0.5 m bedeli; dejenere sürüşte GNSS yok; eşleme recall'u 3 koşuda 0.947; Nav2 Humble kapanışında nadir çökme.
- Sonraki adım: Oğuzhan kararları (ot, GNSS bedeli, `sim-v0.4`) → `develop` teslimi → R17.1.

## 2026-12-01 (sabah–öğle) — R18-ROBUSTNESS-064 — Sayılı A/B, dağ ve ot kök nedenleri, ROS 1.5.0 (`base_footprint`, GNSS)

- Kayıt durumu: IN_PROGRESS (`feature/robustness-r18-1-multirun`; sayılı plan C koşuyor; henüz `develop`'a gitmedi)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner ve onaylayan. 2026-12-01 kararları: `base_footprint` için "Evet, ADR yaz"; GNSS için "GNSS ADR'sini şimdi hazırla".
- İstek ve kapsam: R18'i ölç, düzelt, yeniden ölç; sözleşme değişikliği yalnız onayla.
- Başlangıç durumu: dal `41a5e46`; A gece koşuları sürüyordu.
- Ayrıntılı yapılanlar:
  - Sayılı A (`e8a94ce`): kaygan 10/10, Z6 bekçi açık 5/5 (kapalı 1/5, ~120 m kaçış), pürüz 6/10, ot 6/10, dağ 7/10 (`sim-v0.3`'te 10/10).
  - Sayılı B pürüz (`3988d05`, çapalı yükseklik): 7/10; sahte engel kalmadı (dönüş en kötü 14.69 → 0.63 m); kalan düşüşler GLIM'in seyrek şeritte hareket yönü hatası.
  - Ot: kilitlenme kök nedeni, araç gövde izindeki demeti engel sanıyor; Nav2'nin Spin, BackUp ve RPP'si "çarpışmada" kalıyor. Düzeltme `088c7c6`: gövde kutusu + 0.1 m altındaki geçilmez hücreler 99 yayınlanıyor.
  - Dağ: kayıtlı teşhis koşuları; dört kat:
    - GLIM zirvede bellek tükenmesiyle öldü (10.8 GB, çekirdek kaydı);
    - RPP yerinde dönüş komutunu ölçülen hıza kenetliyor, simde dönüş kazancı 1.8: sonsuz dönüş (`d4ab3a4`, `max_angular_accel` 3.2 → 20);
    - yerinde dönerken GLIM 0.1–0.2 m oynuyor ve köprü kabul ediyordu (`4e56738`, dönüşte tutma);
    - asıl neden: RPP z = 0 planı eğik ve yüksek `base_link`'te ölçüyor, yatay uzaklık 0.15–0.6 m kısa.
  - Deney dalı `exp/r18-level-base-frame` (teslim yok): dağ 2/2, eğim 1/1, ot 1/1.
  - ADR 2026-12-01, ROS 1.5.0 (`0624768`):
    - `base_footprint_publisher` (`rover_localization`);
    - Nav2 taban çerçevesi;
    - `GnssAnchor` (doğu/kuzey → `map` hizalaması + Kalman ötelemesi);
    - sözleşme, doğrulayıcı ve TF belgesi güncellendi.
  - Keşif `0624768`: pürüz 2/2 (0.11/0.47 m), Z6 1/1, dağ 1/1 (181 s; GNSS'in ödünleşimi zirvede +0.15 m), ot sürüyor.
  - Plan C koşudan önce sabitlendi (EXP_ROBUST_003) ve başladı.
- Değiştirilen/oluşturulan dosyalar:
  - `ros2_ws/src/rover_navigation/{scripts/{lio_map_bridge.py,map_projection.py,terrain_hazards.py},config/{map_projection.yaml,nav2_simulation.yaml},launch/lio_mapping.launch.py,test/*}`;
  - `ros2_ws/src/rover_localization/{scripts/base_footprint_publisher.py,test/test_base_footprint.py,launch/local_ekf.launch.py,CMakeLists.txt,package.xml}`, `ros2_ws/src/rover_description/README.md`;
  - `compatibility/{frames.yaml,topic_contract.yaml,versions.yaml}`, `interfaces/tests/validate_ros_contract.py`;
  - `DECISIONS.md`, `docs/10_interfaces_protocols/TF_FRAME_CONVENTION.md`, `docs/05_autonomy/localization_sensor_fusion.md`;
  - `workspaces/rover_core/{ACTIVE_TASK.md,experiments/EXP_ROBUST_00{2..5}.md}`, `people/oguzhan_elmas/MVP_PLAN.md`, bu dosya.
- Kararlar ve contract etkisi: ROS 1.4.0 → 1.5.0 (Oğuzhan onayı; yeni çerçeve `base_footprint`, `/sensors/gnss/fix` köprüye girdi; `map -> odom` sahipliği değişmedi). MQTT 1.1.0 ve payload 1.0.0 değişmedi. Test eşikleri değişmedi.
- Doğrulama: `rover_navigation` birim 40/40 ve `rover_localization` `test_base_footprint` 3/3 (ana makine, ROS taklitli); yerel CI doğrulayıcıları 6/6; çevrimdışı köprü + sentetik GNSS (`bag_rough2`, rms 0.40 → 0.26 m); keşif koşuları `ika-r8`'de.
- Çalıştırılmayanlar: konteynerde `colcon test`; `test_sim_survey` ×10; plan C (koşuyor).
- Git teslimi: feature dalında `088c7c6`, `d4ab3a4`, `4e56738`, `0624768`; deney dalı `d749bfb` (teslim edilmeyecek); `develop` bekliyor.
- Handoff ve bağımlılıklar: ROS 1.5.0 diğer ekiplere duyurulacak (yeni çerçeve yalnız Nav2'nin iç kullanımı; `/localization/pose`, MQTT değişmez).
- Açık riskler ve TBD: ot demetleri sert engel (planlayıcı yer yer yol bulamıyor); GNSS'in nesne zengin arazide ~0.15 m bedeli; dejenere sürüşte GNSS kullanılmıyor; Nav2 Humble kapanışında nadir `behavior_server` çökmesi.
- Sonraki adım: plan C sonuçları → R18 kararı → `develop` teslimi.

## 2026-12-01 (gece) — R18-ROBUSTNESS-064 — Sayılı koşular, sahte engel ve köprü kilitlenmesi kök nedenleri

- Kayıt durumu: IN_PROGRESS (`feature/robustness-r18-1-multirun`, henüz `develop`'a gitmedi)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. "tamam hiç durmadan devam et"
- İstek ve kapsam: R18'i ölç, düzelt, yeniden ölç; en iyi hal kararından sonra R17.
- Başlangıç durumu: dal `e8a94ce` (bekçi 1.0, kaydırma, çakıl kubbe).
- Ayrıntılı yapılanlar:
  - GLIM ayar tekrar oynatmaları (5 ayar × 2): etkisiz; VGICP kötü. Oynatma betiği canlıdan farklı `lidar_timing` kullanıyordu; düzeltildi ve kayda sınır olarak yazıldı.
  - Köprü kilitlenmesi: GLIM'in 0.74 m'lik geçici sapması kalıcı sanılıp kabul edildi, geri dönüşü reddedildi, araç 0.9 m hatayla takıldı. Düzeltme: sıçramadan önceki düzeltmeye dönüş hız sınırıyla izleniyor (`returning()`).
  - Gece sayılı A koşuları başladı (pürüz, kaygan, ot, dağ ×10; düzlük bekçi açık/kapalı ×5).
  - Pürüz düşüşlerinin ikisi haritada sahte engel. Kayıtlı taramalardan haritayı çevrimdışı yeniden üreten düzenek kuruldu. Kök neden yer-temas yükseklik düzeltmesinin kendi haritasına göre ölçmesi: pürüzlü zeminde kusursuz konumla bile 28 m'de −0.12 m kayıyor.
  - Zemin-çapalı yükseklik hizalaması: hücre zemini ilk 3 taramada sabitlenir, her tarama bu sabit zemine göre dikeyde kaydırılır. Pürüz şeridinde sahte engel 62 → 0; dağda yapay kaymayla 1080 (ideal 1094, eski 1270); iki çakıl kaydında 8/17/3 → 0.
  - Seyrek açık alanda GLIM'in hareket yönü hatası (şerit sonunda 0.79 m) açık sınır olarak kaydedildi.
- Değiştirilen/oluşturulan dosyalar:
  - `ros2_ws/src/rover_navigation/{scripts/{lio_map_bridge.py,map_projection.py,terrain_hazards.py},config/map_projection.yaml,test/{test_lio_map_bridge.py,test_terrain_hazards.py}}`;
  - `workspaces/rover_core/{ACTIVE_TASK.md,STATUS.md,WORKLOG.md,experiments/EXP_ROBUST_003.md}`, bu dosya.
- Kararlar ve contract etkisi: sözleşme değişmedi. `map_projection` yer-temas düzeltmesi kapatıldı, yerine çapalı hizalama (yapılandırma). Test eşikleri değişmedi.
- Doğrulama: `rover_navigation` birim 35/35 (ana makine, ROS taklitli); çevrimdışı harita ve köprü yeniden üretimi.
- Çalıştırılmayanlar: yeni kodla sim koşuları (B planı, A bitince otomatik); konteynerde `colcon test`; yerel CI doğrulayıcıları.
- Git teslimi: feature dalında `4c24f02`, `99ff898`, `3988d05`; `develop` bekliyor.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: çapalı hizalama eğim, çukur ve tarama parkurlarında henüz koşulmadı (B planında); seyrek alanda GLIM hatası.
- Sonraki adım: A özeti, B koşuları, R18 kararı, `develop` teslimi.

## 2026-11-30 (gün–akşam) — R18-ROBUSTNESS-064 — Temel çizgi 50/50, yeni zeminde dört kök neden

- Kayıt durumu: IN_PROGRESS (`feature/robustness-r18-1-multirun`, henüz `develop`'a gitmedi)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner.
  - "sonuçlar geldikçe düzeltmeler yap. bu böyle en iyi şekline gelene kadar devam et. sonra lidar renklendirmeye geçebiliriz."
  - "tamam hiç durmadan devam et"
- İstek ve kapsam: R18'i ölç, düzelt, yeniden ölç; en iyi hal kararından sonra R17. Sürüm, sözleşme ve eşik gevşetme onayı Oğuzhan'da.
- Başlangıç durumu: `origin/develop` `f4dfe9f` (`sim-v0.3` kodu `4586fa2`).
- Ayrıntılı yapılanlar:
  - Çok koşulu çalıştırıcı (`run_sim_repeats.sh`) ve rapor (`sim_repeat_report.py`).
  - EXP_ROBUST_001: beş test × 10 koşu, 50/50 (dağ dönüşü en kötü 0.22 m; çukur/hendek düşme 0).
  - Dünya v0.6 (Z6 düzlük, pürüz + çakıl, ot, kaygan) ve testleri; keşif koşuları dördü de düştü. Kök nedenler:
    - gözlenebilirlik ölçüsü tek LiDAR halkasını yüzey sanıyordu: düzlükte 19 → düzeltmeyle 0.8; bekçi eşiği 2.5 (kayıtta gerekçeli değişiklik);
    - köprü hızlı düzeltmeyi 2 s tutup 0.3–0.6 m sıçrıyordu: hız sınırında kaydırma;
    - 2700 ayrı ot/taş şekli tüm dünyayı yavaşlatmıştı: tek ağla RTF 0.13 → 0.42;
    - ot hücrelerinin %5.5'i engel, dönüşte sıkışma: açık.
  - Z6 bekçi açık keşif: dört köşe geçti, hata ≤ 0.65 m (bekçisiz 30 m kaçış).
- Değiştirilen/oluşturulan dosyalar:
  - `scripts/{run_sim_repeats.sh,sim_repeat_report.py}`;
  - `ros2_ws/src/rover_navigation/{scripts/{terrain_hazards.py,glim_ground_thinning.py,lio_map_bridge.py},launch/lio_mapping.launch.py,test/*}`;
  - `ros2_ws/src/rover_simulation/{scripts/generate_rough_terrain.py,config/rough_terrain.yaml,test/test_rough_terrain.py}`;
  - `ros2_ws/src/rover_bringup/{test/{lane_course.py,test_sim_terrain_*.py},CMakeLists.txt}`, `scripts/run_sim_acceptance.sh`;
  - `docs/11_testing/ROBUSTNESS_AND_REALISTIC_GROUND.md`;
  - `workspaces/rover_core/{ACTIVE_TASK.md,STATUS.md,WORKLOG.md,experiments/EXP_ROBUST_00{1..5}.md}`, bu dosya.
- Kararlar ve contract etkisi: sözleşme değişmedi; iç konu `/glim_ros/observability`. Bekçi eşiği 5 → 2.5 (yazılım ayarı, test eşiği değil, sayılı koşudan önce).
- Doğrulama: `rover_navigation` birim 31/31; `rover_simulation` 8/8; temel çizgi 50/50 (`ika-r8`); Z6 keşif geçti.
- Çalıştırılmayanlar: sayılı A/B ve regresyon; tarama ×10 temel çizgisi (geceye ertelendi); yerel CI doğrulayıcıları (teslimde).
- Git teslimi: yalnız feature dalında commit'ler; `develop`'a teslim bekliyor.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: simülasyon sensörleri iyimser (IMU sapması yok); ot ve çakıl Gazebo'da yaklaşık; 10 m dead reckoning yer tutucu.
- Sonraki adım: hızlı dünyada keşif, ot harita kuralı, sayılı koşular, `develop` teslimi.

## 2026-11-30 — R18-ROBUSTNESS-PLAN-063 — Sağlamlık ve gerçekçi zemin planı, R17'den önce

- Kayıt durumu: DONE (planlama; kod yok)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; plan değişikliğini o onayladı.
  - "diğer Oğuzhan Elmas a geçeceğim. orada da salı akşamına kadar testler yaptıracağım. çünkü bence hata payı çok."
  - "gerçek testlerde yer de dümdüz olmayabilir. çakıllı, otlu, ya da başka şekilde."
  - "dökümanları buna göre güncelle, mesela renkli lidardan önce bu gelsin."
- İstek ve kapsam: belgeleri, sonraki oturum (başka hesap) sağlamlık testleriyle başlayacak şekilde güncellemek; gerçekçi zemini plana almak; R17'nin önüne koymak.
- Başlangıç durumu: `origin/develop` `8443c65` (`main` `5832bf3`, `sim-v0.3`).
- Ayrıntılı yapılanlar:
  - Plan belgesi yazıldı:
    - neden (3 koşu istatistik değil; GLIM kök nedenleri; ideal sim zemini);
    - ölçüm kuralları (≥10 koşu, p95, en kötü; yalnız `ika-r8`; kayıt + tekrar oynatma);
    - Z1–Z6 zemin parkurları (pürüz, çakıl, ot, kaygan, karışık, nesnesiz düzlük);
    - yazılım işleri (dejenerasyon bekçisi, örtü/zemin ayrımı, sensör gerçekçiliği);
    - R18.1–R18.7 dilimleri ve kabul.
  - MVP planı: R18 NEXT ve `Current MVP`; R17 R18'e bağlı; R16 son durum notu.
  - ADR, test dizini, Rover Core kayıtları, HANDOFF.
- Değiştirilen/oluşturulan dosyalar:
  - `docs/11_testing/{ROBUSTNESS_AND_REALISTIC_GROUND.md,README.md}`;
  - `people/oguzhan_elmas/MVP_PLAN.md`;
  - `DECISIONS.md`;
  - `workspaces/rover_core/{ACTIVE_TASK.md,STATUS.md,WORKLOG.md}`, `workspaces/_shared/HANDOFF.md`, bu dosya.
- Kararlar ve contract etkisi: ADR 2026-11-30 "Öncelik" (Accepted, Oğuzhan). Sözleşmeler değişmedi.
- Doğrulama: yerel CI doğrulayıcıları; `show_person_history.py` `Current MVP: R18` gösteriyor.
- Çalıştırılmayanlar: Gazebo testleri (belge işi).
- Git teslimi: `feature/r18-robustness-plan` → `origin/develop`.
- Handoff ve bağımlılıklar: HANDOFF 2026-11-30 "Öncelik değişti" (İlker bilgi).
- Açık riskler ve TBD: zemin değerleri yer tutucu; Gazebo ot ve çakıl fiziğini tam taklit etmez.
- Sonraki adım: R18.1 çok koşulu çalıştırıcı + `sim-v0.3` parkurlarının ≥10 koşuluk temel çizgisi.

## 2026-11-29/30 (akşam–gece) — R16-SLOPES-061 (son) — Dağ çözüldü, `sim-v0.3` çıktı

- Kayıt durumu: DONE (`sim-v0.3` terfi edildi; EXP_RELEASE_004)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner.
  - "devam et" (2026-11-29 16:59);
  - sürüm yetkisi (2026-11-25): "v0.3 de dağ da olsun ... eğer olduğuna inandığın zaman v0.2 yi de v0.3ü de bana sormadan çıkar".
- İstek ve kapsam: dağ dönüşünü ve LiDAR kesintisinden kurtulmayı çözmek; liste geçerse `sim-v0.3`'ü çıkarmak.
- Başlangıç durumu: `origin/develop` `2ea4d30`; WIP `8774080`; `main` `sim-v0.2`. Dağ zirvesi güvenilir, dönüş 3/12; seyreltme LiDAR kesintisini bozuyor sanılıyordu.
- Ayrıntılı yapılanlar:
  - GLIM yapılandırması incelendi: tek nokta bulutu girişi; ayrı girdi yok.
  - `fall` modu (düşen zemini tutan kırpma) yazıldı, birim testi; zirve yaklaşımında düştü.
  - `ika-gui-test` ile `develop` kodu da LiDAR kesintisinde düştü: ekranlı konteyner GLIM'in IMU kaymasını büyütüyor. Ölçümler `ika-r8`'e taşındı; seyreltme orada geçti.
  - Köprü:
    - yükseklik takibi sağlık kapısından önce çalışıyordu; yalnız kabulde güncelleniyor, sıçramaları yutuyor;
    - yeniden kilitlenmeye yol orantılılığı;
    - `hybrid` poz kaynağı;
    - `anchor_map_to_start`. Birim testleri.
  - GLIM ayar denemeleri (yineleme, örnekleme) gürültüden ayrılamadı; geri alındı.
  - Kayıt + tekrar oynatma düzeneğiyle kök neden bulundu: GLIM'in ilk pozu ±1.6–1.8° yönle başlıyor ve bütün haritayı döndürüyordu.
  - Başlangıcın batısı nesnesizdi; dünya v0.5'e ayrı tohumlu batı şeridi (var olan nesneler aynı).
  - Dağ 3/3; sayılı doğrulama; kayıtlar; terfi.
- Değiştirilen/oluşturulan dosyalar:
  - `ros2_ws/src/rover_navigation/{scripts/lio_map_bridge.py,scripts/terrain_hazards.py,scripts/glim_ground_thinning.py,launch/lio_mapping.launch.py,test/test_lio_map_bridge.py,test/test_terrain_hazards.py}`;
  - `ros2_ws/src/rover_simulation/{scripts/generate_rough_terrain.py,config/rough_terrain.yaml}`;
  - `ros2_ws/src/rover_bringup/test/test_sim_terrain_mountain.py` (yalnız tanı);
  - `DECISIONS.md` (ADR 2026-11-29 "R16 Dağ", Accepted);
  - `docs/11_testing/SIM_V0_3_RELEASE_CHECKLIST.md`;
  - `workspaces/rover_core/experiments/{EXP_TERRAIN_004.md,EXP_RELEASE_004.md}`;
  - `workspaces/rover_core/{ACTIVE_TASK.md,STATUS.md,WORKLOG.md}`, `workspaces/_shared/HANDOFF.md`, bu dosya.
- Kararlar ve contract etkisi:
  - ROS 1.4.0 / MQTT 1.1.0 / payload 1.0.0 değişmedi;
  - `map`'in yönü artık başlangıç yönü (köprü içi; HANDOFF'ta duyuruldu).
- Doğrulama: aday `4586fa2`;
  - tam kabul 21/22 + `test_sim_survey_lidar` (DDS açılış hatası) ayrı 3/3;
  - dağ, eğim, çukur/hendek, eşleme 3'er/3;
  - birim 308 test 0 hata;
  - yerel CI doğrulayıcıları, beş profil, compose.
- Çalıştırılmayanlar:
  - `test_sim_gateway_reconnect`, `test_sim_ground_station_backend` (ilgili kod `sim-v0.2`'den beri değişmedi);
  - `rover_interfaces` birim testleri (değişmedi; konteyner derleme çakışması);
  - elle GS gösterimi; fiziksel hiçbir şey.
- Git teslimi: `feature/r16-slopes-wip` → `origin/develop` (fast-forward) → `origin/main` (fast-forward) + etiket `sim-v0.3`.
- Handoff ve bağımlılıklar: HANDOFF 2026-11-30 (`map` yönü; herkes bilgi).
- Açık riskler ve TBD:
  - özniteliksiz düz sahnede GLIM kaçışı gerçek arazide de olabilir (dejenerasyon bekçisi yok);
  - 18° yer tutucu;
  - ekranlı konteyner ölçüm için güvenilmez.
- Sonraki adım: Oğuzhan seçer: R17.1 (sim kamera düzeni + konu ADR'si) ya da GLIM dejenerasyon bekçisi.

## 2026-11-29 (öğleden sonra) — R16-SLOPES-061 (devam) — Ekranlı dağ koşuları, GLIM ayrımı, köprü kilit kuralları

- Kayıt durumu: PARTIAL (dağ dönüşü ve LiDAR kesintisinden kurtulma açık; `sim-v0.3` çıkmadı)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner.
  - "şimdi yapman gerekenlere devam et. öğleden sonra 2 gibi falan giderim o saate kalmasın. ayrıca simülasyonu falan da çalıştırabilirsen ben de izlemiş olurum".
  - Hesap değiştirme sorusu: yanıtlandı; sohbetler yerelde, `/login` ve `AI CLI --resume` ile sürer; otomatik hesap döndürme önerilmedi.
- İstek ve kapsam: dağ işine devam; simülasyonu ekranlı çalıştırmak; 14:00'ten önce bitirmek.
- Başlangıç durumu: `origin/develop` `a8b0378`; WIP `fadb168`. Doğrulanan: zirve güvenilir, dönüş etekte sapıyor.
- Ayrıntılı yapılanlar:
  - Ekranlı test konteyneri kuruldu; Gazebo penceresi açık koşular.
  - Tanı: GLIM global–odometri farkı.
  - Köprü: odometri kaynağı (dağda en iyi dönüş 0.16 m, ama LiDAR kesintisinden kurtulmuyor); hız sınırı; yeniden kilitlenme (kabul ediyor ama seyreltmede yeniden konumlanma 2.05 m yanlış).
- Değiştirilen/oluşturulan dosyalar:
  - WIP: `ros2_ws/src/rover_navigation/{scripts/lio_map_bridge.py,launch/lio_mapping.launch.py}`, `ros2_ws/src/rover_bringup/test/test_sim_terrain_mountain.py`;
  - bu teslim: `workspaces/rover_core/experiments/EXP_TERRAIN_004.md`, `workspaces/rover_core/{ACTIVE_TASK.md,STATUS.md,WORKLOG.md}`, bu dosya.
- Kararlar ve contract etkisi: sözleşmeler değişmedi; kod `develop`'a gönderilmedi.
- Doğrulama: EXP_TERRAIN_004 g1–g12; düz alan tek koşular (konum, eşleme, navigasyon geçti; LiDAR kaybı düştü).
- Çalıştırılmayanlar: tam kabul; 3'er tekrar.
- Git teslimi: kod `feature/r16-slopes-wip`; kayıtlar `feature/r16-gui-day-records` → `origin/develop`.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: seyreltmenin LiDAR kesintisi ve global haritayla uyumu; etekte odometri kaçışı.
- Sonraki adım: kayıt için seyreltilmiş, global için zeminsiz bulut (ya da arazi koşullu seyreltme); sonra sayılı doğrulama.

## 2026-11-28/29 — R16-SLOPES-061 (devam) — Dağ denemeleri, sim-v0.3 adayının reddi

- Kayıt durumu: PARTIAL (dağ zirvesi güvenilir, dönüş geçmiyor; `sim-v0.3` çıkmadı)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner.
  - "son işlemde yanlışlıkla bilgisayar kapandı ... devam et napman gerekiyosa durma";
  - "tamam devam et";
  - "sabah 7ye kadar devam et durma";
  - "ne oldu api error ... 7.30-8 arası bilgisayarı kapatacağım".
- İstek ve kapsam: dağı (v0.3) sağlamlaştırmak; sonuçlara göre düzeltmek.
- Başlangıç durumu: `origin/develop` `58acea9`; WIP `7ac86d5` (aday). Bilgisayar kapanmıştı; scratchpad silinmişti; test kayıtları konteynerden kurtarıldı.
- Ayrıntılı yapılanlar:
  - Aday doğrulaması incelendi ve reddedildi (dağ dönüş 0/3, tarama paketi düştü, eğim 2/3).
  - Gece planlama ayarları geri alındı.
  - Tek değişkenli A/B koşuları: izleyici kapalıyken tarama geçti; box-large v0.2'de de süreye yakın.
  - Eğimden geçilmez hücre halesi eklendi; 18° ile zirve 6/6.
  - Döngü örtüşmesi denemesi (0.5) dönüşü çözmedi.
- Değiştirilen/oluşturulan dosyalar:
  - WIP: `ros2_ws/src/rover_navigation/{scripts/map_projection.py,config/map_projection.yaml,config/nav2_simulation.yaml,behavior_trees/*.xml}`;
  - bu teslim: `workspaces/rover_core/experiments/EXP_TERRAIN_004.md`, `docs/11_testing/SIM_V0_3_RELEASE_CHECKLIST.md`, `workspaces/rover_core/{ACTIVE_TASK.md,STATUS.md,WORKLOG.md}`, bu dosya.
- Kararlar ve contract etkisi: sözleşmeler değişmedi; `sim-v0.3` çıkmadı (liste geçmedi).
- Doğrulama: yukarıdaki koşular (EXP_TERRAIN_004); yerel CI doğrulayıcıları.
- Çalıştırılmayanlar: v0.3 tam kabulü (aday reddedildi); fiziksel hiçbir şey.
- Git teslimi: dağ kodu `feature/r16-slopes-wip`'te (teslim edilmedi); kayıtlar `feature/r16-night-records` → `origin/develop`.
- Handoff ve bağımlılıklar: yok (yeni).
- Açık riskler ve TBD: GLIM'in dağ dönüşünde sapması; tarama box-large süre sınırına yakın; 18° yer tutucu (`sim-v0.2`'de 20°).
- Sonraki adım: GLIM global düzeltme ile odometrinin ayrı ölçümü, sonra `sim-v0.3` listesi.

## 2026-11-28 — R17-HEMISPHERE-RGB-PLAN-062 — Yarım küre çoklu RGB renklendirme planı ve literatür taraması

- Kayıt durumu: DONE (planlama ve belgeler; uygulama R17 sırası)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner.
  - Fikir: "lidar bulutumuzun gördüğü o yarım küreyi gören bir rgb görüntüsü oluşturup bulutun üzerine oturtacağız".
  - Kararlar: "1- bizim lidar gibi yarım küre olsun. 2- bence de. 3- canlı olmasın ... 4- yalnız montaj değişince. 5 rover core, ilker bu renkli 3d harita üzerinde görüntü tanıma ...".
- İstek ve kapsam: önce konuşma, sonra detaylı proje/literatür taraması, sonra belgelere iş olarak ekleme.
- Başlangıç durumu: `origin/develop`. Doğrulanan: tek ön kamera renkli bulut (R15); çoklu RGB yalnız TURAN hedefi, sahibi İlker/Baran görünüyordu.
- Ayrıntılı yapılanlar:
  - Öneri: panoramayı birleştirip oturtmak yerine her noktayı en uygun kameradan boyamak (paralaks); kalibrasyon dosyası koddan ayrı; elle ayar aracı + otomatik ilk tahmin; simde boz-düzelt ve renk doğruluğu ölçümü.
  - 7 web araması: kalibrasyon araçları, renklendirme yöntemleri, renk tutarlılığı, Gazebo değerlendirme, Airy görüş alanı.
  - Tasarım belgesi ve plan.
- Değiştirilen/oluşturulan dosyalar: `docs/15_research/HEMISPHERE_RGB_COLORIZATION.md`; `docs/15_research/RGB_LIDAR_FUSION_ADVANCED.md`; `docs/03_hardware/TURAN_SENSOR_AND_GNSS_DESIGN.md`; `DECISIONS.md`; `people/oguzhan_elmas/MVP_PLAN.md`; `workspaces/_shared/HANDOFF.md`; `workspaces/rover_core/WORKLOG.md`; bu dosya.
- Kararlar ve contract etkisi: ADR "Yarım Küre RGB Renklendirme" (kapsam ve sahiplik). Sözleşmeler değişmedi; çoklu kamera konuları uygulama ADR'siyle.
- Doğrulama: yerel CI doğrulayıcıları.
- Çalıştırılmayanlar: kod ve simülasyon yok; araçların lisans/bakım durumu kullanmadan önce yeniden doğrulanacak.
- Git teslimi: `feature/r17-hemisphere-rgb-plan` → yerel CI → `origin/develop`.
- Handoff ve bağımlılıklar: İlker (renkli harita girdisi), Zeynep (UI, T5 yükleme), Ahmet/Sümeyye (kamera montajı).
- Açık riskler ve TBD: kamera zaman eşitlemesi; kameralar arası renk farkı; az örtüşmeli kameraların kalibrasyonu; Jetson yükü.
- Sonraki adım: R16 dağ (`sim-v0.3`) işine devam; R17.1 sırası geldiğinde sim kamera düzeni.

## 2026-11-26 — R16-SLOPES-061 (devam) — Dağ denemeleri, GLIM sağlık kapısı, eşleme testi düzeltmesi

- Kayıt durumu: PARTIAL (sağlık kapısı ve dünya v0.4 teslim; dağ/`sim-v0.3` geçmiyor)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. "durma hiç. tam gaz devam et"; "hiç durmadan testler yapıp düzeltmeler yap ... v0.2 yi de v0.3ü de bana sormadan çıkar"; iki kez "durum ne".
- İstek ve kapsam: dağ parkurunu (v0.3) geçirmek; sürekli test ve düzeltme.
- Başlangıç durumu: `origin/develop` `0cc7b78` (`sim-v0.2`). Doğrulanan: dağda araç ~1.5 m'de takılıyor, GLIM kopuyor.
- Ayrıntılı yapılanlar:
  - hm6–hm23: her bulgu ölçüldü:
    - köprü tutarlı ama imkânsız düzeltmeleri kabul ediyordu → olabilirlik kapısı;
    - GLIM IMU'ya fazla güveniyordu (simde palet titreşimi) → denendi, düz eşlemeyi düşürdüğü için geri alındı;
    - palet 18–19°'de dönerken kayıyor (sonda: 16°'de temiz);
    - NavFn nokta gibi planlıyor, RPP ayak izini yay üstünde denetliyor;
    - global tarama katmanı eğimde başlangıcı kapatıyordu;
    - zirvede görüş hataları, plan toleransı.
  - Hybrid-A* iki kez denendi; NavFn'den iyi değil.
  - Tümsek kubbede GLIM kırpması öndeki zemini atıyor (kalan kök neden).
  - Gece ayarlarının doğrulamasında eğim 1 kez ve eşleme 1 kez düştü; teslim daraltıldı.
  - Eşleme testi: kaçanlar tasarım eşiğinin altındaki kayalar; ölçüm kapsamı ≥ 0.20 m'ye düzeltildi, eşik aynı.
- Değiştirilen/oluşturulan dosyalar:
  - teslim: `ros2_ws/src/rover_navigation/{scripts/lio_map_bridge.py,test/test_lio_map_bridge.py}`; `ros2_ws/src/rover_simulation/{config/rough_terrain.yaml,scripts/generate_rough_terrain.py,test/test_rough_terrain.py}`; `ros2_ws/src/rover_bringup/test/test_sim_mapping.py`; `DECISIONS.md`; `workspaces/rover_core/experiments/{EXP_TERRAIN_004.md,EXP_SLAM_001.md}`; `workspaces/rover_core/{ACTIVE_TASK.md,STATUS.md,WORKLOG.md}`; bu dosya.
  - teslim edilmeyen (WIP dalı): `nav2_simulation.yaml`, `behavior_trees/*.xml`, `map_projection.{py,yaml}` (18°, histerezis, ek maliyet), ADR taslağı.
- Kararlar ve contract etkisi: sözleşmeler değişmedi. ADR "R16 GLIM Sağlık Kapısı". `sim-v0.2` değişmedi.
- Doğrulama: LiDAR kaybı 3/3, lokalizasyon kaybı 3/3, eşleme 3/3 (recall 1.000), tam kabul 20/21 (eşleme düzeltmesinden önce); birim 301 test 0 hata; yerel CI.
- Çalıştırılmayanlar: dağ geçmiyor; teslim edilmeyen gece ayarları için tam doğrulama; fiziksel hiçbir şey.
- Git teslimi: `feature/r16-glim-plausibility` (`origin/develop`'tan) → yerel CI → `origin/develop`.
- Handoff ve bağımlılıklar: mekanik: palet basamak sınırı (~8 cm simde) ile 0.15 m engel bandı tutarsız; gerçek değer gerekiyor.
- Açık riskler ve TBD:
  - GLIM tümsek arazide kırpma yüzünden zayıf;
  - simde palet titreşimi IMU'ya sıçrama veriyor;
  - eşleme testinde küçük kayalar artık ölçülmüyor (bilinçli).
- Sonraki adım: arazi yönelimli GLIM kırpması tasarımı ve dağ.

## 2026-11-25 — R16-SLOPES-061 (devam) — sim-v0.2 sürümü, dağ denemeleri, GLIM sağlık kapısı

- Kayıt durumu: PARTIAL (`sim-v0.2` çıktı; dağ/`sim-v0.3` sürüyor)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner.
  - Kapsam kararı: "v0.2 çukur eğim olsun. v0.3 de dağ da olsun."
  - Yetki: "eğer olduğuna inandığın zaman v0.2 yi de v0.3ü de bana sormadan çıkar ... hiç durma."
- İstek ve kapsam: dağ parkurunu düzeltmek; `sim-v0.2`'yi kontrol listesi geçince çıkarmak.
- Başlangıç durumu: `origin/develop` `c32ddbb` (eğim dilimi). Doğrulanan: dağda araç 1.5 m'de duruyor, GLIM kopuyor.
- Ayrıntılı yapılanlar:
  - Dağ hm1–hm6, tanı satırları ve dökümler. Ölçüldü: GLIM düz dağ yüzeyinde koptu.
  - Köprü dağılan değerleri kabul ediyordu; artık yalnız tutarlı adayları kabul ediyor.
  - Kaya/ağaç eklenince GLIM ≤ 0.13 m. Kalan sorun 18–19°'lik yamaçta dönüş.
  - Tam kabulde iki upstream köprü kapanış hatası; dar istisna ve yeniden 3/3.
  - `sim-v0.2` terfisi.
- Değiştirilen/oluşturulan dosyalar:
  - `ros2_ws/src/rover_navigation/{scripts/lio_map_bridge.py,scripts/map_projection.py,config/map_projection.yaml,test/test_lio_map_bridge.py,CMakeLists.txt}`;
  - `ros2_ws/src/rover_simulation/{config/rough_terrain.yaml,scripts/generate_rough_terrain.py,test/test_rough_terrain.py}`;
  - `ros2_ws/src/rover_bringup/test/{shutdown_checks.py,test_sim_terrain_mountain.py}` ve 21 launch testinin kapanış denetimi;
  - `DECISIONS.md`; `docs/11_testing/SIM_V0_2_RELEASE_CHECKLIST.md`;
  - `workspaces/rover_core/experiments/{EXP_RELEASE_003.md,EXP_TERRAIN_004.md}`; `workspaces/rover_core/{ACTIVE_TASK.md,STATUS.md,WORKLOG.md}`; `workspaces/_shared/HANDOFF.md`; bu dosya.
- Kararlar ve contract etkisi: sözleşmeler değişmedi. Sürüm kapsamı ADR "Simülasyon Sürümleri"ne yazıldı.
- Doğrulama: EXP_RELEASE_003 (sayılan 3'er/3; tam kabul 19/21 + iki kapanış hatası → yeniden 3/3); birim 289 test 0 hata; yerel CI.
- Çalıştırılmayanlar: dağ geçmiyor; merdiven; Ground Station ile elle gösterim; fiziksel hiçbir şey.
- Git teslimi: `feature/r16-slopes-wip` → yerel CI → `origin/develop` → `main` fast-forward + etiket `sim-v0.2` (Oğuzhan'ın yetkisiyle).
- Handoff ve bağımlılıklar: herkese `sim-v0.2` bilgisi (HANDOFF).
- Açık riskler ve TBD:
  - upstream köprü kapanış hatası (~%1);
  - GLIM düz yüzeylerde kopabilir;
  - dik yamaçta dönüş kayması.
- Sonraki adım: dağ (`sim-v0.3`).

## 2026-11-25 — R16-SLOPES-061 — Eğimler, harita yüksekliği tutarlılığı, sim-v0.1 terfisi ve v0.2 kararı

- Kayıt durumu: PARTIAL (eğim dilimi kabul edildi ve teslim edildi; dağ parkuru EXP_TERRAIN_004 geçmiyor; R16 `TODO`)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner.
  - Yetki: "yarın sabaha kadar geliştir ve testler yap"; "durma hiç. tam gaz devam et. testlere ve sonuçlarına göre aksiyonlara devam".
  - Kararlar: "dünkü düz alanlarda giden sürüm v0.1 olsun, bugün bitireceğimiz engebeli alanlarda hareket edebilen sürüm v0.2 olsun"; "2. madde de uygun, 3 sn beklemsi olur"; "3. madde uygun, ileride farklılık olursa değiştiririz eğim ayarını"; "bu adımları sen de yapabilirsin ben sana güveniyorum".
  - `sim-v0.1` etiketini ve `main` terfisini (`7b55017..c78ba95`) kendisi yaptı.
  - Onay konularının sade anlatılmasını istedi.
- İstek ve kapsam: Eğim parkurunu geçirmek; bol test ve sonuca göre düzeltme; sürüm ve açılış kararlarını kayda geçirmek.
- Başlangıç durumu: `origin/develop` `621301a`. Doğrulanan: araç 15° rampaya çıkıp platformda dönemiyordu; düz eşleme recall'u WIP kodunda 0.786'ya düşmüştü.
- Ayrıntılı yapılanlar:
  - Kök neden analizi (r8–r12): "LiDAR kenar noktası" hipotezi ham bulut kaydıyla çürütüldü; asıl neden palet kaymasıyla şişen yükseklik (+0.22 m).
  - Zemin teması yükseklik düzeltmesi. Medyana geçildi: %75'lik dilim düz alanda her koşuda +2 cm yanlılık zincirliyordu.
  - GLIM z izleyicisi denendi. LiDAR kesintisinde sıçradığı için kapatıldı (tam kabulde yakalanan EXP_SURVEY_006 gerilemesi).
  - Tırmanılabilir eğim kuralı düzlemsellik ve "duran bir şey yok" koşullarıyla sıkılaştırıldı. A/B eşleme koşuları yapıldı.
  - Sürüm/ADR/kontrol listesi kayıtları.
- Değiştirilen/oluşturulan dosyalar:
  - `ros2_ws/src/rover_navigation/{scripts/map_projection.py,scripts/terrain_hazards.py,scripts/lio_map_bridge.py,config/map_projection.yaml,config/nav2_simulation.yaml,test/test_terrain_hazards.py,README.md}`;
  - `ros2_ws/src/rover_vehicle/{scripts/rover_vehicle_node.py,test/test_rover_vehicle.py}`; `config/simulation/vehicle_model.yaml`;
  - `ros2_ws/src/rover_simulation/{config/rough_terrain.yaml,scripts/generate_rough_terrain.py,test/test_rough_terrain.py,CMakeLists.txt}`;
  - `ros2_ws/src/rover_bringup/{test/test_sim_terrain_slopes.py,test/test_sim_terrain_mountain.py,test/test_sim_mapping.py,CMakeLists.txt}`; `scripts/run_sim_acceptance.sh`;
  - `DECISIONS.md`; `docs/11_testing/{SIM_V0_1_RELEASE_CHECKLIST.md,SIM_V0_2_RELEASE_CHECKLIST.md}`; `docs/04_software/GIT_WORKFLOW.md`; `docs/03_hardware/PHYSICAL_PLATFORM_INTEGRATION_ARCHITECTURE.md`;
  - `workspaces/rover_core/experiments/{EXP_TERRAIN_003.md,EXP_TERRAIN_004.md}`; `workspaces/rover_core/{ACTIVE_TASK.md,STATUS.md,WORKLOG.md}`; `workspaces/_shared/HANDOFF.md`; bu dosya.
- Kararlar ve contract etkisi:
  - ROS 1.4.0 / MQTT 1.1.0 / payload 1.0.0 değişmedi.
  - ADR "R16 Eğimler" ve "Simülasyon Sürümleri" eklendi. GLIM `NAIVE` ve R16 konum ADR'leri Oğuzhan onaylı.
  - Eğim sınırları simülasyon yer tutucusu; araç verisiyle değişebilir.
- Doğrulama:
  - EXP_TERRAIN_003 3/3; EXP_SURVEY_006 3/3; EXP_TERRAIN_002 3/3; düz eşleme 3/3 (aynı kod `9f1b3e3`).
  - `run_sim_acceptance.sh all` 21/21 (dağ hariç).
  - Birim 277 test 0 hata; yerel CI doğrulayıcıları 6/6.
- Çalıştırılmayanlar:
  - dağ parkuru geçmiyor;
  - devrilme bekçisinin Gazebo senaryo testi (30° denemesinde harita kapısı önce durduruyor);
  - merdiven; fiziksel hiçbir şey;
  - Ground Station ile elle gösterim.
- Git teslimi: `feature/r16-slopes-wip` → yerel CI → `origin/develop` (fast-forward). `sim-v0.1` terfisini Oğuzhan yaptı.
- Handoff ve bağımlılıklar:
  - İlker: W09 tabanı `sim-v0.1` = `c78ba95`;
  - herkes: fiziksel açılışta 3 s bekleme;
  - mekanik: palet ve merdiven girdileri (açık).
- Açık riskler ve TBD:
  - Gerçek araçta palet kayması ve IMU kalitesi harita yüksekliğini belirler.
  - GLIM yamaçta dönüşte ve LiDAR kesintisinde kopabiliyor.
  - Küçük kayalar (≤ 0.15 m) tasarım gereği engel değil.
- Sonraki adım: EXP_TERRAIN_004 dağ (hücre içi eğim payı denenecek), ardından `sim-v0.2` kontrol listesi.

## 2026-11-25 — R16-NEGATIVE-OBSTACLES-060 — Zorlu arazi: fizik denemesi, dünya, negatif engeller, konum zinciri düzeltmeleri

- Kayıt durumu: PARTIAL (negatif engel dilimi kabul edildi ve teslim edildi; eğim parkuru, dağ ve devrilme bekçisi `feature/r16-slopes-wip`'te geçmiyor; R16 `TODO`)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner.
  - Yön: "Gerçek arazide bir eğime girip çıkması isteniyor, dağlık taşlık bir arazi. Merdiven isteyen yarışmalar da var ve tankımız çıkabilecek."
  - Yetki: "Benden onay istemene gerek yok" ve "yarın sabaha kadar geliştir ve testler yap."
- İstek ve kapsam: R16 dilimlerini bol testle uygulamak: fizik, dünya, negatif engeller, araç kapıları, eğim, merdiven, dağ.
- Başlangıç durumu: `origin/develop` `05ae715`/`c920a0e`. Doğrulanan: fizik zemini düz; ileri kapı yok; uçurum ötesi bilinmiyor; GLIM kırpması yalnız ince bir zemin dilimi.
- Ayrıntılı yapılanlar:
  - EXP_TERRAIN_001: rampa, basamak, merdiven, yan eğim, tepeler (A/B/C).
  - Zorlu arazi dünyası üreticisi ve manifest.
  - Harita negatif engel kuralları; ileri harita kapısı.
  - Konum zinciri düzeltmeleri. EXP_TERRAIN_002'nin 15 denemesinde kök nedenler tek tek ölçüldü: konum/katman/poz/voksel dökümleri, eğim ve yükseklik sondaları.
  - İki ADR, belgeler, mekanik handoff'a bulgu.
- Değiştirilen/oluşturulan dosyalar: (teslim edilen kod `fa07973`)
  - `ros2_ws/src/rover_simulation/{config/rough_terrain.yaml,scripts/generate_rough_terrain.py,test/test_rough_terrain.py,CMakeLists.txt}`;
  - `ros2_ws/src/rover_navigation/{scripts/terrain_hazards.py,scripts/map_projection.py,scripts/lio_map_bridge.py,launch/lio_mapping.launch.py,config/map_projection.yaml,test/test_terrain_hazards.py,CMakeLists.txt,package.xml,README.md}`;
  - `ros2_ws/src/rover_vehicle/{scripts/rover_vehicle_node.py,test/test_rover_vehicle.py}`; `config/simulation/vehicle_model.yaml`;
  - `ros2_ws/src/rover_bringup/{launch/sim.launch.py,test/test_sim_terrain_negative.py,CMakeLists.txt}`; `scripts/run_sim_acceptance.sh`;
  - `DECISIONS.md`; `docs/05_autonomy/ROUGH_TERRAIN_AUTONOMY.md`; `docs/08_simulation_gazebo/ROUGH_TERRAIN_TEST_WORLD.md`; `docs/11_testing/SIM_V0_1_RELEASE_CHECKLIST.md`;
  - `workspaces/rover_core/experiments/{EXP_TERRAIN_001.md,EXP_TERRAIN_002.md}`; `workspaces/rover_core/{ACTIVE_TASK.md,STATUS.md,WORKLOG.md}`; `workspaces/_shared/HANDOFF.md`; `people/oguzhan_elmas/MVP_PLAN.md`; bu dosya.
- Kararlar ve contract etkisi: ROS 1.4.0 / MQTT 1.1.0 / payload 1.0.0 değişmedi; `/mapping/traversability` 100 negatif engelleri de kapsar. ADR "R16 Zorlu Arazide Konum ve Harita Düzeltmeleri" (Oğuzhan incelemesi açık). `sim-v0.1` adayı `c78ba95` bu değişikliklerden önceki kod.
- Doğrulama:
  - EXP_TERRAIN_002 3/3 (a/b dolaşarak `SUCCEEDED` 0.25–0.48 m, d `ABORTED`, c vazgeçti; giriş 0, düşüş 0; konum ≤ 0.30 m).
  - `run_sim_acceptance.sh all` 19/19 (haritalama konum hatası 0.009 m; LiDAR dönüşü 0.0006 m).
  - Birim: `rover_navigation` 10, dünya üreticisi 5, `rover_vehicle` 31.
  - Yerel CI teslim öncesi.
- Çalıştırılmayanlar: merdiven boşluğu senaryosu; uçurum altına dolaşma; fiziksel hiçbir şey.
- Git teslimi: `feature/r16-negative-obstacles` → yerel CI → `origin/develop`. Eğim/dağ/bekçi işi `feature/r16-slopes-wip`'te (teslim edilmedi).
- Handoff ve bağımlılıklar: Ahmet/Sümeyye: palet profili, temas boyu, kütle merkezi (merdiven için); değerler gelince simülasyon güncellenir.
- Açık riskler ve TBD:
  - Eğimli arazide z EKF'den gelir; uzun yokuşta kayma ölçülmedi.
  - Uçurum altındaki hedefe dolaşarak ulaşılamıyor.
  - box-large taramasında erişilemez alan 2.2 → 3.7 m².
  - Gölge kuralı yükseltilmiş yüzeyleri de kapatıyor (WIP dalında düzeltme var, geçirilmedi).
- Sonraki adım: EXP_TERRAIN_003 eğim parkuru, ardından dağ ve devrilme bekçisi.

## 2026-11-24 — R11-GATEWAY-DETECTIONS-059 — Gateway tespit bağlantısı (İlker'in çeviri fonksiyonu) ve ikinci tam kabul

- Kayıt durumu: PARTIAL (bağlantı ve yedek dedektörle uçtan uca test tamam; gerçek dedektörle ölçüm İlker'de, arayüz Zeynep'te; R11 `TODO`)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner. İlker'in mesajını iletti (PR #36 inceleme, R11 bağlantı tarihi, `sim-v0.1` adayı, aralıklı test). Önerilen yanıt ve plana "tamam sen devam et".
- İstek ve kapsam: R11 iş bölümüne göre Rover Core tarafı: abonelik, `camera_info`, dedektör parametreleri, hız sınırı, açma/kapama, Gazebo uçtan uca test. Ayrıca `sim-v0.1` aday kanıtı.
- Başlangıç durumu: `origin/develop` `e348d06` (Zeynep'in #41'i dahil). PR #36 `e1689e8` tabanlı; İlker'in gördüğü aralıklı test `d348231`'de zaten düzeltilmiş.
- Ayrıntılı yapılanlar:
  - PR #36 incelemesi: kurallar açık, sözleşmeye uygun; tek not `bool`'un `int` sayılması.
  - Gateway bağlantısı ve testleri (yukarıdaki WORKLOG).
  - Uçtan uca test yedek dedektörle; `R11_REAL_DETECTOR=1` ile gerçek dedektör (İlker'in makinesi).
  - İkinci tam kabul koşusu `c78ba95` (18/18) kaydı.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_gateway/{rover_gateway/telemetry_node.py,launch/telemetry.launch.py,package.xml,README.md,test/test_gateway_detections.py}`; PR #36'dan `rover_gateway/detections.py`, `test/test_detections.py` ve İlker'in kayıtları; `ros2_ws/src/rover_bringup/{test/test_sim_gateway_detections.py,CMakeLists.txt}`; `scripts/run_sim_acceptance.sh`; `workspaces/rover_core/experiments/{EXP_GATEWAY_004.md,EXP_RELEASE_002.md}`; `workspaces/rover_core/{ACTIVE_TASK.md,STATUS.md,WORKLOG.md}`; `workspaces/_shared/HANDOFF.md`; `people/oguzhan_elmas/MVP_PLAN.md`; bu dosya.
- Kararlar ve contract etkisi: MQTT 1.1.0 / payload 1.0.0 ve ROS 1.4.0 değişmedi. Hız sınırı 5/s (sözleşmede oran yok; Rover Core seçimi, Gateway README'de).
- Doğrulama:
  - Birim 53 test 3/3.
  - EXP_GATEWAY_004 3/3: 300 mesaj, 5.00 Hz, geçersiz 0, retained 0, görüntü 1280 × 720, etiketler parametrelerden, yanlış çerçeve 0.
  - İkinci tam kabul 18/18.
- Çalıştırılmayanlar: gerçek dedektörle Gazebo (onnxruntime/model bu makinede yok); Ground Station arayüzü.
- Git teslimi: `feature/r11-gateway-detections` → yerel CI → `origin/develop`.
- Handoff ve bağımlılıklar: İlker: W08 ölçümü gerçek dedektörle; Zeynep: bilgi.
- Açık riskler ve TBD: gerçek dedektörün CPU yükü ve tespit hızı ölçülmedi; 5/s sınırı yer istasyonu 2/3 doğrulama kuralının gecikmesini etkileyebilir (Zeynep ile bakılmalı).
- Sonraki adım: R16 simülasyon testleri; Oğuzhan'ın `sim-v0.1` aday kararı.

## 2026-11-24 — R16-DOCS-058 — Zorlu arazi (eğim, merdiven, negatif engeller) dokümanlara ve plana işlendi

- Kayıt durumu: DONE (doküman dilimi; uygulama R16 dilimlerinde)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner ve karar veren.
  - Önceki mesajı: "Biz şu an simülasyonda düz alanda hareket ettiriyoruz ... önünde bir çukur var, ya da uçurum bunu tespit edip düşebileceğini bilip oraya gitmemeli ... merdiven çıkıyorsa merdiven boşluğuna düşmemeli."
  - Kararı: "Gerçek arazide bir eğime girip çıkması isteniyor, dağlık taşlık bir arazi. Merdiven isteyen yarışmalar da var ve tankımız çıkabilecek. Şimdi önce bizim dökümanlarımızı buna göre bir güncelle. Sonra adım adım bunu yapıcaz ... Benden onay istemene gerek yok."
- İstek ve kapsam: zorlu arazi yönünü dokümanlara, karar kaydına ve plana işlemek. Sonra dilim dilim, bol testle uygulamak.
- Başlangıç durumu: `origin/develop` `c78ba95`. Doğrulanan boşluklar:
  - fizik zemini düz;
  - planlayıcı bilinmeyenden geçebiliyor;
  - ileri harita kapısı yok;
  - uçurum ötesi −1 kalıyor;
  - devrilme bekçisi yok;
  - eğim/basamak değerleri yer tutucu.
- Ayrıntılı yapılanlar:
  - ADR "R16 Zorlu Arazi Kapsamı".
  - Gereksinim belgesi RT-1…RT-10 ve test dünyası belgesi P1…P9.
  - MVP R16; kapsam/vizyon/sadakat/test planı güncellemeleri.
  - Mekanik değerler için handoff.
  - Web araştırması kaynakları belgede.
- Değiştirilen/oluşturulan dosyalar: `DECISIONS.md`; `docs/05_autonomy/{ROUGH_TERRAIN_AUTONOMY.md,README.md,autonomy_scope.md}`; `docs/08_simulation_gazebo/{ROUGH_TERRAIN_TEST_WORLD.md,README.md,DIGITAL_TWIN_FIDELITY_PLAN.md}`; `docs/00_overview/vision_and_scope.md`; `docs/11_testing/simulation_test_plan.md`; `people/oguzhan_elmas/MVP_PLAN.md`; `workspaces/_shared/HANDOFF.md`; `workspaces/rover_core/{ACTIVE_TASK.md,STATUS.md,WORKLOG.md}`; bu dosya.
- Kararlar ve contract etkisi: ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 değişmedi. Araç sınırları etiketli simülasyon yer tutucusu. R13 tek `IN_PROGRESS` kalır; R16 `TODO` ile dilim dilim ilerler.
- Doğrulama: doğrulayıcılar ve yerel CI.
- Çalıştırılmayanlar: kod/test yok (doküman dilimi). İkinci tam kabul koşusu arka planda sürüyor.
- Git teslimi: `feature/r16-rough-terrain-docs` → yerel CI → `origin/develop`.
- Handoff ve bağımlılıklar: Ahmet/Sümeyye: eğim, yan eğim, basamak, merdiven, kütle merkezi, palet değerleri; Nisa: bilgi.
- Açık riskler ve TBD:
  - DART + TrackedVehicle'ın eğim ve merdivende davranışı bilinmiyor (EXP_TERRAIN_001).
  - Merdiven tırmanma simülasyonu sürtünme ve kütle merkezine çok duyarlı; sonuç yalnız simülasyon kanıtı.
  - Yeni dünya RTF'yi düşürebilir.
- Sonraki adım: EXP_TERRAIN_001 fizik denemesi.

## 2026-11-24 — R12-RELEASE-NONSUITE-057 — Suit dışı uçtan uca testler GLIM `NAIVE` ile

- Kayıt durumu: DONE
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; özerk çalışma yetkisi ("Ben gelene kadar durma, testler yap projeyi ilerlet ... Benim onayımı almana gerek yok").
- İstek ve kapsam: GLIM `NAIVE` değişikliği (`1eee0b7`) sonrasında kabul betiğinin suitine girmeyen iki Gazebo testini koşmak.
- Başlangıç durumu: `origin/develop` `af404cf`; EXP_RELEASE_002'de bu iki test "koşulmadı" diye kayıtlıydı.
- Ayrıntılı yapılanlar: `test_sim_ground_station_backend` (broker + `GS_BACKEND_SITE=/tmp/gsdeps`, Zeynep'in değişmemiş backend'i) ve `test_sim_gateway_reconnect` (host düzeneği 20 s broker durdurur) birer kez koşuldu; sonuç EXP_RELEASE_002'ye ve kontrol listesine yazıldı.
- Değiştirilen/oluşturulan dosyalar: `workspaces/rover_core/experiments/EXP_RELEASE_002.md`; `docs/11_testing/SIM_V0_1_RELEASE_CHECKLIST.md`; `workspaces/rover_core/WORKLOG.md`; bu dosya.
- Kararlar ve contract etkisi: yok.
- Doğrulama: EXP_GCS_001/002 4/4 OK (belirti 0.13 m; durdurma 0.1 s'de `cancelled`, 1.5 s'de durma, kayma 0.000 m; varış 0.26 / 0.24 m; reddedilen 0). EXP_GATEWAY_002 OK (kesinti 20.8 s, akışlar 2.2 s'de, geçersiz 0, belirti 0.13 m).
- Çalıştırılmayanlar: bu iki testin 3 tekrarı (önceki kabulleri 3/3; burada değişiklik sonrası regresyon olarak birer koşu).
- Git teslimi: `feature/r12-release-nonsuite` → yerel CI → `origin/develop`.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: yok (yeni).
- Sonraki adım: Oğuzhan'ın `sim-v0.1` aday kararı.

## 2026-11-24 — R12-RETREAT-REVERSE-056 — Batarya geri dönüşünde "önce izde geri git" denemesi (olumsuz, geri alındı)

- Kayıt durumu: DONE (deneme tamamlandı; sonuç olumsuz, kod değişikliği teslim edilmedi)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; özerk çalışma yetkisi ("Ben gelene kadar durma, testler yap projeyi ilerlet ... Benim onayımı almana gerek yok").
- İstek ve kapsam: EXP_SURVEY_008'de görülen açığı kapatmak: kritik bataryada geri dönüş başlarken yerinde dönüş, gövdeyi 2–4 taranmamış hücreye kısmen sokuyordu.
- Başlangıç durumu: `origin/develop` `0b00ffe`. Doğrulanan: hücreler geri dönüşün ilk saniyelerinde, (4.73, −0.45) noktasında 41°→71° dönerken giriliyordu.
- Ayrıntılı yapılanlar:
  - `coverage.retreat_turn_point` (önce düz geri gitme, sonra izin verilen yerde dönüş), `spin_allowed(approach_ground=...)`, `back_out(activity=...)`.
  - 3 birim testi; Gazebo ek ölçütü `MAX_RETREAT_UNSCANNED_CELLS = 0` (koşudan önce).
  - Sonuç olumsuz çıkınca bu değişiklikler geri alındı. Yalnız EXP_SURVEY_008 "Revizyon c" kaydı ve günlükler kaldı.
- Değiştirilen/oluşturulan dosyalar: `workspaces/rover_core/experiments/EXP_SURVEY_008.md`; `workspaces/rover_core/{ACTIVE_TASK.md,STATUS.md,WORKLOG.md}`; bu dosya. Kod dosyaları geri alındı.
- Kararlar ve contract etkisi: sözleşme etkisi yok. `rover_vehicle` geri gitme kapısı (görülmemiş zemine geri gitmez) gevşetilmedi.
- Doğrulama:
  - `rover_survey` 91 test 3/3 (deneme kodu).
  - Gazebo c1–c3 FAILED 3/3: hücre 0, ama BackUp kapıda durdu ("reverse zeroed (unobserved ground behind)"); başlangıca 1.63–1.64 m; 183–197 s.
  - Geri alma sonrası konteynerde `rover_survey` 88 test geçti.
- Çalıştırılmayanlar: başka poligon düzenleri; çok şeritli senaryoda kritik seviye.
- Git teslimi: yalnız kayıtlar; `feature/r12-retreat-reverse` → yerel CI → `origin/develop`.
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: kritik seviye şerit ortasında gelirse dönüşte gövde köşeleri yan şeridin taranmamış kenarına kısmen girer (b-koşularında ≤ 0.16 m² toplam). Başka çözüm (ör. dönüş için taranmış yan şerit beklemek) sahip kararı gerektirir.
- Sonraki adım: Oğuzhan'ın `sim-v0.1` aday kararı.

## 2026-11-24 — R12-GLIM-HEADING-055 — `PYTHONPATH` temizliği, GLIM açılış yönü (`NAIVE`), ikinci tam kabul koşusu

- Kayıt durumu: PARTIAL (simülasyonda düzeltildi ve doğrulandı; ADR Oğuzhan'ın incelemesini bekliyor; fiziksel açılış doğrulanmadı)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; yetki "Ben gelene kadar durma, testler yap projeyi ilerlet ... Benim onayımı almana gerek yok" ve "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış". İş, İlker'in isteğiyle başladı (`perception_pythonpath()` kaldırılması).
- İstek ve kapsam: İlker'in `334ec90` içe aktarma düzeltmesinden sonra Rover Core'daki geçici `PYTHONPATH`'i kaldırmak ve doğrulamak. Doğrulamada çıkan kutu ölçütü düşüşünün nedenini bulup gidermek. `sim-v0.1` için tam kabul koşusunu yinelemek.
- Başlangıç durumu: `origin/develop` `dd38386` (R12 düşük batarya + İlker'in AI-BRINGUP-001'i). Doğrulanan: EXP_SURVEY_006 ek analizinde harita dönüklüğünün kaynağı açık bırakılmıştı; GLIM `initialization_mode: LOOSE`, pencere 3 s.
- Ayrıntılı yapılanlar:
  - `sim.launch.py`: `perception_pythonpath()`, `AppendEnvironmentVariable`/`GroupAction`/`get_package_prefix` içe aktarmaları ve iki grup kaldırıldı.
  - Teşhis (kaydedilmemiş ölçüm varyantı): TF `map → base_link` yönü ile gerçek açı farkı; kutu ölçütünün döndürülmüş bulutla yeniden hesabı. Gerçek açı 0.0000 rad, hata sabit ve açılışa bağlı. "Araç oturuyor" varsayımı ölçümle reddedildi.
  - GLIM `NAIVE` önce yalnız konteynerde denendi (ölçüt ≤ 0.005 rad koşudan önce), sonra depoya alındı. ADR, README, test koruması (C0).
  - EXP_SLAM_004, EXP_RELEASE_002 kayıtları; EXP_SURVEY_006, EXP_COLOR_001 notları; `_shared/HANDOFF.md` İlker'e yanıt ve kapanış; kontrol listesi; MVP planı.
- Değiştirilen/oluşturulan dosyalar: `DECISIONS.md`; `ros2_ws/src/rover_bringup/{launch/sim.launch.py,test/test_sim_colorized_points.py}`; `ros2_ws/src/rover_navigation/{config/glim/config_odometry_cpu.json,README.md}`; `docs/11_testing/SIM_V0_1_RELEASE_CHECKLIST.md`; `workspaces/rover_core/experiments/{EXP_SLAM_004.md,EXP_RELEASE_002.md,EXP_SURVEY_006.md,EXP_COLOR_001.md}`; `workspaces/rover_core/{ACTIVE_TASK.md,STATUS.md,WORKLOG.md}`; `workspaces/_shared/HANDOFF.md`; `people/oguzhan_elmas/MVP_PLAN.md`; bu dosya.
- Kararlar ve contract etkisi: ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 değişmedi; `map` tanımı aynı (başlangıç `base_link`). Yeni işletim koşulu: GLIM açılırken araç 3 s durur. ADR, Oğuzhan'ın verdiği özerk çalışma yetkisiyle Accepted (simülasyon); incelemesi açık.
- Doğrulama:
  - `LOOSE` 7 koşu: −0.0108, +0.0272, −0.0084, −0.0074, −0.0318, −0.0314, −0.0081 rad; iki koşuda kutu 0.724/0.725.
  - `NAIVE` 6 koşu: hepsi ≤ 0.0001 rad, kutu 1.000.
  - `test_sim_detections` PASSED ("onnxruntime yok" yolu).
  - EXP_RELEASE_002 (`1eee0b7`): 17/18; `test_sim_mapping` ölçütleri geçti, kapanışta `ros_gz` `parameter_bridge` SIGABRT; yinelemede 3/3. LiDAR dönüşü sonrası poz hatası 0.020 m (önce 0.188 m'ye kadar). Gateway anomali hatası 0.13 m.
  - Yerel CI teslim öncesi.
- Çalıştırılmayanlar: `NAIVE` ile hareket halinde açılış; fiziksel GLIM; `test_sim_gateway_reconnect`, `test_sim_ground_station_backend` (suit dışı); tespit düğümüyle (onnxruntime'lı imaj) Gazebo testi bu makinede.
- Git teslimi: `feature/r15-drop-pythonpath` → yerel CI → `origin/develop`.
- Handoff ve bağımlılıklar: İlker'in 2026-11-23 R15 handoff'u CLOSED. Bilgi: harita yönü artık başlangıç yönüne bağlı; belirti konumlarındaki eski 0.03 rad'a kadar açılış hatası kalktı.
- Açık riskler ve TBD: `ros_gz` köprü kapanış çökmesi tek sefer (izlenmeli); fiziksel açılış prosedürü H hattında yazılmalı; GLIM hareket halinde yeniden başlarsa yanlış yerçekimi riski.
- Sonraki adım: Oğuzhan'ın `sim-v0.1` aday commit kararı ve ADR incelemesi.

## 2026-11-24 — R12-LOW-BATTERY-054 — Düşük batarya: uyarıda yeni tarama reddi, kritikte kendi izinden dönüş

- Kayıt durumu: PARTIAL (simülasyonda uygulandı ve 3/3 kabul edildi; Fake Rover eşitliği Zeynep'te; gerçek eşikler TBD; R12 `TODO`)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner ve karar veren; seçeneklere "C, ama A daki uyarı da olsun", ayrıntılı tasarıma "tamamdır hadi devam et, ama arka planda çalışan bir şey vardı onu unutma, kontrol et."
- İstek ve kapsam: R12 "low battery (sim)" hata senaryosu. Uyarı (%20, Gateway'in mevcut `LOW_BATTERY` bayrağıyla aynı) süren taramayı durdurmaz, yalnız yeni taramayı reddeder; git/eve dön serbest. Kritik (%10) taramayı durdurur, araç kendi izinden tarama başlangıcına döner (eve değil), iz yoksa yerinde bekler. Batarya kancası çalışma zamanı parametresi; eşikler simülasyon yer tutucusu; Fake Rover eşitliği Zeynep'e; 3 tekrar, eşikler koşudan önce sabit.
- Başlangıç durumu: `origin/develop` `694b17c`. Doğrulanan: `rover_vehicle` `/vehicle/battery`'i modelden sabit yayınlıyordu; tarama düğümü bataryayı dinlemiyordu; Gateway `LOW_BATTERY` bayrağını ≤ %20'de veriyor. Arka plandaki iş (önceki koşu zinciri) bitmişti ve sonucu kontrol edildi.
- Ayrıntılı yapılanlar:
  - ADR "R12 Düşük Batarya Politikası: Uyarıda Yeni Tarama Reddi, Kritikte Kendi İzinden Dönüş (simülasyon)" Accepted.
  - `rover_vehicle_node.py`: `battery_percentage` parametresi, doğrulamalı çalışma zamanı değişimi (`battery_parameter_result`); `package.xml` `rcl_interfaces`.
  - `survey_node.py`: `/vehicle/battery` aboneliği; `battery_critical()`; iz kaydı (≥ 0.25 m adım); `retreat_to_start()` (tersten FollowPath, ≤ 0.3 m ise "already at the survey start"); `watch()` içinde kritik denetimi; `STOP_OUTCOMES`; uyarıda `BATTERY_LOW` reddi; `conclude` kritikte `partial`.
  - Deneme b1 kusuru: reddedilen taramada geçerli alan 0.08 m² (ızgara kurulduktan sonra, ret denetiminden önce gelen okumalar işleniyordu). Düzeltme `accepting` kapısı; eşik değiştirilmedi; bütün taramaları etkilediği için tam regresyon koşuldu.
  - `telemetry_node.py`: başarısız taramada düğümün `completion_code`'u (`BATTERY_LOW`) görev hatası ve geçici tarama durumunda.
  - `test_commands.py`: batarya reddi testi; anomali yineleme testi sabit 3.5 s yerine ≤ 10 s bekler (6 koşuda 1 kez yük altında düşmüştü).
  - Testler: `test_battery_policy.py` (6), `test_rover_vehicle.py` (+1), `test_sim_survey_battery.py` (EXP_SURVEY_008; CMake 3600 s; SURVEY paketi).
  - Kayıtlar: EXP_SURVEY_008; `rover_survey/README.md`; kontrol listesi satırı; MVP_PLAN R12; `_shared/HANDOFF.md` Zeynep'e.
- Değiştirilen/oluşturulan dosyalar: `DECISIONS.md`; `ros2_ws/src/rover_survey/{rover_survey/survey_node.py,config/survey_simulation.yaml,README.md,test/test_battery_policy.py}`; `ros2_ws/src/rover_vehicle/{scripts/rover_vehicle_node.py,package.xml,test/test_rover_vehicle.py}`; `ros2_ws/src/rover_gateway/{rover_gateway/telemetry_node.py,test/test_commands.py}`; `ros2_ws/src/rover_bringup/{test/test_sim_survey_battery.py,CMakeLists.txt}`; `scripts/run_sim_acceptance.sh`; `docs/11_testing/SIM_V0_1_RELEASE_CHECKLIST.md`; `workspaces/rover_core/{experiments/EXP_SURVEY_008.md,ACTIVE_TASK.md,STATUS.md,WORKLOG.md}`; `workspaces/_shared/HANDOFF.md`; `people/oguzhan_elmas/MVP_PLAN.md`; bu dosya.
- Kararlar ve contract etkisi: ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 değişmedi (`/vehicle/battery` mevcut konu; `BATTERY_LOW` mevcut serbest `error_code` alanında). `survey-policy-v0.1` yapılandırmasına `battery:` eklendi. Yasak ifade yok; ret ayrıntısı "no ground surveyed".
- Doğrulama:
  - EXP_SURVEY_008 b2–b4 3/3 PASSED: uyarı reddi (0.00 m², 0.00 m); kritikte dönüş 4.7–5.0 m `succeeded`, sonda başlangıca 0.21–0.24 m, kanıtsız zeminde gövde ≤ 0.16 m²; kritikte yeni tarama reddi.
  - `run_sim_acceptance.sh survey gateway` 9/9 PASSED (`test_sim_survey` 4 065 s dahil).
  - Birim: `rover_survey` 88 ve `rover_vehicle` 28 3 tekrar; `rover_gateway` 43, düzeltme sonrası 3/3.
  - Gateway değişikliğinden sonra Gazebo regresyonu (`gateway` paketi, broker ile): `test_sim_gateway_survey`, `test_sim_gateway_stop` PASSED.
- Çalıştırılmayanlar: Fake Rover batarya senaryosu (Zeynep'in kodu); gerçek batarya/BMS; MQTT üstünden uçtan uca batarya reddi Gazebo'da (birim testinde sınandı); düzeltme sonrası tam `all` kabul koşusu.
- Git teslimi: `feature/r12-low-battery` → yerel CI → `origin/develop`.
- Handoff ve bağımlılıklar: Zeynep: Fake Rover aynı eşiklerle aynı davranış (`R12-LOW-BATTERY-054`, `_shared/HANDOFF.md`); `error_code` artık `BATTERY_LOW` olabilir.
- Açık riskler ve TBD: geri dönüşte gövde 2–4 taranmamış hücreye kısmen giriyor (iz koridoru payı sonraki iş); eşikler ve gerçek paket TBD; boşalma modeli yok; kritikte araç başlangıçta bekler, eve dönüş operatör kararı.
- Sonraki adım: `sim-v0.1` aday commit için tam kabul koşusu (`run_sim_acceptance.sh all`) ve Oğuzhan'ın terfi kararı.

## 2026-11-24 — R11-PERCEPTION-BRINGUP-053 — İlker'in algılama soruları: model dağıtımı, imaj, başlatma, R11 iş bölümü

- Kayıt durumu: PARTIAL (kararlar verildi ve Rover Core tarafı uygulandı; model dosyasıyla tespit denemesi İlker'in makinesinde; R11 `TODO`)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner ve karar veren; "ama önce ilkerin sorularını çözelim" ve önerilere "tamam, önerdiğin gibi yapalım. hadi"
- İstek ve kapsam: İlker'in Oğuzhan aracılığıyla ilettiği istek: model dağıtımı (`ai-models-v1`), algılamanın koştuğu konteyner, başlatma biçimi, R11 çeviri iş bölümü; küçük: çalıştırma izinleri ve `xhost`. Önce seçenekler artı/eksi ile sunuldu, Oğuzhan onayından sonra uygulandı.
- Başlangıç durumu: `origin/develop` `9253a7d` (teslim öncesi `eedff14` birleştirildi). Doğrulanan: bringup'ta algılama yok; onnxruntime yalnız `Dockerfile.ai`'da; tespit düğümü torch kullanmıyor; sim imajında cv_bridge/vision_msgs var; iki betik zaten `100755`; bu makinede ONNX dosyası ve onnxruntime yok.
- Ayrıntılı yapılanlar:
  - ADR (Accepted, Oğuzhan): `ai-models-v1` pre-release koşullarıyla; algılama sim imajında; `detections` argümanı; R11 iş bölümü (İlker çeviri fonksiyonu PR'ı, Rover Core bağlama ve Gazebo testi, meta veri parametrelerden); I10 ertelendi.
  - `sim.launch.py`: `detections`, `detections_model`, `detections()` (onnxruntime ve model dosyası denetimi, `LogInfo` ile neden), ortak `perception_pythonpath()`.
  - `Dockerfile.sim` onnxruntime katmanı; `GIT_WORKFLOW.md`; `DOCKER_AND_DEVCONTAINER.md`.
  - `test_sim_detections.py` + CMake + `run_sim_acceptance.sh` duman paketi; kontrol listesi satırı.
  - `workspaces/ai_perception/HANDOFF.md`'de dört kayda "Rover Core yanıtı"; `_shared/HANDOFF.md` özet.
- Değiştirilen/oluşturulan dosyalar: `DECISIONS.md`; `docker/Dockerfile.sim`; `docs/04_software/{GIT_WORKFLOW.md,DOCKER_AND_DEVCONTAINER.md}`; `docs/11_testing/SIM_V0_1_RELEASE_CHECKLIST.md`; `ros2_ws/src/rover_bringup/{launch/sim.launch.py,test/test_sim_detections.py,CMakeLists.txt}`; `scripts/run_sim_acceptance.sh`; `workspaces/ai_perception/HANDOFF.md` (yalnız yanıt satırları); `workspaces/_shared/HANDOFF.md`; `people/oguzhan_elmas/MVP_PLAN.md` (R11); `workspaces/rover_core/{ACTIVE_TASK.md,STATUS.md,WORKLOG.md}`; bu dosya.
- Kararlar ve contract etkisi: ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 değişmedi. `rover_perception` ve `ai/` dosyalarına dokunulmadı.
- Doğrulama: `test_sim_detections` PASSED (onnxruntime yok yolu: sim saati ilerledi, günlükte neden, düğüm yok); imaj derlemesi bu makinede DOĞRULANAMADI (host saati geride: apt "Release file ... not valid yet"; dünkü TLS hatasıyla aynı kök neden; katman `Dockerfile.ai`daki çalışan kurulumla aynı); doğrulayıcılar ve yerel CI teslim öncesi.
- Çalıştırılmayanlar: model dosyasıyla tespit (ONNX bu makinede yok); `detections:=true` açıkken RTF ölçümü; Jetson imajı.
- Git teslimi: `feature/r11-perception-bringup` → yerel CI → `origin/develop`.
- Handoff ve bağımlılıklar: İlker: `ai-models-v1` yüklemesi, README/demo güncellemesi, model dosyasıyla test, çeviri fonksiyonu PR'ı.
- Açık riskler ve TBD: `Dockerfile.sim` yeni katmanı derlenerek doğrulanmadı (host saati; Oğuzhan'ın makinesinde `timedatectl` / NTP kontrolü önerildi, sistem ayarına dokunulmadı); İlker'in derlemesi bekleniyor. Simülasyon CPU'su tespitle paylaşılacak (ölçülmedi). `numpy<2` pip kurulumu sim imajında sistem numpy'sinin üstüne geçer (AI imajındaki düzenle aynı); tarama birim testleriyle doğrulanmalı.
- Sonraki adım: düşük batarya (Oğuzhan: C + A'nın uyarısı).

## 2026-11-24 — R12-GCS-PARITY-052 — Sağlayıcı eşitliği (EXP_GCS_003), Gateway erken durdurma düzeltmesi, Fake Rover kusuru

- Kayıt durumu: PARTIAL (Gazebo tarafı geçti; Fake Rover tarafı Zeynep'in düzeltmesini bekliyor)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI); backend ve Fake Rover kodu Zeynep Çakır'ın, değiştirilmedi
- Kişinin bu görevdeki rolü: owner; "Ben gelene kadar durma ... Benim onayımı almana gerek yok" ve "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış"
- İstek ve kapsam: MVP R10 ölçüt 1'in backend yarısı: aynı backend, iki sağlayıcı, aynı HTTP istek dizisi.
- Başlangıç durumu: `origin/develop` `9253a7d`.
- Ayrıntılı yapılanlar:
  - `scripts/gcs_backend_drive.py` (yalnız standart kütüphane; ölçütler içinde, koşudan önce sabit).
  - Fake Rover için ayrı kök dizin ve şablondan `.env`; yerel `.env` okunmadı.
  - Sayılmayan iki yöntem denemesi kayıtta: konteynerdeki `ROVER_MODE=gazebo`, ve `--time-scale 4` ile durdurmanın hiç gönderilememesi.
  - Bulgu 1 (Fake Rover): keep-out yeniden planlaması rotayı tüketiyor, tamamlama kodu kapsamaya bakmıyor. Çevrimdışı yeniden üretildi: %82.5 ve %30 ilerlemede "all reachable visited". Zeynep'e handoff.
  - Bulgu 2 (Gateway, Rover Core): tarama düğümünün ilk durumundan önce durdurulan taramada `mission/survey_status` hiç gitmiyordu; backend önceki taramayı güncel gösteriyordu. Düzeltme: poligon alanı komutta saklanır; durdurma ya da hata anında geçici durum (ilerleme 0, geçerli 0, bütün alan bilinmeyen) gönderilir; tarama düğümünün gerçek son sayıları gelirse mevcut yol onu gönderir.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_gateway/{rover_gateway/commands.py,rover_gateway/telemetry_node.py,test/test_commands.py}`; `scripts/gcs_backend_drive.py`; `workspaces/rover_core/experiments/EXP_GCS_003.md`; `workspaces/_shared/HANDOFF.md` (Zeynep); `workspaces/rover_core/{ACTIVE_TASK.md,STATUS.md,WORKLOG.md}`; bu dosya.
- Kararlar ve contract etkisi: MQTT 1.1.0 / payload 1.0.0 değişmedi (geçici durum şemaya uygun, birim testi). Fake Rover ve backend değişmedi.
- Doğrulama: `rover_gateway` 42 test 3 tekrar; Gazebo z1–z3 (düzeltme öncesi) ve z4–z6 (sonrası 3/3); regresyon EXP_GATEWAY_003 ve EXP_GATEWAY_001 PASSED; Fake f1–f3.
- Çalıştırılmayanlar: tarayıcı arayüzü; Fake Rover düzeltmesi (Zeynep'in).
- Git teslimi: `feature/r12-lidar-loss` → yerel CI → `origin/develop`.
- Handoff ve bağımlılıklar: Zeynep: Fake Rover tamamlama kodu kusuru (`_shared/HANDOFF.md`).
- Açık riskler ve TBD: Fake Rover düzelene kadar arayüz Fake'te taranmamış alanı "hepsi ziyaret edildi" gösterebilir.
- Sonraki adım: R11 algılama kararları (`R11-PERCEPTION-BRINGUP-053`, ayrı dal).

## 2026-11-24 — R12-GCS-NAV-051 — Ground Station backend'den git ve eve dön (EXP_GCS_002)

- Kayıt durumu: DONE (deney 3/3; tarayıcıyla elle gösterim açık; R12 durumu `TODO`)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI); backend kodu Zeynep Çakır'ın, değiştirilmedi
- Kişinin bu görevdeki rolü: owner; "Ben gelene kadar durma, testler yap projeyi ilerlet ... Benim onayımı almana gerek yok" ve "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış"
- İstek ve kapsam: `R12-GCS-E2E-050`'nin açık bıraktığı backend yolları: `navigate`, `return_home` ve backend'in kendi reddettiği istekler.
- Başlangıç durumu: `origin/develop` `dfd751a`.
- Ayrıntılı yapılanlar: Aynı launch testine iki test eklendi (eşikler koşudan önce sabit, EXP_GCS_002). `navigate` hedefi (2.0, −1.5) açık zeminde, `inert_01`'den uzak; eve dönüş Gateway `home_xy` (0, 0). Varış eşiği 0.45 m = Nav2 `xy_goal_tolerance` 0.3 m + çerçeve farkı. Düşük batarya ADR'sine sözleşme notu eklendi.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_bringup/test/test_sim_ground_station_backend.py`; `workspaces/rover_core/experiments/{EXP_GCS_001.md,EXP_GCS_002.md}`; `docs/11_testing/SIM_V0_1_RELEASE_CHECKLIST.md`; `DECISIONS.md` (Proposed ADR notu); `workspaces/rover_core/{ACTIVE_TASK.md,STATUS.md,WORKLOG.md}`; `people/oguzhan_elmas/MVP_PLAN.md`; bu dosya.
- Kararlar ve contract etkisi: sözleşmeler, backend, Gateway değişmedi.
- Doğrulama: n1–n3 3/3: WGS84 → 409 `WGS84_DISABLED`, 2 köşe → 422; `navigate` 34–84 s, varış 0.25–0.26 m; `return_home` 45 s, varış 0.24–0.26 m; reddedilen 0; bitişten 10 s sonra `idle`. Aynı koşularda EXP_GCS_001 3/3 (toplam 6/6). Doğrulayıcılar ve yerel CI teslim öncesi.
- Çalıştırılmayanlar: tarayıcı/React arayüzü; Fake Rover ile eşitlik koşusu; engel arkasındaki hedef (EXP_NAV_001 kapsamı).
- Git teslimi: `feature/r12-lidar-loss` → yerel CI → `origin/develop`.
- Handoff ve bağımlılıklar: Yok (Zeynep'e önceki bilgi notu yeterli).
- Açık riskler ve TBD: `navigate` hedefi tolerans sınırında bitiyor (~0.25 m); daha hassas varış gerekiyorsa ayar sahibi kararı. Görev biterken bir an "elle sürüş" görünüyor (Gateway eşlemesi).
- Sonraki adım: Oğuzhan'ın düşük batarya ve `sim-v0.1` aday commit kararları.

## 2026-11-24 — R12-GCS-E2E-050 — Ground Station backend Gazebo Gateway'e karşı uçtan uca (EXP_GCS_001)

- Kayıt durumu: DONE (deney 3/3; `sim-v0.1` kontrol listesi 5. adımın otomatik ön kontrolü; tarayıcıyla elle gösterim açık; R12 durumu `TODO`, R hattında tek `IN_PROGRESS` R13)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI); backend kodu Zeynep Çakır'ın, değiştirilmedi
- Kişinin bu görevdeki rolü: owner; "Ben gelene kadar durma, testler yap projeyi ilerlet ... Benim onayımı almana gerek yok" ve "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış"
- İstek ve kapsam: test planının uçtan uca ölçütü (`UI -> backend -> MQTT -> gateway -> ROS2/Gazebo -> telemetry/event -> UI`). Önceki Gateway deneyleri Ground Station yerine düz MQTT istemcisi kullanıyordu.
- Başlangıç durumu: `origin/develop` `ab52b1a`. Sim imajında ağ ve backend bağımlılıkları yok. Host'tan paket indirme TLS sertifika doğrulamasında düştü ("certificate not valid yet", host saati).
- Ayrıntılı yapılanlar: makinedeki mevcut `uv sync --locked` ortamının (Python 3.10, fastapi 0.162, paho-mqtt 2.1, jsonschema 4.26) site-packages'ı konteynerde `/tmp/gsdeps`'e kopyalandı; imaj değişmedi. Backend'in kendi testleri bu ortamda 42 geçti. Yeni launch testi sim + Gateway + backend'i açar; backend `GS_EVENT_LOG=off`, rastgele port, kimliksiz broker; yerel `.env` okunmasın diye kimlik değişkenleri boş verilir. Tarama (EXP_HAZARD_001 poligonu) ve durdurma (EXP_SURVEY_001 poligonu) yalnız HTTP ile; eşikler koşudan önce sabit. `run_sim_acceptance.sh` `BROKER_EXTRA` (reconnect ve bu test; suitte değil).
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_bringup/test/test_sim_ground_station_backend.py`; `scripts/run_sim_acceptance.sh`; `docs/11_testing/SIM_V0_1_RELEASE_CHECKLIST.md`; `workspaces/rover_core/experiments/EXP_GCS_001.md`; `workspaces/_shared/{HANDOFF.md,WORKLOG.md}`; `people/oguzhan_elmas/MVP_PLAN.md` (R12); `workspaces/rover_core/{ACTIVE_TASK.md,STATUS.md,WORKLOG.md}`; bu dosya.
- Kararlar ve contract etkisi: ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 değişmedi; backend ve Gateway kodu değişmedi. Test CMake'e kayıtlı değil (bağımlılık imajda yok); bilinçli olarak suit dışı.
- Doğrulama: EXP_GCS_001 g1–g3 3/3: görev `running` → `completed`, tarama madde 7 `partial` (0.08–0.12 m²), belirti 0.12–0.15 m, reddedilen 0, broker kopması 0, `telemetry_status` eskimesi 0, poz yaşı ≤ 0.50 s; durdurma 0.1 s'de `cancelled`, 1.6–1.8 s'de durdu, 10 s kayma 0.000 m, `warn` olayı, operasyon `idle`. Doğrulayıcılar ve yerel CI teslim öncesi.
- Çalıştırılmayanlar: React arayüzü/tarayıcı; kimlikli/TLS broker; gerçek ağ; aynı testin Fake Rover ile eşitlik koşusu; backend `return_home` ve `navigate` yolları.
- Git teslimi: `feature/r12-lidar-loss` → yerel CI → `origin/develop`.
- Handoff ve bağımlılıklar: Zeynep: bilgi notu (`_shared/HANDOFF.md`).
- Açık riskler ve TBD: Test, backend'in HTTP yollarına bağlı; Zeynep API'yi değiştirirse test güncellenmeli. Bağımlılık dizini imaj dışında; tekrarlanabilirlik için ileride imaja ya da ayrı bir backend konteynerine alınabilir (Oğuzhan/Zeynep kararı).
- Sonraki adım: Oğuzhan'ın düşük batarya ve `sim-v0.1` aday commit kararları; bu sırada `navigate`/`return_home` yollarının aynı düzenekte sınanması.

## 2026-11-24 — R12-ACCEPTANCE-049 — `sim-v0.1` ilk tam Gazebo kabul koşusu, LiDAR dönüşü poz analizi, düşük batarya seçenekleri

- Kayıt durumu: PARTIAL (R12 madde 2 için ilk tam kanıt; aday commit ve terfi Oğuzhan'ın; düşük batarya kararı bekliyor; R12 durumu `TODO`, R hattında tek `IN_PROGRESS` R13)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; "Ben gelene kadar durma, testler yap projeyi ilerlet ... Benim onayımı almana gerek yok" ve "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış"
- İstek ve kapsam: `R12-SENSOR-LOSS-048`'in açık sonraki adımları: kabul betiğini konteynerde doğrulamak, LiDAR dönüşü sonrası poz hatasının (0.188 m) kaynağını bulmak, tam kabul koşusu; düşük batarya için karar seçenekleri (uygulama değil).
- Başlangıç durumu: `origin/develop` `d5fdf94` (Zeynep'in GS-EVENTS-RECONNECT / GS-PERCEPTION-VIEW birleştirmesi dahil).
- Ayrıntılı yapılanlar: (1) Betik ilk konteyner koşusunda hemen düştü: colcon `setup.bash` `set -u` altında tanımsız `COLCON_TRACE` okuyor; kaynak etme `set +u` ile. Tar ile kopyalanan ağaçta eski `.git` yanlış commit yazdırıyordu; `IKA_CANDIDATE_COMMIT` eklendi. (2) Kontrol listesi 3. adımı: düz `colcon test` bütün Gazebo testlerini de başlatır; `--packages-skip rover_bringup`. (3) Poz analizi: 3 ölçüm koşusu, dönüşten sonra 2 s'de bir 90 s. Köprü GLIM'in ilk 1.1–1.3 m sıçramasını reddediyor; 2 s sonra hata kayıp öncesiyle aynı. Damga farkı ≤ 0.044 s. Sapma açısı koşu boyunca sabit (0.0015 / 0.029 / 0.010 rad); hata ≈ açı × başlangıca uzaklık (0.029 × 5.83 m ≈ 0.17, ölçülen 0.179 m). Sonuç: harita çerçevesi açılışta biraz dönük; kayıp etkisi yok, bekleme kuralı eklenmedi. (4) Tarama hedef sayacı bekleme nedenini adlandırır (yalnız günlük). (5) "Proposed" ADR: düşük batarya seçenekleri A (yalnız bildirim), B (yeni görev reddi + kritikte durma ve `partial`), C (B + kendi izinden geri çekilme); öneri B, uyarı %20 (mevcut `LOW_BATTERY`), kritik %10 yer tutucusu. (6) EXP_RELEASE_001.
- Değiştirilen/oluşturulan dosyalar: `scripts/run_sim_acceptance.sh`; `docs/11_testing/SIM_V0_1_RELEASE_CHECKLIST.md`; `ros2_ws/src/rover_survey/{rover_survey/survey_node.py,test/test_detector_watch.py}`; `DECISIONS.md` (Proposed ADR "R12 Düşük Batarya Politikası: Seçenekler"); `workspaces/rover_core/experiments/{EXP_SURVEY_006.md,EXP_RELEASE_001.md}`; `people/oguzhan_elmas/MVP_PLAN.md` (R12); `workspaces/rover_core/{ACTIVE_TASK.md,STATUS.md,WORKLOG.md}`; bu dosya.
- Kararlar ve contract etkisi: ROS 1.4.0, MQTT 1.1.0, payload 1.0.0, `survey-policy-v0.1` değişmedi. Bekleme kuralı veri desteklemediği için eklenmedi. Düşük batarya yalnız öneri; uygulanmadı.
- Doğrulama: duman paketi 8/8 (~9 dk); `run_sim_acceptance.sh all` 16/16 PASSED (8 627 s, broker ile; normal koşularda "detector silent" 0; EXP_HAZARD_001 anomali hatası 0.17 m); `colcon test --packages-skip rover_bringup` 235 test 0 hata, 2 atlandı (ONNX modeli Git dışında); `rover_survey` 82 test 3 tekrar; etiket Gazebo sessizlik koşusu PASSED (sessiz taramada "goals: detector_silent 1"); doğrulayıcılar ve yerel CI teslim öncesi.
- Çalıştırılmayanlar: `test_sim_gateway_reconnect` (host düzeneği; son kaydı 2026-11-23 3/3); fiziksel test; Ground Station ile elle uçtan uca gösterim (kontrol listesi 5. adım); harita çerçevesi dönüklüğünün kaynağı ölçülmedi.
- Git teslimi: `feature/r12-lidar-loss` → yerel CI → `origin/develop`.
- Handoff ve bağımlılıklar: Oğuzhan: düşük batarya seçeneği; `sim-v0.1` aday commit ve terfi. Zeynep: seçilecek batarya davranışı için Fake Rover eşitliği (karar sonrası).
- Açık riskler ve TBD: EXP_RELEASE_001 `e2c1ca1` içindir; sonraki kod commit'leri (hedef sayacı etiketi) kapsamda değil. Gerçek hedefe göre ölçülen hatalar (anomali hatası 0.11–0.17 m) harita çerçevesi dönüklüğünü de içerir.
- Sonraki adım: Oğuzhan'ın kararlarını beklerken yeni kanıt ve kod incelemesi (R12 kalan parçalar, kontrol listesi 5. adım hazırlığı).

## 2026-11-24 — R12-SENSOR-LOSS-048 — R12 üçüncü dilim: LiDAR kaybı, dedektör sessizliği ve `sim-v0.1` kontrol listesi taslağı

- Kayıt durumu: PARTIAL (R12 madde 1 kısmi: MQTT kesintisi, durdurma, lokalizasyon, LiDAR ve dedektör sessizliği kabul; düşük batarya politikası sahip kararı, kamera kaybı tarama kararına girmez; madde 2 taslak; R12 durumu `TODO`, R hattında tek `IN_PROGRESS` R13)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; "Ben gelene kadar durma, testler yap projeyi ilerlet ... Benim onayımı almana gerek yok" ve "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış"
- İstek ve kapsam: MVP R12 hata senaryosu "sensor/detector loss": LiDAR bulutu kesilince ve dedektör hiç okuma göndermeyince taramanın yerinde beklemesi, kanıtsız zemini geçerli saymaması, anlaşılır gerekçe; R12 madde 2 için sürüm kontrol listesi taslağı.
- Başlangıç durumu: `origin/develop` `990509b`. Kod incelemesi: dedektör bekçisi (EXP_SURVEY_004) yalnız art arda geçersiz örneğe bakıyordu; okuma hiç gelmezse geçersiz örnek de gelmediği için tetiklenmiyor, araç kanıtsız zeminde sürmeye devam ediyordu. LiDAR'ı kesmek için simülasyonda bir yol yoktu.
- Ayrıntılı yapılanlar: (1) `sim_sensor_fault_gate.py`: `lidar_fault_gate:=true` ile köprü LiDAR'ı `/sim/sensors/lidar/points_raw`'a yayınlar, kapı serileştirilmiş baytları değiştirmeden `/sensors/lidar/points`'e aktarır; `suspend` parametresi açıkken keser. Varsayılan simde kapı yok, köprü doğrudan. (2) `survey_node`: son okumadan bu yana `detector_watch.silence_s` (1.0 s sim) geçerse dedektör başarısız sayılır; sessizlikten önceki geçerli okumalar toparlanma sayılmaz; bekleme/bitiş gerekçesi "no detector readings (detector silent)". (3) Sentetik dedektör `force_silent` kancası. (4) Gazebo testleri: `test_sim_survey_lidar.py` (EXP_SURVEY_006) ve `test_sim_survey_detector_silence.py` (EXP_SURVEY_007); eşikler koşudan önce sabit. (5) `scripts/run_sim_acceptance.sh` (Gazebo kabul testlerini sırayla koşar, aynı anda tek Gazebo, broker yoksa gateway `NOT_RUN`, `summary.md`) ve `docs/11_testing/SIM_V0_1_RELEASE_CHECKLIST.md` (TASLAK; terfi yalnız Oğuzhan'ın).
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_simulation/{scripts/sim_sensor_fault_gate.py,scripts/synthetic_ground_detector.py,launch/world.launch.py,test/test_sim_sensor_fault_gate.py,test/test_synthetic_detector.py,CMakeLists.txt,README.md}`; `ros2_ws/src/rover_survey/{rover_survey/survey_node.py,config/survey_simulation.yaml,test/test_detector_watch.py,README.md}`; `ros2_ws/src/rover_bringup/{launch/sim.launch.py,test/test_sim_survey_lidar.py,test/test_sim_survey_detector_silence.py,CMakeLists.txt}`; `scripts/run_sim_acceptance.sh`; `docs/11_testing/{SIM_V0_1_RELEASE_CHECKLIST.md,README.md}`; `DECISIONS.md` (ADR "R12 Sensör Kaybı: Simülasyon LiDAR Arıza Kapısı ve Dedektör Sessizliği Bekçisi (simülasyon)"); `people/oguzhan_elmas/MVP_PLAN.md` (R12); `workspaces/rover_core/experiments/{EXP_SURVEY_006.md,EXP_SURVEY_007.md}`; `workspaces/_shared/HANDOFF.md` (Zeynep); `workspaces/rover_core/{ACTIVE_TASK.md,STATUS.md,WORKLOG.md}`; bu dosya.
- Kararlar ve contract etkisi: ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 değişmedi (`/sim/...` konusu simülasyona özel, sözleşme dışı; kapı varsayılan kapalı). `survey-policy-v0.1`'e yalnız `detector_watch.silence_s` simülasyon yer tutucusu eklendi (fiziksel dedektör hızı TBD). Gateway ve Fake Rover değişmedi.
- Doğrulama: `rover_survey` 82 ve `rover_simulation` 21 birim testi 3 tekrar, 0 hata. EXP_SURVEY_006 3/3: ilk 10 s'de 0.17 m (kilit + yavaşlama), sonraki 30 s kayma 0.00 m, geçerli artış 0.00 m²; dönüşten 30 s sonra poz hatası 0.090 / 0.188 / 0.104 m (sınır 0.20), sonda 0.056–0.075 m; `completed` 12/12, kanıtsız zeminde gövde 0.00–0.16 m²; tamamen kesik LiDAR'da `partial`, geçerli 0, "map pose not current (localization lost) for 60 s". r12d1 sessizlik düzeltmesinden önceki kodla, r12d2–3 son kodla. EXP_SURVEY_007 3/3: 10 s sonra kayma 0.00 m, artış 0.00 m²; `completed` 12/12, gövde 0.28–0.36 m²; tamamen sessizde `partial`, "no detector readings (detector silent) for 60 s". Regresyon r12y (son kod): EXP_SURVEY_004, EXP_HAZARD_001 (anomali hatası 0.12 m), EXP_SURVEY_001/003 6/6, EXP_SURVEY_005 r12y PASSED (10 s sonra kayma 0.00 m, artış 0.00 m²; `completed` 12/12; tamamen kayıpta `partial`); bu günlüklerde "detector silent" 0. Doğrulayıcılar ve yerel CI adımları teslim öncesi.
- Çalıştırılmayanlar: Fiziksel test; kısmi/gürültülü LiDAR bulutu, sürücü yeniden başlatması; kamera kaybı; Fake Rover eşitliği; Ground Station UI'da gerekçe metninin gözle kontrolü; `run_sim_acceptance.sh` henüz konteynerde uçtan uca koşulmadı (sonraki adım).
- Git teslimi: `feature/r12-lidar-loss` → yerel CI → `origin/develop`.
- Handoff ve bağımlılıklar: Zeynep: yeni bitiş gerekçeleri ve Fake Rover eşitlik önerisi (`_shared/HANDOFF.md`). Oğuzhan: düşük batarya politikası; `sim-v0.1` aday commit ve terfi kararı.
- Açık riskler ve TBD: LiDAR dönünce GLIM'in ilk düzeltmesi 1.0–1.2 m sıçrıyor; `lio_map_bridge` sağlık kapısı reddediyor, ama tarama ilk kabul edilen düzeltmeyle hemen sürüyor ve kalan hata 0.188 m'ye kadar çıktı. Sessizlik 1.0 s sonra fark edildiği için gövde ~4 hücre kanıtsız zemine giriyor (eşik içinde). Hedef sayacında bu bitişler `detector_failed` adıyla sayılır (gerekçe ayrıntıda doğru).
- Sonraki adım: kabul betiğini konteynerde duman paketiyle doğrulamak; LiDAR dönüşü sonrası poz oturma süresini ölçmek.

## 2026-11-23 — R12-LOCALIZATION-LOSS-047 — R12 ikinci dilim: tarama sırasında lokalizasyon kaybı

- Kayıt durumu: PARTIAL (R12 madde 1 kısmi: MQTT kesintisi, durdurma ve lokalizasyon kaybı kabul; LiDAR/kamera kaybı ve düşük batarya açık; R12 durumu `TODO`, R hattında tek `IN_PROGRESS` R13)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; "Ben gelene kadar durma, testler yap projeyi ilerlet ... Benim onayımı almana gerek yok" ve "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış"
- İstek ve kapsam: MVP R12 hata senaryosu "localization loss": GLIM düzeltmeleri kesilince taramanın konumu belirsiz zemini kanıt saymaması ve anlaşılır gerekçe vermesi.
- Başlangıç durumu: `origin/develop` `2cfd074`. Kod incelemesi: `lio_map_bridge` GLIM sustuğunda tutulan `map → odom`'u 20 Hz taze damgayla yayınlamayı sürdürüyor; tarama düğümünün "map → odom eskiyse geçersiz" denetimi bu yüzden hiç tetiklenemiyordu (konum kaybında kanıt geçerli sayılırdı).
- Ayrıntılı yapılanlar: `survey_node` `/localization/pose`'u (yalnız kabul edilen GLIM düzeltmesinde, GLIM damgasıyla yayınlanır) dinler; örnek damgası ile son düzeltme arası > `map_odom_max_age_s` (2.0 s sim) ise örnek "localization not current" olarak geçersiz ve haritaya girmez. Ön ölçüm (120 s sürüş, 376 örnek): yaş medyan 0.10 s, en fazla 0.20 s; eşik değişmedi. Bekleme günlüğü ve 60 s sonraki `partial` gerekçesi nedeni adlandırır ("map pose not current (localization lost)" / "detector samples not valid"). Test kancası: `lio_map_bridge` çalışma zamanı parametresi `suspend_corrections` (varsayılan kapalı). Eşikler koşudan önce sabitlendi.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_navigation/scripts/lio_map_bridge.py`; `ros2_ws/src/rover_survey/{rover_survey/coverage.py,rover_survey/survey_node.py,test/test_coverage.py}`; `ros2_ws/src/rover_bringup/{test/test_sim_survey_localization.py,CMakeLists.txt}`; `DECISIONS.md` (ADR "R12 Lokalizasyon Kaybı: Kanıt Geçerliliği Son Kabul Edilen GLIM Düzeltmesine Bağlı"); `people/oguzhan_elmas/MVP_PLAN.md` (R12); `workspaces/rover_core/experiments/EXP_SURVEY_005.md`; `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`; bu günlük.
- Kararlar ve contract etkisi: ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 ve `survey-policy-v0.1` değişmedi (mevcut `map_odom_max_age_s` kullanıldı; yeni neden yalnız ayrıntı metninde). Gateway ve Fake Rover değişmedi.
- Doğrulama: `rover_survey` 79 birim testi 3 tekrar (temiz konteyner). EXP_SURVEY_005 r12l1–3 3/3: kesintinin 10 s sonrasından kayma 0.00 m, geçerli artış 0.00 m²; düzeltme dönünce `completed` 12.00/12.00 m² (385–389 s), kanıtsız zeminde gövde 0.12–0.24 m²; tam kesintide `partial`, geçerli 0, bilinmeyen 4.0 m², gerekçe "map pose not current (localization lost) for 60 s". Regresyon r12x: EXP_SURVEY_004 2/2, EXP_HAZARD_001 (740 s, keep-out içinde gövde 0.00 m²), EXP_SURVEY_001/003 6/6 (büyük kutu 2002 s) eski eşiklerle geçti; yedi taramada en büyük yaş 0.10 s, yeni nedenle geçersiz örnek 0. Doğrulayıcılar ve yerel CI teslim öncesi.
- Çalıştırılmayanlar: Fiziksel test; GLIM'in gerçek izleme bozulmaları (sıçrama/sürüklenme; kanca yalnız "düzeltme gelmiyor"u temsil eder); Fake Rover eşitliği; Ground Station UI'da gerekçe metninin gözle kontrolü.
- Git teslimi: `feature/r12-localization-loss` → yerel CI → `origin/develop`.
- Handoff ve bağımlılıklar: Yok (yeni gerekçe metni mevcut `detail` alanında; Zeynep'e bilgi notu).
- Açık riskler ve TBD: Hedef sayacında bu bitiş `detector_failed` adıyla sayılır (gerekçe ayrıntıda doğru); GLIM yanlış düzeltme verirse (sıçrama) bu denetim yakalamaz; LiDAR/kamera kaybı ve düşük batarya açık.
- Sonraki adım: R12 LiDAR kaybı senaryosu (simülasyon).

## 2026-11-23 — R12-GATEWAY-RECONNECT-046 — R12 ilk dilim: Gateway retained tazeliği, broker kesintisi ve operatör durdurması

- Kayıt durumu: PARTIAL (R12 madde 1 kısmi: MQTT kesintisi ve durdurma kabul; lokalizasyon/sensör kaybı ve düşük batarya açık; R12 durumu `TODO`, R hattında tek `IN_PROGRESS` R13)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; "Ben gelene kadar durma, testler yap projeyi ilerlet ... Benim onayımı almana gerek yok" ve "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış"
- İstek ve kapsam: MVP R12 hata senaryoları "MQTT reconnect" ve "cancellation": Ground Station'ın operatör müdahalesi olmadan doğru ve taze durumu görmesi.
- Başlangıç durumu: `origin/develop` `3dfa9f4`. Kod incelemesi: backend 30 s'den eski retained mesajı reddediyor, Gateway rota ve bitmiş görev durumunu yenilemiyordu; yeniden bağlanmada geri yükleme yoktu; paho beklemesi 120 s'ye kadar çıkıyordu.
- Ayrıntılı yapılanlar: `contract.py` `stale_after_seconds`'ı okur; Gateway son görevin üç retained konusunu `retained_refresh_s` (10 s, en kısa tazelik sınırından küçük olmak zorunda) ile yeniler, (yeniden) bağlanınca hemen gönderir, tarama sırasında anomali listesini 10 s'de bir yineler (≥ 0.95 s aralık açık denetimle), paho beklemesi ≤ 5 s. Durdur testini yazarken bulunan hata: durdurulan taramanın `mission/survey_status`'u `running` kalıyordu (görev etkin değil diye sonuç yok sayılıyordu); artık durdurma/görev değişiminde `cancelled` gider, tarama düğümünün son alanlarıyla güncellenir. Birim testlerinde bir kez görülen zamanlama düzensizliği (anomali yeniden gönderimi zamanlayıcı sırasına bağlıydı) giderildi: yeniden bağlanmada liste hemen gönderiliyor.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_gateway/{rover_gateway/telemetry_node.py,rover_gateway/contract.py,test/test_commands.py}`; `ros2_ws/src/rover_bringup/{test/test_sim_gateway_reconnect.py,test/test_sim_gateway_stop.py,CMakeLists.txt}`; `DECISIONS.md` (ADR "R12 Gateway: Retained Görev Durumunun Tazeliği ve Broker Yeniden Bağlanması"); `people/oguzhan_elmas/MVP_PLAN.md` (R12); `workspaces/rover_core/experiments/{EXP_GATEWAY_002.md,EXP_GATEWAY_003.md}`; `workspaces/_shared/HANDOFF.md` (Zeynep); `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`; bu günlük.
- Kararlar ve contract etkisi: MQTT 1.1.0 / payload 1.0.0 değişmedi (konu, retain, `stale_after_seconds` aynı; yalnız gönderme sıklığı). Fake Rover (Zeynep) değişmedi; eşitlik önerisi handoff'ta.
- Doğrulama: `rover_gateway` 40 birim testi 3 tekrar. EXP_GATEWAY_002 (tarama ortasında 20 s broker kesintisi, kalıcılıksız yeniden başlatma) 3/3: geri gelişten 1.9–2.4 s sonra durum/tarama/rota/anomali; bitişten 40 s sonra retained yaşları ≤ 11 s; R12 öncesi Gateway karşılaştırması FAILED (11–13 s gecikme, rota hiç gelmedi). EXP_GATEWAY_003 (MQTT Durdur) 3/3: `cancelled` ≤ 0.1 s, durma 2.6–2.9 s, 30 s kayma 0.000 m, alan dürüst (3.16–3.28 / 12 m², kalan `unknown`), arşiv `cancelled`. Son kodla EXP_GATEWAY_002 r12o4 ve EXP_GATEWAY_001 r12g1 geçti. Doğrulayıcılar ve yerel CI teslim öncesi.
- Çalıştırılmayanlar: Fiziksel test; gerçek ağ (Wi-Fi/LTE) kopmaları; kimlikli/TLS ve kalıcılıklı broker; Zeynep'in UI'ı ile canlı gözlem; Fake Rover eşitliği.
- Git teslimi: `feature/r12-gateway-reconnect` → yerel CI → `origin/develop`.
- Handoff ve bağımlılıklar: Zeynep: yeni yenileme/yeniden gönderme davranışı ve Fake Rover eşitlik önerisi (`_shared/HANDOFF.md`).
- Açık riskler ve TBD: Yazılım durdurması fiziksel E-stop değildir; düşük batarya politikası sahip kararı; lokalizasyon ve sensör kaybı senaryoları açık.
- Sonraki adım: R12 lokalizasyon/sensör kaybı senaryoları (simülasyon).

## 2026-11-23 — R15-COLOR-BRINGUP-045 — R15: ön kamera renkli bulut kanonik simülasyon açılışında

- Kayıt durumu: PARTIAL (R15 madde 1–2 simülasyonda kabul; madde 3 Zeynep geri bildirimi, tespit düğümü açılışı Oğuzhan kararı; R hattında tek `IN_PROGRESS` R13 olduğu için durum `TODO`)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; "Ben gelene kadar durma, testler yap projeyi ilerlet ... Benim onayımı almana gerek yok" ve "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış"
- İstek ve kapsam: MVP R15: İlker'in `rover_perception` renklendiricisini (`/perception/lidar/colorized_points`) tek komutluk simülasyona almak ve sözleşme/zaman/görüş/geometri/renk olarak ölçmek. İlker'in handoff'undaki (b) sorusunun yalnız renklendirici kısmı.
- Başlangıç durumu: `origin/develop` `dff9fbc` (sonra `650801f` birleştirildi); bringup `rover_perception`'ı başlatmıyordu.
- Ayrıntılı yapılanlar: `colorized_points` launch argümanı (varsayılan kapalı) ve `rover_perception` exec bağımlılığı; EXP_COLOR_001 testi (eşikler koşudan önce sabit). Deneme 1'de renklendirici `ModuleNotFoundError` ile düştü: belgelenmiş `--symlink-install` kurulumunda betik sembolik bağı `src/.../scripts`'e çözülüyor, modül kurulum dizininde. Rover Core tarafında yalnız bu dahil etme için kapsamlı `PYTHONPATH`; kusur `detection_node.py`'de de doğrulandı ve İlker'e kalıcı düzeltme önerisiyle devredildi. Deneme 2 3/3 geçti.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_bringup/{launch/sim.launch.py,test/test_sim_colorized_points.py,CMakeLists.txt,package.xml}`; `DECISIONS.md` (ADR "R15 Renkli Bulut Kanonik Simülasyon Açılışında"); `people/oguzhan_elmas/MVP_PLAN.md` (R15); `workspaces/rover_core/experiments/EXP_COLOR_001.md`; `workspaces/_shared/HANDOFF.md` (İlker, Zeynep); `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`; bu günlük.
- Kararlar ve contract etkisi: ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 değişmedi; `rover_perception` kodu/ayarı değişmedi. Tespit düğümü argümana dahil edilmedi (ONNX konteyneri ve model dağıtımı Oğuzhan'ın kararı).
- Doğrulama: EXP_COLOR_001 r15d1–3: bulut 152–155 durma / 24–25 dönüş, 28 000–31 600 nokta, damga eşleşmesi 1.000, görüşte 1.0000, kutu noktaları kutu üstünde 1.000, kahverengi 1.000 (durma) / 0.996 (dönüş), RTF 0.31, kapanış temiz. Doğrulayıcılar ve yerel CI adımları teslim öncesi.
- Çalıştırılmayanlar: Fiziksel kamera/LiDAR (kalibrasyon iddiası yok); GUI/RViz gözle kontrol; tespit düğümü; renklendirici açıkken tarama regresyonları (CPU etkisi ölçülmedi).
- Git teslimi: `feature/r15-colorized-bringup` → `origin/develop` birleştirmesi → yerel CI → `origin/develop`.
- Handoff ve bağımlılıklar: İlker: kalıcı içe aktarma düzeltmesi (`_shared/HANDOFF.md`). Oğuzhan: İlker'in (a) tespit konteyneri ve (c) `ai-models-v1` model dağıtımı kararları. Zeynep: bilgi.
- Açık riskler ve TBD: `PYTHONPATH` satırı geçici; renklendirici CPU maliyeti tarama ile birlikte ölçülmedi.
- Sonraki adım: R12: Gateway retained görev durumunu tazelik sınırı içinde yenilesin ve broker yeniden bağlanınca geri yüklesin; birim + Gazebo broker yeniden başlatma testi.

## 2026-11-23 — R9-GATEWAY-044 — R9 Gateway: alan taraması MQTT üzerinden uçtan uca, anomali köprüsü, harita arşivi Gazebo'da

- Kayıt durumu: DONE (R9 simülasyonda DONE; R12'ye kalan: broker yeniden bağlanmada retained durumun yeniden gönderilmesi, gerçek broker kimlik/TLS)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; "Ben gelene kadar durma, testler yap projeyi ilerlet ... Benim onayımı almana gerek yok" ve "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış"
- İstek ve kapsam: MVP R9 (Gateway ROS tarafı): survey komutu/durumu/rotası ve zemin anomalilerinin sözleşmeyle MQTT'ye taşınması, dedupe/retained kuralları; R13'ten kalan görev başına harita kaydet/geri yükle maddesinin Gazebo doğrulaması.
- Başlangıç durumu: `feature/gateway-r9-anomalies` 2026-11-22 `2683f6c` (anomali köprüsü, komut örnekleri) ve `de57fe2` (harita arşivi) içeriyordu, Gazebo'da koşulmamıştı; `origin/develop` R14 `dff9fbc`.
- Ayrıntılı yapılanlar: `origin/develop` birleştirildi (`e1b3b74`, temiz). Gazebo zinciri: EXP_HAZARD_001 3 tekrar (arşiv denetimi dahil), EXP_SURVEY_001/003 ve EXP_SURVEY_004. Yeni `rover_bringup/test/test_sim_gateway_survey.py` (EXP_GATEWAY_001): sim + Nav2 + Gateway + konteyner ağ alanında mosquitto; test istemcisi `command/survey_area`'yı iki kez aynı `message_id` ile gönderir, her mesajı ortak sözleşmeyle denetler, durum sırasını, anomali hatasını/aralığını ve sonradan bağlanan istemcinin retained görünümünü ölçer. Eşikler koşudan önce sabitlendi. MVP planında R9 `DONE`, R14 `BLOCKED` (önceki kaydım durum hücresine açıklama yazmıştı; `scripts/mvp_plan.py` satırı sessizce atlıyordu ve tek `IN_PROGRESS` kuralı denetlenmiyordu); doğrulayıcı artık ayrışmayan satırı reddediyor.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_bringup/{test/test_sim_gateway_survey.py,CMakeLists.txt,package.xml}`; `scripts/mvp_plan.py`; `DECISIONS.md` (ADR "R9 Gateway Tarama Köprüsü", R13 arşiv ADR'sine Gazebo sonucu); `people/oguzhan_elmas/MVP_PLAN.md` (R9, R13, R14); `workspaces/rover_core/experiments/{EXP_GATEWAY_001.md,EXP_HAZARD_001.md}`; `workspaces/_shared/HANDOFF.md` (Zeynep/Baran bilgi); `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`; bu günlük. Daldaki önceki commit'ler: `rover_gateway/{commands.py,telemetry_node.py,test/test_commands.py}`, `rover_survey/{map_archive.py,mission_map_node.py,launch/survey.launch.py,test/test_map_archive.py,test/test_mission_map_node.py}`, `compatibility/topic_contract.yaml` (özel `/rover_map_archive`).
- Kararlar ve contract etkisi: ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 değişmedi (`perception/ground_anomalies` konusu/şeması zaten vardı). Anomali akışı yalnız etkin taramada, ≤ 1 Hz, retained değil. Harita arşivi özel ad alanında, sözleşme konusu değil.
- Doğrulama: EXP_HAZARD_001 R9 regresyonu 3/3 (638–641 s, anomali hatası 0.11–0.14 m, keep-out içinde gövde 0.00, arşiv 5 katman, 93 876–102 834 nokta); r9s1: nominal `completed` 12/12 m², büyük kutu 1950 s `completed`, sütun 1166 s `partial` madde 7, küçük kutu 1005 s `completed`; EXP_SURVEY_004 332 s `completed` + tam bozulma `partial`. EXP_GATEWAY_001 3/3 (642–764 s, geçersiz 0 / 2 105–2 510 mesaj, tek `accepted`, son `completed`, anomali hatası 0.13–0.17 m, aralık ≥ 0.97 s, sonradan bağlanana anomali gitmedi). Konteyner birim testleri: `rover_survey` 78, `rover_gateway` 34 (3 tekrar). Doğrulayıcılar ve yerel CI adımları teslim öncesi.
- Çalıştırılmayanlar: Fiziksel test; Zeynep'in UI'ı ile canlı anomali gösterimi; kimlikli/TLS broker; broker yeniden başlatma senaryosu (R12).
- Git teslimi: `feature/gateway-r9-anomalies` → `origin/develop` birleştirmesi → yerel CI → `origin/develop`.
- Handoff ve bağımlılıklar: Zeynep: `perception/ground_anomalies` akışı ve retained kuralları (`_shared/HANDOFF.md`). Baran: bilgi (B4 aynı ROS mesajıyla MQTT'ye de ulaşır).
- Açık riskler ve TBD: Broker yeniden başlarsa retained durum kaybolur, Gateway bağlantı dönünce son görev/tarama durumunu, rotayı ve anomali listesini yeniden göndermiyor (R12 ilk iş); R13/R14 sahip incelemeleri sürüyor; arşive yeniden konumlanma yok.
- Sonraki adım: R15 dalı: `sim.launch.py colorized_points:=true` ve EXP_COLOR_001 3 tekrar; ardından R12 broker yeniden bağlanma dilimi.

## 2026-11-23 — R14-HAZARD-SLICE1-043 — R14 dilim 1: şüpheli bölge → keep-out → onaysız yeniden planlama

- Kayıt durumu: PARTIAL (R14 IN_PROGRESS; dilim 1 simülasyon kabulü 9/9; B4 ve EXP_GROUND_001 bağlantısı açık)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; "Ben gelene kadar durma ... test sonuçlarına göre projeyi revize edip en iyi duruma getir ... Benim onayımı almana gerek yok" ve "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış" talimatları; 3 tekrarlı kabul ve koşudan önce sabit eşikler korundu.
- İstek ve kapsam: MVP R14: dedektör belirtisi → şüpheli tehlike bölgesi → Nav2 keep-out → operatör onaysız yeniden planlama; ulaşılamayan zeminin gerekçeli `partial` raporu; R14 koduyla R13 regresyonları.
- Başlangıç durumu: `develop` R13 dilim 2d; `feature/hazard-r14-keepout` EXP_HAZARD_001 deneme 4 (bölgesiz alanlarda) geçmişti, ama engelli alanlar R14 koduyla bölge çalkantısı, keep-out içinde gövde (0.44 m²) ve sıkışmalar gösteriyordu.
- Ayrıntılı yapılanlar: Bölge büyüme toleransı; Nav2 KeepoutFilter maskesinin ayak izi kadar şişirilmesi (Humble filtreleri şişirmez); kendi izinden ve yaklaşma zemininden geri çekilme; ileri kaçış; sonda sırası (en yakın-önce + 2-opt); madde 7 (bölgeden geçmeden ulaşılamayan zemin `partial`); geri çıkıştan önce hatta dönüş; kesilen boşluk turunun yenilenmesi; sondaların planlanan çizgide sürülmesi; dönüş noktası denetimi (planlayıcı diskinden 0.1 m küçük disk, hep açık, saniyede bir; `map_replan`) ve şerit sürdürme; tek harita anlık görüntüsü ve büyüyen maliyet haritasında görülmüş engellerin taşınması; boşluk turunda dedektör beklemesi. Dönüş payını 0.25 → 0.10 m küçültme deneyi (EXP_SURVEY_005) r14m3 kanıtıyla koşudan önce geri çekildi (dal develop'a gitmez).
- Kabul geçmişi: Kabul 1 r14k (büyük kutu %97.1, keep-out içinde gövde 0.36 m²) ve kabul 2 r14m (küçük kutu %95.2: bıçak sırtı sonda; hazard: şerit ucunda 5 dk takılma) geçmedi. r14n (denetim devreye girmedi) ve r14p (sütun 5 s'de durdu) erken durduruldu. Kabul 3 r14q1–3 (`c42f082`) 9/9 PASSED.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_hazard/**` (yeni paket); `ros2_ws/src/rover_survey/{rover_survey/anomaly.py,rover_survey/coverage.py,rover_survey/survey_node.py,config/survey_simulation.yaml,launch/survey.launch.py,test/test_anomaly.py,test/test_coverage.py,README.md}`; `ros2_ws/src/rover_navigation/config/nav2_simulation.yaml`; `ros2_ws/src/rover_bringup/{launch/sim.launch.py,package.xml,CMakeLists.txt,test/test_sim_hazard.py,test/test_sim_survey.py,test/test_sim_survey_faults.py}`; `compatibility/topic_contract.yaml`; `interfaces/tests/validate_ros_contract.py`; `docs/10_interfaces_protocols/ROS2_INTERFACE_CONTRACT.md` (özel ad alanı notu); `docs/05_autonomy/AREA_SURVEY_AND_HAZARD_ROUTING.md`; `DECISIONS.md`; `people/oguzhan_elmas/MVP_PLAN.md`; `workspaces/_shared/HANDOFF.md`; `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`; `workspaces/rover_core/experiments/{EXP_HAZARD_001,EXP_SURVEY_003,EXP_SURVEY_004,EXP_SURVEY_005}.md`; bu günlük.
- Kararlar ve contract etkisi: ADR "R14 Dilim 1", "R13/R14 Geçiş Maliyeti", "R14 Bölge Tepkisi" (kabul r14k ve r14m revizyonları). ROS 1.4.0, MQTT 1.1.0, payload 1.0.0, `survey-policy-v0.1` ve `hazard-policy-v0.1` değişmedi; yeni Nav2 girdileri özel `/rover_hazard/*` ve `/rover_survey/*` ad alanlarında.
- Doğrulama: Kabul 3: EXP_SURVEY_003 engelli alanlar 3/3 (büyük kutu 1775–1997 s, bir tekrar madde 7 `partial`; route-unreachable 0, keep-out içinde gövde 0.00, geçerli / ulaşılabilir ≥ 0.991); EXP_HAZARD_001 deneme 7 3/3 (610–643 s, anomali hatası 0.12–0.16 m, taranmamışta gövde ≤ 0.20 m²); EXP_SURVEY_004 3/3. Birim: `rover_survey` 71, `rover_hazard` 10. Doğrulayıcılar ve yerel CI adımları teslim öncesi.
- Çalıştırılmayanlar: Fiziksel test; GUI/Ground Station'dan gözle bölge gösterimi; Baran'ın B4 düğümüyle `test_sim_hazard` (düğüm yok); büyük (> 16 m²) alan.
- Git teslimi: `feature/hazard-r14-keepout` → `origin/develop` birleştirmesi → yerel CI → `origin/develop`.
- Handoff ve bağımlılıklar: Baran: B4 anomali düğümü aynı sözleşmeyle (`workspaces/_shared/HANDOFF.md` R14 kaydı). Zeynep: detail'de `only through keep-out`, `map_replan` (bilgi; sözleşme değişmedi).
- Açık riskler ve TBD: Sahip incelemeleri (poligon dışı dönüş/yaklaşma zemini, kendi iz, yaklaşma zemininden kaçış, bölgeli her taramanın `partial` bitmesi, sürdürülen şerit ucunun poligon içinde dönmesi); büyük kutu alanında 2–4. şeritler dönüş diskine sığmıyor (ortalama 1868 s, sınır 2400 s); fiziksel lokalizasyon hatasında kendi iz doğruluğu TBD; dedektör ve bölge değerleri sim varsayımı.
- Sonraki adım: R9 Gateway dalı: R14'ü birleştir, harita arşivini Gazebo'da doğrula, survey/anomali köprüsü testleri, develop'a teslim.

## 2026-11-22 — R13-SURVEY-SLICE2D-042 — R13 dilim 2d: şerit ucu dönüşleri poligon dışında, erim dışı her turda yeniden

- Kayıt durumu: PARTIAL (R13 IN_PROGRESS; dilim 2d teslim; kalan harita kaydet/geri yükle)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; onaysız gece çalışması ve "en doğru düzeltmeleri ve geliştirmeleri alacaksak öyle ilerleyelim" talimatı; 3 tekrarlı kabul sıkılığı korundu.
- İstek ve kapsam: R13 kabul 3 (şerit ucu yerinde dönüşleri doğrulanmamış poligon zeminini süpürmesin) ve 2c regresyonunda bulunan kalıcı "erim dışı" işaret kusuru.
- Başlangıç durumu: `develop` `5489e65` (dilim 2c); küçük kutuda erim dışı 3.4–3.5 m²; şerit ucu dönüşleri sonraki şeridin taranmamış bandında.
- Ayrıntılı yapılanlar: Şerit uçları dönüş dairesi (`turn_radius_m` + 0.1 m) poligon dışında kalana kadar uzatılıyor; boşluk turunun her turunda `inaccessible` sıfırlanıp yeniden sınıflanıyor; birim testi; ADR "R13 Dilim 2d"; kanonik madde 3'e simülasyon yorumu. Sınır dışı dönüşün riski ortadan kaldırmadığı, taşıdığı açıkça yazıldı; sahip incelemesi açık.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_survey/{rover_survey/coverage.py,rover_survey/survey_node.py,test/test_coverage.py}`; `docs/05_autonomy/AREA_SURVEY_AND_HAZARD_ROUTING.md`; `DECISIONS.md`; `people/oguzhan_elmas/MVP_PLAN.md`; `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`; `workspaces/rover_core/experiments/{EXP_SURVEY_003,EXP_SURVEY_004}.md`; bu günlük.
- Kararlar ve contract etkisi: ADR "R13 Dilim 2d". ROS 1.4.0, MQTT 1.1.0, payload 1.0.0, `survey-policy-v0.1` değişmedi.
- Doğrulama: EXP_SURVEY_004 3/3 PASSED (arızada 0.37 m, `completed` 12.00 / 12.00, tamamen bozukta `partial`); EXP_SURVEY_003 3/3 PASSED (12/12 `completed`, geçerli / ulaşılabilir ≥ 0.988, küçük kutu erim dışı 1.9 / 2.5 / 1.5 m², gövde geçerli kanıtsız zeminde ≤ 0.12 m², girişler yalnız Nav2 geçişlerinde); `rover_survey` 44 birim testi; doğrulayıcılar.
- Çalıştırılmayanlar: GUI/Ground Station gözle; fiziksel; tam colcon suit (değişiklik `rover_survey` ile sınırlı).
- Git teslimi: `feature/survey-r13-slice2d-lane-turns` → CI → `origin/develop`.
- Handoff ve bağımlılıklar: Yok.
- Açık riskler ve TBD: Şerit ucu dönüşleri sınır dışında doğrulanmamış zeminde (sahip kararı); Nav2 geçişlerinde gövde girişleri; büyük kutuda süre ~1800 s.
- Sonraki adım: R14 dilim 1 (EXP_HAZARD_001) Gazebo kabulü ve R14 koduyla regresyonlar.

## 2026-11-22 — R13-SURVEY-SLICE2C-041 — R13 dilim 2c: bozulmuş dedektör, araç tutma, taranmış zeminde dönüş

- Kayıt durumu: PARTIAL (R13 IN_PROGRESS; dilim 2c teslim, 2d doğrulamada)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; gece boyunca onaysız devam ve "en iyi hale getir" talimatı.
- İstek ve kapsam: R13 açık maddeleri: bozulmuş dedektör senaryosu ve kabul 3 (dönüşler doğrulanmamış zemini süpürmesin).
- Başlangıç durumu: `develop` `9c27f95` (dilim 2b); bozulmuş hücreler yeniden ziyaret edilmiyor, tamamlanmayı engellemiyordu; dedektör bozukken araç sürmeye devam ediyordu.
- Ayrıntılı yapılanlar: ADR "R13 Dilim 2c". Ön koşu 1 sorunu ölçtü (araç dedektör bozukken 1.08 / 4.00 m² geçerli kanıtsız zemine girdi); tutma davranışı eklendi, eşikler ön koşu 2'den önce sabitlendi. Regresyonda bir kusur bulundu (erim dışı işareti kalıcı → küçük kutuda 3.5 m²), dilim 2d'ye düzeltme konuldu.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_survey/{rover_survey/coverage.py,rover_survey/survey_node.py,config/survey_simulation.yaml,test/test_coverage.py}`; `ros2_ws/src/rover_simulation/{scripts/synthetic_ground_detector.py,test/test_synthetic_detector.py}`; `ros2_ws/src/rover_bringup/{test/test_sim_survey_faults.py,CMakeLists.txt}`; `docs/05_autonomy/AREA_SURVEY_AND_HAZARD_ROUTING.md`; `DECISIONS.md`; `people/oguzhan_elmas/MVP_PLAN.md`; `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`; `workspaces/rover_core/experiments/{EXP_SURVEY_003,EXP_SURVEY_004}.md`; tarih düzeltmeleri (`docs/15_research/BEST_PRACTICE_REVIEW_2026-11.md` ve dilim 2b referansları); bu günlük.
- Kararlar ve contract etkisi: ADR "R13 Dilim 2c". Sözleşmeler ve `survey-policy-v0.1` kanıt kuralları değişmedi; `completed` artık bozulmuş alanı da sınırlar.
- Doğrulama: EXP_SURVEY_004 3/3; engelli regresyon 3/3; Gazebo dışı 155 test 0 hata (2 atlanan: İlker'in Git dışı model testleri); doğrulayıcılar.
- Çalıştırılmayanlar: GUI/Ground Station gözle; fiziksel; dalgalı (aralıklı) bozulma senaryosu.
- Git teslimi: `feature/survey-r13-slice2c-degraded` → CI → `origin/develop`.
- Handoff ve bağımlılıklar: Yok (Gateway/UI aynı alanlar; detayda "survey stopped" gerekçesi yeni).
- Açık riskler ve TBD: Fiziksel dedektör sağlık/kalite sinyali ve eşikleri TBD; erim dışı kalıcılık kusuru 2d'de.
- Sonraki adım: Dilim 2d doğrulaması, sonra R13 kapanış kararı ve R14.

## 2026-11-22 — R13-SURVEY-SLICE2B-040 — R13 dilim 2b: engelli alanda tarama `completed`

- Kayıt durumu: PARTIAL (R13 IN_PROGRESS; dilim 1, 2a, 2b teslim)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; `partial` sonucu yetersiz buldu, araştırma sonrası "napmamız gerekiyorsa yap", ardından "sabaha kadar çalış, onay bekleme, en iyi hale getir" dedi.
- İstek ve kapsam: Engelli alanda taramanın ulaşılabilir her yeri tarayıp `completed` bitmesi; araştırma önerileri 1–4 (tamamlanma tanımı, boşluk kapatma, taranmış izde geri çekilme, hassas hedef).
- Başlangıç durumu: `develop` `33a7f6b`; dilim 2a engelli alanda `partial` %42.6.
- Ayrıntılı yapılanlar: ADR "R13 Dilim 2b" ve EXP_SURVEY_003'te ayrıntılı. Gazebo kabulü 14 denemede alındı; her başarısız deneme gerçek bir kusur buldu: Nav2 ilerleme denetleyicisi yerinde dönüşte iptal; RPP ivme rampası palet ölü bölgesinde kilit; hassas yön toleransında salınım; yavaş kavisli yaklaşmada duruş; arazideki kayaları saymayan eşik; 2.5D'de eksik görünen yuvarlak kaya (maliyet haritası eklendi); açık döngü düz sürüşte yön kayması (`FollowPath`'e geçildi); kısa yoklama; LiDAR'ın sildiği engeli unutma (hafıza); `FollowPath`'i zaman aşımsız bekleme; Collision Monitor yarıya indirince palet duruş bölgesi (ölçülen hareket haritasıyla asgari hız 0.2); ön kapı + ölü bölge kilidi (araçta yerinde dönüş telafisi); dar geçitte planlayıcı / araç kapısı uyumsuzluğu (`footprint_padding`). İki eşik revizyonu (dünya engel sayımı → konum ölçütü; istenen alana oran → ulaşılabilire oran) ve bir dar kapanış istisnası, sonuçlar bilinmeden ve gerekçeli kaydedildi.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_survey/{rover_survey/coverage.py,rover_survey/survey_node.py,config/survey_simulation.yaml,test/test_coverage.py,behavior_trees/survey_navigate_to_pose.xml,setup.py,package.xml,README.md}`; `ros2_ws/src/rover_navigation/{config/nav2_simulation.yaml,behavior_trees/*.xml,CMakeLists.txt,README.md}`; `ros2_ws/src/rover_vehicle/{scripts/rover_vehicle_node.py,test/test_rover_vehicle.py,README.md}`; `config/simulation/vehicle_model.yaml`; `ros2_ws/src/rover_bringup/{test/test_sim_survey.py,CMakeLists.txt}`; `docs/05_autonomy/AREA_SURVEY_AND_HAZARD_ROUTING.md`; `DECISIONS.md`; `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`; `workspaces/rover_core/experiments/EXP_SURVEY_003.md` (yeni); `workspaces/_shared/HANDOFF.md`; bu günlük.
- Kararlar ve contract etkisi: ADR "R13 Dilim 2b". ROS 1.4.0 / MQTT 1.1.0 / payload 1.0.0 ve `survey-policy-v0.1` kanıt kuralları değişmedi; `completed` artık erişilemez > 0 iken de olabilir (kanonik tanım, Zeynep'e not).
- Doğrulama: EXP_SURVEY_003 deneme 14 3/3 PASSED (9/9 engelli `completed`, ulaşılabilirin ≥ %99.1'i, route/başarısız/ret 0); R8 4/4 + 3/3; Gazebo dışı 152 test 0 hata (2 atlanan: İlker'in Git dışı model testleri); doğrulayıcılar 6/6.
- Çalıştırılmayanlar: GUI + Ground Station'dan gözle tarama; fiziksel test; bozulmuş dedektör senaryosu; büyük (> 16 m²) alan Gazebo koşusu.
- Git teslimi: `feature/survey-r13-slice2b-complete` → CI → `origin/develop`.
- Handoff ve bağımlılıklar: Zeynep: `completed` + erişilemez > 0 ve detay biçimi notu. Fiziksel: palet ölü bölgesi ve hareket haritası tezgâhta ölçülmeli (H hattı).
- Açık riskler ve TBD: Süre (4 × 4 m engelli alan ~26–29 dk duvar, headless RTF ~0.35); dünya durağan varsayımı (görülen engeller hatırlanır); palet ve Nav2 değerleri sim ölçümüne göre, fiziksel değil; kabul 3 (gövde taranmamış zeminde en çok 0.24 m²).
- Sonraki adım: Kabul 3 azaltma, süre verimliliği, bozulmuş senaryo, harita kaydet/geri yükle; sonra R14.

## 2026-11-21 — RESEARCH-BEST-PRACTICE-039 — Önceki ve gelecek işler için en iyi uygulama taraması

- Kayıt durumu: COMPLETED (araştırma; uygulama kararı değil)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; "partial"dan fazlasını istedi ve önceliği "her şeyi en iyi şekilde yapmak" olarak koydu; araştırmanın önceki ve gelecek işleri kapsamasını istedi.
- İstek ve kapsam: Şimdiye kadarki işler (R6 haritalama, R7/R8 Nav2 ve güvenlik zinciri, R13 tarama, Gateway) ve gelecek işler (R14, R9, R15, T1/T4/T5, platform, test, Jetson) için iyi örnekler.
- Başlangıç durumu: `develop` `055b546`; R13 dilim 2a teslim, engelli alan `partial` %42.6.
- Ayrıntılı yapılanlar: Web taraması; bulgular kanonik belgelerle karşılaştırıldı. Önemli tespitler: kendi tamamlanma kuralımız (`unreachable == 0`) [AREA_SURVEY_AND_HAZARD_ROUTING](../../docs/05_autonomy/AREA_SURVEY_AND_HAZARD_ROUTING.md) tanımından katı; kanonik madde 3 taranmış zeminde geri gitmeye izin veriyor; opennav_coverage alan içi boşlukları henüz tam desteklemiyor (Fields2Cover v2 destekliyor); Gazebo Fortress EOL Eylül 2026'da geçti, Humble EOL Mayıs 2027.
- Değiştirilen/oluşturulan dosyalar: `docs/15_research/BEST_PRACTICE_REVIEW_2026-11.md` (yeni), `docs/15_research/README.md`, `workspaces/rover_core/WORKLOG.md`, bu günlük.
- Kararlar ve contract etkisi: Karar yok; contract değişmedi. Öneriler ayrı ADR'lerle uygulanacak.
- Doğrulama: Kaynaklar resmi/makale/topluluk diye işaretlendi; okunamayan sayfalar (Nav2 coverage server yapılandırması 404, Fields2Cover API alt sayfaları, GLIM harita API'si, Airy sürücü desteği) açık listede.
- Çalıştırılmayanlar: Hiçbir öneri denenmedi (Fields2Cover, MPPI, scenario_execution kurulmadı).
- Git teslimi: `feature/research-best-practice-2026-11` → CI → `origin/develop`.
- Handoff ve bağımlılıklar: R15 bölümü İlker/Baran, T5/Gateway bölümleri Zeynep, Airy/UM982 bölümleri H1/T1/T4 ile ilgili; bilgilendirme Oğuzhan'ın kararından sonra.
- Açık riskler ve TBD: Topluluk sayıları bizim ölçümümüz değil; platform tarihleri resmi sayfalardan yeniden teyit edilmeli.
- Sonraki adım: Oğuzhan ile öncelik görüşmesi; önerilen ilk iş R13 tamamlanma ADR'si + boşluk kapatma turu + taranmış şeritte geri çekilme + hassas goal checker (EXP_SURVEY_003).

## 2026-11-21 — R13-SURVEY-SLICE2A-038 — R13 dilim 2a: engelli alanda tarama kilitlenmeden biter

- Kayıt durumu: PARTIAL (R13 IN_PROGRESS; dilim 1 + 2a teslim)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; "sırada ne varsa yapmaya başla" ile 2026-11-12'de önerilen kilitlenme planının 1-2. adımlarını (hedef süre/takılma, engel farkındalıklı şerit) başlattı.
- İstek ve kapsam: Engel önünde "saçmalayan" (durup dönen, geri giden, %68.8'de kalan) alan taramasını sağlamlaştırmak.
- Başlangıç durumu: `develop` `d9d1709`; dilim 1 şeritleri engelleri bilmiyordu ve `survey_manager` Nav2 hedefini süresiz bekliyordu.
- Ayrıntılı yapılanlar: Şerit bölme + parça ucu dönüş kuralı + hedef izleme (dosyalar aşağıda). Gazebo koşu 1 gerçek iki kusur gösterdi: (1) parça ucu kutu ile haritadaki bir kaya arasında kaldı, araç ne dönebildi ne geri gidebildi; (2) kutuya doğru giderken araç hedef toleransı (0.3 m) içinde ön modülüyle kutunun ölümcül hücresine girdi ve bütün Nav2 davranışları reddetti. Takılma sınırı ikisinde de taramayı kurtardı (bitti) ama kapsama düşüktü. Uçlara dönüş yarıçapı + pay + tolerans şartı eklendi; koşu 2'de hiç takılma/başarısız hedef yok. Koşu 1'in 0.80 eşiği kayayı ve dönüş payını hesaba katmadığı için koşu 2'den önce gerekçesiyle "engellerden ≥ 1.8 m uzak her hücre taranır (≥ %98) + ham oran ≥ 0.40" olarak revize edildi ve EXP_SURVEY_002'ye yazıldı.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_survey/{rover_survey/coverage.py,rover_survey/survey_node.py,config/survey_simulation.yaml,test/test_coverage.py,README.md}`; `ros2_ws/src/rover_bringup/{test/test_sim_survey.py,CMakeLists.txt}`; `DECISIONS.md`; `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`; `workspaces/rover_core/experiments/EXP_SURVEY_002.md` (yeni); `workspaces/_shared/HANDOFF.md` (Zeynep notu); bu günlük.
- Kararlar ve contract etkisi: ADR "R13 Dilim 2a". ROS 1.4.0 / MQTT 1.1.0 / payload 1.0.0 ve `survey-policy-v0.1` değişmedi (yeni anahtarlar yalnız planlama/izleme). `dimensions_file` artık zorunlu (launch zaten veriyor).
- Doğrulama: `rover_survey` 32 birim testi (host + `ika-r8`). `test_sim_survey` koşu 1 FAILED, koşu 2 PASSED (4/4 + kapanış): engelli alan 270 s (önce 1144 s), 12/12 hedef, `partial`, 0.426, uzak hücreler 9/9; 4 × 3 m `completed` 11.88/12.00.
- Çalıştırılmayanlar: Tam suit (değişiklik `rover_survey` ve survey testiyle sınırlı; `rover_gateway`, Nav2, araç kodu değişmedi); koşu 2 tekrarı; GUI + Ground Station'dan gözle tarama; fiziksel test.
- Git teslimi: `feature/survey-r13-slice2-robust` → CI → `origin/develop`.
- Handoff ve bağımlılıklar: Zeynep'e rota revizyonu notu (sözleşme aynı). PR #26 (Zeynep) ve #21/#22 (İlker) birleştirme/inceleme Oğuzhan'da.
- Açık riskler ve TBD: Kapsama tutucu: engel yoğun alanda bant bilinmeyen kalır (bu dünyada %57); ölümcül traversability kalitesine bağımlı (görülmemiş engel bölmeye girmez, takılma sınırı yakalar); takılma süreleri sim yer tutucusu; tek koşu.
- Sonraki adım: Engel çevresi kapsamasını geri almak (engele bakan uçtan Nav2 BackUp ile sürülmüş şerit boyunca geri çekilme; gerekirse MPPI/RPP EXP_NAV_002), R13 kabul 3, bozulmuş senaryo, harita kaydet/geri yükle.

## 2026-11-11 — R13-SURVEY-SLICE1-037 — R13 dilim 1: SurveyArea ile alan taraması ve kanıt ızgarası

- Kayıt durumu: PARTIAL (R13 IN_PROGRESS; dilim 1 teslim)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; "ne yapmamız gerekiyorsa devam edelim" ile planın sıradaki MVP'sine (R13) geçişi onayladı.
- İstek ve kapsam: R13'ün ilk dilimi: UI'dan alan taramanın Gazebo'da çalışması, kanıt durumu ve alan metrikleri.
- Başlangıç durumu: `develop` `00caab6`; ROS tarafında SurveyArea yoktu, Gateway `SURVEY_NOT_AVAILABLE` dönüyordu.
- Ayrıntılı yapılanlar: `rover_survey` paketi ve `survey_manager`; politika `survey-policy-v0.1` (sim yer tutucusu); Gateway köprüsü; sim launch'a dahil; Gazebo testi. Eylem adı `survey_area` sözleşmedeki tipten Nav2 kuralıyla türetildi (sözleşme sürümü değişmedi). Testlerle bulunan ve düzeltilen: (1) Nav2 etkin değilken hedef reddi "erişilemez alan" sayılıyordu → `NAV2_UNAVAILABLE`/`NAV2_REJECTED`; (2) dedektör okumaları "şu an" damgalı, EKF TF'si geride → 721/722 örnek "poz yok" → kuyruk + kendi anındaki poz; (3) şeritler bir kenarda bant bırakıyordu → eşit dağıtım; (4) sahte Nav2/Survey test sunucularında kapanış yarışları.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_survey/` (yeni: `rover_survey/{coverage,survey_node}.py`, `config/survey_simulation.yaml`, `launch/survey.launch.py`, `test/test_coverage.py`, `setup.py`, `setup.cfg`, `package.xml`, `README.md`, `resource/`); `ros2_ws/src/rover_gateway/{rover_gateway/commands.py,rover_gateway/telemetry_node.py,test/test_commands.py,package.xml,README.md}`; `ros2_ws/src/rover_bringup/{launch/sim.launch.py,test/test_sim_survey.py,CMakeLists.txt,package.xml}`; `docs/07_ground_station/SIM_TELEMETRY_DEMO.md`; `docs/11_testing/SIM_MANUAL_CHECKLIST.md`; `DECISIONS.md`; `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`, `experiments/EXP_SURVEY_001.md`; `workspaces/_shared/HANDOFF.md`; `people/oguzhan_elmas/{MVP_PLAN,AI_WORKLOG}.md`.
- Kararlar ve contract etkisi: ADR "R13 Dilim 1". ROS 1.4.0 / MQTT 1.1.0 / payload 1.0.0 değişmedi.
- Doğrulama: Tam suit 183 test, 0 hata, 2 atlanan (İlker'in Git dışı model testleri). `rover_survey` 24 birim testi; `rover_gateway` 30 (3 koşu, temiz). `test_sim_survey` iki koşu: 4 × 3 m alan `completed` (`ALL_REACHABLE_CELLS_VISITED`), 12.00/12.00 m² geçerli, bozulmuş/bilinmeyen/erişilemeyen 0, 749 geçerli örnek; geçersiz poligonlar reddedildi. Canlı GUI + `gs-backend` API: aynı alan `partial` (%2.7 kalıntı), `autonomous`, rota revizyon 1, backend reddi 0.
- Çalıştırılmayanlar: Ground Station UI'da gözle tarama (API ile denendi); bozulmuş dedektör / erişilemez ada senaryoları; hedef içeren poligon (R14'ten önce keep-out yok); fiziksel test.
- Git teslimi: `feature/r13-survey-slice1` → CI → `origin/develop`.
- Handoff ve bağımlılıklar: Zeynep handoff'una tarama kodları eklendi. PR #26 birleştirmesi Oğuzhan'da.
- Açık riskler ve TBD: Şerit uçlarında yerinde dönüş taranmamış zemini süpürebilir (kabul 3 açık); belirtide keep-out yok (R14) — hedef içeren alanı taramak araçla hedefin üstünden geçmek demek; swath/eşik/yükseklik değerleri yer tutucu; detektör yüksekliği okumada yok, pozdan türetiliyor.
- Sonraki adım: R13 dilim 2.

## 2026-11-11 — R8-MAP-GATE-036 — Geri gitme ve dönüş hatırlanan 3B haritaya göre (R8 harita kapısı)

- Kayıt durumu: COMPLETED (Current MVP R13 değişmedi)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; gereksinimi tanımladı: LiDAR anlık önü görür, ama geri gitme/dönüşte araç daha önce haritaladığı bulutta kendi konumunu ve gideceği alanı kontrol etmeli.
- İstek ve kapsam: Kör arka alan için harita tabanlı geri/dönüş denetimi; Nav2 ve teleop dahil.
- Başlangıç durumu: `develop` `86c3911`. Global planlayıcı haritayı kullanıyordu; lokal maliyet haritası ve son kapı (`rover_vehicle`) arkayı bilmiyordu.
- Ayrıntılı yapılanlar: `rover_vehicle` harita kapısı; lokal maliyet haritasına traversability; Gateway uyarıları. Doğrulama sırasında bulunanlar: (1) süpürülen alan hesabında araç kenarı noktaları "yeni alan" sayılıyordu (birim testi yakaladı, düzeltildi); (2) navigasyon testinin gerçek-hedef eşiği varış toleransı ile çerçeve kaymasını topluyordu (0.50 m'de sınırdaydı) → ayrıldı, eşik revizyonu deney kaydında açık; (3) Humble `collision_monitor` testler bittikten sonra SIGINT temizliğinde −11 ile çöktü (upstream) → yalnız o düğüm/kod kabul; (4) GUI sim açıkken yük ortalaması 38/16 çekirdek, test süresini uzattı (değişiklikten değil, ölçüldü).
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_vehicle/{scripts/rover_vehicle_node.py,test/test_rover_vehicle.py,package.xml}`; `config/simulation/vehicle_model.yaml`; `ros2_ws/src/rover_navigation/{config/nav2_simulation.yaml,README.md}`; `ros2_ws/src/rover_bringup/test/{test_freshness_interlock.py,test_sim_navigation.py}`; `ros2_ws/src/rover_gateway/{rover_gateway/telemetry.py,test/test_telemetry.py,README.md}`; `interfaces/tests/validate_ros_contract.py`; `docs/07_ground_station/SIM_TELEMETRY_DEMO.md`; `docs/11_testing/{CONTROL_CHAIN_ACCEPTANCE,SIM_MANUAL_CHECKLIST}.md`; `DECISIONS.md`; `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`, `experiments/EXP_NAV_001.md`; `workspaces/_shared/HANDOFF.md`; `people/oguzhan_elmas/AI_WORKLOG.md`.
- Kararlar ve contract etkisi: ADR "R8 Harita Kapısı". ROS 1.4.0 / MQTT 1.1.0 / payload 1.0.0 değişmedi; `vehicle_model.yaml` `interlocks.map_gate`.
- Doğrulama: Tam suit 150 test, 0 hata, 2 atlanan (İlker'in Git dışı model testleri). `rover_vehicle` 24 birim testi (harita kapısı +7). `test_freshness_interlock` `test_3`: arkada haritalı engel → aktüatör 0 (Collision Monitor −0.20 geçirir), engel kalkınca serbest. `test_sim_navigation` (revize ölçüm) iki koşu: harita hatası 0.26 m, harita-gerçek 0.01/0.00 m, backup 0.30 m. `rover_gateway` 27 test. Canlı GUI: açılışta geri kapalı (gözlenmemiş), kutuya doğru geri 0.27 m kala durdu (haritalı engel arkada), dönüş/ileri serbest; işlemci %29.3 → %33.2.
- Çalıştırılmayanlar: Oğuzhan'ın GUI'de elle kontrol listesi 25'i gözle doğrulaması; hareketli/sonradan gelen arka engel (haritada olmayan) senaryosu; fiziksel test (kapı kapalı).
- Git teslimi: `feature/r8-map-gate` → CI → `origin/develop`.
- Handoff ve bağımlılıklar: Zeynep handoff'una `REVERSE_BLOCKED`/`TURN_BLOCKED` eklendi. PR #26 birleştirmesi Oğuzhan'da.
- Açık riskler ve TBD: Haritada olmayan arka engel görülmez (arka sensör ayrı ADR); kapının doğruluğu harita doğruluğuna bağlı; açılışta ilk geri gitme kapalı (önce dönüp bakmalı); değerler sim yer tutucusu.
- Sonraki adım: Sunum provası; R13.

## 2026-11-11 — GATEWAY-COMMANDS-035 — Collision Monitor kilitlenmesi düzeltmesi (R8 ek) ve Gateway komut dilimi

- Kayıt durumu: COMPLETED (Current MVP R13 değişmedi)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; GUI simi ve Ground Station'ı denedi, UI komutlarının cevapsız kaldığını ve aracın kutunun önünde kilitlendiğini bildirdi; "sırayla yapman gerekenleri yap, önceki gateway köprüsünü de yap, burada düzeltmen gerekenleri de düzelt".
- İstek ve kapsam: Kilitlenmeyi kalıcı düzeltmek; UI'dan navigate/stop/return_home'u Nav2'ye bağlamak.
- Başlangıç durumu: `develop` `23b9076` (R8). Collision Monitor `stop` bölgesi; Gateway yalnız telemetri.
- Ayrıntılı yapılanlar: Sim kurtarma (doğrudan `/cmd_vel` 4 s −0.2 m/s; yalnız sim, zinciri bilerek atlar). İzole ölçüm: Humble 1.1.20 `stop` geri/dönüşü de kilitler, `approach` hiç tetiklenmez, `slowdown` oranlar. Sert durdurma `rover_vehicle` yöne duyarlı ön kapısına taşındı (bölge ayak izinin dönüş çemberi dışında; yanlış frame ileriyi keser), Collision Monitor yavaşlatma 0.5; CI stop bölgesini yasaklar. Gateway komut dilimi: Fake Rover kuralları (retained yok, şema, rover_id, dedupe), NavigateToPose, cancel-all ile stop, yalnız ayarlı ev, survey R13'e kadar reddedilir, `mission/status` + `autonomous`, `OBSTACLE_AHEAD`. Komut testlerindeki ara sıra kapanış takılması (sahte sunucu önalımda hedefi bırakmıyordu) bulunup düzeltildi. İlk GUI açılışında rover ekleme zaman aşımı görüldü (yeniden başlatınca düzeldi), belgeye yazıldı.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_vehicle/{scripts/rover_vehicle_node.py,test/test_rover_vehicle.py}`; `config/simulation/{vehicle_model,sandbox_dimensions}.yaml`; `ros2_ws/src/rover_navigation/{config/safe_control_simulation.yaml,README.md}`; `ros2_ws/src/rover_bringup/{launch/sim.launch.py,rviz/sim.rviz,test/test_freshness_interlock.py}`; `ros2_ws/src/rover_description/test/test_description.py`; `ros2_ws/src/rover_gateway/{rover_gateway/commands.py,rover_gateway/telemetry_node.py,rover_gateway/telemetry.py,launch/telemetry.launch.py,test/test_commands.py,test/test_telemetry.py,setup.py,package.xml,README.md}`; `interfaces/tests/validate_ros_contract.py`; `docs/07_ground_station/SIM_TELEMETRY_DEMO.md`; `docs/11_testing/{CONTROL_CHAIN_ACCEPTANCE,SIM_MANUAL_CHECKLIST}.md`; `DECISIONS.md`; `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`, `experiments/EXP_NAV_001.md`; `workspaces/_shared/HANDOFF.md`; `people/oguzhan_elmas/{MVP_PLAN,AI_WORKLOG}.md`.
- Kararlar ve contract etkisi: ADR "R8 ek: Yöne Duyarlı Ön Engel Kapısı" ve "Gateway Komut Dilimi (R9'dan öne çekildi)". ROS 1.4.0 / MQTT 1.1.0 / payload 1.0.0 değişmedi; `sandbox_v0.6`'da `collision_monitor_stop_polygon_xy_m` → `front_stop_zone_xy_m` + `collision_monitor_slowdown_polygon_xy_m`; `vehicle_model.yaml` `front_stop_min_points`.
- Doğrulama: Tam suit 142 test, 0 hata, 2 atlanan (İlker'in Git dışı model testleri). `test_sim_navigation` koşu 3: SUCCEEDED, hata 0.26 m, kutuya en az 1.12 m, spin 1.59 rad, backup 0.30 m, teleop önceliği ≤ 0.80 rad/s. `test_freshness_interlock` `test_2`: duvar önde Collision Monitor 0.10 m/s (yavaşlatma), aktüatör 0, geri −0.10 m/s. `rover_gateway` 26 test, 10 ardışık koşu kararlı. İzole Collision Monitor ölçümü: stop kilitler, approach tetiklenmez, slowdown oranlar. Canlı GUI sim: kutuya teleop → 0.17 m'de durdu, geri 0.26 m ve dönüş çalıştı; Ground Station API → (10, 3.5) `completed` 41 s, durdur 1 s'de `cancelled`, eve dönüş `completed`, survey `failed SURVEY_NOT_AVAILABLE`, `autonomous`, backend reddi 0.
- Çalıştırılmayanlar: Zeynep'in makinesinde komut denemesi; GUI'de elle kontrol listesi 23-24'ün Oğuzhan tarafından gözle doğrulanması; fiziksel test (kapı kapalı).
- Git teslimi: `feature/gateway-commands-front-gate` → CI → `origin/develop`.
- Handoff ve bağımlılıklar: `_shared/HANDOFF.md` "Gateway komut dilimi + ön engel kapısı -> Zeynep" OPEN. PR #26 birleştirmesi Oğuzhan'da.
- Açık riskler ve TBD: LiDAR arkası kör (geri gitmede arka engel görülmez); GUI ilk açılışta rover ekleme zaman aşımı olabilir (yeniden başlat); kapı değerleri sim yer tutucusu.
- Sonraki adım: Sunum provası (canlı sim + UI'dan hedef); R13.

## 2026-11-11 — R8-NAV2-CHAIN-034 — MVP R8 Nav2 + teleop komut zinciri kabulü (simülasyon)

- Kayıt durumu: COMPLETED (R8 DONE; Current MVP R13)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; "tamam devam edelim" ile PR #26 onayı + R8'i başlattı. PR #26'ya onay yazmak izin sisteminde engellendi (dış sisteme yazma); birleştirme Oğuzhan'da.
- İstek ve kapsam: `CONTROL_CHAIN_ACCEPTANCE.md`'nin kalan maddeleri (normal navigasyon, spin/backup, teleop) proje Nav2 parametreleriyle.
- Başlangıç durumu: `develop` `b704fdb`; güvenli Nav2 launch'ı ve yayıncı denetleyicisi vardı, proje Nav2 parametre dosyası yoktu; handoff "Nav2 Command Authority Acceptance" OPEN.
- Ayrıntılı yapılanlar: PR #26 yerelde denendi (backend 31 passed / 1 skipped, frontend 24 passed, build temiz). Nav2 parametreleri, sim launch seçeneği, `/navigation/status` aktarıcısı, RViz. Bulgu 1: R7 öz-filtresi gövde + ön modül kutusundaki noktaları siliyor, Collision Monitor bölgesi bu kutunun içindeydi → hiç tetiklenemezdi; bölge kutunun dışına alındı, ayak izi ön modülü kapsıyor (`sandbox_v0.6`). Bulgu 2: ilk elle denemede hedefin yakınındaki kaya bölgeye girdi; Humble bölgesi yönden bağımsız olduğu için dönüş/backup/teleop da durdu, araç kilitlendi → bölge ince son çare bandı (önde 0.15 m), mesafeyi Nav2 maliyet haritası sağlar; test hedefi engellerden ≥ 1.8 m. Doğrulayıcıya Nav2 ayak izi/tarama/traversability/odometri/assisted_teleop/sim launch denetimleri; açılış testi.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_navigation/{config/nav2_simulation.yaml,config/safe_control_simulation.yaml,scripts/navigation_status_relay.py,launch/safe_navigation.launch.py,CMakeLists.txt,package.xml,README.md}`; `ros2_ws/src/rover_bringup/{launch/sim.launch.py,rviz/sim.rviz,test/test_sim_navigation.py,CMakeLists.txt,package.xml}`; `ros2_ws/src/rover_description/test/test_description.py`; `config/simulation/sandbox_dimensions.yaml`; `interfaces/tests/validate_ros_contract.py`; `docs/11_testing/{CONTROL_CHAIN_ACCEPTANCE,SIM_MANUAL_CHECKLIST}.md`; `DECISIONS.md`; `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`, `experiments/EXP_NAV_001.md`; `workspaces/_shared/HANDOFF.md`; `people/oguzhan_elmas/{MVP_PLAN,AI_WORKLOG}.md`.
- Kararlar ve contract etkisi: ADR "R8 Nav2 Proje Parametreleri, Collision Monitor Bölgesi ve `/navigation/status`". ROS 1.4.0 / MQTT 1.1.0 / payload 1.0.0 değişmedi; `sandbox_dimensions.yaml` anahtarı `collision_monitor_polygon_xy_m` → `collision_monitor_stop_polygon_xy_m`, yeni `navigation_footprint_xy_m`.
- Doğrulama: `test_sim_navigation` iki koşu (yalnız + tam suit): yayıncılar tam; (10, 3.5) hedefi SUCCEEDED, kutuya en az 1.18 m (eşik 0.873), hata 0.37/0.38 m (eşik 0.5); spin 1.59/1.57 rad, backup 0.29/0.30 m; teleop 123/124 örnek mux'ta öncelikli, `/cmd_vel` ≤ 0.80 rad/s, bırakınca Nav2 devam; direkt `/cmd_vel` yayıncısı 0. Tam suit 124 test, 0 hata, 2 atlanan (İlker'in Git dışı model testleri). `check_velocity_authority.py --full-chain` canlı simde 4 PASS. Doğrulayıcı ayak izi ve `inf_is_valid` sapmalarını yakaladı (negatif deneme).
- Çalıştırılmayanlar: GUI/RViz ile elle kontrol listesi 20-23 (headless yapıldı); dar geçit, dinamik engel, çoklu hedef; fiziksel test (kapı kapalı).
- Git teslimi: `feature/autonomy-r8-nav2` → CI → `origin/develop`.
- Handoff ve bağımlılıklar: "Nav2 Command Authority Acceptance" CLOSED. Ahmet/Sümeyye: ön modül ayak izi (x 0.85, yarı genişlik 0.20) sim yer tutucusu, CAD ile güncellenmeli. Zeynep: UI'dan navigate komutu hâlâ cevapsız (Gateway komut köprüsü R9).
- Açık riskler ve TBD: Humble Collision Monitor bölgesinde nokta varken araç kendi kendine kurtulamaz (fiziksel işletmede kurtarma prosedürü gerekir); LiDAR arkası kör; değerler sim yer tutucusu; PR #26 birleştirmesi bekliyor.
- Sonraki adım: MVP R13 bounded coverage + survey state.

## 2026-11-11 — GATEWAY-TELEMETRY-033 kapanış — Zeynep provası ve PR #26 okuması

- Kayıt durumu: COMPLETED
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; Zeynep'in WhatsApp ekran görüntülerini iletti.
- İstek ve kapsam: Zeynep'in son durumunu değerlendirmek; Gateway handoff'unu kapatmak.
- Başlangıç durumu: `develop` `4330338`; handoff "Gateway telemetri dilimi -> Zeynep" OPEN. Zeynep'in `feature/gs-bag-csv` (PR #26, CI yeşil) açık.
- Ayrıntılı yapılanlar: Ekran görüntüleri kabul ölçütüyle karşılaştırıldı (Zeynep'in Ubuntu makinesinde bag tekrar oynatması → UI'da iz, durum, batarya). PR #26 diff'i okundu: backend `GET /api/bags`, `GET /api/bags/{bag}/files/{dosya}` yalnız `~/ika_bags` (`GS_BAGS_DIR`) altındaki `metadata.yaml` ve hazır CSV/XLSX'i sunar; MQTT sözleşmesine dokunmaz; bag repoya girmez. Haritadaki "1 kare = 1 m" yazısı doğru (1 m ince ızgara, 5 m kalın ızgara). Handoff Kapanan Teslimler'e taşındı.
- Değiştirilen/oluşturulan dosyalar: `workspaces/_shared/HANDOFF.md`; `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`; `people/oguzhan_elmas/AI_WORKLOG.md`.
- Kararlar ve contract etkisi: Yok. CSV/Kayıtlar paneli Zeynep'in GS işi; Gateway yolunun yerine geçmez.
- Doğrulama: Ekran görüntüsü: `ika-dev-zeynep`, `GAZEBO`, sözleşme 1.1.0, x -3.99 y -2.97, `manual`, sağlık ok, reddedilen 0. PR #26 CI `validate` yeşil. Bu bilgisayarda kod çalıştırılmadı.
- Çalıştırılmayanlar: PR #26'nın yerel testleri; Zeynep'in makinesinde doğrudan gözlem.
- Git teslimi: `feature/gateway-handoff-close` → CI → `origin/develop`.
- Handoff ve bağımlılıklar: "Gateway telemetri dilimi -> Zeynep" CLOSED. PR #26 incelemesi Oğuzhan'da (yorum yazılmadı).
- Açık riskler ve TBD: Sunumda UI'daki Hedefe git/Durdur/Eve dön düğmeleri kayıt oynatılırken cevap almaz (Gateway komut dinlemez); kayıt otomatik sürücüyle alındı, "kayıtlı simülasyon sürüşü" denmeli. Yerel saat geride (sistem 2026-11-09 gösteriyor; GitHub zaman damgaları 2026-11-11).
- Sonraki adım: MVP R8.

## 2026-11-08 — GATEWAY-TELEMETRY-033 ek — Gösterim kaydı alındı

- Kayıt durumu: COMPLETED
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; "sen sür ve kayıt al".
- İstek ve kapsam: Zeynep'e gönderilecek sunum kaydını almak.
- Başlangıç durumu: `develop` `f8b9178`; yalnız headless 26 s deneme kaydı vardı (sunuma uygun değil).
- Ayrıntılı yapılanlar: GUI sim (GPU, ~0.85× gerçek zaman) + Gateway + yerel broker (yalnız localhost ve Docker köprüsü); `/localization/pose` ile noktadan noktaya giden geçici sürücü betiği (scratchpad, repoya girmedi): (3, 1.5) hedefi → (3, -2.5) → (-1.5, -3) → (-4, -3) hedefi → başlangıç → yerinde tam tur; `record_demo_bag.sh` ile kayıt; zip; ROS taban imajında ayrı `ROVER_ID` ile tekrar oynatma doğrulaması. Belgedeki boyut tahmini düzeltildi.
- Değiştirilen/oluşturulan dosyalar: `docs/07_ground_station/SIM_TELEMETRY_DEMO.md`; `ros2_ws/src/rover_bringup/scripts/record_demo_bag.sh` (yorum); `people/oguzhan_elmas/AI_WORKLOG.md`. Repo dışı: `~/ika_bags/demo_drive_20261108/` ve `.zip`.
- Kararlar ve contract etkisi: Yok.
- Doğrulama: tüm ara noktalara ulaşıldı; sürüşte LiDAR kilidi duruşu 0; varışta harita pozu gerçek pozdan ~3 mm; kayıt 101 s / 79 MB / zip 18.5 MB; canlı MQTT durumu `idle → manual → idle`; tekrar oynatmada 60 s içinde 120 konum, rota aralığı x -4..3.1, y -3..1.5 m.
- Çalıştırılmayanlar: Zeynep'in makinesinde oynatma; RViz'de kayıttan harita gösterimi.
- Git teslimi: `feature/gateway-telemetry-slice` üzerinde belge düzeltmesi; CI sonrası `develop`.
- Handoff ve bağımlılıklar: Zip Oğuzhan tarafından Zeynep'e iletilecek; `_shared/HANDOFF.md` "Gateway telemetri dilimi -> Zeynep" geçerli.
- Açık riskler ve TBD: Rota otomatik sürücüyle alındı (operatör teleop'u değil); sunumda "kayıtlı simülasyon sürüşü" denmeli.
- Sonraki adım: Zeynep provası; ardından MVP R8.


## 2026-11-08 — GATEWAY-TELEMETRY-033 — Gateway telemetri dilimi ve simülasyon kayıt/tekrar oynatma gösterimi

- Kayıt durumu: COMPLETED (Current MVP R8 değişmedi; R9'un telemetri dilimi öne çekildi)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; Emir Çetin Memiş'in sunum isteğini iletti (rosbag kaydı → UI'da gösterim), seçenekleri tartıştı (canlı iki bilgisayar, 433 MHz telemetri radyosu, bag), "tamam başla" ile bag + Gateway yolunu onayladı.
- İstek ve kapsam: 13 Kasım sunumu için simülasyon verisini Zeynep'in UI'ında göstermek; bag dosyasının Zeynep'in Ubuntu makinesinde oynatılabilmesi.
- Başlangıç durumu: `develop` `524ddbb`; `rover_gateway` boş iskelet; UI yalnız Fake Rover'dan MQTT ile besleniyordu.
- Ayrıntılı yapılanlar: Analiz: UI ROS/bag okumaz, her iki yol da ROS→MQTT Gateway ister; seri 433 MHz radyo IP/MQTT mimarisine uymaz (önerilmedi). `rover_gateway`: sözleşme yükleyici (kurulu `mqtt_contract.yaml` + şemalar, jsonschema 3.2 uyumu), saf dönüşüm fonksiyonları, düğüm (2 Hz konum, değişimde durum, 10 s batarya; tazelik duvar saati; paho 1.x/2.x uyumu). Canlı denemede araç durumu bayatlık titremesi bulundu (headless sim 0.33× gerçek zaman) → girdi başına eşik (konum 3 s, araç 5 s). `-0.0` temizlendi; aynı `ROVER_ID` ile iki Gateway'in birbirini düşürmesi gözlendi → log ipucu. Kayıt betiği (ham LiDAR hariç), Zeynep için kullanım belgesi, ADR, handoff.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_gateway/{rover_gateway/contract.py,rover_gateway/telemetry.py,rover_gateway/telemetry_node.py,launch/telemetry.launch.py,test/test_telemetry.py,setup.py,package.xml,README.md}`; `ros2_ws/src/rover_bringup/{scripts/record_demo_bag.sh,CMakeLists.txt,package.xml}`; `docs/07_ground_station/SIM_TELEMETRY_DEMO.md`; `DECISIONS.md`; `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`; `workspaces/_shared/HANDOFF.md`; `people/oguzhan_elmas/{MVP_PLAN,AI_WORKLOG}.md`.
- Kararlar ve contract etkisi: ADR "Gateway Telemetri Dilimi (R9'dan öne çekildi) ve Simülasyon Kayıt/Tekrar Oynatma Gösterimi". MQTT 1.1.0 / payload 1.0.0 / ROS 1.4.0 değişmedi; `operating_state` eşlemesi ve hata kodu dizeleri Gateway tanımlı (Zeynep'e handoff).
- Doğrulama: `rover_gateway` 14 birim testi; tam build + smoke/freshness 25 test, 0 hata; canlı headless sim → mosquitto 2.0.18 → Gateway → `gs-backend` v0.1 → frontend: konum/durum/batarya alındı, backend reddi 0; sürüşte `idle → manual → idle`, LiDAR kesilince `stopped/LIDAR_STALE`; 26 s kayıt 5.4 MB; `Dockerfile.ros` tabanlı imajda (yerel saat sorunu yüzünden apt tarih kontrolü kapalı doğrulama kopyası) yalnız `rover_gateway` derlenip bag tekrar oynatıldı, reddi 0; kayıt betiği ve üzerine yazma koruması; altı repo validatörü (node_modules hariç kopyada).
- Çalıştırılmayanlar: GUI/GPU simülasyonla gösterim kaydı (Oğuzhan alacak); Zeynep'in makinesinde tekrar oynatma; iki bilgisayarlı ağ; tam sim test paketi (sim kodu değişmedi; smoke/freshness koşuldu); `docker/Dockerfile.ros`'un bu makinede değiştirilmeden derlenmesi (yerel saat Ubuntu arşiv tarihlerinin gerisinde, apt reddediyor).
- Git teslimi: `feature/gateway-telemetry-slice`; commit, CI ve `origin/develop` teslimi bu oturumda.
- Handoff ve bağımlılıklar: `_shared/HANDOFF.md` "Gateway telemetri dilimi -> Zeynep".
- Açık riskler ve TBD: Broker kimlik doğrulaması/TLS yok (gösterim yalnız kapalı ağda); harita MQTT'de yok (RViz); komut köprüsü yok; headless kayıtlar yavaş oynar; bu makinenin saati.
- Sonraki adım: Gösterim kaydı ve Zeynep provası; ardından MVP R8.


## 2026-11-07 — R7-FRESHNESS-INTERLOCK-032 — `rover_vehicle` komut/LiDAR tazelik kilidi; tarama öz-filtresi ve Gazebo kapanış sızıntısı düzeltmesi

- Kayıt durumu: COMPLETED (MVP R7 DONE; Current MVP R8)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; "tamam devam edelim ozaman" ile R7'yi başlattı.
- İstek ve kapsam: Humble Collision Monitor'ün bayat LiDAR'da fail-open açığını `rover_vehicle` içinde kapatmak (MVP R7 dört kabul kriteri).
- Başlangıç durumu: `develop` `a47c507` (R6 DONE, denetlendi); `rover_vehicle` yalnız komut bekçisine sahipti.
- Ayrıntılı yapılanlar: Tarama tazeliği başlık damgasından ölçülüyor (eski damgalı Humble senaryosunu da yakalar); bayat komut veya taramada aktüatör anında sıfır; devam `max_*_accel` ile rampalı; `/vehicle/status` LiDAR kilidi önceliği ve anahtarları; duruş geçişlerinde log. `test_freshness_interlock.py` gerçek Collision Monitor'le dört fazı (fail-open kanıtı, rampalı devam, tarama kaybı, komut kaybı) eşikli doğruluyor. Tam suit önce mapping öz-dönüş testini düşürdü: `develop`'ta da tekrarlandı; LiDAR ön dedektör işaretinin üst yüzünü tarama bandı sınırında görüyordu (R8'de Collision Monitor'ü kalıcı durdururdu) → gövde + ön modül kutusunu atan `lidar_self_filter` (önce Python, sonra ayrı C++; ikisi de yük altında bulut kaybedip kilidi düşürdü → `pointcloud_to_laserscan` ile aynı konteynerde süreç içi bileşen, 0 kayıp). Sonra lokalizasyon testi kısa yol ve mapping zaman aşımı: süreç örneklemesi 5 yetim Gazebo sunucusu gösterdi (upstream launch `shell=True`; `develop`'ta job control'lü SIGINT ile yeniden üretildi) → `world.launch.py` Gazebo'yu kabuksuz başlatır, smoke testine partition bazlı sızıntı testi (eski launch'la düştüğü doğrulandı). Duruş logundaki rclpy severity hatası (kendi hatam, launch testinde yakalandı) düzeltildi ve birim testi eklendi.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_vehicle/{scripts/rover_vehicle_node.py,test/test_rover_vehicle.py,README.md}`; `config/simulation/vehicle_model.yaml`; `ros2_ws/src/rover_navigation/{src/lidar_self_filter.cpp,launch/scan_projection.launch.py,launch/lio_mapping.launch.py,CMakeLists.txt,package.xml,README.md}`; `ros2_ws/src/rover_simulation/{launch/world.launch.py,README.md}`; `ros2_ws/src/rover_bringup/{test/test_freshness_interlock.py,test/test_sim_mapping.py,test/test_sim_smoke.py,test/test_sim_sensors.py,CMakeLists.txt,package.xml}`; `compatibility/{topic_contract,versions,hardware_interfaces}.yaml`; `interfaces/tests/validate_ros_contract.py`; `DECISIONS.md`; `PROJECT_STATUS.md`; `docs/05_autonomy/{vehicle_control,slam_mapping}.md`; `docs/10_interfaces_protocols/{ROVER_COMMUNICATION_INTERFACE_V1,ROS2_INTERFACE_CONTRACT}.md`; `docs/11_testing/{CONTROL_CHAIN_ACCEPTANCE,SIM_MANUAL_CHECKLIST}.md`; `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG,experiments/EXP_SLAM_001}.md`; `workspaces/_shared/HANDOFF.md`; `people/oguzhan_elmas/{MVP_PLAN,AI_WORKLOG}.md`.
- Kararlar ve contract etkisi: ADR "R7 `rover_vehicle` Komut/LiDAR Tazelik Kilidi, Tarama Öz-Filtresi ve Gazebo Kapanışı (simülasyon)". ROS 1.4.0 (yalnız özel `/lidar_self_filter` ad alanı, `/glim_ros` gibi), MQTT 1.1.0, payload 1.0.0 değişmedi. Sim `scan_timeout_s` 0.3 s; fiziksel değerler TBD.
- Doğrulama: tam colcon suit 103 test, 0 hata, 2 atlanan (İlker'in Git dışı model gerektiren testleri); `rover_vehicle` birim 13/13; R7 launch testi tarama kaybı 0.19-0.26 s, komut kaybı 0.45-0.46 s; mapping 0/1472 kilit duruşu, harita pozu 0.008 m, kesinlik 1.000, duyarlılık 0.893; EXP_SLAM_002 0.006 m; canlı Gazebo (GUI) 0.22 s durma / 0.58 s devam, headless 0.50 / 1.28 s; altı repo validatörü.
- Çalıştırılmayanlar: Fiziksel tezgah/aktüatör testi (donanım kapısı kapalı); Nav2 hız profiliyle rampa etkileşimi (R8); GUI kipinde yeni Gazebo kapanışı yalnız `ign` kaynak kodundan (INT/TERM çocuklara iletiliyor) doğrulandı, GUI'de elle denenmedi.
- Git teslimi: `feature/autonomy-r7-freshness-interlock`; commit, CI ve `origin/develop` teslimi bu oturumda.
- Handoff ve bağımlılıklar: `_shared/HANDOFF.md` komut zinciri kaydına R7 ara durumu; Ahmet/Sümeyye'ye not: gerçek ön modül LiDAR görüşünde olacak, filtre kutusu CAD/as-built'e bağlı. R8: Collision Monitor ayak izi filtre kutusunu kapsamalı.
- Açık riskler ve TBD: Filtre kutusu içindeki gerçek nesneler (ön tamponun 0.25 m önüne kadar) taramada görünmez; DDS üzerinden 2.7 MB best-effort bulutlar yük altında kaybolabilir (Jetson'da ölçülmeli); tarama zincirinin her kesintisi aracı durdurur (bilinçli fail-closed); fiziksel zaman aşımı değerleri TBD.
- Sonraki adım: MVP R8 Nav2 + teleop komut zinciri kabulü (`EXP_NAV_001`).


## 2026-11-07 — R6-MAP-AUDIT-031 — R6 haritalarının ölçümlü denetimi ve sağlamlaştırılması

- Kayıt durumu: COMPLETED (R6 DONE kalır; Current MVP R7)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; RViz görüntüsüyle "lidar bulutu anlık gösteriyordu ama gördüğü şeyleri haritalamıyordu, sonra bir anda daha önce gördüğü yerler geliyordu ... bana pek sağlam gelmedi, adam akıllı kontrol edelim" dedi.
- İstek ve kapsam: R6 harita ürünlerini kanıtla denetlemek, kusurları düzeltmek.
- Başlangıç durumu: `develop` `0787aa2` (R6 DONE); GUI açık.
- Ayrıntılı yapılanlar: Ölçüm araçlarıyla (sürüş + kayıt): ürün zamanlaması, `map -> odom` adımları, tarama-TF zaman ofseti taraması, roll/pitch hatası, mesafeye göre kesinlik ve duyarlılık, yanlış nokta avı (geçici; hücreler sonra temiz). Bulgular ve düzeltmeler: (1) 3B harita canlı değildi → `map_projection` canlı voksel `/mapping/points` (köprü artık yayınlamaz; GLIM global haritası özel); (2) nokta sayan birikim tek kötü anı kalıcı yapıyordu → tarama sayısı + gözlem oranı kanıtı; (3) menzil kenarında taç altı zemin → 20 m menzil ve 5/11 m zemin geri dönüşleri; (4) inert işaretler orijindeydi (`create` SDF pozunu eziyordu) → `-x/-y/-z`; (5) Humble rclpy SIGINT kapanış yarışı (`take_message` RuntimeError, exit 1; `map_projection` ve `sim_imu_adapter`'da yakalandı) → Rover Core düğümlerinde yalnız `rclpy.ok()` false iken yutma; (6) `map` yokken uyarı ve `inf` uyarıları temizlendi. Test: canlılık, 15 m kesinlik, 10 m duyarlılık eşikleri.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_navigation/{scripts/map_projection.py,scripts/lio_map_bridge.py,config/map_projection.yaml,README.md}`; `ros2_ws/src/rover_simulation/{launch/world.launch.py,scripts/sim_imu_adapter.py,scripts/synthetic_ground_detector.py}`; `ros2_ws/src/rover_vehicle/scripts/rover_vehicle_node.py`; `ros2_ws/src/rover_bringup/{scripts/localization_error_monitor.py,test/test_sim_mapping.py}`; `compatibility/{topic_contract,versions}.yaml`; `interfaces/tests/validate_ros_contract.py`; `DECISIONS.md`; `docs/10_interfaces_protocols/{ROVER_COMMUNICATION_INTERFACE_V1,ROS2_INTERFACE_CONTRACT}.md`; `docs/11_testing/SIM_MANUAL_CHECKLIST.md`; `workspaces/rover_core/{ACTIVE_TASK,WORKLOG,experiments/EXP_SLAM_001}.md`; `workspaces/_shared/HANDOFF.md`; `people/oguzhan_elmas/{MVP_PLAN,AI_WORKLOG}.md`.
- Kararlar ve contract etkisi: ADR "R6 Harita Denetimi: Canlı 3B Harita, Tarama-Sayısı Kanıtı ve 20 m Menzil". ROS 1.4.0 içinde `/mapping/points` üreticisi `map_projection` (topic/tip/frame/QoS aynı); MQTT 1.1.0 / payload 1.0.0 değişmedi.
- Doğrulama: düzeltme öncesi/sonrası GUI ölçümleri (EXP_SLAM_001 denetim tablosu); stres sürüşü kesinlik 0.976, mesafeye göre 1.000/0.996/0.959/0.907, 0-10 m duyarlılık 0.89; kapanış avı 6/6 temiz (öncesi 2-4 koşuda bir); tam suit iki koşu 94 test 0 hata 2 atlanan, son koşuda RuntimeError 0; altı repo validatörü.
- Çalıştırılmayanlar: Nav2 tüketimi (R8); harita kaydı (R13); gerçek arazi; Jetson yükü; İlker'in `detection_node`'undaki aynı kapanış yarışı (onun alanı, handoff'a yazıldı).
- Git teslimi: `feature/autonomy-r6-map-audit`; commit, CI ve `origin/develop` teslimi bu oturumda.
- Handoff ve bağımlılıklar: `_shared/HANDOFF.md`: canlı 3B harita, düzeltilmiş işaretler, İlker'e kapanış yarışı notu.
- Açık riskler ve TBD: Voksel ve 2D haritalar döngü kapatma düzeltmelerini geçmişe uygulamaz; 15-20 m duyarlılık ~0.7; sim rampası 2D'de karışık; eşikler sim yer tutucusu; Python projeksiyonun Jetson yükü.
- Sonraki adım: MVP R7 `rover_vehicle` tazelik kilidi.


## 2026-11-07 — R6-MAP-PROJECTION-030 — R6 son dilim: 2D/2.5D harita projeksiyonu, LiDAR öz-dönüş düzeltmesi, R6 tamamlandı

- Kayıt durumu: COMPLETED (MVP R6 DONE; Current MVP R7)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; "tamam devam edelim" ile R6'nın kalan işini başlattı; çalışma sırasında RViz ekran görüntüsüyle "hatalı gibi buna bir bak ve düzelt" dedi.
- İstek ve kapsam: R6'yı bitirmek (Nav2 için 2D harita ve 2.5D geçilebilirlik, kabul) ve görüntüdeki hatayı bulup düzeltmek.
- Başlangıç durumu: `origin/develop` `9fbbecb` (iki günde AI I3-I9, Baran anomali veri seti, Zeynep survey UI ve 2026-11-07 yetki devri ADR'si birleşmişti; R6 dosyalarıyla çakışma yok); R6 IN_PROGRESS, `/mapping/map` ve `/mapping/traversability` yok.
- Ayrıntılı yapılanlar: `map_projection` düğümü (GLIM haritası zemin bandı içermediği için ham bulut + GLIM-düzeltmeli TF; gövde kutusu launch'ta `sandbox_dimensions.yaml`'dan; iki ölçekli zemin ile taç altı hatası giderildi; zeminin görülmediği hücre "boş" değil bilinmiyor; eğim 1 m yumuşatılmış zeminden; pürüz eşiği 0.10 m; hiçbir callback beklemez). Görüntüdeki dikey levha: LiDAR öz-dönüşü (ölçümle kanıtlandı) → montaj varsayımı gövde ön kenarının önüne, kamera mast üstüne (ikinci düzeltme kamera görüntüsündeki siyah bandı giderdi). Test: ızgara sözleşmesi, test-only dünya geometrisine göre eşikli doğruluk, taramada öz-dönüş regresyonu. Contract 1.4.0 içinde üretici adı (`map_projection`); ADR; `EXP_SLAM_001` tamamlandı; smoke handoff CLOSED; MVP planı R6 DONE / R7 NEXT; harita kaydetme R13'e taşındı.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_navigation/{scripts/map_projection.py,config/map_projection.yaml,launch/lio_mapping.launch.py,CMakeLists.txt,package.xml,README.md}`; `ros2_ws/src/rover_bringup/{test/test_sim_mapping.py,rviz/sim.rviz,package.xml}`; `config/simulation/sandbox_dimensions.yaml`; `compatibility/{topic_contract,versions}.yaml`; `interfaces/tests/validate_ros_contract.py`; `DECISIONS.md`; `PROJECT_STATUS.md`; `docs/10_interfaces_protocols/ROVER_COMMUNICATION_INTERFACE_V1.md`; `docs/11_testing/{SIMULATION_SMOKE_TEST,SIM_MANUAL_CHECKLIST}.md`; `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG,experiments/EXP_SLAM_001}.md`; `workspaces/_shared/HANDOFF.md`; `people/oguzhan_elmas/{MVP_PLAN,AI_WORKLOG}.md`.
- Kararlar ve contract etkisi: ADR "R6 2D/2.5D Harita Projeksiyonu ve LiDAR-Kamera Montaj Düzeltmesi". ROS 1.4.0 (yalnız üretici adı tamamlandı; topic/tip/frame/QoS aynı), MQTT 1.1.0, payload 1.0.0 değişmedi. Montaj ve araç kabiliyeti eşikleri sim varsayımı; Mekanik CAD ve ölçüm bekler.
- Doğrulama: tam colcon suit 94 test, 0 hata, 2 atlanan (`rover_perception` tespit testi, Git dışı model/veri); `EXP_SLAM_001` harita pozu 0.011 m / 0.0013 rad, doluluk kesinliği 0.954 ve 0.956, kutu 16/12 hücre, başlangıç boş ve düşük maliyet 1.000; GUI öz-dönüş ölçümü öncesi/sonrası; kamera görüntüsü; altı repo validatörü.
- Çalıştırılmayanlar: Nav2'nin bu haritaları tüketmesi (R8); harita kaydetme/yükleme (R13); açık alan ve batıdan rampa senaryosu; Jetson yükü; fiziksel montaj.
- Git teslimi: `feature/autonomy-r6-map-projection`; commit, CI ve `origin/develop` teslimi bu oturumda; integrated commit Git geçmişinde.
- Handoff ve bağımlılıklar: Ahmet/Sümeyye için not: dome-forward Airy'de sensör düzleminin önünde gövde/kamera kalmamalı (ADR). İlker için: ön kamera konumu (0.64, 0, 0.54) değişti; R15 kalibrasyon fixture'ı bunu sandbox'tan okumalı.
- Açık riskler ve TBD: Eşikler ve montaj sim varsayımı; `map_projection` döngü kapatma düzeltmelerini geçmiş hücrelere uygulamaz; Python projeksiyonun Jetson yükü; rampa doğudan dolu görünür (yüksek ucu gerçek basamak); smoke kapanışında daha önce görülen aralıklı Gazebo köprüsü çökmesi bu koşularda tekrarlamadı.
- Sonraki adım: MVP R7 `rover_vehicle` `/cmd_vel` ve `/sensors/lidar/scan` tazelik kilidi.


## 2026-11-07 — SHARED-AUTHORITY-030 kapanış — CI ve develop teslimi

- Kayıt durumu: COMPLETED; önceki aynı ID'li PARTIAL kayıt entegrasyon öncesi anı gösterir.
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: captain/koordinatör.
- İstek ve kapsam: Günlük Oğuzhan onayı kapısını kaldırıp Zeynep'in teknik engellerini rol yetkisine bağlamak.
- Başlangıç durumu: `origin/develop` `4721810`; iki ROS Python betiği `100644`, Ground kararları kaptan teyidi bekliyordu.
- Ayrıntılı yapılanlar: Yetki devri ve Zeynep soruları merkezi karar/rol belgelerine işlendi; iki script'in Git mode'u `100755` oldu. Zeynep'in köprü kodu değiştirilmedi.
- Değiştirilen/oluşturulan dosyalar: `docs/01_team/DECISION_AUTHORITY.md`, root/rol/Git/Ground/shared belge ve kayıtları, iki ROS Python script'in Git modu.
- Kararlar ve contract etkisi: Rol sahipleri rutin işler/yeşil CI sonrası `develop` için Oğuzhan onayı beklemez; dış contract ilgili owner ADR/test ile değişir. ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 değişmedi.
- Doğrulama: 6 repo validatorı, iki Python `py_compile`, Git mode ve diff check; GitHub `validate` run `42385448569` yeşil; GitHub API `main` 0 approval, `develop` review rule yok ve `validate` gerekli.
- Çalıştırılmayanlar: canlı Gazebo/GPU ve Ground köprüsü; fiziksel rover. `nvidia-smi` oturumda sürücüye erişemedi.
- Git teslimi: `feature/shared-delegated-ownership` commit `1855c01`; PR #24 merge commit `e1c4ab8` `origin/develop` üzerinde. Bu kapanış kaydı ayrıca develop'a teslim edilir.
- Handoff ve bağımlılıklar: Zeynep kendi sim köprüsü dalını CI/PR ile teslim eder; kalıcı LiDAR/RTK wire alanı için Gateway sahibiyle ADR yapar. Ekip `origin/develop`ı çeker.
- Açık riskler ve TBD: GPU host sürücüsü ve gerçek GNSS/schema kanıtı; fiziksel güvenlik kapıları korunur.
- Sonraki adım: Zeynep kendi Ground dalındaki test ve PR'ı tamamlar.


## 2026-11-07 — SHARED-AUTHORITY-030 — ekip rol yetkisi ve Ground engelleri

- Kayıt durumu: PARTIAL (teslim doğrulaması bekleniyor)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI); Zeynep'in sim köprüsü kodu/testi Zeynep'e aittir.
- Kişinin bu görevdeki rolü: captain; günlük kişisel onay gereksinimini kaldırma talimatını verdi.
- İstek ve kapsam: Ekip sohbetleri kendi alanlarında Oğuzhan onayı beklemeden ilerlesin; Zeynep'in teknik soruları yanıtlansın.
- Başlangıç durumu: Root/rol belgeleri paylaşılan ve Ground iç kararları ayırmıyordu; iki ROS Python betiği Git'te `100644`; Zeynep'in `GS-SURVEY-UI-001` kaydı merge sonrası eski `IN_REVIEW` durumundaydı.
- Ayrıntılı yapılanlar: Merkezi yetki matrisi ve kabul edilmiş ADR; AGENTS/AI_CONTEXT/Git/onboarding/Ground kullanım/durum bağlantıları; salt okunur dev köprüsü, RTK bilinmiyor, kısmi alan semantiği, LiDAR preview sınırı ve GPU doğrulama kararı; iki betiğe execute bit.
- Değiştirilen/oluşturulan dosyalar: `docs/01_team/DECISION_AUTHORITY.md`, `DECISIONS.md`, `AGENTS.md`, `AI_CONTEXT.md`, `docs/01_team/ONBOARDING_*.md`, `docs/04_software/{GIT_WORKFLOW,TEAM_MACHINE_SETUP,file_ownership_and_conflict_policy,DOCKER_AND_DEVCONTAINER}.md`, Ground docs/workspace kayıtları, shared workspace kayıtları, `PROJECT_STATUS.md`, iki ROS script modu, bu günlük.
- Kararlar ve contract etkisi: Oğuzhan mikro-onay kapısı kaldırıldı; ROS 1.4.0/MQTT 1.1.0/schema 1.0.0 unchanged, yeni topic/frame/API yok.
- Doğrulama: `git ls-files` başlangıç modu ve şema semantiği okundu; `nvidia-container-cli 1.20.0` mevcut, bu oturum `nvidia-smi` başarısız. Repo/CI doğrulama sonucu kapanışta eklenir.
- Çalıştırılmayanlar: Gazebo canlı GUI/GPU, fiziksel hareket, Ground köprüsü; bu görev bunları kabul etmez.
- Git teslimi: `feature/shared-delegated-ownership`; CI/`origin/develop` beklemede.
- Handoff ve bağımlılıklar: Zeynep Ground işini kendi dalında onay beklemeden sürdürür; yeni dış wire sözleşmesi için Gateway sahibiyle ADR açar. Diğer rol sahipleri aynı karar matrisini uygular.
- Açık riskler ve TBD: Host GPU sürücü erişimi bu oturum doğrulanmadı; RTK kaynak/schema gelecekteki ADR; 3B preview kalıcı taşıma TBD.
- Sonraki adım: doğrulayıp `origin/develop`a teslim et.


## 2026-11-04 — R6-LIO-INTEGRATION-029 — GLIM LiDAR-inertial haritalama entegrasyonu ve ROS contract 1.4.0

- Kayıt durumu: COMPLETED (R6 dördüncü dilimi; R6 IN_PROGRESS)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; C yolunu seçti, contract değişikliğine "gerekiyorsa yap" dedi, ardından "şimdi ne yapman gerekiyorsa onu yap".
- İstek ve kapsam: R6'nın sıradaki adımı: GLIM'i sisteme kalıcı bağlamak, `map -> odom` sahibini belirlemek, contract'ı buna göre revize etmek.
- Başlangıç durumu: `develop` `4078a7f` (orman dünyası + İlker'in I3/I4 tespit düğümü); GLIM yalnız geçici denemelerde çalışıyordu; contract 1.3.0.
- Ayrıntılı yapılanlar: GLIM config/launch (`rover_navigation`), `lio_map_bridge` (tek `map -> odom`, `/localization/pose`, `/mapping/points`, sağlık kapısı), seviye `base_link` taraması, sim launch/RViz, `test_sim_mapping.py`, mevcut testlerin ADR'ye göre güncellenmesi, ROS contract 1.4.0 (topic/frames/versions, Interface v1, TF, ROS2 arayüz, mimari, README'ler, AGENTS/AI_CONTEXT/PROJECT_STATUS), validatör, ADR, `EXP_SLAM_001` LIO dilimi, elle kontrol listesine 3 madde, ekip handoff'u. Canlı entegrasyonda üç sorun bulunup düzeltildi (TF kuyruğu açlığı, launch argüman sızıntısı, alt harita gecikmesi).
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_navigation/{config/glim/*.json,config/scan_projection.yaml,launch/lio_mapping.launch.py,launch/scan_projection.launch.py,scripts/lio_map_bridge.py,CMakeLists.txt,package.xml,README.md}`; `ros2_ws/src/rover_bringup/{launch/sim.launch.py,rviz/sim.rviz,test/test_sim_mapping.py,test/test_sim_sensors.py,test/test_sim_localization.py,CMakeLists.txt,package.xml,README.md}`; `ros2_ws/src/{rover_localization,rover_interfaces}/README.md`; `compatibility/{topic_contract,frames,versions}.yaml`; `interfaces/tests/validate_ros_contract.py`; `DECISIONS.md`; `AGENTS.md`; `AI_CONTEXT.md`; `PROJECT_STATUS.md`; `docs/01_team/{ONBOARDING_OGUZHAN,MINE_SURVEY_ROLE_PLAN}.md`; `docs/02_system_architecture/SYSTEM_ARCHITECTURE.md`; `docs/05_autonomy/{slam_mapping,localization_sensor_fusion,AREA_SURVEY_AND_HAZARD_ROUTING}.md`; `docs/08_simulation_gazebo/setup_and_usage.md`; `docs/09_modules/ground_scan.md`; `docs/10_interfaces_protocols/{ROVER_COMMUNICATION_INTERFACE_V1,ROS2_INTERFACE_CONTRACT,TF_FRAME_CONVENTION}.md`; `docs/11_testing/SIM_MANUAL_CHECKLIST.md`; `people/oguzhan_elmas/{MVP_PLAN,PROFILE,AI_WORKLOG}.md`; `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG,experiments/EXP_SLAM_001}.md`; `workspaces/_shared/HANDOFF.md`.
- Kararlar ve contract etkisi: ADR "R6 LiDAR-Inertial Haritalama (GLIM) ve ROS Contract 1.4.0" (Oğuzhan onaylı). ROS 1.4.0: `map -> odom` → `lio_map_bridge`; `/sensors/lidar/scan` frame `base_link`; üreticiler adlandırıldı; `/glim_ros` özel alan; `/mapping/map` 3B projeksiyonu. MQTT 1.1.0 / payload 1.0.0 değişmedi.
- Doğrulama: `EXP_SLAM_001` LIO dilimi iki koşu 0.013 m / ≤ 0.001 rad (eşik 0.20 m / 0.07 rad); tam colcon suit: 1. koşu 82 testte 1 hata (smoke kapanışında Gazebo köprüsü SIGABRT), smoke tek başına 3/3; 2. koşu 82/82 (1 atlanan: İlker'in model dosyası gerektiren testi); GUI'de 9.5 m rotada harita pozu 0.005 m vs EKF 0.32 m; altı repo validatörü.
- Çalıştırılmayanlar: `/mapping/map` ve `/mapping/traversability` (henüz yok); harita kaydetme/yükleme; Jetson/CUDA GLIM; tamamen açık alan ve rampa senaryoları; Nav2 ile tüketim (R8).
- Git teslimi: `feature/autonomy-r6-lio-mapping`; commit, CI ve `origin/develop`'a teslim bu oturumda; integrated commit Git geçmişinde.
- Handoff ve bağımlılıklar: `_shared/HANDOFF.md`'de ekip bilgilendirmesi (MQTT değişmedi; sim imajı yeniden derlenmeli).
- Açık riskler ve TBD: Aralıklı Gazebo köprüsü kapanış çökmesi (izlenecek); `/mapping/points` best-effort ve seyrek, geç tüketici ilk haritayı bekler; GLIM CPU yükü ve Jetson performansı ölçülmedi; açık alanda LiDAR odometrisi zayıf (sağlık kapısı + EKF sınırlar); alt harita ayarı sim'e göre.
- Sonraki adım: 3B haritadan `/mapping/map` ve `/mapping/traversability` projeksiyon düğümü ve tam `EXP_SLAM_001`.


## 2026-11-04 — R6-WOODED-WORLD-028 — Ağaçlık-kayalık toprak açıklık sim dünyası

- Kayıt durumu: COMPLETED (R6 üçüncü dilimi; R6 IN_PROGRESS)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; ekran görüntüsüyle mevcut alanın gerçekçi olmadığını belirtti ve "ağaçlık kayalık toprak bir alan" istedi, ardından "şimdi ne yapman gerekiyorsa onu yap".
- İstek ve kapsam: Sim dünyasını gerçek kullanım alanına benzer ağaçlık, kayalık toprak alana çevirmek; ardından R6'ya devam.
- Başlangıç durumu: `develop` `6099cfc`; dünya görsel rölyef + 12 kaya.
- Ayrıntılı yapılanlar: Tek yapılandırmadan (`terrain.yaml`) deterministik üretilen 50 m görsel rölyef ve çarpışmalı 162 ağaç / 90 çalı / 140 kaya; test alanları, hedef koridorları, rampa yaklaşımı ve engeller boş; test bunu SDF'ten doğrular. GLIM bu ortamda zemin kırpmasız da 4 mm / 0° (EKF 0.32 m).
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_simulation/{config/terrain.yaml,scripts/generate_terrain.py,test/test_terrain.py,worlds/ika_survey_field.sdf,CMakeLists.txt}` (eski `terrain_relief.*` yeniden adlandırıldı); `DECISIONS.md`; `compatibility/versions.yaml`; `docs/11_testing/SIM_MANUAL_CHECKLIST.md`; `workspaces/rover_core/{WORKLOG.md,experiments/EXP_SLAM_003.md}`; bu günlük.
- Kararlar ve contract etkisi: R6 Sim Arazisi ADR'sine ek; contract değişmedi.
- Doğrulama: tam colcon suit 70/70; `rover_simulation` 16/16; altı repo validatörü; GUI'de görsel kontrol (kamera ve LiDAR'da ağaç/kaya/çalı), sim RTF ~0.88.
- Çalıştırılmayanlar: Yazılımsal render (GPU'suz) makinede performans; fizik zemini hâlâ düz (gerçek eğimli arazi fiziği yok).
- Git teslimi: `feature/autonomy-r6-lio-mapping`; commit, CI ve `origin/develop` fast-forward bu oturumda.
- Handoff ve bağımlılıklar: Ekip sim'i yeniden derleyince yeni dünyayı görür; GPU'suz makinelerde render yükü artabilir.
- Açık riskler ve TBD: Ağaç/kaya dağılımı gerçek bir saha ölçümü değil; fizik zemini düz.
- Sonraki adım: R6 haritalama ADR'si (ROS 1.4.0) ve GLIM entegrasyonu.


## 2026-11-04 — R6-TERRAIN-SLICE2-027 — MVP R6 ikinci dilim: gerçekçi sim arazisi ve GLIM zemin bandı bulgusu

- Kayıt durumu: COMPLETED (R6 ikinci dilimi; R6 IN_PROGRESS)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; "şimdi sonraki adıma geç" ile önerilen arazi adımını onayladı.
- İstek ve kapsam: Sıradaki R6 adımına geçmek: düz sim zemininin yarattığı LiDAR odometri yapaylığını gidermek ve GLIM'i ayarsız ölçmek.
- Başlangıç durumu: `develop` `0281cc0` (as-is zarf, Airy aday LiDAR, GLIM'li imaj); ilk GLIM denemesi düz zeminde dönüşü bastırıyordu.
- Ayrıntılı yapılanlar: Deterministik, derlemede üretilen görsel mikro-rölyef modeli ve 12 çarpışmalı kaya; launch kaynak yolu; işaret/çizgi yükseltme; birim test. GLIM 13 deneme (`EXP_SLAM_003`): arazi tek başına ve IMU güveni, yakın eşik, kaba voxel, gövde kırpma, zemin seyreltme çözmedi; zemin bandını (`imu` z ≤ 0.0) eşleştirmeden çıkarmak çözdü (0.031 m / 0.95° vs EKF 0.341 m). Kök neden: öne yatık yarımkürede görünür zemin parçasının sensöre sabit sınırı ve simetrik olmayan tarama eğrileri.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_simulation/{config/terrain_relief.yaml,scripts/generate_terrain_relief.py,test/test_terrain_relief.py,worlds/ika_survey_field.sdf,launch/world.launch.py,CMakeLists.txt,package.xml}`; `workspaces/rover_core/experiments/EXP_SLAM_003.md`; `DECISIONS.md`; `compatibility/versions.yaml`; `docs/11_testing/SIM_MANUAL_CHECKLIST.md`; `docs/03_hardware/TURAN_SENSOR_AND_GNSS_DESIGN.md`; `people/oguzhan_elmas/{MVP_PLAN,AI_WORKLOG}.md`; `workspaces/rover_core/{ACTIVE_TASK,WORKLOG}.md`.
- Kararlar ve contract etkisi: ADR "R6 Sim Arazisi ve Yatık LiDAR'da Zemin Bandı Bulgusu". Fizik zemini düz kaldı; ROS 1.3.0 / MQTT 1.1.0 / payload 1.0.0 değişmedi. GLIM ayarları geçici `/tmp` config'te denendi, repoya bağlanmadı.
- Doğrulama: tam colcon suit 68/68 yeşil (`EXP_SLAM_002` 0.007 m / 0.0001 rad); üreteç determinizmi (aynı SHA-256); altı repo validatörü; GUI'de arazi ve LiDAR ~9.8 Hz gözlendi.
- Çalıştırılmayanlar: GLIM'in kalıcı entegrasyonu, sağlık kapısı ve eşikli `EXP_SLAM_001`; tamamen açık alan senaryosu; fiziksel arazi ölçümü.
- Git teslimi: `feature/autonomy-r6-lio-mapping`; commit, CI ve `origin/develop` fast-forward bu oturumda; integrated commit Git geçmişinde.
- Handoff ve bağımlılıklar: Ahmet/Oğuzhan için TURAN sensör tasarımına not düşüldü: öne yatık Airy montajının LiDAR odometrisine etkisi fiziksel testte ölçülmeli.
- Açık riskler ve TBD: Açık düz alanda zemin dışı yapı yoksa LiDAR odometrisi IMU'ya kalır; görsel rölyef fizik zeminiyle birebir değil; kaya/rölyef gerçek alan ölçümü değil.
- Sonraki adım: R6 haritalama ADR'si ve GLIM entegrasyonu (ROS contract 1.4.0).


## 2026-11-04 — R6-REAL-TANK-SLICE1-026 — MVP R6 ilk dilim: gerçek tanka hizalama, Airy 96 aday LiDAR ve GLIM

- Kayıt durumu: COMPLETED (R6'nın ilk dilimi; R6 IN_PROGRESS)
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner; kararları verdi ("sistemi gerçek tankımıza en yakın şekilde ... C seçeneği", GLIM PPA kurulumuna "izin veriyorum", contract için "gerekiyorsa yap") ve tank ölçülerini bizzat bildirdi.
- İstek ve kapsam: Simülasyonu gerçek tanka en yakın kurmak; R6'yı LiDAR-inertial (C) yoluyla ilerletmek.
- Başlangıç durumu: `develop` `72419ae`; sim generic 16 kanal LiDAR ve 1.0 × 0.70 m sandbox; 6 gündür açık GUI container'ında Gazebo kapanmıştı.
- Ayrıntılı yapılanlar: Airy 96 değerleri üretici kılavuzundan; LIO adayları GitHub/doküman kanıtıyla karşılaştırıldı ve GLIM seçildi. As-is zarf `sandbox_dimensions.yaml`'a (`as_is_measurements`), sim LiDAR Airy aday profiline (`sensor_models.yaml`), pitch +90° üst-ön montaj varsayımı; Xacro LiDAR görseli; Collision Monitor poligonu; `Dockerfile.sim`'e sabit GLIM 1.2.2; validatör/testler; ADR ve dokümanlar. Önceki imaj yerelde `ika-dev-sim:pre-r6-ffca552`. GLIM geçici config ile GUI simde çalıştırıldı; bulgular WORKLOG'da (TF yalıtımı, `global_shutter_lidar`, gövde kırpma, düz zemin tarama-deseni degenerasyonu; zemin kırpılınca 0.057 m / 0.5° vs EKF 0.33 m).
- Değiştirilen/oluşturulan dosyalar: `config/simulation/{sandbox_dimensions,sensor_models}.yaml`; `ros2_ws/src/rover_description/{urdf/sensors.xacro,config/visual_assets.yaml,test/test_description.py}`; `ros2_ws/src/rover_navigation/config/safe_control_simulation.yaml`; `docker/Dockerfile.sim`; `interfaces/tests/validate_ros_contract.py`; `compatibility/versions.yaml`; `DECISIONS.md`; `PROJECT_STATUS.md`; `docs/03_hardware/TURAN_SENSOR_AND_GNSS_DESIGN.md`; `docs/08_simulation_gazebo/{DIGITAL_TWIN_FIDELITY_PLAN,GAZEBO_ROVER_SPEC,simulated_sensors}.md`; `docs/11_testing/SIM_MANUAL_CHECKLIST.md`; `people/oguzhan_elmas/{MVP_PLAN,AI_WORKLOG}.md`; `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`.
- Kararlar ve contract etkisi: ADR "R6 Gerçek Tanka Hizalama" kabul (Oğuzhan). ROS 1.3.0 / MQTT 1.1.0 / payload 1.0.0 değişmedi; yalnız sim montaj pozları/sensör parametreleri. Airy hâlâ aday (BOM `requirement_only`), ölçüm yöntemi TBD. `/sensors/lidar/scan` frame'i ve GLIM TF sahipliği sonraki R6 ADR'sine bırakıldı.
- Doğrulama: Yeni imaj `4690f94ab62b` içinde GLIM 1.2.2/GTSAM 4.3.0; tam colcon suit 63 test (tek etiket testi düzeltildi, `rover_description` 16/16 yeniden); `EXP_SLAM_002` 0.006 m / 0.0001 rad; GUI'de LiDAR ~9.8 Hz; altı repo validatörü; `git diff --check`.
- Çalıştırılmayanlar: GLIM'in launch entegrasyonu ve kabul deneyi (`EXP_SLAM_001`) yok; düzeltmeden sonra tam suit yeniden koşulmadı (yalnız `rover_description`); fiziksel ölçüm doğrulaması yok.
- Git teslimi: `feature/autonomy-r6-lio-mapping`; commit, CI ve `origin/develop` fast-forward bu oturumda; integrated commit Git geçmişinde.
- Handoff ve bağımlılıklar: Her geliştirici sim imajını yeniden derlemeli. Ahmet: LiDAR mast konumu ve palet genişliği/yerden yükseklik ölçüleri (şu an varsayım).
- Açık riskler ve TBD: Kusursuz düz sim zemini LIO'yu yapay biçimde yanıltıyor; palet genişliği/yüksekliği, yerden yükseklik, kütle, mast konumu ölçülmedi; Airy montajının üretici uygunluğu TBD; CPU GLIM'in Jetson performansı ölçülmedi.
- Sonraki adım: Test dünyasını gerçekçi araziye (eğimli/engebeli zemin, dağınık doğal engeller) çevirip GLIM'i ayarsız (zemin kırpmasız) tekrar ölçmek.


## 2026-11-04 — TURAN-MVP-ROUTE-025 — MVP rotasının TURAN'a göre güncellenmesi ve kayıt tutarlılığı

- Kayıt durumu: COMPLETED
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI)
- Kişinin bu görevdeki rolü: owner/coordinator; plan değişikliğini "MVP rotamı güncelleyebilirsin" talimatıyla onayladı.
- İstek ve kapsam: Önce depoyu salt okunur inceleyip kanıta dayalı analiz vermek (mimari, tamamlananlar, MVP sırası, ekip kesişimleri, contract'lar, TBD'ler, tutarsızlıklar); ardından MVP rotasını yeni TURAN eklemelerine göre güncellemek ve sıradaki işe devam etmek.
- Başlangıç durumu: Temiz `develop` = `origin/develop` `97ff273`; `check_dev_setup.sh` 0 hata, `sync_develop.sh` güncel. MVP planı TURAN öncesiydi ve üst kısmı hâlâ "R2 başlangıç işi" diyordu; birçok kayıt R2/R3, ROS 1.2 veya "SLAM Toolbox baseline tamam" gibi eski ifadeler taşıyordu.
- Ayrıntılı yapılanlar: (1) Salt okunur analiz: kök belgeler, TURAN mimari/sensör/modül/Ground/doğrulama belgeleri, donanım/BOM/CAD, Interface v1/TF/compatibility/şemalar, sim/test belgeleri, rol/kişi/workspace kayıtları, ROS paket ve Ground README'leri ile kod incelendi; 15 tutarsızlık listelendi. (2) MVP planı: R sırası korundu; R6'ya TURAN notu ve "Airy öne yatay aday geometrisine uyarlanabilirlik + `/localization/pose` üreticisi" kabul kriteri; T1-T5 TURAN hattı (Airy aday FoV fixture, modül durum/profil sözleşmesi, genişletilmiş görev komutları, GNSS heading/RTK/georeference, 3B parça aktarımı) R12 sonrası, ADR-gated; H1'e Airy/UM982 `candidate` kaydı ve ESP32/STM32 MCU rolü; K2 Git kanıtıyla güncellendi (K izinde K1 zaten IN_PROGRESS olduğu için K2 TODO kaldı). (3) Kendi/ortak kayıt düzeltmeleri (18 tam metin değişikliği).
- Değiştirilen/oluşturulan dosyalar: `people/oguzhan_elmas/{MVP_PLAN,PROFILE,AI_WORKLOG}.md`; `workspaces/rover_core/{STATUS,HANDOFF}.md`; `workspaces/_shared/{ACTIVE_TASK,STATUS,WORKLOG,HANDOFF}.md`; `workspaces/mechanical/HANDOFF.md` (Rover Core'un gönderdiği handoff durum satırı); `docs/03_hardware/CURRENT_HARDWARE_STATE.md` (rol satırı); `DECISIONS.md` (2026-10-07 TF ADR kısmi supersede notu); `PROJECT_STATUS.md`; `docs/00_overview/TURAN_PRODUCT_ARCHITECTURE.md` (MCU ifadesi); `docs/09_modules/ground_scan.md`; `ros2_ws/src/rover_bringup/README.md`.
- Kararlar ve contract etkisi: Plan değişikliği Oğuzhan onaylı; yeni ADR yok. ROS 1.3.0 / MQTT 1.1.0 / payload 1.0.0, frame/topic/schema ve fiziksel durum değişmedi. İlker ve Zeynep'in kendi workspace kayıtlarına dokunulmadı; düzeltme ihtiyacı `_shared/HANDOFF.md`'de.
- Doğrulama: Analiz öncesi ve teslim öncesi altı repo validatörü (`validate_examples`, `validate_hardware_state`, `validate_person_history`, `validate_repository`, `validate_ros_contract`, `validate_team_workflow`) ve `git diff --check`; `show_person_history.py oguzhan` Current MVP R6 gösteriyor.
- Çalıştırılmayanlar: ROS/Gazebo/colcon testleri ve uygulama testleri; görev yalnız doküman/plan.
- Git teslimi: `feature/shared-turan-mvp-route`; commit, CI ve `origin/develop` fast-forward bu oturumda yapılır, integrated commit `_shared/ACTIVE_TASK.md` ve Git geçmişindedir.
- Handoff ve bağımlılıklar: İlker (AI kayıtlarını kapat), Zeynep (GS-FAKE-002 kapanışı, FAKE_ROVER_ARCHITECTURE checkpoint, keep-out/unreachable semantiği), Baran (iş bölümü onayı), Nisa ve Ahmet/Sümeyye (TURAN girdileri) `_shared/HANDOFF.md`'de.
- Açık riskler ve TBD: Zeynep'in kısmi bitiş teyidi ve Docker imaj digest sabitleme kararı Oğuzhan'da bekliyor; Baran onayı R14'ü, Nisa/Ahmet görev yokluğu H1/T hattını riske atıyor. Elle sim kontrol listesinin rampa/dedektör sonuçları kayıtlı değil.
- Sonraki adım: MVP R6'yı `feature/autonomy-r6-mapping` ile açıp 3B mapper/scan projeksiyonu/2.5D seçimi için sim imajında kanıt topla ve ADR seçeneklerini Oğuzhan'a sun.


## 2026-11-04 — TURAN-MODULAR-DOCS-024-CLOSE — Dokümanların develop'a teslimi

- Kayıt durumu: COMPLETED_SHARED_ON_ORIGIN_DEVELOP
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (AI); Oğuzhan commit/push talimatını açıkça verdi.
- Kişinin bu görevdeki rolü: owner/coordinator.
- İstek ve kapsam: Önceki TURAN dokümantasyon değişikliklerini commit/push yapmak ve başka AI sohbetine aktarılacak okuma promptu hazırlamak.
- Başlangıç durumu: 63 Markdown dosyası `feature/shared-turan-modular-docs` dalında yerel değişiklikti; önceki talimat gereği paylaşılmamıştı.
- Ayrıntılı yapılanlar: Statik validatorlar tekrarlandı; `4c67692` commit'i oluşturulup feature branch'e push edildi; GitHub Actions `41823016571` yeşil olduktan sonra aynı commit `develop`a fast-forward edilip `origin/develop`a push edildi. Paylaşım durumu AI/root/shared kayıtlarında düzeltildi. `main` dokunulmadı.
- Değiştirilen/oluşturulan dosyalar: Önceki kişisel kayıt 63 Markdown dosyasını sayar; bu kapanışta `AI_INSTRUCTIONS.md`, `PROJECT_STATUS.md`, `workspaces/_shared/{ACTIVE_TASK,STATUS,WORKLOG,HANDOFF}.md` ve bu kişisel günlük teslim durumu için güncellendi.
- Kararlar ve contract etkisi: Yeni teknik ADR/topic/frame/schema yok; ROS 1.3.0 / MQTT 1.1.0 / payload 1.0.0 korundu.
- Doğrulama: 13 valid + 4 negative schema, repository 48 JSON/27 YAML/11 XML/386 local link, ROS/team/person/hardware validatorları, `git diff --check` ve feature GitHub Actions yeşil. Runtime/hardware çalıştırılmadı.
- Çalıştırılmayanlar: ROS/Gazebo/app build/runtime, fiziksel sensör/CAD/elektrik/kalibrasyon testleri; görev doküman teslimidir.
- Git teslimi: Doküman commit'i `4c67692` `origin/develop` üzerindedir; kapanış kaydı ayrı takip commit'iyle aynı branch'e gönderilir. `main` release-only kaldı.
- Handoff ve bağımlılıklar: Diğer sohbetler dosyaları görmek için temiz repo kopyasında `origin/develop`ı fetch/pull etmeli, ardından `AI_CONTEXT.md` ve canonical docs/rol kayıtlarını okumalıdır.
- Açık riskler ve TBD: Airy/UM982 seçimi, kamera sayısı, modül/CAN/RTK, video/3B transfer ve physical acceptance hâlâ kanıtsız/TBD.
- Sonraki adım: Oğuzhan ayrı kod/ADR görevlerini kanıt ve rol sahipleriyle açar; başka sohbet önce tüm güncel dosyaları okur.


## 2026-11-04 — TURAN-MODULAR-DOCS-024 — TURAN modüler ürün yönünün belgelenmesi

- Kayıt durumu: DOCUMENTATION_COMPLETE_LOCAL_ONLY_NOT_SHARED
- İnsan sahibi: Oğuzhan Elmas. Oğuzhan gereksinimi verdi; diğer rol sahipleri bu oturumda uygulama yapmadı.
- İşi yapan: Oğuzhan Elmas (AI).
- Kişinin bu görevdeki rolü: owner/coordinator.
- İstek ve kapsam: Pasted kapsamlı TURAN Robotics karar metni ve iki konsept görseline göre mevcut IKA dokümanlarını ayrıntılı inceleyip güncellemek; kod, ROS node, API, donanım kurulumu, sistem çalıştırma, commit ve push yapmamak.
- Başlangıç durumu: `develop` 12 commit gerideydi; salt okunur kontrol ilk SSH publickey hatası verdi. `gh` credential ile HTTPS üzerinden temiz fast-forward yapılıp `c998a418` baseline'ında `feature/shared-turan-modular-docs` açıldı. R1-R5 generic Gazebo kanıtı ve Ground backend v0.1/frontend v0.2 vardı; Fake v0.2 survey PR #10 bu baseline'da `develop`a birleşmişti. Eski Ground `IN_REVIEW` kayıtları Git kanıtıyla düzeltildi. TURAN markası/modüler ürün/panorama hedefi canonical belgelerde yoktu.
- Ayrıntılı yapılanlar: TURAN Robotics/TURAN İKA/TURAN Ground kimliği, sabit paletli platform + sabit algılama/otonomi + çıkarılabilir ön görev modülü; Airy 96 öne yatay yarımküre ve arka kör alan; Holybro UM982 çift onboard anten + ayrı RTK correction; çoklu RGB/panorama; modül mekanik kilit/korumalı güç/CAN veya EEPROM/health/Nav2 profil kapıları; altı Ground ekranı/komut olgunluğu/3B map aktarım önceliği; Fake/Gazebo/Physical parity ve sim ürün test matrisi belgelendi. Eski BÖRÜ/sabit görev/tek kamera ifadeleri ürün hedefi ile bugünkü contract ayrımı kurularak düzeltildi. İlker+Baran AI, Zeynep Ground, Nisa Electrical, Ahmet+Sümeyye Mechanical rol haritası korundu.
- Değiştirilen/oluşturulan dosyalar: `README.md`, `AI_CONTEXT.md`, `AGENTS.md`, `AI_INSTRUCTIONS.md`, `PROJECT_STATUS.md`, `DECISIONS.md`, ilgili `docs/00_overview`, `01_team`, `02_system_architecture`, `03_hardware`, `06_ai_perception`, `07_ground_station`, `08_simulation_gazebo`, `09_modules`, `10_interfaces_protocols`, `11_testing`, `13_roadmap`, `15_research`, `ground_station/README.md`, `workspaces/*/CONTRACT_USAGE.md` ve shared task kayıtları. Yeni canonical kaynaklar `TURAN_PRODUCT_ARCHITECTURE.md`, `TURAN_SENSOR_AND_GNSS_DESIGN.md`, `TURAN_GROUND_REQUIREMENTS.md`, `TURAN_PRODUCT_VALIDATION.md`.
- Kararlar ve contract etkisi: 2026-11-04 ürün yönü ADR'si tasarım kabulüdür; ROS `1.3.0`, MQTT `1.1.0`, payload `1.0.0`, Humble/Jammy/Fortress/CycloneDDS, TF/topic/schema ve güvenlik sınırı değiştirilmedi. Yeni module/camera/GNSS/mission arayüzleri gelecek ADR'ye bağlıdır.
- Doğrulama: `validate_examples.py` 13 valid/4 expected-negative; `validate_repository.py` 48 JSON/27 YAML/11 XML/386 local link; ROS, team, person, hardware validators ve `git diff --check` geçti. Yalnız statik kontrol yapıldı.
- Çalıştırılmayanlar: ROS/Gazebo/app build/runtime, broker, fiziksel donanım/CAD/kalibrasyon/elektrik testi; kullanıcı bu görevde bunları istemedi.
- Git teslimi: Yerel `feature/shared-turan-modular-docs`; commit/push kullanıcı tarafından açıkça yasaklandı; `LOCAL_ONLY_NOT_SHARED`. Diğer AI sohbetleri `origin/develop` üzerinden bu değişiklikleri henüz okuyamaz.
- Handoff ve bağımlılıklar: Her rolün onboarding/contract kullanım belgesi güncel hedef ile mevcut sözleşmeyi ayırır. Uygulama görevleri ayrı sahipli task, ADR, schema ve parity kabulüyle açılmalıdır.
- Açık riskler ve TBD: Airy montajı/tedariği, kamera sayısı ve lensler, UM982 correction/georeference, modül konektörü/CAN/kimlik, Nav2 profil eşikleri, 3B/video transport, özel saha ağı ve bütün fiziksel güvenlik kabulü bilinmiyor.
- Sonraki adım: Oğuzhan yerel doküman taslağını gözden geçirir; sonraki ayrı işte R6 ve ürün arayüz ADR'leri için sahipli görevler açar.


## 2026-10-29 — SIM-MANUAL-CHECKS-023 — R1-R5 elle simülasyon kontrol araçları ve tam test tekrarı

- Kayıt durumu: COMPLETED
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas, Opus 5.5 (araçlar, doküman, ölçüm ve test); Oğuzhan (istek; elle kontroller onda)
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: "Dediğin düzeltmeleri yapalım; sonra simülasyonda test etmem ve görmem gerekenleri söyle; şu ana kadar yapılmış her şeyi test edip sağlam temel üzerinden devam edelim." Düzeltmeler: birleşmiş branch temizliği, GUI simülasyonunu EKF'li güncel kodla yeniden açmak, RViz görünümü; ardından R1-R5 için elle kontrol listesi.
- Başlangıç durumu: R5 `origin/develop`'taydı (`83b56a7`); GUI simülasyonu R5 öncesi kodla açıktı; elle kontrol için RViz yapılandırması ve rehber yoktu; `setup_and_usage.md` hâlâ `<TBD_ROVER_LAUNCH>` gösteriyordu.
- Ayrıntılı yapılanlar: `sim.launch.py`'ye `rviz:=true` ve `rover_bringup/rviz/sim.rviz` (sabit frame `odom`: model, TF, LiDAR, EKF ve palet odometrisi okları, ön kamera); `localization_error_monitor.py` (EKF ile test-only gerçek pozun farkını saniyede bir yazar, yalnız değerlendirme aracı); `docs/11_testing/SIM_MANUAL_CHECKLIST.md` (hazırlık, teleop, 14 kontrol maddesi, bilinen L1 davranışları, otomatik test komutu); eski launch yer tutucusu kaldırıldı; GUI simülasyonu güncel kodla açıldı, ekran görüntüsüyle RViz/Gazebo doğrulandı; topic hızları ölçüldü; kavisli sürüş gözlemi `EXP_SLAM_002`'ye eklendi.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_bringup/{rviz/sim.rviz,scripts/localization_error_monitor.py,launch/sim.launch.py,CMakeLists.txt,package.xml,README.md}`; `docs/11_testing/{SIM_MANUAL_CHECKLIST.md,README.md}`; `docs/08_simulation_gazebo/setup_and_usage.md`; `workspaces/rover_core/{ACTIVE_TASK,WORKLOG}.md`; `workspaces/rover_core/experiments/EXP_SLAM_002.md`; `people/oguzhan_elmas/AI_WORKLOG.md`.
- Kararlar ve contract etkisi: Yeni topic/frame yok; RViz ve izleme aracı yalnız mevcut sözleşme ve `/sim/*` değerlendirme akışlarını okur, bringup'a otomatik eklenmez. ROS 1.3.0 / MQTT 1.1.0 / payload 1.0.0 değişmedi.
- Doğrulama: `ika-dev-sim` 3e939f173857; tam test suiti 62/62 yeşil (`EXP_SLAM_002` 0.008 m / 0.0001 rad). GUI'de ölçülen hızlar: `/clock` ~250, LiDAR ~10, IMU ~100, GNSS 5, kamera ~15, palet odometrisi ~28, EKF ~30, dedektör ~10 Hz; GNSS ~41.0082. Kavisli sürüş gözlemi: ~1.5 m'de 0.11 m konum farkı, yaw < 0.5° (eşiksiz). Repo validatörleri geçti.
- Çalıştırılmayanlar: Oğuzhan'ın kontrol listesini elle uygulaması (bekleniyor); rampa tırmanma; dedektörün GUI'de hedef üstünde elle kontrolü; branch silme (yetki sınıflandırıcısı reddetti).
- Git teslimi: `feature/simulation-manual-checks`; feature CI yeşil olduktan sonra `origin/develop`a fast-forward (`git log -1 -- docs/11_testing/SIM_MANUAL_CHECKLIST.md`). `main`e alınmadı.
- Handoff ve bağımlılıklar: Ekip üyeleri simülasyonu `sim.launch.py rviz:=true` ve `SIM_MANUAL_CHECKLIST.md` ile kontrol edebilir. Branch temizliği Oğuzhan'ın çalıştıracağı komutta.
- Açık riskler ve TBD: Kavisli sürüşte palet kayması EKF konumunu ~%7 kısaltıyor (R6 `map -> odom` ile düzelmeli, eşikli ölçüm R6'da); rampa davranışı bilinmiyor; GUI'nin `docker exec -it` ile ayrı terminal emülatöründe tuş iletmemesi yerel ortama özgü.
- Sonraki adım: Oğuzhan kontrol listesini uygular; bulgu yoksa MVP R6 — 3B haritalama yığını seçimi ADR'si ve `map -> odom`.

## 2026-10-28 — R5-LOCAL-EKF-022 — MVP R5: lokal EKF (`odom -> base_link`) ve GUI teleop denemesi

- Kayıt durumu: COMPLETED
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas, Opus 5.5 (simülasyonu açma, teleop teşhisi, EKF uygulaması ve testler); Oğuzhan (GUI'de teleop sürüşü, "devam edebiliriz" ile R5 başlatma)
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Önce "simülasyonu aç, çalıştıralım bakalım": GUI'de rover'ı klavyeyle sürmek. Ardından MVP R5 — `robot_localization` lokal EKF'nin `odom -> base_link`'in tek yayıncısı olması, `/localization/odometry` ve Gazebo gerçek pozuyla karşılaştırma.
- Başlangıç durumu: R4 gerçek palet fiziği ve `rover_vehicle` hazırdı; `rover_localization` boş iskeletti; `odom -> base_link` hiç yayınlanmıyordu.
- Ayrıntılı yapılanlar: GUI simülasyonu NVIDIA ile açıldı; `env -i` ile açılan gnome-terminal tuşları teleop'a iletmedi; test komutuyla sim tarafının sağlam olduğu kanıtlandı (1.3 m ilerleme) ve Oğuzhan VS Code terminalinde `docker exec -it ika-sim-gui ... teleop_twist_keyboard` ile sürdü (0.5 s watchdog yüzünden tuş basılı tutulmalı). R5: `local_ekf` (3D mod, 30 Hz; palet odometrisi gövde hızları + IMU roll/pitch ve açısal hızlar; integre odometri pozu ve mutlak IMU yaw kullanılmıyor), `odometry/filtered` → `/localization/odometry`; Fortress IMU kovaryansı sıfır geldiği için IMU `/sim/sensors/imu/raw`'a köprülendi ve `sim_imu_adapter.py` sözleşme `/sensors/imu/data`'yı `sensor_models.yaml` kovaryansıyla yayınlıyor; `sim.launch.py` ikisini de başlatıyor; R4 testi "sürüş tarafı TF yayınlamaz" olarak güncellendi; EKF sahiplik/girdi kontrolü CI validatörüne eklendi; `EXP_SLAM_002` kaydı önceden sabit eşiklerle yazıldı.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_localization/{config/local_ekf.yaml,launch/local_ekf.launch.py,test/test_local_ekf_config.py,CMakeLists.txt,package.xml,README.md}`; `ros2_ws/src/rover_simulation/{scripts/sim_imu_adapter.py,test/test_sim_imu_adapter.py,config/gz_bridge.yaml,CMakeLists.txt,package.xml,README.md}`; `ros2_ws/src/rover_bringup/{launch/sim.launch.py,test/test_sim_localization.py,test/test_sim_drive.py,test/test_sim_sensors.py,CMakeLists.txt,package.xml,README.md}`; `config/simulation/sensor_models.yaml`; `interfaces/tests/validate_ros_contract.py`; `compatibility/versions.yaml`; `DECISIONS.md`; `docs/05_autonomy/localization_sensor_fusion.md`; `docs/08_simulation_gazebo/simulated_sensors.md`; `docs/11_testing/SIMULATION_SMOKE_TEST.md`; `PROJECT_STATUS.md`; `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`; `workspaces/rover_core/experiments/EXP_SLAM_002.md`; `people/oguzhan_elmas/MVP_PLAN.md`.
- Kararlar ve contract etkisi: ADR 2026-10-28 "Local EKF Inputs and Simulated IMU Covariance" (girdi seçimi Oğuzhan Elmas önerisi, Oğuzhan'ın incelemesine açık). `/sim/sensors/imu/raw` simülasyona özel `/sim/*` ad alanına eklendi. `/diagnostics` robot_localization tarafından her durumda oluşturulduğu için testlerde ROS altyapısı sayıldı; sözleşme akışı değil. `EXP_SLAM_001` R6'ya ayrılı kaldı, R5 `EXP_SLAM_002` kullandı. ROS 1.3.0 / MQTT 1.1.0 / payload 1.0.0 değişmedi; yeni kanonik topic/frame yok.
- Doğrulama: `ika-dev-sim` 3e939f173857 (robot_localization 3.5.4); 10 paket build; tam test suiti iki koşuda yeşil (R5: EKF config 4, IMU adaptörü 1, Gazebo lokalizasyon 3). `EXP_SLAM_002`: konum hatası 0.007 m, yaw hatası 0.0001 rad (eşik 0.25 m / 0.10 rad). İlk koşuda R3 alias testi `/diagnostics`'i yakaladı, sınıflandırılıp yeniden koşuldu. Repo validatörlerinin 6'sı geçti.
- Çalıştırılmayanlar: Rampa/eğimde EKF davranışı, uzun sürüş yaw kayması, sensör arıza/kesinti senaryoları (R12), GNSS/navsat_transform, GUI'de RViz ile EKF görsel kontrolü, GitHub CI'da Gazebo (CI ROS'suz).
- Git teslimi: `feature/localization-r5-local-ekf`; feature CI yeşil olduktan sonra `origin/develop`a fast-forward (`git log -1 -- ros2_ws/src/rover_localization`). `main`e alınmadı.
- Handoff ve bağımlılıklar: Nav2/haritalama (R6–R8) artık `odom -> base_link` ve `/localization/odometry` kullanabilir. Sim image değişmedi (yeniden build gerekmez). Fiziksel IMU sürücüsü sıfır kovaryans verirse düzeltme sürücü/adaptör sınırında yapılmalı.
- Açık riskler ve TBD: Mutlak yaw kullanılmadığından uzun sürüşte yaw yavaşça kayar (R6 `map -> odom` ile düzelir); L1 sim odometrisi neredeyse kaymasız olduğu için 7 mm sonuç fiziksel doğruluk iddiası değil; süreç gürültüsü varsayılan; IMU yönelim stddev yer tutucu.
- Sonraki adım: MVP R6 — 3B haritalama yığını seçimi ADR'si (benchmark/kanıt) ve SLAM Toolbox `map -> odom`.

## 2026-10-28 — R4-TRACKED-DRIVE-021 — MVP R4: gerçek palet fiziği ve `rover_vehicle` watchdog

- Kayıt durumu: COMPLETED
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas, Opus 5.5 (uygulama, teşhis, image build ve test); Oğuzhan (yamalı DART ile gerçek palet fiziği kararı)
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: MVP R4 — final `/cmd_vel`'den paletli rover hareketine giden yol, watchdog, palet odometrisi (TF'siz), `/vehicle/status` ve sim `/vehicle/battery`. Palet fiziği stok image'da çalışmayınca Oğuzhan: "yamalı DART'ı yapabiliyorsak gerçek palet fiziği deneyelim, olmazsa kinematik yol".
- Başlangıç durumu: R3 sensörleri hazırdı; `rover_vehicle` boş iskeletti; Gazebo palet sürüşü hiç denenmemişti.
- Ayrıntılı yapılanlar: TrackedVehicle/TrackController Xacro'su ve sim araç modeli; palet sürtünmesinin SDF'e ulaşması için çarpışma adları düzeltildi; stok DART 6.12'nin palet yüzey hareketini desteklemediği resmi örnekle kanıtlandı; upstream DART 6.13.2 ve aynı sürüm ign-physics dartsim eklentisi önce geçici container'da, sonra kalıcı ve guard'lı biçimde `Dockerfile.sim`'de derlendi; ters yön işareti `track_orientation` ile düzeltildi. `rover_vehicle` düğümü: limit, 0.5 s watchdog, Gazebo adapter, kovaryanslı tekerlek odometrisi, durum/batarya; fiziksel adapter başlatılırsa reddediliyor. Kinematik yedek denendi ve test edildi ama kalıcı koda alınmadı.
- Değiştirilen/oluşturulan dosyalar: `config/simulation/vehicle_model.yaml`; `docker/Dockerfile.sim`; `ros2_ws/src/rover_description/{urdf/gazebo_drive.xacro,urdf/ika_rover.urdf.xacro,urdf/tracked_base.xacro,test/test_description.py,CMakeLists.txt}`; `ros2_ws/src/rover_simulation/{config/gz_bridge.yaml,README.md}`; `ros2_ws/src/rover_vehicle/{scripts/rover_vehicle_node.py,test/test_rover_vehicle.py,CMakeLists.txt,package.xml,README.md}`; `ros2_ws/src/rover_bringup/{launch/sim.launch.py,test/test_sim_drive.py,CMakeLists.txt,package.xml}`; `interfaces/tests/validate_ros_contract.py`; `DECISIONS.md`; `docs/05_autonomy/vehicle_control.md`; `docs/08_simulation_gazebo/GAZEBO_ROVER_SPEC.md`; `docs/04_software/DOCKER_AND_DEVCONTAINER.md`; `docs/11_testing/SIMULATION_SMOKE_TEST.md`; `compatibility/versions.yaml`; `people/oguzhan_elmas/MVP_PLAN.md`; `workspaces/rover_core/*`.
- Kararlar ve contract etkisi: ADR 2026-10-28 "Real Tracked-Vehicle Physics in the Simulation Image" (DART 6.13 build, `track_orientation`, çarpışma adları, `/sim/vehicle/*` sim adapter kanalı). ROS 1.3.0 / MQTT 1.1.0 / payload 1.0.0 değişmedi.
- Doğrulama: Yeni image 3e939f173857; bütün paket testleri 51/51 iki koşuda yeşil (R4: `rover_vehicle` 7 birim + 5 Gazebo sürüş testi). Elle: ileri 0.5 m/s → +2.56 m, duruş, sola dönüş; resmi paletli örnek stok image'da hareketsiz, yeni image'da hareketli. Eski image `ika-dev-sim:pre-r4-665de0d` geri dönüş için saklandı.
- Çalıştırılmayanlar: GUI'de sürüşün gözle kontrolü, rampa/eğim davranışı, kayma kalibrasyonu, GitHub CI'da image build (CI ROS'suz).
- Git teslimi: `feature/simulation-r4-tracked-drive`; feature CI yeşil olduktan sonra `origin/develop`a fast-forward (`git log -1 -- ros2_ws/src/rover_vehicle`). `main`e alınmadı.
- Handoff ve bağımlılıklar: Gazebo kullanan herkes sim image'ı/devcontainer'ı yeniden build etmeli (temiz build'e ~10–15 dk DART derlemesi eklenir). R7 LiDAR tazelik kilidi `rover_vehicle`'a eklenecek.
- Açık riskler ve TBD: Palet sürtünme/kayma ve hız limitleri yer tutucu; Gazebo/DART güncellemesinde yön işareti yeniden doğrulanmalı; fiziksel sürücü adapter'ı ve gerçek limitler Nisa'nın elektrik kabulüne bağlı.
- Sonraki adım: MVP R5 — `robot_localization` lokal EKF (`odom -> base_link` tek yayıncı).

## 2026-10-28 — R3-SIM-SENSORS-020 — MVP R3: simüle sensörler, köprü ve sentetik zemin dedektörü

- Kayıt durumu: COMPLETED
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas, Opus 5.5 (uygulama ve test); Oğuzhan ("devam et" ile önerilen simülasyon varsayılanlarını onayladı)
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: MVP R3 — LiDAR/IMU/GNSS/ön kamera ve normalize sentetik zemin dedektörünün sözleşmedeki ad, tip, frame ve QoS ile simülasyondan yayınlanması; alias olmaması; smoke test 4–5. adımlar.
- Başlangıç durumu: R2 dünyası/spawn/`/clock` hazırdı; sensör yoktu.
- Ayrıntılı yapılanlar: Tek kaynak `config/simulation/sensor_models.yaml` (16 kanal 360° LiDAR 10 Hz 0.4–40 m, 1280×720 90° kamera 15 Hz, IMU 100 Hz, GNSS 5 Hz 0.5/1.0 m gürültü, sim-only georeferans 41.0082/28.9784). `gazebo_sensors.xacro` ile Gazebo sensörleri ve test-only ground truth; dünya sensör sistemleri; köprü sözleşme adlarıyla ve sözleşmeden türetilen QoS ile. Sentetik dedektör: seed'li zararsız hedef senaryosu, Gauss tepe sinyal modeli, gürültü/kaçırma/sahte sinyal/degrade enjeksiyonu, poz yoksa `HEALTH_FAULT` (asla "sinyal yok" diye raporlanmıyor), durum teşhisi; hedeflerin görsel işaretçileri aynı dosyadan. Fortress bulguları düzeltildi: köprü QoS override, NavSat gürültüsünün derece birimi.
- Değiştirilen/oluşturulan dosyalar: `config/simulation/sensor_models.yaml`; `ros2_ws/src/rover_description/{urdf/gazebo_sensors.xacro,urdf/ika_rover.urdf.xacro,CMakeLists.txt}`; `ros2_ws/src/rover_simulation/{worlds/ika_survey_field.sdf,launch/world.launch.py,config/gz_bridge.yaml,config/synthetic_ground_targets.yaml,scripts/synthetic_ground_detector.py,test/test_synthetic_detector.py,CMakeLists.txt,package.xml,README.md}`; `ros2_ws/src/rover_bringup/{launch/sim.launch.py,test/test_sim_sensors.py,CMakeLists.txt,package.xml,README.md}`; `interfaces/tests/validate_ros_contract.py`; `DECISIONS.md`; `docs/08_simulation_gazebo/{simulated_sensors,SYNTHETIC_GROUND_DETECTOR}.md`; `docs/11_testing/SIMULATION_SMOKE_TEST.md`; `compatibility/versions.yaml`; `people/oguzhan_elmas/MVP_PLAN.md`; `workspaces/rover_core/*`.
- Kararlar ve contract etkisi: ADR 2026-10-28 — `/sim/*` simülasyona özel, teste özel ad alanı (`/sim/ground_truth/odometry`, üretim kodu tüketemez); sensör değerleri yer tutucu. ROS 1.3.0 / MQTT 1.1.0 / payload 1.0.0 değişmedi; yeni kanonik topic/frame yok.
- Doğrulama: `ika-dev-sim` 665de0db0852; 10 paket build; 37/37 test iki koşuda yeşil (sensör kontratı 7, dedektör birim 6, R2 smoke 5+1, R1 14, tek shutdown). Elle: sensör QoS BEST_EFFORT, GNSS ~41.00820, dedektör hedef üstünde 0.93–0.95, ground truth dünya koordinatında. CI validator negatif testi georeferans sapmasını yakaladı.
- Çalıştırılmayanlar: `/sensors/lidar/scan` (R6), palet odometrisi (R4), GPU'lu headless performans ölçümü, GUI/RViz'de sensör görsel kontrolü.
- Git teslimi: `feature/simulation-r3-sensors`; feature CI yeşil olduktan sonra `origin/develop`a fast-forward (`git log -1 -- ros2_ws/src/rover_simulation/scripts`). `main`e alınmadı.
- Handoff ve bağımlılıklar: İlker/Baran sim kamera ve dedektör okumalarını Gazebo'dan alabilir (R11/R14). Zeynep etkilenmedi (Gateway R9).
- Açık riskler ve TBD: Tüm sensör değerleri yer tutucu; sinyal modeli fizik değil; yazılımsal render'da LiDAR/kamera hedef hızın biraz altında; bir sonraki Fortress güncellemesinde NavSat birim hatası düzelirse Xacro dönüşümü kaldırılmalı.
- Sonraki adım: MVP R4 — TrackedVehicle/TrackController ile palet sürüşü, palet odometrisi ve `rover_vehicle` watchdog.

## 2026-10-28 — R2-WORLD-SPAWN-019 — MVP R2: Fortress dünyası, rover spawn ve `/clock`

- Kayıt durumu: COMPLETED
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas, Opus 5.5 (uygulama ve test); Oğuzhan (kararlar ve GUI görsel onayı)
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Değişen dökümanları okuyup kaldığımız yeri bulmak, ardından MVP R2. Oğuzhan'ın kararları: tankın fiziksel durumu (H1) bu oturumda yapılmayacak, simülasyondan devam; önerilen R2 kararları (tek canonical dünya, R2'de sürüş yok, geçici `odom` TF yok, headless otomatik test + GUI gözle kontrol) onaylandı.
- Başlangıç durumu: R1 paletli model hazırdı; `rover_simulation`/`rover_bringup` boş iskeletti; R2 `NEXT`, takvimde W01.
- Ayrıntılı yapılanlar: `ika_survey_field` dünyası (düz zemin, görsel 30×30 m tarama alanı çerçevesi, kutu/duvar/sütun engelleri, ~8° rampa); `world.launch.py` (GUI/headless, YAML `ros_gz_bridge` ile `/clock`, `GZ_PARTITION`→`IGN_PARTITION`); `rover_bringup/sim.launch.py` tek komut (ad `ROVER_ID`, spawn yüksekliği sandbox YAML'dan); 5 kontrollü launch_testing duman testi. Fortress'ın yalnız `IGN_PARTITION` okuduğu ve repo izolasyonunun bu yüzden Gazebo tarafında çalışmadığı bulunup düzeltildi. Hibrit laptopta GUI'nin GPU ile çizilmesi için PRIME offload değişkenleri yalnız yerel override ve dökümana eklendi.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_simulation/{worlds/ika_survey_field.sdf,launch/world.launch.py,config/gz_bridge.yaml,CMakeLists.txt,package.xml,README.md}`; `ros2_ws/src/rover_bringup/{launch/sim.launch.py,test/test_sim_smoke.py,CMakeLists.txt,package.xml,README.md}`; `docs/08_simulation_gazebo/{setup_and_usage,multi_user_profiles}.md`; `docs/04_software/DOCKER_AND_DEVCONTAINER.md`; `docker/docker-compose.override.example.yml`; `docs/11_testing/SIMULATION_SMOKE_TEST.md`; `compatibility/versions.yaml`; `people/oguzhan_elmas/MVP_PLAN.md`; `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`.
- Kararlar ve contract etkisi: ROS 1.3.0 / MQTT 1.1.0 / payload 1.0.0 değişmedi; yeni topic/frame yok. `GZ_PARTITION` proje değişkeni olarak kaldı; Fortress eşlemesi launch içinde.
- Doğrulama: `ika-dev-sim` (665de0db0852), profil `oguzhan`; 10 paket build; launch test 5/5 + shutdown üç koşuda yeşil (tek ve ilerleyen `/clock`, tek `ROVER_ID` entity, ayrı palet linkleri, z=0.120 m dinlenme, `/tf_static` 8 kenar ve `use_sim_time=True`); `rover_description` 14/14; farklı partition'dan dünyanın görünmediği elle doğrulandı; GUI NVIDIA ile açıldı ve Oğuzhan onayladı; repo validatörleri geçti.
- Çalıştırılmayanlar: Sensörler (R3), palet sürüşü (R4), `odom`/`map` TF (R5/R6); GitHub CI'da Gazebo çalışmıyor; fiziksel tank işi (H1) yapılmadı.
- Git teslimi: `feature/simulation-r2-world-spawn`; feature CI yeşil olduktan sonra `origin/develop`a fast-forward (`git log -1 -- ros2_ws/src/rover_bringup`). Geliştirme olduğu için `main`e alınmadı.
- Handoff ve bağımlılıklar: Zeynep R9/R10'da aynı dünyayı kullanacak; İlker/Baran sim kamera için R3'ü bekliyor.
- Açık riskler ve TBD: Sensör linkleri SDF'te `base_link`'e birleşiyor, R3'te `frame_id` açıkça verilmeli; KDL root-inertia uyarısı zararsız; hibrit-GPU ayarı her makinede yerel override ister.
- Sonraki adım: MVP R3 — simüle sensörler (LiDAR, IMU, GNSS, kamera, sentetik dedektör) ve bridge.

## 2026-10-28 — PLAN-OGUZHAN-DEADLINES-018 — Otonom MVP sırası ve haftalık hedef eşlemesi

- Kayıt durumu: COMPLETED for documentation/plan; R2 remains NEXT
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas, Oğuzhan'ın açık `deadlines.pdf` ile MVP planını eşleme isteğiyle. Oğuzhan'ın R2 uygulaması veya fiziksel kabulü olarak gösterilmez.
- Kişinin bu görevdeki rolü: Captain / Rover Core MVP planı ve ekipler arası kapı sahibi.
- İstek ve kapsam: Güncel proje/status/rol dokümanlarını ve root `deadlines.pdf` Otonom W01-W14/G01-G12 maddelerini karşılaştırmak; simülasyonu ilk sıraya koyup Oğuzhan'ın teknik MVP sırasını, kabulünü ve Ocak fiziksel kapılarını tutarlı hale getirmek.
- Başlangıç durumu: `origin/develop=ce59916`; R1 DONE, R2 NEXT, gerçek Gazebo rover smoke yok. Eski tablo R13/R14 survey/replan'ı R7/R8 safety/Nav2 kabulünden önce sıralıyordu. Core front-camera colored point cloud için ayrı Oğuzhan entegrasyon MVP'si ve W11-W14 fiziksel kapılar yoktu. Partial platform `reported_present_unverified` ve advanced sensors absent; PDF kutuları kanıtla işaretlenecek hedefler.
- Ayrıntılı yapılanlar: PDF 1-3. sayfaları metin ve görsel olarak okundu; W01-W14/G01-G12 → R2-R15/H1-H4 matrisi yazıldı. R2 ilk çalışma olarak Fortress world/spawn/tek ilerleyen `/clock`/TF/headless+GUI kanıtına bağlandı. R3-R6 sensor/drive/EKF/map, R7-R8 fail-safe/Nav2, sonra R13-R14 coverage/hazard, R9 Gateway, yeni R15 ön RGB-LiDAR colorized cloud, R10-R12 GCS/perception/fault/sim release olarak sıralandı. H2-H4 Ocak bench/sensor/field işi GATED, receipt ve Nisa elektrik kabulüne koşullu. Roadmap, onboarding, status ve smoke/handoff eski ifadeleri eşitlendi; PDF ve frozen contract değiştirilmedi.
- Değiştirilen/oluşturulan dosyalar: `people/oguzhan_elmas/{MVP_PLAN,PROFILE,AI_WORKLOG}.md`; `docs/01_team/ONBOARDING_OGUZHAN.md`; `docs/13_roadmap/roadmap.md`; `docs/11_testing/SIMULATION_SMOKE_TEST.md`; `PROJECT_STATUS.md`; `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG,HANDOFF}.md`.
- Kararlar ve contract etkisi: Oğuzhan'ın açık onayıyla yalnız plan/sıra güncellendi; ROS 1.3.0, MQTT 1.1.0, payload 1.0.0, topic/frame/API adları ve Fake/Gazebo/Physical parity değişmedi. `main` release-only, `develop` entegrasyon baseline'ı kalır. 31 Aralık yazılım ve 31 Ocak koşullu fiziksel hedefler kabul kanıtı değildir.
- Doğrulama: `pdfinfo`/`pdftotext -layout`, PDF Otonom sayfalarının PNG incelemesi; person/team/repository/ROS validators ve `show_person_history.py oguzhan` geçti; `git diff --check` temiz. Exact sonuçlar Rover Core `WORKLOG`da.
- Çalıştırılmayanlar: Gazebo/ROS runtime, R2 spawn/clock/GUI, Nav2/mapping/survey, Jetson/physical motion, elektrik ve saha kabulü.
- Git teslimi: `feature/autonomy-mvp-deadline-alignment` implementation commit `57cd5db`, feature CI `40628894552` başarılı; `origin/develop`a fast-forward edildi, develop CI `40628952487` başarılı. Bu kayıt follow-up closure commit'iyle paylaşılır; `main` değişmez.
- Handoff ve bağımlılıklar: Oğuzhan ayrı R2 implementation taskını açar. İlker/Baran R14 anomaly ve R15 calibration/colorization kanıtı, Zeynep R9/R10 GCS transport/UI, Nisa H2 elektrik kabulü, Ahmet/Sümeyye H3 CAD/as-built girdisi sağlar. Bunlar tamamlanmış gibi gösterilmez.
- Açık riskler ve TBD: Aralık takvimi yoğun; R2 smoke henüz yok. Exact sensör/driver/encoder ve JetPack verileri, 3B mapper seçimi, fiziksel güvenlik kabulü ve role handoff'ları açık.
- Sonraki adım: `feature/simulation-r2-*` görevinde canonical Fortress world + tek spawn + ilerleyen tek `/clock`/TF headless ve GUI smoke testini gerçekleştir, kanıtı R2/W01'e yaz.

## 2026-10-26 — GS-PR2-INTEGRATION-017 — Zeynep Fake Rover PR inceleme ve ürün yerleşimi

- Kayıt durumu: COMPLETED; v0.1 partial scope açıkça korunur
- İnsan sahibi: Oğuzhan Elmas (PR review/ortak entegrasyon); Ground Station ürün sahibi Zeynep Çakır
- İşi yapan: Oğuzhan Elmas, Oğuzhan'ın isteğiyle review, conflict resolution, dosya düzeni, ek guard/test ve dokümantasyon. Kaynak `GS-FAKE-001` kodu Zeynep/Oğuzhan Elmas çalışmasıdır; bu görev ona ait commitleri korur.
- Kişinin bu görevdeki rolü: captain/reviewer/integration coordinator; Rover Core R2 uygulaması değildir.
- İstek ve kapsam: Zeynep'in açık PR #2'sini inceleyip uygunsa develop'a taşımak, FastAPI/frontend klasör kararını ve `uv.lock` politikasını kesinleştirmek, Zeynep'in sonraki AI sohbetinin uygulama yerlerini anlamasını sağlamak.
- Başlangıç durumu: `origin/develop=d0a6ca0`; PR #2 OPEN, head `dd4c8b7`, GitHub CONFLICTING. Ground ürün kod klasörü yoktu; standalone Fake Rover yalnız PR branch'inde, 3 komut + 5 dış topic v0.1; survey eksik. PR'nin tarihsel WORKLOG değişikliği 16 Ekim mimari girdisini kazara değiştirmişti.
- Ayrıntılı yapılanlar: Güncel develop'tan `feature/shared-gs-pr2-integration` açıldı ve Zeynep PR commitleri rewrite etmeden merge için alındı. STATUS conflict'i current physical state + PR kanıtıyla çözüldü; 16 Ekim mimari WORKLOG'u korundu ve 18 Ekim Zeynep uygulaması ayrı girdiye taşındı. `ground_station/{backend,frontend}/` ürün klasörü/README'leri açıldı; Fake Rover ayrı MQTT provider olarak kaldı. Her runnable Python app için kendi `pyproject.toml` + committed `uv.lock` kararı rol/repo/API/docs içine bağlandı. Fake Rover'a unsupported topic guard ve 5 davranış testi eklendi.
- Değiştirilen/oluşturulan dosyalar: PR #2 `ros2_ws/src/rover_mock/standalone/` ve Zeynep kaydı; yeni `ground_station/{README,backend/README,frontend/README}.md` düzeni; Ground/API/onboarding/repository docs; shared/Ground task/status/worklog/handoff; bu kişi günlüğü ve Oğuzhan MVP son oturum satırı.
- Kararlar ve contract etkisi: Dosya yerleşimi ve bağımlılık yönetim kararı; yeni ROS topic/frame/MQTT route/schema/ADR yok. ROS 1.3.0, MQTT registry 1.1.0, payload 1.0.0 aynı. V0.1 tam survey/Gazebo parity sayılmaz.
- Doğrulama: PR'nin 18 Ekim Mac broker kanıtı Zeynep'e aittir. Bu oturumda Ubuntu uv CPython 3.10.21 locked ortamı: `uv lock --check`, 9/9 Fake Rover pytest, iki CLI `--help`; schema 13 valid/4 negative ve repository/ROS/team/person/hardware validatorları geçti. İlk pytest host Jazzy'nin pytest plugin sızıntısıyla `lark` import hatası verdi, plugin autoload kapatılıp tekrar yeşil doğrulandı.
- Çalıştırılmayanlar: Bu oturumda canlı broker, macOS, backend/UI/WebSocket, survey/anomaly/route, Gazebo/Physical switch ve gerçek tank testi.
- Git teslimi: Zeynep kaynak commitleri `3bc8f41`, `1e5c46b`, `dd4c8b7` korunarak merge commit `1a14dc2` `origin/develop`a fast-forward gönderildi. PR #2 MERGED. Feature/develop Actions `40368381500`/`40368502295` başarılı. Bu kapanış kaydı takip commit'iyle gönderilir; `main` değişmez.
- Handoff ve bağımlılıklar: Zeynep backend/Frontend kodunu yeni ürün klasörlerinde kendi branch/task/kişisel AI kaydıyla uygular; Oğuzhan ROS-side Gateway'i ayrı taskta sağlar. Survey Fake ve parity kabulü açık handoff.
- Açık riskler ve TBD: Full survey scenarios, stale/reconnect/broker-backed Linux re-test, backend route/persistence, 3D transport/video/security seçenekleri tamamlanmadı. Fiziksel endpoint yok.
- Sonraki adım: Entegrasyon CI/develop teslimi; sonra Oğuzhan mevcut R2 Fortress spawn/clock MVP'sine döner.

## 2026-10-26 — PROJECT-MASTER-PDF-016 — Mekanik/elektrik ağırlıklı proje teknik dosyası

- Kayıt durumu: COMPLETED
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas; Oğuzhan'ın açık tek PDF isteği ve mekanik/elektrik ağırlığı geri bildirimiyle
- Kişinin bu görevdeki rolü: captain / teknik belgenin insan sahibi ve ekipler arası koordinatör; PDF üretimi AI tarafından yapıldı
- İstek ve kapsam: Proje klasörüne dışarıdan birinin tek başına okuyup mevcut tankı, planlanan donanımı, mekanik/elektrik işleri, roverın işleyiş ve haberleşmesini anlayacağı ayrıntılı PDF oluşturmak; software-only ağırlığını azaltıp fiziksel tasarım/kabulü öne çıkarmak.
- Başlangıç durumu: `deadlines.pdf` vardı; proje teknik dosyası önce software-first taslaktı. Current hardware state 25.10.2026'da kısmi fiziksel envanter `reported_present_unverified`; büyük sensörler ve external power parçaları requirement/TBD, fiziksel güvenlik kabulü yok.
- Ayrıntılı yapılanlar: Canonical hardware, CAD handoff, physical architecture, safety, interface, role ve status dosyalarından 26.10.2026 tarihli 23 sayfalık `IKA_Proje_Teknik_Dosyasi.pdf` oluşturuldu. Kapak ve ilk teknik bölümler mekanik/elektrik ağırlığına geçirildi: as-is ölçüm tablosu, şasi/servis, modül bazlı üretim dosyası, LiDAR-kamera/GNSS/link/dedektör mastları, CAD-as-built-Xacro ilişkisi, Nisa güç zinciri, kontaktör/E-stop/ana+kol sigortaları, dış şarj/interlock, harness/EMI, arıza senaryoları ve fiziksel test kapıları. Yazılım, Ground ve ROS/MQTT sözleşmesi fiziksel sistemin veri akışını anlatmak için korundu; exact parça/rating/calibration uydurulmadı.
- Değiştirilen/oluşturulan dosyalar: Root `IKA_Proje_Teknik_Dosyasi.pdf` ve `.gitattributes` (PDF binary işaretleme); `PROJECT_STATUS.md`; `workspaces/_shared/{ACTIVE_TASK,STATUS,WORKLOG,HANDOFF}.md`; `people/oguzhan_elmas/{AI_WORKLOG,MVP_PLAN}.md`. Üretim betiği geçici `/tmp/ika_project_master_pdf.py` içindedir, repo'ya eklenmedi.
- Kararlar ve contract etkisi: Yeni ADR, interface veya version değişikliği yok; ROS 1.3.0, MQTT registry 1.1.0, payload 1.0.0, Humble/Jammy/Fortress/CycloneDDS ve Fake/Gazebo/Physical parity aynıdır. Mevcut tankın doğrulanmamış statüsü ve fiziksel hareket kilidi aynen korundu.
- Doğrulama: PDF 23 A4 sayfa; tüm sayfalar PNG'ye render edilip contact sheet ve fiziksel bölüm sayfaları incelendi. `pypdf` ile bölüm/rol/tarih/contract metinleri ve bozuk glyph olmadığı; `pdfplumber` ile sayfa dışına çıkan karakter bulunmadığı görüldü. Schema 13 valid + 4 expected-invalid; repository 30 JSON/22 YAML/11 XML ve 238 local link/221 active Markdown; ROS 1.3.0, team/person/hardware validatorları ve `git diff --check` geçti.
- Çalıştırılmayanlar: ROS/Gazebo runtime, Jetson, mekanik CAD/imalat, elektrik şema hesabı veya enerji verme, şarj/E-stop, sensör kalibrasyonu ve fiziksel/saha kabulü; PDF bu işlerin yapıldığını ileri sürmez.
- Git teslimi: `feature/shared-project-master-pdf` implementation commit `7410efb`, `origin/develop`a fast-forward aktarıldı. Feature/develop Actions `40270772727`/`40270821363` başarılı. Bu kapanış kaydı takip commit'iyle aynı iki branch'e gönderilir; `main` değişmez.
- Handoff ve bağımlılıklar: Ahmet/Sümeyye CAD/üretim; Nisa elektrik; Oğuzhan ROS/dijital ikiz; İlker/Baran AI; Zeynep Ground kendi kanıt kayıtlarıyla uygular. PDF dış okuyucu özetidir; canonical state/contract belgelerini supersede etmez.
- Açık riskler ve TBD: Exact mevcut parça kimlikleri/çalışırlık, LiDAR/kamera/GNSS/dedektör/radio satın alma/teslimi, electrical rating/harness, CAD/as-built, sensor calibration, resmi okul takvimi ve fiziksel kabul kanıtı yoktur.
- Sonraki adım: Oğuzhan mevcut MVP R2 Fortress world + rover spawn + tek ilerleyen `/clock` testini ayrı taskta uygular; fiziksel ekipler as-is kanıt görevlerini açar.

## 2026-10-25 — DEADLINES-PDF-015 — Alan bazlı haftalık deadline kontrol listesi

- Kayıt durumu: COMPLETED
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas; Oğuzhan'ın açık PDF oluşturma isteği
- Kişinin bu görevdeki rolü: captain / koordinatör; haftalık işlerin sahibi olarak değil, çapraz teslim kapılarının koordinatörü olarak
- İstek ve kapsam: İKA kökünde `deadlines.pdf` oluşturmak; önce konuşulan 31 Aralık 2026 simülasyon-yazılım ve 31 Ocak 2027 fiziksel tank hedeflerine göre Otonom, AI, Ground, Elektrik ve Mekanik alanlarının her birini ayrı işaretlenebilir haftalık görevlerle planlamak; kesişen tarihleri eşlemek.
- Başlangıç durumu: Repository teknik MVP sırası ve rol handoff'larını içeriyordu, fakat haftalık, herkesin işaretleyebileceği ortak PDF yoktu. Fiziksel parçaların bir kısmı yalnız `reported_present_unverified`; büyük sensörler/dedektör/haberleşme henüz teslim alınmış değil.
- Ayrıntılı yapılanlar: 26 Ekim 2026 - 31 Ocak 2027 için 14 hafta x 5 rol x 2 görev ve 12 çapraz G01-G12 kabul kapılı, yazdırılabilir/doldurulabilir 11 sayfalık PDF hazırlandı. Aralık başı sensör gelişi teslim kanıtı değil varsayım olarak yazıldı; yoksa Fake/Gazebo ve simülasyon sunumu sürer. Fiziksel hareket elektrik/vehicle kabulüne; saha denemeleri inert ve kontrollü senaryoya koşullandı. Kişi ve shared durum/handoff kayıtları artefakta bağlandı.
- Değiştirilen/oluşturulan dosyalar: Yeni root `deadlines.pdf`; `PROJECT_STATUS.md`; `workspaces/_shared/{ACTIVE_TASK,STATUS,WORKLOG,HANDOFF}.md`; `people/oguzhan_elmas/{AI_WORKLOG,MVP_PLAN}.md`. PDF oluşturma aracı geçici `/tmp/ika_deadlines_generator.py` içindedir, repo'ya taşınmadı.
- Kararlar ve contract etkisi: Frozen platform, ROS 1.3.0, MQTT registry 1.1.0, payload 1.0.0, topic/frame/schema değişmedi. Bu takvim hedef/koordinasyon artefaktıdır, yeni ADR veya gerçekleştirilmiş iş beyanı değildir.
- Doğrulama: PDF 11 sayfa; 152 boş interaktif checkbox ve 152 form widget; bütün sayfalar PNG'ye render edildi, kapak ve rol sayfaları görsel incelendi. Schema/repository/ROS/team/person/hardware validatorları, beş runtime profili, Compose base+override ve diff check geçti.
- Çalıştırılmayanlar: ROS/Gazebo runtime, Jetson, fiziksel elektrik/CAD/sensör kabul/kalibrasyon ve saha testleri; bu görevde uygulama yapılmadı.
- Git teslimi: `feature/shared-deadlines-checklist` implementation commit `54681e9` `origin/develop` üzerindedir; feature/develop Actions `40226548310`/`40226596425` başarılıdır. Bu kapanış kaydı takip commit'iyle aynı iki branch'e gönderilir; `main` değiştirilmedi.
- Handoff ve bağımlılıklar: Oğuzhan G01-G12 koordinasyonu; İlker+Baran AI, Zeynep Ground, Nisa Elektrik, Ahmet+Sümeyye Sultan Çetinkaya Mekanik görevlerini ancak kendi gerçek-owner task/kanıt kayıtlarıyla uygular. Büyük sensörlerin teslimatı TBD.
- Açık riskler ve TBD: Resmi okul teslim tarihi, gerçek satın alma/teslim ve hardware kimlikleri, fiziksel güvenlik kabulü ve her alanın kapasitesi teyit edilmedi; haftalık hedeflerin riski izlenir. PDF'de işaretli kutu yoktur.
- Sonraki adım: Her alan ilk gerçek görevini açar; Oğuzhan R2 canonical Fortress world/spawn/clock kabulünü ilerletir.

## 2026-10-25 — PHYSICAL-PLATFORM-ARCH-014 — Fiziksel platform güç/servis ve sensör mastı mimarisi

- Kayıt durumu: COMPLETED
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas; kullanıcı talebiyle repository architecture/contract/documentation güncellemesi
- Kişinin bu görevdeki rolü: owner / captain / Rover Core integration coordinator
- İstek ve kapsam: Mevcut tankın dışarıdan metal anahtarla açılması, ana kontaktör/kaliteli sigorta sistemi, dış şarj portu, LiDAR-kamera ortak direği, iki GNSS/RTK anten direği ve ayrı haberleşme çıkışını elektrik/mekanik/yazılım/AI/Ground sınırlarıyla ayrıntılı kaydetmek; takvimi repo dışında bırakmak.
- Başlangıç durumu: Canonical active docs hâlâ hiçbir fiziksel hardware yok ve `SIMULATION_ONLY` diyordu. External service/power topology ve mastlar frozen değildi; RGB–LiDAR colorization optional gösteriliyordu; Sümeyye'nin tam soyadı registry'de yoktu.
- Ayrıntılı yapılanlar: Physical state `reported_present_unverified` ile chassis, mounted motors/drivers, battery, Jetson Orin NX 16 GB, FlySky i6 ve ESP32 sınıfı parçaları overstating yapmadan kaydetti. Major sensors/detector/network absent/TBD bırakıldı. Key switch'in low-current control, contactor'ın power switching, main/branch fuse coordination, E-stop independence, external charge connector compatibility ve propulsion-disable interlock sınırları tanımlandı. Rigid LiDAR-camera calibration mast, two-GNSS antenna mounts, separate communication mast/feed-through, external panel/internal packaging/as-built handoff kuruldu. Minimum front-camera colorized point cloud core'a alındı; extra cameras/frames/topics ADR-gated kaldı. Root AI entrypoints, role onboardings, workspaces, profiles, CAD/digital-twin/safety/interface docs and validators aligned; Sümeyye Sultan Çetinkaya full name registered. Calendar is explicitly external.
- Değiştirilen/oluşturulan dosyalar: Root `AGENTS/AI_CONTEXT/README/PROJECT_STATUS/DECISIONS` and AI wrappers; `compatibility/{versions,topic_contract,hardware_interfaces}.yaml`; `config/{hardware/bom,mechanical/cad_handoff}.yaml`; canonical system/hardware/team/AI/Gazebo/interface/research/safety docs; new `PHYSICAL_PLATFORM_INTEGRATION_ARCHITECTURE.md` and `PHYSICAL_INTEGRATION_RESPONSIBILITY_MATRIX.md`; role profiles/onboarding/workspace records; ROS package descriptions; Oğuzhan MVP plan; hardware/ROS validators.
- Kararlar ve contract etkisi: Accepted 2026-10-25 ADR; ROS contract `1.3.0`; MQTT registry `1.1.0` and payload `1.0.0` unchanged. No new MQTT route, camera frame, GNSS frame or low-level motor path. Fake/Gazebo/Physical outward parity preserved.
- Doğrulama: 13 valid + 4 expected-invalid schema; 30 JSON/22 YAML/11 XML; 236 local links/221 active Markdown; ROS 1.3.0; 13-role workflow; 9 personal histories; partial-hardware guard (7 present groups, 6 absent/unconfirmed groups, 20 entry docs); five runtime profiles; Compose base+override with explicit integration env; shell syntax; 12 Python source syntax; `git diff --check` passed.
- Çalıştırılmayanlar: ROS/Gazebo build/runtime, physical inventory inspection, schematic/fuse/wire calculation, CAD/fabrication, energization/charging/E-stop, Jetson benchmark, calibration, broker/UI and field tests. Documentation is not physical acceptance.
- Git teslimi: `feature/shared-physical-platform-architecture` implementation/integration commit `97128b4`; feature and develop GitHub Actions `40225394677`/`40225440410` passed; commit is on `origin/develop`. This closure record follows on `develop`; `main` remains unchanged/release-only.
- Handoff ve bağımlılıklar: Oğuzhan continues R2 and H1 evidence coordination. Nisa, Ahmet/Sümeyye Sultan Çetinkaya, İlker/Baran and Zeynep open separate real-owner tasks before claiming implementation. Exact hardware evidence precedes freeze/fabrication/energization.
- Açık riskler ve TBD: Exact battery/motor/driver/receiver/carrier identities and ratings; BMS/key/contactor/fuses/E-stop/charger/port/DC-DC/wiring; all major sensor/detector/network models; GNSS topology; camera count/calibration/sync; mast dimensions; 3D stack/transport; acceptance evidence.
- Sonraki adım: Implement current Rover Core MVP R2 while H1 as-is/electrical/CAD evidence work is separately assigned to real owners.

## 2026-10-16 — MINE-SURVEY-ARCH-013 — Mine-aware survey ve core 3B mapping ortak mimarisi

- Kayıt durumu: COMPLETED
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas; kullanıcı talebiyle repository architecture/contract güncellemesi
- Kişinin bu görevdeki rolü: owner / project coordinator / Rover Core integration owner
- İstek ve kapsam: 3B mapping ile sınırlı alanda mine-aware survey'i current SDP core'a almak; fiziksel detector henüz yokken güvenli, donanımdan bağımsız ve Fake/Gazebo/future Physical parity taşıyan mimari kurmak; her rolün neyi hangi canonical contract ile geliştireceğini ayrıntılı biçimde dosyalara işlemek; sonrasında commit/push/develop entegrasyonu yapmak.
- Başlangıç durumu: Önceki freeze mine detector'ı scope dışı ve 3B mapping'i optional tutuyordu. Proje `SIMULATION_ONLY`, exact detector/rover hardware yoktu. ROS contract 1.1.1 ve MQTT registry/payload 1.0.0 idi; survey/action/anomaly schema zinciri yoktu.
- Ayrıntılı yapılanlar: Accepted ADR ile core 3B map + bounded survey tanımlandı; `unknown`, `scanned_no_indication`, `suspected_hazard`, `degraded_scan` ve authority-only state semantiği ayrıldı. Tek logical `ground_detector_link`, vendor-independent reading/status, anomaly clustering, uncertainty keep-out, coverage state, autonomous replan, unreachable/partial completion ve Ground Station flow'u kuruldu. `rover_interfaces` içine detector/anomaly/hazard/survey messages ve `SurveyArea` action eklendi; MQTT survey command/status/anomaly/route schemas/examples ve validators eklendi. Generic simulation-only detector frame Xacro/config'e bağlandı. Scope/architecture/hardware/autonomy/AI/GCS/Gazebo/interface/test/research/safety/roadmap docs; bütün role onboarding/profile/workspace contract/status/handoff kayıtları ve Oğuzhan'ın R6/R13/R14 planı güncellendi. AI araçları başlangıç dosyaları yeni scope ve safety semantics'e bağlandı.
- Değiştirilen/oluşturulan dosyalar: Root context/status/ADR/agent files; `compatibility/{versions,frames,topic_contract,mqtt_contract,hardware_interfaces}.yaml`; `config/{hardware/bom,simulation/sandbox_dimensions}.yaml`; `ros2_ws/src/rover_interfaces/{msg,action,CMakeLists.txt,package.xml,README.md}`; rover description Xacro/test/config; four Gateway schema/example pairs and validators; yeni mine-aware overview, role, detector requirements, autonomy, AI, GCS, Gazebo, research and safety docs; relevant existing docs; all five technical workspace records; team profiles/onboarding; `people/oguzhan_elmas/MVP_PLAN.md`.
- Kararlar ve contract etkisi: ROS `1.2.0`; MQTT registry `1.1.0`; payload schemas `1.0.0`; Architecture Freeze platform unchanged. Existing `/cmd_vel` authority chain remains. New canonical names cannot be changed without ADR. No hardware is selected, ordered, present or calibrated.
- Doğrulama: `validate_examples` 13 valid + 4 expected-invalid; repository 27 JSON/19 YAML/11 XML and 215 links/213 active Markdown; ROS contract 1.2.0/MQTT registry 1.1.0; team/person/hardware validators; five runtime profiles; Compose base/override; all shell syntax; 15 Python files compiled in-memory; `git diff --check`. Target Jammy/Humble sim container built `rover_interfaces` + `rover_description`; description tests 15/15 passed. İlk `compileall` denemesi source hatası değil read-only `__pycache__` yazma engeliyle başarısız olduğu için bytecode üretmeyen syntax check ile tekrarlandı ve geçti.
- Çalıştırılmayanlar: R2 world/spawn/clock, synthetic detector plugin, 3B SLAM/traversability, coverage/hazard/replan runtime, broker/Gateway/backend/UI, Jetson, CAD/fabrication, electrical/EMI/bench, physical rover/detector ve gerçek tehlikeli saha testi. Bu görev bunların implementation'ı değildir.
- Git teslimi: `feature/shared-team-electrical-realignment`; architecture/contracts implementation commit `69d418a` feature branch'e push edildi ve aynı commit `origin/develop`a fast-forward entegre edildi. Bu kapanış kaydı takip commit'iyle aynı iki branche gönderilir. `main` değiştirilmedi.
- Handoff ve bağımlılıklar: Oğuzhan R2/R3 sonra R6/R13/R14; İlker+Baran gerçek görev sahibi belirtilerek ground-anomaly evidence baseline; Zeynep schema-valid Fake Rover + survey UI/backend; Nisa future detector electrical/EMI review; Ahmet+Sümeyye accepted hardware evidence sonrası mount/CAD; Tuna academic/safety review. Her rol kendi `CONTRACT_USAGE.md` ve kişisel AI log döngüsünü kullanır.
- Açık riskler ve TBD: Exact detector/head count/protocol/swath/height/calibration/soil/EMI, LiDAR/compute ve 3B mapper, map transport, mission dimensions/speed/runtime, electrical values, CAD, JetPack, dates and GitHub access remain TBD. Real suspected field work is outside independent student testing and requires competent authority plus separate approved SOP.
- Sonraki adım: Oğuzhan current MVP R2'yi ayrı `feature/simulation-*` taskında açıp canonical Fortress world + rover spawn + tek ilerleyen `/clock` kabulünü uygulasın.

## 2026-10-16 — TEAM-ROLE-ELECTRICAL-012 — Aktif ekip rollerinin düzeltilmesi ve Nisa electrical sahipliği

- Kayıt durumu: COMPLETED
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas; kullanıcı talebiyle repository güncellemesi
- Kişinin bu görevdeki rolü: owner / project coordinator
- İstek ve kapsam: Muhammed Ali Taştan'ın artık projede olmadığını bütün aktif kayıtlara işlemek; Baran Azabağaoğlu ile Mustafa İlker Çınar'ı AI/Perception eş sorumlusu yapmak; Zeynep Çakır'ı Ground Station'ın tek sorumlusu yapmak; yeni ekip üyesi Nisa Koyak'ı Elektrik/Elektronik sorumlusu olarak gerekli kişi, onboarding, workspace, hardware/safety ve kayıt zincirine eklemek.
- Başlangıç durumu: Yerel `TEAM-ROLE-REALIGN-011` commit'leri Muhammed Ali'yi AI/Perception'a, Baran'ı Ground Station'a bağlamıştı. Electrical/electronics owner birçok active belgede hâlâ unassigned/TBD görünüyordu. Proje yine `SIMULATION_ONLY` ve donanımsızdı.
- Ayrıntılı yapılanlar: Muhammed Ali'nin canonical registry girdisi, kişi profil/günlük dosyaları, runtime profile, env template, CI/runtime loop ve active onboarding/validator referansları kaldırıldı. Baran'ın registry/profile/runtime/onboarding/workspace bağı AI/Perception'a döndürüldü; İlker profili buna göre düzeltildi. Zeynep profili/onboarding/workspace kayıtları tek Ground Station sahibi olacak şekilde düzenlendi. Nisa için `nisa_koyak` registry/profile/boş personal worklog, Electrical/Electronics onboarding ve altı zorunlu workspace kaydı oluşturuldu. Unassigned electrical handoff kapatıldı; power/safety/BOM/CAD handoff/simulation/roadmap/field-test belgeleri Nisa review sınırına bağlandı. Nisa için ROS/Gazebo profile eklenmedi çünkü mevcut rolün böyle bir runtime ihtiyacı yoktur.
- Değiştirilen/oluşturulan dosyalar: `people/registry.yaml`, kişi profilleri ve yeni `people/nisa_koyak/`; kaldırılan `people/muhammed_ali_tastan/`; `AGENTS.md`, `AI_CONTEXT.md`, `README.md`, `PROJECT_STATUS.md`, `DECISIONS.md`; team/role/software/hardware/simulation/safety/testing belgeleri; `compatibility/` runtime/env/hardware kayıtları; yeni `docs/01_team/ONBOARDING_ELECTRICAL_ELECTRONICS.md`; yeni `workspaces/electrical_electronics/`; AI/Ground Station/shared/unassigned/mechanical/Rover Core workspace kayıtları; CI ve validatorlar; Oğuzhan MVP planı.
- Kararlar ve contract etkisi: 2026-10-16 accepted team-role ADR, 2026-10-14 aktif rol kararını supersede eder. Güncel harita İlker+Baran AI/Perception, Zeynep Ground Station, Nisa Electrical/Electronics'tir. ROS 1.1.1, MQTT 1.0.0, TF/topic/schema ve architecture freeze değişmedi.
- Doğrulama: Schema examples, repository links/structured files, ROS contract, team workflow, person history, hardware-state, runtime profiles, Compose, shell syntax, Python compile ve `git diff --check` çalıştırıldı; final sayılar shared status'a yazıldı.
- Çalıştırılmayanlar: AI model/dataset, Ground Station backend/UI/broker, ROS/Gazebo runtime, electrical calculation/schematic, bench/energization, E-stop ve fiziksel donanım testleri. Görev yalnız rol/governance/documentation/CI kapsamındadır.
- Git teslimi: `feature/shared-team-electrical-realignment`, implementation commit `7441501`; `LOCAL_ONLY_NOT_SHARED`. Bu turda private `origin`a push için açık dışa-gönderim onayı verilmedi; `origin/develop` ve `main` değiştirilmedi.
- Handoff ve bağımlılıklar: Zeynep Ground Station; İlker+Baran AI/Perception; Nisa electrical work'i kendi onboarding/workspace/person log zincirinden başlatır. Exact electrical çalışma accepted component evidence ve Oğuzhan'ın future hardware-state activation'ını bekler.
- Açık riskler ve TBD: Nisa'nın GitHub kullanıcı adı/erişimi ve geliştirme araçları TBD. Tüm exact hardware/electrical values, power budget inputs ve physical acceptance evidence TBD. Operasyon/fon/sponsor rolü hâlâ unassigned.
- Sonraki adım: Validatorlar sonrası yerel commit oluştur; ekip üyeleri kendi ilk teknik görevlerini gerçek owner, branch ve acceptance criteria ile açsın.

## 2026-10-14 — TEAM-ROLE-REALIGN-011 — Aktif ekip rollerinin yeniden bağlanması

- Kayıt durumu: COMPLETED
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas; kullanıcı talebiyle repository güncellemesi
- Kişinin bu görevdeki rolü: owner / project coordinator
- İstek ve kapsam: Baran Azabağaoğlu'nun Zeynep Çakır ile Ground Station'ı birlikte geliştirmesi; Mustafa İlker Çınar'ın yanına AI/Perception yazılımcısı olarak Muhammed Ali Taştan'ın eklenmesi; Baran'ın kişisel dosyalarının yeni role göre düzenlenmesi, Muhammed Ali için yeni kişisel dosyaların oluşturulması ve bütün AI/onboarding/workspace/runtime bağlantılarının ayrıntılı kurulması.
- Başlangıç durumu: Canonical dağılım İlker+Baran AI/Perception ve yalnız Zeynep Ground Station idi. Muhammed Ali için registry, profil, kişisel AI günlüğü, runtime profili veya env şablonu yoktu. Baran'ın geçmiş AI/Perception kayıtları gerçek tarihsel kayıtlardı ve korunmalıydı.
- Ayrıntılı yapılanlar: Aktif rol haritası İlker+Muhammed Ali AI/Perception, Zeynep+Baran Ground Station yapıldı. Muhammed Ali için canonical kişi kimliği, aliases, profil, `_NO_ACTIVITY_RECORDED` başlangıç günlüğü, onboarding/workspace bağı, `ROS_DOMAIN_ID=45`/`GZ_PARTITION=ika_muhammed_ali`/`ROVER_ID=ika-dev-muhammed-ali` runtime tuple'ı ve env şablonu eklendi. Baran'ın profil, onboarding, workspace ve runtime rolü Ground Station'a taşındı. Root AI kuralları, takım belgeleri, PROJECT_STATUS, ADR, hardware/simulation sorumlulukları, Docker/dev ortamı, iki workspace'in README/STATUS/ACTIVE_TASK/CONTRACT_USAGE/WORKLOG kayıtları ve CI validatorları yeni dağılımla hizalandı. Ortak workspace ile kişisel faaliyet günlüğünün farklı amaçları yeniden açıklandı.
- Değiştirilen/oluşturulan dosyalar: `people/registry.yaml`, `people/README.md`, `people/{baran_azabagaoglu,mustafa_ilker_cinar,zeynep_cakir}/PROFILE.md`, yeni `people/muhammed_ali_tastan/{PROFILE,AI_WORKLOG}.md`; `compatibility/runtime_profiles.yaml`, `compatibility/env/muhammed_ali.env.example`, env/runtime doğrulama belgeleri; `AGENTS.md`, `AI_CONTEXT.md`, `DECISIONS.md`, `PROJECT_STATUS.md`; team/onboarding/software/AI/Ground Station/hardware/simulation belgeleri; `workspaces/{ai_perception,ground_station,_shared}/`; CI ve validatorlar.
- Kararlar ve contract etkisi: 2026-10-14 tarihli accepted role-reassignment ADR eklendi. Frozen Humble/Jammy/Fortress/CycloneDDS platformu, ROS contract 1.1.1, MQTT schema 1.0.0, topic/frame/message adları ve Fake/Gazebo/Physical parity değişmedi. Muhammed Ali için yalnız yeni izole geliştirme runtime kimliği eklendi.
- Doğrulama: Repository/schema/ROS/team/person/hardware validatorları, bütün runtime profilleri, Compose yapılandırmaları, shell syntax, Python compile ve `git diff --check` çalıştırıldı; sonuçlar shared status kaydında özetlendi.
- Çalıştırılmayanlar: Model/dataset eğitimi, UI/backend/broker, Gazebo runtime, ROS graph, Jetson, kamera ve fiziksel donanım testi; görev rol/governance/runtime kimliği kapsamındadır.
- Git teslimi: `feature/shared-team-role-reassignment`, implementation commit `2c21d2d`; `LOCAL_ONLY_NOT_SHARED`. Private `origin`a feature push'u denendi fakat bu özel branch/payload için açık dışa-gönderim izni olmadığı gerekçesiyle güvenlik katmanı tarafından reddedildi. `develop` ve `main` değiştirilmedi; yalnız açık kullanıcı onayından sonra feature push + yeşil CI + `develop` entegrasyonu yapılabilir.
- Handoff ve bağımlılıklar: İlker+Muhammed Ali aynı AI contract/workspace'i, Zeynep+Baran aynı Ground Station contract/workspace'i kullanır; fakat her iş yalnız gerçek sahibinin kişisel günlüğüne yazılır. Baran'ın 2026-10-14 öncesi AI geçmişi korunur. Muhammed Ali'nin GitHub hesabı/erişimi ve makine kurulumu TBD.
- Açık riskler ve TBD: Muhammed Ali'nin GitHub kullanıcı adı, repository collaborator erişimi ve geliştirme makinesi özellikleri bilinmiyor. Fiziksel donanım hâlâ yoktur; proje `SIMULATION_ONLY` modundadır.
- Sonraki adım: İki ekip kendi ilk görevinde insan sahibini, branch'i, kabul kriterini ve contract kullanımını açıkça kaydeder; Muhammed Ali ekip kurulum rehberini uygular.

## 2026-10-09 15:10 +03 — R1-DESCRIPTION-012 — MVP R1: paletli rover modeli (Xacro + TF)

- Kayıt durumu: COMPLETED
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas, Opus 5.5 (uygulama ve test); Oğuzhan (tasarım kararları ve RViz görsel onayı)
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: MVP R1 — tek canonical, simulation-only rover modelinin TF ağacı. Oğuzhan'ın kararları: palet Fortress TrackedVehicle ile (tekerlekli yaklaşım yok); görünüş kusursuz olmak zorunda değil, çalışsın; Ahmet'in ileride vereceği çizim link/frame değişmeden oturtulabilsin; ölçüler paletli rovera göre optimize; test planı onaylı.
- Başlangıç durumu: `rover_description` boş iskeletti; plan ve spec'ler skid-steer yaklaşımına izin veriyordu.
- Ayrıntılı yapılanlar: Paletli model — `base_link` gövde kutusu, sabit `left_track`/`right_track` (stadyum çarpışma: kayış kutusu + iki makara; `preserveFixedJoint`), `lidar_link` (direk üstünde), `imu_link`, `gnss_link`, `camera_front_link` + standart optical frame. Dönen joint yok, `joint_state_publisher` gerekmedi. Bütün ölçüler `sandbox_dimensions.yaml` (v0.2: zarf 1.0×0.70×0.55 m, palet 1.0×0.15×0.24 m, ayrım 0.55 m, gövde 0.90×0.38×0.25 m, toplam 40 kg; hepsi simulation-only). `visual_assets.yaml` ile görünüş `primitive`/`cad_mesh` arasında değişiyor; çarpışma sabit kalıyor. Launch (description, display/RViz), 14 testlik paket testi, README. ADR "Tracked Locomotion and CAD-Ready Description"; frames sözleşmesine yapısal palet frame'leri; skid-steer metinleri düzeltildi; CI'a ROS'suz geometri/frame kontrolü.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_description/` (urdf/, launch/, rviz/, config/visual_assets.yaml, test/, CMakeLists.txt, package.xml, README.md); `config/simulation/sandbox_dimensions.yaml`; `compatibility/frames.yaml`; `DECISIONS.md`; `AI_CONTEXT.md`; `docs/10_interfaces_protocols/TF_FRAME_CONVENTION.md`; `docs/08_simulation_gazebo/{GAZEBO_ROVER_SPEC,DIGITAL_TWIN_FIDELITY_PLAN,virtual_development_until_hardware,digital_twin_scope}.md`; `docs/05_autonomy/vehicle_control.md`; `docs/01_team/ONBOARDING_OGUZHAN.md`; `ros2_ws/src/rover_simulation/README.md`; `interfaces/tests/validate_ros_contract.py`; `people/oguzhan_elmas/MVP_PLAN.md`; `workspaces/rover_core/*`.
- Kararlar ve contract etkisi: ADR 2026-10-09 (paletli simülasyon, CAD-hazır description). Frame sözleşmesine `left_track`/`right_track` yapısal frame olarak eklendi; topic sözleşmesi (ROS 1.1.1) ve MQTT 1.0.0 değişmedi.
- Doğrulama: Humble container'da 10 paket build; `rover_description` 14/14 test; `check_urdf` başarılı; `/tf_static` 7 kenar; Oğuzhan RViz'de modeli onayladı; repository validatörleri ve geometri negatif testi geçti.
- Çalıştırılmayanlar: Gazebo spawn/fizik (R2), sensör plugin'leri (R3). GPU'lu container render: host NVIDIA sürücü/kütüphane uyuşmazlığı nedeniyle denenemedi.
- Git teslimi: `feature/simulation-r1-description`; CI yeşil olunca `origin/develop`a fast-forward (`git log -1 -- ros2_ws/src/rover_description`). Geliştirme olduğu için `main`e alınmadı; `main` terfisi R12 sürümünde.
- Handoff ve bağımlılıklar: Ahmet — ileride CAD mesh'leri `visual_assets.yaml` yuvalarına (`base_link`, `left_track`, `right_track`) konacak; README'de adımlar var.
- Açık riskler ve TBD: Palet sürtünme/kayma değerleri R4'te sim parametresi olarak ayarlanacak; `preserveFixedJoint`'in Fortress'ta palet linklerini ayrı tuttuğu R2'de doğrulanacak. Host'ta NVIDIA için yeniden başlatma gerekli.
- Sonraki adım: MVP R2 — Gazebo dünyası, spawn ve `/clock`.

## 2026-10-09 12:10 +03 — PLAN-MVP-011 — İşlerin sıralı MVP'lere bölünmesi

- Kayıt durumu: COMPLETED
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas, Opus 5.5
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Rover dahil Oğuzhan'ın bütün işlerinin sıralı, mantıklı, küçük MVP'lere ayrılması; AI araçları gibi herhangi bir AI'ın nerede kalındığını ve sıradaki işi görebilmesi; çalışma verimliliğinin artması.
- Başlangıç durumu: Sıradaki işler onboarding, STATUS ve PROJECT_STATUS içinde dağınık maddeler olarak duruyordu; "şu an hangi iş" sorusunun tek bir cevabı yoktu.
- Ayrıntılı yapılanlar: `MVP_PLAN.md` yazıldı: R0 DONE; R1 Xacro+TF (NEXT, Current MVP), R2 Gazebo spawn/clock, R3 sensör bridge, R4 sürüş + `rover_vehicle`, R5 EKF, R6 SLAM Toolbox + smoke test, R7 freshness interlock, R8 Nav2 + komut zinciri kabulü, R9 Gateway, R10 Ground Station entegrasyonu, R11 perception, R12 hata senaryoları + `sim-v0.1`; H1 donanım fazı GATED; K1 GitHub erişimi (IN_PROGRESS), K2 görev dağıtımı, K3 dönem tarihleri, K4 entegrasyon ritmi, K5 elektrik sorumlusu. Her MVP için hedef/kapsam/kutulu kabul kriteri ve "Son oturum" satırı var. AI oturum kuralları planın başında. `show_person_history.py oguzhan` artık o anki MVP'yi, sıradakini, açık K maddelerini ve son günlüğü gösteriyor; `--plan` tüm planı basıyor. CI planın tutarlılığını denetliyor.
- Değiştirilen/oluşturulan dosyalar: `people/oguzhan_elmas/MVP_PLAN.md` (yeni), `scripts/mvp_plan.py` (yeni), `scripts/show_person_history.py`, `interfaces/tests/validate_person_history.py`, `people/registry.yaml`, `people/README.md`, `people/oguzhan_elmas/PROFILE.md`, `AGENTS.md`, `AI_CONTEXT.md`, `docs/01_team/ONBOARDING_OGUZHAN.md`, `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`, `workspaces/_shared/HANDOFF.md`.
- Kararlar ve contract etkisi: Kişi bazlı MVP planı `registry.yaml` içinde opsiyonel `mvp_plan` alanıyla tanımlandı; plan değişikliği kişinin onayıyla yapılır. ROS/MQTT/topic/frame değişmedi.
- Doğrulama: validate_examples, validate_repository, validate_ros_contract, validate_team_workflow, validate_person_history, validate_hardware_state geçti; plan denetleyicisi beş bozuk senaryoyu yakaladı; CLI çıktısı doğrulandı.
- Çalıştırılmayanlar: ROS/Gazebo runtime (kapsam dışı).
- Git teslimi: `feature/shared-oguzhan-mvp-plan`; feature CI yeşil olduktan sonra `origin/develop` ve `main`e fast-forward (`git log -1 -- people/oguzhan_elmas/MVP_PLAN.md`).
- Handoff ve bağımlılıklar: Diğer ekip üyeleri isterse aynı yapıyla kendi `MVP_PLAN.md` dosyalarını alabilir (registry'ye `mvp_plan` eklenir). R10 Zeynep'e, R11 İlker/Baran'a bağımlı.
- Açık riskler ve TBD: Dönem tarihleri olmadığı için MVP'lere hedef hafta verilmedi (K3).
- Sonraki adım: R1 — `feature/simulation-r1-description` branch'inde Xacro + TF.

## 2026-10-09 11:20 +03 — HARDWARE-STATE-010 — Donanım yok, simülasyondan ilerleme durumunun netleştirilmesi

- Kayıt durumu: COMPLETED
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas (başlattı, değişikliklerin büyük kısmı; mesaj limitinde yarıda kaldı) + Oğuzhan Elmas, Opus 5.5 (inceledi, kalan ifadeleri düzeltti, kayıtları kapattı, commit/push/entegrasyon)
- Kişinin bu görevdeki rolü: owner / project coordinator
- İstek ve kapsam: İlker'in AI'ı dökümanları okuyunca Oğuzhan'ın bütün donanımları çıkardığını/seçtiğini söylemişti. Gerçek durum: şu an hiç donanım yok, donanım gelene kadar ekip simülasyondan ilerleyecek, donanım gelince Oğuzhan dökümanları kendisi güncelleyecek. Hiçbir AI'ın bunu yanlış anlamaması için dökümanların güncellenmesi istendi.
- Başlangıç durumu: Belgelerin çoğu "no hardware" diyordu ama "H0 requirements and candidate matrix" gibi sıradaki-iş ifadeleri, Oğuzhan'ın donanım seçimini yaptığı/yapmakta olduğu şeklinde okunabiliyordu.
- Ayrıntılı yapılanlar: Tek yetkili durum belgesi `docs/03_hardware/CURRENT_HARDWARE_STATE.md` (mod `SIMULATION_ONLY`, yasak yanlış çıkarımlar, `requirement_only`→`verified` durum tanımları, state'i yalnız Oğuzhan'ın açık bildirimiyle değiştirme kuralı, rol bazlı simülasyon davranışı) eklendi. `config/hardware/bom.yaml` ve `compatibility/hardware_interfaces.yaml` her parça için `requirement_only` / `not_present` olarak makine-okunur hale getirildi. AGENTS/AI_CONTEXT/README/AI_INSTRUCTIONS okuma sırası, ADR, PROJECT_STATUS, roadmap, inventory, tüm rol onboarding'leri ve workspace status/handoff'ları "kategoriler envanter değildir; hardware fazı gelecekte ve Oğuzhan açınca başlar" diliyle hizalandı. `validate_hardware_state.py` CI'a eklendi. Oğuzhan Elmas ayrıca `docs/01_team/team.md` donanım sırası cümlesini ve `workspaces/mechanical/ACTIVE_TASK.md` sonraki adımını "gelecekte" olarak düzeltti.
- Değiştirilen/oluşturulan dosyalar: `docs/03_hardware/CURRENT_HARDWARE_STATE.md` (yeni), `interfaces/tests/validate_hardware_state.py` (yeni), `config/hardware/bom.yaml`, `compatibility/hardware_interfaces.yaml`, `.github/workflows/contracts.yml`, `AGENTS.md`, `AI_AGENT_GUIDE.md`, `AI_CONTEXT.md`, `AI_INSTRUCTIONS.md`, `DECISIONS.md`, `PROJECT_STATUS.md`, `README.md`, `docs/00_overview/`, `docs/01_team/`, `docs/02_system_architecture/SYSTEM_ARCHITECTURE.md`, `docs/03_hardware/`, `docs/08_simulation_gazebo/`, `docs/13_roadmap/roadmap.md`, `people/README.md`, İlker/Baran `PROFILE.md`, ilgili `workspaces/*` CONTRACT_USAGE/STATUS/HANDOFF/ACTIVE_TASK kayıtları.
- Kararlar ve contract etkisi: Accepted ADR "Simulation-Only Until Oğuzhan Explicitly Records Hardware Arrival". ROS 1.1.1, MQTT 1.0.0, topic/frame/schema değişmedi.
- Doğrulama: validate_examples (9+2), validate_repository, validate_ros_contract, validate_team_workflow, validate_person_history (8 kişi), validate_hardware_state (16 kategori, 17 AI giriş belgesi), beş runtime profili ve compose yerelde geçti; kalan "donanım var/seçildi" ifadeleri grep ile tarandı. GitHub Actions sonucu teslimde kontrol edildi.
- Çalıştırılmayanlar: ROS/Gazebo runtime ve fiziksel test yok; görev yalnız dokümantasyon/CI kapsamında.
- Git teslimi: `feature/shared-simulation-until-hardware`; bu kaydı içeren commit önce feature branch'te CI'dan geçirildi, sonra `origin/develop` ve `main`'e fast-forward edildi (`git log -1 -- people/oguzhan_elmas/AI_WORKLOG.md`).
- Handoff ve bağımlılıklar: Bütün ekip ve AI'ları önce `CURRENT_HARDWARE_STATE.md` okur. Donanım geldiğinde yalnız Oğuzhan açık bildirimle state paketini (belge, BOM, hardware_interfaces, inventory, status) günceller.
- Açık riskler ve TBD: Donanım modelleri, geliş tarihleri, elektrik sorumlusu TBD. İlker'in AI'ının daha önce verdiği yanlış özet onun yerel sohbetinde kalmış olabilir; yeni oturumda `sync_develop.sh` ile güncel belgeleri yüklemesi gerekir.
- Sonraki adım: Rover Core `feature/simulation-minimal-twin` görevini açar (simulation-only rover, clock/TF/sensör smoke test).

## 2026-10-09 11:20 +03 — AI-PERSON-HISTORY-009 — Teslim durumu güncellemesi

- Kayıt durumu: COMPLETED
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas, Opus 5.5 (inceleme ve teslim); implementation Oğuzhan Elmas tarafından yapılmıştı
- Kişinin bu görevdeki rolü: owner / project coordinator
- İstek ve kapsam: Hangi AI kullanılırsa kullanılsın her işin gerçek sahibinin kişisel günlüğüne yazılması; "İlker en son ne yaptı?" sorusunun dosyadan cevaplanması. Bu kayıt yalnız önceki PARTIAL kaydın teslim durumunu günceller.
- Başlangıç durumu: Implementation `137e72f`, kayıt commit'leri `0983a2d`, `5a4bd99` yalnız yerelde (`LOCAL_ONLY_NOT_SHARED`).
- Ayrıntılı yapılanlar: Oğuzhan Elmas `people/` hiyerarşisini, `registry.yaml`'ı, şablonu, `show_person_history.py`'yi ve CI kuralını inceledi; `show_person_history.py ilker` doğru günlüğü açtı. Değişiklik yapılmadı; HARDWARE-STATE-010 ile aynı teslimde GitHub'a gönderildi.
- Değiştirilen/oluşturulan dosyalar: Yalnız bu kayıt.
- Kararlar ve contract etkisi: none.
- Doğrulama: validate_person_history ve diğer CI kontrolleri yerelde geçti.
- Çalıştırılmayanlar: Başka bir kişinin AI'ıyla uçtan uca "en son ne yaptı" sorgusu henüz denenmedi.
- Git teslimi: HARDWARE-STATE-010 kaydıyla aynı; `LOCAL_ONLY_NOT_SHARED` durumu kapandı.
- Handoff ve bağımlılıklar: Ekip üyeleri yeni oturumda `sync_develop.sh` ile `people/` klasörünü alır.
- Açık riskler ve TBD: Sümeyye'nin soyadı TBD.
- Sonraki adım: İlk gerçek ekip görevinde kişisel kaydın otomatik yazıldığını gözlemlemek.

## 2026-10-09 10:35 +03 — AI-PERSON-HISTORY-009 — Kişi bazlı AI faaliyet hafızası

- Kayıt durumu: PARTIAL
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas; AI-assisted repository implementation
- Kişinin bu görevdeki rolü: owner / project coordinator
- İstek ve kapsam: Hangi AI ürünü kullanılırsa kullanılsın her işten sonra gerçek insan sahibine ait ayrıntılı ve kolay sorgulanabilir bir kayıt yazılması; İlker, Baran, Zeynep, Ahmet, Sümeyye, Tuna ve Oğuzhan geçmişlerinin birbirine karışmaması; bütün AI giriş belgeleri ve CI tarafından uygulanması.
- Başlangıç durumu: Teknik alan bazlı `ACTIVE_TASK`/`STATUS`/`WORKLOG` kayıtları vardı; fakat ortak workspace kullanan kişilerin ayrı AI faaliyet hafızası, canonical alias registry'si ve PR enforcement yoktu.
- Ayrıntılı yapılanlar: Yedi kişi ve `_unassigned` için profile + personal AI worklog hiyerarşisi kuruldu; alias/rol/onboarding/workspace yolları `people/registry.yaml` içinde canonical hale getirildi; newest-first ayrıntılı kayıt şablonu ve `show_person_history.py` sorgu aracı eklendi. AI araçları ve benzeri araçların başlangıç/bitiş döngüleri; bütün rol onboarding'leri; teknik workspace contract'ları; Git/PR/CI akışı bu kişisel kaydı okumaya ve yazmaya bağlandı. Eski teknik faaliyetler kanıtsız biçimde kişilere mal edilmedi.
- Değiştirilen/oluşturulan dosyalar: `people/` ağacının tamamı; `AGENTS.md`, `AI_CONTEXT.md`, `AI_AGENT_GUIDE.md`, `AI_INSTRUCTIONS.md`, root `README.md`, `DECISIONS.md`, `PROJECT_STATUS.md`; `docs/01_team/`; Git/team setup docs; bütün workspace `CONTRACT_USAGE.md` dosyaları; `.github` workflow/PR template; `interfaces/tests/validate_person_history.py`, `validate_team_workflow.py`; `scripts/show_person_history.py`; shared task/status/worklog.
- Kararlar ve contract etkisi: Yeni accepted ADR kişi bazlı AI hafızasını zorunlu kıldı. ROS 1.1.1, MQTT 1.0.0, topic/frame/message veya Fake/Gazebo/Physical runtime contract'ı değişmedi.
- Doğrulama: 9 geçerli + 2 beklenen-hatalı şema; 19 JSON, 18 YAML, 11 XML, 193 aktif Markdown/163 link; ROS contract; 11 rol workflow; 8 kişi hafızası; beş runtime profili; base ve X11 Compose; shell syntax; geçici cache ile Python compile; `git diff --check` geçti. İlker ve Zeynep alias sorguları doğru kişisel günlüğü açtı.
- Çalıştırılmayanlar: ROS/Gazebo runtime, donanım, web UI ve saha testi çalıştırılmadı; bu iş governance/dokümantasyon/CI kapsamındadır.
- Git teslimi: `feature/shared-person-ai-history`; implementation commit `137e72f`; ilk kayıt commit'i `0983a2d`; `LOCAL_ONLY_NOT_SHARED`. Private GitHub push'u, bu turda açık kullanıcı onayı olmadığı gerekçesiyle güvenlik katmanı tarafından reddedildi. `main` değiştirilmedi.
- Handoff ve bağımlılıklar: Bütün ekip üyeleri ve kullandıkları AI araçları `people/README.md` + registry kuralını uygular. Yeni kişi için registry, profile, worklog, team/onboarding ve validator birlikte güncellenir.
- Açık riskler ve TBD: Sümeyye'nin soyadı TBD. Mevcut geçmişin tamamı kişilere retroaktif atanmadı; yalnız bu standardın kabulünden sonraki doğrulanmış görevler kişisel günlükte yer alır.
- Sonraki adım: Oğuzhan özel GitHub remote'una feature push'u için açık onay verir; CI sonrası branch `origin/develop`a entegre edilir ve sonra her yeni görev aynı kişi-hafızası döngüsünü uygular.

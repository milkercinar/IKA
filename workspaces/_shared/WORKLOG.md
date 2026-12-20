# Worklog - Ortak Entegrasyon

## 2026-12-09 — OPS-SPONSOR-BRIEF-001 — Sponsor bilgilendirme metni

- İnsan sahibi Mustafa İlker Çınar; uygulayan Mustafa İlker Çınar. Kod/sözleşme değişikliği yok.
- Çıktı: Mustafa İlker Çınar Doc "TURAN İKA — Sponsor Bilgilendirme Metni" (İlker'e özel; paylaşım İlker'in kararı). Kaynak: ürün mimarisi, donanım durumu, PROJECT_STATUS, ekip, EXP_FUSION_002.
- İddia sınırı: simülasyon sonuçları simülasyon olarak; donanım "mevcut, kabulü yok"; sensörler "aday"; "temiz/güvenli alan" dili yok.
- Açık: iletişim, kurum adı ve sponsora sunulacak karşılık ekipçe doldurulacak.

## 2026-11-24 — R12-GCS-E2E-050 — Ground Station backend + Gazebo Gateway uçtan uca (EXP_GCS_001 3/3)

- İnsan sahibi Oğuzhan Elmas; uygulayan Oğuzhan Elmas. Zeynep'in backend kodu değiştirilmedi, yalnız çalıştırıldı.
- Zincir: HTTP (arayüz yerine) → GS backend → MQTT → Gateway → ROS 2/Gazebo → telemetri/olay → backend. Tarama `completed` (madde 7 `partial`), belirti 0.12–0.15 m, reddedilen 0, durdurma 0.1 s / 1.6–1.8 s. `sim-v0.1` kontrol listesi 5. adımın otomatik ön kontrolü; tarayıcıyla elle gösterim açık.
- Çalıştırılmayanlar: React arayüzü/tarayıcı, kimlikli/TLS broker, gerçek ağ, Fake Rover ile aynı testin eşitlik koşusu.
- Handoff: `_shared/HANDOFF.md` (Zeynep, bilgi).

## 2026-11-07 — SHARED-AUTHORITY-030 kapanış ve teslim kanıtı

- Feature commit `1855c01`, PR #24, merge commit `e1c4ab8` doğrulanmış `origin/develop` üzerindedir; `main` değişmedi. Başka ekip üyelerinin yerel kopyası `git fetch/pull` yapmadan otomatik güncellenmez.
- Ubuntu host üzerinde `validate_examples` (13 valid/4 expected-negative), `validate_repository` (76 JSON/41 YAML/11 XML/447 link), `validate_ros_contract`, `validate_team_workflow`, `validate_person_history`, `validate_hardware_state`, iki Python betiğine `py_compile`, Git execute mode (`100755`) ve `git diff --check` geçti. GitHub Actions `validate` run `42385448569` yeşil. GitHub API: `main` review count 0, `develop` required review yok, `validate` zorunlu.
- Çalıştırılmayanlar: Gazebo canlı launch, GPU hızlanma kabulü, Ground köprüsü/Fake/Gazebo parity ve fiziksel rover. `nvidia-smi` bu oturumda sürücüye erişemedi; GPU konusu makine sahibi tarafından ayrı doğrulanır.
- Handoff: Zeynep kendi PR'ını kaptan onayı beklemeden CI yeşilse `develop`a entegre eder. Kalıcı dış LiDAR/RTK alanı ancak ilgili Gateway sahibiyle ADR/test; ortak ROS/MQTT sürümleri değişmedi.

## 2026-11-07 — SHARED-AUTHORITY-030 — rol yetkisi ve Ground blokajları

- İnsan sahibi Oğuzhan Elmas; uygulayan Oğuzhan Elmas (AI). Zeynep'in `GS-SIM-BRIDGE-001` kodu veya testleri bu göreve atfedilmez.
- Oğuzhan'ın onay kaldırma talimatı merkezi karar/ADR, AGENTS/AI_CONTEXT, Git/rol/Ground belgeleri ve durum kayıtlarına işlendi. Kaptan kişisel mikro-onay kapısı kalktı; paylaşılan contract değişimi, release ve fiziksel güvenlik kapıları kanıta bağlı.
- `rover_vehicle_node.py` ve `synthetic_ground_detector.py` Git execute bit'i düzeltildi. ROS/MQTT/schema değişmedi. `GS-SURVEY-UI-001` PR #23 merge kanıtı düzeltildi; Zeynep'in ayrı sim köprüsü feature dalı korunur.
- Test/Git teslim: Bu kayıt yazılırken beklemede; sonuç follow-up kapanış kaydında verilir. Host `nvidia-container-cli 1.20.0` mevcut, `nvidia-smi` bu oturumda sürücüye erişemedi; GPU hızlanması iddia edilmez.
- Sonraki adım: repo validatorları ve CI ardından `origin/develop` teslimi.

## 2026-11-04 - TURAN-MVP-ROUTE-025 - MVP rotası ve kayıt tutarlılığı

- İnsan sahibi: Oğuzhan Elmas; uygulayan AI: Oğuzhan Elmas.
- Yapılan: `people/oguzhan_elmas/MVP_PLAN.md` TURAN'a göre güncellendi (R sırası aynı; R6 TURAN kriteri; T1-T5; H1 aday kaydı; K2 kanıtı). Eski/çelişkili ifadeler: PROFILE, rover_core STATUS/HANDOFF, _shared ACTIVE_TASK/STATUS, CURRENT_HARDWARE_STATE rol satırı, 2026-10-07 TF ADR supersede notu, PROJECT_STATUS, bringup README, ground_scan, mechanical HANDOFF durum satırı, TURAN mimarisindeki STM32 ifadesi.
- Dokunulmayan: İlker ve Zeynep'in kendi workspace kayıtları; düzeltme ihtiyacı HANDOFF'a yazıldı.
- Doğrulama: altı repo validatörü ve `git diff --check`; ROS/Gazebo çalıştırılmadı (yalnız doküman).


## 2026-11-04 - TURAN-MODULAR-DOCS-024 kapanış: develop paylaşımı

- İnsan sahibi: Oğuzhan Elmas; uygulayan AI: Oğuzhan Elmas. Kullanıcı önceki commit/push yasağını sonraki açık talimatıyla kaldırdı.
- Teslim: `feature/shared-turan-modular-docs` üzerinde dokümantasyon commit'i `4c67692`; GitHub Actions `Contract and repository checks` run `41823016571` başarılı; aynı commit fast-forward ile `origin/develop`a gönderildi. `main` değiştirilmedi.
- Kapsam: Önceki yerel kayıt artık tarihsel aşamadır. Kod, ROS/Gazebo runtime ve fiziksel donanım işi yapılmadı; frozen contract değişmedi.
- Sonraki adım: Ekip üyeleri `bash scripts/check_dev_setup.sh` ardından temiz oturumda `bash scripts/sync_develop.sh` ile yeni dokümanları yükler; her rol kendi ürün gereksinimini ve canonical contract'ı okuyup ayrı sahipli görev açar.


## 2026-11-04 - TURAN-MODULAR-DOCS-024 - Modüler ürün belgeleri

- İnsan sahibi: Oğuzhan Elmas; uygulayan AI: Oğuzhan Elmas. Diğer ekip üyelerine uygulama atfedilmedi.
- Başlangıç: `develop` 12 commit gerideydi; `gh` kimlik doğrulamalı HTTPS ile temiz fast-forward `c998a418` baseline'ına alındı. Bu baseline Fake Rover v0.2 PR #10'u zaten `develop`a birleştirmişti; eski Ground `IN_REVIEW` kayıtları tarihsel olarak düzeltildi. Ayrı `feature/shared-turan-modular-docs` branch'i açıldı. `scripts/check_dev_setup.sh` ilk SSH denemesinde publickey hatası verdi, HTTPS credential yolu ile geçti.
- Yapılanlar: 2026-11-04 TURAN marka/ürün kararı; sabit platform/algılama ve çıkarılabilir ön modül; Airy 96 öne yatay FoV adayı, UM982 çift onboard anten + ayrı RTK correction, çoklu RGB/panorama hedefi; modül kilit/korumalı güç/CAN veya alternatif kimlik/health/Nav2 profil kapısı; Ground altı ekran/mission/3B aktarım önceliği ve sim doğrulama matrisi canonical dokümanlar ile root/rol/uydu belgelerine bağlandı. Güncel İlker+Baran AI, Zeynep Ground rol haritası korundu.
- Kanıt sınırı: `CURRENT_HARDWARE_STATE.md`te kısmi fiziksel platform `reported_present_unverified`; okul yazılım gösterimi `SIMULATION_ONLY`. Mevcut sim LiDAR 16-kanal generic; Airy/UM982/modül/panorama/RTK/3B stream uygulanmadı. Konsept ekran/rover görselleri CAD veya ölçüm değildir.
- Sözleşme: ROS 1.3.0, MQTT 1.1.0, payload 1.0.0 ve Humble/Jammy/Fortress/CycloneDDS değişmedi; yeni frame/topic/route eklenmedi. Yeni arayüzler ADR ve Fake/Gazebo/Physical parity testlerine bağlıdır.
- Doğrulama: Schema 13 valid + 4 expected-negative; repository 48 JSON/27 YAML/11 XML ve 386 local link; ROS, team, person, hardware validators ve `git diff --check` geçti. Uygulama/runtime/hardware testleri talimat gereği çalıştırılmadı.
- Git: Yerel feature branch, uncommitted ve `LOCAL_ONLY_NOT_SHARED`; kullanıcı açıkça commit/push istemedi.
- Açık kararlar: exact Airy montaj/uyumu, kamera/lens sayısı, UM982 correction yolu, modül konnektörü/CAN/kimlik, güç/lock interlock değerleri, video/3B veri protokolü, network ve test eşikleri TBD.
- Sonraki adım: Ayrı kod sohbetinde önce R6/temel güvenlik ve ihtiyaç duyulan ADR'leri sahipleriyle aç; doküman taslağı gözden geçince paylaşım kararını ayrı ver.


## 2026-10-26 - Zeynep PR #2'nin güncel develop'a entegrasyon incelemesi

- İnsan sorumlu: Oğuzhan Elmas; Ground ürün sahibi Zeynep Çakır
- Çalışan: Oğuzhan Elmas review/entegrasyon. Orijinal `GS-FAKE-001` Fake Rover kodunu Zeynep/Oğuzhan Elmas yazdı; commit sahipliği korunur.
- Görev: `GS-PR2-INTEGRATION-017`
- Yapılanlar: Conflicting PR #2 commitleri yeni shared feature branch'te tarihle birlikte korundu. Ground STATUS çatışması çözülüp 16 Ekim survey WORKLOG'u geri getirildi. `ground_station/backend/` ve `ground_station/frontend/` iskeletleri, rol/API/repository/contract kullanım rehberi ve per-Python-app committed `uv.lock` kararı eklendi. Fake Rover v0.1'in bilinmeyen topic guard'ı ve beş davranış testi eklendi.
- Sınır: ROS/MQTT/TF/JSON sözleşmesi değişmedi; v0.1 yalnız 3 komut + 5 çıkış. Canonical survey/anomaly/route, backend/UI ve Fake->Gazebo parity açık handoff'tur.
- Doğrulama: `uv lock --check`, kilitli Ubuntu CPython 3.10.21 ile 9/9 pytest ve iki CLI smoke; schema/repository/ROS/team/person/hardware validatorları. İlk pytest host Jazzy plugin sızıntısıyla başarısız, `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` ile izole tekrar yeşil.
- Çalıştırılmayanlar: Canlı broker/Mac, backend/UI/WebSocket, Gazebo/Physical veya full survey testi.
- Git teslimi: Zeynep kaynak commitleri `3bc8f41`, `1e5c46b`, `dd4c8b7` korunarak merge commit `1a14dc2` `origin/develop`a fast-forward edildi. PR #2 MERGED; feature/develop Actions `40368381500`/`40368502295` başarılı. Bu kapanış kaydı takip commit'iyle develop'a gönderilir; main release-only.
- Sonraki adım: Zeynep güncel develop'tan backend tek RoverTransport ve ayrı survey Fake acceptance görevlerini açar.

## 2026-10-26 - Mekanik/elektrik ağırlıklı paylaşılabilir proje teknik dosyası

- İnsan sorumlu: Oğuzhan Elmas / proje koordinasyonu
- Çalışan: Oğuzhan Elmas
- Görev: `PROJECT-MASTER-PDF-016`
- Yapılanlar: Root `IKA_Proje_Teknik_Dosyasi.pdf` 23 sayfalık tek paylaşılabilir dosya olarak hazırlandı. Kullanıcı geri bildirimi üzerine software-first anlatım yerine 25.10.2026 kısmi fiziksel envanterin as-is ölçümü, Ahmet/Sümeyye mekanik CAD/imalat/modül teslimi, Nisa elektrik güç-koruma-E-stop-kontaktör-dış şarj/kablo/EMI ve sıralı fiziksel kabul kapıları öne alındı. Beklenen LiDAR/kamera/GNSS/dedektör/ağ parçaları ve key/contactor/fuse/port bileşenleri mevcut/seçilmiş gibi gösterilmedi. Görev akışı, ROS/Gateway/MQTT ve Fake/Gazebo/Physical parity bağlam için korundu. `.gitattributes` ile PDF'ler Git diff/check bakımından binary işaretlendi.
- Kararlar/contract: Yeni ADR veya ROS/MQTT/TF/schema değişikliği yok. Donanım modeli, rating, pinout, kablo/sigorta değeri ve kalibrasyon bilinmeyen olarak bırakıldı. Şüpheli zemin belirtisi `suspected_hazard`dır; no-indication safe/cleared değildir. Fiziksel ROS sürüşü Nisa ve `rover_vehicle` güvenlik kabulünü bekler.
- Doğrulama: PDF 23 A4 sayfa; `pdftoppm` ile tüm sayfalar PNG'ye render edildi, 23 sayfalık contact sheet ve mekanik/elektrik sayfaları görsel incelendi. `pypdf` ile 23 sayfanın metni ve kritik bölüm/rol/tarih/contract terimleri kontrol edildi, replacement glyph 0; `pdfplumber` ile sayfa dışı karakter 0. Schema 13 valid + 4 expected-invalid; repository 30 JSON/22 YAML/11 XML ve 238 local link/221 active Markdown; ROS 1.3.0, team/person/hardware validatorları ve `git diff --check` geçti.
- Çalıştırılmayanlar: ROS/Gazebo build/runtime, CAD/imalat, devre hesabı veya montajı, batarya enerjilendirme/şarj, E-stop, sensör kalibrasyonu, Jetson benchmark ve fiziksel/saha kabulü. PDF dokümantasyondur.
- Git teslimi: `feature/shared-project-master-pdf` implementation commit `7410efb`, `origin/develop`a fast-forward aktarıldı. Feature/develop Actions `40270772727`/`40270821363` başarılı. Bu kapanış kaydı takip commit'iyle aynı iki branch'e gönderilir; `main` release-only bırakılır.
- Handoff: Bu PDF dış okuyucuya ve ekip rollerine genel anlatım sağlar; teknik uygulamada canonical `CURRENT_HARDWARE_STATE.md`, BOM, accepted ADR ve interface docs üstün kaynaktır. Ahmet ve Nisa ancak gerçek-owner task/kanıtla implementation/kabul kaydeder.
- Sonraki adım: Oğuzhan R2 canonical rover spawn/clock; fiziksel ekipler as-is kanıt ve exact parça incelemesini ayrı görevle açar.

## 2026-10-25 - Alan bazlı ve kesişen haftalık deadline PDF'si

- İnsan sorumlu: Oğuzhan Elmas / proje koordinasyonu
- Çalışan: Oğuzhan Elmas
- Görev: `DEADLINES-PDF-015`
- Yapılanlar: Root `deadlines.pdf` için 26 Ekim 2026 - 31 Ocak 2027 haftalık, doldurulabilir ve yazdırılabilir kontrol listesi oluşturuldu. Otonom, AI, Ground, Elektrik ve Mekanik için 14'er haftada 2'şer görev; ayrıca bütün alanların kesiştiği 12 ortak kabul kapısı var. Yazılım/simülasyon 31 Aralık, fiziksel entegrasyon 31 Ocak hedefi ayrı tutuldu. Aralık başındaki büyük sensör beklentisi teslim kanıtı sayılmadı ve Fake/Gazebo yedek akışı eklendi.
- Güvenlik ve contract: Mevcut ROS/MQTT/TF/ADR değişmedi. Dedektör sinyali suspected hazard olarak, sinyal yokluğu ise hiçbir zaman cleared/safe diye yorumlanmaz. Fiziksel otonom hareket elektrik/vehicle safety kabulüne koşulludur; testler inert ve kontrollü olmalıdır.
- Rol kesişimi: Ortak kapılar G01-G12; CAD/sensör/kalibrasyon, electrical acceptance, Gateway/parity, AI renkli 3B, survey/route ve Ground UI handoff'ları aynı haftalara eşlendi. Görev ataması ve plan gerçek uygulama/kişi kabul kanıtı değildir.
- Doğrulama: PDF 11 sayfa, 152 başlangıçta boş interaktif checkbox ve 152 form widget; bütün sayfalar PNG'ye render edildi, kapak/rol örnekleri görsel incelendi. Schema/repository/ROS/team/person/hardware validatorları, beş runtime profili, Compose base+override ve diff check geçti.
- Çalıştırılmayanlar: ROS/Gazebo runtime, fiziksel donanım envanter/kabul/enerjileme ve saha testi; PDF yalnız plan artefaktıdır.
- Git teslimi: `feature/shared-deadlines-checklist` implementation commit `54681e9`, `origin/develop`a fast-forward aktarıldı. Feature/develop Actions `40226548310`/`40226596425` başarılı. Bu kapanış kaydı takip commit'iyle aynı iki branch'e gönderilir; `main` değişmedi.
- Sonraki adım: Her alan planı kendi gerçek-owner göreviyle uygular, kanıt oluşunca PDF kutusunu işaretler; R2 sıradaki Rover Core implementation işidir.

## 2026-10-25 - Partial physical platform, serviceable power and mast architecture

- İnsan sorumlu: Oğuzhan Elmas / proje koordinasyonu
- Çalışan: Oğuzhan Elmas
- Görev: `PHYSICAL-PLATFORM-ARCH-014`
- Yapılanlar: Canonical state no-hardware'dan simulation-primary physical pre-integration'a geçirildi. Tank/drive/battery/Jetson/FlySky/ESP32 items `reported_present_unverified`, major sensors/detector/network absent olarak kaydedildi. External keyed control, main contactor, coordinated main/branch fusing, independent E-stop, external charge port/no-drive interlock; rigid LiDAR-camera mast, two GNSS antenna masts, separate communication mast/feed-through ve as-is/parametric CAD handoff tanımlandı.
- Rol kesişimi: Oğuzhan evidence/ROS/adapters/calibration/digital twin; Nisa electrical design/acceptance; Ahmet + Sümeyye Sultan Çetinkaya CAD/fabrication/as-built; İlker+Baran camera/colorization requirements; Zeynep provider-independent 2D/3D presentation. Bu görev hiçbir role teknik implementation atfetmez.
- Contract etkisi: ROS `1.3.0`; existing `/perception/lidar/colorized_points` minimum front-camera core output oldu. Extra camera/GNSS physical provision frames/topics yaratmaz. MQTT registry `1.1.0` ve payload `1.0.0` değişmedi.
- Takvim sınırı: Repository'ye deadline/hafta planı eklenmedi; yalnız teknik sıra, bağımlılık, kabul ve handoff tutulur.
- Doğrulama: 13 valid + 4 negative schema; 30 JSON/22 YAML/11 XML ve 236 local links/221 active Markdown; ROS/team/person/hardware validators; five runtime profiles; base/override Compose with explicit integration env; shell syntax; 12 Python source syntax; diff check. Final rerun and Git delivery recorded at closure.
- Çalıştırılmayanlar: ROS/Gazebo runtime/build, UI/broker, Jetson benchmark, CAD, schematic/calculation, energization, charge, E-stop, calibration, bench/field tests.
- Sonuç: Implementation/integration commit `97128b4` feature branch and `origin/develop`; both GitHub Actions checks passed (`40225394677`, `40225440410`). `main` unchanged.
- Sonraki adım: Final validators, feature commit/push/CI, integration to `origin/develop`; then Oğuzhan R2 and separately owned H1 evidence tasks.

## 2026-10-16 - Mine-aware bounded survey and core 3D mapping architecture

- İnsan sorumlu: Oğuzhan Elmas / proje koordinasyonu
- Çalışan: Oğuzhan Elmas
- Görev: `MINE-SURVEY-ARCH-013`
- Yapılanlar: Mine-aware bounded survey ve 3B mapping current SDP core olarak accepted ADR'ye bağlandı. Canonical ROS/MQTT contracts, custom messages/action, schemas/examples, TF/simulation placeholder, hardware gates, autonomy/AI/GCS/electrical/mechanical görev sınırları, test/research/safety belgeleri ve Oğuzhan MVP sırası birlikte güncellendi. Fake/Gazebo/future Physical parity korundu.
- Emniyet/iddia sınırı: `suspected_hazard` confirmed mine değildir; `scanned_no_indication` ve rover traversal safe/cleared/mine-free kanıtı değildir. Öğrenci testleri simulation/replay/inert hedeflerle sınırlıdır. Alternatif yol varsa per-event onay beklenmeden kalan reachable coverage sürer; yol yoksa geçiş zorlanmaz, unreachable/partial raporlanır.
- Donanım sınırı: Physical detector/rover yoktur; model, head count, protocol, swath/height, calibration, EMI/electrical ve CAD değerleri TBD'dir. Tek logical head yalnız başlangıç contract/simulation placeholder'ıdır.
- Contract etkisi: ROS `1.2.0`; MQTT registry `1.1.0`; payload schema `1.0.0`. Yeni `SurveyArea`, detector/anomaly/survey/hazard messages ve dört Gateway topic/schema familyası eklendi; mevcut command safety chain değişmedi.
- Doğrulama: 13 valid + 4 expected-invalid schema; 27 JSON/19 YAML/11 XML; 215 local link/213 active Markdown; ROS/team/person/hardware validators; five runtime profiles; Compose base/override; shell syntax; 15 Python source syntax; diff check. Humble target container'da `rover_interfaces` + `rover_description` build ve 15/15 description tests passed.
- Çalıştırılmayanlar: Canonical survey runtime, detector plugin/adapter, 3B SLAM, coverage/keep-out/replan, broker/backend/UI, Jetson, CAD, electrical/EMI, physical detector/rover and real-field tests.
- Sonuç: Architecture/contracts implementation commit `69d418a`; `feature/shared-team-electrical-realignment` ve `origin/develop` üzerinde shared. `main` release-only bırakıldı.
- Sonraki adım: Ayrı görevlerde Oğuzhan R2/R3, Zeynep Fake survey provider ve İlker/Baran anomaly evidence baseline; physical-role work hardware gate'i bekler.

## 2026-10-16 - Active roles corrected and Electrical/Electronics owner assigned

- İnsan sorumlu: Oğuzhan Elmas / proje koordinasyonu
- Çalışan: Oğuzhan Elmas
- Görev: `TEAM-ROLE-ELECTRICAL-012`
- Yapılanlar: Muhammed Ali aktif registry/profile/runtime/env/onboarding/validator zincirinden çıkarıldı. Baran tekrar İlker ile AI/Perception'a bağlandı; Zeynep Ground Station'ın tek sahibi yapıldı. Nisa Koyak için canonical person profile, boş başlangıç AI günlüğü, Electrical/Electronics onboarding'i ve `workspaces/electrical_electronics/` teknik kayıt yapısı kuruldu. Hardware, safety, CAD handoff, roadmap, role docs ve unassigned handoff Nisa'nın sahipliğine bağlandı.
- Tarihçe ve atıf: 2026-10-14 kayıtları silinmedi; superseded/history olarak tutulur. Bu repository işini Muhammed Ali, Baran, Zeynep veya Nisa yapmış gibi gösterilmez; insan sahibi Oğuzhan, uygulayan Oğuzhan Elmas'tır. Nisa'nın kişisel günlüğü `_NO_ACTIVITY_RECORDED` ile başlar.
- Donanım sınırı: Proje hâlâ `SIMULATION_ONLY`; Nisa'nın atanması exact component, voltage/current, battery/BMS, fuse/wire, connector, motor driver veya E-stop seçildiği/doğrulandığı anlamına gelmez.
- Contract etkisi: Frozen platform, ROS 1.1.1, MQTT 1.0.0, topic/frame/schema ve Fake/Gazebo/Physical parity değişmedi. Baran'ın mevcut runtime tuple'ı AI rolüne döndü; Muhammed Ali tuple'ı kaldırıldı; Nisa için gereksiz ROS profile uydurulmadı.
- Doğrulama: 9 valid + 2 negative schema, 19 JSON/19 YAML/11 XML, 204 active Markdown/191 links; ROS 1.1.1; 13 role document workflow; 9 personal histories; 20 no-hardware entry docs; five runtime profiles; base/override Compose; shell syntax; Python compile; diff check and Nisa/Baran/Zeynep history lookups passed.
- Sonuç: Documentation/governance/person-workspace implementation commit `7441501` ile locally complete; `LOCAL_ONLY_NOT_SHARED`. Teknik AI/GCS/electrical veya fiziksel test yapılmadı.
- Sonraki adım: Zeynep Fake Rover/backend, İlker+Baran dataset/detection ve Nisa simulation-only electrical requirements görevlerini gerçek sahip/kabul kriterleriyle ayrı feature branch'lerde açar.

## 2026-10-14 - Team role reassignment wired through person memory and runtime contracts

- İnsan sorumlu: Oğuzhan Elmas / proje koordinasyonu
- Çalışan: Oğuzhan Elmas
- Görev: `TEAM-ROLE-REALIGN-011`
- Yapılanlar: Aktif ekip dağılımı AI/Perception için Mustafa İlker Çınar + Muhammed Ali Taştan, Ground Station için Zeynep Çakır + Baran Azabağaoğlu olarak güncellendi. Muhammed Ali için canonical registry/profile/worklog/runtime/env zinciri oluşturuldu; Baran'ın profil/onboarding/workspace bağı Ground Station'a taşındı. Root AI kuralları, takım belgeleri, iki rol onboarding'i, iki workspace'in sahiplik/contract/status kayıtları, PROJECT_STATUS, ADR, CI/runtime/person validatorları birlikte hizalandı.
- Tarihçe ve atıf: Baran'ın eski AI/Perception faaliyetleri değiştirilmedi; rol değişikliği 2026-10-14 itibarıyla ileriye dönük uygulanır. Bu repository işi Muhammed Ali veya Baran'ın yaptığı iş olarak yazılmadı; insan sahibi Oğuzhan'dır. Muhammed Ali'nin kişisel günlüğü `_NO_ACTIVITY_RECORDED` ile başlar.
- Contract etkisi: Frozen platform ve ROS 1.1.1/MQTT 1.0.0 sözleşmeleri değişmedi. Yeni Muhammed Ali runtime tuple'ı mevcut izolasyon kuralına eklendi; Ground Station tek shared contract/provider mimarisini korur.
- Doğrulama: Repository, ROS, takım workflow, kişi hafızası, hardware-state, altı runtime profili, Compose, shell/Python ve diff kontrolleri bu kaydın kapanışında çalıştırılır.
- Sonuç: DONE for local documentation/governance/runtime identity; implementation commit `2c21d2d`. Private GitHub push açık dışa-gönderim izni olmadığı için güvenlik katmanı tarafından reddedildi; `LOCAL_ONLY_NOT_SHARED`, `develop` ve `main` değişmedi. Uygulama veya fiziksel donanım işi değildir.
- Sonraki adım: İlker+Muhammed AI baseline; Zeynep+Baran Fake Rover/backend görevini gerçek görev sahibi ve kabul kriterleriyle açar.
- Handoff: Yeni kişiler GitHub erişimi ve makine kurulumunu tamamlamadan ortak geliştirmeye başlayamaz; Muhammed Ali'nin GitHub kullanıcı adı/erişimi TBD.

## 2026-10-09 - Simulation-only hardware state made authoritative

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas (başlattı, mesaj limitinde yarıda kaldı) + Oğuzhan Elmas, Opus 5.5 (inceleme, kalan düzeltmeler, kayıtlar, teslim)
- Görev: `HARDWARE-STATE-010`
- Yapılanlar: İlker'in AI'ının "Oğuzhan bütün donanımları çıkardı" yanlış özeti üzerine `docs/03_hardware/CURRENT_HARDWARE_STATE.md` tek yetkili kaynak yapıldı: bugün donanım yok, mod `SIMULATION_ONLY`, kategoriler envanter değildir, state yalnız Oğuzhan'ın açık bildirimiyle değişir. BOM ve `hardware_interfaces.yaml` makine-okunur `requirement_only`/`not_present` durumuna geçti; ADR, giriş belgeleri, roadmap, inventory, rol onboarding/status/handoff kayıtları hizalandı; `validate_hardware_state.py` CI'a eklendi. Oğuzhan Elmas son taramada `docs/01_team/team.md` ve `workspaces/mechanical/ACTIVE_TASK.md` ifadelerini "gelecekte" olarak düzeltti, Oğuzhan'ın kişisel AI günlüğüne kayıt ekledi.
- Doğrulama: Schema, repository, ROS contract, team workflow, person history ve hardware state kontrolleri, beş runtime profili ve compose yerelde geçti.
- Çalıştırılmayanlar: ROS/Gazebo runtime ve fiziksel test (kapsam dışı).
- Sonuç: DONE. Aynı teslimde `AI-PERSON-HISTORY-009` commit'leri (`137e72f`, `0983a2d`, `5a4bd99`) de GitHub'a gönderildi.
- Sonraki adım: Rover Core `feature/simulation-minimal-twin`.
- Handoff: None.

## 2026-10-09 - Person-specific AI activity memory and enforcement

- İnsan sorumlu: Oğuzhan Elmas / proje koordinasyonu
- Çalışan: Oğuzhan Elmas
- Görev: `AI-PERSON-HISTORY-009`
- Implementation commit: `137e72f`
- Yapılanlar: `people/registry.yaml` alias/kimlik kaynağı, yedi kişi ve `_unassigned` için ayrı `PROFILE.md` + newest-first `AI_WORKLOG.md`, zorunlu ayrıntılı entry şablonu ve alias ile son kaydı gösteren CLI oluşturuldu. AGENTS/Oğuzhan Elmas/genel AI rehberleri, tüm rol onboarding'leri, teknik workspace contract'ları, Git akışı, PR şablonu ve takım protokolü kişi kaydını zorunlu tutacak şekilde bağlandı. CI, yapısal bütünlüğü ve her PR'da en az bir gerçek kişi günlüğü değişikliğini kontrol eder.
- Atıf kuralı: AI işi insan yapmış gibi yazılmaz; `İşi yapan` ve `İnsan sahibi` ayrıdır. İlker/Baran ve Ahmet/Sümeyye günlükleri ortak workspace'e rağmen ayrıdır; yalnız gerçek ortak sahiplikte birden fazla günlük güncellenir. Sahip bilinmiyorsa `_unassigned` kullanılır.
- Doğrulama: 9 valid + 2 expected-invalid schema; 19 JSON, 18 YAML, 11 XML, 193 active Markdown/163 links; ROS 1.1.1; 11 role Git/workflow; 8 person-history; 5 runtime profile; base + X11 Compose; shell syntax; temp-cache Python compile; diff check geçti. `show_person_history.py ilker` ve `zeynep` doğru dosyaları buldu.
- Çalıştırılmayanlar: ROS/Gazebo runtime veya fiziksel donanım testi çalıştırılmadı; görev yalnız repository governance/dokümantasyon/CI kapsamındadır.
- Sonuç: Yerel implementation DONE; `LOCAL_ONLY_NOT_SHARED`. Private GitHub feature push'u açık kullanıcı onayı bulunmadığı gerekçesiyle güvenlik katmanı tarafından reddedildi. Mevcut eski teknik kayıtlar kanıtsız biçimde kişilere geriye dönük atanmadı.
- Sonraki adım: Oğuzhan exact private-repo push'una açık onay verir; feature CI sonrası `origin/develop`a entegre edilir. Ardından ilk gerçek kişi görevlerinde şablonlu kayıt üretilir.
- Handoff: Bütün ekip ve kullandıkları AI araçları; canonical başlangıç noktası `people/README.md` + `people/registry.yaml`.

## 2026-10-09 - Team machine setup guide and read-only preflight

- İnsan sorumlu: Oğuzhan Elmas
- Çalışan: Oğuzhan Elmas; kullanıcı talebi
- Görev: `GIT-TEAM-SETUP-008`
- Yapılanlar: `docs/04_software/TEAM_MACHINE_SETUP.md` (ilk kurulum, mevcut klonun güncellenmesi, oturum başı, PR ile `develop`a teslim, yasaklar, AI kontrol listesi, sık sorunlar) ve salt okunur `scripts/check_dev_setup.sh` (origin, Git kimliği, GitHub erişimi, `develop` takip/güncelliği, branch/worktree, `.env`, `gh`) eklendi. `AGENTS.md`, `AI_CONTEXT.md`, README'ler ve `GIT_WORKFLOW.md` oturum başında preflight'ı zorunlu kıldı. `GIT_WORKFLOW.md` terfi metni fast-forward modeline hizalandı; varsayılan teslim yolu PR, merged branch silme adımı eklendi. `validate_team_workflow.py` preflight'ın salt okunur kalmasını ve dökümanların bağlantılarını denetliyor.
- Doğrulama: Preflight bu makinede 0 FAIL/0 WARN; kimliksiz, erişimsiz ve `main` üzerinde kirli geçici klonda 3 FAIL (exit 1). shellcheck temiz. Guard negatif testi (preflight'a `git push` eklenmesi) yakalandı. Schema, repository, ROS contract ve team-workflow kontrolleri geçti.
- Engellenen: Oğuzhan Elmas'ın merged remote feature branch'leri silmesi ve `delete_branch_on_merge` ayarını açması izin sisteminde engellendi; ikisi Oğuzhan'a bırakıldı.
- Sonuç: DONE.
- Sonraki adım: Ekip üyeleri kurulum rehberinin Bölüm 1'ini uygular; Rover Core `feature/simulation-minimal-twin` görevini açar.
- Handoff: None.

## 2026-10-09 - GitHub protection verified and first develop -> main promotion

- İnsan sorumlu: Oğuzhan Elmas (repository admin; ayarları web arayüzünden uyguladı)
- Çalışan: Oğuzhan Elmas; kullanıcı talebi
- Görev: `GIT-PROTECTION-007`
- Yapılanlar: `feature/shared-git-release-workflow` push edildi, CI yeşil geldikten sonra `develop` `60b15c7`ye fast-forward edildi ve aynı commit `main`e fast-forward ile terfi etti. Oğuzhan Elmas'ın `gh api` ile koruma/repo ayarı değiştirmesi izin sisteminde engellendi; ayarları Oğuzhan uyguladı, Oğuzhan Elmas API'den geri okuyup `GIT_WORKFLOW.md` içine doğrulanmış durumu yazdı. Protection handoff'u kapatıldı.
- Doğrulanan GitHub durumu: `main` PR (0 approval) + strict `validate` + conversation resolution + no force-push/delete; `develop` non-strict `validate` + no force-push/delete; admin enforcement off; default branch `develop`. Collaborators: `milkercinar` (write), `zeynepcakiir` (write); `gfbaran` daveti beklemede.
- Doğrulama: Schema, repository, ROS contract, team-workflow, profile ve Compose kontrolleri yerelde geçti; `60b15c7` için GitHub Actions `validate` success. CI kapısının bir PR üzerinde gösterimi henüz yapılmadı.
- Sonuç: DONE.
- Açık risk/TBD: Kişisel hesap repo'su olduğu için `main` push'u isim bazında kısıtlanamıyor; Ahmet/Sümeyye/advisor GitHub erişimi TBD; "Automatically delete head branches" kapalı.
- Sonraki adım: Rover Core `feature/simulation-minimal-twin` görevini güncel `develop`tan açar.
- Handoff: GitHub Branch Protection CLOSED.

## 2026-10-09 - Shared develop baseline and release-only main workflow

- İnsan sorumlu: Oğuzhan Elmas / proje koordinasyonu
- Çalışan: Oğuzhan Elmas; kullanıcı talebi
- Görev: `GIT-RELEASE-WORKFLOW-006`
- Implementation commit: `fed37be`
- Yapılanlar: `origin/develop` bütün insan/AI sohbetleri için shared integration baseline yapıldı; safe clean-session sync helper, feature -> develop -> remote delivery, local-only failure state and release-only `main` criteria documented. Root AI rules, every named role onboarding and every workspace contract guide synchronized. PR template and CI workflow guard added. Devcontainers advertise optional GPU; X11 first-use procedure clarified. Existing 1.0 × 0.70 m L1 footprint moved to one explicitly simulation-only registry and Collision Monitor drift is CI-checked.
- Doğrulama: 9 valid + 2 negative examples; 19 JSON, 17 YAML, 11 XML; 174 active Markdown/135 links; ROS 1.1.1 guard; 11 role-doc workflow guard; five profiles; base/X11 Compose; shell/Python/diff checks; sync helper dirty-worktree negative case all passed. No new Gazebo rover or hardware behavior was claimed/tested.
- Dış durum: `gh auth status` reported no authenticated GitHub host, so branch protection was not changed or claimed enabled. Separate handoff opened.
- Sonuç: Repository workflow/config/documentation implementation DONE; publish to `origin/develop` is the closing Git step. `main` intentionally remains unchanged.
- Sonraki adım: Oğuzhan authenticates as repository admin and applies/verifies protection; development teams begin future tasks from `origin/develop`.

## 2026-10-09 - Global namespace and stale-sensor boundary hardened

- İnsan sorumlu: Oğuzhan Elmas / shared interface coordination
- Çalışan: Oğuzhan Elmas
- Görev: `NAV2-SAFETY-HARDENING-005`
- Yapılanlar: ROS contract 1.1.1 global absolute topic/no-namespace policy, fail-fast namespace guard, namespace-aware authority check and Humble stale-LiDAR fail-open boundary accepted. Humble's too-small default participant range was replaced by shared, CI-guarded `MaxAutoParticipantIndex=32`. Physical motion gate now explicitly depends on downstream `rover_vehicle` freshness interlocks.
- Doğrulama: Target Humble build and global graph passed with the common CycloneDDS config; forbidden namespace rejected. Official source and installed binary both showed stale source ignore/nonzero pass-through. Full rover motion/safety acceptance is not claimed.
- Sonuç: Shared contract hardening DONE; digital-twin/vehicle-gate handoff OPEN.
- Sonraki adım: Implement prerequisites and execute full control acceptance.

## 2026-10-09 - ROS contract 1.1 command authority remediation

- İnsan sorumlu: Oğuzhan Elmas / shared interface coordination
- Çalışan: Oğuzhan Elmas
- Görev: `NAV2-SAFETY-CHAIN-004`
- Yapılanlar: Humble behavior/recovery bypass risk was removed through the canonical project launch; ROS and MQTT versions were separated; CI now rejects command-authority drift; smoke and control acceptance were split; Rover Core X11 devcontainer path was enabled without hardcoding GPU/devices.
- Doğrulama: Target Humble build and live publisher graph passed; only `collision_monitor` published final `/cmd_vel`. Full map/TF/scan navigation/recovery/teleop scenario remains OPEN and is not claimed.
- Sonuç: Shared contract/config remediation DONE; scenario handoff OPEN.
- Sonraki adım: Canonical digital-twin prerequisites, then `CONTROL_CHAIN_ACCEPTANCE.md`.

## 2026-10-07 - No-hardware baseline, mechanical digital-twin flow and audit fixes

- İnsan sorumlu: Proje koordinasyonu; kullanıcı talebi
- Çalışan: ekip
- Görev: `MECH-DIGITAL-TWIN-003`
- Başlangıç durumu: Belgeler fiziksel donanım varmış gibi envanter gösteriyor, Sümeyye'yi bağımsız mekanik sorumlu sayıyor ve bazı TF/control/SLAM/Gateway kararlarını açık bırakıyordu. Sim image hiç build edilmemişti; host `ROS_DISTRO=jazzy` değerinin Compose'a sızabildiği hedef testte görüldü.
- Yapılanlar: Fiziksel donanımın olmadığı canonical baseline yazıldı; Ahmet Bağcı Mechanical Lead, Sümeyye onun ekibinde kaydedildi; exact hardware requirements/BOM -> revisioned CAD -> URDF/Gazebo behavior -> fabrication/as-built correlation akışı kuruldu. Mechanical workspace/configs, staged digital-twin fidelity, electrical-owner gate, field-test block, role handoffları ve experiment revision fields eklendi. TF ownership, 2D SLAM Toolbox ve Nav2/teleop safety chain donduruldu; Gateway v1 Python/local-pose boundary, non-root devcontainers, CI/repository validator ve git ignore eksikleri giderildi. Compose host ROS leak'i `ROS_DISTRO=humble` hard pin ile düzeltildi.
- Etkilenen alanlar: Root context/status/decisions; team/hardware/simulation/autonomy/interfaces/testing/safety docs; `compatibility/`; Docker/devcontainers/CI; ROS package manifests/Gateway scaffold; all relevant workspace memory records.
- Doğrulama: 9 valid + 2 expected-invalid schema cases; 19 JSON, 15 YAML, 11 XML, 170 active Markdown files/126 links; five profiles; ROS/sim/AI Compose; `git diff --check` passed. `ika-dev-sim` built; Humble, Python 3.10.12, Fortress 6.18.0 and required packages were verified; all ten package skeletons built inside target Humble; headless empty world passed.
- Sonuç: DONE. No human CAD/fabrication/hardware work is claimed.
- Açık risk/TBD: Canonical rover launch/model, TF/sensors and Gateway end-to-end implementation; exact BOM; electrical owner; CAD/as-built; JetPack; DB/map/video/security decisions.
- Sonraki adım: Oğuzhan opens H0 hardware-requirements/candidate task and minimum kinematic rover launch task; Ahmet's CAD work starts only after accepted exact BOM handoff.
- Handoff: Shared container handoff remains OPEN only for canonical spawn/clock/TF/sensor acceptance; BOM-to-Mechanical handoff is BLOCKED_WAITING_INPUT.

## 2026-10-02 - Host standardı, uygulanabilir contract'lar ve rol hafızası kesinleştirildi

- İnsan sorumlu: Proje koordinasyonu; kullanıcı talebi
- Çalışan: ekip
- Görev: `HOST-ROLE-CONTRACT-002`
- Başlangıç durumu: Architecture Freeze v0.1 vardı; ancak ekran görüntüsündeki Linux host sürümü, bazı ROS mesaj türleri, MQTT QoS/retain kuralları, runtime kimlikleri, yürütülebilir şemalar ve rol bazlı kullanım/hafıza adımları tam deterministik değildi.
- Yapılanlar: Ubuntu 24.04.4 LTS amd64 ortak Linux host olarak kaydedildi; Humble/Fortress çalışma ortamı Jammy container olarak ayrıldı. Exact ROS/TF/MQTT/runtime registries, JSON Schemas ve doğrulama örnekleri tamamlandı. Zeynep için ayrı Gateway-contract Fake Rover mimarisi; tüm roller için onboarding ve `CONTRACT_USAGE.md`; her görev sonunda zorunlu `ACTIVE_TASK`/`STATUS`/`WORKLOG`/`HANDOFF` güncelleme döngüsü eklendi.
- Etkilenen dosyalar: Root agent/status belgeleri; `compatibility/`; `interfaces/`; `docker/`; `.devcontainer/`; `docs/01_team/`, `docs/04_software/`, `docs/07_ground_station/`, `docs/10_interfaces_protocols/`; bütün rol workspace kayıtları.
- Kararlar: Host OS Ubuntu 24.04.4 LTS; target runtime ROS 2 Humble + Ubuntu 22.04 Jammy + Gazebo Fortress + CycloneDDS. `/cmd_vel`, `/navigation/status`, `/vehicle/status` türleri ve MQTT QoS/retain/stale davranışları canonical registry'de sabittir. Fake/Gazebo/Physical outward contract aynı kalır.
- Doğrulama: Dokuz geçerli JSON örneği ve iki beklenen-hata vakası geçti; beş kayıtlı kişi/entegrasyon environment tuple'ı geçti, genel boş şablon ve profilsiz Compose beklendiği gibi reddedildi; 18 JSON, 12 YAML, 11 XML/package manifesti, 161 aktif Markdown dosyasında 117 yerel bağlantı doğrulandı; base ve X11 Compose yapılandırmaları çözüldü; on ROS paket iskeleti host ROS Jazzy ile derlendi. Host Jazzy sonucu Humble target kabul testi değildir. Target Humble image, Gazebo GUI, broker, Ground Station uygulaması ve fiziksel donanım çalıştırılmadı.
- Sonuç: DONE
- Sonraki adım: Oğuzhan Jammy/Humble/Fortress target-container smoke testini; Zeynep native backend + ayrı Fake Rover uygulamasını açacak.
- Handoff: `workspaces/_shared/HANDOFF.md` içindeki target-container smoke test handoff'u OPEN. Donanım modelleri, JetPack, SLAM, DB/map/video ve deployment security seçimleri TBD.

## 2026-10-02 - Architecture Freeze v0.1 and canonical project contracts

- İnsan sorumlu: Proje koordinasyonu; kullanıcı talebi
- Çalışan: ekip
- Görev: `ARCH-FREEZE-001`
- Başlangıç durumu: Rich documentation existed, but platform versions and interface names were draft; old modules remained active in vision.
- Yapılanlar: Scope/future separation, Humble/Jammy/Fortress/CycloneDDS freeze, Gateway/Tailscale/macOS boundary, canonical ROS/TF/MQTT/schema docs, Docker/devcontainer and compatibility files, ten ROS package skeletons, dataset/experiment/research/fusion standards and role onboarding.
- Etkilenen dosyalar: Root AI docs; `docs/`; `compatibility/`; `docker/`; `.devcontainer/`; `config/calibration/`; `interfaces/examples/`; `ros2_ws/`.
- Kararlar: DECISIONS.md içindeki 2026-10-02 accepted records.
- Doğrulama: 6 JSON, all YAML, 21 XML/package manifests and 150 active Markdown links parsed; Docker Compose profiles resolved; 57 modified originals preserved in the non-canonical text archive. Ten skeleton packages completed a temporary colcon scaffold build, but the host sourced ROS Jazzy; this does not validate the frozen Humble container. No image, Gazebo or hardware test was run.
- Sonuç: DONE
- Sonraki adım: Team review; then role-specific feature branches and first Fake Rover contract test.
- Handoff: Exact hardware/JetPack/SLAM/video/database/map decisions remain TBD.


## 2026-09-28 - Private GitHub repository kuruldu

- İnsan sorumlu: Oğuzhan
- Çalışan: Oğuzhan Elmas
- Görev: `OPS-GITHUB-001`
- Başlangıç durumu: `/Users/oguzhanelmas/İKA` henüz Git repository değildi; GitHub'da `oguzhanelmas0/IKA` yoktu.
- Yapılanlar: `oguzhanelmas0/IKA` private repository oluşturuldu; yerel proje `main` branch'iyle başlatıldı; `origin` bağlandı; repository-local commit kimliği GitHub noreply adresine ayarlandı; ilk commit gönderildi.
- Etkilenen dosyalar: Git metadata ve `workspaces/_shared/` kayıtları.
- Kararlar: Repository private, default branch `main`, commit kimliği `Oğuzhan Elmas <192603702+oguzhanelmas0@users.noreply.github.com>` olacak.
- Doğrulama: GitHub API repository görünürlüğünü `PRIVATE`, default branch'i `main`, commit mesajını `proje hiyerarşisi kuruldu` ve commit yazarını `oguzhanelmas0` olarak döndürdü.
- Sonuç: DONE
- Sonraki adım: Gelecekteki commit'leri `main` branch'ine push etmek veya PR ile `main` branch'ine birleştirmek.
- Handoff: None

## 2026-09-28 - Workspaces bölüm bazlı yapıya dönüştürüldü

- İnsan sorumlu: Proje koordinasyonu; kullanıcı talebi
- Çalışan: ekip
- Görev: `DOC-WORKSTREAMS-001`
- Başlangıç durumu: Teknik çalışma alanları kişi adlarıyla ayrılmıştı.
- Yapılanlar: `oguzhan` alanı `rover_core`, `zeynep` alanı `ground_station` olarak yeniden adlandırıldı; İlker ve Baran ortak `ai_perception` bölümünde birleştirildi; Sümeyye ve Tuna Çakar çalışma klasörleri kaldırıldı. Kök AI talimatları ve bütün ilgili belgeler güncellendi.
- Etkilenen dosyalar: `workspaces/`, kök AI rehberleri ve çalışma alanı referansı taşıyan belgeler.
- Kararlar: Hedef yapı `rover_core`, `ai_perception`, `ground_station`, `_shared`, `_unassigned` olacak.
- Doğrulama: Gerçek `~/İKA/workspaces` altında yalnızca beş beklenen alan var; her birinde zorunlu beş dosya tam, eski klasörler yok ve Markdown bağlantıları geçti.
- Sonuç: DONE
- Sonraki adım: Teknik görevleri `rover_core`, `ai_perception` veya `ground_station` alanında açmak.
- Handoff: None

## 2026-09-28 - Gerçek İKA klasörüne aktarım başlatıldı

- İnsan sorumlu: Proje koordinasyonu; kullanıcı düzeltmesi
- Çalışan: ekip
- Görev: `DOC-RELOCATE-001`
- Başlangıç durumu: Dosyalar Finder'daki `~/İKA` yerine ekibin gizli AI sohbet uygulaması proje aynasında oluşturulmuştu.
- Yapılanlar: Gerçek `/Users/oguzhanelmas/İKA` klasörü doğrulandı; mevcut `.DS_Store` korunarak 140 proje dosyası aktarıldı; gerçek proje için `AGENTS.md` oluşturuldu.
- Etkilenen dosyalar: Kök AI rehberleri, `AGENTS.project.md`, `workspaces/_shared/`.
- Kararlar: AI sohbet uygulaması aynasına özel `AGENTS.md` ve `sources/` ifadeleri gerçek projeye taşınmayacak.
- Doğrulama: Kaynak-hedef SHA-256 karşılaştırmasında 140/140 dosya eşleşti; eksik, fazla veya değişmiş dosya yok. Hedef Markdown bağlantıları ve JSON parse kontrolü geçti.
- Sonuç: DONE
- Sonraki adım: Bundan sonraki çalışmaların gerçek `~/İKA` klasöründe yürütülmesi.
- Handoff: None

## 2026-09-28 - Gazebo, sanal geliştirme ve çakışmasız çalışma sistemi eklendi

- İnsan sorumlu: Proje koordinasyonu; kullanıcı talebi
- Çalışan: ekip
- Görev: `DOC-COLLAB-GAZEBO-001`
- Başlangıç durumu: Gazebo yalnızca genel strateji düzeyinde anlatılmıştı; kişi bazlı ilerleme ve dosya çakışma protokolü yoktu.
- Yapılanlar: Ayrıntılı Gazebo kurulum/kullanım rehberi, kişisel simülasyon profilleri, donanım öncesi sanal geliştirme aşamaları, kişi çalışma alanları ve zorunlu AI durum/günlük döngüsü oluşturuldu.
- Etkilenen dosyalar: Kök AI rehberleri, `docs/01_team/`, `docs/04_software/`, `docs/08_simulation_gazebo/`, `docs/11_testing/`, `docs/templates/`, `workspaces/`.
- Kararlar: Kişisel ROS domain/Gazebo partition/rover kimlikleri ayrıldı; ortak entegrasyon profili tek koordinatöre bağlandı.
- Doğrulama: 136 Markdown dosyasındaki yerel bağlantılar geçti; sekiz çalışma alanında zorunlu beşer kayıt dosyası bulundu; üç JSON örneği parse edildi. ROS2/Gazebo sürümü TBD olduğu için simülasyon çalıştırılmadı.
- Sonuç: DONE
- Sonraki adım: Ubuntu/ROS2/Gazebo sürüm matrisini ekip kararıyla kesinleştirip kurulum komutlarını gerçek paket adlarıyla tamamlamak.
- Handoff: ROS2/Gazebo sürüm matrisi ekip tarafından kararlaştırılmalı.

## 2026-09-28 - Ortak entegrasyon alanı oluşturuldu

- İnsan sorumlu: Proje koordinasyonu; kişi TBD
- Çalışan: ekip; proje dokümantasyon görevi
- Görev: Planlı ortak testler için kayıt alanı kurmak
- Yapılanlar: Ortak `README`, `STATUS`, `ACTIVE_TASK`, `WORKLOG` ve `HANDOFF` yapısı oluşturuldu.
- Etkilenen dosyalar: `workspaces/_shared/`
- Kararlar: Ortak testte tek koordinatör ve `integration` Gazebo profili zorunlu.
- Doğrulama: Dosya yapısı kontrol edildi; entegrasyon testi çalıştırılmadı.
- Sonuç: DONE
- Sonraki adım: İlk uçtan uca senaryoda koordinatör ve katılımcıları kaydetmek.
- Handoff: None

# AGENTS.md — TURAN BARS AI Çalışma Sözleşmesi

Bu talimatlar AI araçları ve benzeri agent'lar içindir.

## Zorunlu Başlangıç

1. Önce `bash scripts/check_dev_setup.sh` çalıştır (salt okunur kurulum/senkron kontrolü); `FAIL` varsa işe başlama ve kullanıcıya `docs/04_software/TEAM_MACHINE_SETUP.md` içindeki ilgili adımı göster. Sonra `git status` ve tüm aktif görevleri koru. Yeni/temiz bir oturumsa `bash scripts/sync_develop.sh` ile `origin/develop`ı yükle; dirty veya devam eden feature branch'inde körlemesine branch değiştirme.
2. `AI_CONTEXT.md`, `docs/04_software/GIT_WORKFLOW.md` ve `docs/04_software/TEAM_MACHINE_SETUP.md` dosyalarını oku.
3. `docs/00_overview/TURAN_PRODUCT_ARCHITECTURE.md`, `docs/02_system_architecture/SYSTEM_ARCHITECTURE.md`, `docs/10_interfaces_protocols/ROVER_COMMUNICATION_INTERFACE_V1.md`, `docs/10_interfaces_protocols/TF_FRAME_CONVENTION.md` ve görev alanı belgesini oku. Sensör/modül/Ground işi için ilgili TURAN gereksinim belgesini de oku.
4. Kullanıcının/görev sahibinin kimliğini `people/registry.yaml` ile belirle; belli değilse kişi uydurma, `people/_unassigned/` ve `workspaces/_unassigned/` kullan.
5. Gerçek insan sahibinin `people/<person_id>/PROFILE.md` ve `AI_WORKLOG.md` dosyasını oku. Kişinin `MVP_PLAN.md` dosyası varsa (`python3 scripts/show_person_history.py <kişi>` ile gösterilir) güncel MVP'yi başlangıç sırası olarak kullan; görev sahibi kendi alanındaki sırayı, planı ve uygulamayı Oğuzhan onayı beklemeden güncelleyebilir. Oturum sonunda MVP durumunu ve **Son oturum** satırını güncelle. “En son ne yaptı?” sorusunda önce newest-first kişisel günlüğü, sonra aynı task ID'li teknik workspace/Git kanıtını kullan.
6. `PROJECT_STATUS.md` ve tüm `workspaces/*/ACTIVE_TASK.md` dosyalarını kontrol et.
7. İlgili workspace `ACTIVE_TASK.md` kaydını aç; bitince `STATUS.md`, `WORKLOG.md`, gerekiyorsa `HANDOFF.md` güncelle.
8. Rolün `workspaces/<alan>/CONTRACT_USAGE.md` dosyasındaki producer/consumer, adapter ve doğrulama kurallarını uygula.
9. Hardware/CAD/Gazebo işi ise accepted BOM ve CAD handoff revision'ını kontrol et; candidate veya placeholder'ı gerçek donanım gibi yazma.
10. Her görevde `docs/03_hardware/CURRENT_HARDWARE_STATE.md` dosyasını current physical truth olarak kabul et. `reported_present_unverified`, yalnız Oğuzhan'ın fiziksel varlık beyanıdır; exact kimlik, elektrik onayı veya çalışma kabulü değildir. Canonical state/BOM kanıtı olmadan başka hiçbir parçayı seçilmiş/sipariş edilmiş/yolda/gelmiş/doğrulanmış sayma.

## Frozen Kurallar

- Platform: ROS 2 Humble + Ubuntu 22.04 Jammy container + Gazebo Fortress + CycloneDDS.
- Linux host: Ubuntu 24.04.4 LTS amd64. Host Humble runtime değildir; proje build/test işlemleri Jammy container içinde yapılır.
- Build/dil: colcon, Python 3.10, C++17. Robot: URDF/Xacro.
- Bu seçimler ve canonical topic/frame/schema adları yalnızca kabul edilmiş ADR ile değişir.
- Yeni **paylaşılan/public** ROS topic, frame, Gateway API/MQTT topic veya custom message için ADR ve contract/config/example/test güncellemesi gerekir. Ground Station'ın yalnız kendi backend/frontend'inde kullandığı HTTP route, view model ve geliştirme aracı aynı wire contract'ı değiştirmiyorsa Zeynep'in alan kararıdır; kaptan onayı/ADR gerekmez. Ayrıntı: `docs/01_team/DECISION_AUTHORITY.md`.
- 2026-11-04 TURAN ürünü için Airy 96/UM982, çoklu kamera, panorama, modül kimliği/CAN ve yeni görev komutları **hedef veya adaydır**. Bir tasarım resmi, hazır donanım veya çalışan yazılım kanıtı değildir. Mevcut ROS/MQTT 1.4.0/1.1.0 contract aynen geçerlidir (ROS 1.4.0, 2026-11-04: GLIM tabanlı `map -> odom` ve seviye `base_link` taraması); yeni arayüz uygulamadan önce ADR gerekir.
- Canonical ROS topic'leri global absolute adlardır; launch namespace argümanı ekleme. Geliştirici izolasyonu kayıtlı `ROS_DOMAIN_ID` + `GZ_PARTITION` profilleriyle yapılır.
- Fake Rover, Gazebo Rover ve Physical Rover aynı outward-facing logical contract’ı vermek ZORUNDADIR. Kaynak türü yalnızca adapter/config ile değişir.
- Bilinmeyen donanım modeli, pin, voltaj, covariance, calibration veya performans değeri tahmin edilmez; `TBD` yazılır ve kullanıcıdan ölçüm/model istenir.
- Humble Collision Monitor stale sensörü ignore eder; bunu fail-safe sanma. Physical motion, `rover_vehicle` command/LiDAR freshness interlock ve fiziksel E-stop doğrulanana kadar blocked kalır.
- 2026-10-25 itibarıyla paletli platform, monte motor/sürücüler, batarya, Jetson Orin NX 16 GB, FlySky i6 sistemi ve ESP32 sınıfı parçalar `reported_present_unverified` durumundadır. Exact kimlik/pinout/rating/çalışırlık henüz kabul edilmemiştir; LiDAR, RGB kamera seti, GNSS/RTK, IMU, ground detector ve saha haberleşmesi mevcut değildir. Mod `SIMULATION_PRIMARY_PHYSICAL_PREINTEGRATION`dır: yazılım Fake/Gazebo parity ile ilerler, fiziksel hareket güvenlik kapıları geçilene kadar blocked kalır.
- External operator architecture: metal anahtarlı switch düşük akımlı kontrolü yönetir; traction akımı uygun ana kontaktör ve koordineli ana/branch sigortalar üzerinden geçer. Dış şarj portu korumalı/polarized olmalı ve şarj sırasında propulsion engellenmelidir. Exact değer/model Nisa incelemesi ve kanıt olmadan uydurulmaz.
- Mekanik baseline; rijit LiDAR-kamera calibration mastı, iki onboard GNSS/RTK antenna mastı ve ayrı communication mast/feed-through içerir. Bir mast provision'ı yeni ROS frame/topic oluşturmaz; exact sensör rolleri ADR ve ölçüm gerektirir.
- CAD geometry ile simulated behavior aynı şey değildir. Mechanical source CAD'i; Rover Core Xacro/URDF, plugin/adapter ve behavior modelini owns eder. Revisions are traceable.

## Sistem Sınırları

- ROS 2 rover içindedir. Ground Station rover'a doğrudan ROS 2/DDS ile bağlanmaz.
- Dış sınır Rover Gateway: MQTT komut/telemetri + FastAPI/WebSocket/API. Video WebRTC/RTSP; MQTT değil.
- Tailscale özel erişim ve Remote SSH içindir; ham DDS'i internet/Tailscale üzerinden ana mimari yapma. ROS 2'yi public internete açma.
- Agentic/VLM/LLM yalnızca `navigate_to`, `inspect`, `stop`, `return_home`, `capture_image`, `generate_report` gibi high-level action API kullanır. Motorları doğrudan sürmez ve Nav2/safety katmanını atlamaz.
- Current logical sensors: tek 4D/3D LiDAR, IMU, GNSS/RTK, encoder/odometry, minimum tek front RGB camera ve tek mantıksal ground-detector head. Fiziksel ground-detector modeli/sayısı hâlâ TBD ve mevcut değildir; additional camera count/role/frame yalnız ADR ile eklenir.
- 3B mapping ve mine-aware bounded-area survey core'dur. Detector indication `suspected_hazard`; valid no-indication hücresi `scanned_no_indication`dır. Rover geçişinden veya sinyal yokluğundan `safe`, `cleared`, `mine-free` sonucu çıkarma.
- Survey indication'da uncertainty-aware keep-out + replan uygula; geçerli alternatif varsa per-event operator onayı beklemeden reachable coverage'a devam et. Alternatif yoksa zorla geçme, alanı unreachable/partial raporla.
- Minimum front camera ile RGB–LiDAR colorized point cloud core 3B harita çıktısıdır; camera FOV dışı noktalar renksiz kalabilir. Çoklu kamera/360 panorama güncel **ürün hedefi**, mevcut tek-kamera contract'ın yerini otomatik almaz; uygulama ADR-gated'dır.

## Roller

- Oğuzhan Elmas: captain; Rover Core, simulation, hardware/embedded integration.
- Mustafa İlker Çınar ve Baran Azabağaoğlu: AI/Perception ortak sorumluları.
- Zeynep Çakır: Ground Station/backend/IoT/remote communication tek sorumlusu.
- Nisa Koyak: Elektrik/Elektronik sorumlusu; güç mimarisi, batarya/BMS/DC-DC, koruma, fiziksel E-stop, kablolama/konektör, grounding/EMI ve elektriksel kabul planları.
- Ahmet Bağcı: Mechanical Lead; mekanik ekip, canonical CAD, üretim ve as-built revision sahibi.
- Sümeyye Sultan Çetinkaya: Ahmet Bağcı'nın mekanik ekibinde design/module integration görevleri.
- Tuna Çakar: advisor.

Rol başlangıç dosyaları `docs/01_team/` altındadır. İlker/Baran AI işlerinde gerçek görev sahibi yazılır; ortak rol diye iki kişiye otomatik kayıt atılmaz. Zeynep Ground Station, Nisa Elektrik/Elektronik görevlerinde tek aktif rol sahibidir.
Ahmet/Sümeyye Sultan Çetinkaya `workspaces/mechanical/` kullanır. Advisor ayrı workspace kullanmaz ve review kayıtlarını `_shared` üzerinden koordine eder.
Her insanın AI tarafından yapılan iş geçmişi `people/<person_id>/AI_WORKLOG.md` içinde ayrıdır; ortak workspace kaydı kişisel kaydın yerine geçmez.

## Scope Koruması

- Current SDP: hazardous/difficult-area exploration, core 3D mapping, bounded mine-aware ground survey, navigation, perception and reporting.
- Physical tracked rover primary; simulation contingency.
- Drone Dock/autonomous drone future vision.
- Beach cleaner ve robot arm aktif scope değildir. Mine-aware survey artık current core'dur fakat yalnız indication/suspected-hazard üretir; öğrenci projesini operasyonel/certified mine-clearance sistemi olarak tanımlama.

## Git, Güvenlik ve Doğrulama

- **Oğuzhan'ın bu talimatıyla sürekli yetki devri:** Her alan sahibi kendi feature branch'inde rutin tasarım, kod, test, dokümantasyon, bağımlılık ve yerel geliştirme ortamı kararlarını alır; Oğuzhan'dan ayrıca onay istemez. AI, gerçek görev sahibinin talebiyle bu işleri tamamlayıp yeşil CI sonrası `origin/develop`a teslim edebilir. Çapraz alan değişiklikleri ilgili producer/consumer sahipleri arasında ADR ve uyumluluk kanıtıyla koordine edilir; kaptanın kişisel imzası koşul değildir. Yalnız gerçek eksik donanım bilgisi, fiziksel enerjilendirme/hareket, harcama/satın alma, dış saha izni veya `main` release kararı kendi yetkili sahip/kapılarında kalır.

- `main` üzerinde doğrudan feature veya günlük entegrasyon geliştirmesi yapma. Her görev güncel `origin/develop`tan açılan `feature/autonomy-*`, `feature/ai-*`, `feature/ground-station-*`, `feature/simulation-*`, `feature/mechanical-*`, `feature/electrical-*` veya `feature/shared-*` branch'inde yürür.
- Test edilmiş ve kayıtları tamamlanmış görev feature branch'inden `develop`a merge edilir ve `origin/develop`a push edilir. Yalnız local commit veya yalnız remote feature branch diğer AI sohbetlerinin ortak baseline'ı değildir.
- Her yeni AI sohbeti temiz başlangıçta `scripts/sync_develop.sh` çalıştırır; ağ/auth yoksa işi shared göstermez, `LOCAL_ONLY_NOT_SHARED` ve exact commit/branch kaydı bırakır.
- `main` yalnız `develop`tan, Oğuzhan veya açık release coordinator onayıyla ve release-scope kabul testleri geçince güncellenir. Çalışmayan/yarım entegrasyon `main`e alınmaz; direct push ve force-push yapılmaz.
- Secrets/tokens/keys hardcode veya commit edilmez. Kişinin `compatibility/env/<kisi>.env.example` dosyası `.env` olarak kopyalanır; başka kişinin runtime tuple'ı kullanılmaz.
- `sources/` varsa salt okunur referanstır. `docs/99_archive/` sadece tarihsel korumadır; aktif gereksinim veya contract olarak kullanılmaz.
- Interface değişiminde ADR + canonical docs + `compatibility/` + examples + tests birlikte güncellenir.
- Her görev bitmeden ilgili `ACTIVE_TASK.md`, `STATUS.md`, `WORKLOG.md` ve gerekiyorsa `HANDOFF.md` güncellenir. Proje genelini etkileyen sonuç ayrıca `PROJECT_STATUS.md`/`DECISIONS.md` içine işlenir; bu kayıtlar olmadan görev tamamlanmış sayılmaz.
- Her görev bitmeden gerçek insan sahibinin `people/<person_id>/AI_WORKLOG.md` dosyasına `people/_template/AI_WORKLOG_ENTRY_TEMPLATE.md` alanlarıyla ayrıntılı newest-first kayıt eklenir. Birden fazla insan sahibi varsa her birinin günlüğü ayrı güncellenir; sahibi bilinmiyorsa `_unassigned` kullanılır.
- Kişi kaydında `İşi yapan` AI/insan ile `İnsan sahibi` mutlaka ayrılır. AI çalışması insanın kendi uygulaması gibi gösterilmez; çalıştırılmayan testler ve `LOCAL_ONLY_NOT_SHARED` durumu açıkça yazılır.
- Görev ancak gerekli commit `origin/develop` üzerinde doğrulanınca ekipçe paylaşılmış sayılır; worklog integrated commit ID'yi yazar. `main` promotion ayrı bir release işidir.
- Çalıştırılmayan test çalıştırılmış gibi gösterilmez. İnsan tarafından doğrulanmayan işi insan yapmış gibi yazma.

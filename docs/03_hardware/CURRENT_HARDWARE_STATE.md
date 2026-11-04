# Current Hardware State — Authoritative

Status date: 2026-10-25

Current operating mode: **SIMULATION_PRIMARY_PHYSICAL_PREINTEGRATION**

2026-11-04 açıklaması: Bu satır **fiziksel envanter/entegrasyon modu**dur. Okul yazılım gösteriminin kabul/deney kapsamı ayrıca **SIMULATION_ONLY**dır; iki etiket farklı soruları cevaplar. TURAN ürün yönünde Airy 96, Holybro UM982, çoklu RGB ve çıkarılabilir zemin araştırma modülü plan/adaydır; mevcut envanter değildir. Ayrıntı [TURAN sensor/GNSS design](TURAN_SENSOR_AND_GNSS_DESIGN.md) ve [module standard](../09_modules/module_standard.md). Ürün görselleri fiziksel kanıt değildir.

## Unambiguous Current State

Oğuzhan Elmas'ın 2026-10-25 bildirimiyle proje artık “hiç fiziksel donanım yok” durumunda değildir. Paletli tank/şasi, üzerinde takılı motorlar ve motor sürücüleri, batarya, NVIDIA Jetson Orin NX 16 GB, FlySky i6 verici-alıcı sistemi ve ESP32 sınıfı çeşitli komponentler fiziksel olarak ekiptedir. Exact etiket/model/revision/seri, bağlantı şeması, kondisyon ve ölçüm kanıtı repository'ye henüz tamamlanmadığı için bunlar `reported_present_unverified` durumundadır.

Bu bildirim tankın otonom, elektriksel olarak kabul edilmiş veya ROS ile sürülebilir olduğu anlamına gelmez. Yazılım Fake/Gazebo üzerinden simulation-primary ilerlerken fiziksel platform kontrollü pre-integration'a açılmıştır. Nonzero ROS-controlled physical motion; exact motor-driver interface, fiziksel E-stop, key-switch/contactor/fuse chain, `rover_vehicle` freshness interlocks ve bench acceptance tamamlanana kadar blocked'dır.

LiDAR, RGB camera seti, GNSS/RTK, ground detector, IMU/encoder çözümü ve field-network ekipmanı henüz current physical inventory değildir. Kullanıcının yaklaşık 2026-12-01 geliş hedefi bir planlama girdisidir; sipariş/kargo/receipt kanıtı değildir. Requirements/categories are not inventory.

Planlanan fiziksel mimari ayrıca şunları zorunlu kılar: dışarıdan metal/anahtarlı master control; traction/main power'ı taşıyan uygun ana kontaktör; bataryaya yakın ana ve koordineli branch sigortaları; ayrı fiziksel E-stop; tankı açmadan erişilen korumalı dış şarj portu ve charge/drive interlock; rijit/repeatable LiDAR-camera calibration mast; iki onboard GNSS/RTK antenna-mast mount; ayrı communication antenna/mast/feed-through; etiketli ve servis edilebilir dış panel. Exact ürün/rating/geometri TBD'dir.

## AI İçin Yasak Yanlış Çıkarımlar

Bir AI, Oğuzhan veya başka biri hakkında aşağıdaki iddiaları canonical state değişmeden kuramaz:

- “Oğuzhan bütün donanımları çıkardı/belirledi/seçti.”
- “Planlanan Aralık gelişi sipariş/teslim kanıtıdır.”
- “Mevcut tank otonom veya elektriksel olarak kabul edilmiştir.”
- “Ahmet'e üretime hazır exact component/CAD paketi verildi.”
- “LiDAR, kamera, GNSS/RTK, detector veya field-network modeli artık kesin/mevcuttur.”
- “Gazebo modeli fiziksel rover ile birebir eşleşiyor.”

Doğru ifade şudur: **Kısmi fiziksel platform mevcut fakat kimlik/condition/electrical acceptance eksik; ileri sensörler ve external power/mast sistemi henüz requirement/TBD; yazılım simülasyon-birincil, fiziksel çalışma pre-integration aşamasındadır.**

## Durumların Anlamı

| Durum | Anlamı |
| --- | --- |
| `requirement_only` | Gelecekte gerekli olabilecek kategori; ürün seçimi değildir |
| `candidate` | İncelenen ürün; kabul edilmiş seçim veya satın alma değildir |
| `selected` | Exact model/revision canonical BOM'da ekipçe kabul edildi; fiziksel olarak gelmiş sayılmaz |
| `ordered` | Sipariş kanıtı kaydedildi; fiziksel olarak gelmiş sayılmaz |
| `reported_present_unverified` | Oğuzhan fiziksel varlığı bildirdi; exact kimlik/revision/condition ve kabul kanıtı henüz tamamlanmadı |
| `received` | Parça ekip tarafından fiziksel olarak teslim alındı |
| `verified` | Etiket/model/revision/condition ve temel özellikler fiziksel olarak doğrulandı |

`reported_present_unverified` fiziksel varlık bildirir fakat exact BOM freeze, güvenli enerji verme veya çalışma kabulü değildir. “Future hardware”, “target class”, taslak liste, hedef geliş tarihi veya simülasyon placeholder'ı envanter değildir.

## State Değişim Yetkisi ve Zorunlu Güncelleme Paketi

Oğuzhan fiziksel state değişiminin insan otoritesidir. AI açık bildirimi kaydeder fakat unknown model/rating/condition uydurmaz. Bir parçayı `received`/`verified` yapmak için exact kanıtlar istenir ve en az şu dosyalar aynı görevde güncellenir:

1. `docs/03_hardware/CURRENT_HARDWARE_STATE.md`
2. `config/hardware/bom.yaml`
3. `compatibility/hardware_interfaces.yaml`
4. `docs/03_hardware/inventory.md`
5. `PROJECT_STATUS.md` ve ilgili role/workspace statusları
6. Gerekliyse accepted ADR, CAD handoff ve experiment records

Her fiziksel parça için manufacturer/model/revision, quantity, state, label/kanıt/tarih ve doğrulayan kişi kaydedilir. Tek bir parçanın bulunması bütün rover donanımının hazır olduğu anlamına gelmez.

## Güncel Rol Davranışı

- Oğuzhan/Rover Core: Gazebo MVP sırasını sürdürür (R1-R5 DONE, 2026-11-04 itibarıyla R6; `people/oguzhan_elmas/MVP_PLAN.md`); existing tank/Jetson/motor-driver evidence toplar, private hardware adapter'ı canonical ROS contract'a bağlar ve as-built ölçüleri revisioned URDF/Gazebo'ya aktarır.
- İlker/Baran: public/synthetic/Gazebo/replay ile visual/anomaly pipeline geliştirir; Jetson mevcut olduğundan exact carrier/JetPack/power/cooling doğrulandıktan sonra ölçümlü deployment yapabilir. Laptop sonucu Jetson sonucu değildir.
- Zeynep: Fake Rover -> Gazebo Gateway ile ilerler. Tank fiziksel olsa da doğrulanmış Physical Gateway endpoint henüz yoktur.
- Nisa: key switch–contactor–E-stop–fuse–BMS/DC-DC–external charge chain, service panel, harness, grounding/EMI ve bench acceptance sahibidir; exact değerleri evidence olmadan freeze etmez.
- Ahmet/Sümeyye Sultan Çetinkaya: mevcut tankı ölçebilir; service panel, LiDAR-camera mast, iki GNSS mastı, communication mast/feed-through, detector mount, packaging ve as-built CAD geliştirir. Exact sensör envelope'u gelmeden mount interface parametric/TBD tutulur.
- Bütün roller: ROS/TF/MQTT/API sözleşmelerini korur; ileride fiziksel adapter geldiğinde üst katmanları yeniden yazmaz.

Takvim bu dosyada yönetilmez. Ayrıntılı fiziksel mimari ve handoff: [PHYSICAL_PLATFORM_INTEGRATION_ARCHITECTURE.md](PHYSICAL_PLATFORM_INTEGRATION_ARCHITECTURE.md). Fiziksel rover primary target'tır; bugün kısmi platform vardır fakat otonom/elektriksel kabul hâlâ tamamlanmamıştır.

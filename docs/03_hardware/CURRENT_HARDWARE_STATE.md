# Current Hardware State — Authoritative

Status date: 2026-10-09

Current operating mode: **SIMULATION_ONLY**

## Unambiguous Current State

Şu anda İKA projesine ait fiziksel rover donanımı **yoktur**. Hiçbir şasi, motor, encoder, motor sürücü, batarya, BMS, E-stop, Jetson/embedded computer, LiDAR, ground/mine detector, kamera, IMU, GNSS/RTK veya field-network cihazı fiziksel olarak `received` ya da `verified` değildir. `config/hardware/bom.yaml` içinde kabul edilmiş exact manufacturer/part-number BOM revision'ı da yoktur.

Bu nedenle donanım gelene ve Oğuzhan Elmas bu durumu canonical dosyalarda açıkça güncelleyene kadar bütün ekip şu kaynaklarla ilerler:

- Fake Rover ve contract fixtures,
- Gazebo Fortress simulation-only rover/sensörleri,
- public/synthetic/team-collected data ve recorded replay,
- laptop/host üzerinde generic development container'ları.

Bir belgede LiDAR, kamera, Jetson, motor veya başka bir parçanın adı/kategorisi geçmesi onun seçildiği, satın alındığı, yolda olduğu veya elde bulunduğu anlamına gelmez. Bunlar yalnız gelecekteki mimari ihtiyaç kategorileri ya da interface hedefleridir: **requirements/categories are not inventory**.

## AI İçin Yasak Yanlış Çıkarımlar

Bir AI, Oğuzhan veya başka biri hakkında aşağıdaki iddiaları canonical state değişmeden kuramaz:

- “Oğuzhan bütün donanımları çıkardı/belirledi/seçti.”
- “Donanımlar satın alındı, sipariş edildi veya yakında geliyor.”
- “Ahmet'e üretime hazır exact component/CAD paketi verildi.”
- “Jetson, LiDAR, kamera veya motor modeli artık kesin.”
- “Gazebo modeli fiziksel rover ile birebir eşleşiyor.”

Doğru ifade şudur: **Fiziksel donanım yok; exact modeller ve geliş tarihleri TBD; ekip şimdilik simülasyondan ilerliyor.**

## Durumların Anlamı

| Durum | Anlamı |
| --- | --- |
| `requirement_only` | Gelecekte gerekli olabilecek kategori; ürün seçimi değildir |
| `candidate` | İncelenen ürün; kabul edilmiş seçim veya satın alma değildir |
| `selected` | Exact model/revision canonical BOM'da ekipçe kabul edildi; fiziksel olarak gelmiş sayılmaz |
| `ordered` | Sipariş kanıtı kaydedildi; fiziksel olarak gelmiş sayılmaz |
| `received` | Parça ekip tarafından fiziksel olarak teslim alındı |
| `verified` | Etiket/model/revision/condition ve temel özellikler fiziksel olarak doğrulandı |

Yalnız `received` veya `verified` fiziksel varlık anlamına gelir. “Future hardware”, “target class”, taslak liste veya simülasyon placeholder'ı envanter değildir.

## State Değişim Yetkisi ve Zorunlu Güncelleme Paketi

Oğuzhan donanım geldiğini açıkça bildirmeden hiçbir AI fiziksel state'i değiştirmez. Bildirim geldiğinde AI tahmin yapmak yerine exact kanıtları ister ve en az şu dosyaları aynı görevde günceller:

1. `docs/03_hardware/CURRENT_HARDWARE_STATE.md`
2. `config/hardware/bom.yaml`
3. `compatibility/hardware_interfaces.yaml`
4. `docs/03_hardware/inventory.md`
5. `PROJECT_STATUS.md` ve ilgili role/workspace statusları
6. Gerekliyse accepted ADR, CAD handoff ve experiment records

Her fiziksel parça için exact manufacturer/model/revision, quantity, state (`received`/`verified`), kanıt/tarih ve doğrulayan kişi kaydedilir. Tek bir parçanın gelmesi bütün rover donanımının hazır olduğu anlamına gelmez.

## Donanım Gelene Kadar Rol Davranışı

- Oğuzhan/Rover Core: simulation-only kinematic rover, TF, sensor topics, core 3D mapping, coverage/SLAM/Nav2, synthetic ground detector, Gateway ve safety software üzerinde çalışır; fiziksel driver/limit/calibration iddiası yapmaz.
- İlker/Baran: public/synthetic/Gazebo/replay data ile visual detection ve normalized ground-reading/anomaly pipeline geliştirir; gerçek detector/camera/Jetson benchmark'ı iddia etmez.
- Zeynep: Fake Rover -> Gazebo Gateway contract parity ile survey polygon/status/anomaly/route dahil Ground Station geliştirir; Physical Rover provider varmış gibi davranmaz.
- Nisa: detector dahil requirement/power-budget/EMI/safety-review dokümanları ve simulated fault states hazırlayabilir; hardware/evidence olmadan exact elektrik değerlerini seçilmiş veya doğrulanmış saymaz.
- Ahmet/Sümeyye: exact hardware package gelmeden canonical fabrication CAD'ini başlatmaz; ground-detector mount dahil yalnız açıkça generic/concept ve üretim için kullanılmayacak çalışma yapabilir.
- Bütün roller: ROS/TF/MQTT/API sözleşmelerini korur; ileride fiziksel adapter geldiğinde üst katmanları yeniden yazmaz.

Gelecekte fiziksel rover hâlâ primary project target'tır. Bu belge gelecekte donanım olmayacağını değil, **bugün donanım bulunmadığını ve bugünkü geliştirme modunun simülasyon olduğunu** söyler.

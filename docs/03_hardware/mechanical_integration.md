# Mechanical Integration

Mechanical Lead: **Ahmet Bağcı**. **Sümeyye Sultan Çetinkaya**, Ahmet'in mekanik ekibinde çalışır.

2026-10-25 itibarıyla fiziksel paletli tank, monte motor/sürücüler, batarya, Jetson Orin NX 16 GB, FlySky i6 sistemi ve ESP32 sınıfı parçalar reported-present/unverified'dır. Mekanik ekip mevcut platformun `as-is` ölçüm/CAD revizyonunu başlatabilir. Henüz gelmemiş sensörler ve seçilmemiş external power components için interfaces parametric/TBD kalır; rastgele ürün ölçüsüyle final üretim dondurulmaz.

## Kapsam

- Sensör mount'ları.
- Jetson ve elektronik kutusu yerleşimi.
- Kablo güzergahları.
- Şasi, palet, motor, batarya, compute, güç dağıtımı ve sensörlerin paketlenmesi.
- Montaj, servis erişimi, koruma, soğutma ve kablo güzergahları.
- Ağırlık dağılımı.
- Native CAD assembly, revision, mesh/STEP export ve üretim koordinasyonu.
- Fiziksel üretim sırasında as-built ölçü ve sapmaların kaydı.
- Dış service panel: key switch, E-stop, charge port ve gerekli service/diagnostic access.
- Rijit/repeatable LiDAR-camera calibration mast; FOV/occlusion, datum ve cable-retention çalışması.
- İki onboard GNSS/RTK antenna mastı; measured baseline, sky view ve protected coax route.
- Ayrı communication mast/feed-through; GNSS/RF/FOV/high-current separation.

## Aktif Montaj Bölgeleri

- Ön/üst: tek 4D/3D LiDAR ile minimum front RGB camera aynı rigid calibration mast üzerinde; additional camera provisions exact count/ADR olmadan active ROS architecture sayılmaz.
- Ön/zemine yakın: tek mantıksal ground-detector head için ayarlanabilir/protected mount, ground clearance/height tracking, breakaway ve swept-path değerlendirmesi; exact geometry TBD.
- Üst: iki GNSS/RTK antenna mast mounting position; exact receiver topology belirlenene kadar heading/base-rover işlevi iddia edilmez.
- Üst/dış: ayrı communication antenna mast/feed-through; GNSS ve perception FOV'u korunur.
- Gövde merkezi: IMU; titreşim, hizalama ve rijit montaj değerlendirilir.
- İç hacim: compute, storage, network, BMS/DC-DC/power distribution; erişim, soğutma ve izolasyon gerekir.
- Dış panel: anahtarlı master control, physical E-stop ve protected charge port; accidental actuation, sealing, labeling ve rear service clearance gerekir.
- Palet/motor bölgesi: motors, drivers, encoders and mechanical transmission.

Beach cleaner, robot arm ve Drone Dock current CAD baseline'a dahil edilmez. Multi-camera 360° coverage frozen değildir; mast yalnız exact count gelene kadar parametric provisions taşır. Mine-aware ground detector current core requirement'tır; exact model/BOM gelmeden mount interface parametric/TBD tutulur.

## Mekanik Interface Prensibi

Her seçilmiş parça için en az şu bilgiler tutulmalıdır:

- Manufacturer/part number ve BOM ID.
- Datasheet dimensions, mass, mounting pattern and keep-out volume.
- Bağlandığı frame/mount ve revision.
- Güç, data interface, connector and cable bend/route needs.
- Cooling, ingress/vibration/EMI constraints.
- Service/removal method and fasteners.
- CAD source revision, exported mesh revision and as-built measurement state.

Exact handoff and acceptance are in [HARDWARE_TO_CAD_HANDOFF.md](HARDWARE_TO_CAD_HANDOFF.md). Mechanical CAD does not rename canonical ROS frames or independently invent sensor transforms; proposals are reviewed with Rover Core and measured/as-built values replace simulation-only assumptions.

Mast veya sensor sökülüp takıldığında repeatability kontrol edilir; CAD dimension calibration yerine geçmez. LiDAR-camera extrinsics, GNSS baseline and detector height are measured/as-built artifacts handed to Oğuzhan. External panel/electrical clearances are co-reviewed with Nisa before fabrication.

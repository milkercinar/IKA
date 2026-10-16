# Mechanical Integration

Mechanical Lead: **Ahmet Bağcı**. Sümeyye, Ahmet'in kuracağı mekanik ekip içinde çalışır.

2026-10-07 itibarıyla fiziksel donanım yoktur. Canonical rover CAD'i rastgele ölçüler veya temsili ürünler etrafında dondurulmaz. Önce seçilmiş hardware baseline ve datasheet/CAD paketi Ahmet'e teslim edilir; mekanik ekip bunun etrafında üretilebilir rover assembly'sini tasarlar.

## Kapsam

- Sensör mount'ları.
- Jetson ve elektronik kutusu yerleşimi.
- Kablo güzergahları.
- Şasi, palet, motor, batarya, compute, güç dağıtımı ve sensörlerin paketlenmesi.
- Montaj, servis erişimi, koruma, soğutma ve kablo güzergahları.
- Ağırlık dağılımı.
- Native CAD assembly, revision, mesh/STEP export ve üretim koordinasyonu.
- Fiziksel üretim sırasında as-built ölçü ve sapmaların kaydı.

## Aktif Montaj Bölgeleri

- Ön/üst: tek 4D/3D LiDAR ve front RGB camera; görüş alanı ve kalibrasyon stabilitesi korunur.
- Ön/zemine yakın: tek mantıksal ground-detector head için ayarlanabilir/protected mount, ground clearance/height tracking, breakaway ve swept-path değerlendirmesi; exact geometry TBD.
- Üst: GNSS/RTK antenna; gölgelenme ve EMI riski değerlendirilir.
- Gövde merkezi: IMU; titreşim, hizalama ve rijit montaj değerlendirilir.
- İç hacim: compute, storage, network, BMS/DC-DC/power distribution; erişim, soğutma ve izolasyon gerekir.
- Palet/motor bölgesi: motors, drivers, encoders and mechanical transmission.

Beach cleaner, robot arm, surround/top-camera rig ve Drone Dock current CAD baseline'a dahil edilmez. Mine-aware ground detector artık current core requirement'tır; ancak exact model/BOM gelmeden yalnız generic parametric `not-for-fabrication` mount concept yapılabilir. Drone Dock yalnız future vision'dır.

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

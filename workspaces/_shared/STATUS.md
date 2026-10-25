# Status - Shared Integration

Son güncelleme: 2026-10-25

- Genel durum: PHYSICAL_PLATFORM_ARCHITECTURE_DOCUMENTED_SIMULATION_PRIMARY
- Tamamlanan: Architecture Freeze v0.1; ROS 1.3.0 / MQTT 1.1.0 / payload 1.0.0; core 3D + front-camera colorized output + mine-aware survey; partial-platform state machine; external key/contactor/fuse/E-stop/charge boundary; LiDAR-camera/two-GNSS/communication mast handoffs; role/person-memory rules.
- Son tamamlanan: `DEADLINES-PDF-015` — root `deadlines.pdf` 14 hafta, 5 alan, 12 kesişme kapısı ve 152 işaretlenebilir kutu içerir. Implementation commit `54681e9` `origin/develop` üzerindedir; feature/develop CI `40226548310`/`40226596425` başarılıdır. Plan/Kanıt ayrımı korunur; `main` değişmedi.
- Sıradaki: R2/R3 canonical rover spawn/clock/TF and sensor smoke including synthetic ground detector; then core 3D map/2.5D traversability, coverage/anomaly/keep-out/replan and broker-backed Fake/Gazebo survey integration.
- Engeller: Exact reported-present identity/rating evidence; absent sensor/detector/network procurement; electrical parts/values; CAD/as-built; 3D mapper/transport; JetPack; freshness/interlock values. Physical motion remains blocked.
- Son doğrulama: PDF 11 sayfa, 152 boş `/Btn` alanı/152 widget; sayfalar PNG'ye render edildi. 13 valid + 4 expected-invalid schema; 30 JSON/22 YAML/11 XML, 237 local link/221 active Markdown; ROS 1.3.0, team/person/hardware validatorları, beş runtime profili, Compose base+override ve diff check geçti. ROS/Gazebo/physical runtime bu takvim görevinde çalıştırılmadı.

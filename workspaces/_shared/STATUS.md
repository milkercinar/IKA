# Status - Shared Integration

Son güncelleme: 2026-10-26

- Genel durum: PHYSICAL_PLATFORM_ARCHITECTURE_DOCUMENTED_SIMULATION_PRIMARY
- Tamamlanan: Architecture Freeze v0.1; ROS 1.3.0 / MQTT 1.1.0 / payload 1.0.0; core 3D + front-camera colorized output + mine-aware survey; partial-platform state machine; external key/contactor/fuse/E-stop/charge boundary; LiDAR-camera/two-GNSS/communication mast handoffs; role/person-memory rules.
- Son tamamlanan: `PROJECT-MASTER-PDF-016` — root `IKA_Proje_Teknik_Dosyasi.pdf` v0.2, 23 sayfa. 25.10.2026 envanter durumunu 26.10.2026 tarihli, mekanik/elektrik ağırlıklı as-is/CAD/imalat, güç/koruma/şarj/kablolama ve fiziksel kabul belgesine bağlar; yazılım/haberleşme özetini de içerir. Implementation commit `7410efb` `origin/develop` üzerindedir; feature/develop Actions `40270772727`/`40270821363` başarılıdır; `main` değişmedi. Bu yalnız açıklayıcı dosyadır, fiziksel kabul veya seçilmiş parça kanıtı değildir.
- Devam eden ortak teslim: `GS-PR2-INTEGRATION-017` — Zeynep'in eski/açık PR #2 Fake Rover v0.1 commitleri güncel develop ile birleştiriliyor; Ground Station ürün klasörleri ve uv.lock politikası kaydedildi. Survey/backend/UI/Gazebo tamamlandı denmez.
- Sıradaki: R2/R3 canonical rover spawn/clock/TF and sensor smoke including synthetic ground detector; then core 3D map/2.5D traversability, coverage/anomaly/keep-out/replan and broker-backed Fake/Gazebo survey integration.
- Engeller: Exact reported-present identity/rating evidence; absent sensor/detector/network procurement; electrical parts/values; CAD/as-built; 3D mapper/transport; JetPack; freshness/interlock values. Physical motion remains blocked.
- Son doğrulama: Teknik dosya PDF'si 23 A4 sayfa; tamamı PNG'ye render edildi, contact sheet ve fiziksel bölüm sayfaları görsel incelendi; gerekli anahtar terimler, Türkçe metin ve sayfa dışı karakter bulunmaması kontrol edildi. Repository doğrulama sonuçları `PROJECT-MASTER-PDF-016` worklog'unda kaydedilir. ROS/Gazebo/physical runtime bu doküman görevinde çalıştırılmadı.

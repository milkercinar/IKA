# Status - Shared Integration

## 2026-11-07 — karar yetkisi güncellemesi

Oğuzhan'ın talimatıyla rutin rol işleri ve CI-yeşil `develop` teslimleri kişisel kaptan onayı gerektirmez. Paylaşılan arayüz ADR'si etkilenen owner'larca, `main` release ve gerçek fiziksel güvenlik işlemleri ayrı yetkilerle yürütülür. [Karar](../../docs/01_team/DECISION_AUTHORITY.md). İki ROS betiği execute bit düzeltmesi ve Ground sorularının yanıtları bu görev kapsamındadır; sim GPU bu oturumda kabul edilmedi.

## 2026-11-04 TURAN ürün dokümantasyonu — develop üzerinde

TURAN Robotics marka/TURAN İKA modüler ürün/TURAN Ground yönü, Airy 96 ve UM982 adayları, çoklu RGB/panorama hedefi, çıkarılabilir zemin araştırma modülü ve altı ekranlı Ground gereksinimleri belgelenmiştir. `TURAN-MODULAR-DOCS-024` yalnız doküman işidir; `4c67692` CI'den sonra `origin/develop`a gönderildi. Mevcut frozen ROS/MQTT/schema ve güvenlik sınırı korunur. Airy/UM982 satın alma, modül/CAN/panorama/RTK/3B stream uygulaması veya fiziksel kabul yoktur. R1-R5 generic sim kanıtı ve Ground backend v0.1/frontend v0.2 durumu geçmiş kayıtlara dayanır. Güncel teknik sonuç için [PROJECT_STATUS.md](../../PROJECT_STATUS.md), ürün hedefi için [TURAN_PRODUCT_ARCHITECTURE.md](../../docs/00_overview/TURAN_PRODUCT_ARCHITECTURE.md).


Son güncelleme: 2026-10-26

- Genel durum: PHYSICAL_PLATFORM_ARCHITECTURE_DOCUMENTED_SIMULATION_PRIMARY
- Tamamlanan: Architecture Freeze v0.1; ROS 1.3.0 / MQTT 1.1.0 / payload 1.0.0; core 3D + front-camera colorized output + mine-aware survey; partial-platform state machine; external key/contactor/fuse/E-stop/charge boundary; LiDAR-camera/two-GNSS/communication mast handoffs; role/person-memory rules.
- Son tamamlanan: `GS-PR2-INTEGRATION-017` — Zeynep'in PR #2 Fake Rover v0.1 commitleri korunarak güncel develop'a alındı; `1a14dc2` origin/develop üzerindedir, PR MERGED. `ground_station/backend/` ve `ground_station/frontend/` ürün klasörleri ve committed per-app uv.lock kararı kaydedildi. Feature/develop CI `40368381500`/`40368502295` başarılı; `main` değişmedi. Survey/backend/UI/Gazebo tamamlandı denmez.
- Sıradaki (2026-11-04 güncel): R1-R5 Gazebo DONE; Rover Core R6 core 3D map/2.5D traversability, coverage/anomaly/keep-out/replan and broker-backed Fake/Gazebo survey integration.
- Engeller: Exact reported-present identity/rating evidence; absent sensor/detector/network procurement; electrical parts/values; CAD/as-built; 3D mapper/transport; JetPack; freshness/interlock values. Physical motion remains blocked.
- Son doğrulama: Teknik dosya PDF'si 23 A4 sayfa; tamamı PNG'ye render edildi, contact sheet ve fiziksel bölüm sayfaları görsel incelendi; gerekli anahtar terimler, Türkçe metin ve sayfa dışı karakter bulunmaması kontrol edildi. Repository doğrulama sonuçları `PROJECT-MASTER-PDF-016` worklog'unda kaydedilir. ROS/Gazebo/physical runtime bu doküman görevinde çalıştırılmadı.

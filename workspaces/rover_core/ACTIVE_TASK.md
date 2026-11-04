# Aktif Görev - Rover Core

Status: IN_PROGRESS (ilk dilim teslim edildi)

- Son güncelleme: 2026-11-04
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın kararıyla ("gerçek tankımıza en yakın ... C seçeneği", GLIM PPA'ya izin, ölçüler)
- Görev kimliği: `R6-REAL-TANK-SLICE1-026` (MVP R6 ilk dilimi)
- Branch: `feature/autonomy-r6-lio-mapping`
- Amaç: R6'yı gerçek tanka hizalı başlatmak: as-is zarf, Airy 96 aday LiDAR profili, GLIM'li sim imajı ve GLIM fizibilitesi.
- Ortak bileşen: `config/simulation/{sandbox_dimensions,sensor_models}.yaml`, `rover_description` (LiDAR görseli/test), `rover_navigation` sim Collision Monitor poligonu, `docker/Dockerfile.sim`, `interfaces/tests/validate_ros_contract.py`.
- Mevcut kontrol noktası: İlk dilim tamam ve test edildi. GLIM bu dilimde launch'a bağlanmadı; contract değişmedi.
- Son doğrulama: Yeni imaj `ika-dev-sim:latest` (`4690f94ab62b`, GLIM 1.2.2); tam colcon suit 63 test (tek etiket testi düzeltilip paket 16/16 yeniden koşuldu); `EXP_SLAM_002` yeni modelle 0.006 m / 0.0001 rad; GUI'de Airy profili ~9.8 Hz, `/clock` ~244 Hz; altı repo validatörü.
- Sonraki adım: Gerçekçi arazi dünyası (düz zemin degenerasyonunu gidermek), ardından R6 haritalama ADR'si ve GLIM entegrasyonu.
- Çakışma kontrolü: Diğer workspace aktif görevleri bu dosyalara dokunmuyor.

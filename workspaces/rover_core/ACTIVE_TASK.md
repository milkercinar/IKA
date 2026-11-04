# Aktif Görev - Rover Core

Status: IN_PROGRESS (ilk üç dilim teslim edildi)

- Son güncelleme: 2026-11-04
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın kararıyla ("gerçek tankımıza en yakın ... C seçeneği", GLIM PPA'ya izin, ölçüler)
- Görev kimliği: `R6-WOODED-WORLD-028` (MVP R6 üçüncü dilimi; önceki dilimler `0281cc0`, `6099cfc`)
- Branch: `feature/autonomy-r6-lio-mapping`
- Amaç: Düz sim zemininin LiDAR odometrisini yanıltmasını gidermek (gerçekçi arazi) ve GLIM'in doğru ön işleme ayarını kanıtla belirlemek.
- Ortak bileşen: `rover_simulation` dünya/arazi/launch, `config/simulation/{sandbox_dimensions,sensor_models}.yaml`, `rover_description` (LiDAR görseli/test), `rover_navigation` sim Collision Monitor poligonu, `docker/Dockerfile.sim`, `interfaces/tests/validate_ros_contract.py`.
- Mevcut kontrol noktası: Arazi dilimi tamam ve test edildi; `EXP_SLAM_003` GLIM için zemin bandı kırpmasını gösterdi. GLIM henüz launch'a bağlanmadı; contract değişmedi.
- Son doğrulama: 2026-11-04 orman dünyası tam colcon suit 70/70 yeşil; arazi dilimi 68/68 (`EXP_SLAM_002` 0.007 m); önceki dilim: yeni imaj `ika-dev-sim:latest` (`4690f94ab62b`, GLIM 1.2.2); tam colcon suit 63 test (tek etiket testi düzeltilip paket 16/16 yeniden koşuldu); `EXP_SLAM_002` yeni modelle 0.006 m / 0.0001 rad; GUI'de Airy profili ~9.8 Hz, `/clock` ~244 Hz; altı repo validatörü.
- Sonraki adım: R6 haritalama ADR'si (ROS contract 1.4.0) ve GLIM entegrasyonu.
- Çakışma kontrolü: Diğer workspace aktif görevleri bu dosyalara dokunmuyor.

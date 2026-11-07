# Aktif Görev - Rover Core

Status: DONE (MVP R6 tamamlandı)

- Son güncelleme: 2026-11-07
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın talebiyle ("tamam devam edelim"; RViz görüntüsündeki hata için "buna bir bak ve düzelt")
- Görev kimliği: `R6-MAP-AUDIT-031` (R6 harita denetimi ve sağlamlaştırma; önceki `R6-MAP-PROJECTION-030` `0787aa2`)
- Branch: `feature/autonomy-r6-map-audit`
- Amaç: Oğuzhan'ın "pek sağlam gelmedi, adam akıllı kontrol edelim" isteğiyle R6 haritalarını ölçerek denetlemek ve bulunan kusurları gidermek.
- Ortak bileşen: `rover_navigation` (`map_projection`, mapping launch), `rover_bringup` (test, RViz), `config/simulation/sandbox_dimensions.yaml` (LiDAR/kamera montaj varsayımı), `compatibility/topic_contract.yaml` (üretici adı), `docs/10_interfaces_protocols`, `docs/11_testing`.
- Mevcut kontrol noktası: R6 DONE; R7 NEXT.
- Son doğrulama: 2026-11-07 denetim sonrası tam suit 94 test, 0 hata, 2 atlanan; kapanış `RuntimeError` 0; mapping testi kesinlik 1.000, 15 m içi 1.000, duyarlılık 0.893; stres sürüşü kesinlik 0.976. Önceki: tam colcon suit 94 test, 0 hata, 2 atlanan (İlker'in Git dışı model/veri gerektiren tespit testi); `EXP_SLAM_001` harita pozu 0.011 m, 2D doluluk kesinliği 0.956; GUI'de öz-dönüş ölçümü (öncesi 0.10-0.30 m'de ~5300 nokta, sonrası en yakın düzlem dönüşü 0.65 m, taramada zarf içi 0) ve kamera görüntüsü kontrolü; altı repo validatörü.
- Sonraki adım: MVP R7 `rover_vehicle` `/cmd_vel` ve `/sensors/lidar/scan` tazelik kilidi.
- Çakışma kontrolü: 2026-11-07 develop'taki AI/Ground/yetki devri değişiklikleri bu dosyalara dokunmuyor.

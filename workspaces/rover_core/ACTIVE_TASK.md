# Aktif Görev - Rover Core

Status: DONE (MVP R6 tamamlandı)

- Son güncelleme: 2026-11-07
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın talebiyle ("tamam devam edelim"; RViz görüntüsündeki hata için "buna bir bak ve düzelt")
- Görev kimliği: `R6-MAP-PROJECTION-030` (MVP R6 son dilimi; önceki dilimler `0281cc0`, `6099cfc`, `63968f3`, `26ba4de`)
- Branch: `feature/autonomy-r6-map-projection`
- Amaç: 3B haritadan Nav2'ye `/mapping/map` ve `/mapping/traversability`; R6 kabulünü kapatmak.
- Ortak bileşen: `rover_navigation` (`map_projection`, mapping launch), `rover_bringup` (test, RViz), `config/simulation/sandbox_dimensions.yaml` (LiDAR/kamera montaj varsayımı), `compatibility/topic_contract.yaml` (üretici adı), `docs/10_interfaces_protocols`, `docs/11_testing`.
- Mevcut kontrol noktası: R6 DONE; R7 NEXT.
- Son doğrulama: 2026-11-07 tam colcon suit 94 test, 0 hata, 2 atlanan (İlker'in Git dışı model/veri gerektiren tespit testi); `EXP_SLAM_001` harita pozu 0.011 m, 2D doluluk kesinliği 0.956; GUI'de öz-dönüş ölçümü (öncesi 0.10-0.30 m'de ~5300 nokta, sonrası en yakın düzlem dönüşü 0.65 m, taramada zarf içi 0) ve kamera görüntüsü kontrolü; altı repo validatörü.
- Sonraki adım: MVP R7 `rover_vehicle` `/cmd_vel` ve `/sensors/lidar/scan` tazelik kilidi.
- Çakışma kontrolü: 2026-11-07 develop'taki AI/Ground/yetki devri değişiklikleri bu dosyalara dokunmuyor.

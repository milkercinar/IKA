# Aktif Görev - Ground Station

Status: IN_REVIEW

- Son güncelleme: 2026-11-11
- Ana sorumlu: Zeynep Çakır
- Görev sahibi: Zeynep Çakır
- Çalışan AI/kişi: Zeynep Çakır (AI aracı; kodu, testleri ve kayıt taslaklarını yazdı, önce bulutta gerçek bag ile denedi). Zeynep dosyaları kendi Mac'ine ekledi, çeviriyi, testleri ve tarayıcı denemesini kendisi çalıştırdı.
- Görev kimliği: GS-BAG-CSV-001
- Branch: `feature/gs-bag-csv` (develop `4330338` üzerinden)
- Amaç: Oğuzhan'ın simülasyon kaydını (`demo_drive_20261108`, rosbag2 sqlite3) ROS kurmadan CSV/Excel'e çevirmek ve Ground Station'da "Kayıtlar" panelinde listeleyip indirtmek.
- Ortak bileşen: MQTT sözleşmesi ve ROS arayüzleri değişmedi; bag yalnız okunur.
- Değişen dosyalar: `ground_station/tools/bag_to_csv.py` (yeni); `ground_station/backend/src/gs_backend/{bags.py (yeni), main.py}`, `tests/test_bags.py` (yeni); `ground_station/frontend/src/{bags.ts, bags.test.ts, BagsPanel.tsx (yeni), App.tsx, styles.css}`; bu kayıtlar.
- Son doğrulama: 2026-11-11 macOS: gerçek bag 14 topic / 33050 mesaj CSV + Excel'e çevrildi; backend 32 passed; frontend testleri ve build temiz; tarayıcıda panel listeledi, Excel indirildi.
- Blokaj notu: Bag dosyası repoda değil (79 MB), elden verildi; yerel klasör `~/ika_bags` (`GS_BAGS_DIR` ile değişir).
- Sonraki adım: PR incelemesi; bag'i TURAN'da `ros2 bag play` ile oynatıp GS'de izlemek (SIM_TELEMETRY_DEMO.md C bölümü).

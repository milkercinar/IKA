# Aktif Görev - Rover Core

Status: COMPLETED

- Son güncelleme: 2026-10-28
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın açık MVP/takvim eşleme talebiyle
- Görev kimliği: `PLAN-OGUZHAN-DEADLINES-018` (MVP R2 uygulaması değil)
- Amaç: Güncel durum ve root `deadlines.pdf` Otonom W01-W14/G01-G12 hedeflerini mevcut Oğuzhan MVP sırası/kabul kriterleriyle tutarlı kılmak.
- Ortak bileşen: `people/oguzhan_elmas/MVP_PLAN.md`, Oğuzhan onboarding, roadmap, Rover Core/project durum ve kişisel çalışma kayıtları.
- Mevcut kontrol noktası: R2 `NEXT` kaldı. R7/R8 survey hareketinden önce sıraya alındı; R15 front RGB-LiDAR core entegrasyonu, H2-H4 koşullu Ocak fiziksel kapıları eklendi. PDF ve ROS/MQTT/TF sözleşmesi değişmedi.
- Son doğrulama: PDF Otonom sayfaları okundu/görsel incelendi; schema/repository/ROS/team/person/hardware validators, `show_person_history.py oguzhan`, `git diff --check` geçti. Implementation `57cd5db` `origin/develop` üzerindedir; feature/develop CI `40628894552`/`40628952487` başarılı. Gazebo/ROS/fiziksel runtime bu görevde çalıştırılmadı.
- Sonraki adım: Ayrı `feature/simulation-r2-*` görevinde tek canonical Fortress world/spawn/ilerleyen `/clock`/TF headless+GUI kanıtı.
- Çakışma kontrolü: Rover Core R1 eski task tamamlandı; Ground/AI fiziksel alanların kayıtları değiştirilmedi.

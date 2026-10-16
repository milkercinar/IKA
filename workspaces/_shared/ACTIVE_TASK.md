# Aktif Görev - Ortak Entegrasyon

Status: DONE

- Son güncelleme: 2026-10-16
- İnsan sorumlu: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas
- Görev kimliği: `MINE-SURVEY-ARCH-013`
- Amaç: Mayın farkındalıklı alan taramasını akademik/saha odaklı current SDP core kapsamına almak; 3B haritalamayı core yapmak; güvenli terminoloji, ortak ROS/MQTT sözleşmesi, Fake/Gazebo/Physical parity, rol görevleri, simülasyon-first yol haritası ve test planını tek bir tutarlı mimariye bağlamak.
- Ortak bileşen: Root context/status/ADR; scope, architecture, hardware, autonomy, AI, Ground Station, Gazebo, interface, test, research, safety ve roadmap belgeleri; `compatibility/`; Gateway schemas/examples/tests; `rover_interfaces`; bütün rol onboarding/profile/workspace kayıtları.
- Planlanan dosyalar: Aktif “mine detector scope dışı” ve “3B mapping optional” ifadelerinin tamamı; yeni area-survey/ground-anomaly belgeleri ve sözleşmeleri; rol bazlı iş paketleri; Oğuzhan MVP planı ve görev hafızası.
- Mevcut kontrol noktası: Önceki ekip/rol düzeltmeleri bu feature dalında ve `origin/develop`ın dört commit önünde; fiziksel donanım hâlâ yok, detector/LiDAR/compute/mount/electrical modelleri TBD ve çalışma modu `SIMULATION_ONLY`.
- Son doğrulama: 13 valid + 4 expected-invalid schema; 27 JSON/19 YAML/11 XML ve 215 local link/213 active Markdown; ROS 1.2.0 + MQTT registry 1.1.0; 13 role workflow, 9 person history, 17 hardware category/20 AI-entry no-hardware guards; five runtime profiles; base/override Compose; shell syntax, 15 Python source syntax ve diff check geçti. Humble container'da `rover_interfaces` + `rover_description` build ve 15/15 description test geçti.
- Teslim: Architecture/contracts implementation commit `69d418a`, feature branch ve `origin/develop` üzerinde paylaşılmıştır. `main` değiştirilmedi.
- Sonraki adım: Bu ortak görev kapalıdır. Oğuzhan ayrı feature taskında current MVP R2 canonical Fortress world/spawn/`/clock` işini başlatır.
- Engel: Exact detector ve diğer fiziksel donanımlar kullanıcı tarafından daha sonra belirlenecek; gerçek tehlikeli saha faaliyeti öğrenci ekibinin bağımsız kapsamı değildir.
- Çakışma kontrolü: Rover Core, AI, Ground Station, Electrical ve Mechanical implementation görevleri ACTIVE değil; bu iş ortak mimari/dokümantasyon görevidir.

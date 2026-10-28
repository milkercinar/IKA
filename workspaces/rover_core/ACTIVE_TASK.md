# Aktif Görev - Rover Core

Status: DONE

- Son güncelleme: 2026-10-28
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; kullanıcı talebiyle
- Görev kimliği: `R2-WORLD-SPAWN-019` (MVP `R2`)
- Amaç: Canonical Fortress dünyası, tek rover spawn, ilerleyen tek `/clock` ve sim zamanında statik TF; headless otomatik test ve GUI kanıtı.
- Ortak bileşen: `rover_simulation`, `rover_bringup`, Gazebo setup/profil ve Docker dokümanları.
- Planlanan dosyalar: `ros2_ws/src/rover_simulation/{worlds,launch,config}/`, `CMakeLists.txt`, `package.xml`, `README.md`; `ros2_ws/src/rover_bringup/{launch,test}/`, `CMakeLists.txt`, `package.xml`, `README.md`; `docs/08_simulation_gazebo/{setup_and_usage,multi_user_profiles}.md`; `docs/04_software/DOCKER_AND_DEVCONTAINER.md`; `docker/docker-compose.override.example.yml`; `docs/11_testing/SIMULATION_SMOKE_TEST.md`; `compatibility/versions.yaml`; kişi ve workspace kayıtları.
- Mevcut kontrol noktası: R2 DONE. Dünya/launch/bridge/spawn ve launch_testing duman testi tamam; GUI NVIDIA PRIME ile açıldı ve Oğuzhan onayladı. Fortress `IGN_PARTITION` eşlemesi eklendi. Fiziksel H1 işi Oğuzhan kararıyla yapılmadı.
- Son doğrulama: `ika-dev-sim` (665de0db0852) içinde 10 paket build; `rover_bringup` launch test 5/5 + shutdown üç koşuda yeşil; `rover_description` 14/14; partition izolasyonu elle doğrulandı; GUI GPU çizimi `nvidia-smi` ile görüldü; repo validatörleri geçti.
- Sonraki adım: MVP R3 — sensör plugin'leri + bridge (`feature/simulation-r3-*`).
- Çakışma kontrolü: Diğer workspace görevleri bu dosyalara dokunmuyor (AI ACTIVE ayrı dosyalarda).

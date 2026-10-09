# Aktif Görev - Rover Core

Status: DONE

- Son güncelleme: 2026-10-09
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; kullanıcı talebiyle
- Görev kimliği: NAV2-SAFETY-CHAIN-004
- Amaç: Humble Nav2 controller ve recovery/behavior çıkışlarının canonical mux -> smoother -> Collision Monitor zincirini atlamasını engellemek; sözleşme/test/devcontainer tutarsızlıklarını gidermek.
- Ortak bileşen: `rover_navigation`, ROS command contract 1.1, simulation/control acceptance, Rover Core devcontainer.
- Planlanan dosyalar: `ros2_ws/src/rover_navigation/{launch,config,scripts}`, canonical interface/compatibility docs, testing docs, devcontainer ve workspace/project kayıtları.
- Mevcut kontrol noktası: ROS contract 1.1, custom safe launch, simulation-only control config, runtime authority checker, CI contract guard, X11 devcontainer path and split acceptance docs implemented on `develop`.
- Son doğrulama: Target Humble build/launch-argument resolution passed; runtime graph observed exact owners on all four command topics and only `collision_monitor` on final `/cmd_vel`; repository/schema/profile/Compose checks passed; X11 display/socket visible in sim image.
- Sonraki adım: Canonical Gazebo rover/map/TF/scan prerequisites tamamlanınca normal navigation + spin/backup + authorized teleop ile full `CONTROL_CHAIN_ACCEPTANCE.md` çalıştır.
- Çakışma kontrolü: Diğer teknik workspace görevleri IDLE; önceki shared task DONE. Mevcut kullanıcı değişiklikleri korunacak.

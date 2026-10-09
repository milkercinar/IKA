# Aktif Görev - Rover Core

Status: DONE

- Son güncelleme: 2026-10-09
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; kullanıcı talebiyle
- Görev kimliği: R1-DESCRIPTION-012 (MVP `R1`)
- Amaç: Tek canonical, simulation-only paletli rover Xacro modeli ve `base_link` + palet + sensör frame'li TF ağacı.
- Ortak bileşen: `rover_description`, `config/simulation/sandbox_dimensions.yaml`, `compatibility/frames.yaml`, Gazebo/twin spec dokümanları.
- Planlanan dosyalar: `ros2_ws/src/rover_description/{urdf,launch,rviz,config,test}/`, `CMakeLists.txt`, `package.xml`, `README.md`; `config/simulation/sandbox_dimensions.yaml`; `compatibility/frames.yaml`; `DECISIONS.md`; `AI_CONTEXT.md`; `docs/10_interfaces_protocols/TF_FRAME_CONVENTION.md`; `docs/08_simulation_gazebo/*`; `docs/05_autonomy/vehicle_control.md`; `docs/01_team/ONBOARDING_OGUZHAN.md`; `ros2_ws/src/rover_simulation/README.md`; `interfaces/tests/validate_ros_contract.py`; kişi ve workspace kayıtları.
- Mevcut kontrol noktası: R1 tamamlandı. Paletli model (TrackedVehicle'a hazır, dönen joint yok), CAD mesh yuvası (`visual_assets.yaml`), 14 paket testi, CI geometri kontrolü, ADR ve yapısal `left_track`/`right_track` frame'leri.
- Son doğrulama: Humble container'da 10 paket build; `rover_description` 14/14 test; `check_urdf` başarılı; `/tf_static` beklenen 7 kenarı yayınlıyor; RViz görsel kontrolü Oğuzhan onayladı; repository validatörleri ve geometri negatif testi geçti.
- Sonraki adım: MVP `R2` — Gazebo dünyası, spawn ve `/clock` (öncesinde host NVIDIA sürücü uyuşmazlığı için yeniden başlatma).
- Çakışma kontrolü: Diğer workspace görevleri ACTIVE değil.

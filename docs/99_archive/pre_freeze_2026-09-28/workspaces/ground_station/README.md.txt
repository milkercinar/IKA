ARCHIVED ORIGINAL PATH: workspaces/ground_station/README.md
STATUS: PRE-ARCHITECTURE-FREEZE REFERENCE; NOT CANONICAL; DO NOT IMPLEMENT FROM THIS COPY.

/home/oguzhanelmas/.profile: line 29: /home/oguzhanelmas/snap/code/259/.local/share/../bin/env: No such file or directory
# Ground Station Çalışma Alanı

Ana sorumlu: Zeynep

Ana alanlar:

- Ground Station frontend ve backend.
- Harita, waypoint, görev gönderme ve görev geçmişi.
- MQTT, WebSocket, API ve Rover Gateway dış iletişim sözleşmesi.
- Telemetri, sistem durumu, AI tespitleri ve log ekranları.
- Fake data, Gazebo ve gerçek rover geçişi.
- WebRTC/RTSP video entegrasyonu; kesin seçim TBD.

İlgili belgeler:

- [../../docs/07_ground_station/README.md](../../docs/07_ground_station/README.md)
- [../../docs/10_interfaces_protocols/rover_communication_interface_v1.md](../../docs/10_interfaces_protocols/rover_communication_interface_v1.md)

Gazebo profili: `zeynep`; ayrıntılar [../../docs/08_simulation_gazebo/multi_user_profiles.md](../../docs/08_simulation_gazebo/multi_user_profiles.md) içindedir.

Ground Station, kişisel geliştirmede yalnızca `ika-dev-zeynep` verisini; planlı ortak testte `ika-sim-integration` verisini dinlemelidir.


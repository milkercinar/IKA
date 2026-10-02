ARCHIVED ORIGINAL PATH: workspaces/ai_perception/README.md
STATUS: PRE-ARCHITECTURE-FREEZE REFERENCE; NOT CANONICAL; DO NOT IMPLEMENT FROM THIS COPY.

/home/oguzhanelmas/.profile: line 29: /home/oguzhanelmas/snap/code/259/.local/share/../bin/env: No such file or directory
# AI / Perception Çalışma Alanı

Ana sorumlular: İlker + Baran

Ana alanlar:

- Object detection, segmentation, terrain analysis ve anomaly detection.
- Dataset hazırlama, etiketleme, fine-tuning ve model değerlendirme.
- Sanal kamera, kayıtlı görüntü ve gerçek kamera/LiDAR girdileri.
- ROS2 AI detection/event çıktıları.
- Jetson Orin Nano üzerinde ONNX/TensorRT optimizasyonu.

İlker ile Baran ayrı klasörlerde değil, bu ortak teknik bölümde ilerler. Her görevde işi fiilen üstlenen kişi `ACTIVE_TASK.md` içindeki `Görev sahibi` alanına yazılmalıdır. Aynı model, dataset veya config üzerinde paralel çalışma varsa dosya sınırları açıkça ayrılmalıdır.

İlgili belgeler:

- [../../docs/06_ai_perception/README.md](../../docs/06_ai_perception/README.md)
- [../../docs/10_interfaces_protocols/rover_communication_interface_v1.md](../../docs/10_interfaces_protocols/rover_communication_interface_v1.md)

Gazebo çalışma profilleri kişi bazında ayrı kalır: `ilker` ve `baran`. Bunun nedeni klasör sahipliği değil, eşzamanlı ROS2/Gazebo oturumlarının birbirine karışmasını önlemektir.


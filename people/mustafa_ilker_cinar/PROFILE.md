# Mustafa İlker Çınar — Kişi Profili

- Person ID: `mustafa_ilker_cinar`
- Rol: AI / Perception
- Teknik alan: `workspaces/ai_perception/`
- Onboarding: `docs/01_team/ONBOARDING_AI_PERCEPTION.md`
- Kişisel AI geçmişi: [AI_WORKLOG.md](AI_WORKLOG.md)
- MVP planı (nerede kaldı / sırada ne var): [MVP_PLAN.md](MVP_PLAN.md)
- İş bölümü (2026-10-21, Baran onayı bekleniyor): İlker görsel algılama hattı (`dataset_v0.1` -> `/perception/detections`); Baran zemin anomalisi hattı.

İlker ve Baran Azabağaoğlu AI/Perception teknik workspace'ini paylaşır fakat kişisel AI faaliyetleri ayrı tutulur. Görev gerçekten İlker adına açılmadıysa ortak AI/Perception dokümantasyonu İlker'e mal edilmez. 2026-10-16 itibarıyla aktif AI/Perception eş sorumluları İlker ve Baran'dır.

Current project input state: `SIMULATION_ONLY`. İlker için fiziksel kamera/Jetson/LiDAR yoktur; Oğuzhan'ın bütün donanımları seçtiği/çıkardığı/sipariş ettiği şeklinde yorum yapılamaz. İlker public/synthetic/Gazebo/replay verisi ve generic laptop/container ile ilerler; truth source `docs/03_hardware/CURRENT_HARDWARE_STATE.md` dosyasıdır.

Mine-aware core assignment: task owner olarak atandığında normalized detector readings için deterministic/ML filtering, spatial-temporal clustering, uncertainty/confidence, evidence retention, `ground_anomaly_dataset_v*` and `EXP_GROUND_*`. Publish only `/perception/ground_anomalies`; never declare confirmed mines/cleared land or command motors.

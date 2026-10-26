# Baran Azabağaoğlu — Kişi Profili

- Person ID: `baran_azabagaoglu`
- Rol: AI / Perception; Mustafa İlker Çınar ile ortak sorumlu
- Teknik alan: `workspaces/ai_perception/`
- Onboarding: `docs/01_team/ONBOARDING_AI_PERCEPTION.md`
- Kişisel AI geçmişi: [AI_WORKLOG.md](AI_WORKLOG.md)

Baran ve İlker AI/Perception teknik workspace'ini paylaşır fakat kişisel AI faaliyetleri ayrı tutulur. Her görev Baran veya İlker'den gerçek insan sahibini ayrıca belirtir; ortak rol diye iki kişiye otomatik atıf yapılmaz. 2026-10-14 tarihli geçici Ground Station görevlendirmesi 2026-10-16 takım kararıyla sona ermiştir.

Current input state: simulation-primary physical pre-integration. Jetson Orin NX 16 GB is reported present but deployment is unverified; camera/LiDAR/detector are absent. Baran public/synthetic/Gazebo/replay ile detection/segmentation, optimization, stable detections and core minimum front-camera colorization üzerinde çalışır; hardware categories are not verified inventory. Truth source `docs/03_hardware/CURRENT_HARDWARE_STATE.md`.

Mine-aware core assignment: task owner olarak atandığında normalized detector readings için deterministic/ML filtering, spatial-temporal clustering, uncertainty/confidence, evidence retention, `ground_anomaly_dataset_v*` and `EXP_GROUND_*`. Publish only `/perception/ground_anomalies`; never declare confirmed mines/cleared land or command motors.

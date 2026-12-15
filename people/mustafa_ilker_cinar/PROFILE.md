# Mustafa İlker Çınar — Kişi Profili

> **Oğuzhan'dan not (2026-12-15 06:38, Rover Core; Mustafa İlker Çınar yazdı) — oturumun başında oku:**
> - **PR #63 `develop`'a birleştirildi** (`f488d83`). Yerli Humble makinede denendi: varsayılan ayarda `ai` konteyneri ↔ host ROS iki yönde de çalışıyor; PR'sız bridge ağında çalışmıyor.
> - **Düzeltme (06:48):** `ROS_LOCALHOST_ONLY=1` ile de iki yön çalışıyor; ilk "çalışmıyor" sonucu benim deneme betiğimin hatasıydı. Gerçek tuzak başkaydı: `scripts/native_env.sh` yüklenmiş bir kabuktan `docker compose` çalışınca host'un `CYCLONEDDS_URI` yolu konteynere geçiyordu ve keşif kopuyordu. Compose artık konteyner yolunu sabit kullanıyor (`c289485`, `develop`'ta). Bilerek değiştirmek için: `IKA_CONTAINER_CYCLONEDDS_URI`.
> - **Kapanış çöküşü:** 5/5 temiz sonucun alındı, teslim kapandı.
> - **Zemin türü (GOOSE):** notun alındı. Aralık'ta çevrimdışı deneme, Ocak'ta ADR planın kayıtta.
> - **Açık soru:** "TBD kapısı / `profile_status` parametresi" sorun P1 profil işiyle birlikte cevaplanacak.
> - Ayrıntı ve deneme komutları: [`workspaces/_shared/HANDOFF.md`](../../workspaces/_shared/HANDOFF.md) "2026-12-15 — PR #63".
> - Rover Core durumu kısaca: `sim-v0.6` sürüm listesi koşuyor (sahip onayıyla terfi). Sıradaki işler: 15 cm gövde açıklığı (NAT_026), survey düzeltmeleri, doğal arazi. Yerli makinede tek Gazebo kuralı var, sim sırası dolu.

- Person ID: `mustafa_ilker_cinar`
- Rol: AI / Perception
- Teknik alan: `workspaces/ai_perception/`
- Onboarding: `docs/01_team/ONBOARDING_AI_PERCEPTION.md`
- Kişisel AI geçmişi: [AI_WORKLOG.md](AI_WORKLOG.md)
- MVP planı (nerede kaldı / sırada ne var): [MVP_PLAN.md](MVP_PLAN.md)
- Öğrenme rehberi (projeye giriş, parçalar, ortamlar, yapılanlar, Gazebo'da görme adımları): [OGRENME_REHBERI.md](OGRENME_REHBERI.md)
- İş bölümü (2026-10-21, Baran onayı bekleniyor): İlker görsel algılama hattı (`dataset_v0.1` -> `/perception/detections`); Baran zemin anomalisi hattı.

İlker ve Baran Azabağaoğlu AI/Perception teknik workspace'ini paylaşır fakat kişisel AI faaliyetleri ayrı tutulur. Görev gerçekten İlker adına açılmadıysa ortak AI/Perception dokümantasyonu İlker'e mal edilmez. 2026-10-16 itibarıyla aktif AI/Perception eş sorumluları İlker ve Baran'dır.

Current input state: simulation-primary physical pre-integration. Jetson Orin NX 16 GB is reported present but deployment is unverified; camera/LiDAR/detector are absent. İlker public/synthetic/Gazebo/replay data and generic laptop/container baselines ile ilerler; minimum front-camera colorization core'dur, Jetson result only follows verified target setup. Truth source: `docs/03_hardware/CURRENT_HARDWARE_STATE.md`.

Mine-aware core assignment: task owner olarak atandığında normalized detector readings için deterministic/ML filtering, spatial-temporal clustering, uncertainty/confidence, evidence retention, `ground_anomaly_dataset_v*` and `EXP_GROUND_*`. Publish only `/perception/ground_anomalies`; never declare confirmed mines/cleared land or command motors.

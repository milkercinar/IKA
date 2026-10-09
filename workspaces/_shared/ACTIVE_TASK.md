# Aktif Görev - Ortak Entegrasyon

Status: DONE

- Son güncelleme: 2026-10-09
- İnsan sorumlu: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas (başlattı; mesaj limitinde yarıda kaldı) + Oğuzhan Elmas, Opus 5.5 (tamamladı ve teslim etti)
- Görev kimliği: HARDWARE-STATE-010
- Amaç: Bütün AI sohbetlerinin mevcut fiziksel durumu yanlış yorumlamasını önlemek: şu anda hiçbir proje donanımı yoktur; donanım gelene ve Oğuzhan canonical kayıtları açıkça güncelleyene kadar tüm ekip Fake/Gazebo/replay ile ilerler.
- Ortak bileşen: Canonical current-hardware state, BOM machine state, root AI rules, role onboarding/status, simulation-first workflow and CI consistency guard.
- Planlanan dosyalar: `docs/03_hardware/`; `config/hardware/bom.yaml`; `compatibility/hardware_interfaces.yaml`; root AI/status/decision docs; role onboarding/status/workspace records; validator/CI; `people/oguzhan_elmas/AI_WORKLOG.md`.
- Mevcut kontrol noktası: `CURRENT_HARDWARE_STATE.md` tek yetkili durum belgesi; BOM ve hardware_interfaces her parça için `requirement_only`/`not_present`; ADR kabul edildi; giriş belgeleri ve rol kayıtları hizalandı; `validate_hardware_state.py` CI'da. Son taramada kalan iki ifade (`team.md`, mechanical ACTIVE_TASK) "gelecekte" olarak düzeltildi.
- Son doğrulama: Schema, repository, ROS contract, team workflow, person history (8 kişi) ve hardware state (16 kategori, 17 AI giriş belgesi) kontrolleri, beş runtime profili ve compose yerelde geçti.
- Sonraki adım: Rover Core `feature/simulation-minimal-twin` görevini güncel `origin/develop`tan açar.
- Engel: None.
- Çakışma kontrolü: Rover Core, AI, Ground Station ve Mechanical görevleri ACTIVE değil.

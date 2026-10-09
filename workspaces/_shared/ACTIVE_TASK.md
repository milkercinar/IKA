# Aktif Görev - Ortak Entegrasyon

Status: DONE

- Son güncelleme: 2026-10-09
- İnsan sorumlu: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas
- Görev kimliği: GIT-TEAM-SETUP-008
- Amaç: Ekip üyelerinin bilgisayar kurulumunu, her oturumun başlangıç/teslim komutlarını ve AI'ların kendi başına uygulayacağı kontrol listesini canonical hale getirmek; salt okunur preflight script'i eklemek.
- Ortak bileşen: Git/GitHub workflow, AI başlangıç döngüsü, CI workflow guard.
- Planlanan dosyalar: `docs/04_software/TEAM_MACHINE_SETUP.md`, `scripts/check_dev_setup.sh`, `docs/04_software/GIT_WORKFLOW.md`, `AGENTS.md`, `AI_CONTEXT.md`, `README.md`, `docs/04_software/README.md`, `docs/01_team/README.md`, `interfaces/tests/validate_team_workflow.py`, `PROJECT_STATUS.md`, `workspaces/_shared/{ACTIVE_TASK,STATUS,WORKLOG}.md`.
- Mevcut kontrol noktası: Kurulum rehberi, preflight script ve CI guard eklendi; GIT_WORKFLOW promotion metni fast-forward modeline hizalandı; merged branch silme adımı akışa eklendi.
- Son doğrulama: Preflight bu makinede 0 FAIL/0 WARN; kimliksiz/erişimsiz/main-üzerinde-kirli geçici klonda 3 FAIL verdi. shellcheck temiz. Workflow guard'ı, preflight'a eklenen `git push` satırını yakaladı. Schema/repository/ROS contract/team-workflow kontrolleri geçti.
- Sonraki adım: Oğuzhan merged remote branch'leri siler ve "Automatically delete head branches" ayarını açar (Oğuzhan Elmas'ın bu iki işlemi izin sisteminde engellendi); ekip üyeleri `TEAM_MACHINE_SETUP.md` Bölüm 1'i uygular.
- Çakışma kontrolü: Rover Core, AI, Ground Station ve Mechanical görevleri ACTIVE değil.

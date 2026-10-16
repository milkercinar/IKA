# Aktif Görev - Ortak Entegrasyon

Status: DONE

- Son güncelleme: 2026-10-16
- İnsan sorumlu: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas
- Görev kimliği: TEAM-ROLE-ELECTRICAL-012
- Amaç: Muhammed Ali'yi aktif projeden çıkarmak; İlker+Baran AI/Perception, Zeynep-only Ground Station dağılımını kurmak; Nisa Koyak'ı Elektrik/Elektronik sorumlusu olarak kişi/onboarding/workspace/safety zincirine eklemek.
- Ortak bileşen: `people/`, team/AI context, role onboarding, AI/GCS/Electrical workspaces, hardware/safety docs, runtime profiles, ADR/status ve CI validators.
- Planlanan dosyalar: Muhammed Ali active profile/runtime kayıtları; Baran/İlker/Zeynep profiles; yeni Nisa profile/worklog/onboarding/workspace; shared status/decisions; hardware/electrical owner references; validators.
- Mevcut kontrol noktası: Güncel active role map İlker+Baran AI/Perception, Zeynep Ground Station, Nisa Electrical/Electronics. Muhammed Ali active registry/runtime/files zincirinde yok; 2026-10-14 kayıtları yalnız superseded history'dir. Proje `SIMULATION_ONLY`.
- Son doğrulama: Schema/repository/ROS/team/person/hardware validatorları, beş runtime profile, base/override Compose, shell/Python/diff ve Nisa/Baran/Zeynep person-history sorguları geçti. Implementation commit `7441501`; `LOCAL_ONLY_NOT_SHARED`.
- Sonraki adım: Her aktif alan ilk gerçek teknik görevini kendi owner/acceptance criteria/feature branch'iyle açar.
- Engel: Yerel implementation tamamlandı; ekipçe görünür olması için açık onay sonrası `origin/develop` teslimi gerekir.
- Çakışma kontrolü: Rover Core, AI, Ground Station, Electrical ve Mechanical implementation görevleri ACTIVE değil.

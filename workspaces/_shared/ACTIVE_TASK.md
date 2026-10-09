# Aktif Görev - Ortak Entegrasyon

Status: ACTIVE

- Son güncelleme: 2026-10-09
- İnsan sorumlu: Proje koordinasyonu; kullanıcı talebi
- Çalışan AI/kişi: ekip
- Görev kimliği: GIT-RELEASE-WORKFLOW-006
- Amaç: Her rolün/AI sohbetinin tamamlanan işi görünür ortak entegrasyon branch'i `origin/develop`a ulaştırmasını; her yeni sohbetin güncel `develop`ı yüklemesini; yalnız entegrasyon ve kabul testleri geçen sürümün `main`e alınmasını canonical kural yapmak. GPU/X11 ve geçici rover parametreleriyle ilgili kalan pratikleri de netleştirmek.
- Ortak bileşen: Git/GitHub workflow, AI başlangıç/bitiş döngüsü, role onboarding, devcontainer GPU/X11 kullanımı ve simulation-only ortak parametre kaynağı.
- Planlanan dosyalar: Root AI/agent/status/decision files; canonical Git/development/simulation docs; role onboarding/contract usage; devcontainer/Compose templates; shared workspace records.
- Mevcut kontrol noktası: Branch oluşturuldu; mevcut remote `main`, `develop` ve önceki feature branch aynı `1ea3e68` commit'indedir. Yeni policy bundan sonraki değişikliklere uygulanacak.
- Son doğrulama: Başlangıçta worktree temiz; local/remote branch uçları incelendi. Uygulama testleri henüz çalıştırılmadı.
- Sonraki adım: Workflow ve pratikleri uygula, repository doğrulamalarını çalıştır, feature branch'i `develop`a birleştirip `origin/develop`a gönder.
- Çakışma kontrolü: Rover Core, AI and Ground Station tasks are IDLE; shared task owns cross-cutting files.

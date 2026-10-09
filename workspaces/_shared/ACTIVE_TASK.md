# Aktif Görev - Ortak Entegrasyon

Status: DONE

- Son güncelleme: 2026-10-09
- İnsan sorumlu: Proje koordinasyonu; kullanıcı talebi
- Çalışan AI/kişi: ekip
- Görev kimliği: GIT-RELEASE-WORKFLOW-006
- Amaç: Her rolün/AI sohbetinin tamamlanan işi görünür ortak entegrasyon branch'i `origin/develop`a ulaştırmasını; her yeni sohbetin güncel `develop`ı yüklemesini; yalnız entegrasyon ve kabul testleri geçen sürümün `main`e alınmasını canonical kural yapmak. GPU/X11 ve geçici rover parametreleriyle ilgili kalan pratikleri de netleştirmek.
- Ortak bileşen: Git/GitHub workflow, AI başlangıç/bitiş döngüsü, role onboarding, devcontainer GPU/X11 kullanımı ve simulation-only ortak parametre kaynağı.
- Planlanan dosyalar: Root AI/agent/status/decision files; canonical Git/development/simulation docs; role onboarding/contract usage; devcontainer/Compose templates; shared workspace records.
- Mevcut kontrol noktası: Implementation commit `fed37be` üzerinde canonical Git/release policy, safe sync helper, role-specific delivery rules, PR template, CI guard, optional-GPU metadata, X11 first-use guidance and single-source L1 sandbox envelope tamamlandı.
- Son doğrulama: 9 valid + 2 expected-invalid schema; 19 JSON, 17 YAML, 11 XML, 174 Markdown/135 local links; ROS contract; 11 role-doc workflow guard; five runtime profiles; base/X11 Compose; syntax/compile/diff; dirty-worktree sync refusal all passed. GitHub protection API check could not run because `gh` is not authenticated.
- Sonraki adım: Bu feature branch'i fast-forward olarak `develop`a birleştirip `origin/develop`a push et. Oğuzhan GitHub authentication ile `main`/`develop` protection handoff'unu tamamlar; `main` bu görevde güncellenmez.
- Çakışma kontrolü: Rover Core, AI and Ground Station tasks are IDLE; shared task owns cross-cutting files.

# Aktif Görev - Ortak Entegrasyon

Status: ACTIVE

- Son güncelleme: 2026-10-09
- İnsan sorumlu: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas
- Görev kimliği: AI-PERSON-HISTORY-009
- Amaç: Hangi AI kullanılırsa kullanılsın her görevin gerçek insan sahibi için ayrıntılı, kişi-bazlı ve kolay sorgulanabilir faaliyet kaydı üretmesini zorunlu kılmak; teknik workspace hafızasını kişi hafızasıyla tamamlamak.
- Ortak bileşen: `people/` registry/profile/worklog hierarchy, AI başlangıç-bitiş döngüsü, role onboarding, Git/PR/CI guard.
- Planlanan dosyalar: `people/`; root AI/agent docs; role onboarding/team docs; Git workflow/PR template; validation scripts/CI; shared task/status/worklog.
- Mevcut kontrol noktası: Preflight 0 FAIL/0 WARN; `origin/develop` = `8d10a7a`; `feature/shared-person-ai-history` açıldı. Kişi günlükleri henüz oluşturulmadı.
- Son doğrulama: Yalnız başlangıç preflight/sync ve mevcut hiyerarşi incelemesi yapıldı.
- Sonraki adım: Registry ve kişi klasörlerini oluştur, zorunlu entry formatını bütün AI talimatlarına bağla, CI yapısal/PR-change guard ekle ve doğrula.
- Çakışma kontrolü: Rover Core, AI, Ground Station ve Mechanical görevleri ACTIVE değil.

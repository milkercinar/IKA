# Aktif Görev - Ortak Entegrasyon

Status: DONE

- Son güncelleme: 2026-10-09
- İnsan sorumlu: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas
- Görev kimliği: AI-PERSON-HISTORY-009
- Amaç: Hangi AI kullanılırsa kullanılsın her görevin gerçek insan sahibi için ayrıntılı, kişi-bazlı ve kolay sorgulanabilir faaliyet kaydı üretmesini zorunlu kılmak; teknik workspace hafızasını kişi hafızasıyla tamamlamak.
- Ortak bileşen: `people/` registry/profile/worklog hierarchy, AI başlangıç-bitiş döngüsü, role onboarding, Git/PR/CI guard.
- Planlanan dosyalar: `people/`; root AI/agent docs; role onboarding/team docs; Git workflow/PR template; validation scripts/CI; shared task/status/worklog.
- Mevcut kontrol noktası: Sekiz kayıtlı kimlik (`7 kişi + _unassigned`), ayrı profile/worklog hiyerarşisi, newest-first şablon, alias sorgu aracı, bütün AI/rol/workspace talimatları ve PR zorunluluğu tamamlandı. Uygulama commit'i `137e72f`.
- Son doğrulama: Kişi yapısı/team workflow/ROS/repository/schema validator'ları, beş runtime profili, base+X11 Compose, shell syntax, Python compile ve `git diff --check` geçti. İlker ve Zeynep alias sorguları doğru kişisel dosyalara çözüldü.
- Sonraki adım: Her ekip üyesinin ilk gerçek görevinde ilgili kişisel günlüğe şablonlu kayıt düşmek; yeni kişi eklenirse registry + profile + worklog + onboarding + validator'ı birlikte güncellemek.
- Çakışma kontrolü: Rover Core, AI, Ground Station ve Mechanical görevleri ACTIVE değil.

# Oğuzhan Elmas — AI Faaliyet Günlüğü

Newest-first, append-only-by-entry. Yeni kayıt işaretin hemen altına eklenir.

<!-- AI_WORKLOG_ENTRIES_START -->

## 2026-10-09 10:35 +03 — AI-PERSON-HISTORY-009 — Kişi bazlı AI faaliyet hafızası

- Kayıt durumu: PARTIAL
- İnsan sahibi: Oğuzhan Elmas
- İşi yapan: Oğuzhan Elmas; AI-assisted repository implementation
- Kişinin bu görevdeki rolü: owner / project coordinator
- İstek ve kapsam: Hangi AI ürünü kullanılırsa kullanılsın her işten sonra gerçek insan sahibine ait ayrıntılı ve kolay sorgulanabilir bir kayıt yazılması; İlker, Baran, Zeynep, Ahmet, Sümeyye, Tuna ve Oğuzhan geçmişlerinin birbirine karışmaması; bütün AI giriş belgeleri ve CI tarafından uygulanması.
- Başlangıç durumu: Teknik alan bazlı `ACTIVE_TASK`/`STATUS`/`WORKLOG` kayıtları vardı; fakat ortak workspace kullanan kişilerin ayrı AI faaliyet hafızası, canonical alias registry'si ve PR enforcement yoktu.
- Ayrıntılı yapılanlar: Yedi kişi ve `_unassigned` için profile + personal AI worklog hiyerarşisi kuruldu; alias/rol/onboarding/workspace yolları `people/registry.yaml` içinde canonical hale getirildi; newest-first ayrıntılı kayıt şablonu ve `show_person_history.py` sorgu aracı eklendi. AI araçları ve benzeri araçların başlangıç/bitiş döngüleri; bütün rol onboarding'leri; teknik workspace contract'ları; Git/PR/CI akışı bu kişisel kaydı okumaya ve yazmaya bağlandı. Eski teknik faaliyetler kanıtsız biçimde kişilere mal edilmedi.
- Değiştirilen/oluşturulan dosyalar: `people/` ağacının tamamı; `AGENTS.md`, `AI_CONTEXT.md`, `AI_AGENT_GUIDE.md`, `AI_INSTRUCTIONS.md`, root `README.md`, `DECISIONS.md`, `PROJECT_STATUS.md`; `docs/01_team/`; Git/team setup docs; bütün workspace `CONTRACT_USAGE.md` dosyaları; `.github` workflow/PR template; `interfaces/tests/validate_person_history.py`, `validate_team_workflow.py`; `scripts/show_person_history.py`; shared task/status/worklog.
- Kararlar ve contract etkisi: Yeni accepted ADR kişi bazlı AI hafızasını zorunlu kıldı. ROS 1.1.1, MQTT 1.0.0, topic/frame/message veya Fake/Gazebo/Physical runtime contract'ı değişmedi.
- Doğrulama: 9 geçerli + 2 beklenen-hatalı şema; 19 JSON, 18 YAML, 11 XML, 193 aktif Markdown/163 link; ROS contract; 11 rol workflow; 8 kişi hafızası; beş runtime profili; base ve X11 Compose; shell syntax; geçici cache ile Python compile; `git diff --check` geçti. İlker ve Zeynep alias sorguları doğru kişisel günlüğü açtı.
- Çalıştırılmayanlar: ROS/Gazebo runtime, donanım, web UI ve saha testi çalıştırılmadı; bu iş governance/dokümantasyon/CI kapsamındadır.
- Git teslimi: `feature/shared-person-ai-history`; implementation commit `137e72f`; ilk kayıt commit'i `0983a2d`; `LOCAL_ONLY_NOT_SHARED`. Private GitHub push'u, bu turda açık kullanıcı onayı olmadığı gerekçesiyle güvenlik katmanı tarafından reddedildi. `main` değiştirilmedi.
- Handoff ve bağımlılıklar: Bütün ekip üyeleri ve kullandıkları AI araçları `people/README.md` + registry kuralını uygular. Yeni kişi için registry, profile, worklog, team/onboarding ve validator birlikte güncellenir.
- Açık riskler ve TBD: Sümeyye'nin soyadı TBD. Mevcut geçmişin tamamı kişilere retroaktif atanmadı; yalnız bu standardın kabulünden sonraki doğrulanmış görevler kişisel günlükte yer alır.
- Sonraki adım: Oğuzhan özel GitHub remote'una feature push'u için açık onay verir; CI sonrası branch `origin/develop`a entegre edilir ve sonra her yeni görev aynı kişi-hafızası döngüsünü uygular.

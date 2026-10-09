# Aktif Görev - Rover Core

Status: DONE

- Son güncelleme: 2026-10-09
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; kullanıcı talebiyle
- Görev kimliği: PLAN-MVP-011
- Amaç: Oğuzhan'ın Rover Core ve kaptan işlerini sıralı, küçük ve test edilebilir MVP'lere bölmek; hangi AI açılırsa açılsın nerede kalındığını ve sıradaki işi görebilmesi.
- Ortak bileşen: Kişi hafızası (`people/`), AI başlangıç döngüsü, CI person-history guard.
- Planlanan dosyalar: `people/oguzhan_elmas/{MVP_PLAN,PROFILE,AI_WORKLOG}.md`, `people/registry.yaml`, `people/README.md`, `scripts/mvp_plan.py`, `scripts/show_person_history.py`, `interfaces/tests/validate_person_history.py`, `AGENTS.md`, `AI_CONTEXT.md`, `docs/01_team/ONBOARDING_OGUZHAN.md`, `workspaces/rover_core/{ACTIVE_TASK,STATUS,WORKLOG}.md`, `workspaces/_shared/HANDOFF.md`.
- Mevcut kontrol noktası: MVP planı (R0–R12, H1 GATED, K1–K5) yazıldı; `Current MVP: R1`. `show_person_history.py oguzhan` o anki MVP'yi, sıradakini, açık kaptan işlerini ve son günlüğü gösteriyor. CI plan tutarlılığını denetliyor.
- Son doğrulama: Bütün validatörler geçti; plan denetleyicisi beş bozuk senaryoyu (DONE'a işaretçi, tablo/bölüm sapması, aynı hatta iki IN_PROGRESS, bilinmeyen durum, çift işaretçi) yakaladı.
- Sonraki adım: `R1` — `feature/simulation-r1-description` branch'inde Xacro + TF.
- Çakışma kontrolü: Diğer workspace görevleri ACTIVE değil.

# Zeynep Çakır — Kişi Profili

2026-11-07 sürekli yetki: Ground UI/backend/Fake Rover ve salt okunur sim köprüsü dahil alan içi çalışma, test, yerel ortam ve yeşil CI sonrası `develop` teslimi için Oğuzhan onayı bekleme. Paylaşılan Gateway/ROS/MQTT değişikliğinde etkilenen owner'larla ADR yürüt. [Karar matrisi](../../docs/01_team/DECISION_AUTHORITY.md).

- Person ID: `zeynep_cakir`
- Rol: Ground Station / Backend / IoT / Remote Communication; tek teknik sorumlu
- Teknik alan: `workspaces/ground_station/`
- Onboarding: `docs/01_team/ONBOARDING_ZEYNEP.md`
- Kişisel AI geçmişi: [AI_WORKLOG.md](AI_WORKLOG.md)

Zeynep Ground Station teknik alanının tek sorumlusudur. Zeynep adına yapılan Fake Rover, backend, frontend, MQTT/API veya entegrasyon görevi burada ve Ground Station workspace günlüğünde aynı task ID ile kaydedilir. 2026-10-14 tarihli Baran ile ortak görevlendirme 2026-10-16 kararıyla sona ermiştir; Baran aktif AI/Perception ekibindedir.

Mine-aware core assignment: local-map survey polygon, schema-valid survey command, separate 3D/traversability/survey-state/suspected-hazard/candidate-route layers, progress/health/audit and deterministic Fake Rover scenarios. Zeynep's UI never labels `scanned_no_indication` safe/cleared and never sends raw ROS/DDS or point clouds through MQTT.

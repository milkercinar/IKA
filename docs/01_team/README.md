# 01 - Team and Onboarding

- [team.md](team.md): names, roles and ownership.
- [ONBOARDING_OGUZHAN.md](ONBOARDING_OGUZHAN.md): Rover Core first work.
- [ONBOARDING_AI_PERCEPTION.md](ONBOARDING_AI_PERCEPTION.md): İlker + Baran AI/Perception first work.
- [ONBOARDING_ZEYNEP.md](ONBOARDING_ZEYNEP.md): Zeynep Ground Station; macOS/Remote-SSH path.
- [ONBOARDING_ELECTRICAL_ELECTRONICS.md](ONBOARDING_ELECTRICAL_ELECTRONICS.md): Nisa Koyak electrical/electronics boundary, no-hardware gate and safety records.
- [ONBOARDING_MECHANICAL.md](ONBOARDING_MECHANICAL.md): Ahmet Bağcı-led mechanical team, Sümeyye Sultan Çetinkaya's boundary and BOM/CAD/Gazebo handoff rules.
- [PHYSICAL_INTEGRATION_RESPONSIBILITY_MATRIX.md](PHYSICAL_INTEGRATION_RESPONSIBILITY_MATRIX.md): electrical/mechanical/software/AI/Ground crossings for the service panel and sensor/RF masts; no calendar.
- [ONBOARDING_ADVISOR.md](ONBOARDING_ADVISOR.md): advisor review and decision-record rules.
- [collaboration_and_progress_protocol.md](collaboration_and_progress_protocol.md): task/worklog protocol.
- [../../people/README.md](../../people/README.md): kişi bazlı AI faaliyet hafızası, kimlik çözümleme ve zorunlu kayıt biçimi.

Every role and its AI chat also follows [GIT_WORKFLOW.md](../04_software/GIT_WORKFLOW.md): clean sessions load `origin/develop`, completed work and the actual owner's `people/<person_id>/AI_WORKLOG.md` entry reach `origin/develop`, and only accepted releases move from `develop` to `main`. Each member sets up their computer once with [TEAM_MACHINE_SETUP.md](../04_software/TEAM_MACHINE_SETUP.md) and starts every session with `bash scripts/check_dev_setup.sh`.

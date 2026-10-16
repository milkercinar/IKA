# Worklog - Mechanical

## 2026-10-16 - Future detector mount and CAD handoff boundary

- İnsan sorumlu: Oğuzhan Elmas; ortak mimari sahibi. Gelecek mechanical owner Ahmet Bağcı, contributor Sümeyye.
- Çalışan: Oğuzhan Elmas; kullanıcı talebiyle ortak mimari/dokümantasyon çalışması
- Görev: `MINE-SURVEY-ARCH-013`
- Yapılanlar: V1 için tek logical `ground_detector_link`; future exact detector envelope, mass/CG, mount height, swath, ground clearance, cable route ve serviceability alanları BOM-to-CAD handoff'a eklendi. Generic simulation placeholder üretim CAD'i değildir. Multi-head ancak ölçüm ve ADR ile değerlendirilebilir.
- Contract etkisi: TF adı sabit; exact physical transform accepted CAD/as-built ölçüm olmadan yayımlanamaz.
- Doğrulama: Repository/hardware-state kontrolleri ve generic Xacro testi geçti; CAD, mesh, fabrication veya physical fit-check yapılmadı.
- Sonuç: Requirement handoff; Ahmet/Sümeyye adına CAD yapılmış sayılmaz.
- Sonraki adım: Donanım fazı açılıp accepted component evidence verildiğinde Ahmet'in canonical CAD taskını açmak.

## 2026-10-07 - Mechanical leadership and BOM-to-CAD workflow recorded

- İnsan kararı: Ahmet Bağcı Mechanical Lead; Sümeyye Ahmet'in mekanik ekibinde.
- Çalışan: Ahmet Bağcı; user-requested documentation/architecture update.
- Görev: `MECH-DIGITAL-TWIN-003`
- Başlangıç durumu: Documents named Sümeyye as standalone mechanical owner and incorrectly implied hardware availability; no mechanical workspace or exact BOM-to-CAD handoff existed.
- Yapılanlar: Mechanical team boundary, no-hardware state, selection/BOM gate, CAD handoff, Gazebo behavior/fidelity split and mandatory records documented.
- Teknik uygulama: None; no CAD, mesh, fabrication or physical work attributed to Ahmet/Sümeyye.
- Doğrulama: Hardware/mechanical YAML, active Markdown links and repository validation passed; no CAD, mesh, fabrication, Gazebo component behavior or physical measurement test was run.
- Sonuç: Documentation baseline prepared and validated.
- Sonraki adım: Team formation and exact hardware candidate/BOM work, then Ahmet-owned CAD task.

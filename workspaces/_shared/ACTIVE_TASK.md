# Aktif Görev - Ortak Entegrasyon

Status: ACTIVE

- Son güncelleme: 2026-10-25
- İnsan sorumlu: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas
- Görev kimliği: `PHYSICAL-PLATFORM-ARCH-014`
- Amaç: Oğuzhan'ın 2026-10-25 fiziksel durum bildirimiyle mevcut tank/compute/RC/drive/power parçalarını canonical envantere almak; planlanan anahtarlı kontaktör, koordineli sigorta, dış şarj portu, LiDAR-kamera direği, çift GNSS/RTK anten direği ve ayrı haberleşme çıkışını elektrik-mekanik-yazılım handoff'larıyla tanımlamak; RGB–LiDAR renkli 3B haritanın minimum tek-kamera core sınırını kaydetmek.
- Ortak bileşen: Hardware state/BOM/interfaces; electrical and mechanical architecture/safety; system scope/ADR; role onboarding/profile/workspace handoffs; digital-twin/calibration boundary; validators and person memory.
- Planlanan dosyalar: Root context/status/ADR; `docs/03_hardware/`; electrical/mechanical/safety/test docs; role responsibility matrix; `config/hardware/bom.yaml`; `compatibility/hardware_interfaces.yaml`; relevant AI/Ground/Rover Core docs and workspace records.
- Mevcut kontrol noktası: Canonical docs/configs/ADR/role handoffs and validators implemented; exact labels/revisions/condition remain unverified by design.
- Son doğrulama: Full static suite green: schema, repository, ROS 1.3.0, team/person/partial-hardware, five profiles, Compose base+override, shell/Python syntax and diff check.
- Sonraki adım: Feature commit/push/CI, `origin/develop` integration and closure record.
- Engel: Exact motor/driver/battery/RC receiver/ESP32 revisions; LiDAR/camera/GNSS/detector/network models; electrical ratings; physical dimensions/calibration remain TBD.
- Çakışma kontrolü: Bu Oğuzhan Elmas dokümantasyon/architecture görevinin insan sahibi Oğuzhan'dır; Nisa/Ahmet/Sümeyye Sultan Çetinkaya adına implementation veya test atfedilmez. AI tasks on `origin/develop` are preserved.

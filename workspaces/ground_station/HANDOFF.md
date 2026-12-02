# Handoff - Ground Station

## Açık Teslimler

### 2026-12-02 - Fiziksel Gateway değerleri -> Oğuzhan (Rover Core)

- Status: OPEN_WAITING_ROVER_CORE
- Gönderen: Zeynep Çakır (GS-GATEWAY-ENDPOINT-001, W10)
- Beklenen alıcı: Oğuzhan Elmas
- İstenen eylem veya karar: W11 fiziksel Gateway denemesi için Ground Station'ın `ground_station/gateways/physical.env` dosyasına yazılacak değerler: saha/özel ağda broker host ve port; TLS mi düz mü (TLS ise CA dosyası); Ground Station kullanıcı adı/şifresi (dosyaya yerelde yazılır, commit edilmez); fiziksel `ROVER_ID`; video ADR'ından sonra kamera WHEP adresi. Fiziksel `rover_gateway` `runtime_mode: real` yayınlamalı.
- İlgili API/topic/schema: `ground_station/gateways/README.md`, `docs/07_ground_station/real_hardware_migration.md`, `compatibility/mqtt_contract.yaml` (değişmedi)
- Mevcut doğrulama: EXP_GCS_007 tek bilgisayar provası (TLS + şifreli broker, Fake Rover).
- Kabul ölçütü: `GS_GATEWAY=physical gateway_check.py check` ağ, giriş, rover (`runtime_mode real`) ve video adımlarını geçer; Ground Station kodu değişmez. Hareket komutları elektrik/araç güvenlik kabulüne kadar Ground Station'da kilitli kalır (Dur serbest).
- Sonraki adım: Değerler gelince Zeynep `physical.env`'i doldurur ve ön kontrolü koşturur.

### 2026-10-26 - Backend konumu ve Fake v0.1 -> Zeynep

- 2026-10-29 güncellemesi: Backend kısmı `GS-BACKEND-001` ile başladı (FastAPI + tek RoverTransport, Fake Rover ile Mac'te broker-backed doğrulandı, PR bekliyor). Frontend, survey senaryoları ve Fake -> Gazebo geçiş testi hâlâ açık.
- 2026-11-01 güncellemesi: `GS-BACKEND-001` develop'a birleşti (PR #8, `2af755f`). `GS-FRONTEND-001` ilk ekran v0.2 (`ground_station/frontend/`, React + Vite) Mac'te Fake Rover + backend ile tarayıcıdan doğrulandı, PR bekliyor. Survey senaryoları (`GS-FAKE-002`) kodu ayrı dalda, kayıt/PR bekliyor. Fake -> Gazebo geçiş testi hâlâ açık.

- Status: OPEN_WAITING_ZEYNEP_TASK
- Gönderen: Oğuzhan/Oğuzhan Elmas PR #2 inceleme ve ortak klasör kararı (`GS-PR2-INTEGRATION-017`)
- Beklenen alıcı: Zeynep Çakır ve sonraki AI sohbeti
- İstenen eylem veya karar: FastAPI/backend uygulamasını `ground_station/backend/`, React/equivalent UI'ı `ground_station/frontend/` altında ayrı feature görevleriyle başlat. Tek `RoverTransport` MQTT client kullan; `ros2_ws/src/rover_mock/standalone/` ayrı provider olarak kalır. Her runnable Python app kendi `pyproject.toml` + committed `uv.lock` dosyasını taşır.
- İlgili API/topic/schema: `docs/07_ground_station/GROUND_STATION_API.md`, `docs/10_interfaces_protocols/ROVER_COMMUNICATION_INTERFACE_V1.md`, `compatibility/mqtt_contract.yaml`, `interfaces/schemas/`
- Mevcut doğrulama: Fake Rover v0.1 locked Python 3.10'daki 9 unit/contract testi geçti. Backend/frontend/Gazebo/survey provider parity henüz çalışmadı.
- Kabul ölçütü: Backend Fake -> Gazebo provider geçişinde route/domain/schema kodunu değiştirmez; komut ve state akışı broker-backed testle; local-map/WGS84 ayrımı ve stale/dedupe/retained kuralları testle korunur. Survey/anomaly/route senaryoları ayrıca tamamlanır.
- Sonraki adım: Zeynep kendi `feature/ground-station-*` dalını güncel `origin/develop`tan açıp gerçek implementasyon ve personal worklog kaydını yapar.

### 2026-10-16 - Fake/Gazebo mine-aware survey UI

- 2026-11-07 güncellemesi: `GS-SURVEY-UI-001` ile backend survey route'u ve UI katmanları (poligon, tarama alanı, şerit, plan rota, şüpheli/belirsiz) tamamlandı, Fake Rover ile Mac'te doğrulandı, PR açıldı. Gazebo'ya geçiş için salt okunur köprü `GS-SIM-BRIDGE-001` ayrı dalda; kalan Fake senaryoları (degraded, konum kaybı, gürültü, kopma) açık.
- Status: OPEN_WAITING_ZEYNEP_TASK
- 2026-11-01 güncellemesi: Fake tarafı `GS-FAKE-002` ile başladı (survey_area + 3 deterministik senaryo, Mac'te broker-backed doğrulandı, PR bekliyor). UI katmanları, backend route'u ve kalan senaryolar açık.
- Gönderen: Shared mine-aware architecture
- Beklenen alıcı: Zeynep Çakır
- İstenen eylem veya karar: Local-map polygon command, deterministic Fake scenarios and separate 3D/traversability/survey-state/suspected-hazard/candidate-route layers using MQTT registry 1.1.
- İlgili API/topic/schema: `command/survey_area`, `mission/survey_status`, `perception/ground_anomalies`, `navigation/survey_route`
- Mevcut doğrulama: Schema/example skeleton only; no broker/backend/UI test.
- Kabul ölçütü: Fake provider switch to Gazebo without UI/business schema changes; terminology and negative cases pass.
- Sonraki adım: Zeynep opens `feature/ground-station-survey-*` with exact acceptance criteria.

## Kayıt Şablonu

- Status: OPEN / ACCEPTED / CLOSED / BLOCKED
- Gönderen:
- Beklenen alıcı:
- İstenen eylem veya karar:
- İlgili API/topic/schema:
- Mevcut doğrulama:
- Kabul ölçütü:
- Sonraki adım:

## Kapanan Teslimler

Henüz kayıt yok.

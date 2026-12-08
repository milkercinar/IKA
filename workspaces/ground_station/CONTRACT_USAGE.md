# Ground Station Contract Usage

Ground'ın kendi HTTP route/view model ve salt okunur geliştirme araçları Zeynep'in yetkisindedir; Oğuzhan'dan rutin onay beklenmez. Yeni dış Gateway/ROS/MQTT wire alanı için etkilenen alan sahipleri ADR + contract test paketi hazırlar. [Karar yetkisi ve 2026-11-07 sorularının yanıtları](../../docs/01_team/DECISION_AUTHORITY.md).

[TURAN Ground ürün gereksinimleri](../../docs/07_ground_station/TURAN_GROUND_REQUIREMENTS.md) altı ekranı ve 3B map/video aktarım hedefini tanımlar. Aşağıdaki MQTT listesi **bugün yürürlükteki** contract'tır. Modül durumu, heading ve pause/resume/no-go gibi ek komutlar UI çizimiyle yaratılmaz; ADR, schema/example ve provider parity sonrası eklenir. Backend v0.1/frontend v0.2 ve Fake Rover v0.2 survey provider'ı `develop` üzerindedir (PR #10, `c998a41`); survey backend/UI ve Gazebo geçişi açık. `RoverTransport` seçimi kaynak değiştirir, domain schema'yı değiştirmez.

## Boundary

Physical-provider authority: `docs/03_hardware/CURRENT_HARDWARE_STATE.md`.

Ground Station uses MQTT + HTTP/WebSocket only. It never imports ROS messages, discovers DDS participants or knows ROS node names.

Product code lives in `ground_station/backend/` (FastAPI/domain, one `RoverTransport`, MQTT and WebSocket) and `ground_station/frontend/` (React/equivalent UI). This workspace records tasks only. The separate Fake Rover process stays in `ros2_ws/src/rover_mock/standalone/`. `uv.lock` is committed next to that provider's `pyproject.toml`; backend gets its own lock when it becomes a Python app. `.venv`, `.env` and secrets stay untracked. See `ground_station/README.md`.

Current provider mode is simulation-primary through Fake Rover/Gazebo Gateway. A partial platform is reported present but no accepted physical Gateway/sensor/network stack exists, so Physical remains an unavailable adapter slot until acceptance evidence is recorded.

## Commands

- `rover/{rover_id}/command/navigate`
- `rover/{rover_id}/command/survey_area`
- `rover/{rover_id}/command/stop`
- `rover/{rover_id}/command/return_home`

## Subscriptions

- `rover/{rover_id}/telemetry/pose`
- `rover/{rover_id}/telemetry/status`
- `rover/{rover_id}/telemetry/battery`
- `rover/{rover_id}/perception/detections`
- `rover/{rover_id}/perception/ground_anomalies`
- `rover/{rover_id}/mission/status`
- `rover/{rover_id}/mission/survey_status`
- `rover/{rover_id}/navigation/survey_route`
- `rover/{rover_id}/mapping/cloud` (MQTT 1.2.0, ADR 2026-12-03: thinned live 3D map, qos 0, not retained, ~320 kB every 5 s; the backend keeps only the newest map and serves it on `GET /api/map/live`, never on the WebSocket or in the event log)

`compatibility/mqtt_contract.yaml` is the topic/QoS/retain/schema registry. `interfaces/schemas/` is executable truth and `interfaces/examples/` contains valid fixtures.

Pose v1 requires continuous `local_map` state. WGS84 is reserved/disabled until GNSS quality and georeference policy are accepted; UI/backend models keep coordinate systems explicit and separate.

RTK kalite alanı mevcut v1 pose şemasında yoktur. Kanıtlı kaynak gelene kadar `bilinmiyor` göster; `no_fix/float/fixed` eklemek için Rover Core/Gateway ile ADR ve schema/test hazırlarken Ground UI çalışmasını sürdür. Kısmi kapsama için Fake Rover ve Gazebo aynı semantiği kullanır: `completed` + `partial` + `PARTIAL_UNSCANNED_OR_UNREACHABLE` (2026-12-01, GS-PARITY-LATENCY-001; önceki Fake kodu `PARTIAL_UNREACHABLE_SUBAREA` idi); ulaşılamayan alan ayrı gösterilir, güvenli/temiz ilan edilmez.

`ground_station/tools` altında development-only, salt okunur Gazebo köprüsü bulunabilir: ROS'u Linux sim tarafında tüketir, Ground'a mevcut MQTT/API sınırından veri verir; kalıcı provider veya komut yolu değildir. Gateway hazır olduğunda config/adapter değişimi ve parity testiyle çıkar. ROS `/sensors/lidar/scan`'in seyreltilmiş önizlemesini yalnız lokal/dev HTTP/WebSocket üzerinden deneyebilirsin; kalıcı MQTT topic'i ADR'siz açma. Video MQTT payload'ı değildir; nokta bulutu yalnız ADR 2026-12-03 `mapping/cloud` seyreltilmiş canlı haritası olarak (renksiz) gelir.

Survey polygons are local `map` only. UI keeps colorized 3D/elevation, 2D local/WGS84, traversability, survey evidence, suspected hazards and candidate route as distinct layers. `scanned_no_indication` is never safe/cleared; route classification remains `candidate_hazard_avoiding_route_not_safety_certification`. Video is not an MQTT payload; the only point cloud on MQTT is the thinned, colourless live map `mapping/cloud` (1.2.0). Charge/key/contactor state is displayed only when validated through existing telemetry status, never inferred.

## Adapter Rule

Backend exposes one `RoverTransport`/domain model. Source selection is config only: Fake Rover process, Gazebo Gateway or physical Gateway. UI routes, stores, view models and mission logic never branch on source. `runtime_mode` can be displayed but does not choose schemas.

## Fake Rover

The Fake Rover is a separate broker client that implements the rover side of the exact contract. It validates/deduplicates commands and publishes canonical mission/telemetry/detection/survey/anomaly/route messages, including deterministic degraded/unreachable/replanning scenarios. It does not call frontend internals.

`GS-FAKE-001` v0.1 was the initial partial implementation. `GS-FAKE-002` v0.2 survey/anomaly/route provider code merged to `develop` (PR #10); provider-switch parity and full backend/UI survey still lack acceptance. The rest of the preceding paragraph remains the broader acceptance requirement.

## Memory Update

Every task names Zeynep as the human owner and closes with `ACTIVE_TASK`, `STATUS`, appended `WORKLOG`, applicable `HANDOFF`, plus a newest-first entry in `people/zeynep_cakir/AI_WORKLOG.md`. Include AI tool vs human owner, routes/topics/schemas and files touched, mode tested, validations/not-run tests/failures, unresolved TBD and one next step. After review/test, integrate and push the feature and personal record to `origin/develop` so later macOS/Remote-SSH AI sessions load the same Fake/Gazebo/real contract. Daily work never targets `main`.

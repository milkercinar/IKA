# `sim-v0.1` Sürüm Kontrol Listesi (simülasyon)

Durum: **Aday seçildi: `c78ba95`** (Oğuzhan Elmas, 2026-11-25; ADR "Simülasyon Sürümleri"; kabul kaydı [EXP_RELEASE_002](../../workspaces/rover_core/experiments/EXP_RELEASE_002.md), 18/18). Açık sınır: elle Ground Station gösterimi (madde 5) yapılmadı. **Terfi yapıldı (Oğuzhan Elmas, 2026-11-25):** etiket `sim-v0.1` → `c78ba95`; `main` `7b55017..c78ba95` fast-forward. Sonraki sürüm: [SIM_V0_2_RELEASE_CHECKLIST.md](SIM_V0_2_RELEASE_CHECKLIST.md). Terfi kararı ve `main`'e fast-forward yalnız Oğuzhan'ındır ([GIT_WORKFLOW.md](../04_software/GIT_WORKFLOW.md) "Promotion to main"). Bu liste MVP R12 madde 2'nin ("repro demo/test/parametre ve açık sınırlar `develop` üzerinde kayıtlı; release checklist sonucu ayrı kayıtta") girdisidir.

Kapsam: `SIMULATION_ONLY`. `sim-v0.1` simülasyonda gösterilebilir ilk sürümdür. Fiziksel rover, dedektör başarımı, güvenlik veya temizlik iddiası içermez. Taranmış zemin hiçbir yerde "güvenli / temiz / mayınsız" diye adlandırılmaz ([MINE_AWARE_AREA_SURVEY.md](../00_overview/MINE_AWARE_AREA_SURVEY.md)).

## 1. Aday ve ortam

- [ ] `develop` güncel, çalışma ağacı temiz; aday commit kimliği bu listenin sonuç kaydına yazıldı.
- [ ] Sim imajı (`docker/Dockerfile.sim`, Jammy/Humble/Fortress) adaydan derlendi; `colcon build --symlink-install` hatasız.
- [ ] Sözleşmeler aday commit'tekiyle aynı: ROS contract 1.4.0, MQTT 1.1.0, payload 1.0.0, `survey-policy-v0.1`.

## 2. Statik denetimler (CI ile aynı, `.github/workflows/contracts.yml`)

- [ ] `interfaces/tests/validate_examples.py`, `validate_repository.py`, `validate_ros_contract.py`, `validate_team_workflow.py`, `validate_person_history.py`, `validate_hardware_state.py`
- [ ] Beş çalışma profili `compatibility/validate_runtime_env.sh` ile geçerli; `docker compose ... config --quiet` (temel ve override örneği)

## 3. Birim testleri (sim konteynerinde)

- [ ] `colcon test --packages-skip rover_bringup` + `colcon test-result --verbose`: 0 hata. `rover_bringup`'ın bütün testleri Gazebo launch testidir ve aşağıdaki 4. adımda tek tek koşulur; düz `colcon test` onları da (TIMEOUT 7800 s'ye kadar) başlatır.

## 4. Gazebo senaryo kabulü

Komut (sim konteynerinde, depo kökünden): `IKA_CANDIDATE_COMMIT=<aday sha> bash scripts/run_sim_acceptance.sh all`. Depo konteynere kopyalandıysa (`.git` yok ya da eski) aday commit bu değişkenle verilir; yoksa betik çalışma ağacının `git` HEAD'ini yazar. Testler sırayla koşar, aynı anda tek Gazebo çalışır. Sonuç `~/.ros/ika_acceptance/<zaman>/summary.md` dosyasına yazılır (`IKA_ACCEPTANCE_DIR` ile değiştirilebilir). Toplam süre headless RTF ~0.33'te yaklaşık 2.5 saattir (2026-11-24 koşusu 8 627 s); en uzun parça `test_sim_survey` (~70 dk).

Gateway testleri için broker (yalnız sim konteynerinin ağ alanında, kimlik doğrulamasız; host'ta):
`docker run --rm -d --name ika-mqtt-test --network container:<sim konteyneri> eclipse-mosquitto:2.0.18 mosquitto -c /mosquitto-no-auth.conf`. Broker yoksa bu testler `NOT_RUN` raporlanır ve liste tamamlanmış sayılmaz.

| MVP | Deney | Test | Eşikler | Son kayıtlı sonuç |
|---|---|---|---|---|
| R2–R5 | duman, sensör, sürüş, EKF (EXP_SLAM_002) | `test_sim_smoke`, `test_sim_sensors`, `test_sim_drive`, `test_sim_localization` | test dosyalarında | PASSED |
| R6 | EXP_SLAM_001 | `test_sim_mapping` | 0.20 m / 0.07 rad | PASSED |
| R7 | tazelik kilidi | `test_freshness_interlock` | test dosyasında | PASSED |
| R8 | EXP_NAV_001 | `test_sim_navigation` | test dosyasında | PASSED |
| R15 | EXP_COLOR_001, EXP_SLAM_004 (duruşta harita yönü, GLIM `NAIVE`) | `test_sim_colorized_points` | test dosyasında | 3/3 PASSED; harita yönü 6/6 ≤ 0.0001 rad |
| R11 | algılama açılış kapısı | `test_sim_detections` | test dosyasında | deney kaydında |
| R13 | EXP_SURVEY_001/003 | `test_sim_survey` (engelsiz + üç engel düzeni) | test dosyasında | PASSED (R12 regresyonları) |
| R13 | EXP_SURVEY_004 (bozulmuş dedektör) | `test_sim_survey_faults` | test dosyasında | PASSED |
| R12 | EXP_SURVEY_005 (lokalizasyon kaybı) | `test_sim_survey_localization` | test dosyasında | 3/3 PASSED |
| R12 | EXP_SURVEY_006 (LiDAR kaybı) | `test_sim_survey_lidar` | test dosyasında | 3/3 PASSED |
| R12 | EXP_SURVEY_007 (dedektör sessizliği) | `test_sim_survey_detector_silence` | test dosyasında | 3/3 PASSED |
| R12 | EXP_SURVEY_008 (düşük batarya: uyarıda yeni tarama reddi, kritikte kendi izinden dönüş) | `test_sim_survey_battery` | test dosyasında | 3/3 PASSED |
| R16 | EXP_TERRAIN_002 (zorlu arazi düzlüğü: çukur/hendek/uçurum, giriş 0) | `test_sim_terrain_negative` (`terrain` paketi; `sim-v0.1` kapsamı dışında) | test dosyasında | 3/3 PASSED |
| R14 | EXP_HAZARD_001 | `test_sim_hazard` | test dosyasında | PASSED (R12 regresyonları) |
| R9 | EXP_GATEWAY_001 | `test_sim_gateway_survey` (broker) | test dosyasında | 3/3 PASSED |
| R12 | EXP_GATEWAY_003 (MQTT Durdur) | `test_sim_gateway_stop` (broker) | test dosyasında | 3/3 PASSED |
| R12 | EXP_GCS_001/002 (GS backend uçtan uca: tarama, durdurma, git, eve dön) | `test_sim_ground_station_backend` (broker + `GS_BACKEND_SITE`; suitte değil) | test dosyasında | 6/6 ve 3/3 PASSED |
| R12 | EXP_GATEWAY_002 (broker kesintisi) | `test_sim_gateway_reconnect` (broker + host kesinti düzeneği; suitte değil) | test dosyasında | 3/3 PASSED |

- İlk tam koşu: [EXP_RELEASE_001](../../workspaces/rover_core/experiments/EXP_RELEASE_001.md) (2026-11-24, `e2c1ca1`, 16/16 PASSED). İkinci tam koşu: [EXP_RELEASE_002](../../workspaces/rover_core/experiments/EXP_RELEASE_002.md) (2026-11-24, `1eee0b7`, 18 test: 17 PASSED, `test_sim_mapping` kapanışında `ros_gz` köprüsü çökmesi; ölçütler geçti, yinelemede 3/3; suit dışı GS backend ve broker kesintisi testleri de geçti). Bunlar aday seçimi değildir.
- [ ] `summary.md`'de bütün satırlar `PASSED`. Tek bir `FAILED` adayı düşürür; düzeltme yeni feature dalıyla `develop`'a gelir, aday yeniden seçilir.
- [ ] `test_sim_gateway_reconnect` ayrıca koşuldu. Host'taki düzenek test `/tmp/ika_broker_outage.request` yazınca broker'ı `docker stop -t 1` ile durdurur, 20 s bekler, `docker start` ile başlatır ve `/tmp/ika_broker_outage.done` yazar. Broker `--rm` olmadan başlatılır (test docstring'i).
- [ ] Eşikler testlerde koşudan önce sabittir; sürüm adayı için değiştirilmez. Değişiklik gerekirse gerekçesiyle deney kaydına yazılır.

## 5. Uçtan uca gösterim (elle, Ground Station ile)

- [ ] Otomatik ön kontrol (tarayıcısız): `GS_BACKEND_SITE=<backend bağımlılıkları> bash scripts/run_sim_acceptance.sh test_sim_ground_station_backend` (EXP_GCS_001/002, 2026-11-24 PASSED). Zeynep'in değişmemiş backend'i HTTP ile sürülür: tarama, belirti, olay kaydı, durdurma, git, eve dön. Elle gösterimin yerini tutmaz.
- [ ] [SIM_MANUAL_CHECKLIST.md](SIM_MANUAL_CHECKLIST.md) ve UI → backend → MQTT → Gateway → ROS 2/Gazebo → telemetri → UI akışı ([simulation_test_plan.md](simulation_test_plan.md)). Zeynep'in Ground Station'ı ile alan seçimi, tarama, belirti, durdurma; ekran kaydı ya da gözlem notu.

## 6. Kayıt ve açık sınırlar

- [ ] `PROJECT_STATUS.md` açık engelleri ve TBD'leri listeler. Bilinen açıklar:
  - fiziksel donanım ve fiziksel hareket kapısı kapalı;
  - düşük batarya politikası (eşik/eylem) sahip kararı bekliyor;
  - B4 AI anomali düğümü yok; R14 `BLOCKED`, geçici deterministik üretici etiketli;
  - kimlikli/TLS broker yok;
  - Fake Rover eşitliği için Zeynep handoff'ları açık;
  - tespit düğümü açılışı (İlker'in (a)/(c) soruları) bekliyor.
- [ ] Rover Core `WORKLOG`/`STATUS`, `_shared/HANDOFF.md` ve Oğuzhan'ın `AI_WORKLOG.md`'si aday commit'i ve `summary.md` sonucunu anar.
- [ ] Gizli bilgi, yerel `.env`, derleme çıktısı ya da incelenmemiş ikili dosya yok.
- [x] Oğuzhan terfi kararını verir ve `develop` commit'ini `main`'e fast-forward eder (2026-11-25). 2026-11-25'ten itibaren Oğuzhan bu adımı, kontrol listesi geçtikten sonra ekibin da yapmasına izin verdi ("bu adımları sen de yapabilirsin").

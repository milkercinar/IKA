# EXP_RELEASE_004 — `sim-v0.3` kontrol listesi: engebeli arazi + dağ, tam kabul

## Deney Başlığı

[SIM_V0_3_RELEASE_CHECKLIST.md](../../../docs/11_testing/SIM_V0_3_RELEASE_CHECKLIST.md).

- Kapsam (ADR 2026-11-25 "Simülasyon Sürümleri", Oğuzhan): `sim-v0.3` = `sim-v0.2` + dağ parkuru (EXP_TERRAIN_004).
- Teknik kararlar: ADR 2026-11-29 "R16 Dağ".
- Yetki: Oğuzhan, liste geçince Oğuzhan Elmas'ın sormadan terfi etmesini istedi ("eğer olduğuna inandığın zaman v0.2 yi de v0.3ü de bana sormadan çıkar").

## Hipotez

Eşikler test dosyalarında koşudan önce sabittir. Beklentiler:

- tam kabul (`all`, dağ dahil) bütün satırlar `PASSED`;
- terrain, LiDAR kaybı ve eşleme 3'er tekrar.

## Ortam

Gazebo

- Experiment ID: EXP_RELEASE_004
- Tarih/saat: 2026-11-29 20:52 – 2026-11-30 01:34 (yerel)
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch:
  - rover kodu `4586fa2` (`feature/r16-slopes-wip`);
  - konteynere `git archive` ile kopyalandı, `IKA_CANDIDATE_COMMIT=4586fa2`;
  - sonra yalnız belgeler ve `develop` birleştirmesi (Zeynep'in belge kayıtları; kod yok).
- Container image / config: `ika-r8` (`ika-dev-sim`), `colcon build --symlink-install`; broker `eclipse-mosquitto:2.0.18`, kimlik doğrulamasız, `ika-r8` ağında.
- World/environment: headless; `ika_survey_field` ve `rough_terrain_v0.5`.

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Simülasyon: Gazebo Fortress, ROS 2 Humble, GLIM 1.2.2, Nav2.

## Sonuçlar

Tam kabul (`run_sim_acceptance.sh all`, 20:52–23:50, `summary.md` `/tmp/v03acc/20261129T175225Z/`): 22 testten 21'i PASSED.

- FAILED: `test_sim_survey_lidar`, `setUpClass`'ta "no survey_area server".
- Neden: `survey_manager` açılışta CycloneDDS katılımcısı kuramadı (`rmw_create_node: failed to create domain`). Ölçüt değil, altyapı. Aynı imza aynı gün iki kez, bir önceki koşunun arta kalan süreçleri varken görüldü (EXP_TERRAIN_004).
- Tam paketteki ölçümler:
  - dağ: zirve 0.31 m, dönüş 0.15 m;
  - çukur/hendek: yerelleşme 0.08–0.22 m;
  - eğim: dönüş 0.19 m;
  - eşleme: recall 1.000 (19/19), precision 0.999.

Sayılan tekrarlar (her koşudan önce konteyner yeniden başlatıldı; aynı kod):

| Test | Sonuç |
| --- | --- |
| `test_sim_survey_lidar` (EXP_SURVEY_006) | 3/3 PASSED |
| `test_sim_mapping` (EXP_SLAM_001) | 3/3 PASSED (tam paket + 2) |
| `test_sim_terrain_negative` (EXP_TERRAIN_002) | 3/3 PASSED (tam paket + 2) |
| `test_sim_terrain_slopes` (EXP_TERRAIN_003) | 3/3 PASSED (tam paket + 2) |
| `test_sim_terrain_mountain` (EXP_TERRAIN_004) | 3/3 PASSED (tam paket + 2); geliştirme koşuları w5h m1–m3 de 3/3 |

Diğer denetimler:

- Birim testleri (`colcon test --packages-skip rover_bringup rover_interfaces`): 308 test, 0 hata, 0 başarısız, 2 atlanan. `rover_interfaces` konteynerdeki eski sembolik bağsız derlemeyle çakıştığı için atlandı; paket `sim-v0.2`'den beri değişmedi.
- Yerel CI doğrulayıcıları: `validate_examples`, `validate_repository`, `validate_ros_contract`, `validate_team_workflow`, `validate_hardware_state`, `validate_person_history`.
- Beş çalışma profili ve iki compose yapılandırması geçti.
- `test_sim_gateway_reconnect` ve `test_sim_ground_station_backend` koşulmadı. `rover_gateway`, `ground_station` ve `compatibility` `sim-v0.2`'den beri değişmedi.

## Yorum

`sim-v0.3` kontrol listesinin 1. ve 2. bölümleri geçti. Dağ parkurunu açan değişiklikler (ADR 2026-11-29):

- arazi göreli GLIM zemin seyreltmesi;
- başlangıca sabit `map`: GLIM'in ilk pozu rastgele ±1.6–1.8° yönle başlıyordu, bütün harita dönüktü;
- karma poz kaynağı;
- köprü yükseklik takibi, hız sınırı ve yeniden kilitlenme kuralları;
- 18° ve eğim halesi;
- dünya v0.5 batı nesne şeridi.

Açık sınırlar kontrol listesinde.

## Karar

`sim-v0.3` terfi edilir (Oğuzhan'ın 2026-11-25 yetkisiyle): bu listeyi işaretleyen `develop` commit'i `main`'e fast-forward, etiket `sim-v0.3`.

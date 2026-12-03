# EXP_RELEASE_003 — `sim-v0.2` kontrol listesi: engebeli arazi (çukur/hendek/uçurum + eğimler) tam kabul

## Deney Başlığı

[SIM_V0_2_RELEASE_CHECKLIST.md](../../../docs/11_testing/SIM_V0_2_RELEASE_CHECKLIST.md). Kapsam ADR 2026-11-25 "Simülasyon Sürümleri" (Oğuzhan): `sim-v0.2` = `sim-v0.1` + R16 negatif engeller (EXP_TERRAIN_002) + eğimler (EXP_TERRAIN_003); dağ `sim-v0.3`'te. Oğuzhan, liste geçince Oğuzhan Elmas'ın sormadan terfi etmesini istedi.

## Hipotez

Eşikler test dosyalarında koşudan önce sabittir. Beklenti: düz alan suiti + `terrain` (negatif + eğim) bütün satırlar `PASSED`. Terrain, LiDAR kaybı ve eşleme 3'er tekrar.

## Ortam

Gazebo

- Experiment ID: EXP_RELEASE_003
- Tarih/saat: 2026-11-25 16:03–21:07 (konteyner saati)
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch: rover kodu `53c49c8` (`feature/r16-slopes-wip`); teste özel kapanış yardımcısı sonradan (aşağıda). Konteynere tar ile kopyalandı; `IKA_CANDIDATE_COMMIT=r16-v02-candidate`.
- Container image / config: `ika-r8` (`ika-dev-sim`), `colcon build --symlink-install`; broker `eclipse-mosquitto:2.0.18`, kimlik doğrulamasız.
- World/environment: headless, izole partition; `ika_survey_field` ve `rough_terrain` v0.3.

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Simülasyon: Gazebo Fortress, ROS 2 Humble, GLIM 1.2.2, Nav2.

## Sonuçlar

Sayılan koşular (aynı kod):

| Test | Sonuç |
| --- | --- |
| `test_sim_survey_lidar` (EXP_SURVEY_006) | 3/3 PASSED |
| `test_sim_terrain_slopes` (EXP_TERRAIN_003) | 3/3 PASSED (a 0.24–0.25 m, b 0.20–0.28 m; c en yüksek z 0.00; d platforma çıkmadı) |
| `test_sim_terrain_negative` (EXP_TERRAIN_002) | 3/3 PASSED (giriş 0, düşme 0; en yakın 1.17–1.25 m çukur, 1.00–1.04 m hendek) |
| `test_sim_mapping` (EXP_SLAM_001) | 3/3 PASSED (recall 0.821 / 0.857 / 0.857) |

Tam kabul (`run_sim_acceptance.sh all`, 17:59–20:56, `summary.md` `/tmp/r16acc_all3/20261125T145902Z/`): 21 testten 19 PASSED. FAILED: `test_sim_navigation` ve `test_sim_detections`. İkisinde de bütün ölçütler geçti; yalnız kapanış denetimi düştü.

- Neden: `ros_gz_bridge` `parameter_bridge` SIGINT sonrası kendi kapanışında `free(): corrupted unsorted chunks` ile −6. Upstream ikili; 2026-11-24/25 günlüklerinde 344 kapanışta 4 kez, hep aynı imza, R16 değişikliklerinden önce de var.
- Düzeltme (yalnız test): `rover_bringup/test/shutdown_checks.py`. Yalnız bu süreç, yalnız −6, yalnız kendi çıktısında SIGINT işleyicisi + `free(): corrupted` varsa hoş görülür ve loga yazılır. Başka her çökme testi düşürür. Önceden aynı türde `collision_monitor` (−11) ve `behavior_server`/`bt_navigator` (−6) istisnaları vardı.
- Yeniden koşu (bu yardımcıyla): `test_sim_navigation` 3/3, `test_sim_detections` 3/3, `test_sim_smoke` 1/1 PASSED; istisna hiç tetiklenmedi.

Teslim öncesi `origin/develop`'a 21 commit gelmişti (İlker/Baran: `ai/` deneyleri, belgeler; ROS tarafında yalnız `rover_gateway/detections.py`'de `bool` boyut reddi, bir satır, ve testi). Birleştirme çakışmasız. Birleşik adayda:
- `rover_gateway` birim 53/53;
- `test_sim_gateway_detections` (EXP_GATEWAY_004, broker) 3/3: 300 mesaj, 5.00 Hz, geçersiz 0;
- yerel CI doğrulayıcıları 6/6.

## Yorum

- `sim-v0.2` kontrol listesinin 2. bölümü (terrain 3'er tekrar) ve düz alan suiti geçti. Rover kodu tam kabuldekiyle aynı; sonraki değişiklik yalnız test kapanış denetimi ve dağ testinin tanı satırlarıdır.
- Açık sınırlar kontrol listesinde: dağ (`sim-v0.3`), merdiven, eğim bekçisinin sim senaryo testi, elle Ground Station gösterimi.

## Karar

`sim-v0.2` terfi edilir (Oğuzhan'ın 2026-11-25 yetkisiyle): `develop`'taki aday commit `main`'e fast-forward, etiket `sim-v0.2`.

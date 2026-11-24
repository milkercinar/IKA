# Aktif Görev - Rover Core

Status: IN_PROGRESS (R12 düşük batarya politikası; `origin/develop`a teslimde)

- Son güncelleme: 2026-11-24
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın kararıyla ("C, ama A daki uyarı da olsun"; "tamamdır hadi devam et")
- Görev kimliği: `R12-LOW-BATTERY-054` (önceki `R11-PERCEPTION-BRINGUP-053`, `origin/develop` `694b17c`)
- Branch: `feature/r12-low-battery`
- Amaç: Düşük batarya davranışını simülasyonda uygulamak: %20 uyarıda yeni tarama reddi (süren tarama devam), %10 kritikte tarama durur ve araç kendi izinden tarama başlangıcına döner.
- Ortak bileşen: `rover_survey` (`survey_node.py`, `survey_simulation.yaml` `battery:`), `rover_vehicle` (`battery_percentage` test kancası), `rover_gateway` (başarısız taramada düğüm kodu), `rover_bringup` (`test_sim_survey_battery.py`, kabul betiği), DECISIONS ADR. ROS/MQTT sözleşmesi değişmedi.
- Mevcut kontrol noktası: EXP_SURVEY_008 3/3 PASSED; survey+gateway regresyonu 9/9; `rover_survey` 88, `rover_vehicle` 28, `rover_gateway` 43 birim testi geçti.
- Son doğrulama: doğrulayıcılar ve yerel CI (teslim öncesi).
- Sahip incelemesi / kararlar açık: `sim-v0.1` aday commit ve terfi; gerçek batarya eşikleri (TBD); Fake Rover batarya eşitliği ve kusur düzeltmesi (Zeynep); İlker'in `ai-models-v1` yüklemesi, çeviri PR'ı ve imaj derlemesi; host saati.
- Sonraki adım: `sim-v0.1` aday commit için tam kabul koşusu (`run_sim_acceptance.sh all`).
- Çakışma kontrolü: `origin/develop` commit öncesi yeniden kontrol edildi (aşağıdaki teslim).

# Aktif Görev - Rover Core

Status: IN_PROGRESS (R12 ilk dilim: Gateway retained tazeliği, broker yeniden bağlanma, operatör durdurması; `origin/develop`a teslimde)

- Son güncelleme: 2026-11-23
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın talebiyle ("Ben gelene kadar durma, testler yap projeyi ilerlet ... Benim onayımı almana gerek yok"; "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış")
- Görev kimliği: `R12-GATEWAY-RECONNECT-046` (önceki `R15-COLOR-BRINGUP-045`)
- Branch: `feature/r12-gateway-reconnect`
- Amaç: MQTT tarafındaki hata senaryolarında (broker kesintisi, operatör durdurması) Ground Station'ın operatör müdahalesi olmadan doğru ve taze durumu görmesi.
- Ortak bileşen: `rover_gateway` (`telemetry_node.py`, `contract.py`, testler), `rover_bringup` (yeni `test_sim_gateway_reconnect.py`, `test_sim_gateway_stop.py`). Fake Rover (Zeynep) değişmedi; eşitlik önerisi handoff'ta.
- Mevcut kontrol noktası: EXP_GATEWAY_002 3/3 (R12 öncesi Gateway karşılaştırması geçmedi); EXP_GATEWAY_003 3/3 (durdurma düzeltmesinden sonra); son kodla EXP_GATEWAY_002 ve EXP_GATEWAY_001 regresyonu.
- Son doğrulama: `rover_gateway` 40 birim testi 3 tekrar; Gazebo yukarıda; doğrulayıcılar ve yerel CI (teslim öncesi).
- Sahip incelemesi / kararlar açık: düşük batarya politikası (eşik/eylem); İlker'in (a) tespit konteyneri, (c) model dağıtımı; R13/R14 sahip incelemeleri.
- Sonraki adım: R12 lokalizasyon/sensör kaybı senaryoları (simülasyon).
- Çakışma kontrolü: `origin/develop` commit öncesi yeniden kontrol edildi (aşağıdaki teslim).

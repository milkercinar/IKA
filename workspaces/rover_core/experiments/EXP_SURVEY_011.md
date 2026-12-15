# EXP_SURVEY_011 — tanı: tarama ara geçişte hücreleri "dedektör menzili dışı" sayıp bırakıyor mu (yalnız tanı)

Ön kayıt: 2026-12-15 17:43 (veriden önce). Yapan: Oğuzhan Elmas; insan sahibi: Oğuzhan Elmas. `SIMULATION_ONLY`.

## Soru

NAT_025'in (`032f531`) B aşamasında `test_sim_survey` direk ve küçük kutu senaryolarında düştü: erişilebilir alan 3,92 / 3,24 m² (önceki koşular 5,5–6,7), 1. delik geçişinde erişilemez hücre 99 / 115 (v0.6: 50 / 86). Görev sonu haritası bozuk değil (EXP_TERRAIN_NAT_025 "Ek inceleme"). İki açıklama var:

1. İkinci derece yüzey, harita oluşurken geçici sahte engel üretiyor; tarama bu anda hücreleri erişilemez sayıyor.
2. Adaydan bağımsız tarama değişkenliği (aynı küçülme `diag020` 3. koşuda aday olmadan görüldü).

## Yöntem

- `test_sim_survey` ×3 `032f531` (aday) ve ×3 `ed13e2a` (adayın tabanı, düzlem). Her koşuda `SURVEY_DEBUG_DIR` açık: her delik geçişinde tarama ızgarası, erişilemez hücreler ve ölümcül harita dökülür.
- Betik: `~/ika_r18_runs/surv011/run.sh`; kuyruk `~/ika_r18_runs/v06/chain7.sh` (`chain6` bitince, NAT_024'ten sonra).
- Ortam: `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo.

## Ölçülecekler (bilgi; benimseme kararı yok)

- Direk ve küçük kutu: erişilebilir alan, 1./2. geçiş erişilemez hücre sayısı, açık bilinmeyen hücre (testin ölçüsü).
- Erişilemez hücrelerin çevresinde (1,2 m) geçiş anındaki ölümcül hücre sayısı ve görev sonu haritasıyla farkı.
- Okuma kuralı: açıklama 1 için aday koşularında geçiş anı ölümcül hücre fazlası tabandan belirgin (≥ 2 kat) ve görev sonunda kaybolmalı. İkisi benzerse açıklama 2 kabul edilir ve tarama tarafında ayrı bir düzeltme deneyi açılır.

## Karar

Bu deney kod almaz, eşik değiştirmez. Sonuç yalnız bir sonraki aday deneyinin (zemin ya da tarama) tasarımını yönlendirir.

## Sonuç

(koşudan sonra)

# Aktif Görev - Rover Core

Status: IN_PROGRESS (R11/R15 algılama kararlarının uygulanması; `origin/develop`a teslimde)

- Son güncelleme: 2026-11-24
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın talebiyle ("ama önce ilkerin sorularını çözelim"; "tamam, önerdiğin gibi yapalım. hadi")
- Görev kimliği: `R11-PERCEPTION-BRINGUP-053` (önceki `R12-GCS-PARITY-052`, `origin/develop` `eedff14`)
- Branch: `feature/r11-perception-bringup`
- Amaç: İlker'in algılama sorularını karara bağlayıp Rover Core tarafını uygulamak: `detections` argümanı, sim imajında onnxruntime, ön sürüm kuralı, R11 iş bölümü.
- Ortak bileşen: `rover_bringup` (`sim.launch.py`, `test_sim_detections.py`), `docker/Dockerfile.sim`, `docs/04_software`, `workspaces/ai_perception/HANDOFF.md` (yanıt). `rover_perception`/`ai/` değişmedi.
- Mevcut kontrol noktası: `test_sim_detections` PASSED (onnxruntime yok yolu); imaj derlemesi bu makinede DOĞRULANAMADI (host saati geride: apt "Release file ... not valid yet"; dünkü TLS hatasıyla aynı kök neden; katman `Dockerfile.ai`daki çalışan kurulumla aynı).
- Son doğrulama: doğrulayıcılar ve yerel CI (teslim öncesi).
- Sahip incelemesi / kararlar açık: düşük batarya (karar: C + A'nın uyarısı; uygulama sırada); `sim-v0.1` aday commit ve terfi; Fake Rover düzeltmeleri (Zeynep); İlker'in uygulamaları.
- Sonraki adım: düşük batarya politikası (C + A'nın uyarısı) için seçenek ayrıntısı ve uygulama.
- Çakışma kontrolü: `origin/develop` commit öncesi yeniden kontrol edildi (aşağıdaki teslim).

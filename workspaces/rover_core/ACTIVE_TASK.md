# Aktif Görev - Rover Core

Status: IN_PROGRESS (R15 renkli bulut kanonik açılışta, `origin/develop`a teslimde; R9 DONE `650801f`; sırada R12 broker yeniden bağlanma ve retained tazeliği)

- Son güncelleme: 2026-11-23
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın talebiyle ("Ben gelene kadar durma, testler yap projeyi ilerlet ... Benim onayımı almana gerek yok"; "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış")
- Görev kimliği: `R15-COLOR-BRINGUP-045` (önceki `R9-GATEWAY-044`)
- Branch: `feature/r15-colorized-bringup`
- Amaç: İlker'in ön kamera RGB-LiDAR renklendiricisini tek komutluk simülasyona almak (`sim.launch.py colorized_points:=true`) ve entegrasyonu ölçmek.
- Ortak bileşen: `rover_bringup` (`sim.launch.py`, yeni `test_sim_colorized_points.py`); `rover_perception` değişmedi (İlker).
- Mevcut kontrol noktası: EXP_COLOR_001 deneme 1 geçmedi (`--symlink-install` ile düğüm modülü bulunamıyor); açılışta kapsamlı `PYTHONPATH` revizyonu; deneme 2 3/3 PASSED.
- Son doğrulama: EXP_COLOR_001 r15d1–3; doğrulayıcılar ve yerel CI adımları (teslim öncesi).
- Sahip incelemesi / kararlar açık: İlker'in handoff'u (a) tespit düğümü konteyneri, (c) model dağıtımı (`ai-models-v1` pre-release) Oğuzhan'ın kararı; R13/R14 sahip incelemeleri sürüyor.
- Sonraki adım: R12 dalı (`feature/r12-gateway-reconnect`): Gateway retained görev durumunu tazelik sınırı içinde yeniler ve broker yeniden bağlanınca geri yükler; birim + Gazebo broker yeniden başlatma testi.
- Çakışma kontrolü: `origin/develop` commit öncesi yeniden kontrol edildi (aşağıdaki teslim).

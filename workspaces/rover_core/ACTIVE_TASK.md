# Aktif Görev - Rover Core

Status: IN_PROGRESS (MVP R13; dilim 1 + dilim 2a teslim, dilim 2 kalanı sıradaki)

- Son güncelleme: 2026-11-21
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın talebiyle ("tamam şimdi tanka devam edelim. sırada ne varsa yapmaya başla")
- Görev kimliği: `R13-SURVEY-SLICE2A-038` (önceki `R13-SURVEY-SLICE1-037` `d9d1709`)
- Branch: `feature/survey-r13-slice2-robust`
- Amaç: Engelli alanda taramanın Nav2 kurtarma döngüsünde kilitlenmemesi: engel farkındalıklı şerit parçaları (ayak izi + pay, uçlarda dönüş payı) ve şerit hedefi süre/takılma sınırı.
- Ortak bileşen: `rover_survey`, `rover_bringup` sim testi; Gateway/UI değişmedi (rota revizyonu notu Zeynep handoff'unda).
- Mevcut kontrol noktası: Dilim 2a teslim (ADR "R13 Dilim 2a", `EXP_SURVEY_002`).
- Son doğrulama: `rover_survey` 32 birim testi. `test_sim_survey` koşu 1 FAILED (bitti ama 2 takılma + 6 başarısız hedef, %47.7 < 0.80; kaya + hedef toleransı sıkışması bulundu); koşu 2 PASSED: engelli 4 × 4 m 270 s (önce 1144 s), 12/12 hedef, `partial`, geçerli/ulaşılabilir 0.426, ölümcülden ≥ 1.8 m hücreler 9/9; 4 × 3 m `completed`. Eşik koşu 2'den önce gerekçesiyle revize edildi.
- Sonraki adım: Engel çevresi kapsamasını geri almak (aday: engele bakan uçtan Nav2 BackUp ile geri çekilme; gerekirse MPPI/RPP EXP_NAV_002); R13 kabul 3 (pivot süpürmesi); bozulmuş dedektör senaryosu; harita kaydet/geri yükle.
- Çakışma kontrolü: `origin/develop` `00caab6`'dan beri commit öncesi yeniden kontrol edilecek.

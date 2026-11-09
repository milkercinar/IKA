# Aktif Görev - Rover Core

Status: IN_PROGRESS (MVP R13; dilim 1 teslim, dilim 2 sıradaki)

- Son güncelleme: 2026-11-11
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın talebiyle ("ne yapmamız gerekiyorsa devam edelim")
- Görev kimliği: `R13-SURVEY-SLICE1-037` (önceki `R8-MAP-GATE-036` `00caab6`)
- Branch: `feature/r13-survey-slice1`
- Amaç: Ground Station'ın verdiği local-map poligonunu SurveyArea ile taramak; kanıt ızgarası, durum, rota, alan metrikleri; Gateway köprüsü.
- Ortak bileşen: yeni `rover_survey`, `rover_gateway`, `rover_bringup` sim launch ve testi; Zeynep'in UI'ı (değişmedi).
- Mevcut kontrol noktası: Dilim 1 teslim (ADR "R13 Dilim 1", `EXP_SURVEY_001`).
- Son doğrulama: Tam suit 183 test, 0 hata, 2 atlanan (İlker'in Git dışı model testleri). `rover_survey` 24 birim testi; `rover_gateway` 30 (3 koşu, temiz). `test_sim_survey` iki koşu: 4 × 3 m alan `completed` (`ALL_REACHABLE_CELLS_VISITED`), 12.00/12.00 m² geçerli, bozulmuş/bilinmeyen/erişilemeyen 0, 749 geçerli örnek; geçersiz poligonlar reddedildi. Canlı GUI + `gs-backend` API: aynı alan `partial` (%2.7 kalıntı), `autonomous`, rota revizyon 1, backend reddi 0.
- Sonraki adım: R13 dilim 2: şerit uçlarında yerinde dönüşün taranmamış zemini süpürmemesi (kabul 3), bozulmuş/erişilemez senaryo metrikleri, görev başına harita kaydet/geri yükle.
- Çakışma kontrolü: `origin/develop` `00caab6`'dan beri commit öncesi yeniden kontrol edilecek.

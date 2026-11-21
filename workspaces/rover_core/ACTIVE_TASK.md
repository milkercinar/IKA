# Aktif Görev - Rover Core

Status: IN_PROGRESS (MVP R13; dilim 1, 2a ve 2b teslim; kalan: kabul 3 azaltma, bozulmuş senaryo, harita kaydet/geri yükle)

- Son güncelleme: 2026-11-22
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın talebiyle ("partialden daha fazla olsun istiyorum", "tamam napmamız gerekiyorsa yap", "sabaha kadar çalış ... en iyi hale getir")
- Görev kimliği: `R13-SURVEY-SLICE2B-040` (önceki `RESEARCH-BEST-PRACTICE-039` `33a7f6b`)
- Branch: `feature/survey-r13-slice2b-complete`
- Amaç: Engelli alanda taramanın `completed` bitmesi: tamamlanma tanımı (erişilemez nedenleri ayrı), boşluk kapatma turu, taranmış izde geri çekilen yoklamalar, Nav2/araç uyumu (paletli ölçümler).
- Ortak bileşen: `rover_survey`, `rover_navigation` (Nav2 ayarları, davranış ağaçları), `rover_vehicle` (yerinde dönüş ölü bölge telafisi), `rover_bringup` sim testi; Gateway/UI değişmedi (Zeynep handoff notu).
- Mevcut kontrol noktası: Dilim 2b teslim (ADR "R13 Dilim 2b", `EXP_SURVEY_003` deneme 14).
- Son doğrulama: `EXP_SURVEY_003` deneme 14 **3/3 PASSED** (her tekrar 6/6 + kapanış, EXIT 0): 9/9 engelli tarama `completed`, ulaşılabilir alanın ≥ %99.1'i geçerli tarandı, route-unreachable / başarısız hedef / geri çekilme reddi 0, engelden > 1.2 m bilinmeyen 0. R8 regresyonu: `test_sim_navigation` 4/4 (hata 0.24 m, kutuya 1.04 m), `test_freshness_interlock` 3/3. Gazebo dışı 152 test, 0 hata, 2 atlanan. Doğrulayıcılar 6/6.
- Sonraki adım: R13 kabul 3 azaltma (gövde taranmamış zeminde: 12 taramanın 9'unda 0, en çok 0.24 m²; manevra bağlamı günlüğü hazır), tarama süresi verimliliği (büyük kutu ~26–29 dk), bozulmuş dedektör senaryosu, harita kaydet/geri yükle; sonra R14.
- Çakışma kontrolü: `origin/develop` `00caab6`'dan beri commit öncesi yeniden kontrol edilecek.

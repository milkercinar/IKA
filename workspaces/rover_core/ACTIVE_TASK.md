# Aktif Görev - Rover Core

Status: IN_PROGRESS (MVP R13; dilim 1, 2a, 2b, 2c teslim; 2d doğrulamada; kalan: harita kaydet/geri yükle)

- Son güncelleme: 2026-11-22
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın talebiyle ("sabaha kadar çalış ... en iyi hale getir")
- Görev kimliği: `R13-SURVEY-SLICE2C-041` (önceki `R13-SURVEY-SLICE2B-040` `9c27f95`); sıradaki `R13-SURVEY-SLICE2D-042` (`feature/survey-r13-slice2d-lane-turns`, push'lu)
- Branch: `feature/survey-r13-slice2c-degraded`
- Amaç: Bozulmuş kanıtın yeniden taranması, dedektör geçersizken aracın tutulması, boşluk turu dönüşlerinin taranmış zeminde yapılması.
- Ortak bileşen: `rover_survey`, `rover_simulation` (sentetik dedektör `force_degraded` test kancası), `rover_bringup` arıza testi; Gateway/UI değişmedi.
- Mevcut kontrol noktası: Dilim 2c teslim (ADR "R13 Dilim 2c", EXP_SURVEY_004 3/3, engelli regresyon 3/3).
- Son doğrulama: EXP_SURVEY_004 3/3 PASSED; EXP_SURVEY_003 testi dilim 2c koduyla 3/3 PASSED (9/9 `completed`); Gazebo dışı testler (aşağıdaki WORKLOG); doğrulayıcılar.
- Sonraki adım: Dilim 2d doğrulaması (şerit uçları poligon dışında dönüş + erim dışı her tur yeniden; EXP_SURVEY_003 + EXP_SURVEY_004 3'er tekrar), sonra R13 kapanış kararı ve R14.
- Çakışma kontrolü: `origin/develop` `00caab6`'dan beri commit öncesi yeniden kontrol edilecek.

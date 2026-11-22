# Aktif Görev - Rover Core

Status: IN_PROGRESS (MVP R13; dilim 1, 2a, 2b, 2c, 2d teslim; kalan: harita kaydet/geri yükle; R14 dilim 1 `feature/hazard-r14-keepout` Gazebo kabulünde)

- Son güncelleme: 2026-11-22
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın talebiyle ("sabaha kadar çalış ... en iyi hale getir", "en doğru düzeltmeleri ve geliştirmeleri alacaksak öyle ilerleyelim")
- Görev kimliği: `R13-SURVEY-SLICE2D-042` (önceki `R13-SURVEY-SLICE2C-041` `5489e65`); sıradaki `R14-HAZARD-SLICE1-043` (`feature/hazard-r14-keepout`, push'lu)
- Branch: `feature/survey-r13-slice2d-lane-turns`
- Amaç: Şerit ucu yerinde dönüşlerinin poligon içindeki taranmamış zemini süpürmemesi (R13 kabul 3); "erim dışı" sınıflamasının her boşluk turunda yeniden yapılması.
- Ortak bileşen: `rover_survey`; Gateway/UI değişmedi.
- Mevcut kontrol noktası: Dilim 2d teslim (ADR "R13 Dilim 2d", EXP_SURVEY_003 2d regresyonu 3/3, EXP_SURVEY_004 2d kabulü 3/3).
- Son doğrulama: EXP_SURVEY_004 3/3 PASSED; EXP_SURVEY_003 3/3 PASSED (12/12 `completed`); `rover_survey` 44 birim testi; doğrulayıcılar.
- Sahip incelemesi açık: şerit ucu dönüşleri poligon dışındaki, taramanın doğrulamadığı zeminde (kanonik madde 3 simülasyon yorumu).
- Sonraki adım: R14 dilim 1 Gazebo kabulü (EXP_HAZARD_001 ×3, R14 koduyla EXP_SURVEY_003/004 regresyonu).
- Çakışma kontrolü: `origin/develop` commit öncesi yeniden kontrol edildi (aşağıdaki teslim).

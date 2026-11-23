# Aktif Görev - Rover Core

Status: IN_PROGRESS (MVP R14 dilim 1 simülasyonda kabul edildi, `origin/develop`a teslimde; sırada R9 Gateway; R13'te kalan harita kaydet/geri yükle R9 dalında)

- Son güncelleme: 2026-11-23
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın talebiyle ("Ben gelene kadar durma, testler yap projeyi ilerlet, test sonuçlarına göre projeyi revize edip en iyi duruma getir ... Benim onayımı almana gerek yok")
- Görev kimliği: `R14-HAZARD-SLICE1-043` (önceki `R13-SURVEY-SLICE2D-042`)
- Branch: `feature/hazard-r14-keepout`
- Amaç: Dedektör belirtisinden şüpheli tehlike bölgesi → Nav2 keep-out → operatör onaysız yeniden planlama; bölge arkasındaki zeminin madde 7 ile `partial` raporlanması; engelli alanlarda aracın dönüş noktasında takılmaması.
- Ortak bileşen: `rover_survey`, yeni `rover_hazard`, `rover_navigation` (KeepoutFilter), `rover_bringup` testleri; Gateway/UI değişmedi (detail serbest metin).
- Mevcut kontrol noktası: Kabul 3 (r14q1–3, `c42f082`) 9/9 PASSED: EXP_SURVEY_003 engelli alanlar 3/3, EXP_HAZARD_001 deneme 7 3/3, EXP_SURVEY_004 3/3.
- Son doğrulama: Yukarıdaki Gazebo kabulü; `rover_survey` 71 ve `rover_hazard` 10 birim testi; doğrulayıcılar ve yerel CI adımları (teslim öncesi).
- Sahip incelemesi açık: (1) şerit ucu dönüşleri ve sonda yaklaşmaları poligon dışında; (2) kendi izinden geri gitme; (3) bölge payından yaklaşma zemininde kaçış; (4) alan içinde bölge olan her tarama madde 7 ile `partial`; (5) sürdürülen şeridin yeni ucu poligon içindeyse taranmamış hücrede dönüş (r14p1: 1 hücre).
- Sonraki adım: R9 dalı (`feature/gateway-r9-anomalies`): R14'ü birleştir, harita arşivini Gazebo'da doğrula, Gateway testleri, develop'a teslim.
- Çakışma kontrolü: `origin/develop` commit öncesi yeniden kontrol edildi (aşağıdaki teslim).

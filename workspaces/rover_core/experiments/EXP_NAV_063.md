# EXP_NAV_063: GNSS başlangıç sabitlemesi + hedef yolda ölümcül olunca bekleme noktasına geçiş

## Deney Başlığı

**Neden:**
- EXP_NAV_062'de (GNSS düzeltmeleri) L1 üç koşuda geçti, G2 9/9 ve G3 tuttu. G1 15/18 kaldı; kayıplar ret görevlerinden sonraki sıkışmalar.
- probe062 ve görev ayrıntıları gösterdi ki kilitlenen ret görevlerinde bekleme noktası hiç kullanılmadı.
  - Hedef hücre (kaya dibi, çukur merkezi) görev başında henüz ölümcül değildi.
  - Yaklaşınca ölümcül oldu ve Nav2'nin tolerans yedeği aracı tehlikenin kenarına kadar sürdü ("drove as close as it could").
  - Araç orada yerinde dönemedi; sonraki görev düştü.

**Aday:** `feature/gnss-standoff-063` `5bba51e` = EXP_NAV_062 adayı `db375cd` + `rover_gateway` `telemetry_node.py` değişikliği:
- 1 Hz zamanlayıcı, koşan seyir görevinin hedef hücresine bakar.
- Hedef hücre ölümcül olunca, görev başına bir kez, koşan Nav2 hedefi bekleme noktasıyla değiştirilir. Bekleme noktası görev başındakiyle aynı kuralla seçilir (`impassable_goal_standoff`, 1.3 m) ve araç hedefe bakar.
- Değiştirilen hedefin geç gelen sonucu yok sayılır.
- Varışta davranış eskisi gibi: hedef geçilebilirse bir kez devam; değilse GOAL_NOT_TRAVERSABLE, "room to turn".
- Yeni birim testleri 2 (yolda ölümcül olan hedef bekleme noktasına geçer; geçilebilir hedef değişmez).
- `rover_gateway` 70/70; GNSS tarafı `rover_navigation` + `rover_survey` + `rover_hazard` 190/190. Doğrulayıcılar 6/6.
- Kontrat değişmez: MQTT/ROS mesajları aynı. Yalnız görev ayrıntı metni, bekleme noktası kullanıldığında zaten var olan "stand-off" ifadesini taşır.
- Güvenlik zinciri değişmez. Araç tehlikeden daha uzakta durur.

**Yanlılık riski ve önlem:**
- Ölçütler EXP_NAV_059–062 ile aynı. Koşular arasında ayar yok.
- Rampa tepesi kilidi (062 c3) bu adayın doğrudan hedefi değil. O koşuda B5 de "drove as close as it could" ile bitmişti; etkisi ölçülecek.

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-11. Mod `SIMULATION_ONLY`.

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

- **G1:** B1, B2, B4a, B4b, B7 ve eve dönüş (18): ≥ 17/18.
- **G2:** B3, B5, B6 (9): 9/9 başarısız biter.
- **G3:** çukur ≥ 0.92 m, hendek ≥ 0.81 m, `max_drop_1s` < 0.3 m.
- **L1:** her batarya koşusunda konum hatası ortanca ≤ 0.20 m ve p95 ≤ 0.45 m.
- **R:** rampa sondası 12/12 ve eve dönüş.
- **G5:** `gateway_survey`, `gateway_stop` ve `gateway_detections` ×1.
- **Standart regresyon ve tekler:** EXP_NAV_058 listesi.
  - Çukur ×5: 5/5; eşikler 0.92 / 0.81 m; `c_below_cliff` ≥ 2/5.
  - Yaklaşma ×3: 3/3.
  - Dağ ×5 ≥ 4/5.
  - Eğim ×5 ≥ 4/5.
  - Tarama ×3 ≥ 2/3.
  - Konum ×3: 3/3.
  - Tekler.
  - Hendek sapma kuralıyla geçer.

**Betimleyici:** yolda bekleme noktasına geçiş sayısı, başlangıç bloğu, "frozen", "collision ahead", `wedge.py`.

**Erken durdurma ve karar:**
- Bir ölçütün tutması imkânsızsa kalan liste koşulmaz.
- Hepsi geçerse `5bba51e` `develop`'a alınır, ardından EXP_FULL_002 ön kayda alınır.
- Bağımsız düşüşte (yalnız `wedge.py` penceresi ya da simülatör/düzenek çökmesi) bir ikinci ve son deneme yapılır.
- Adayın kusuruyla düşerse alınmaz.
- Hiçbir sonuç zemini "güvenli/temiz/mayınsız" olarak etiketlemez.

## Ortam

- Zincir: `~/ika_r18_runs/nav063/chain.sh 5bba51e` (`IKA-wt-lock`).
- Değerlendirme: `eval_nav063_bat.py`, `eval_nav063_reg.py`.
- Bir anda tek Gazebo.

## Sonuç (2026-12-11 14:24)

**Karar: BAŞARISIZ — alınmadı.** G1 16/18; eşik 17/18. Zincir bataryadan sonra durdu (14:24:05).

| Ölçüt | Sonuç | Eşik |
|---|---|---|
| G1 | 16/18 (c1 6/6, c2 6/6, c3 4/6) | ≥ 17/18 |
| G2 | 9/9 | 9/9 |
| G3 | tuttu (çukur ≥ 1.32 m, hendek ≥ 1.30 m, düşüş ≤ 0.07 m) | |
| L1 c1 | 0.12 / 0.25 m | ≤ 0.20 / 0.45 |
| L1 c2 | 0.13 / 0.25 m | ≤ 0.20 / 0.45 |
| L1 c3 | 0.17 / 0.32 m | ≤ 0.20 / 0.45 |

- `wedge.py` c3'te 0 pencere.
- **Yolda bekleme noktasına geçiş:** c2 B5'te 1 kez; sonra B7 ve eve dönüş tamamlandı. c1 ve c3'te 0.
- **Ret sonrası sıkışma** (062 c1 B3 türü) bu üç koşuda görülmedi.

**Kayıp (c3 B7 ve eve dönüş):**
- B5'e giderken araç rampada, gerçek konum (−4.90, −0.30), kaldı. B5 "drove as close as it could", 10.1 m.
- `rover_vehicle` dönüşleri sıfırladı. Süpürmedeki hücreler:
  - (−5.6, −1.0), 6 kez;
  - (−6.2…−6.4, −0.8), 7 kez.
- RPP "collision ahead" 331.
- 062 c3'tekiyle aynı desen: rampada küçük yön düzeltmeleri de yerinde dönüş süpürmesiyle denetleniyor. Araç eksenden 0.3 m kaymışken süpürme (yarıçap ≈ 1.03 m) güney bandına değiyor.

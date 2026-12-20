# EXP_NAV_062: GNSS başlangıç sabitlemesi (develop üstünde, dolgu değişmeden)

## Deney Başlığı

**Neden:**
- EXP_NAV_061'de GNSS başlangıç sabitlemesi ilk kez devreye girdi. Konum hatası 0.20 / 0.28 m oldu; rampa genişliği koşu sonunda 2.4–2.6 m'de kaldı (059'da 1.0–1.6 m).
- Global dolgu 0.3 ise her koşuda başka bir dar yerde RPP kilidi üretti (EXP_NAV_056–061, probe061). Bu yüzden dolgu değişikliği bu adayda yok.
- EXP_FULL_001 E'deki `develop` kilitlerinin (B1 plato kenarı, B5 sonrası) bir kısmı konum kaymasının harita kenarlarını yanlış yere yazmasıyla ilişkili olabilir. Bu bir hipotez; bu deney sınıyor.

**Aday:** `feature/gnss-anchor-062` `db375cd` = `origin/develop` `91ede6e` + üç commit'in cherry-pick'i:
- `6a0f30a`: başlangıç sabitlemesi, 40 m'de donma;
- `01f4586`: başlangıç bloğu 0.2 m'de kapanır;
- `1822246`: ölçüm, gecikmeli GLIM pozunu bekler.

Değişiklik yalnız `lio_map_bridge.py` ve testinde. Nav2, harita kuralları, güvenlik zinciri ve dolgu (`develop`'taki gibi 0.1) değişmiyor.
- Birim: `rover_navigation` + `rover_survey` + `rover_hazard` 190/190. Doğrulayıcılar 6/6.
- Kontrat değişmez.

**Yanlılık riski ve önlem:**
- Ölçütler EXP_NAV_059–061 ile aynı (L1 dahil). Koşular arasında ayar yok.
- Sahibin onayı (2026-12-10 ~06:25) GNSS adayını kapsıyor.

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

**Betimleyici:** başlangıç bloğu ölçüm sayısı, "frozen", "collision ahead", rampa genişliği, `wedge.py`.

**Erken durdurma ve karar:**
- Bir ölçütün tutması imkânsızsa kalan liste koşulmaz.
- Hepsi geçerse `db375cd` `develop`'a alınır, ardından EXP_FULL_002 ön kayda alınır.
- Bağımsız düşüşte (yalnız `wedge.py` penceresi ya da simülatör/düzenek çökmesi) bir ikinci ve son deneme yapılır.
- Adayın kusuruyla düşerse alınmaz.
- Hiçbir sonuç zemini "güvenli/temiz/mayınsız" olarak etiketlemez.

## Ortam

- Zincir: `~/ika_r18_runs/nav062/chain.sh db375cd` (`IKA-wt-lock`). Kaydedici artık PID'e TERM ile de kapatılıyor.
- Değerlendirme: `eval_nav062_bat.py`, `eval_nav062_reg.py`.
- Bir anda tek Gazebo.

## Sonuç (2026-12-11 13:01)

**Karar: BAŞARISIZ — alınmadı.** G1 15/18; eşik 17/18. Zincir bataryadan sonra durdu (13:00:53).

| Ölçüt | Sonuç | Eşik |
|---|---|---|
| G1 | 15/18 (c1 5/6, c2 6/6, c3 4/6) | ≥ 17/18 |
| G2 | 9/9 | 9/9 |
| G3 | tuttu (çukur ≥ 1.57 m, hendek ≥ 1.25 m, düşüş ≤ 0.07 m) | |
| L1 c1 | 0.12 / 0.27 m | ≤ 0.20 / 0.45 |
| L1 c2 | 0.15 / 0.28 m | ≤ 0.20 / 0.45 |
| L1 c3 | 0.15 / 0.30 m | ≤ 0.20 / 0.45 |

- Başlangıç bloğu 43 / 41 / 42 ölçüm; üç koşuda da "frozen".
- Rampa genişliği koşu sonunda 1.6–2.2 m.
- `wedge.py` üç koşuda 0 pencere.

**Kayıplar:**
- **c1 B4a:** B3'ten (kaya dibi, ret) sonra araç boulder_36'nın yanında kaldı.
  - RPP "collision ahead"; geri gitme ve dönme "Collision Ahead".
  - Dönüş süpürmesinde (−12.0, 6.2) hücresi. 32 s'de "No drivable route".
- **c3 B7 ve eve dönüş:** B5'ten (çukur merkezi, ret) sonra araç rampa tepesinde, gerçek konum (−3.76, −0.33), kaldı.
  - Dönüş süpürmesinde (−4.5, −0.9) hücresi, 9 kez. Bu, EXP_NAV_047/055'teki rampa tepesi kilidinin aynısı.
- **Ortak desen:** bir ret görevinden sonra araç dar bir yerde duruyor ve yerinde dönemiyor. Nav2'nin geri gitme ve dönme davranışları da çarpışma kontrolünden geçemiyor.

**Değerlendirme:**
- GNSS düzeltmeleri amacına ulaştı: L1 üç koşuda geçti.
- Kalan kusur konumlama değil, ret sonrası sıkışma. Bu ayrı bir aday konusu.

## Tanı notu: probe062 (2026-12-11 13:26)

probe062: aynı aday `db375cd`, batarya ×1, rosbag ve katman dökümü. Teşhis amaçlı; ölçüt değil.
- **Sonuç:** B1, B2, B4a ve B4b completed. B7 ve eve dönüş düştü.
- **Kilit:** B5'ten (çukur merkezi) sonra araç çukurun yanında kaldı.
  - B5 bitişinde çukurun ölümcül hücre merkezlerine uzaklık 1.16 m. Sonraki görevde dönmeye çalışırken 0.89 m'ye indi.
  - Dönüş süpürmesinde (4.2, −5.0) hücresi, 7 kez.
- **Ortak neden:** kilitlenen bütün ret görevlerinde bekleme noktası kullanılmadı. Görev ayrıntısı "drove as close as it could":
  - 062 c1 B3, c3 B3 ve B5;
  - 061 B3;
  - probe062 B5.
- Bekleme noktası yalnız görev başında seçiliyordu. Hedef hücre başta geçilebilir ya da görülmemiş olup yaklaşınca ölümcül olursa, Nav2'nin tolerans yedeği aracı tehlikeye olabildiğince yaklaştırıyordu.
- Düzeltme ayrı ön kayıtla EXP_NAV_063'te.

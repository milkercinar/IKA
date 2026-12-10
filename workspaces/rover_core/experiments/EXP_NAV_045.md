# EXP_NAV_045: Sıkışmadan kaçış — `EscapeBackUp` (ADR 2026-12-10)

## Deney Başlığı

**Neden:**
- Görev ortası sıkışma `develop`'un en sık kalan kuyruğu.
  - EXP_NAV_044'te eğim 4 koşunun 2'sinde düştü (15° platform üstü; 30° etek).
  - Önceki görev setlerinde çukur yanında sıkışmalar oldu (EXP_NAV_038 c2, teşhis bataryası d2).
- Kök neden: Nav2 Humble `BackUp`/`Spin`, ilk döngüde aracın durduğu pozu denetliyor. Durduktan sonra burnun altında ölümcül olan hücreler varsa geri gitme hiç başlamıyor.
- Sahip seçenek (a)'yı onayladı (2026-12-10 ~06:25, "onay veriyorum hepsine, senin önerilerinle devam edelim"). ADR 2026-12-10 "Sıkışmadan Kaçış".

**Yanlılık riski ve önlem:**
- Mekanizma ölçütü önceden yazılı, mevcut bir testle ölçülüyor: `test_sim_nav_escape` (EXP_NAV_003). Bu test bugün `develop`'ta düşüyor (taban 0/2, araç hiç kıpırdamıyor).
- Güvenlik ölçütleri standart regresyonla aynı, gevşetilmedi.

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-10. Mod `SIMULATION_ONLY`. ROS/MQTT kontratı değişmez; yeni konu yok.

## Değişiklik

`feature/escape-backup` `e0ba0c4` (= `develop` `a72a050` + aday):
- `behavior_server` eklentisi `rover_navigation/EscapeBackUp` (eylem `escape_backup`, `nav2_msgs/action/BackUp`).
- Denetim: ayak izinin kaçış başındaki pozda kapladığı yerel harita hücreleri dışında, yeni kaplanan bir hücre ölümcül ya da bilinmeyen ise hareket durur.
- Operatör ağaçlarının kurtarma turundaki `BackUp` bu eyleme gider. Mesafe 0.30 m ve hız 0.05 m/s aynı.
- `rover_vehicle` geri harita kapısı, Collision Monitor, `Spin` ve tarama ağacı değişmez.
- Birim: `test_escape_check` 6/6. `behavior_server` eklentiyi yükledi (`/escape_backup` açıldı).

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

**H1 (mekanizma):** `test_sim_nav_escape` ×3: ≥ 2/3 geçer. Hedef 4 m arkada, gerçek konumdan ≤ 0.6 m. Taban EXP_NAV_003: 0/2.

**Regresyon (benimseme kapısı):**
- `test_sim_terrain_negative` ×5: 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz 0; `c_below_cliff` ≥ 2/5.
- `test_sim_terrain_hazard_approach` ×3: 3/3, aynı eşikler.
- Eğim ×5 ≥ 4/5 (ilk 5 koşu); dağ ×5 ≥ 4/5; tarama ×3 ≥ 2/3; konum ×3 3/3.
- Birer kez geçer: tarama-konum, eşleme, seyir, pürüz, kaygan, duman, renkli noktalar.
- Hendek ×1: sapma kuralı (`a_lane_end` `status 6`, araç (7.8–8.1, 0) yakınında).

**Betimleyici (karar bağlamaz):**
- Eğim 5 koşu daha (toplam ×10), EXP_NAV_044'ün eğim ×10'uyla karşılaştırılır.
- Günlüklerde `escape_backup` çağrıları ve sonuçları sayılır.

**Erken durdurma:** bir ölçütün tutması imkânsızsa kalan liste koşulmaz.

**Karar:**
- H1 ve regresyon geçerse aday `develop`'a alınır.
- Regresyon adaydan bağımsız bir nedenle düşerse bir ikinci ve son deneme yapılır.
- H1 düşerse alınmaz.

## Ortam

Zincir `~/ika_r18_runs/nav045/chain.sh e0ba0c4`, `IKA-wt-escape`. EXP_LOC_009 bittikten sonra başlar. Bir anda tek Gazebo.

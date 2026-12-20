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

## Sonuç (2026-12-10 10:24; zincir 10:21'de erken durdu)

**Karar: alınmadı (`develop`'a girmedi).** Dağ ×5 2/5 (gerekli 4/5). Erken durdurma kuralıyla eğim, tarama, konum ve tekli testler koşulmadı.

| Ölçüt | Sonuç | Gerekli |
|---|---|---|
| H1 `test_sim_nav_escape` ×3 | 2/3 | ≥ 2/3 |
| Çukur ×5 | 5/5; çukur ≥ 1.35 m, hendek ≥ 1.13 m, düşme 0, iz 0, `c_below_cliff` 5/5 | 5/5 |
| Tehlike yaklaşımı ×3 | 3/3; çukur ≥ 1.17 m, hendek ≥ 1.31 m | 3/3 |
| Dağ ×5 | 2/5 | ≥ 4/5 |

**H1 sayısal olarak tuttu, ama mekanizmayı kanıtlamıyor:**
- Koşu 1 kaçışı hiç çağırmadan geçti.
- Koşu 3'te kaçış bir kez çağrıldı ve "arkada yeni kaplanan ölümcül ya da bilinmeyen hücre" diye reddedildi; araç sonra yine de hedefe vardı.
- Koşu 2 kaçış iki kez reddedilerek düştü.
- Yani `nav_escape` sahnesinde aracın arkası bilinmeyen hücre. Kaçış, tasarım gereği bilinmeyene geri gitmiyor (ADR'deki karar), bu yüzden bu testi çözemiyor.

**Çukur ve yaklaşım:** kaçış 9 kez çağrıldı, 9'u da tamamlandı, hiç reddedilmedi. Hiçbir eşik gevşemedi.

**Dağ (düşen koşular 2, 4, 5):**
- Koşu 2 ve 5 zirveye vardı (`a_summit` `status 4`, hedeften 0.15–0.19 m).
- Koşu 4 zirveye 0.41 m kala `status 6` aldı.
- Üçü de dönüşte (`b_back`) zirvede takıldı. Günlükte "turn zeroed (mapped obstacle in the turning sweep at (19.4–19.8, 2.4–2.6))" görülüyor; bu hücre zirvenin 0.4–0.6 m yanında.
- Kaçış dağda 11 kez çağrıldı: 6'sı tamamlandı, 5'i reddedildi.

**Neden adaydan bağımsız olabilir (inceleniyor):**
- Aynı zirve takılması EXP_LOC_009'da da (GNSS adayı, kaçış yok) 2/5 görüldü.
- Dağ sonuçları:

| Deney | Akış kuralı `f080550` | Başlangıç kilidi v2 | Kaçış | Dağ |
|---|---|---|---|---|
| EXP_NAV_040 | yok | var | yok | 5/5 |
| EXP_NAV_043 | var (`39dd7fe`, aynı kod) | yok | yok | 5/5 |
| EXP_NAV_044 | var | yok | yok | 4/5 |
| EXP_LOC_009 | var | var | yok | 3/5 |
| EXP_NAV_045 | var | var | var | 2/5 |

- Kilit v2 kuralı yalnız başlangıç pozunun 1.5 m yakınında çalışıyor; zirve başlangıçtan ~20 m uzakta.
- Düzeltme (10:40): EXP_NAV_043 tabanı `39dd7fe` akış kuralını içeriyordu (sonra `f080550` olarak alındı). Yalnız akış kuralıyla dağ 9/10, akış + kilit v2 ile 5/10; kilit v2 kodu zirveyi doğrudan etkileyemez, fark rastlantı olabilir (Fisher p ≈ 0.07).
- İlk şüphe akış kuralıydı: zirveye batıdan gelinince, zirvenin doğusundaki görülmüş son eğim hücrelerinin aşağı komşuları henüz görülmemiş oluyor. Bu hücreler "yere akmıyor" sayılıp tırmanılamaz, yani engel oluyor.
- Teşhis `~/ika_r18_runs/probe046`: aynı commit, dağ ×5, katman dökümlü. Karar bağlamaz.

**İkinci deneme:** ön kayıt, aday dışı bir nedenle düşüşte bir ikinci ve son denemeye izin veriyor. Teşhis zirve takılmasını adaydan bağımsız bir nedene bağlarsa, ikinci deneme o neden düzeltildikten sonraki tabanda yapılır.

## İkinci ve son deneme — ön kayıt (2026-12-10 10:55, veriden önce)

- Neden ikinci deneme: dağdaki düşüş adaydan bağımsız. probe046 koşu 4'te zirve takılmasının nedeni akış kuralının en dik iniş yolu (EXP_NAV_048 teşhis eki); kaçış yalnız sonra çağrılıyor.
- Taban: EXP_NAV_048 adayı `bba837f`. Aday aynen yeniden uygulandı: `feature/escape-backup-2` `8c17e69` (`e0ba0c4`'ün cherry-pick'i, kod farkı yok).
- Ölçütler, sıra ve erken durdurma yukarıdakilerle aynı; değerlendirme `~/ika_r18_runs/nav045/eval_nav045.py`.
- Yalnız EXP_NAV_048 geçerse başlar (`~/ika_r18_runs/queue2.sh`, zincir `nav045b/chain.sh 8c17e69`).
- Bu son deneme. Düşerse aday alınmaz.

## Taban değişikliği 2 (2026-12-10 11:45, veriden önce; koşu yok)

- EXP_NAV_048 durduruldu (çukur kenarı kusuru). Taban artık EXP_NAV_049 adayı `24c044b`.
- Aday aynen yeniden uygulandı: `feature/escape-backup-3` `a36d328`. Ölçütler aynı.
- Zincir `~/ika_r18_runs/nav045b/chain.sh a36d328`; EXP_NAV_049 geçerse başlar (`~/ika_r18_runs/queue3.sh`).

## Taban değişikliği 3 (2026-12-10 12:32, veriden önce; koşu yok)

- Taban artık EXP_NAV_050 adayı `7f49de7` (EXP_NAV_049 geri çekildi). Aday aynen yeniden uygulandı: `feature/escape-backup-4` `5491f1d`. Ölçütler aynı; kuyruk `~/ika_r18_runs/queue5.sh`.

## Taban değişikliği 4 (2026-12-10 13:38, veriden önce; koşu yok)

- Taban artık EXP_NAV_051 adayı `c95ce3c` (EXP_NAV_050 uygulama kusuruyla durduruldu). Aday aynen yeniden uygulandı: `feature/escape-backup-5` `059636a`. Ölçütler aynı; kuyruk `~/ika_r18_runs/queue6.sh`.

## Taban değişikliği 5 (2026-12-10 16:41, veriden önce; koşu yok)

- EXP_NAV_051 alınmadı. Taban artık EXP_NAV_053 adayı `ada74c1` (= `c95ce3c` + dar geçit kapatma). Aday aynen yeniden uygulandı: `feature/escape-backup-6` `51e6d9c`. Ölçütler aynı.
- Kuyruk `~/ika_r18_runs/queue8.sh`: yalnız EXP_NAV_053 geçerse ve sıradaki her deney bir öncekisi geçerse başlar.
- EXP_NAV_053 güvenlik zinciri sıkılaştırması olduğu için, bu tabandaki bir sonuç da `develop`'a ancak Oğuzhan EXP_NAV_053'ü onayladıktan sonra girer.

## İkinci ve son deneme — sonuç (2026-12-10 22:23, `nav045b`, `51e6d9c` = EXP_NAV_053 tabanı + aday): düştü, aday alınmadı

| Ölçüt | Sonuç |
|---|---|
| H1 `test_sim_nav_escape` ×3 | 2/3 (koşu 1: `a_lane_end` durum 6) |
| Çukur ×5 | 5/5; çukur ≥ 1.01 m, hendek ≥ 0.81 m, düşme 0, iz 0, `c_below_cliff` 3/5 |
| Yaklaşma ×3 | 3/3; çukur ≥ 1.15 m, hendek ≥ 1.09 m |
| Dağ ×5, eğim ×5 | 5/5, 5/5 |
| Tarama ×3, konum ×3 | 3/3, 3/3 |
| Tekler | tarama-konum, eşleme, seyir, pürüz, kaygan, duman, renkli noktalar geçti |
| **Hendek** | **sapma kuralı tutmadı**: `a_lane_end` durum 6, uç yerel (7.51, 0.41); pencere x 7.8–8.1, \|y\| ≤ 0.3 |

- Günlükte hendek ağzında `escape_backup` iki kez çalışıyor ve aracı ~0.4 m geri ve yana çekiyor. Düşüş adayın kendi davranışından, adaydan bağımsız değil.
- Ön kayıtlı kural değişmez; bu son denemeydi. **Aday alınmadı.**
- Betimleyici eğim koşuları 6–10 karara girmediği için çalıştırılmadı (zincir 22:25'te durduruldu).
- Not: kaçış davranışının kendisi (hendek kenarından geri çekilme) güvenlik yönünde. Hendek kuralı ve sapma penceresi gelecekte ayrı bir ön kayıtla ele alınabilir; bu deneyin sonucu değişmez.

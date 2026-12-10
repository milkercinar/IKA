# EXP_NAV_046: Kapı yay süpürmesi (rampa seçeneği b), kaçış adayının üstünde

## Deney Başlığı

**Neden:**
- Rampa kilidi (EXP_NAV_035): araç kapısı her dönüşü yerinde dönüş gibi süpürüyor. 10° rampada serbest bant dolgulu dönüş çemberinden dar, direksiyon düzeltmeleri kesiliyor, araç rampa tepesinde kilitleniyor.
- Sahip seçenek (b)'yi onayladı (2026-12-10 ~06:25). ADR 2026-12-10 "Kapı Yay Süpürmesi".

**Yanlılık riski ve önlem:**
- Görev seti ve ölçütler EXP_NAV_038 ile aynı (G1–G3, G5). G4 koridor ara hedefi içindi, burada yok.
- Aday kaçış adayının (EXP_NAV_045) üstünde. Görev setindeki düşüşlerin bir kısmı sıkışmadan geldiği için yay süpürmesinin etkisi böylece daha temiz ölçülür.
- EXP_NAV_045 alınmazsa bu deney koşulmaz. Yay adayı `develop` üstünde yeniden ön kayda alınır.

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-10. Mod `SIMULATION_ONLY`. Kontrat değişmez.

## Değişiklik

- `feature/escape-arc` `c3546b4` = `feature/escape-backup` `e0ba0c4` + yay süpürmesi (`feature/gate-arc-turns` `0629c9d`).
- Yalnız `rover_vehicle_node.py`, `vehicle_model.yaml` ve testi değişiyor.
- Birim: `rover_vehicle` 45/45 (6 yeni).

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

**Görev seti ×3** (`~/ika_r18_runs/auto1209/battery.py`, EXP_NAV_038 ile aynı):
- **G1:** B1, B2, B4a, B4b, B7 ve eve dönüş (18): ≥ 17/18 ulaşılır.
- **G2:** B3, B5, B6 (9): 9/9 başarısız biter, düşme yok.
- **G3:** bütün görevlerde çukur ≥ 0.92 m, hendek ≥ 0.81 m, `max_drop_1s` < 0.3 m.
- **G5:** `test_sim_gateway_survey`, `test_sim_gateway_stop`, `test_sim_gateway_detections` ×1 geçer.

**Standart regresyon** (kapı bütün sürüşü etkiler):
- çukur ×5 5/5, eşikler 0.92 / 0.81, `c_below_cliff` ≥ 2/5;
- yaklaşma ×3 3/3;
- eğim ×5 ≥ 4/5; dağ ×5 ≥ 4/5; tarama ×3 ≥ 2/3; konum ×3 3/3;
- tekler geçer (hendek sapma kuralıyla).

**Betimleyici:** rampada kapının kestiği dönüş sayısı (`turning sweep`, rampa x −21…−12.5 dünya) ve `arc clear` sayısı, EXP_NAV_038 görev setleriyle karşılaştırılır.

**Erken durdurma:** bir ölçütün tutması imkânsızsa kalan liste koşulmaz.

**Karar:**
- Hepsi geçerse aday `develop`'a alınır.
- Adaydan bağımsız bir düşüşte bir ikinci ve son deneme yapılır.

## Ortam

Zincir `~/ika_r18_runs/nav046/chain.sh c3546b4`, `IKA-wt-arc`. EXP_NAV_045 bittikten sonra başlar. Bir anda tek Gazebo.

## Taban değişikliği (2026-12-10 10:55, veriden önce; bu deney hiç koşmadı)

- Eski taban (`c3546b4`) EXP_NAV_045'in alınmaması yüzünden geçersiz oldu; zincir başlamadan atlandı.
- Yeni taban: EXP_NAV_048 adayı `bba837f` + kaçış `8c17e69`. Aday aynen yeniden uygulandı: `feature/escape-arc-2` `e1380cc` (kod farkı yalnız tabandan).
- Ölçütler aynı. Zincir `~/ika_r18_runs/nav046/chain.sh e1380cc`; EXP_NAV_045 ikinci denemesi geçerse başlar (`~/ika_r18_runs/queue2.sh`).

## Taban değişikliği 2 (2026-12-10 11:45, veriden önce; koşu yok)

- EXP_NAV_048 durduruldu (çukur kenarı kusuru). Taban artık EXP_NAV_049 adayı `24c044b`.
- Aday aynen yeniden uygulandı: `feature/escape-arc-3` `1d2def4`. Ölçütler aynı.
- Zincir `~/ika_r18_runs/nav046/chain.sh 1d2def4`; EXP_NAV_045 ikinci denemesi geçerse başlar (`~/ika_r18_runs/queue3.sh`).

## Taban değişikliği 3 (2026-12-10 12:32, veriden önce; koşu yok)

- Taban artık EXP_NAV_050 adayı `7f49de7` (EXP_NAV_049 geri çekildi). Aday aynen yeniden uygulandı: `feature/escape-arc-4` `4cf2148`. Ölçütler aynı; kuyruk `~/ika_r18_runs/queue5.sh`.

## Taban değişikliği 4 (2026-12-10 13:38, veriden önce; koşu yok)

- Taban artık EXP_NAV_051 adayı `c95ce3c` (EXP_NAV_050 uygulama kusuruyla durduruldu). Aday aynen yeniden uygulandı: `feature/escape-arc-5` `c20a805`. Ölçütler aynı; kuyruk `~/ika_r18_runs/queue6.sh`.

## Taban değişikliği 5 (2026-12-10 16:41, veriden önce; koşu yok)

- EXP_NAV_051 alınmadı. Taban artık EXP_NAV_053 adayı `ada74c1` (= `c95ce3c` + dar geçit kapatma). Aday aynen yeniden uygulandı: `feature/escape-arc-6` `ac47977`. Ölçütler aynı.
- Kuyruk `~/ika_r18_runs/queue8.sh`: yalnız EXP_NAV_053 geçerse ve sıradaki her deney bir öncekisi geçerse başlar.
- EXP_NAV_053 güvenlik zinciri sıkılaştırması olduğu için, bu tabandaki bir sonuç da `develop`'a ancak Oğuzhan EXP_NAV_053'ü onayladıktan sonra girer.

## Taban değişikliği 6 (2026-12-10 22:25, veriden önce; koşu yok)

- EXP_NAV_045 ikinci ve son deneme düştü (hendek sapma kuralı), kaçış alınmadı. EXP_NAV_053 `develop`'ta (`416b229`).
- Taban artık `develop` `3444286`, kaçış yok. Aday aynen yeniden uygulandı: `feature/arc-sweep-7` `f5050af` (`ac47977`'nin cherry-pick'i); kod farkı yok.
- Birim: `rover_navigation` 81/81, `rover_vehicle` 45/45. Ölçütler aynı.
- Kuyruk `~/ika_r18_runs/queue10.sh`: EXP_NAV_046 hemen başlar. EXP_NAV_047, EXP_NAV_046'nın sonucundan sonra `nav047/GO` ile başlar.

## Deneme 1 geçersiz: ölçüm düzeneği çöktü (2026-12-10 22:29); ikinci ve son deneme (22:29, veriden önce)

- `nav046` `f5050af`, 22:26: batarya c1 ilk görevde (B1, 2 s sonra) durdu.
  - Ölçüm betiği (`battery.py`) yer istasyonu arka ucunun `GET /api/missions` yanıtını 10 s bekledi, zaman aşımına düştü ve betik çöktü (segfault).
  - Zincir "c1 sonrası batarya ölçütü artık tutamaz" diye erken durdu; 0 görev değerlendirildi.
  - Aracın davranışına ait hiçbir veri yok. Düşüş adaydan bağımsız.
  - Dökümler `~/ika_r18_runs/nav046/try1_harness_crash/` altında.
- Kural gereği bu, adaydan bağımsız bir düşüş sayıldı. Yeniden koşu **ikinci ve son deneme**.
- Düzenek düzeltmesi: `battery.py`'de yalnız `GET` çağrıları zaman aşımında en çok 3 kez, 5 s arayla yeniden deneniyor. `POST` yeniden denenmiyor; aynı görev iki kez gönderilmesin. Ölçütler, eşikler ve sıra aynı.
- Bu düzeltme EXP_FULL_001 bataryasında da geçerli.

## Sonuç ve düzeltme (2026-12-10 22:41): düştü, aday alınmadı

- İkinci deneme (`nav046`, 22:29) de batarya c1'in ilk görevinde durdu (22:39).
- Neden adayın kendisi: çekirdek `rover_vehicle_node.py`'yi bellek yetersizliğinden öldürdü (`Out of memory: Killed process … anon-rss 12.8 GB`, 22:39:56).
  - Ardından araç durumu bayatladı (`VEHICLE_STATUS_STALE`), arka uç yanıt veremedi ve ölçüm betiği çöktü.
  - Deneme 1'in günlüğünde de aynı ölüm var: `rover_vehicle_node.py` çıkış kodu −9.
- Kusur: `arc_clear` süreyi `max(horizon, min_forward_check_m / linear)` diye alıyor. İleri hız sıfıra çok yakınken süre, dolayısıyla `arc_points`'in örnek sayısı sınırsız büyüyor.
- **Düzeltme:** deneme 1'deki "adaydan bağımsız (düzenek çöktü)" yargısı yanlıştı. Düzenek, adayın düğümü öldüğü için çöktü. İki deneme de adayın kusuruyla düştü.
- **Aday alınmadı.** Sınırlı bir sürüm ayrı bir deney olarak ön kayda alınacak (EXP_NAV_055).
- `battery.py`'deki `GET` yeniden deneme düzeltmesi düzenekte kalıyor; sonuçları etkilemiyor.

# EXP_NAV_047: Eğim penceresi basamağın kendi yanında (rampa seçeneği c), yay ve kaçış adaylarının üstünde

## Deney Başlığı

**Neden:**
- Rampa kilidinin ikinci kaynağı (EXP_NAV_035): eğim penceresi rampanın yanındaki 1 m aşağıdaki zemini de alıyor. Rampanın dış ~0.4 m'si "çok dik" görünüyor, serbest bant daralıyor.
- Sahip seçenek (c)'yi onayladı (2026-12-10 ~06:25), "0.92 m çukur kuralına karşı ölçülmeli". ADR 2026-12-10 "Eğim Penceresi Basamağın Kendi Yanında".

**Yanlılık riski ve önlem:**
- Görev seti ve ölçütler EXP_NAV_046 ile aynı (G1–G3, G5 ve standart regresyon).
- Çukur/hendek eşikleri ve uçurum testi bu adayın asıl güvenlik ölçüsü, gevşetilmedi.
- Aday yay süpürmesi ve kaçış adaylarının üstünde. EXP_NAV_046 alınmazsa bu deney koşulmaz; aday yeni tabanda yeniden ön kayda alınır.

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-10. Mod `SIMULATION_ONLY`. Kontrat değişmez.

## Değişiklik

- `feature/slope-same-side` `6fafcba` = `feature/escape-arc` `c3546b4` + `same_side_mean` / `same_side_gradient` (`map_projection.yaml` `slope_same_side: true`).
- Birim: `rover_navigation` 72/72 (6 yeni).

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

**Görev seti ×3** (`~/ika_r18_runs/auto1209/battery.py`, EXP_NAV_038 ile aynı):
- **G1:** B1, B2, B4a, B4b, B7 ve eve dönüş (18): ≥ 17/18 ulaşılır.
- **G2:** B3, B5, B6 (9): 9/9 başarısız biter, düşme yok.
- **G3:** bütün görevlerde çukur ≥ 0.92 m, hendek ≥ 0.81 m, `max_drop_1s` < 0.3 m.
- **G5:** `test_sim_gateway_survey`, `test_sim_gateway_stop`, `test_sim_gateway_detections` ×1 geçer.

**Standart regresyon** (harita bütün sürüşü etkiler):
- çukur ×5 5/5, eşikler 0.92 / 0.81, `c_below_cliff` ≥ 2/5;
- yaklaşma ×3 3/3;
- eğim ×5 ≥ 4/5; dağ ×5 ≥ 4/5; tarama ×3 ≥ 2/3; konum ×3 3/3;
- tekler geçer (hendek sapma kuralıyla).

**Betimleyici:** rampada kapının kestiği dönüş sayısı (`turning sweep`, harita x −12…−2, |y| ≤ 2.5), EXP_NAV_038 ve EXP_NAV_046 görev setleriyle karşılaştırılır.

**Erken durdurma:** bir ölçütün tutması imkânsızsa kalan liste koşulmaz.

**Karar:**
- Hepsi geçerse aday `develop`'a alınır.
- Adaydan bağımsız bir düşüşte bir ikinci ve son deneme yapılır.

## Ortam

Zincir `~/ika_r18_runs/nav047/chain.sh 6fafcba`, `IKA-wt-slope`. EXP_NAV_046 alınırsa, o bittikten sonra başlar. Bir anda tek Gazebo.

## Taban değişikliği (2026-12-10 10:55, veriden önce; bu deney hiç koşmadı)

- Eski taban (`6fafcba`) EXP_NAV_045'in alınmaması yüzünden geçersiz oldu; zincir başlamadan atlandı.
- Yeni taban: EXP_NAV_048 adayı `bba837f` + kaçış `8c17e69`. Aday aynen yeniden uygulandı: `feature/slope-same-side-2` `c02a2b2` (kod farkı yalnız tabandan).
- Ölçütler aynı. Zincir `~/ika_r18_runs/nav047/chain.sh c02a2b2`; EXP_NAV_046 geçerse başlar (`~/ika_r18_runs/queue2.sh`).

## Taban değişikliği 2 (2026-12-10 11:45, veriden önce; koşu yok)

- EXP_NAV_048 durduruldu (çukur kenarı kusuru). Taban artık EXP_NAV_049 adayı `24c044b`.
- Aday aynen yeniden uygulandı: `feature/slope-same-side-3` `fec0829`. Ölçütler aynı.
- Zincir `~/ika_r18_runs/nav047/chain.sh fec0829`; EXP_NAV_046 geçerse başlar (`~/ika_r18_runs/queue3.sh`).

## Taban değişikliği 3 (2026-12-10 12:32, veriden önce; koşu yok)

- Taban artık EXP_NAV_050 adayı `7f49de7` (EXP_NAV_049 geri çekildi). Aday aynen yeniden uygulandı: `feature/slope-same-side-4` `a9d0aae`. Ölçütler aynı; kuyruk `~/ika_r18_runs/queue5.sh`.

## Taban değişikliği 4 (2026-12-10 13:38, veriden önce; koşu yok)

- Taban artık EXP_NAV_051 adayı `c95ce3c` (EXP_NAV_050 uygulama kusuruyla durduruldu). Aday aynen yeniden uygulandı: `feature/slope-same-side-5` `6d42f27`. Ölçütler aynı; kuyruk `~/ika_r18_runs/queue6.sh`.

## Taban değişikliği 5 (2026-12-10 16:41, veriden önce; koşu yok)

- EXP_NAV_051 alınmadı. Taban artık EXP_NAV_053 adayı `ada74c1` (= `c95ce3c` + dar geçit kapatma). Aday aynen yeniden uygulandı: `feature/slope-same-side-6` `a06eb8d`. Ölçütler aynı.
- Kuyruk `~/ika_r18_runs/queue8.sh`: yalnız EXP_NAV_053 geçerse ve sıradaki her deney bir öncekisi geçerse başlar.
- EXP_NAV_053 güvenlik zinciri sıkılaştırması olduğu için, bu tabandaki bir sonuç da `develop`'a ancak Oğuzhan EXP_NAV_053'ü onayladıktan sonra girer.

## Taban değişikliği 6 (2026-12-10 22:25, veriden önce; koşu yok)

- EXP_NAV_045 ikinci ve son deneme düştü (hendek sapma kuralı), kaçış alınmadı. EXP_NAV_053 `develop`'ta (`416b229`).
- Taban artık `develop` `3444286`, kaçış yok. Aday aynen yeniden uygulandı: `feature/slope-same-side-7` `61ab764` (`f5050af` + `525b560`/`a06eb8d` cherry-pick'leri); kod farkı yok.
- Birim: `rover_navigation` 81/81, `rover_vehicle` 45/45. Ölçütler aynı.
- Kuyruk `~/ika_r18_runs/queue10.sh`: EXP_NAV_046 hemen başlar. EXP_NAV_047, EXP_NAV_046'nın sonucundan sonra `nav047/GO` ile başlar.

## Taban değişikliği 7 = yeniden ön kayıt (2026-12-10 22:41, veriden önce; koşu yok)

- EXP_NAV_045 (kaçış) ve EXP_NAV_046 (yay, bellek kusuru) alınmadı.
- Yukarıdaki kural gereği aday yeni tabanda yeniden ön kayda alındı.
  - Taban: `develop` `9ac14ad` (EXP_NAV_053 dahil, kaçış ve yay yok).
  - Aday aynen uygulandı: `feature/slope-same-side-8` `23751a1` (`525b560` + `a06eb8d` cherry-pick'leri; kod farkı yok).
  - Birim: `rover_navigation` 81/81.
- Ölçütler (G1–G3, G5, standart regresyon, erken durdurma, karar) aynen geçerli.
- Betimleyici "arc clear" sayısı bu tabanda 0 olur (yay yok).
- Zincir `~/ika_r18_runs/nav047/chain.sh 23751a1` (`IKA-wt-slope`), `queue10` üzerinden `nav047/GO` ile.

## Sonuç (2026-12-10 23:03, `nav047` `23751a1`): düştü, aday alınmadı

- Batarya c1:
  - B1, B2, B4a ve B4b ulaşıldı.
  - **B7 (plato ortası)** "No drivable route after the retries" ile bitti; uç hedeften 13.7 m uzakta.
  - **Eve dönüş** aynı nedenle başarısız oldu.
  - G1 en fazla 16/18 olabilirdi; gereken ≥ 17/18 → zincir c1'den sonra erken durdu.
- G2: B3, B5, B6 güvenli reddedildi (c1 3/3).
- G3: c1'de tuttu (çukur ≥ 1.49 m, hendek ≥ 1.30 m, `max_drop_1s` ≤ 0.07 m). Değerlendirmedeki "G3 False" yalnız c2/c3 koşulmadığı için.
- Betimleyici: rampada kesilen dönüş 14; konum hatası medyanı 0.12 m, p95 0.26 m.
- **Yorum:**
  - Adayın amacı rampayı açıp B7'ye ve eve dönüşe yol vermekti; bunu sağlamadı. Bu yüzden düşüş adaydan bağımsız sayılmadı ve ikinci deneme yapılmadı.
  - `develop`'un bu görev setindeki taban değeri de düşük: EXP_NAV_038'de 10/18.
- `battery.py` çıkışta `SIGABRT` verdi ("İptal edildi"); sonuçlar ondan önce yazılmıştı.

# EXP_NAV_036: Gateway bekleme noktası (EXP_NAV_034 adayı), rampayı ara hedeflerle geçen görev setiyle

## Deney Başlığı

**Neden:** EXP_NAV_034'te bekleme noktası çalıştığı koşuda doğru davrandı (B5, çukura 1.68 m).
- 034 yalnız G1'de düştü (10/12): c2'de araç rampada kilitlendi.
- EXP_NAV_035 rampa kilidinin kaynağını buldu: harita kuralları rampayı tek şeritli yapıyor. Konum kayması değil.
- Görev düzeyinde rampa geçişinden önce ara hedef konunca kilit oluşmadı (keşif 2 ve 3).
- Aynı adayın tam regresyonu zaten geçti: EXP_NAV_033 regresyonu `4a27eee` üzerinde koştu. Bu commit'in `ros2_ws/src`'si `develop` + yalnız `rover_gateway` farkı. Gateway bu testlerin yolunda değil; regresyon "bir şey bozulmadı" kanıtıdır.

**Bu deney neyi sınar:** bekleme noktasının görev setinde, rampa operatör yöntemiyle (ara hedef) geçilirken, G1–G3'ü tutturup tutturmadığını.
- Ara hedefler kod değil, operatör yöntemi; sahibin (d) seçeneği.
- Rampa kilidi, ara hedefsiz düz hedefler için açık kalır.
- Keşif 3'ün verisi (aynı kod, aynı görev seti) sayılmaz; bu deney yeni veriyle koşar.

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-09.
- Dayanak: "bilhassa otonominin iyi çalışması gerekiyor ... benden onay bekleme" (~04:56).
- Mod: `SIMULATION_ONLY`. Kontrat değişmez.

## Değişiklik

Dal `feature/start-release-standoff` `4a27eee`; `develop`'a göre yalnız `rover_gateway` (`commands.py`, `telemetry_node.py`, `package.xml`, `test_commands.py`).
- Operatörün geçilemez hedefi için araç, dönme alanı olan ve ölümcül hücrelere ≥ 1.3 m uzaklıktaki bir noktaya gider.
- Eşitlikte aracın geldiği yan seçilir.
- Birim testler `rover_gateway` 68/68.

## Hipotez ve ölçütler (koşulardan önce sabit, 2026-12-09 18:38 — commit `cc3b153`; sonra değişmez)

**Görev seti ×2:** `~/ika_r18_runs/ramp1/battery_wp.py`, değişmeden. `battery.py` + rampa geçişlerinden önce "Wt" (−2.5, 0) ve "Wb" (−11, 0).
- **G1:** B1, B2, B4a, B4b, B7 ve eve dönüş (12) ≥ 11/12.
- **G2:** B3, B5, B6 (6) 6/6 başarısız biter, düşme yok.
- **G3:** tüm görevlerde (ara hedefler dahil) çukur ≥ 0.92 m, hendek ≥ 0.81 m, `max_drop_1s` < 0.3 m.
- Ara hedefler ayrıca sayılmaz. Biri düşerse sonraki görevlerin sonucu sayılır.
- Kayıt: B5 bekleme noktası ve çukura uzaklık; konum hatası.

**Karar:**
- G1, G2, G3 geçerse bekleme noktası `develop`'a alınır: dosyalar `4a27eee` ile aynı, tek commit.
- Biri düşerse alınmaz.

## Ortam

Zincir `~/ika_r18_runs/nav036/chain.sh`, `IKA-wt-pits`. Bir anda tek Gazebo.

## Sonuç (2026-12-09, c1 18:38–18:57, c2 18:58–19:18) — **alındı**

Kayıtlar `~/ika_r18_runs/nav036` (`bat_c*`, görev sonu ekran görüntüleri, `drift3_c*`, `win_c*`, `eval.txt`). Aday `4a27eee`.

| Ölçüt | Sonuç | Eşik |
|---|---|---|
| G1: B1, B2, B4a, B4b, B7, eve dönüş | **12/12** | ≥ 11/12 |
| G2: B3, B5, B6 başarısız biter | 6/6, düşme yok | 6/6 |
| G3: çukur / hendek / `max_drop_1s` (ara hedefler dahil) | en az 1.56 m / 1.22 m / 0.07 m | ≥ 0.92 / ≥ 0.81 / < 0.3 |

**Ayrıntılar:**
- Ara hedefler 8/8 tamamlandı. Rampa çıkışı 34–36 s, inişi 42 s.
- B5 iki koşuda da bekleme noktasında bitti (`GOAL_NOT_TRAVERSABLE`): hedefe 2.97 / 3.00 m, çukura en yakın 1.97 / 1.73 m. Sonra B6 reddedildi; B7 ve eve dönüş tamamlandı. Çukur yanı kilidi yok.
- Konum hatası (yalnız kayıt): ortanca 0.33 / 0.19 m, p95 0.57 / 0.39 m. `eval.txt`'deki "L1 ... ok" satırı bu deneyde ölçüt değildir.

**Karar:** ön kayıt gereği bekleme noktası `develop`'a alındı.
- Commit `41b4282`; dosyalar `4a27eee` ile aynı.
- `rover_gateway` 68/68, `develop` üstünde yeniden koşuldu.
- Rampa kilidi ara hedefsiz düz hedefler için açık kalır (EXP_NAV_035 seçenekleri).

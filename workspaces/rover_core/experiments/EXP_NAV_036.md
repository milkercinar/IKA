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

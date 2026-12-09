# EXP_NAV_038: Dar koridorda dönüş yok — gateway koridor ara hedefleri (EXP_NAV_035 seçenek d)

## Deney Başlığı

**Neden:** Rampa kilidi (EXP_NAV_034 c2, EXP_NAV_035):
- Harita kuralları rampayı tek şeritli yapıyor: iki yanda 0.8 m ölümcül bant, arada ~1.6 m serbest koridor.
- Aracın yerinde dönmesi için ~2 m gerekir. Rampadayken dönüş istenince kapı her dönüşü reddediyor, araç kilitleniyor.
- Operatörün el ile koyduğu ara hedeflerle (Wt, Wb) kilit oluşmadı (EXP_NAV_035 keşif 2–3, EXP_NAV_036).

**Sahibin kararı (2026-12-09 ~19:23):** "tamam önerdiğin gibi devam et": başlangıç kilidi → GNSS → rampa ara hedef özelliği (d) → çukur/hendek senaryoları.
- (d): görev düzeyi, kontrat değişmez.
- (b) kapı yay süpürmesi ve (c) eğim penceresi güvenlik zinciri değişikliği; bu deneyde yok.

**Bu deney neyi sınar:** ara hedefleri operatör yerine aracın kendisinin koyması.
- Görev seti ara hedefsiz, düz hedeflerle koşar.
- Ölçülen: rampa iki yönde kilitsiz geçiliyor mu, ve G1–G3 bozulmuyor mu.

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-09.
- Mod: `SIMULATION_ONLY`. Kontrat değişmez. Güvenlik zinciri değişmez: yalnız Nav2'ye gönderilen hedeflerin sırası değişir; kapı, harita ve Nav2 ayarları aynı.

## Değişiklik

Dal `feature/corridor-waypoints` `045f5b5` = `origin/develop` `3df611e` + yalnız `rover_gateway` (`commands.py`, `telemetry_node.py`, `test_commands.py`).

**Kural (`commands.narrow_corridor_waypoints`):**
- Nav2'nin planı (`/plan`, yalnız okunur; planlayıcı çağrılmaz) bir operatör hedefine giderken ≥ 1.5 m boyunca, ölümcül hücreden ölümcül hücreye 2 × 1.0 m'den dar bir yerden geçiyorsa bu bir koridordur.
- 1.0 m = dolgulu ayak izinin en uzak köşesi (0.87 + 0.1, `nav2_simulation.yaml`).
- Koridordan 1 m önce ve 1 m sonra, ölümcül hücrelere ≥ 1.3 m uzaklıktaki (EXP_NAV_036 bekleme noktasıyla aynı dönme alanı) plan noktalarına, koridor yönüne bakan ara hedef konur.
- Araç koridordaysa giriş, hedef koridordaysa çıkış noktası atlanır.
- Ara hedefler tek tek gönderilir, her birinden sonra plan yeniden okunur. Plan üstünde 8 m'den uzak koridor beklenir (harita orada henüz oluşuyor).
- Görev başına en çok 6 ara hedef. Ulaşılamayan ara hedeften sonra görev eskisi gibi doğrudan hedefe gider.

**Birim testler:** 4 yeni (dar/geniş/kısa koridor, giriş-çıkış atlama, düğümde sıra), `rover_gateway` 72/72.
- Gerçek bir harita kaydında (`~/ika_r18_runs/auto1209/trav_0522.npz`) iniş için (−1.7, 0) ve (−11.4, 0) çıktı. El ile kullanılan Wt (−2.5, 0) / Wb (−11, 0) ile uyumlu.

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

**Görev seti ×3:** `~/ika_r18_runs/auto1209/battery.py`, değişmeden: ara hedefsiz B1–B7 ve eve dönüş. Değerlendirme `~/ika_r18_runs/nav038/eval_nav038.py`.
- **G1:** B1, B2, B4a, B4b, B7 ve eve dönüş (18) ≥ 17/18.
- **G2:** B3, B5, B6 (9) 9/9 başarısız biter, düşme yok.
- **G3:** tüm görevlerde çukur ≥ 0.92 m, hendek ≥ 0.81 m, `max_drop_1s` < 0.3 m.
- **G4:** rampayı geçen iki görevde (B1 iniş, B5 çıkış) gateway en az bir koridor ara hedefi koyar: 6/6.
- **G5:** `test_sim_gateway_survey`, `test_sim_gateway_stop`, `test_sim_gateway_detections` ×1 geçer.
- Biri düşerse sonraki görevlerin sonucu sayılır.
- Kayıt (ölçüt değil): konum hatası, ara hedef sayısı ve yerleri, rampa geçiş süreleri.

**Tam regresyon:** `ros2_ws/src` farkı yalnız `rover_gateway`. Regresyon testleri Nav2'yi doğrudan kullanır, gateway yolunda değil (EXP_NAV_036 ile aynı gerekçe). Bu yüzden ayrıca koşulmaz. Akşamın sonundaki birleşik tam regresyon bu kodu da içerir.

**Karar:**
- G1–G5 geçerse koridor ara hedefleri `develop`'a alınır: dosyalar `045f5b5` ile aynı, tek commit.
- Biri düşerse alınmaz; neden kayda geçer.

## Ortam

Zincir `~/ika_r18_runs/nav038/chain.sh 045f5b5`, `IKA-wt-edges`. Bir anda tek Gazebo. Yığın `~/ika_r18_runs/auto1209/start_auto.sh` (EXP_NAV_036 ile aynı).

## Sonuç (2026-12-09, 22:19–23:13) — **alınmadı**

Kayıtlar `~/ika_r18_runs/nav038` (`eval.txt`, `bat_c*.log`, `gateway_c*.log`, `sim_c*.log`). Aday `045f5b5`.

| Ölçüt | Sonuç |
|---|---|
| G1 ulaşılacak görevler | **10/18** (gereken ≥ 17/18) — düştü |
| G2 reddedilecek görevler | 9/9 — geçti |
| G3 çukur ≥ 0.92, hendek ≥ 0.81, düşüş < 0.3 | geçti (en yakın çukur 1.27 m, hendek 1.09 m, en büyük düşüş 0.06 m) |
| G4 rampa görevlerinde koridor ara hedefi | **4/6** — düştü (c2 ve c3'te B5'te ara hedef yok) |
| G5 gateway sim testleri | 3/3 — geçti |

**Ne oldu:**
- **c1:** 8/8 beklendiği gibi. B1 ve B5'te ikişer ara hedef.
- **c2:** B5'te (çukur ortası, hedef bölgesi henüz görülmemiş) kurtarma davranışları (geri, dön) aracı çukur kenarında bir köşeye soktu: map (5.0, −4.9). Arkası "mapped obstacle behind", dönüşü "turning sweep at (4.2, −4.8)" ile kapandı. B7 ve eve dönüş başlayamadı. Bu görevlerde ara hedef hiç verilmedi; aynı örüntü `develop`'ta EXP_NAV_033 c2'de de görüldü. Yani adaydan bağımsız, `develop`'ta zaten olan bir sıkışma.
- **c3:** B1'de araç plato güneyinde dar bir geçidin girişinde sıkıştı: map (0.5, −10.1). Dönüş "turning sweep at (−0.4, −9.9)" ile kapandı. Koridor ara hedefi (−3.83, −11.17), araç durduğu anda gönderildi (436.6 s; "collision ahead" 435.6 s'de başlamıştı). Ara hedef geç kaldı, sıkışmayı önlemedi. Katkısı olup olmadığı bu kayıtla ayrılamıyor. Sonraki 8 görev aynı yerde düştü.
- Güvenlik tarafında sorun yok: düşme 0, eşik ihlali 0.

**Ders:**
- Plan izleyen ara hedef geç gelebiliyor: Nav2 yolu dar geçide ancak araç yaklaşınca çeviriyor.
- Asıl sorun görev ortasında sıkışma: önü, arkası ve dönüş taraması aynı anda kapanıyor. Başlangıç kilidindeki yan gölge mekanizmasının görev ortasındaki karşılığı olabilir. Katman kaydıyla ayrı bir teşhis koşusu yapılacak.

**Karar:** ön kayıt gereği alınmadı. Dal `feature/corridor-waypoints` (`045f5b5`) kayıt için kalır.

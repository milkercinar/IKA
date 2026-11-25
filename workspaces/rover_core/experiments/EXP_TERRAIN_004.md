# EXP_TERRAIN_004 — Dağlık arazi (3B yüzey): doruğa çık, geri dön

## Deney Başlığı

MVP R16 (ADR "R16 Zorlu Arazi Kapsamı"; RT-1, RT-2, RT-10). Zorlu arazi dünyasına P3 dağ eklendi (`rough_terrain.yaml` `mountain`):

- 30 × 30 m alan, tohumlu Gauss tepeleri ve bir sırt;
- kenarları zemine iniyor; köşe normalli 3B yüzey çarpışması (EXP_TERRAIN_001 kuralı);
- en yüksek 4.65 m, en dik 37.9°;
- alanın %28.7'si 20°'nin, %5.9'u 30°'nin üstünde.

Ortada düz bir doruk, çevresinde dik bir halka ve güneybatıdan yumuşak bir çıkış var. Başlangıç `mountain` (−52, −40), dağın batısında.

## Hipotez

Eşikler `rover_bringup/test/test_sim_terrain_mountain.py`'de koşudan önce sabitlendi (2026-11-25):

1. a) Doruk: manifest ızgarasında gerçek eğimi < 8° olan en yüksek hücre. `SUCCEEDED`, hedefe ≤ 0.6 m.
2. b) Başlangıca dönüş: `SUCCEEDED`, ≤ 0.6 m.
3. Bütün koşuda gerçek konumdan:
   - `base_link` hiçbir zaman gerçek eğimi > 30° olan hücrenin üstünde değil;
   - |roll|, |pitch| ≤ devrilme bekçisinin durma açısı (28°).
4. 3 tekrar.

## Ortam

Gazebo

- Experiment ID: EXP_TERRAIN_004
- Tarih/saat: 2026-11-25
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch: `feature/r16-terrain-physics`
- Container image / config: `ika-r8`; `map_projection.yaml` (eğim sınırı 20°, `ground_max_slope_deg` 40), `vehicle_model.yaml` `tilt_guard`
- World/environment: `rough_terrain.sdf` (`rough_terrain_v0.1` + dağ), başlangıç `mountain`

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1

## Sonuç

Henüz geçmedi (2026-11-25 01:06–02:40, 5 deneme, sayılmadı).

- r1 (dünya v0.1, 4.65 m dağ): yamaçlar "obstacle/unknown". Ağaç örtüsü geri düşüşü aracın üstündeki yamaçları örtü sandı. Düzeltme: örtü testi eğimle sınırlı zarfla (`slope_limited_envelope`, 40°).
- r2–r3: harita temiz. Gerçek ızgara üzerinde çevrimdışı arama: doruğa 18° altı bir yolla zar zor ulaşılıyor, 15° altı yolla ulaşılamıyor (20° sınırla dar koridor).
- Dünya v0.2: dağ 0.7 ölçekli. En yüksek 3.25 m, en dik 28.6°, %11'i 20°'nin üstünde, doruğa 12° altı koridor var. Ölçüt "gerçek eğim ≤ 30°" anlamsızlaştığı için yeni dünyanın ilk koşusundan önce 22°'ye sabitlendi.
- r4–r5 (v0.2): araç 1.36–1.46 m'ye tırmandı. Gerçek eğim ≤ 18.8°, roll/pitch ≤ 18.4° (bekçi sınırının altında). Ama dönüş taraması kesildi ve `ABORTED`. Muhtemel neden eğim parkurundakiyle aynı (kenar ardı karışık noktalar ve yan eğimlerde dar koridor); incelenecek.

- Simülasyondur. Gerçek dağ arazisi yeteneği değildir; zemin sürtünmesi 1.0, gevşek zemin yok.

Deneme (2026-11-25 12:12, `9f1b3e3`, tanı dökümü, sayılmadı):

- a `ABORTED`: araç 1.59 m'ye çıktı, zirveye 9.46 m kaldı.
- Sıra:
  1. İleri harita kapısı (11.5, −1.7)'deki tek bir "obstacle" hücresinde durdu. Hücre 17°'lik temiz yamaçta, çevresi temiz.
  2. Araç yamaçta yerinde dönmeye çalıştı.
  3. ~20 s sonra GLIM koptu: `map → odom` düzeltmeleri 2 m'den 30 km'ye sıçradı ve reddedildi. İkinci hedef (58 484, −111 411)'den başladı.
- Hücre: en düşük dönüş 0.94 (gürültüyle yüzeyin altında), 1.10–1.20 bandında 71 tarama. 0.16 m fark, 0.15 m engel bandını geçiyor. 17°'de bir hücre zaten 6–9 cm yükseklik kapsıyor.
- Düzeltme adayı: geçilebilirlikte engel bandı hücre içi eğim payı kadar (tan(eğim) × hücre köşegeni) yukarıdan başlar; düz zeminde değişmez. GLIM'in yamaçta dönüşte kopması ayrı risk.

Denemeler hm1–hm3 (2026-11-25 15:22–15:50, sayılmadı):

- hm1: geçilebilirlikte engel bandı hücre içi eğim payıyla başlıyor (`span` = tan(eğim) × hücre köşegeni). Tek hücre engeli kalktı. Araç yine ~1.5 m'de durdu; GLIM baştan 0.5–0.7 m'lik düzeltmeler üretti. Aynı kodla eğim ve eşleme regresyonu geçti.
- hm2: teste tanı satırı eklendi: 10 s'de bir gerçek konum, GLIM'in kabul edilen konumu ve Nav2'nin kullandığı `map → base_link` (eşikler kullanmaz).
  - Ölçüm: GLIM tırmanışta ≤ 0.11 m (z 0.97'ye kadar), sim 43–50 s'de dağın ortasında koptu: 1.3 m → 208 m → 9e8 m.
  - Köprünün "süren düzeltmeyi kabul et" kuralı bu dağılan değerleri her 20 güncellemede bir kabul etti (güvenlik açığı).
- Düzeltmeler:
  - `lio_map_bridge`: süren düzeltme yalnız reddedilen adaylar birbirini tutuyorsa kabul (`consistent`; birim testi). Dağılan GLIM kabul edilmez, araç EKF + son iyi düzeltmeyle sürer.
  - Dünya v0.3: dağın ≥ 20° yamaçlarına 16 kaya ve 6 ağaç (tohumlu, yüzeye gömülü; birim testi). GLIM'in eşleyeceği dikey özellik. Gerçek "taşlık dağ"a da daha yakın.
- hm3: GLIM 1.5 m'ye kadar ≤ 0.03 m. Asıl sorun ortaya çıktı:
  - Planlayıcı ≤ 12°'lik koridoru değil, 18°'lik yamacı doğrudan seçti (doğrusal eğim maliyetinde 18° ≈ 12°'nin 1.5 katı).
  - Yamaçta dönüş taraması komşu geçilmez hücrelere değdi.
  - Dönmeye çalışırken araç 16 cm aşağı kaydı, GLIM ancak o zaman bozuldu (0.2 → 12 m). Bu kez kabul edilen düzeltmeler kendi içinde tutarlıydı.
- hm4 düzeltmesi: 12°'nin (`slope_comfort_deg`) üstünde eğim maliyetine sınıra doğru +0.5'e kadar ek. 15° → 56/99, 18° → 82/99.
- hm4: eğim regresyonu geçti. Planlayıcı yine doğrudan yamacı seçti. Araç dönmeye çalışırken 0.5 m aşağı kaydı (z 1.54 → 1.06); GLIM ancak o zaman bozuldu.
- Çevrimdışı rota analizi (gerçek yükseklik ızgarası):
  - ≤ 12°'lik koridor dağın güneyinden dolanıyor, ~26 m;
  - doğrudan yol ~18 m ve 15–18°'lik yamaçtan geçiyor.
  Koridor başlangıçtan tepelerin arkasında kalıyor (bilinmeyen, en pahalı); planlayıcının doğrudan yolu seçmesi bu yüzden beklenen keşif davranışı.
- hm4'teki dönüş engeli yeni yerleştirilen bir kayaydı (≥ 20° hücrede ama doğrudan yolun 1 m yanında). Kural sıkılaştırıldı: özellik yalnız 1 m çevresindeki her hücre ≥ 18° ise (6 kaya, 12 ağaç; birim testi).
- hm5: GLIM 1.5 m'ye kadar ≤ 0.13 m. Araç yine aynı yerde (z ~1.5, 18–19° yamaç) durdu. Dönüş taramasındaki geçilmez hücreler bu kez > 20° eğim hücreleri (~1.4 m). Araç dönmeye çalıştıkça kaydı; GLIM 3–8 m saptı.
- Durum: zirveye ulaşılamadı.
- Kalan çözüm adayları:
  - dik yamaçta yerinde dönmek yerine yay çizerek dönmek (RPP `use_rotate_to_heading`; düz alanda şerit dönüşlerini etkiler, ayrı deneme ister);
  - dönüş kapısında yalnız eğimden geçilmez olan hücreleri ayırmak (gövde köşesi dik hücrenin üstünden geçerse çarpışma olmaz; sözleşmede tek 100 değeri var, ADR ister);
  - GLIM'in yamaçta kaymaya dayanıklılığı.

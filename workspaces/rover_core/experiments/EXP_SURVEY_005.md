# EXP_SURVEY_005 — Nav2 hedeflerinde yerinde dönüş payı = Nav2 footprint_padding

## Deney Başlığı

Şerit ucu ve sonda yaklaşma hedeflerinde yerinde dönüş diski şöyle kurulur: `body.turn_radius_m` + pay + `lanes.goal_tolerance_margin_m` + hücre adımı. Pay şimdiye dek `obstacle_clearance_m` (0.25 m) idi; deneyde `lanes.turn_clearance_m` 0.10 m (Nav2 global/yerel maliyet haritası `footprint_padding`'ine eşit) kullanılır. Disk 1.32 → 1.17 m olur. Düz sürüş bandı, sonda izi ve bölge payı `obstacle_clearance_m` ile aynı kalır.

## Gerekçe

- EXP_SURVEY_003 R14 (zr3, zr4, r14k): büyük kutu alanında 1.32 m disk kutu köşesine ve kayaya değiyor. Şerit 5, 4.55'te sondaya kesiliyor; 2–4. şeritler sığmıyor. İş yaklaşık 26 sondaya kalıyor (sonda döngüsü 85–120 s), tarama 1950–2230 s sürüyor (sınır 2400 s).
- Nav2'nin kendi dönüş denetimi dolgulu ayak iziyle yapılır: köşe (0.85 + 0.1, 0.2 + 0.1) → 0.996 m. Hassas hedef toleransı 0.1 ile 1.10 m gerekir; 1.17 m disk bunu 0.07 m (bir hücre adımından az) farkla karşılar. 0.25 m pay, Nav2'nin gerektirmediği ek 0.15 m'dir.
- Çevrimdışı tahmin (zr4 dökümleri, sondalar dahil şerit uzunluğu): büyük kutu 6.6 → 10.4 m, küçük kutu 0.7 → 2.1 m. Tahmin düz sürüş bandını da daralttığı için iyimserdir; deneyde bant değişmez.
- Risk: dönüş noktası engele 0.15 m daha yakın. RPP "collision ahead" kilidi (r14k1, 1.0 m) ya da Collision Monitor yavaşlatması sıklaşabilir.

## Hipotez (eşikler koşudan önce sabit, 2026-11-23)

Taban: EXP_SURVEY_003 R14 kabul 2 (r14m1–3) — aynı kod, `turn_clearance_m` yok (= 0.25).

1. Büyük kutu duvar süresi ortalaması, taban ortalamasından **≥ %15 kısa**.
2. EXP_SURVEY_003 ölçütlerinin hepsi 3/3, `test_sim_survey.py` değişmeden. Taramalar `completed` biter, ya da yalnız madde 7 nedeniyle `partial`. Geçerli / ulaşılabilir ≥ 0.98, bilinmeyen ≤ %2, route-unreachable 0, keep-out içinde gövde 0.00, `reverse_refused` yok, 2400 s içinde.
3. Üç engelli alanda "taranmamış zeminde gövde" ortalaması taban ortalamasını **≤ 0.20 m²** aşar. "Collision ahead" sonrası `failed` hedef sayısı tabandan fazla olmaz.
4. EXP_SURVEY_004 (arıza) ve EXP_HAZARD_001 (`test_sim_hazard.py`) 3/3 geçer.

Geçerse varsayılan olur (`survey_simulation.yaml`). Geçmezse kayıtta kalır, kod develop'a gitmez.

## Ortam

Gazebo

- Experiment ID: EXP_SURVEY_005
- Tarih/saat: 2026-11-23 (planlandı, koşudan önce geri çekildi)
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch: `feature/survey-turn-clearance` (R14 üzerine; develop'a gitmedi, kod yalnız o dalda)
- Container image / config: `ika-r8` konteyneri (`ika-dev-sim`), `survey_simulation.yaml` `lanes.turn_clearance_m` 0.1
- World/environment: `ika_survey_field` + `terrain_v0.2_wooded_rocky_clearing`, headless, izole partition

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1

## Sonuç

**Koşulmadı — geri çekildi (2026-11-23), öncül çürütüldü.**

- Gerekçe (koşudan önce, sonuçtan bağımsız kanıt): EXP_SURVEY_003 kabul 2'nin r14m3 hazard koşusunda (EXP_HAZARD_001 deneme 6) şerit 1 ucu (5.47, 0.35) büyük kutunun köşesine (5.5, 1.5) 1.15 m'deydi. Araç (5.43, 0.33)'te, köşeye 1.17 m'de durdu ve oradan yerinde dönemedi: RPP 1396 kez "collision ahead" verdi, 5 dakika kurtarmalarda kaldı. Aynı nokta r14m1/m2'de dar farkla döndü. Bu deneyin diski 1.17 m'dir; bu uç onda geçerli sayılır (birim testi: `turn_clearance_m` 0.1 ile bu şerit kesilmiyor). Yani "Nav2 1.10 m ister" öncülü sahada tutmuyor: harita ayrıklaştırması (traversability 0.2 m, maliyet haritası hücreleri) ve yönlü dönüş denetimi payı yiyor. 0.25 m pay (1.32 m disk) bu noktayı reddeder.
- Ayrıca R14 kabul 3 (`2deecec`) dönüş noktalarını sürüş sırasında planlayıcı diskinden 0.1 m küçük bir diskle denetler. Bu deneyde o disk 1.07 m olur, Nav2'nin dolgulu ihtiyacının (1.10 m) altına düşer.
- Karar: dal (`feature/survey-turn-clearance`) develop'a gitmez. Büyük kutu süresi (~1950–2040 s, sınır 2400 s) için başka yol aranır: sonda döngü süresi, geçiş sırası ya da şerit yönü. Dönüş payı küçültülmez.

- Simülasyondur; dedektör performansı, güvenlik veya temizlik iddiası değildir.

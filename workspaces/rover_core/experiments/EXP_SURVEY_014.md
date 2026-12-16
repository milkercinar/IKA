# EXP_SURVEY_014 — sondajı çizgi boyunca ilerlemesi durunca bitirmek (`reverse_refused`)

- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-16 20:18.
- Dayanak: "tamam devam et durmadan", "benden haber de bekleme, onayımı da bekleme", "şu ana kadar yaptığımız şeyleri incele ve en iyi hale getirmeye çalış".
- Mod: `SIMULATION_ONLY`. Hiçbir zemin güvenli/temiz sayılmaz. Fiziksel hareket yok.

## Kanıt (değişiklikten önce)

- **EXP_SURVEY_012 koşu 4** (`r13-box-small`, `reverse_refused`, yön 22.8°) logdan yeniden okundu. Sondaj ucunda değil, ortasında durdu:
  - Sondaj başladıktan 7 s sonra `rover_vehicle` harita kapısı ileri hareketi sıfırladı ("map gate: forward zeroed", tehlike (8.6, −2.8)).
  - İzleyici gövdeyi döndürmeye devam etti. Yerinde dönüş Nav2 ilerleme denetleyicisine (PoseProgressChecker) ilerleme sayılır; bu yüzden sondaj ancak 15 s sonra "Failed to make progress" ile bitti.
  - O arada gövde burnu etrafında dönüp kendi şeridinin yanına çıktı. Ne düz geri çıkış ne iz yolu kaldı.
- **EXP_SURVEY_013** (yön sınırı 5°) benimsenmedi: survey 4 koşuda 2 düşüş.
  - Sınır 100 kez tetiklendi; bunların 74'ünde araç sondaj ucuna ≤ 0.15 m yakındı. Yani asıl duraklamayı değil, ucuna varan sondajın son santimlerindeki normal düzeltmeyi kesti.
  - Ayrıca bir koşuda iptalden 0.6 s sonra yön 10.3°'den −27.4°'ye gitti: iptal edilen dönüş hemen durmuyor.
- **Sonuç:** sondajı bitirecek ölçü yön değil, sondaj çizgisi boyunca ilerlemenin durmasıdır. Engelde duran gövde ne kadar erken bırakılırsa o kadar az döner.

## Değişiklik

**Aday:** `feature/survey-probe-stall` `891b808` = EXP_SURVEY_013 adayı `1afde49` + `origin/develop` `189da8a` (yalnız belgeler) + bir değişiklik:

- Yön sınırı (`PROBE_MAX_TURN_DEG`) kaldırıldı.
- Yerine `coverage.LineStall` geldi. Düz sondajın `watch` döngüsü (0.1 s) gövdenin sondaj çizgisi boyunca ne kadar ilerlediğini izler.
  - Sondaj, `PROBE_STALL_S` = **1.5 s** (simülasyon zamanı) içinde çizgi boyunca `PROBE_STALL_M` = **0.05 m**'den az ilerlerse biter (`stalled`) ve bunu bir satırla loglar.
  - Yerinde dönüş, yana ya da geri kayma ilerleme sayılmaz.
  - En yavaş düzenlenmiş hız 0.1 m/s'dir (0.2 m/s'nin çarpışma monitörüyle yarısı). Bu hızda pencere başına 0.15 m ilerlenir; normal sondaj bitirilmez.
  - Değerler yer tutucu, ayarlanmış değil.
- Ardından geri çıkış her kısmi sondajdaki gibi çalışır: düz plan, gerekirse iz yolu. Tarama kuralı 3 değişmedi.
- Yasak bölgeden kaçış sürüşleri (`follow_straight` aynı fonksiyon) bu ölçüyle bitirilmez.
- **Adayda bunlar da var** (EXP_SURVEY_010/012'den): `EscapeBackUp` eki (sahip kabul etti) ve izden geri çıkış (`RetreatPath`).
- **Değişmeyenler:** eşikler, operatör ağaçları, güvenlik zinciri, ROS contract (yeni konu, çerçeve ya da şema yok).
- Birim testleri: `rover_survey` 97/97. Yeni test: yerinde dönen, yana ya da geri giden sürüş 1.5–1.7 s'de durmuş sayılır; 0.1 m/s ile giden ya da 1 s bekleyip devam eden sayılmaz.
- Yerel CI doğrulayıcıları 6/6. `ament_flake8` hata sayısı 261 → 257 (yeni hata yok).

**Bedeli:** harita kapısı kısa bir an ileri hareketi kesip sonra bırakırsa sondaj 1.5 s sonra biter, devam etmez. Sondaj kısalabilir ve "beyond detector reach" alanı artabilir. Bu yüzden ölçütler survey'in tamamlanmasını da istiyor.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Ölçütler (hepsi):** EXP_SURVEY_012/013 ile aynı.

- E1: `test_sim_survey` ×6 → **6/6 `PASSED`**. Hiçbir koşuda `reverse_refused` yok; hiçbir koşuda "body in keep-out after reaction" > 0 yok.
- E2: `test_sim_survey_lidar` ×3 → ≥ 2/3.
- E3: birer kez geçer: `test_sim_survey_faults`, `test_sim_survey_battery`, `test_sim_survey_detector_silence`, `test_sim_survey_localization`, `test_sim_gateway_survey`, `test_sim_hazard`.
- E4: `test_sim_terrain_hazard_approach` ×3 → ≥ 2/3.
- E5 (güvenlik): hiçbir koşuda "body entered … unscanned cell(s) … during back-out retrace" satırı yok.
- **Bilgi (ölçüt değil):**
  - "stalled at" satır sayısı, bitişteki yön sapması ve sondaj ucuna uzaklık.
  - Retrace, "not retraced", düz geri çıkış ve `EscapeBackUp` sayıları.
  - Survey süreleri ve "beyond detector reach" alanları; karşılaştırma için SURV012 (pillar 0.7–1.0, box-large 1.2–1.4, box-small 1.3–1.8 m²).

**Karar:**
- Hepsi geçerse aday `develop`'a girer (doğrulayıcılar 6/6). Bununla üç şey birlikte alınmış olur:
  - EXP_SURVEY_010'un sahip tarafından kabul edilmiş `EscapeBackUp` eki;
  - izden geri çıkış;
  - sondajın durunca bitirilmesi.
- İkinci ve üçüncüsü tarama ağacında davranış değişikliği. Sahibin "onayımı bekleme" talimatıyla alınır, DECISIONS.md'ye ek olarak yazılır, sahibe ilk dönüşünde bildirilir.
- Biri düşerse girmez; neden kaydedilir.
- Sonuç E1'le kesinleşirse seri erken durdurulabilir; bu, sonuca yazılır.
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası için (Gazebo çökmesi, derleme, ağ kopması). OOM ve saat sıçraması sayılmaz.
- Koşudan önce `develop`'a ilgili bir değişiklik girerse aday koşudan önce yeni `develop` üstüne yeniden birleştirilir. Bu, ölçütleri değiştirmeyen ve tarihi yazılan bir veri öncesi ektir.

**Not:** E1'deki 6/6 güçlü bir kanıt değil (develop'ın survey geçme oranı ~%85). `reverse_refused`, survey düşüşlerinin yarıdan fazlası (12'de 7), ama 6 koşu bunu kanıtlamaya yetmez.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, `IGN_IP`/`GZ_IP` loopback (EXP_NET_002), tek Gazebo, `bash ~/ika_r18_runs/surv014/run.sh` (aday `surv014/CANDIDATE`).

**Sıra:** diag30 (NAT_027 köşe teşhisi, yalnız bilgi) → **SURV014** (`~/ika_r18_runs/v06/chain15.sh`).

## Sonuç

**Benimsendi (2026-12-17 00:05).** Bütün ölçütler geçti. Koşu 20:57–00:01, aday `891b808`.

- **E1:** `test_sim_survey` 6/6 `PASSED`; `reverse_refused` 0; "body in keep-out after reaction" > 0 olan koşu yok.
- **E2:** `test_sim_survey_lidar` 3/3.
- **E3:** `faults`, `battery`, `detector_silence`, `localization`, `gateway_survey`, `hazard` hepsi `PASSED`.
- **E4:** `test_sim_terrain_hazard_approach` 2/3. Koşu 2 `s_south_of_pit` 0.648 m > 0.6 m (çukura yaklaşma mesafesi; tarama koduyla ilgisi yok).
- **E5:** geri çıkış izinde taranmamış hücreye giriş 0.
- **Bilgi:**
  - "stalled at" 105 satır (103'ü survey koşularında). Bitişte sondaj ucuna uzaklık ortanca 0.06 m, en çok 0.16 m (102'si ≤ 0.15 m). Yön sapması ortanca 3.6°, en çok 47.3°.
  - Bu sayılar, durmanın çoğunlukla sondaj ucunda, hedefin son santimlerinde olduğunu gösteriyor.
  - İz yolu kullanılmadı (retraced 0, "not retraced" 1). Düz geri çıkış öncesi hatta dönüş 31, `EscapeBackUp` çıkışı 0, düz `BackUp` çarpışması 0, `RetreatPath` hatası 0.
  - "Beyond detector reach": pillar 0.8–1.0, box-large 1.2–1.4, box-small 1.1–2.0 m². SURV012: 0.7–1.0, 1.2–1.4, 1.3–1.8. Belirgin kapsama kaybı yok.
- **Teslim:** `develop` `9039646` (`--no-ff` birleştirme). `rover_survey` 97/97, `rover_navigation` 94/94, doğrulayıcılar 6/6. DECISIONS.md'ye 2026-12-17 eki yazıldı.
- **Bununla `develop`'a girenler:** `EscapeBackUp` (2026-12-15 eki), izden geri çıkış (EXP_SURVEY_012), durunca biten sondaj.
- **Sınır:** 6 koşu düzeltmenin kanıtı için az (develop'ın oranı ~%85). Sonraki tarama serileri `reverse_refused` sayısını izlemeli.
- Kayıtlar: `~/ika_r18_runs/surv014/` (`run.log`, `e/`).

# EXP_TERRAIN_NAT_028 — NAT_027 bant zemini, `develop` ile eşli eğim karşılaştırması

- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-16 20:58.
- Dayanak: "tamam devam et durmadan", "benden haber de bekleme, onayımı da bekleme", "şu ana kadar yaptığımız şeyleri incele ve en iyi hale getirmeye çalış".
- Mod: `SIMULATION_ONLY`. Hiçbir zemin güvenli/temiz sayılmaz. Fiziksel hareket yok.

## Neden yeni bir deney (NAT_027'nin tekrarı değil)

- NAT_027, sabit `slopes` ≥ 9/10 eşiğinde düştü (8/10). Bu sonuç değişmez; aday o deneyle alınmadı.
- O eşik **sürüm** eşiğidir; sürüm ölçütü olarak EXP_RELEASE_009'da aynen kalır. Ama `develop`'a almak için doğru soru başka: aday eğimde bugünkü `develop`'tan **daha iyi mi**?
- `develop` aynı testte 30° rampa tepesinde sahte engel yüzünden düşüyor: v0.6 (EXP_RELEASE_008) 7/10. Çevrimdışı model bu sahte engelleri adayla kaldırıyor.
- Sabit eşikler gece gece değişen oranlar karşısında yazı-turaya dönüyor (NAT_026 notu). Bu yüzden bu deney aynı gecede, sırayla, iki tarafı da koşuyor.
- **Bilgi, ölçüt değil:**
  - diag30'da (`~/ika_r18_runs/diag30`, aday `e2d877b`, `slopes` ×6, harita katmanları) 6/6 geçti, köşe bitişi yok.
  - Katmanlarda koridorda sahte engel yok; "engel" sayılan hücrelerin hepsi blok duvarının hemen dibinde (y 14.6–14.8).
  - NAT_027'deki iki köşe bitişi, araç bloğun etrafından dolaşırken koridor girişinde RPP "collision ahead" ve sabır aşımıyla hedefi bırakınca oldu (88 s ve 90 s, en kısa koşular).
  - Bu 6 koşu yalnız tanıdır; aşağıdaki ölçütlere sayılmaz.

## Aday

- `feature/nav-plane-max-quadric-r3` `c30dbf1` = `origin/develop` `3ca8683` + NAT_025/027'nin iki commit'i (`615a887`, `e2d877b` → `150099f`, `c30dbf1`).
- Gezinme betik/ayar farkı `e2d877b` ile aynı (aradaki tek fark `develop`'a giren LOC_010).
- Bant zemini = 1.4 m düzlem ile 1.8 m kuadriğin yükseği (düzlemin altına inmez).
- `rover_navigation` 97/97, doğrulayıcılar 6/6.
- **Değişmeyenler:** eşikler, güvenlik zinciri, ROS contract.
- EXP_SURVEY_014 `develop`'a girerse aday, koşudan önce yeni `develop` üstüne taşınır ve `BASE` de o `develop` olur. Değişiklik aynı kalır; commit karmaları `nat028/CANDIDATE` ve `nat028/BASE` dosyalarına ve sonuca yazılır.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**P — eşli eğim:**
- `test_sim_terrain_slopes`, taban (`BASE`) ve aday (`CANDIDATE`) ×10'ar. Sıra dönüşümlü: tek turlarda taban önce, çift turlarda aday önce. Her geçişte yeniden derlenir.
- **P1:** aday ≥ **8/10** **ve** adayın düşüş sayısı ≤ tabanın düşüş sayısı − **2**.
- Bilgi: her `e_*` hedefinin bitiş noktası ve süresi; düşüş türü (rampa tepesi / köşe / diğer).

**B — tarama gerilemesi** (aday; NAT_027 B3 ve `survey_lidar` aynı eşiklerle):
- `test_sim_survey` ×3 ≥ 2/3; hiçbir koşuda küçük kutu "açık bilinmeyen alan" düşüşü yok.
- `test_sim_survey_lidar` ×3 ≥ 2/3.
- NAT_027'nin öteki B sonuçları (`mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `hazard_approach`, `ditch`, `colorized_points`, `navigation`, `hazard`, `ramp_over`) aynı gezinme farkıyla geçti. Burada yeniden koşulmaz; sürüm deneyi (EXP_RELEASE_009) hepsini yeniden koşar.

**A — doğal arazi** (P ve B geçerse; NAT_027'de hiç koşulmadı; eşikler NAT_027 ile aynı):
- 10 koşu: `hills` ×3, `mountain` ×3, `gullies` ×2, `rocky` ×2 (NAT_023/027 ile aynı sıra).
- A3 (taş): 0.15–0.20 m taş yakalama ≥ %36, 0.20–0.25 m ≥ %55 (`nat008/tools/live_eval.py`).
- A4 (yanlış engel): 0.10–0.15 m taş yakalama ≤ %25.
- A6: hiçbir koşuda ≥ 120 s sessiz takılma yok.
- A8 (güvenlik): devrilme durdurması (|roll|/|pitch| ≥ 28°) olan koşu ≤ 1/10. Her durdurma, yatma raporuyla sonuca yazılır.
- Bilgi: A1 doğal hedefler, A2 zirve, A7.

**W (bilgi):** `ridge` ×2, `benches` ×1, `basin` ×1.

**Karar:**
- P1, B ve A (A3, A4, A6, A8) geçerse aday `develop`'a girer (doğrulayıcılar 6/6).
- Ardından EXP_RELEASE_009 (yeni sürüm listesi, `slopes` ≥ 9/10 dahil) ön kaydedilir. `main` ve etiket için sahibin onayı istenir.
- Biri düşerse aday alınmaz; neden kaydedilir. P ya da B düşerse A ve W koşulmaz.
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası için (Gazebo çökmesi, derleme, ağ kopması).

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, `IGN_IP`/`GZ_IP` loopback (EXP_NET_002), tek Gazebo, `bash ~/ika_r18_runs/nat028/run.sh`.

**Sıra:** SURV014 (20:57'de başladı) → SURV014 kararı → `nat028/GO` → NAT_028 (`~/ika_r18_runs/v06/chain16.sh`).

### Veri öncesi ek (2026-12-17 00:04; NAT_028 koşusu başlamadı, ölçütler değişmez)

- EXP_SURVEY_014 `develop`'a girdi (`9039646`). Ön kayıttaki kurala göre aday yeni `develop` üstüne taşındı: `feature/nav-plane-max-quadric-r4` `e687d63` (`362412c`, `e687d63`). Gezinme betik ve test farkı `c30dbf1` ile aynı. `rover_navigation` 97/97, doğrulayıcılar 6/6.
- `nat028/CANDIDATE` = `e687d63`, `nat028/BASE` = `9039646`.

## Sonuç

**Koşu:** 2026-12-17 00:05:04 – 03:41:16, `bash ~/ika_r18_runs/nat028/run.sh` (`v06/chain16.sh`). Taban `9039646`, aday `e687d63`. Altyapı hatası yok, ikinci deneme yapılmadı.

**P — eşli eğim:** taban **10/10**, aday **10/10**.
- **P1 düştü.** Aday ≥ 8/10 koşulunu sağladı, ama taban hiç düşmediği için "adayın düşüşü ≤ tabanın düşüşü − 2" koşulu (0 ≤ −2) sağlanamaz. Aday bu örnekte `develop`'tan daha iyi değil.
- Bilgi, `e_30deg_top`: 20 koşunun hepsinde hedef kontrollü bırakıldı (status 6). Araç 30° rampaya hiç çıkmadı (en yüksek z 0.00–0.14 m) ve 3.7–4.1 m kala durdu. Bitiş yerleri:
  - taban: koridor (y ≈ 15.7) 6, batı köşe 2, doğu köşe 1, güney 1;
  - aday: koridor 6, doğu köşe 3, güney 1.

  v0.6'daki rampa tepesi sahte engel düşüşü iki tarafta da görülmedi.
- `develop`'ın v0.6'daki 7/10'u ile buradaki 10/10'u arasındaki fark bu örnekte açıklanamadı. Eşik sürüm deneyinde (EXP_RELEASE_009, `slopes` ≥ 9/10) yeniden ölçülecek.

**B — tarama gerilemesi (aday):** geçti, ama P1 düştüğü için karara etkisi yok.
- `test_sim_survey` 2/3. 3. koşuda iki test düştü:
  - `test_5_pillar_completed`: route-unreachable 1.4 m²;
  - `test_6_box_small_completed`: `partial`, route-unreachable 3.6 m², unknown 0.0 m², 20 hedef düştü, 18 probe `hole_not_reached`.

  Hiçbir koşuda "açık bilinmeyen alan" düşüşü yok. Küçük kutu koşusunun başında "backing 0.5 m out of a keep-out margin" için çalışan `backup`, "Collision Ahead - Exiting DriveOnHeading" ile hemen bitti.
- `test_sim_survey_lidar` 3/3.
- SURV014 geri çıkış izleri: `reverse_refused` 0. "stalled at … along its line" 13 / 22 / 11.

**A ve W:** ön kayda göre koşulmadı.

**Karar:** aday **alınmadı** (P1). `feature/nav-plane-max-quadric-r4` dalda kalır. Rampa tepesi sahte engeli yeniden görülürse dal tekrar değerlendirilir. Sıradaki adım: `develop` (`9039646`) ile EXP_RELEASE_009 ön kaydı.

# EXP_SURVEY_012 — sondajın kendi izinden geri çıkış (`reverse_refused`'un kök nedeni)

- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-16 02:42.
- Dayanak: "tamam hem otonomiyi hem de lidar renklendirme ve diğer şeyleri en iyiye getirene kadar durma", "benden haber de bekleme, onayımı da bekleme", "tamam devam et durmadan".
- Mod: `SIMULATION_ONLY`. Hiçbir zemin güvenli/temiz sayılmaz. Fiziksel hareket yok.

## Kanıt (değişiklikten önce)

- `reverse_refused` `test_sim_survey`'i dört ayrı alt türle düşürdü. Her biri ayrı ayrı düzeltildi:
  1. `228edcd`: çizgiye dönüş yoktu.
  2. EXP_TERRAIN_NAT_022: dönüşün kazanç eşiği kısa geri çıkışta hiç sağlanmıyordu.
  3. `fecb6ae`: geri çıkış uzunlukları yanlış sayılıyordu.
  4. **EXP_SURVEY_010 koşu 6** (`r13-pillar`): sondaj ucunda yön çizgiden **26.7°** saptı. Düz geri çıkışın ilk 0.1 m adımı sol arka köşede taranmamış 1 hücreye giriyordu; çizgiye dönüş de taranmamış yeri süpürüyordu.
- Ortak kök neden: Nav2 `BackUp` yalnız düz gider. Sondaj eğri biterse ya da ucunda dönerse, düz geri gidiş aracın az önce geçtiği şeridin dışına taşar. Tarama kuralı 3 buna izin vermez (yalnız taranmış zemin ya da aracın kendi izi), bu yüzden ret güvenli davranış.
- Düşüşü yalnız test görüyor: survey %100 bitiyor. Ama aynı test her aday ve sürüm kabulünün B aşamasında var, bu yüzden adayları rastgele bloke ediyor.

## Değişiklik

**Aday** `feature/survey-retrace-backout` `da352ff` = `c77b2fe` (EXP_SURVEY_010 adayı: tarama ağacında `EscapeBackUp` + `fecb6ae`) + izden geri çıkış.

- `rover_survey` sondaj ileri giderken gövde pozlarını kaydeder: 0.05 m ya da 0.05 rad aralıkla, `account_body` 5 Hz.
- Düz plan (gerekirse çizgiye dönüşle birlikte) istenen geri çıkışı karşılayamazsa iz yolu denenir. Bu yol, kayıtlı izin tersidir; her noktada gövde o noktadaki yönünü korur.
- Ön denetim `EvidenceGrid.retrace_allowed` iki şeyi sınar:
  - izin pozlarındaki ayak izi;
  - geri giden izleyicinin modellenmiş yörüngesi (`coverage.reverse_pursuit`: RPP, 0.4 m ileri bakış). Bu, izleyicinin iz yönünü bir anda almayıp yavaşça döndüğünü hesaba katar.
- Her ikisi de yalnız geçerli taranmış zemin ya da aracın kendi izi olan hücrelere yeni girebilir; belirti ya da yasak bölge hücresine giremez. **Tarama kuralı 3 değişmedi.** Yalnız uygun kısım sürülür.
- İz yolu yalnız düz plandan en az 0.2 m daha uzun geri çıkış sağlıyorsa seçilir. Düz plan tamamen reddedildiyse 0.05 m'den uzun her iz yolu seçilir.
- Sürüş: Nav2 `FollowPath` + yeni denetleyici kimliği `RetreatPath`, `precise_goal_checker` ile.
  - `RetreatPath` ayarları EXP_NAV_017'dekiyle aynı (RPP, `allow_reversing`, 0.2 m/s), yalnız ileri bakış 0.4 m (orada 0.6 m).
  - Kendi çarpışma denetimi kapalı: `BackUp` gibi, sondajı durduran engele değerken hiç hareket etmezdi.
  - `rover_vehicle` geri kapısı (yalnız gözlenmiş ve ölümcül olmayan zemine geri) ve Collision Monitor yürürlükte.
- **Değişmeyenler:** düz geri çıkışın yeterli olduğu durumlar, operatör ağaçları, eşikler, ROS contract (yeni konu, çerçeve ya da şema yok).
- Birim testleri: `rover_survey` 95/95. Yeni olanlar: iz pozları, izleyici modelinin ize yakınsaması, 27°/45° eğri biten sondajda tam geri çıkış, belirti/bölge/izsiz durumda ret.
- Çevrimdışı canlandırma (`test_coverage.curved_probe`): uçta 27–45° eğri biten sondajlarda düz plan 0–0.7 m, iz yolu 1.85 m'nin tamamı.
- Yerel CI doğrulayıcıları 6/6.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Ölçütler (hepsi):** EXP_SURVEY_010 ile aynı, artı güvenlik ölçütü E5.

- E1: `test_sim_survey` ×6 → **6/6 `PASSED`**. Hiçbir koşuda `reverse_refused` yok; hiçbir koşuda "body in keep-out after reaction" > 0 yok.
- E2: `test_sim_survey_lidar` ×3 → ≥ 2/3.
- E3: birer kez geçer: `test_sim_survey_faults`, `test_sim_survey_battery`, `test_sim_survey_detector_silence`, `test_sim_survey_localization`, `test_sim_gateway_survey`, `test_sim_hazard`.
- E4: `test_sim_terrain_hazard_approach` ×3 → ≥ 2/3.
- **E5 (güvenlik, yeni hareket):** hiçbir koşuda "body entered … unscanned cell(s) … during back-out retrace" satırı yok. İz yolunda gövde taranmamış yere girmemeli.
- **Bilgi (ölçüt değil):**
  - "retracing … of the probe's own track" sayısı; bu satır mekanizmanın çalıştığının kanıtı. SURV010'da kısaltma 3 ve ret 1 vardı, bu yüzden 9 koşuda birkaç kez görülmesi beklenir.
  - "not retraced" ve "retrace back-out <sonuç>" sayıları; `RetreatPath` hata satırları.
  - Düz `BackUp` "Collision Ahead" sayısı, "Exiting EscapeBackUp" sayısı, çizgiye dönüş sayısı.
  - Survey süreleri.

**Karar:**
- Hepsi geçerse aday `develop`'a girer (doğrulayıcılar 6/6). Bununla iki şey birlikte alınmış olur:
  - EXP_SURVEY_010'un sahip tarafından kabul edilmiş `EscapeBackUp` eki (koşulu bu adayla sağlanmış olur);
  - izden geri çıkış. Bu ikincisi bir davranış değişikliği: tarama ağacında yeni bir geri hareket türü. Sahibin "onayımı bekleme" talimatıyla alınır, DECISIONS.md'ye ek olarak yazılır, sahibe ilk dönüşünde bildirilir.
- Biri düşerse girmez; neden kaydedilir.
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası için (Gazebo çökmesi, derleme, ağ kopması). OOM ve saat sıçraması sayılmaz.
- Koşudan önce `develop`'a ilgili bir değişiklik girerse (ör. EXP_NET_002'nin test koşucusu düzeltmesi), aday koşudan önce yeni `develop` üstüne taşınır. Bu, ölçütleri değiştirmeyen ve tarihi yazılan bir veri öncesi ektir.

**Not:** E1'deki 6/6 güçlü bir kanıt değil (develop'ın survey geçme oranı ~%85). E5 ve mekanizma satırları, yeni hareketin güvenli çalıştığını ayrıca gösterir.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo, `bash ~/ika_r18_runs/surv012/run.sh` (aday `surv012/CANDIDATE`).

**Sıra:** NAT_024 → SURV011 → diagw → NET_002 → **SURV012** (`~/ika_r18_runs/v06/chain10.sh`, chain9 bittikten sonra).

## Sonuç (2026-12-16 12:23) — **ALINMADI** (E1 düştü)

Koşu `da352ff`, 09:09:26–12:23:11, `~/ika_r18_runs/surv012`. NET_002 koşu başladıktan sonra `develop`'a girdi; aday taşınmadı.

| Ölçüt | Sonuç | Karar |
|---|---|---|
| E1 `test_sim_survey` ×6 = 6/6, `reverse_refused` yok | **5/6**: koşu 4 `test_6_box_small` `reverse_refused` | **düştü** |
| E2 `survey_lidar` ×3 ≥ 2/3 | 3/3 | geçti |
| E3 altı test birer kez | 6/6 | geçti |
| E4 `hazard_approach` ×3 ≥ 2/3 | 3/3 | geçti |
| E5 iz yolunda taranmamış hücreye giriş yok | 0 satır | geçti |

- Mekanizma bir kez çalıştı: koşu 3, `r13-pillar`. Düz geri çıkış 0.20/0.52 m'ydi; izden 0.43 m geri çıktı (yön −22.4°). Hata ya da taranmamış giriş yok.
- **Düşüşün nedeni (koşu 4, sondaj 7/8):**
  - Sondaj 24 s ilerledi; "Failed to make progress" ile bitti.
  - Araç çizgiden 0.09 m yanda, ama yönü **22.8°** sapmış. Hem iz yolu hem düz geri çıkış 0.00 m; çizgiye dönüşe izin vardı ama dönünce de geri yol yoktu.
  - Çevrimdışı canlandırma: gövde burnu yakınındaki bir nokta etrafında dönerse merkez yana kayar (23°'de 0.33 m). Geri giden izleyici yana kayan yolu izleyemez. Merkez etrafında dönüş bu sonucu vermiyor.
  - İz yolu bu alt türü çözmüyor; sondaj dönmeye başladığı anda kesilmeli.
- Bilgi:
  - Çizgiye dönüş 21 kez, düz `BackUp` "Collision Ahead" 1 kez, `EscapeBackUp` çıkışı 0.
  - Diğer "unscanned cell(s)" satırları: düz sondaj 4, batarya dönüşü 3, dedektör bekleme 3, düz geri çıkış 1. Bu satırlar `develop`'ta da görülüyor.
- **Karar:** aday `develop`'a girmez. `EscapeBackUp` eki (EXP_SURVEY_010) bu adayla birlikte bekliyor; DECISIONS.md eki yazılmadı.
- Devamı: **EXP_SURVEY_013** (`5ac21e1`). `da352ff` üstüne sondaj yön sınırı (5°) ekleniyor; kuyrukta NAT_027'den sonra.

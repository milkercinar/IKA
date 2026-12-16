# EXP_SURVEY_013 — sondaj yön sınırı (`reverse_refused`'un SURV012'de kalan alt türü)

- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-16 12:20.
- Dayanak: "tamam devam et, durma ve benden haber bekleme", "benden haber de bekleme, onayımı da bekleme", "şu ana kadar yaptığımız şeyleri incele ve en iyi hale getirmeye çalış".
- Mod: `SIMULATION_ONLY`. Hiçbir zemin güvenli/temiz sayılmaz. Fiziksel hareket yok.

## Kanıt (değişiklikten önce)

- EXP_SURVEY_012 koşu 4 (`r13-box-small`, hole pass 1, sondaj 7/8):
  - Sondaj 24 s ilerledi; "Failed to make progress" ile durdu.
  - Araç (9.51, −1.96) noktasında, çizgiden yalnız 0.09 m yanda, ama yönü çizgiden **22.8°** sapmış.
  - İz yolu 0.00 m ("not retraced"), düz geri çıkış 0.00 m. Sonuç `reverse_refused`.
  - Engele dayanan araçta `rover_vehicle` yalnız ileri hareketi sıfırlar; izleyici gövdeyi döndürmeye devam eder.
- Çevrimdışı canlandırma: düz sondaj ucunda gövde burnunun yakınında bir nokta etrafında dönerse ne oluyor?
  - Gövde merkezi yana kayar: 23°'de 0.33 m.
  - Geri giden izleyici yana kaymış bir yolu izleyemez, arka köşe taranmamış yere girer.
  - Ölçülen iz yolu: ≤ 8°'de 1.8 m'nin tamamı; 12°'de 0.3 m; ≥ 16°'de 0.
  - Merkezi etrafında dönerse iz yolu tam kalır. Gerçek dönüş noktası logda yok; burun etrafında dönüş, bulguyla uyumlu (dönüşe izin var, düz adım ret) tek canlandırma.
- `~/ika_r18_runs` altındaki `test_sim_survey` koşularında 12 düşüş var; bunların 7'si `reverse_refused` (nav009, v05, surv009, surv010, nat022, nat023, surv012).
  - Ret satırında yön bilgisi olan 5'inin imzası aynı: sondaj ucunda yön çizgiden 7.5–26.7° sapmış.
  - Engellenen hücre her seferinde arka köşede (gövde çerçevesinde u −0.65…−0.75 m).
  - nav009 ve v05 satırları eski biçimde, yön bilgisi yok.

## Değişiklik

**Aday** `feature/survey-probe-turn-limit` `8647d48` = `origin/develop` `4ccf12c` + `feature/survey-align-retrace` `5e8736f`. `5e8736f`, `da352ff` (EXP_SURVEY_012 adayı, `EscapeBackUp` eki dahil) üstüne tek bir değişiklik ekler:

- Düz sondajın `watch` döngüsü (0.1 s) yönü izler. Yön, sondaj başladığındakinden `PROBE_MAX_TURN_DEG` = **5°** fazla saparsa sondaj biter (`turned_off_line`) ve bunu bir satırla loglar. Bu değer bir yer tutucu, ayarlanmış değil.
- Ardından geri çıkış her kısmi sondajdaki gibi çalışır: düz plan, gerekirse iz yolu. Tarama kuralı 3 değişmedi.
- Yasak bölgeden kaçış sürüşleri (`follow_straight` aynı fonksiyon) bu sınırla bitirilmez.
- **Değişmeyenler:** eşikler, operatör ağaçları, ROS contract (yeni konu, çerçeve ya da şema yok).
- Birim testleri: `rover_survey` 96/96. Yeni test: burun etrafında ≤ 8° dönüşte geri çıkış tam, ≥ 16°'de iz yolu reddedilir (üç dönüş noktası).
- Yerel CI doğrulayıcıları 6/6.

**Bedeli:** engelde dönmeye başlayan sondaj daha erken biter. Bu, sondajın ulaştığı mesafeyi kısaltabilir ve "beyond detector reach" alanını artırabilir. Bu yüzden ölçütler survey'in tamamlanmasını da istiyor.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Ölçütler (hepsi):** EXP_SURVEY_012 ile aynı.

- E1: `test_sim_survey` ×6 → **6/6 `PASSED`**. Hiçbir koşuda `reverse_refused` yok; hiçbir koşuda "body in keep-out after reaction" > 0 yok.
- E2: `test_sim_survey_lidar` ×3 → ≥ 2/3.
- E3: birer kez geçer: `test_sim_survey_faults`, `test_sim_survey_battery`, `test_sim_survey_detector_silence`, `test_sim_survey_localization`, `test_sim_gateway_survey`, `test_sim_hazard`.
- E4: `test_sim_terrain_hazard_approach` ×3 → ≥ 2/3.
- E5 (güvenlik): hiçbir koşuda "body entered … unscanned cell(s) … during back-out retrace" satırı yok.
- **Bilgi (ölçüt değil):**
  - "turned_off_line" satır sayısı ("deg off its line after … before the body turns off its own strip"). Mekanizmanın ne sıklıkla devreye girdiğini gösterir.
  - Retrace, "not retraced", düz geri çıkış ve `EscapeBackUp` sayıları (SURV012 ile aynı).
  - Survey süreleri ve "beyond detector reach" alanları (bedelin ölçüsü).

**Karar:**
- Hepsi geçerse aday `develop`'a girer (doğrulayıcılar 6/6). Bununla üç şey birlikte alınmış olur:
  - EXP_SURVEY_010'un sahip tarafından kabul edilmiş `EscapeBackUp` eki;
  - izden geri çıkış;
  - sondaj yön sınırı.
- İkinci ve üçüncüsü tarama ağacında davranış değişikliği. Sahibin "onayımı bekleme" talimatıyla alınır, DECISIONS.md'ye ek olarak yazılır, sahibe ilk dönüşünde bildirilir.
- Biri düşerse girmez; neden kaydedilir.
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası için (Gazebo çökmesi, derleme, ağ kopması). OOM ve saat sıçraması sayılmaz.
- Koşudan önce `develop`'a ilgili bir değişiklik girerse (LOC_010 ya da NAT_027 adayı), aday koşudan önce yeni `develop` üstüne yeniden birleştirilir. Bu, ölçütleri değiştirmeyen ve tarihi yazılan bir veri öncesi ektir.

**Not:** E1'deki 6/6 güçlü bir kanıt değil (develop'ın survey geçme oranı ~%85). Survey düşüşlerinin yarıdan fazlası (12'de 7) `reverse_refused` olduğu için, bu düzeltme tutarsa geçme oranının artması beklenir. Ama 6 koşu bunu kanıtlamaya yetmez.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, `IGN_IP`/`GZ_IP` loopback (EXP_NET_002), tek Gazebo, `bash ~/ika_r18_runs/surv013/run.sh` (aday `surv013/CANDIDATE`).

**Sıra:** SURV012 → LOC_010 → NAT_027 → **SURV013** (`~/ika_r18_runs/v06/chain13.sh`, chain12 bittikten sonra).

**Veri öncesi ek (2026-12-16 13:09):** LOC_010 `develop`'a girdi (`2108680`). Ön kayıttaki kurala göre aday yeni `develop` ile birleştirildi: `1afde49` (`surv013/CANDIDATE`). Ölçütler değişmedi. NAT_027 de koşudan önce alınırsa aynı işlem tekrarlanır.

## Sonuç

(koşudan sonra)

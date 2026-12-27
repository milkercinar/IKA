# Worklog - Ground Station

## 2026-12-24 - GS-DOG-LABEL-REMOVE-001 "Köpek" etiketi kaldırıldı

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (değişiklik, kayıt taslağı). Zeynep Mac'te uyguladı.
- Görev: `GS-DOG-LABEL-REMOVE-001`, branch `feature/gs-dog-label-remove`
- Yapılanlar: `detections.ts` `CLASS_INFO.dog` + yorum, köpek testi, `types.ts` yorumu, README satırları kaldırıldı; FREEZE notu, TESLIM satırına not.
- Contract etkisi: Yok.
- Sonraki adım: PR merge.

## 2026-12-22 - GS-RTK-PREP-001 RTK ve harita bağı hazırlığı

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (öneri, kod, test, kayıt taslağı). Zeynep Mac'te uyguladı.
- Görev: `GS-RTK-PREP-001`, branch `feature/gs-rtk-prep`
- Yapılanlar: şemalar + örnekler + validatorlar (MQTT 1.3.0 önerisi), Fake Rover `--rtk`/`--rtk-offset`/harita bağı, backend `gnss.py` fark ölçümü ve rapor, ekran RTK halkası/çip; TESLIM H5, kılavuz, FREEZE notu, Oğuzhan'a HANDOFF. GS-HANDOFF-UPDATE-001 kaydı DONE.
- Contract etkisi: MQTT 1.2.0 -> 1.3.0 önerisi (eklemeli); Rover Core onayıyla merge.
- Sonraki adım: Oğuzhan onayı; TURAN uyanınca `turan_day.py`.

## 2026-12-22 - GS-ANY-COMPUTER-001 Her bilgisayarda tek komut

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (araçlar, test, kayıt taslağı). Zeynep Mac'te uyguladı.
- Görev: `GS-ANY-COMPUTER-001`, branch `feature/gs-any-computer`
- Yapılanlar: `tools/gs_start.py`, `tools/gs_test.py`; `tools/gcs_latency.py` `mapping_cloud` ayrı sayılır (+ test); kılavuz "Kısa yol" ve üç işletim sistemi kurulumu, TESLIM H11 notu, FREEZE araç listesi.
- Contract etkisi: Yok.
- Sonraki adım: PR merge; Oğuzhan'ın bilgisayarında `turan_day.py` ve sunum provası.

## 2026-12-17 - GS-HANDOFF-UPDATE-001 Teslim paketi güncellemesi

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (belgeler, betik). Zeynep Mac'te çalıştırdı.
- Görev: `GS-HANDOFF-UPDATE-001`, branch `feature/gs-handoff-update`
- Yapılanlar: TESLIM.md, DEMO_PAKETI.md, kılavuz; teslim klasörü + zip, EXP_GCS_008 kaydı yeniden. GS-DOG-LABEL-001 kaydı DONE.
- Contract etkisi: Yok.
- Sonraki adım: PR merge; TURAN uyanınca `turan_day.py`.

## 2026-12-17 - GS-DOG-LABEL-001 "Köpek" etiketi

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, test, kayıt taslağı). Zeynep Mac'te uyguladı.
- Görev: `GS-DOG-LABEL-001`, branch `feature/gs-dog-label`
- Yapılanlar: `detections.ts` dog -> Köpek (`animal`), renkler (`styles.css`, `scene3d.ts`), test; README, FREEZE notu, AI HANDOFF'a not. GS-TURAN-DAY-001 kaydı DONE. frontend 149 + build (bulut).
- Contract etkisi: Yok.
- Sonraki adım: PR merge; teslim paketini güncelle.

## 2026-12-17 - GS-TURAN-DAY-001 TURAN günü aracı

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (araç, test, kayıt taslağı). Zeynep Mac'te uyguladı.
- Görev: `GS-TURAN-DAY-001`, branch `feature/gs-turan-day`
- Yapılanlar: `tools/answer_time.py`, `tools/turan_day.py`, `tests/test_turan_day.py`, EXP_GCS_009.md + ham sonuç; TESLIM H2/H11 notu ve iki-backend bilinen davranışı, kılavuzda "TURAN günü", FREEZE araç listesi. GS-AREA-3D-001 kaydı DONE.
- Contract etkisi: Yok.
- Sonraki adım: PR merge; TURAN uyanınca `turan_day.py`.

## 2026-12-17 - GS-AREA-3D-001 3B haritada tarama alanı çizme

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, test, kayıt taslağı). Zeynep Mac'te uyguladı.
- Görev: `GS-AREA-3D-001`, branch `feature/gs-area-3d`
- Yapılanlar: `CloudView.tsx` "Alan çiz", `survey.ts` `cornerFrom3D`/`drawHint` (+test), `App.tsx` ortak taslak ve 3B sekmesinde Görev komutları; kılavuz, README, FREEZE notu. GS-FAKE-SCENARIOS-002 kaydı DONE. frontend 148 + build (bulut).
- Contract etkisi: Yok.
- Sonraki adım: PR merge; TURAN uyanınca Gazebo tekrarları.

## 2026-12-17 - GS-FAKE-SCENARIOS-002 Fake Rover eksik senaryolar

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, test, kayıt taslağı). Zeynep Mac'te uyguladı.
- Görev: `GS-FAKE-SCENARIOS-002`, branch `feature/gs-fake-scenarios`
- Yapılanlar: `survey.py` + `fake_rover.py` üç senaryo, `test_survey.py` yeni testler; GS `failures.py`/`failures.ts` sağlık kodlarına Türkçe metin; README, kılavuz, FREEZE notu. GS-SURVEY-HISTORY-001 kaydı DONE. Fake Rover 50, frontend 146 + build, backend 261 passed (bulut).
- Contract etkisi: Yok.
- Sonraki adım: PR merge; 3B görünümde tarama alanı çizme.

## 2026-12-17 - GS-SURVEY-HISTORY-001 Rota ve şüpheli nokta geçmişi

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, test, kayıt taslağı). Zeynep Mac'te uyguladı.
- Görev: `GS-SURVEY-HISTORY-001`, branch `feature/gs-survey-history`
- Yapılanlar: `revisions` tablosu (yalnız ekleme, tablo sürümü 2), `state.py` rota/nokta revizyonları, raporda iki bölüm, `test_survey_history.py`. GS-SMALL-FIXES-001 kaydı DONE (PR #72). backend 260 passed (bulut).
- Contract etkisi: Yok.
- Sonraki adım: PR merge; Fake Rover eksik senaryolar.

## 2026-12-17 - GS-SMALL-FIXES-001 TESLIM H2 ve H4

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, test, kayıt taslağı). Zeynep Mac'te uyguladı.
- Görev: `GS-SMALL-FIXES-001`, branch `feature/gs-small-fixes`
- Yapılanlar: `GS_NO_ANSWER_S` (H2), `GS_HTTP_REMOTE=allowed` koruması (H4), `test_small_fixes.py`, belgeler. GS-MISSION-DB-001 kaydı DONE (PR #71). backend 255 passed (bulut).
- Contract etkisi: Yok (iki yapılandırma anahtarı).
- Sonraki adım: PR merge.

## 2026-12-17 - GS-MISSION-DB-001 Görevleri SQLite'a kalıcı kaydetme

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, test, kayıt taslağı). Zeynep Mac'te uyguladı.
- Görev: `GS-MISSION-DB-001`, branch `feature/gs-mission-db`
- Yapılanlar: `store.py` (SQLite: `missions` + `events` tabloları), `state.py`/`events.py` yazar ve açılışta geri okur, rapor olayları tüm geçmişten, rapor kaynağı görevin kendi olaylarından; `GS_DB`; araçlar kendi veritabanını kullanır; EXP_GCS_008'e S7b. TESLIM H3 ve H6 kapandı. GS-REPORT-EXPORT-001 kaydı DONE. backend 239 passed; frontend 145 passed + build; EXP_GCS_008 12/12 (bulut).
- Contract etkisi: MQTT yok. HTTP/WS uçları, alanlar ve hata kodları değişmedi; yeni yapılandırma anahtarı `GS_DB`.
- Sonraki adım: PR merge; H2/H4.

## 2026-12-04 - GS-REPORT-EXPORT-001 Görev raporu CSV/PDF dışa aktarma

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, test, kayıt taslağı). Zeynep Mac'te uyguladı.
- Görev: `GS-REPORT-EXPORT-001`, branch `feature/gs-report-export`
- Yapılanlar: Backend `report.py` (rapor yapısı, CSV) + `pdf.py` (bağımlılıksız Türkçe PDF), `GET /api/missions/{id}/report.csv|pdf`, `MISSION_NOT_FOUND`; ekranda `ReportPanel` (görev seç, PDF/CSV indir). Kılavuz, README'ler, openapi.json, UI_CONTRACT_FREEZE.md güncellendi. backend 226 passed; frontend 145 passed + build (bulut).
- Contract etkisi: MQTT yok. HTTP'ye eklemeli iki salt-okunur uç + bir hata kodu.
- Sonraki adım: PR merge; Gazebo göreviyle rapor denemesi.

## 2026-12-04 - GS-MEASURE-3D-001 3B haritada mesafe ve alan ölçme

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, test, kayıt taslağı). Zeynep Mac'te uyguladı.
- Görev: `GS-MEASURE-3D-001`, branch `feature/gs-measure-3d`
- Yapılanlar: 3B görünümde "Ölç" düğmesi: tıklanan harita noktaları arasında mesafe (toplam, son parça, yatay, yükseklik farkı) ve alan (üstten m², çevre, kesişme uyarısı); Geri al / Temizle / Kapat. `frontend/src/measure.ts` + testleri. Kılavuz güncellendi. backend 219 passed (değişmedi); frontend 141 passed + build (Mac).
- Contract etkisi: Yok (yalnız ekran, hiçbir şey gönderilmez).
- Sonraki adım: PR merge; görev raporu dışa aktarma.

## 2026-12-03 - GS-FAILURE-REASONS-001 Türkçe başarısızlık sebepleri ve "Sırt çantası"

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, test, kayıt taslağı). Zeynep Mac'te uyguladı.
- Görev: `GS-FAILURE-REASONS-001`, branch `feature/gs-failure-reasons`
- Yapılanlar: Başarısız görevin `error_code`'u Türkçe (Görev durumu kartı, geçmiş, olay kaydı; "Hedefe X.X m kala durdu", Ayrıntı'da kod + İngilizce detail; bilinmeyen kod olduğu gibi). `backpack` = "Sırt çantası" (simülasyonda "(test işaret nesnesi)"). `tools/failure_reasons_demo.py`. backend 219 passed; frontend 128 passed + build (Mac).
- Contract etkisi: Yok (yalnız ekran metinleri).
- Sonraki adım: PR merge.

## 2026-12-04 - GS-LIVE-MAP-001 Canlı 3B harita paneli ve MQTT sözleşmesi 1.2.0

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, test, belge, kayıt taslağı). Zeynep Mac'te uyguladı, ekranı kontrol etti ve uçtan uca kontrolü koşturdu.
- Görev: `GS-LIVE-MAP-001`, branch `feature/gs-live-map` (HANDOFF 2026-12-03, Zeynep 2; ADR 2026-12-03)
- Yapılanlar: Sözleşme 1.2.0: `mapping_cloud` (`rover/{rover_id}/mapping/cloud`, qos 0, retain false). Backend yalnız son haritayı tutar, `GET /api/map/live` ile verir (anlık durum, WebSocket ve olay kaydı dışında). 3B panel varsayılan canlı harita (yüksekliğe göre renk, harita yaşı, 15 sn'den eskiyse "bayat"), istenirse kayıtlı örnek. Fake Rover gittiği yerin çevresini örnek bulut olarak 5 sn'de bir yayınlar. 12 konu testleri 13. `gs_e2e_check.py` D13. backend 215 passed; Fake Rover 43 passed; frontend 120 passed + build (Mac). gs_e2e_check demo 13/13 geçti (Mac, Fake Rover; D13 canlı 3B harita panele geliyor, anlık durumda değil).
- Contract etkisi: MQTT registry 1.1.0 -> 1.2.0 (ek konu; payload 1.0.0 ve var olan konular aynı). Ground Station HTTP'ye ek uç `GET /api/map/live` (UI_CONTRACT_FREEZE "Additive changes").
- Sonraki adım: PR merge; Gazebo'da canlı harita denemesi TURAN uyanınca.

## 2026-12-03 - GS-OPS-LAYOUT-FIX-001 Operasyon ekranı görünüm düzeltmesi

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, test, kayıt taslağı). Zeynep Mac'te uyguladı ve ekranı kontrol etti.
- Görev: `GS-OPS-LAYOUT-FIX-001`, branch `feature/gs-ops-layout-fix`
- Yapılanlar: Üst sekmeler tek satır; 3B bulut ortalanıp kutuya sığıyor (uzak tek tük noktalar yok sayılır); 2B harita kutuyu dolduruyor; "Gateway ?" yerine "Gateway bilinmiyor" ve otomatik yeniden sorma. frontend 111 passed + build (Mac).
- Contract etkisi: Yok (yalnız görünüm).
- Sonraki adım: PR merge.

## 2026-12-03 - GS-H1-ORPHANED-001 H1: yeniden başlayan roverın unuttuğu görev

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, test, kayıt taslağı). Zeynep Mac'te uyguladı ve EXP_GCS_008'i yeniden koşturdu.
- Görev: `GS-H1-ORPHANED-001`, branch `feature/gs-h1-orphaned-mission`
- Yapılanlar: Rover 5 sn `idle` bildirip görevden söz etmezse görev `orphaned_after_s` notu alır, `mission_orphaned` uyarısı, ekranda "sonuç gelmedi", aktif sayılmaz. EXP_GCS_008'e S3b. backend 207 passed; frontend 104 passed + build. EXP_GCS_008: PASSED, 11/11 kontrol geçti (S0–S8 ve H1 için S3b: rover, broker ve backend kesintisi ve dönüşü ekranda görüldü, unutulan görev aktif kalmadı).
- Contract etkisi: Yok (görev nesnesine Ground Station notu).
- Sonraki adım: PR merge; Gazebo tekrarları TURAN uyanınca.

## 2026-12-03 - GS-HANDOFF-001 teslim paketi (W14) ve bağlantı kopması ekran kaydı (W13)

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, belgeler, kayıt aracı, test, kayıt taslağı). Zeynep Mac'te uyguladı ve EXP_GCS_008'i koşturdu.
- Görev: `GS-HANDOFF-001`, branch `feature/gs-handoff-package`
- Yapılanlar: Kaynak etiketleri (frontend `sources.ts`, `SourceTag.tsx`; backend olaylarında `source`; CSV `source` sütunu). `backend/openapi.json` + `schema_export.py` + `test_handoff.py`. `tools/gs_screen_record.py` (EXP_GCS_008). `KULLANIM_KILAVUZU.md`, `TESLIM.md`, `DEMO_PAKETI.md`. backend 203 passed; frontend 103 passed + build (A'da geçti). EXP_GCS_008: PASSED, 10/10 kontrol geçti (S0–S8: rover, broker ve backend kesintisi ve dönüşü ekranda görüldü).
- Contract etkisi: Yok (MQTT/şema aynı; olay nesnesine geriye uyumlu `source` alanı).
- Sonraki adım: PR merge; H1 düzeltmesi; Gazebo tekrarları TURAN uyanınca.

## 2026-12-02 - GS-GATEWAY-ENDPOINT-001 fiziksel Gateway adres ayarı (W10)

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, prova aracı, test, kayıt taslağı). Zeynep Mac'te uyguladı ve EXP_GCS_007'yi koşturdu.
- Görev: `GS-GATEWAY-ENDPOINT-001`, branch `feature/gs-gateway-endpoint`
- Yapılanlar: Backend `GS_GATEWAY` + `ground_station/gateways/*.env` (fake.env, gazebo/physical örnekleri; yerel kopyalar git dışı), isteğe bağlı MQTT TLS (CA dosyası), boş adreste açılmama, `gateway.py` + `GET /api/gateway`, fiziksel hareket kilidi (`PHYSICAL_MOTION_BLOCKED`, Dur serbest, `GS_PHYSICAL_MOTION=allowed` yalnız kabuktan). `ground_station/tools/gateway_check.py` (check / rehearsal / report). Frontend üst çubukta Gateway etiketi, Ayarlar'da Gateway sütunu. UI contract dondurma belgesi ve testi. backend 190 passed; frontend 97 passed + build (A'da geçti). EXP_GCS_007: PASSED, 24/24 kontrol geçti (fake 5/5, fiziksel prova TLS+şifre 8/8, kilit açık 3/3, yanlış şifre 3/3, yanlış sertifika 3/3, adres boş 1/1, UI contract aynı 1/1).
- Contract etkisi: Yok (MQTT/şema aynı; yeni uç ve hata kodu yalnız Ground Station HTTP'sinde).
- Sonraki adım: PR merge; W11 fiziksel Gateway değerleri gelince `physical.env` + `gateway_check.py check`.

## 2026-12-02 - GS-E2E-DEMO-001 uçtan uca demo, kullanıcı hataları ve video (W09)

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, ölçüm aracı, test, kayıt taslağı). Zeynep Mac'te uyguladı ve EXP_GCS_006'yı koşturdu.
- Görev: `GS-E2E-DEMO-001`, branch `feature/gs-e2e-demo`
- Yapılanlar: `ground_station/tools/gs_e2e_check.py` (demo, hatalar, rover/broker/kamera/MediaMTX kesintileri; aiortc ile gerçek WebRTC oynatma). Backend `POLYGON_INVALID`, yanıtsız görev uyarısı, "yok say" güvenlik atlatma reddi; frontend düğme kilidi ve "yanıt yok" rozeti; fake kamera SIGTERM'de ffmpeg'i durdurur. backend 159 passed, Fake Rover 34 test (A'da geçti), frontend  + build. EXP_GCS_006: 46/46 kontrol geçti (uçtan uca demo 12/12, kullanıcı hataları 12/12, rover kesintisi 5/5, broker kesintisi 7/7, video 10/10).
- Contract etkisi: Yok.
- Sonraki adım: PR merge; TURAN uyanınca Gazebo koşusu; W10 fiziksel Gateway endpoint konfigürasyonu.

## 2026-12-02 - GS-VOICE-DRAFTS-001 sesli/yazılı istekten görev taslağı (W08)

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, test, kayıt taslağı). Zeynep Mac'te uyguladı ve ekranda denedi.
- Görev: `GS-VOICE-DRAFTS-001`, branch `feature/gs-voice-drafts`
- Yapılanlar: Backend `drafts.py` (kural tabanlı Türkçe ayrıştırıcı, 2 dk ömür, tek onay) ve `/api/drafts` uçları; olay kaydına taslak oluşturma/onay/ret. Frontend "Sesli İstek" sekmesi (Web Speech API mikrofonu, yazı kutusu, taslak kartı, harita önizlemesi). Backend 136 (+2 broker), frontend 92 test; Fake Rover ile uçtan uca denendi. Mac Safari mikrofonu Türkçe tanıdı; "X5Y3" gibi bitişik yazımı ayıran düzeltme eklendi.
- Contract etkisi: Yok.
- Sonraki adım: PR merge; W09 tam simülasyonda sesli görev açıklaması.

## 2026-12-01 - GS-TURAN-GROUND-LAYOUT-001 TURAN Ground ekran düzeni (W10)

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, test, kayıt taslağı). Zeynep referans tasarımı seçti, Mac'te uyguladı ve Fake Rover ile denedi.
- Görev: `GS-TURAN-GROUND-LAYOUT-001`, branch `feature/gs-turan-ground-layout`
- Yapılanlar: Üst çubukta 6 sekme ve bağlantı kutusu; Operasyon ızgarası; yeni paneller RoverCard, QuickCommands (+ modül kartı, E-stop notu), MissionCommands, MissionStatus, MissionList, Harita katmanları listesi, Modüller ve Ayarlar sayfaları; harita araç sütunu ve yakınlaştırma; kamera kaynak listesi; küçük 3B panel ve bilgi kutusu; kısa uyarı listesi. Eksik veri için tek yerde neden metni (`operation.ts`).
- Contract etkisi: Yok.
- Sonraki adım: PR merge; W10 hata toplama ve teslim belgeleri.

## 2026-12-01 - GS-PARITY-LATENCY-001 eşitlik ve gecikme ölçümü (W09)

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, ölçüm aracı, test, kayıt taslağı). Zeynep Mac'te uyguladı ve ölçümleri koşturdu.
- Görev: `GS-PARITY-LATENCY-001`, branch `feature/gs-parity-latency`
- Yapılanlar: Fake Rover tamamlama kuralı ve keep-out yeniden planlaması Gazebo ile eşitlendi (EXP_GCS_003 Bulgu 1); düşük batarya tepkisi eşitlendi; `gcs_latency.py` ölçüm aracı; MQTT soketlerinde `TCP_NODELAY` ve geliştirme broker ayarı. EXP_GCS_004 3/3; EXP_GCS_005 A PASSED (rover->ekran p95 10.1 ms, durdur p95 10.0 ms), B PASSED (p95 9.6 ms, durdur p95 11.2 ms), 673 mesajda kayıp/değişen 0.
- Contract etkisi: Yok.
- Sonraki adım: TURAN uyanınca Gazebo ölçümü; W10.

## 2026-12-01 - GS-LIVE-CAMERA-001 canlı ön kamera (W08)

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, test, kayıt taslağı). Zeynep video yolunu seçti, Mac'te uyguladı ve sahte kamerayla canlı denedi.
- Görev: `GS-LIVE-CAMERA-001`, branch `feature/gs-live-camera`
- Yapılanlar: Kamera -> RTSP -> MediaMTX -> WebRTC -> tarayıcı; backend `GET /api/video` yalnız adres verir; `rover-mock-camera` sahte kamera; tespit paneli videonun üstüne kutu çiziyor, kopmada "Kamera yayını yok" ve kendiliğinden yeniden bağlanma.
- Contract etkisi: Yok. `VIDEO_TRANSPORT` ortak şablonda TBD, ekip kararı Oğuzhan'da.
- Sonraki adım: W09 eşitlik ve gecikme ölçümü.

## 2026-12-01 - GS-HAZARD-OVERLAY-001 dedektör tehlike overlay'i (W07)

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, test, kayıt taslağı). Zeynep Mac'te uyguladı ve Fake Rover ile canlı denedi.
- Görev: `GS-HAZARD-OVERLAY-001`, branch `feature/gs-hazard-overlay`
- Yapılanlar: Şüpheli noktalar silinmiyor (listeden çıkan gri/kesikli); kamera görüş üçgeni ve nesne yön çizgileri (mesafe yok); Tarama / Şüpheli / Kamera katman düğmeleri (2B+3B); nokta listesi ve vurgu; backend olay kaydında nokta denetim izi.
- Contract etkisi: Yok.
- Sonraki adım: W08 canlı kamera.

## 2026-11-30 - GS-SURVEY-FIXES-001 şüpheli sayacı ve asılı görev kartı

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, test, kayıt taslağı). Zeynep Mac'te uyguladı.
- Görev: `GS-SURVEY-FIXES-001`, branch `feature/gs-survey-mission-fixes`
- Yapılanlar: Tarama paneli rover'ın şüpheli bölge sayısını ve haritaya gelen noktaları ayrı gösteriyor; sim yeniden başlayınca kalan eski görev `superseded_by` ile aktif sayılmıyor ("sonuç gelmedi").
- Contract etkisi: Yok.
- Sonraki adım: W07.

## 2026-11-30 - GS-G03-GAZEBO-001 G03 Gazebo taraması

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (adımlar, komutlar, kayıt taslağı). Zeynep TURAN ve Mac'te çalıştırdı.
- Görev: `GS-G03-GAZEBO-001`, branch `feature/g03-gazebo-kaydi`
- Yapılanlar: TURAN Gazebo + Nav2 + Gateway (home 0,0), Mac GS'den 10 m² alan; görev completed %100, 8 m² tarandı, ulaşılamayan 0, 1 şüpheli küme, ~7 dk. Model açıkken işlemci yetişmedi (missed rate 32, abort), modelsiz geçti.
- Contract etkisi: Yok.
- Sonraki adım: Şüpheli sayacı ve asılı görev kartı düzeltmesi; W07.

## 2026-11-30 - GS-LIVE-DETECTIONS-001 Canlı model tespitleri GS ekranında

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (adımlar, komutlar, kayıt taslağı). Zeynep TURAN ve Mac'te çalıştırdı.
- Görev: `GS-LIVE-DETECTIONS-001`, branch `feature/gs-live-detections-check`
- Yapılanlar: TURAN'da Gazebo + RF-DETR + Gateway (`detections:=true`), Mac GS `MQTT_HOST=100.116.115.40`. Panelde İnsan %94 ve İşaret nesnesi %92 doğrulandı, reddedilen 0.
- Çalıştırılmayanlar: Docker GPU (toolkit yok), navigation/tarama.
- Contract etkisi: Yok.
- Sonraki adım: G03 Gazebo provası TURAN'da.

## 2026-11-26 - GS-HARDWARE-GNSS-001 W06 donanım teslim durumu + düşük GNSS fix koruması

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, test ve bu kaydın taslağı; önce bulutta çalıştırıldı). Zeynep değişikliği betikle ekledi, testleri ve canlı denemeyi Mac'inde yaptı.
- Görev: `GS-HARDWARE-GNSS-001`, branch `feature/ground-station-hardware-gnss`
- Yapılanlar: `GET /api/hardware` + "Donanım teslim durumu" paneli (Ölçüldü / Geldi, ölçülmedi / Gelecek / Gelmedi, bom.yaml salt okunur). `GET /api/gnss` + düşük fix koruması: RTK fixed yoksa WGS84 sayıları gizlenir, uyarı çıkar, WGS84 hedefi `409 GNSS_FIX_LOW`, olay kaydına `gnss_fix_low`. Fake Rover `--wgs84` deneme seçeneği.
- Çalıştırılmayanlar: Gazebo regresyonu (TURAN çevrimdışı).
- Contract etkisi: Yok (fix alanı yok, koruma hep açık).
- Sonraki adım: PR merge; TURAN açılınca Gazebo regresyonu.

## 2026-11-26 - GS-G03-REHEARSAL-001 G03 uçtan uca prova (GS + Fake Rover)

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (prova planı, betikler, kayıt taslağı). Provayı Zeynep Mac'inde yürüttü.
- Görev: `GS-G03-REHEARSAL-001`, branch `feature/g03-prova-kaydi`
- Yapılanlar: Alan çizme → tarama completed, 1 şüpheli, 3B'de alan/rota/rover, broker 4 dk 45 sn kesinti sonrası rover verisi aynı saniyede döndü; olay kaydı ve ekran kaydı alındı.
- Çalıştırılmayanlar: Gazebo + rover_gateway kısmı (TURAN 10 gündür çevrimdışı).
- Contract etkisi: Yok.
- Sonraki adım: TURAN açılınca Gazebo provası.

## 2026-11-26 - GS-FAKE-RECONNECT-001 Fake Rover yeniden bağlanma süresi

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, test ve bu kaydın taslağı; önce bulutta çalıştırıldı). Zeynep değişikliği betikle ekledi ve testleri Mac'inde çalıştırdı.
- Görev: `GS-FAKE-RECONNECT-001`, branch `feature/fake-rover-reconnect`
- Yapılanlar: `fake_rover.py` paho yeniden bağlanma beklemesi en çok 10 sn (`make_client()`); `tests/test_reconnect.py` (gerçek mosquitto ile 35 sn kesinti, dönüş ≤ 12 sn).
- Contract etkisi: Yok.
- Zeynep'in doğrulaması (2026-11-26, macOS): Fake Rover 21 passed.
- Sonraki adım: G03 simülasyon provası.

## 2026-11-25 - GS-EVENTS-RECONNECT-001 Olay kaydı, yeniden bağlanma ve 2B/3B senkron (W05)

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, testler ve bu kaydın taslağı; önce bulutta mosquitto + Fake Rover + backend + ekran ile broker ve backend kesintisi denendi). Zeynep dosyaları Mac'ine kurulum sayfasındaki betiklerle ekledi, testleri ve canlı denemeyi kendisi çalıştırdı.
- Görev: `GS-EVENTS-RECONNECT-001`, branch `feature/gs-events-reconnect` (PR #33 üzerine)
- Yapılanlar: backend `events.py` (EventLog + RoverWatch), transport ve main bağlantısı, `/api/events`, JSONL dosyası; testler `test_events.py` (12) ve `test_reconnect.py` (gerçek mosquitto kapat/aç). Frontend `events.ts`, `EventPanel.tsx`, `scene3d.ts` + testleri, `useRover` bağlantı olayları, TopBar "Broker ?", MissionPanel Türkçe hata, CloudView 2B katmanları.
- Contract etkisi: Yok.
- Zeynep'in doğrulaması (2026-11-25, macOS, ROVER_ID ika-dev-zeynep): backend 44 passed, frontend [2m[22m [1m[32m44 passed[39m[22m[90m, build temiz.
- Çalıştırılmayanlar: Gazebo Gateway ile kesinti denemesi; uzun süreli (saatlik) kesinti; 3B görünümde alan çizme.
- Sonuç: PR ile develop'a gönderilecek; merge commit TBD.

## 2026-11-25 - GS-PERCEPTION-VIEW-001 Tespit paneli ve renkli 3B bulut (W07)

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, testler, ders planı ve bu kaydın taslağı; önce bulutta mosquitto + Fake Rover + replay + backend + ekran ile uçtan uca denendi). Zeynep dosyaları Mac'ine kurulum sayfasındaki betiklerle ekledi, testleri ve canlı denemeyi kendisi çalıştırdı.
- Görev: `GS-PERCEPTION-VIEW-001`, branch `feature/gs-perception-view`
- Kaynak: İlker'in `ai/samples/ground_station_v0.1` paketi (131 tespit mesajı, 29 888 noktalık tek tarama, 116 946 noktalık birleşik harita; tamamı simülasyon).
- Yapılanlar: `replay_detections.py` + 2 test; backend `cloud.py`, iki GET ucu, `test_cloud.py` (4) ve `test_detections.py` (2); frontend `detections.ts` (sınıf adları, 2/3 kare doğrulama, boş/bayat durum) + 6 test, `roverState` son 3 tespit mesajı + 1 test, `DetectionPanel.tsx`, `CloudView.tsx` (Three.js 0.187, lazy yükleme), 2B/3B sekmeleri.
- Contract etkisi: Yok. Detections şeması 1.0.0 yalnız okundu.
- Zeynep'in doğrulaması (2026-11-25, macOS, ROVER_ID ika-dev-zeynep): Fake Rover 18 passed, backend 30 passed + 1 skipped, frontend 29 passed, build temiz. Canlı: mosquitto doğrudan çalıştırıldı (`brew services` launchctl hata 5 verdi), replay döngüde; panelde İnsan / İşaret nesnesi kutuları ve boş mesajlarda "Şu an tespit yok" görüldü; tek karelik `truck` doğrulanmadı; 3B sekmesinde PLY bulutu açıldı.
- Çalıştırılmayanlar: Gazebo'dan canlı tespit; canlı 3B bulut aktarımı (protokol TBD); gerçek kamera görüntüsü üstüne kutu çizimi (video aktarımı TBD).
- Not: `three` kurulunca `interfaces/tests/validate_repository.py` yerelde `node_modules` içindeki bir README bağlantısına takılabilir (diskteki tüm .md'leri tarıyor); CI temiz checkout'ta etkilenmez.
- Sonuç: PR ile develop'a gönderilecek; merge commit TBD.

## 2026-11-11 - GS-BAG-CSV-001 Bag kayıtlarını CSV'ye çevirme ve Kayıtlar paneli

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, testler ve bu kaydın taslağı; bulutta gerçek bag ile çeviri ve sahte backend ile panel denendi). Zeynep dosyaları Mac'ine kopyalama sayfasındaki betikle ekledi, çeviriyi, testleri ve tarayıcı denemesini kendisi çalıştırdı.
- Görev: `GS-BAG-CSV-001`, branch `feature/gs-bag-csv`
- Yapılanlar: `bag_to_csv.py` (rosbags ile okuma, iç içe alanları düz sütunlara açma, sabitleri atlama, büyük dizileri `.len` olarak yazma, summary.json, --excel); backend `bags.py` + iki GET ucu + 7 test; frontend `bags.ts` yardımcıları + 4 test, `BagsPanel.tsx`, yan sütunda panellerin sıkışmaması için CSS.
- Contract etkisi: Yok.
- Zeynep'in doğrulaması (2026-11-11, macOS): gerçek bag çevrildi (14 CSV + xlsx; konum başta ve sonda ~0, yani başlangıca dönüş görünüyor); backend 32 passed; frontend testleri + build temiz; panel listeledi, Excel indirildi.
- Çalıştırılmayanlar: UI'dan çevirme (komut satırından yapılıyor); bag'i `ros2 bag play` ile oynatma (TURAN'da yapılacak).
- Sonuç: PR ile develop'a gönderilecek; merge commit TBD.

## 2026-11-07 - GS-SURVEY-UI-001 Alan seçip tarama ekranı (W03)

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, testler, ders planı ve bu kaydın taslağı; önce bulut kopyasında Fake Rover + backend ile uçtan uca denendi). Zeynep dosyaları kendi Mac'ine ekledi, testleri ve tarayıcıda canlı denemeyi kendisi çalıştırdı.
- Görev: `GS-SURVEY-UI-001`, branch `feature/ground-station-survey-ui`
- Yapılanlar: Backend `SurveyRequest` + `POST /api/missions/survey` (2 yeni test). Frontend `survey.ts` (poligon alanı, kendini kesme, gönderim engelleri, şüpheli/belirsiz ayrımı: en az 3 gözlem ve 0.7 güven = şüpheli, altı belirsiz; son survey_status'un mission_id'sine göre katman süzme), `gnss.ts` (RTK bilinmiyor görünümü), `SurveyPanel.tsx`, MapView katmanları ve lejant, MissionPanel sekmeleri, `roverState.ts` görev yolu (pose.mission_id ile).
- Contract etkisi: Yok. MQTT registry 1.1.0 / payload 1.0.0 yalnız kullanıldı.
- Zeynep'in doğrulaması (2026-11-04, macOS, mosquitto 127.0.0.1:1883, ROVER_ID ika-dev-zeynep, Fake Rover): backend 24 passed + 1 skipped (broker ile 25), frontend 20 passed, build temiz; tarayıcıda poligon çizilip tarama başlatıldı -> completed, 14 m² tarandı, 6 m² ulaşılamaz, 1 şüpheli nokta, route rev 2, RTK bilinmiyor.
- Çalıştırılmayanlar: Gerçek Gateway (yok, W06); Gazebo üzerinde tarama (sim görev komutu uygulamıyor); WGS84 poligon.
- Bilinen küçük eksikler: Biten taramada "eski veri" etiketi görünebilir; sayfa yenilenince çizilen sınır ve şerit kaybolur (yalnız React durumu).
- Blokaj notu: JSON Gateway yerine Fake Rover'a gidiyor (Gateway Oğuzhan W06). Kısmi bitiş `completed + partial` mi `failed` mı, Oğuzhan teyidi bekleniyor.
- Sonuç: PR ile develop'a gönderilecek; merge commit TBD.
- Sonraki adım: W04 Fake -> Gazebo geçiş kanıtı (`GS-SIM-BRIDGE-001`).

## 2026-11-01 - GS-FAKE-002 Fake Rover alan taraması v0.2

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, testler, ders planı ve bu kaydın taslağı; önce bulut kopyasında denendi). Zeynep dosyaları kendi Mac'inde ekledi, kodu parça parça inceledi, tüm Mac testlerini ve canlı denemeleri kendisi çalıştırdı.
- Görev: `GS-FAKE-002`, branch `feature/ground-station-fake-survey`, kod commit'i `59a24f2`
- Yapılanlar: Yeni `survey.py` (poligon alanı, içeride mi testi, kendini kesen poligon reddi, 0.5 m ızgara, 2 m şeritli kapsama rotası, keep-out etrafından kutu dolaşma, m² sayaçları, senaryolar). `fake_rover.py` `command/survey_area`'yı işler, `mission/survey_status` + `mission/status`, `navigation/survey_route` ve `perception/ground_anomalies` yayınlar; `--scenario`, `--seed`, `--time-scale` eklendi. `send_command.py` `survey X,Y ...` alt komutu. 7 yeni test.
- Contract etkisi: MQTT registry 1.1.0 / payload 1.0.0 değişmedi. Fake-local hata kodları: `INVALID_SURVEY_POLYGON`, `SURVEY_AREA_OUT_OF_FAKE_LIMITS`; completion kodları `ALL_REACHABLE_CELLS_VISITED`, `PARTIAL_UNREACHABLE_SUBAREA`. Kısmi bitişte `state: completed` + `phase: partial` seçildi (şema izin veriyor, belge net değil; Oğuzhan teyidi bekleniyor). Keep-out alanı `unreachable` m²'ye sayılır.
- Zeynep'in doğrulaması (2026-11-01, macOS, Python 3.10 uv, mosquitto 127.0.0.1:1883, ROVER_ID ika-dev-zeynep): 16 passed. Canlı: `repeated_anomaly` -> tek `anomaly-0001`, observation_count 22, confidence 0.95, belirsizlik 0.13 m, konum ~(6.44, 2.99); `unreachable_island` -> requested 96, reachable 82, unreachable 14 m², completed.
- Zeynep Çakır bulut doğrulaması: Ubuntu, CPython 3.10, mosquitto: 16/16 pytest, 6 repo validator; canlı broker'da yayınlanan tüm mesajlar şemaya uydu; kelebek poligon `INVALID_SURVEY_POLYGON` ile reddedildi ve çalışan taramayı bozmadı.
- Çalıştırılmayanlar: degraded scan, konum kaybı, gürültülü/tekrar okuma, kopma/yeniden bağlanma senaryoları; backend/frontend survey yolu; Gazebo/Physical; içbükey poligon davranışı yalnız sınırlı (şerit uçları dışarı taşabilir, README'de yazılı).
- Ek not: PR #8 (GS-BACKEND-001) 2026-11-01'de Zeynep tarafından `2af755f` ile, PR #9 (GS-FRONTEND-001) `05ee06a` ile develop'a birleştirildi.
- Sonuç: PR ile develop'a gönderilecek; merge commit TBD.
- Sonraki adım: PR review/merge; backend/frontend survey dilimi.

## 2026-11-01 - GS-FRONTEND-001 Ground Station ilk ekranı v0.2 (React + TypeScript + Vite)

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, testler ve bu kaydın taslağı; önce bulut kopyasında Fake Rover + backend ile denendi). Zeynep dosyaları kendi Mac'inde tek tek oluşturdu, açıklamalarını inceledi, tüm Mac testlerini ve tarayıcı denemelerini kendisi çalıştırdı; görünümü kendisi seçti.
- Görev: `GS-FRONTEND-001`, branch `feature/ground-station-frontend-screen` (develop `ffca552`; sonra develop `2af755f` alındı)
- Yapılanlar: `ground_station/frontend/` altında npm projesi (`package.json` + `package-lock.json`, React 19, Vite 8, TypeScript 7, Vitest 5). `vite.config.ts` `/api` ve `/ws` isteklerini 127.0.0.1:8000'e aktarır (backend'e CORS gerekmez). `types.ts` (backend snapshot ve /ws olay şekilleri), `api.ts` (tek HTTP çağıran), `roverState.ts` (olay -> durum, iz; durağan rover ize nokta eklemez), `useRover.ts` (tek WebSocket, 2 sn'de yeniden bağlanma), `geometry.ts` (metre <-> SVG, y ters), `MapView.tsx`, `MissionPanel.tsx`, `StatusPanel.tsx`, `TopBar.tsx`, `App.tsx`, `styles.css` ("Saha kontrol" koyu tema). Commitler: `f3a1403` (ilk ekran), `12ae135` (görünüm, seçili/gönderilen hedef, durağan iz düzeltmesi).
- Contract etkisi: Yok. Backend HTTP/WS arayüzü ve MQTT registry 1.1.0 / payload 1.0.0 yalnız kullanıldı.
- Zeynep'in doğrulaması (2026-10-29 ve 2026-11-01, macOS Safari, mosquitto 127.0.0.1:1883, ROVER_ID ika-dev-zeynep, Fake Rover `--home 0,0`, backend): `npm test` -> 10 passed; `npx tsc --noEmit` ve `npm run build` temiz. Tarayıcıda: backend kapatılınca "kopuk", açılınca sayfa yenilenmeden yeniden bağlandı; `rover-mock-send navigate 5 3` haritada iz ve yönle izlendi; haritadan hedef + "Hedefe git" -> running, yolda "Durdur" -> cancelled %57 "Stopped: operator_request", "Eve dön" -> completed; gönderilen hedef görev bitince kayboldu; rover dururken iz kısalmadı; backend açılışında 3 bayat retained mesaj reddedildi (beklenen).
- Bulunan ve düzeltilen: Gerçek uvicorn'da `/ws` 404 veriyordu (WebSocket kütüphanesi yoktu, TestClient bunu gizliyordu); `websockets>=13` PR #8'e `a178dc9` ile eklendi.
- Zeynep Çakır bulut doğrulaması: Ubuntu, Node 22, mosquitto + backend + Fake Rover, Chromium (Playwright): 10 vitest, build; navigate/stop/return_home ve backend kopma/yeniden bağlanma.
- Çalıştırılmayanlar: Chrome/Firefox elle denemesi, telefon ekranı, Gazebo/Physical provider, WGS84/RTK görünümü, survey ekranı, auth/TLS, ekip CI'da npm adımı.
- Sonuç: PR ile develop'a gönderilecek; merge commit TBD.
- Sonraki adım: PR review/merge; ardından GS-FAKE-002 kayıt ve PR'ı.

## 2026-10-29 - GS-BACKEND-001 FastAPI backend v0.1 (tek RoverTransport)

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod, testler ve bu kaydın taslağı; önce bulut kopyasında denendi). Zeynep dosyaları kendi Mac'inde tek tek oluşturdu, açıklamalarını inceledi, tüm Mac testlerini ve uçtan uca denemeleri kendisi çalıştırdı.
- Görev: `GS-BACKEND-001`, branch `feature/ground-station-backend-transport` (develop `83b56a7`)
- Yapılanlar: `ground_station/backend/` altında kendi `pyproject.toml` + `uv.lock` ile Python 3.10 uygulaması. `config.py` (.env -> ROVER_ID/MQTT_HOST/MQTT_PORT; provider anahtarı yok), `contract.py` (registry + şema validatorları, komut envelope'u), `state.py` (JSON/şema/rover_id/dedupe/bayat-retained kuralları, local_map ve wgs84 pose ayrı, bellek içi görev geçmişi), `transport.py` (tek paho-mqtt client, 8 inbound abonelik, reconnect sonrası yeniden abonelik, komut retain=false, broker yoksa BrokerUnavailable), `main.py` (HTTP + `/ws`). HTTP/WS arayüzü `ground_station/backend/README.md` içinde kayıtlı.
- Contract etkisi: MQTT registry 1.1.0 / payload 1.0.0 değişmedi; yeni topic/alan yok. HTTP route adları bu görevin önerisidir.
- Zeynep'in doğrulaması (2026-10-28/29, macOS, Python 3.10.22 uv, mosquitto 127.0.0.1:1883, ROVER_ID ika-dev-zeynep): `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 uv run --locked pytest -q` -> 23 passed (broker-backed test dahil). Fake Rover (`rover-mock --home 0,0`) + `gs-backend` + `/docs`: navigate (3,2) mission `4364283a-…` completed %100 "Target reached"; WGS84 navigate -> 409 `WGS84_DISABLED`; navigate (100,0) mission `dc40f5d3-…` + stop -> cancelled %10.7 "Stopped: operator_request"; görev bitince gelen stop Fake Rover'da "no active mission" olarak yok sayıldı; açılışta bayat retained mission_status `stale_retained` ile reddedildi.
- Zeynep Çakır bulut doğrulaması: Ubuntu, CPython 3.10.20, mosquitto: 23/23 pytest; broker durdurulunca health `broker_connected:false` ve komut 503, broker geri gelince otomatik yeniden bağlanma.
- Çalıştırılmayanlar: Gazebo/Physical provider, frontend, survey_area/survey katmanları, WebSocket'in tarayıcıdan elle denenmesi (yalnız otomatik test), Mac'te broker kopma/yeniden bağlanma, auth/TLS, kalıcı veritabanı.
- Sonuç: PR #8 ile develop'a birleşti (2026-11-01), merge commit `2af755f`; son ek `a178dc9` (`websockets`).
- Sonraki adım: PR review/merge; ardından frontend ve survey Fake senaryoları ayrı görevler.



## 2026-10-26 - PR #2 incelemesi, v0.1 entegrasyon ve ürün klasörü kararı

- İnsan sorumlu: Oğuzhan Elmas (review/entegrasyon koordinasyonu); teknik ürün alanı sahibi Zeynep Çakır
- Çalışan: Oğuzhan Elmas, Oğuzhan'ın talebiyle. PR #2'nin kaynak Fake Rover uygulaması Zeynep/Oğuzhan Elmas çalışmasıdır; bu kayıt onu yeniden sahiplenmez.
- Görev: `GS-PR2-INTEGRATION-017`; kaynak `GS-FAKE-001` PR #2
- Yapılanlar: 18 Ekim PR commitleri geçmişi korunarak güncel develop branch'ine entegrasyon branch'inde alındı. STATUS çakışması current physical-state dilini ve Zeynep'in v0.1 kanıtını koruyacak biçimde çözüldü; PR'nin yanlışlıkla üstüne yazdığı 16 Ekim survey mimarisi WORKLOG girdisi restore edildi. Ürün kod yeri `ground_station/backend/` ve `ground_station/frontend/` olarak iskelet/README ile sabitlendi; Fake Rover ayrı `ros2_ws/src/rover_mock/standalone/` olarak kaldı. `uv.lock` kendi `pyproject.toml` yanında commit edilir; backend ileride ayrı lock taşır. Fake Rover bilinmeyen/uygulanmayan MQTT topic'ini güvenli biçimde yok sayacak guard aldı; beş ek davranış testi eklendi.
- Contract etkisi: ROS 1.3.0, MQTT registry 1.1.0 ve payload schema 1.0.0 değişmedi. V0.1 yalnız navigate/stop/return-home + beş dış topic; survey/anomaly/route tam parity hâlâ açık.
- Doğrulama: `uv lock --check` geçti. Ubuntu'da uv'nin kilitli CPython 3.10.21 ortamında `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 uv run --locked --python 3.10 pytest -q` 9/9 geçti; iki CLI `--help` açıldı. İlk pytest denemesi host Jazzy'nin Python 3.12 `launch_testing` eklentisi yüzünden `lark` import hatası verdi; izole yeniden test geçti. Schema 13 valid + 4 negative, repository/ROS/team/person/hardware validatorları yerelde geçti.
- Çalıştırılmayanlar: Bu oturumda MQTT broker-backed canlı çalışma, Mac, backend/UI/WebSocket, Gazebo/Physical switch ve survey/fault senaryoları. Zeynep'in 18 Ekim Mac broker kanıtı ayrı tarihsel kayıttır.
- Git teslimi: Zeynep'in kaynak commitleri `3bc8f41`, `1e5c46b`, `dd4c8b7` geçmişi korunarak `feature/shared-gs-pr2-integration` içindeki `1a14dc2` merge commit'iyle `origin/develop`a fast-forward gönderildi. PR #2 GitHub'da MERGED. Feature/develop Actions `40368381500`/`40368502295` başarılı; bu kapanış kaydı takip commit'iyle aynı branch/develop'a gider. `main` değişmez.
- Sonraki adım: Entegrasyon branch'i CI'dan geçip develop'a ulaştıktan sonra Zeynep `ground_station/backend/` FastAPI + tek `RoverTransport` görevini açar; survey Fake senaryoları ayrı acceptance dilimidir.

## 2026-10-18 - Zeynep'in Standalone Fake Rover v0.1 uygulaması

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır (kod) ve Zeynep (inceleme, contract/import düzeltmeleri ve Mac testleri)
- Görev: `GS-FAKE-001`, PR #2
- Yapılanlar: `ros2_ws/src/rover_mock/standalone/` altında `pyproject.toml`, `src/rover_mock_gateway/`, `tests/test_contract.py` ve `uv.lock` eklendi. Registry `1.1.0` ile payload `1.0.0` ayrımı korundu. v0.1 yalnız `navigate`, `stop`, `return_home` ve beş dış MQTT topic'ini uygular; survey topic/senaryoları bu teslimin kapsamında değildir.
- Contract etkisi: Canonical topic/QoS/retain/schema adları değiştirilmedi; registry okunur.
- Zeynep'in doğrulaması: 2026-10-18 macOS/Python 3.10.22/uv/Mosquitto 2.1.2 ortamında 4 pytest; navigate tamamlanması, hareket sırasında stop -> cancelled, return_home tamamlanması ve aynı `message_id` tekrarı yok sayılması. Bu kanıt Zeynep'in PR beyanıdır; bu entegrasyon oturumunun yeniden testi ayrıca yazılır.
- Çalıştırılmayanlar: retained/stale/reconnect senaryoları, survey, backend/UI/WebSocket ve Gazebo/Physical entegrasyonu.
- Sonuç: PR #2 açık ve güncel develop ile çakışmalı olduğu için `GS-PR2-INTEGRATION-017` kapsamında yeniden inceleniyor; bitmiş tam Fake Rover parity iddiası yok.
- Sonraki adım: Güncel develop testleri ve review sonrası v0.1 entegrasyon kaydı; survey ve backend ayrı görev.

## 2026-10-16 - Survey UI and Fake/Gazebo/Physical parity contract

- İnsan sorumlu: Oğuzhan Elmas; ortak mimari sahibi. Gelecek implementation sahibi Zeynep Çakır.
- Çalışan: Oğuzhan Elmas; kullanıcı talebiyle ortak mimari/dokümantasyon çalışması
- Görev: `MINE-SURVEY-ARCH-013`
- Yapılanlar: Polygon seçimi -> backend mission JSON -> MQTT -> Gateway -> ROS `SurveyArea` akışı; ters yönde survey status, suspected anomaly, candidate route ve map layer'ları tanımlandı. Fake Rover bu MQTT/schema davranışını ROS sensörü taklit etmeden sağlar; Gazebo ve future Physical provider'a geçişte UI/backend contract değişmez.
- Contract etkisi: MQTT registry `1.1.0`, payload schemas `1.0.0`; yeni `command/survey_area`, `mission/survey_status`, `perception/ground_anomalies`, `navigation/survey_route` şemaları. Raw point cloud/detector/video MQTT ile taşınmaz.
- Doğrulama: 13 geçerli örnek ve 4 beklenen-negatif schema vakası geçti; broker/backend/UI/WebSocket entegrasyonu çalıştırılmadı.
- Sonuç: Ortak teslim; Zeynep'in implementation yaptığı anlamına gelmez.
- Sonraki adım: Zeynep sahibiyle native backend + bağımsız Fake Rover survey provider görevi açmak.

## 2026-10-16 - Active ownership corrected to Zeynep only

- İnsan sorumlu: Oğuzhan Elmas; takım/rol koordinasyonu
- Çalışan: Oğuzhan Elmas; kullanıcı talebiyle repository bağlamı güncellemesi
- Görev: `TEAM-ROLE-ELECTRICAL-012`
- Yapılanlar: Baran Ground Station aktif sahipliğinden çıkarılıp AI/Perception'a döndü. Zeynep Ground Station / Backend / IoT / Remote Communication alanının tek sahibi olarak registry, profile, onboarding, workspace ve validators içinde kaydedildi.
- Tarihçe politikası: Aşağıdaki 2026-10-14 kayıt tarihsel kanıttır; güncel sahiplik için bu kayıt ve 2026-10-16 ADR esas alınır.
- Contract etkisi: Gateway/MQTT/API contract'ı ve Fake/Gazebo/future Physical parity değişmedi.
- Sonuç: Aktif sahip Zeynep; Ground Station implementation yapılmadı.
- Sonraki adım: Backend + Fake Rover görevi Zeynep sahibiyle açılır.

## 2026-10-14 - Active Ground Station ownership expanded to Zeynep + Baran

- İnsan sorumlu: Oğuzhan Elmas; takım/rol koordinasyonu
- Çalışan: Oğuzhan Elmas; kullanıcı talebiyle repository bağlamı güncellemesi
- Görev: `TEAM-ROLE-REALIGN-011`
- Yapılanlar: Baran Azabağaoğlu Ground Station / Backend / IoT / Remote Communication alanında Zeynep Çakır'ın eş sorumlusu yapıldı. İki kişi aynı Gateway/MQTT/API contract'ı, aynı `RoverTransport` sınırı ve aynı Fake -> Gazebo -> future Physical provider parity kuralını kullanacak şekilde onboarding, workspace, takım tablosu, runtime ve validator kayıtları bağlandı. Zeynep macOS/native günlük akışını, Baran Linux/container akışını kullanabilir; uygulama contract'ı işletim sistemine göre değişmez.
- Kişisel kayıt politikası: Ortak workspace iki kişiye otomatik faaliyet atfetmez. Görevi fiilen yürüten Zeynep ise yalnız Zeynep'in, Baran ise yalnız Baran'ın; gerçekten ortak iş ise ikisinin kişisel günlükleri kanıtla güncellenir.
- Contract etkisi: ROS 1.1.1, MQTT 1.0.0, topic/frame/schema adları ve Fake/Gazebo/Physical parity değişmedi. Baran yeni isim veya paralel Fake Rover contract'ı oluşturmayacaktır.
- Doğrulama: Kişi registry, onboarding/workspace sahipliği ve Baran Ground Station rol eşleşmesi validatorlarla kontrol edildi; broker, backend, UI, WebSocket veya rover runtime testi yapılmadı.
- Sonuç: DONE; aktif sahipler Zeynep + Baran.
- Sonraki adım: İki kişi görev sahibini belirleyip native backend + ayrı Fake Rover provider işini feature branch'te açar.
- Handoff: Baran'ın 2026-10-14 öncesi AI/Perception kayıtları tarihsel olarak kendi kişisel günlüğünde ve AI workspace worklog'unda kalır.

## 2026-10-07 - Hardware-independent Ground Station migration boundary refreshed

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır; cross-cutting documentation task
- Görev: `MECH-DIGITAL-TWIN-003`
- Yapılanlar: Zeynep'in Fake Rover'ının ROS sensor taklidi değil Gateway/MQTT contract provider olduğu; aynı `RoverTransport` ve schemas ile Fake -> Gazebo -> Physical geçişi; required local-map pose and gated WGS84; Python Gateway boundary clarified in onboarding/contract/status records.
- Doğrulama: 9 valid and 2 expected-invalid schemas and repository checks passed. No Zeynep implementation or broker/backend/UI end-to-end test was performed or attributed.
- Sonuç: DONE for documentation boundary.
- Sonraki adım: Zeynep opens native macOS backend + separate Fake Rover implementation task without introducing new topic/schema names.

## 2026-10-02 - Ground Station and Fake Rover parity guide added

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır; user-requested architecture/documentation task
- Görev: `HOST-ROLE-CONTRACT-002`
- Yapılanlar: Exact MQTT QoS/retain/schema registry, executable JSON Schemas, Zeynep environment template, macOS workflow, single transport abstraction and ROS-independent separate Fake Rover provider/migration behavior documented.
- Etkilenen dosyalar: Ground Station onboarding/contract docs, Fake Rover docs/package README, schemas/examples/tests and MQTT registry.
- Doğrulama: 9 valid examples and 2 negative cases passed; no frontend/backend broker, WebSocket or Gazebo runtime test run.
- Sonuç: DONE (documentation/contract only)
- Açık risk/TBD: DB/map/video/broker-auth decisions.
- Sonraki adım: Open native macOS backend + separate Fake Rover implementation task.
- Handoff: None.


## 2026-09-28 - Bölüm bazlı yapıya geçirildi

- İnsan sorumlu: Zeynep
- Çalışan: Zeynep Çakır; proje dokümantasyon görevi
- Görev: `DOC-WORKSTREAMS-001`
- Yapılanlar: Önceki `workspaces/zeynep/` alanı içerik kaybı olmadan `workspaces/ground_station/` olarak yeniden adlandırıldı.
- Doğrulama: Önceki alanda teknik uygulama kaydı veya aktif görev yoktu.
- Sonuç: DONE
- Sonraki adım: İlk Ground Station teknik görevini bölüm alanında açmak.
- Handoff: None

## 2026-09-28 - Çalışma alanı oluşturuldu

- İnsan sorumlu: Zeynep
- Çalışan: Zeynep Çakır; proje dokümantasyon görevi
- Görev: Kişi bazlı çalışma ve ilerleme kayıt sistemini kurmak
- Başlangıç durumu: Zeynep'e özel durum/günlük alanı yoktu.
- Yapılanlar: Ground Station alanı için `README`, `STATUS`, `ACTIVE_TASK`, `WORKLOG` ve `HANDOFF` yapısı oluşturuldu.
- Etkilenen dosyalar: Önceki `workspaces/zeynep/`; güncel alan `workspaces/ground_station/`
- Kararlar: Fake, kişisel Gazebo ve ortak entegrasyon rover kimlikleri karıştırılmayacak.
- Doğrulama: Dosya yapısı kontrol edildi; uygulama veya bağlantı testi çalıştırılmadı.
- Sonuç: DONE
- Sonraki adım: İlk teknik görevde aktif görev kaydını açmak.
- Handoff: None

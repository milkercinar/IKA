# Zeynep Çakır — AI Faaliyet Günlüğü

Newest-first, append-only-by-entry. Yeni kayıt işaretin hemen altına eklenir.

<!-- AI_WORKLOG_ENTRIES_START -->

## 2026-12-24 — GS-DOG-LABEL-REMOVE-001 — "Köpek" etiketi kaldırıldı (AI sınıfı plandan çıktı)

- Kayıt durumu: REVIEW
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Değişikliği Zeynep Çakır hazırladı. Zeynep Mac'te betikle uyguladı, testleri çalıştırdı ve PR'ı açtı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: İlker 2026-12-24: köpek (hayvan) sınıfı plandan çıktı, model köpek tespit etmeyecek; GS'deki "Köpek" etiketi kaldırılsın (`workspaces/ai_perception/HANDOFF.md` 2026-12-24). 28 Aralık sunumu öncesi olduğu için yalnız istenenler.
- Başlangıç durumu: GS-DOG-LABEL-001 (#77) ile `dog` "Köpek" olarak gösteriliyordu.
- Ayrıntılı yapılanlar: `detections.ts` `CLASS_INFO.dog` ve başlık yorumu silindi; `detections.test.ts` köpek testi silindi (bilinmeyen sınıf testi `cat` ile kalıyor); `types.ts` yorumu eski haline döndü; frontend README'den köpek satırları çıktı; UI_CONTRACT_FREEZE'e kaldırma notu; TESLIM tablosunda satıra "kaldırıldı" notu. Gelirse `dog` yine "dog (tanımsız sınıf)" görünür. `animal` ekran türü ve rengi (styles.css, scene3d.ts) dokunulmadan duruyor, artık hiçbir sınıf kullanmıyor.
- Değiştirilen/oluşturulan dosyalar: ground_station/frontend/src/detections.ts, detections.test.ts, types.ts; ground_station/frontend/README.md; ground_station/UI_CONTRACT_FREEZE.md; ground_station/TESLIM.md; workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya.
- Kararlar ve contract etkisi: Yalnız ekran. Şema, MQTT, HTTP/WS uçları değişmedi.
- Doğrulama: Mac sonuçları PR açıklamasında (ekran testleri bir eksik: köpek testi silindi).
- Çalıştırılmayanlar: Yok.
- Git teslimi: Branch feature/gs-dog-label-remove; develop'a PR; merge commit TBD.
- Handoff ve bağımlılıklar: İlker'e bilgi: GS tarafı tamam.
- Açık riskler ve TBD: Yok.
- Sonraki adım: PR merge.

## 2026-12-22 — GS-RTK-PREP-001 — RTK kalitesi ve harita bağı için sözleşme önerisi, Fake Rover ve ekran hazırlığı (W12, TESLIM H5)

- Kayıt durumu: REVIEW (sözleşme değişikliği: Rover Core onayı olmadan merge edilmez)
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Öneriyi, kodu, testleri ve kayıt taslaklarını Zeynep Çakır yazdı. Zeynep yönü seçti ("RTK alanı için öneri + Fake hazırlığı") ve Mac'te betikle uyguladı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Zeynep: "ben yapacağım / yapabileceğim her şeyi bitireyim, TURAN gelince bakarız, güvenli ve çalışan şekilde". W12 (RTK konumu ile yerel 3B haritanın örtüşmesi) ve haritadaki "Uydu/Arazi yok" yalnız sözleşmede alan olmadığı için duruyordu (TESLIM H5). Kapsam: okuyan taraf (GS) ve Fake Rover; rover_gateway Rover Core'da.
- Başlangıç durumu: `telemetry_pose` WGS84 dalında fix kalitesi yok; GS fix'i hep "bilinmiyor" sayıyor. `lio_map_bridge.GnssAnchor` `map` ile doğu/kuzey hizalamasını hesaplıyor (ROS 1.5.0) ama MQTT'ye çıkarmıyor.
- Ayrıntılı yapılanlar: Sözleşme (öneri, MQTT 1.3.0, payload şemaları 1.0.0 kalır): `telemetry_pose` WGS84 dalına isteğe bağlı `gnss` (`fix_type` none/single/dgps/rtk_float/rtk_fixed, doğruluk, uydu sayısı, düzeltme yaşı); yeni kalıcı (retained) `navigation_georeference` konusu (`valid`, `method`, `origin`, `map_x_heading_deg`, `rms_m`); iki örnek ve iki ters (negatif) denetim. Fake Rover: `--rtk fixed|float|single|none`, `--rtk-offset DOĞU,KUZEY` (RTK ile harita konumunu bilerek ayırır), `--wgs84` ile 5 sn'de bir harita bağı; dönüşüm GS ile aynı elipsoit formülü. GS backend: `gnss.py` fix'i alandan okur, harita bağıyla RTK konumunu metreye çevirir, harita konumuyla farkı ölçer (0,5 m üstü uyarı); `/api/gnss` ve görev raporu bu bilgiyi ekler (yalnız alan eklendi). Ekran: RTK durumu satırında doğruluk ve "harita farkı", 2B haritada RTK halkası (uyarıda turuncu), "Uydu" çipi yok / bağ yok / hazır (uydu resmi çevrimdışı kaynak kararını bekler). WGS84 komutları kapalı kalır.
- Değiştirilen/oluşturulan dosyalar: compatibility/mqtt_contract.yaml, versions.yaml; interfaces/schemas/telemetry_pose.schema.json, navigation_georeference.schema.json, README.md; interfaces/examples/telemetry_wgs84_rtk.json, navigation_georeference.json; interfaces/tests/validate_examples.py, validate_ros_contract.py; docs/10_interfaces_protocols/MESSAGE_SCHEMAS.md; ros2_ws/src/rover_mock/standalone (fake_rover.py, README, tests/test_rtk.py, test_contract.py); ground_station/backend (gnss.py, main.py, report.py, tests); ground_station/frontend/src (gnss.ts, MapView.tsx, RoverCard.tsx, App.tsx, types.ts, styles.css, gnss.test.ts); ground_station TESLIM.md, KULLANIM_KILAVUZU.md, UI_CONTRACT_FREEZE.md; workspaces/_shared/HANDOFF.md; workspaces/ground_station kayıtları; bu dosya.
- Kararlar ve contract etkisi: MQTT kayıt 1.2.0 -> 1.3.0 ÖNERİSİ (eklemeli; hiçbir alan silinmez ya da yeniden adlandırılmaz). Şemalarda `additionalProperties: false` olduğu için önce okuyan taraf (GS) güncellenir, rover sonra yazar. Rover Core (Oğuzhan) onayı ve ADR olmadan `develop`'a girmez. Öneri belgesi: (çevrim içi belge)
- Doğrulama: Bulut (2026-12-22): validate_examples 16 örnek + 6 ters denetim, validate_ros_contract geçti; backend 279 passed 1 skipped; Fake Rover 55 passed; frontend 153 passed + build. Canlı: Fake Rover `--rtk fixed --rtk-offset 0.3,-0.2` ile `/api/gnss` fark 0,36 m, rover (8, 6)'ya gittikten sonra da 0,36 m; `--rtk-offset 0.8,0.5` ile haritada turuncu halka ve "harita farkı 0,94 m". Mac sonuçları PR açıklamasında.
- Çalıştırılmayanlar: Gazebo ve fiziksel rover (rover_gateway bu alanları henüz yayınlamıyor); uydu altlık resmi (çevrimdışı kaynak kararı yok).
- Git teslimi: Branch feature/gs-rtk-prep; develop'a PR; Rover Core onayından sonra merge.
- Handoff ve bağımlılıklar: workspaces/_shared/HANDOFF.md 2026-12-22 -> Oğuzhan: alan adları, GnssAnchor'ın MQTT'ye çıkarılması, zamanlama, çevrimdışı harita kaynağı.
- Açık riskler ve TBD: Oğuzhan alan adlarını değiştirirse GS/Fake aynı PR'da güncellenir. Flat-earth dönüşüm birkaç km içinde geçerli. Konum ile RTK mesajları farklı anlarda gelirse hareket sırasında fark biraz büyür.
- Sonraki adım: Oğuzhan onayı -> merge; rover_gateway yayını; TURAN/fiziksel denemede W12 farkının kaydı.

## 2026-12-22 — GS-ANY-COMPUTER-001 — Ground Station her bilgisayarda tek komutla açılır ve test edilir

- Kayıt durumu: DONE
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Araçları, testi ve belgeleri Zeynep Çakır yazdı (develop 3934f17 üstünde). Zeynep Mac'te betikle uyguladı, testleri çalıştırdı ve PR'ı açtı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Zeynep 2026-12-22: 28 Aralık sunumu Oğuzhan'ın bilgisayarında yapılacak; "testleri çalışmayı her bilgisayarda olacak şekilde yapalım", en geç 3 günde bitsin.
- Başlangıç durumu: Başlatma Mac'e özel (Terminal sekmeleri, `brew --prefix`); testler dört klasörde ayrı komutlar. `turan_day.py` Fake Rover ile denenince EXP_GCS_005 "14 rover messages never reached the WebSocket" ile KALDI.
- Ayrıntılı yapılanlar: `ground_station/tools/gs_start.py`: denetim (uv, npm, .env, gateway dosyası örnekten), broker (yalnız Fake + 127.0.0.1, `mosquitto_dev.conf`), Fake Rover (`--sunum`: repeated_anomaly, 2x, RTK varsa), MediaMTX + sahte kamera (kuruluysa), backend (8000 açıksa yeniden kullanır), ekran (`npm ci` gerekirse), tarayıcı; Ctrl+C/kapatma yalnız kendi açtıklarını durdurur (POSIX süreç grubu, Windows `taskkill /T`). `ground_station/tools/gs_test.py`: 6 doğrulayıcı, Fake Rover pytest, backend pytest, vitest, build; özet tablo, `logs/gs_test/`. Hata: canlı 3B harita (`mapping_cloud`) tasarım gereği WebSocket'e gitmez (GET /api/map/live), parity aracı onu kayıp sayıyordu; `HTTP_ONLY_TOPICS` ile ayrı sayılır, test eklendi. Kılavuz: üç işletim sistemi kurulumu, "Kısa yol" tablosu; TURAN günü Gazebo açık herhangi bir makine. TESLIM H11 notu, FREEZE araç listesi.
- Değiştirilen/oluşturulan dosyalar: ground_station/tools/gs_start.py, gs_test.py, gcs_latency.py; ground_station/backend/tests/test_gcs_latency.py; ground_station/KULLANIM_KILAVUZU.md, TESLIM.md, UI_CONTRACT_FREEZE.md; workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya.
- Kararlar ve contract etkisi: Yalnız geliştirme araçları ve ölçüm aracının sayımı. MQTT 1.2.0, şemalar, HTTP/WS uçları değişmedi. Gazebo makinesinde ROS, Gazebo, Docker'a dokunulmaz; broker yalnız Fake modunda ve yerelde açılır.
- Doğrulama: Bulut (Linux): `gs_test.py` 10/10 (backend 267, Fake Rover 50, ekran 149 + build); `gs_start.py --sunum` açıldı (gateway fake, RTK fixed), Ctrl+C ve SIGTERM ile hepsi kapandı; `turan_day.py` Fake Rover (repeated_anomaly) ile 6/6 GEÇTİ. Mac sonuçları PR açıklamasında.
- Çalıştırılmayanlar: Windows'ta deneme (Windows makine yok); Gazebo'da `turan_day.py` (Oğuzhan'ın bilgisayarında yapılacak).
- Git teslimi: Branch feature/gs-any-computer; PR #82 (merge edildi, 2026-12-22).
- Handoff ve bağımlılıklar: Oğuzhan: sunum makinesinde `gs_start.py --gateway gazebo` ve `turan_day.py` için broker adresi + ROVER_ID.
- Açık riskler ve TBD: Windows'ta ilk çalıştırma denenmedi. EXP_GCS_006 D5 şüpheli nokta ister: Gazebo dünyasında şüpheli işaret yoksa D5 KALDI yazar (araç hatası değil).
- Sonraki adım: PR merge; Gazebo ölçümleri ve sunum provası (26–27 Aralık).

## 2026-12-17 — GS-HANDOFF-UPDATE-001 — Teslim paketi yazılım dondurmasından önce güncellendi

- Kayıt durumu: DONE (PR #78 `develop`'ta, merge `15ec391`)
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Belge değişikliklerini Zeynep Çakır yazdı. Zeynep Mac'te betikle uyguladı; betik EXP_GCS_008 ekran kaydını yeniden yaptı, teslim klasörünü ve zip'i Masaüstüne yazdı, PR'ı açtı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Zeynep: "TURAN'ı açmaya daha var ama ilerlemem lazım". W14 teslim paketi (GS-HANDOFF-001, 2026-12-03) Aralık'taki 11 PR'dan sonra eskidi; 31 Aralık dondurmasından önce güncel olmalı.
- Başlangıç durumu: TESLIM.md "2026-12 (W10 sonrası)", deneyler 004–008, test sayıları "W14 PR kaydında"; DEMO_PAKETI kanıt listesi 17. satırda bitiyordu.
- Ayrıntılı yapılanlar: TESLIM.md: tarih, "1b. W14'ten sonra eklenenler" tablosu (#64–#75 ve bu turun PR'ları), EXP_GCS_009 satırı, bugünkü test sayıları, yeni araçlar. DEMO_PAKETI.md: kanıt 18–22 (veritabanı, tarama geçmişi, yeni Fake senaryoları, 3B alan çizme, EXP_GCS_009), Gazebo için `turan_day.py`. Kılavuz ekran turunda "Alan çiz". Betik: EXP_GCS_008 ekran kaydı yeniden, teslim klasörü (`~/Desktop/TURAN_Ground_teslim`, EXP_GCS_004–009) ve zip.
- Değiştirilen/oluşturulan dosyalar: ground_station/TESLIM.md, DEMO_PAKETI.md, KULLANIM_KILAVUZU.md; workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya.
- Kararlar ve contract etkisi: Yalnız belge. Kod, sözleşme ve şemalar değişmedi. Video ve resimler git'e girmez (boyut); teslim klasöründe.
- Doğrulama: Bulut: belgeler denetlendi (validate_person_history, validate_team_workflow). Mac: EXP_GCS_008 ekran kaydı ve test sayıları PR açıklamasında.
- Çalıştırılmayanlar: Gazebo kanıtlarının yenilenmesi (TURAN uyanınca `turan_day.py`).
- Git teslimi: Branch feature/gs-handoff-update; PR #78 merge `15ec391`.
- Handoff ve bağımlılıklar: Teslim zip'i ekiple paylaşılır (Zeynep).
- Açık riskler ve TBD: TESLIM H4, H5, H7–H11 açık (Rover Core, donanım, TURAN).
- Sonraki adım: PR merge; TURAN uyanınca `turan_day.py` ve teslim paketine Gazebo satırları.

## 2026-12-17 — GS-DOG-LABEL-001 — Tespit panelinde "Köpek" etiketi (dog)

- Kayıt durumu: DONE
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu ve testleri Zeynep Çakır yazdı (GS-TURAN-DAY-001 sonrası develop üstünde). Zeynep Mac'te betikle uyguladı, testleri çalıştırdı ve PR'ı açtı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: 2026-11-30: İlker modele "dog" sınıfı eklemek istiyor; Zeynep GS'ye "Köpek" etiketini ekleyecekti. Zeynep 2026-12-17: TURAN'sız ilerleyelim. `perception/detections` şemasında `class_id` serbest metin olduğu için İlker'in model işini beklemeden yapılabilir.
- Başlangıç durumu: `dog` gelirse ekran "dog (tanımsız sınıf)" gösterecekti.
- Ayrıntılı yapılanlar: `detections.ts` `dog` -> "Köpek", yeni ekran türü `animal`; pembe renk (`--animal`, `scene3d.ts` `KIND_COLORS`) kamera kutusu, liste noktası, 2B/3B kamera yönü; test işareti notu yok (yalnız `marker` türünde). Testler: köpek etiketi, bilinmeyen sınıf örneği `cat`. Belgeler: frontend README, UI_CONTRACT_FREEZE eklemeli not, `workspaces/ai_perception/HANDOFF.md` İlker'e not.
- Değiştirilen/oluşturulan dosyalar: ground_station/frontend/src/detections.ts, detections.test.ts, scene3d.ts, styles.css, types.ts; ground_station/frontend/README.md; ground_station/UI_CONTRACT_FREEZE.md; workspaces/ai_perception/HANDOFF.md; workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya.
- Kararlar ve contract etkisi: Yalnız ekran. Şema (`class_id` serbest metin), MQTT 1.2.0, HTTP/WS uçları değişmedi. Köpek tehlike ya da mayın dili kullanmaz.
- Doğrulama: Bulut: frontend 149 passed + build. Mac sonuçları PR açıklamasında.
- Çalıştırılmayanlar: Gerçek model çıktısıyla deneme (İlker'in `dog` sınıflı modeli henüz yok).
- Git teslimi: Branch feature/gs-dog-label; PR #77 (merge edildi, 2026-12-17).
- Handoff ve bağımlılıklar: İlker modele `dog` ekler, `model_version` değişir; GS tarafında ek iş yok.
- Açık riskler ve TBD: Yok.
- Sonraki adım: İlker'in `dog` sınıflı modeliyle canlı deneme.

## 2026-12-17 — GS-TURAN-DAY-001 — Gazebo tekrarları için tek komut ve yanıt süresi ölçümü (TESLIM H2, H11)

- Kayıt durumu: DONE
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Araçları ve testleri Zeynep Çakır yazdı (GS-AREA-3D-001 sonrası develop üstünde; bulutta mosquitto + Fake Rover ile uçtan uca koşuldu). Zeynep Mac'te betikle uyguladı, testleri çalıştırdı ve PR'ı açtı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Zeynep: "TURAN'ı açmaya daha var ama ilerlemem lazım". TURAN uyuyor; H2 (yanıt yok süresinin Gazebo değeri) ve H11 (EXP_GCS_005/006 Gazebo tekrarı) TURAN'a bağlı. TURAN uyandığında işi tek komuta indirmek; bugün Fake Rover ile denemek.
- Başlangıç durumu: develop, GS-AREA-3D-001 sonrası. Ölçüm araçları ayrı ayrı vardı; komut yanıt süresini 60 sn'ye kadar ölçen araç yoktu (`gcs_latency.py` 10 sn'de keser).
- Ayrıntılı yapılanlar: (1) `tools/answer_time.py` (EXP_GCS_009): POST -> ilk `mission_status` (WebSocket), navigate ve survey_area, 60 sn sınır, önerilen `GS_NO_ANSWER_S` = 2 × en yavaş (10–120). (2) `tools/turan_day.py`: uç dosyası denetimi, EXP_GCS_007 check (video hariç), 8010'da ayrı backend (`GS_DB=off`, kendi olay kaydı, `GS_NO_ANSWER_S=120`), EXP_GCS_009, EXP_GCS_005, EXP_GCS_006 demo + errors, Türkçe özet; TURAN'da hiçbir şeyi durdurmaz. (3) `tests/test_turan_day.py`. (4) EXP_GCS_009.md (bulut Fake sonucu; Gazebo satırı TBD), TESLIM H2/H11 notu, kılavuzda "TURAN günü", FREEZE araç listesi.
- Değiştirilen/oluşturulan dosyalar: ground_station/tools/answer_time.py, turan_day.py (yeni); ground_station/backend/tests/test_turan_day.py (yeni); workspaces/ground_station/experiments/EXP_GCS_009.md, raw/EXP_GCS_009_fake_bulut.jsonl (yeni); ground_station/TESLIM.md, KULLANIM_KILAVUZU.md, UI_CONTRACT_FREEZE.md; workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya.
- Kararlar ve contract etkisi: Yalnız araç ve belge. Backend, ekran, MQTT 1.2.0 ve şemalar değişmedi. EXP_GCS_008 Gazebo'da bilerek tekrarlanmaz (rover sürecini öldürmek gerekir; TURAN'da hiçbir şey durdurulmaz).
- Doğrulama: Bulut: `turan_day.py --gateway fake`: EXP_GCS_007 4/5 (video yok, gerekmez), EXP_GCS_009 en yavaş 0,014 sn -> öneri 10, EXP_GCS_006 demo 13/13, errors 12/12; EXP_GCS_005 bulutun bilinen "7 mesaj WebSocket'e ulaşmadı" durumu. Bulgu: aynı rover için iki backend aynı MQTT istemci kimliğiyle birbirini düşürüyor; araç 8000'de backend görürse durur, TESLIM'e bilinen davranış yazıldı. backend testleri Mac'te PR açıklamasında.
- Çalıştırılmayanlar: Gazebo koşusu (TURAN uyuyor).
- Git teslimi: Branch feature/gs-turan-day; PR #76 (merge edildi, 2026-12-17).
- Handoff ve bağımlılıklar: TURAN'ı yerinde biri uyandırmalı; Gazebo + rover_gateway çalışmalı (Oğuzhan/ortak PC).
- Açık riskler ve TBD: Gazebo'da demo adımları şüpheli nokta beklemeyebilir (D11 hazard_new); sonuç olduğu gibi kaydedilir.
- Sonraki adım: TURAN uyanınca `turan_day.py`, değer `.env`'e, EXP_GCS_009 tablosu (TESLIM H2, H11 açık kalır).

## 2026-12-17 — GS-AREA-3D-001 — 3B haritada tarama alanı çizme

- Kayıt durumu: DONE
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu ve testleri Zeynep Çakır yazdı (GS-FAKE-SCENARIOS-002 sonrası develop üstünde; bulutta backend + Fake Rover + ekran, Chrome ile 3B haritada 4 köşe çizip tarama gönderme). Zeynep Mac'te betikle uyguladı, testleri çalıştırdı ve PR'ı açtı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Zeynep: "TURAN'sız yapabildiklerimizden devam". 3B görünüm alanları yalnız gösteriyordu; köşe 2B haritada seçiliyordu. Operatör köşeyi 3B haritada gördüğü yere koyabilsin. Gönderme yolu ve sözleşme değişmez.
- Başlangıç durumu: develop, GS-FAKE-SCENARIOS-002 sonrası. CloudView'da yalnız "Ölç" vardı (yalnız ekranda).
- Ayrıntılı yapılanlar: (1) `CloudView.tsx`: "Alan çiz" düğmesi (Ölç ile aynı anda açık olmaz); sürüklemeyen sol tık, Ölç'teki gibi harita noktasına ya da z = 0 zeminine köşe koyar; turuncu köşe noktaları; sol üstte köşe sayısı, alan, uyarı, Geri al/Temizle/Kapat. (2) `survey.ts`: `cornerFrom3D` (yükseklik atılır, 0,1 m yuvarlama, 2B tıklamayla aynı) ve `drawHint`. (3) `App.tsx`: köşeler 2B haritayla aynı `draft`'a eklenir, komut sekmesi "Bölge Taraması"na geçer; 3B Harita sekmesinin yanına Görev komutları kutusu. (4) Belgeler: kılavuz, frontend README, UI_CONTRACT_FREEZE eklemeli not.
- Değiştirilen/oluşturulan dosyalar: ground_station/frontend/src/CloudView.tsx, App.tsx, survey.ts, survey.test.ts, styles.css; ground_station/frontend/README.md; ground_station/UI_CONTRACT_FREEZE.md, KULLANIM_KILAVUZU.md; workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya.
- Kararlar ve contract etkisi: Yalnız ekran. Çizmek hiçbir şey göndermez; görev yine yalnız "Görevi Oluştur ve Başlat" ile `POST /api/missions/survey` üzerinden gider. MQTT 1.2.0, şemalar, HTTP/WS uçları ve hata kodları değişmedi.
- Doğrulama: Bulut: frontend 148 passed + build. Canlı (Chrome, Fake Rover): 3B haritada 4 tıklama + 1 sürükleme -> 4 köşe, 31,7 m²; Görev komutları aynı alanı gösterdi; gönderilen tarama 31,7 m² ile koştu. Mac sonuçları PR açıklamasında.
- Çalıştırılmayanlar: Gazebo canlı haritasıyla deneme (TURAN uyanınca).
- Git teslimi: Branch feature/gs-area-3d; PR #75 (merge edildi, 2026-12-17). Mac: frontend 148 passed + build, backend 259 passed + 2 skipped.
- Handoff ve bağımlılıklar: Yok.
- Açık riskler ve TBD: Köşe, ışına en yakın harita noktasına oturur; yüksek bir nesnenin tepesine tıklanırsa köşe o nesnenin x-y'sine gelir (üstten bakış alanı için doğru davranış).
- Sonraki adım: Yok (Gazebo tekrarları GS-TURAN-DAY-001).

## 2026-12-17 — GS-FAKE-SCENARIOS-002 — Fake Rover'a eksik tarama senaryoları (gürültülü/çift mesaj, bozuk dedektör, konum kaybı)

- Kayıt durumu: DONE
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu ve testleri Zeynep Çakır yazdı (PR GS-SURVEY-HISTORY-001 sonrası develop üstünde; bulutta mosquitto + Fake Rover + backend ile her yeni senaryoda tarama ve rapor). Zeynep Mac'te betikle uyguladı, testleri çalıştırdı ve PR'ı açtı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Zeynep: "TURAN'sız yapabildiklerimizden devam". GROUND_SURVEY_UI.md "Fake Rover Scenarios" 8 senaryo sayıyor; Fake Rover'da 3'ü (no_indication, repeated_anomaly, unreachable_island) vardı, bağlantı kopması ve iptal zaten çalışıyordu. Eksik üçü eklendi. MQTT sözleşmesi değişmez.
- Başlangıç durumu: develop, GS-SURVEY-HISTORY-001 sonrası. Ekran `fault_codes` kodlarını İngilizce kod olarak gösteriyordu.
- Ayrıntılı yapılanlar: (1) `survey.py`: `noisy_duplicate` (bir kerelik sahte okuma `anomaly-0002`, 6 sn görülmeyince listeden çıkar, yasak bölge almaz), `degraded_detector` (alan genişliğinin %40–60 bandında dedektör bozuk; hücreler `degraded`, geçerli kanıt değil; sonuç `partial` ve yeniden tarama gerektiren m²), `localization_loss` (%40 ilerlemede 15 sn konum kaybı; araç bekler, tarama yok, sonra `replanning` ve `route_revision` + 1). (2) `fake_rover.py`: `noisy_duplicate`'te `perception/ground_anomalies` aynı `message_id` ile iki kez yayınlanır; `telemetry/status` `DETECTOR_DEGRADED`, `LOCALIZATION_LOST` (sağlık `warning`); konum kaybında `pose` yayınlanmaz. (3) Ground Station: `failures.py` / `failures.ts` sağlık kodlarına Türkçe metin (rover kartı ve olay metni; kod `title`'da ve API'de aynen kalır). (4) Belgeler: rover_mock README senaryo tablosu, kılavuzda senaryo tablosu, UI_CONTRACT_FREEZE eklemeli not.
- Değiştirilen/oluşturulan dosyalar: ros2_ws/src/rover_mock/standalone/src/rover_mock_gateway/survey.py, fake_rover.py; ros2_ws/src/rover_mock/standalone/tests/test_survey.py; ros2_ws/src/rover_mock/standalone/README.md; ground_station/backend/src/gs_backend/failures.py, events.py; ground_station/backend/tests/test_failures.py; ground_station/frontend/src/failures.ts, failures.test.ts, RoverCard.tsx; ground_station/UI_CONTRACT_FREEZE.md, KULLANIM_KILAVUZU.md; workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya.
- Kararlar ve contract etkisi: MQTT 1.2.0 ve şemalar değişmedi (`fault_codes` zaten serbest metin listesi; `degraded` alanı şemada vardı). HTTP/WS uçları, alanlar ve hata kodları değişmedi; Türkçe metin yalnız ekranda. Senaryo yalnız Fake Rover başlatma ayarıdır, Ground Station göndermez ve ona göre dallanmaz.
- Doğrulama: Bulut: Fake Rover 50 passed, frontend 146 passed + build, backend 261 passed (mosquitto ile). Canlı (backend + Fake Rover, 10×8 m): `noisy_duplicate` backend 22 kopya mesajı attı, raporda `anomaly-0002` "listeden çıktı"; `degraded_detector` sonuç "kısmen bitti", düşük kaliteli alan 18,8 m², olaylarda "Dedektör bozuk ölçüyor"; `localization_loss` "Konum kaybı" uyarısı, sonra yeniden planlama ve tamamlandı. Mac sonuçları PR açıklamasında.
- Çalıştırılmayanlar: Gazebo karşılıkları (Gazebo bu senaryoları üretmiyor; Oğuzhan'a bağlı).
- Git teslimi: Branch feature/gs-fake-scenarios; PR #74 (merge edildi, 2026-12-17).
- Handoff ve bağımlılıklar: Yok. Kod adları (`DETECTOR_DEGRADED`, `LOCALIZATION_LOST`) Fake Rover'a özel; Gazebo/fiziksel Gateway başka kod gönderirse ekran kodu olduğu gibi gösterir.
- Açık riskler ve TBD: Eşik değerleri (bant, süre) sahte değerlerdir, ölçüm değildir.
- Sonraki adım: Yok (3B alan çizme GS-AREA-3D-001).

## 2026-12-17 — GS-SURVEY-HISTORY-001 — Rota revizyonları ve şüpheli nokta geçmişi (silinmeyen kayıt)

- Kayıt durumu: DONE
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu ve testleri Zeynep Çakır yazdı (PR #72 sonrası develop üstünde; bulutta mosquitto + Fake Rover `repeated_anomaly` + backend ile tarama, backend'i yeniden başlatma). Zeynep Mac'te betikle uyguladı, testleri çalıştırdı ve PR'ı açtı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Zeynep: "TURAN'sız yapabildiklerimizden devam". GROUND_SURVEY_UI.md "Persistence": rota revizyonları ve şüpheli nokta revizyonları saklanmalı, güven değişince eski kayıt ezilmemeli/silinmemeli. MQTT sözleşmesi değişmez.
- Başlangıç durumu: develop, PR #72 sonrası. Veritabanında (GS-MISSION-DB-001) her şüpheli noktanın yalnız son hali vardı; `navigation/survey_route` hiç saklanmıyordu. Olay kaydı yalnız büyük değişiklikleri (güven ≥ 10 puan) yazıyordu.
- Ayrıntılı yapılanlar: (1) `store.py`: `revisions` tablosu (yalnız ekleme), tablo sürümü 2; sürüm 1 dosya açılışta yerinde yükseltilir. (2) `state.py`: yeni `route_revision` geldiğinde bir `route` satırı; şüpheli nokta ilk bildirildiğinde, yeri/belirsizliği/güveni değiştiğinde, listeden çıktığında ya da döndüğünde bir `anomaly` satırı (`observation_count` artışı tek başına revizyon sayılmaz). Açılışta geçmiş geri okunur; retained kopyalar yeni satır eklemez. (3) `report.py`: "Rota revizyonları" (no, zaman, nokta sayısı, uzunluk) ve "Şüpheli nokta geçmişi" bölümleri; geçmişin özeti raporda (ilk bildirim, liste değişiklikleri, ≥ 10 puanlık güven değişimleri, son hal), tamamı veritabanında; başlık kaçının gösterildiğini yazar. (4) Belgeler: backend README, UI_CONTRACT_FREEZE (eklemeli not), kılavuz.
- Değiştirilen/oluşturulan dosyalar: ground_station/backend/src/gs_backend/store.py, state.py, report.py; ground_station/backend/tests/test_survey_history.py (yeni); ground_station/backend/README.md; ground_station/UI_CONTRACT_FREEZE.md, KULLANIM_KILAVUZU.md; workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya.
- Kararlar ve contract etkisi: MQTT 1.2.0 ve şemalar değişmedi. HTTP/WS uçları, alanlar ve hata kodları değişmedi; raporda iki yeni bölüm. Geçmiş satırları hiçbir zaman değiştirilmez/silinmez. Rota "aday rota, güvenlik sertifikası değil" diye adlandırılır (şemadaki `classification`).
- Doğrulama: Bulut: backend 260 passed (mosquitto ile). Canlı: Fake Rover `repeated_anomaly`, 10×8 m tarama: 2 rota revizyonu, 1 şüpheli noktanın 18 değişikliği saklandı; raporda 5'i gösterildi; backend yeniden başlatılınca satır sayısı aynı kaldı (18/2), PDF'te iki bölüm okunuyor. Mac sonuçları PR açıklamasında.
- Çalıştırılmayanlar: Gazebo'nun gerçek rota revizyonlarıyla deneme (TURAN uyanınca).
- Git teslimi: Branch feature/gs-survey-history; PR #73 (merge edildi, 2026-12-17).
- Handoff ve bağımlılıklar: Yok.
- Açık riskler ve TBD: Uzun taramada nokta başına çok satır olabilir (her geçişte küçük konum değişimi); veritabanı için sorun değil, rapor özet gösterir.
- Sonraki adım: Yok (Fake Rover senaryoları GS-FAKE-SCENARIOS-002).

## 2026-12-17 — GS-SMALL-FIXES-001 — TESLIM H2 (yanıt yok süresi) ve H4 (dışarıya açma koruması)

- Kayıt durumu: DONE
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu ve testleri Zeynep Çakır yazdı (PR #71 üstünde, bulutta). Zeynep Mac'te betikle uyguladı, testleri çalıştırdı ve PR'ı açtı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: TESLIM.md'deki açık maddelerden yazılım dondurmasından (31 Aralık) önce Ground Station içinde kapatılabilecek küçük olanlar. H5, H7, H8, H10 Rover Core/donanım; H9, H11 TURAN ölçümü bekliyor.
- Başlangıç durumu: develop, PR #71 (GS-MISSION-DB-001) sonrası. "Yanıt yok" süresi koddaki sabit 10 sn'ydi (H2). `GS_HTTP_HOST` herhangi bir adrese ayarlanabiliyordu; giriş/yetki olmadığından ağdaki herkes komut gönderebilirdi (H4).
- Ayrıntılı yapılanlar: (1) H2: `GS_NO_ANSWER_S` (3–120 sn, varsayılan 10; `.env` ya da kabuk), `Settings.no_answer_after_s`, `main.py` bunu kullanır; yanlış değer Türkçe mesajla açılışı durdurur. (2) H4: `GS_HTTP_HOST` bu bilgisayar (`127.x`, `localhost`, `::1`) dışında bir adresse backend açılmaz; bilerek açmak için kabukta `GS_HTTP_REMOTE=allowed` (`.env`'de yok sayılır, `GS_PHYSICAL_MOTION` gibi). (3) Testler `test_small_fixes.py`. (4) Belgeler: backend README, kılavuz, UI_CONTRACT_FREEZE, TESLIM (H2 kapandı, H4'e koruma notu). (5) GS-MISSION-DB-001 kaydı DONE.
- Değiştirilen/oluşturulan dosyalar: ground_station/backend/src/gs_backend/config.py, main.py; ground_station/backend/tests/test_small_fixes.py (yeni); ground_station/backend/README.md; ground_station/KULLANIM_KILAVUZU.md, TESLIM.md, UI_CONTRACT_FREEZE.md; workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya.
- Kararlar ve contract etkisi: MQTT ve şemalar değişmedi. HTTP/WS uçları, alanlar ve hata kodları değişmedi (`no_answer_after_s` alanı aynı anlamda). İki yeni yapılandırma anahtarı (`GS_*` ailesi): `GS_NO_ANSWER_S`, `GS_HTTP_REMOTE`. UI_CONTRACT_FREEZE.md'ye aynı PR'da yazıldı. H4 tam kapanmadı: giriş/rol hâlâ TBD; yalnız kazara dışarıya açma engellendi.
- Doğrulama: Bulut: backend 255 passed (mosquitto ile); frontend değişmedi. Mac sonuçları PR açıklamasında.
- Çalıştırılmayanlar: Gazebo'da gerçek yanıt süresi ölçümü (TURAN uyanınca; o zaman `GS_NO_ANSWER_S` değeri seçilecek).
- Git teslimi: Branch feature/gs-small-fixes; PR #72 (merge edildi, 2026-12-17). Mac: backend 253 passed + 2 skipped; koruma denemesi Türkçe mesajla durdu.
- Handoff ve bağımlılıklar: Yok.
- Açık riskler ve TBD: Giriş/rol (H4) tasarımı; Gazebo için `GS_NO_ANSWER_S` değeri.
- Sonraki adım: PR merge; TURAN uyanınca Gazebo tekrarları (H2 değeri, H11).

## 2026-12-17 — GS-MISSION-DB-001 — Görevleri ve rapor verisini SQLite'a kalıcı kaydetme

- Kayıt durumu: DONE
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu ve testleri Zeynep Çakır yazdı (develop `8cfef90` üzerinde; bulutta mosquitto + Fake Rover + backend ile tarama, backend'i yeniden başlatma ve rapor karşılaştırması, EXP_GCS_008 ekran kaydı). Zeynep Mac'te betikle uyguladı, testleri çalıştırdı ve PR'ı açtı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: TESLIM.md H3: görev geçmişi yalnız bellekteydi; backend yeniden açılınca görev listesi boşalıyor, eski görevin raporu (PR #67) alınamıyordu. Görevler ve rapor verisi kalıcı olsun; UI sözleşmesi (UI_CONTRACT_FREEZE.md) bozulmasın. 31 Aralık yazılım dondurmasından önce. Aynı PR'da GS-REPORT-EXPORT-001 kaydı DONE yapıldı.
- Başlangıç durumu: develop `8cfef90`. Görevler `state.py` içinde bellekte; olay kaydı `events.jsonl` dosyasında (son 500 satır geri okunuyordu). Veritabanı seçimi PROJECT_STATUS'ta "SQLite vs PostgreSQL" olarak açıktı.
- Ayrıntılı yapılanlar: (1) Yeni `store.py`: tek SQLite dosyası (`ground_station/backend/logs/missions.sqlite3`, git dışı), `missions` tablosu (görev + gönderilen komut + son tarama durumu + şüpheli noktalar, JSON metin) ve `events` tablosu (her olay; mission_id ve zaman sütunlu). Tablo sürümü `PRAGMA user_version`; daha yeni sürümlü ya da bozuk dosya Türkçe mesajla reddedilir; yazma hatası backend'i durdurmaz (bir uyarı, sonra yalnız bellek). (2) `state.py`: her görev değişikliğinden sonra satır yazılır; açılışta görevler geri okunur; yanıt almamış görev 10 sn "yanıt yok" sayacını yeniden başlatır; sürüyor kalan görev için rover hakkında varsayım yapılmaz (H1 kuralı geçerli). (3) `events.py`: her olay veritabanına da yazılır, numaralar kaldığı yerden sürer; `RoverWatch.remember` ile broker'ın yeniden verdiği retained mesajlar aynı olayı ikinci kez yazdırmaz. (4) `main.py`: rapor olayları veritabanındaki tüm geçmişten seçilir (son 500 sınırı kalktı); raporun "Veri kaynağı (mod)" satırı görevin kendi olaylarındaki kaynaktan gelir (eski Fake görevi Gazebo'ya geçince de "Fake" kalır; bu, yeniden başlatma denemesinde bulundu). (5) `config.py`: `GS_DB` (boş = varsayılan dosya, `off` = yalnız bellek, yol). (6) Araçlar: `gateway_check.py` `GS_DB=off`, `gs_screen_record.py` kendi geçici dosyası + yeni S7b kontrolü (yeniden açılan backend görevi hatırlıyor, aktif saymıyor). (7) Ekran: rapor kutusunun boş metni "Henüz görev yok." (8) Belgeler: backend README "Mission database", UI_CONTRACT_FREEZE (eklemeli not), TESLIM H3 ve H6 kapandı, kullanım kılavuzu, EXP_GCS_008 tekrar koşusu.
- Değiştirilen/oluşturulan dosyalar: ground_station/backend/src/gs_backend/store.py (yeni), state.py, events.py, transport.py, main.py, config.py, report.py; ground_station/backend/tests/test_store.py (yeni); ground_station/backend/README.md; ground_station/frontend/src/ReportPanel.tsx; ground_station/tools/gs_screen_record.py, gateway_check.py; ground_station/UI_CONTRACT_FREEZE.md, TESLIM.md, KULLANIM_KILAVUZU.md, DEMO_PAKETI.md; docs/07_ground_station/frontend_backend_stack.md; workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md, experiments/EXP_GCS_008.md, experiments/raw/EXP_GCS_008_db_results.jsonl (yeni); bu dosya.
- Kararlar ve contract etkisi: Tek Ground Station için veritabanı SQLite dosyası (Python ile gelir, yeni bağımlılık ve sunucu yok; tek operatör bilgisayarı). Çok kullanıcılı/ortak veritabanı gerekirse ayrı karar. MQTT 1.2.0 ve şemalar değişmedi. HTTP/WS'de hiçbir uç, alan, WS tipi ya da hata kodu eklenmedi/silinmedi; `/api/missions` ve rapor uçları artık önceki çalışmaların görevlerini de bilir, `MISSION_NOT_FOUND` "veritabanında yok" demektir. Yeni yapılandırma anahtarı `GS_DB` (mevcut `GS_*` ailesi). UI_CONTRACT_FREEZE.md'ye aynı PR'da yazıldı.
- Doğrulama: Bulut (Linux, Python 3.10): backend 239 passed (mosquitto ile); frontend 145 passed + build. Canlı: Fake Rover'da 4 köşeli tarama tamamlandı; backend kapatılıp açıldı (`GS_EVENT_LOG=off`, yalnız veritabanı): görev listesi aynı, rapor CSV'si "Rapor zamanı" dışında birebir aynı, PDF 200. EXP_GCS_008 12/12 (S7b dahil). gcs_latency (30 sn dinleme, 10 komut): veritabanı açık/kapalı farkı yok (rover -> WS p95 42,4 / 43,4 ms bulutta; her iki koşuda aynı 8 mesaj eksik, bulut ortamına ait, değişiklikten bağımsız). Mac sonuçları PR açıklamasında.
- Çalıştırılmayanlar: Gazebo ve fiziksel rover ile yeniden başlatma denemesi (TURAN uyanınca); gcs_latency Mac'te tekrar edilmedi.
- Git teslimi: Branch feature/gs-mission-db; PR #71 (merge edildi, 2026-12-17). Mac: backend 237 passed + 2 skipped (1883'te broker yoktu); frontend 145 passed + build; EXP_GCS_008 12/12.
- Handoff ve bağımlılıklar: Yok (yalnız GS; sözleşme değişmedi).
- Açık riskler ve TBD: Dosya büyüyebilir (her olay bir satır; sahada günde birkaç bin satır, sorun değil); temizlemek için dosya taşınır. Güç kesilirse son saniyedeki yazım kaybolabilir (WAL + synchronous=NORMAL), dosya bozulmaz. Taslaklar (`/api/drafts`) bilerek bellekte kaldı (onay penceresi kısa).
- Sonraki adım: PR merge; TESLIM.md'deki küçük açık maddeler (H2, H4).

## 2026-12-04 — GS-REPORT-EXPORT-001 — Görev raporu CSV/PDF dışa aktarma

- Kayıt durumu: DONE
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu ve testleri Zeynep Çakır yazdı (develop `df24624` üzerinde; bulutta mosquitto + Fake Rover + backend + Vite + başsız Chromium ile tarama görevi çalıştırılıp rapor ekrandan indirildi). Zeynep Mac'te betikle uyguladı, testleri çalıştırdı ve PR'ı açtı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Zeynep'in onaylı Aralık planının 2. adımı: "Veri & Raporlar"da görev raporu CSV ve PDF olarak indirilebilsin. MQTT sözleşmesi (1.2.0) ve şemalar değişmez.
- Başlangıç durumu: develop `df24624` (PR #66 sonrası). "Veri & Raporlar"da yalnız olay kaydı CSV'si ve bag CSV/Excel'i vardı; bir görevin künyeli, tek dosyalık raporu yoktu.
- Ayrıntılı yapılanlar: (1) Backend `report.py`: bir görevin raporu tek yapıda (künye, görev özeti, komut ayrıntısı, tarama köşeleri, tarama sonucu, şüpheli noktalar, olaylar, uyarı cümlesi); CSV (UTF-8 BOM, ilk sütun bölüm) ve PDF aynı yapıdan çizilir. (2) `pdf.py`: bağımlılıksız küçük PDF yazıcı (A4, Helvetica, Türkçe harfler cp1254 + Differences ile, satır kaydırma, sayfa numarası, tablo başlığı her sayfada). (3) `state.py`: görev başına gönderilen komut verisi, son tarama durumu ve şüpheli noktalar (listeden çıkan da) bellekte tutulur; anlık duruma girmez. (4) İki yeni uç: `GET /api/missions/{mission_id}/report.csv` ve `.pdf`, yeni hata kodu `MISSION_NOT_FOUND` (404). (5) Ekran: `ReportPanel.tsx` + `reports.ts` (görev seçimi, PDF/CSV indir), "Veri & Raporlar" yan sütununun başında. (6) `openapi.json`, UI_CONTRACT_FREEZE.md, kılavuz ve README'ler.
- Değiştirilen/oluşturulan dosyalar: ground_station/backend/src/gs_backend/report.py, pdf.py (yeni), state.py, main.py, tests/test_report.py (yeni), tests/test_ui_contract.py, openapi.json, README.md; ground_station/frontend/src/ReportPanel.tsx, reports.ts, reports.test.ts (yeni), App.tsx, types.ts, styles.css, README.md; ground_station/KULLANIM_KILAVUZU.md, ground_station/UI_CONTRACT_FREEZE.md; workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya.
- Kararlar ve contract etkisi: MQTT contract ve şemalar değişmedi. HTTP'ye iki salt-okunur uç ve bir hata kodu eklendi (eklemeli; hiçbir uç, alan, WS tipi ya da hata kodu silinmedi/yeniden adlandırılmadı), UI_CONTRACT_FREEZE.md ve test_ui_contract.py aynı PR'da güncellendi. GROUND_SURVEY_UI.md gereği her raporda mod, UTC zamanlar, harita çerçevesi/coğrafi referans durumu, yazılım/sözleşme sürümü ve "Rover kanıtı arazi temizleme sertifikası değildir." cümlesi var; şüpheli noktalar "aday" yazılır, işaretsiz bölge için tehlikesiz denmez (testli). PDF için yeni Python paketi ya da font dosyası eklenmedi.
- Doğrulama: backend 226 passed (bulut); frontend 145 passed + build (bulut). Bulut uçtan uca: Fake Rover'da 4 köşeli tarama tamamlandı; "Veri & Raporlar" -> "Görev raporu" PDF ve CSV indirildi (`gorev_raporu_<id8>_<zaman>.pdf/.csv`), PDF 2 sayfa, Türkçe harfler doğru (pdftotext ve göz kontrolü). Mac sonuçları PR açıklamasında.
- Çalıştırılmayanlar: Gazebo ve fiziksel rover görevleriyle rapor (TURAN uyanınca); Excel/Preview'de Mac'te açma Zeynep'te.
- Git teslimi: Branch feature/gs-report-export; PR #67 (merge edildi, 2026-12-04; Zeynep Mac'te gerçek görevle PDF indirdi).
- Handoff ve bağımlılıklar: Yok (yalnız GS; sözleşme değişmedi).
- Açık riskler ve TBD: Görevler bellekte (veritabanı TBD): backend yeniden başlarsa eski görevlerin raporu alınamaz, olay kaydı `events.jsonl`'de kalır. Olay bölümü son 500 olaydan seçilir. PDF fontu gömülü değil (standart Helvetica; her görüntüleyicide var).
- Sonraki adım: PR merge; Gazebo görevinde rapor denemesi (TURAN uyanınca).

## 2026-12-04 — GS-MEASURE-3D-001 — 3B haritada mesafe ve alan ölçme aracı

- Kayıt durumu: DONE
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu ve testleri Zeynep Çakır yazdı (develop `8d593f0` üzerinde; bulutta mosquitto + Fake Rover + backend + Vite + başsız Chromium ile ekranda tıklayarak denendi). Zeynep Mac'te betikle uyguladı, testleri çalıştırdı ve PR'ı açtı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Zeynep'in onaylı Aralık planının 1. adımı: 3B haritada operatör mesafe ve alan ölçebilsin. Yalnız ekran; MQTT sözleşmesi (1.2.0), şemalar ve HTTP/WS uçları değişmez. Görev raporu dışa aktarma ayrı görev.
- Başlangıç durumu: develop `8d593f0`. 3B görünümde (canlı harita ya da örnek bulut) ölçme yoktu; mesafe yalnız ızgaradan göz kararı okunuyordu.
- Ayrıntılı yapılanlar: (1) `frontend/src/measure.ts`: 3B mesafe, yol uzunluğu (yatay seçenekli), üstten alan (shoelace), kenar kesişme denetimi, tıklama ışınına en yakın harita noktasını seçme (`pickPoint`, kameraya en yakın kazanır), nokta yoksa z = 0 zemini (`rayGround`), Türkçe sayı yazımı ("12,40 m", "1.250 m²"). (2) `CloudView.tsx`: başlıkta "Ölç" düğmesi (Operasyon ve 3B Harita); açıkken sürüklemeden yapılan sol tık nokta ekler (sürükleme yine döndürür), artı imleci; sol üst kutuda Mesafe / Alan seçimi, değerler, sıradaki adım ipucu, Geri al / Temizle / Kapat. Noktalar sarı (harita noktası) ya da gri (zemin), çizgi ve alan dolgusu bulutun üstünde çizilir. Canlı harita yenilenince noktalar kalır (aynı `map` çerçevesi). (3) `styles.css` ölçüm kutusu. (4) Kullanım kılavuzu ve frontend README.
- Değiştirilen/oluşturulan dosyalar: ground_station/frontend/src/measure.ts, measure.test.ts (yeni), CloudView.tsx, styles.css, ground_station/frontend/README.md, ground_station/KULLANIM_KILAVUZU.md, ground_station/UI_CONTRACT_FREEZE.md; workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya.
- Kararlar ve contract etkisi: Yalnız frontend. Hiçbir şey rovera gönderilmez, kaydedilmez, backend'e eklenmez. MQTT contract, şemalar, HTTP/WS uçları, alanlar ve hata kodları değişmedi; UI_CONTRACT_FREEZE.md "Additive changes" altına not düşüldü. Alan üstten bakış (x-y) alanıdır; tarama poligonunun kapladığı zemin alanıyla aynı anlamda.
- Doğrulama: backend 219 passed (değişmedi); frontend 141 passed + build (Mac). Bulut (1440x900, Fake Rover canlı harita 5462 nokta): Operasyon'da iki tıkla "Toplam 11,30 m, yükseklik farkı −0,07 m"; 3B Harita'da üç tık mesafe, sonra Alan'a geçip dört köşe "27,1 m², çevre 22,26 m"; sürükleme nokta eklemedi.
- Çalıştırılmayanlar: Gazebo canlı haritasıyla ve fiziksel roverla ölçüm (TURAN uyanınca); gerçek bir nesnenin bilinen boyuyla karşılaştırma.
- Git teslimi: Branch feature/gs-measure-3d; PR #66 (merge edildi, 2026-12-04, develop `df24624`).
- Handoff ve bağımlılıklar: Yok (yalnız GS).
- Açık riskler ve TBD: Hassasiyet harita çözünürlüğüyle sınırlı (canlı harita 0,2 m voksel). Seyrek yerde nokta en yakın voksele oturur; nokta yoksa z = 0'a konur ve kutu bunu yazar.
- Sonraki adım: PR merge; Veri & Raporlar görev raporu dışa aktarma (CSV/PDF) ayrı görev.

## 2026-12-03 — GS-FAILURE-REASONS-001 — Görev başarısızlık sebepleri Türkçe; backpack "Sırt çantası"

- Kayıt durumu: DONE
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu ve testleri Zeynep Çakır yazdı (develop `c12202b` üzerinde; bulutta mosquitto + Fake Rover + backend + Vite + başsız Chromium ile ekran kontrolü). Zeynep Mac'te betikle uyguladı, testleri çalıştırdı ve PR'ı açtı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: (1) Oğuzhan, `workspaces/_shared/HANDOFF.md` 2026-12-03 "Zeynep, 1": görev başarısız olunca gelen `error_code` değerlerini (`GOAL_NOT_TRAVERSABLE`, `GOAL_OUTSIDE_MAP`, `GOAL_NOT_REACHED`) ekranda Türkçe göster; sözleşme değişmiyor. (2) İlker: tespit panelinde `backpack` "İşaret nesnesi" yerine "Sırt çantası" olsun (sahada gerçek çanta test nesnesi sanılmasın); testlerde yanına "(test işaret nesnesi)" notu. Canlı 3B harita (aynı HANDOFF kaydının 2. işi) ayrı görevde.
- Başlangıç durumu: develop `c12202b`. Görev geçmişinde ve olay kaydında `error_code` İngilizce kod olarak görünüyordu; başarısız görev "Görev durumu" kartından hemen kayboluyordu.
- Ayrıntılı yapılanlar: (1) `frontend/src/failures.ts`: kod → Türkçe etiket tablosu (HANDOFF'taki üç navigasyon kodu Oğuzhan'ın önerdiği metinle; Gateway, survey ve Fake Rover'ın diğer kodları da), `detail`'deki "Stopped X.X m from the goal." mesafesi; bilinmeyen kod olduğu gibi. (2) "Görev durumu" kartı: en yeni görev başarısızsa ve aktif görev yoksa kırmızı kutuda Türkçe sebep büyük, "Hedefe X.X m kala durdu", açılır "Ayrıntı"da kod ve İngilizce `detail`. (3) Görev geçmişi: Türkçe sebep + mesafe, üstüne gelince kod ve `detail`. (4) Backend `failures.py` (aynı tablo, `test_failures.py` ikisini eşit tutar); olay kaydı: "başarısız (Hedef haritalanan alanın dışında, kod GOAL_OUTSIDE_MAP)". (5) `CLASS_INFO` `backpack` = "Sırt çantası"; kaynak simülasyonsa (Fake / Gazebo) "Sırt çantası (test işaret nesnesi)", fiziksel roverda yalnız "Sırt çantası"; tür `marker` kaldı. (6) `tools/failure_reasons_demo.py`: Gazebo olmadan ekranda görmek için broker'a dört kısa başarısız görev yayınlar (sözleşmeye göre doğrulanmış, retain false).
- Değiştirilen/oluşturulan dosyalar: ground_station/frontend/src/failures.ts, failures.test.ts (yeni), MissionStatus.tsx, MissionList.tsx, App.tsx, DetectionPanel.tsx, detections.ts, detections.test.ts, styles.css, README.md; ground_station/backend/src/gs_backend/failures.py, tests/test_failures.py (yeni), events.py, README.md; ground_station/tools/failure_reasons_demo.py (yeni); ground_station/UI_CONTRACT_FREEZE.md; workspaces/_shared/HANDOFF.md, workspaces/ai_perception/HANDOFF.md; workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya.
- Kararlar ve contract etkisi: Yalnız ekran metinleri. MQTT contract, şemalar, HTTP/WS uçları, alanlar ve GS hata kodları değişmedi (`error_code` zaten serbest metin). UI_CONTRACT_FREEZE.md "Additive changes" altına not düşüldü. Navigasyon sebepleri sürüş maliyetidir, güvenlik ya da tarama ifadesi değildir; etiketlerde "mayın/tehlike" yok (testli).
- Doğrulama: backend 219 passed; frontend 128 passed + build (Mac). Bulut: `failure_reasons_demo.py` ile kartta "Hedef geçilmez zeminde ...", "Hedefe 3.4 m kala durdu", Ayrıntı'da `GOAL_NOT_TRAVERSABLE`; geçmişte dört satır Türkçe (bilinmeyen `DEMO_NEW_CODE` olduğu gibi); olay kaydında Türkçe. Tespit panelinde AI örnek tekrarıyla "Sırt çantası (test işaret nesnesi)".
- Çalıştırılmayanlar: Gazebo'da gerçek ulaşılamayan hedef (TURAN uyanınca); fiziksel rover.
- Git teslimi: Branch feature/gs-failure-reasons; PR #65 (merge edildi, 2026-12-03).
- Handoff ve bağımlılıklar: Oğuzhan'ın HANDOFF 2026-12-03 kaydının 1. işi; Gateway yeni kod eklerse `failures.ts` ve `failures.py` tablosuna satır eklenir (eklenmezse kod olduğu gibi görünür).
- Açık riskler ve TBD: Mesafe yalnız `detail` İngilizce cümlesinden okunuyor; Gateway cümleyi değiştirirse mesafe görünmez, sebep yine görünür.
- Sonraki adım: PR merge; canlı 3B harita (MQTT 1.2.0) ayrı PR.

## 2026-12-04 — GS-LIVE-MAP-001 — Canlı 3B harita paneli ve MQTT sözleşmesi 1.2.0 (`mapping_cloud`)

- Kayıt durumu: DONE
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu, testleri ve belgeleri Zeynep Çakır yazdı (develop `0988dbb` üzerinde; bulutta mosquitto + Fake Rover + backend + Vite + başsız Chromium ile canlı ve bayat harita ekran görüntüleri ve `gs_e2e_check.py demo` 13/13). Zeynep Mac'te betikle uyguladı, ekranı kendi tarayıcısında kontrol etti, uçtan uca demo kontrolünü koşturdu ve PR'ı açtı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: `workspaces/_shared/HANDOFF.md` 2026-12-03 kaydı, Zeynep 2 (Oğuzhan, ADR 2026-12-03 "Canlı 3B Harita Yer İstasyonunda"): arka uç `rover/{rover_id}/mapping/cloud` konusunu dinlesin, büyük yükü olay akışına koymadan son haritayı tutsun ve 3B panele versin; "3B Harita" paneli kayıtlı örnek yerine canlı haritayı göstersin; sahte araç eşdeğerlik için örnek bir bulut yayınlasın; "12 konu" testleri 13'e çıksın; `compatibility/mqtt_contract.yaml` 1.2.0 aynı teslimde.
- Başlangıç durumu: develop `0988dbb`. Araç tarafı hazırdı (`rover_gateway/map_cloud.py`, `telemetry_node.py`: sözleşmede `mapping_cloud` görünce yayına başlar); şema `interfaces/schemas/mapping_cloud.schema.json` ve örnek vardı; sözleşme 1.1.0 (12 konu). 3B panel yalnız kayıtlı `colorized_map.ply` gösteriyordu ("canlı aktarım TBD").
- Ayrıntılı yapılanlar: (1) Sözleşme: `mapping_cloud` (`rover/{rover_id}/mapping/cloud`, qos 0, retain false), `contract_version` 1.2.0; `versions.yaml`, `validate_ros_contract.py`, `validate_examples.py` yorumu, şema başlığı; `rover_gateway` testinde "konu yoksa yayın yok" artık 1.1.0 kopyasıyla deneniyor. (2) Backend `live_map.py`: yalnız son harita bellekte; `points_b64` uzunluğu `point_count` ile tutmazsa `schema_invalid`; harita `/api/rover` anlık durumuna, `/ws` akışına ve olay kaydına girmez (backend açılışında bir kez `live_map_first` olayı); yeni uç `GET /api/map/live?known=<message_id>` (yaş, bayat sınırı 15 s, sayılar; noktalar yalnız harita değiştiyse). (3) Frontend `liveMap.ts` (uint16 LE x y z cm + origin çözme, yüksekliğe göre renk, durum metinleri) ve `useLiveMap.ts` (2 s'de bir sorar); `CloudView` varsayılan "Canlı", istenirse "örnek"; başlıkta "canlı · N sn" ya da "bayat"; bayat harita soluk; bilgi kutusunda nokta sayısı (kırpıldıysa kaynak sayısı), harita yaşı, 0.2 m voksel; "boş görünen yer güvenli değildir" notu; kaynak etiketi rover verisi gibi (FAKE/GAZEBO/FİZİKSEL). (4) Fake Rover `live_map.py`: gittiği yerin 8 m çevresinde engebeli zemin + birkaç kaya/duvar/gövde, Gateway ile aynı paketleme ve sınırlar (0.2 m, en çok 40 000 nokta, 5 s), `--no-live-map`. (5) `gs_e2e_check.py`: 3B harita 400 kB ayrı sınırla (diğer konular 64 kB), yeni D13 kontrolü. (6) Belgeler: UI_CONTRACT_FREEZE ek değişiklik, backend/frontend README, KULLANIM_KILAVUZU, DEMO_PAKETI, TESLIM, CONTRACT_USAGE, MESSAGE_SCHEMAS, şema README, rover_mock README.
- Değiştirilen/oluşturulan dosyalar: compatibility/mqtt_contract.yaml, compatibility/versions.yaml; interfaces/schemas/mapping_cloud.schema.json, interfaces/schemas/README.md, interfaces/tests/validate_examples.py, interfaces/tests/validate_ros_contract.py; ros2_ws/src/rover_gateway/test/test_gateway_map_cloud.py; ros2_ws/src/rover_mock/README.md, standalone/src/rover_mock_gateway/fake_rover.py, live_map.py (yeni), tests/test_contract.py, tests/test_live_map.py (yeni); ground_station/backend/src/gs_backend/live_map.py (yeni), state.py, transport.py, main.py, openapi.json, README.md, tests/test_live_map.py (yeni), test_contract.py, test_ui_contract.py; ground_station/frontend/src/liveMap.ts (yeni), liveMap.test.ts (yeni), useLiveMap.ts (yeni), CloudView.tsx, App.tsx, api.ts, sources.ts, sources.test.ts, operation.ts, styles.css, README.md; ground_station/tools/gs_e2e_check.py; ground_station/UI_CONTRACT_FREEZE.md, TESLIM.md, KULLANIM_KILAVUZU.md, DEMO_PAKETI.md; docs/10_interfaces_protocols/MESSAGE_SCHEMAS.md; workspaces/ground_station/CONTRACT_USAGE.md, ACTIVE_TASK.md, STATUS.md, WORKLOG.md; workspaces/_shared/HANDOFF.md (Zeynep yanıtı); bu dosya (GS-OPS-LAYOUT-FIX-001 kaydı DONE).
- Kararlar ve contract etkisi: MQTT registry 1.1.0 -> 1.2.0 (ADR 2026-12-03 kabul edildi, Oğuzhan "1.2.0'ı da sen yazarsın"); payload şemaları 1.0.0 ve var olan konular değişmedi; ROS 1.5.0 değişmedi. Ground Station HTTP'ye bir uç eklendi (`GET /api/map/live`), UI_CONTRACT_FREEZE.md'de "Additive changes" altında; sabit alanlar, WebSocket türleri ve hata kodları aynı. Bayat sınırı 15 s (HANDOFF önerisi). Harita yalnız geometri; renk yok (ADR 2026-11-28). Seyrek seyir haritası: tarama, temizlik ya da güvenlik ürünü değildir.
- Doğrulama: backend 215 passed; Fake Rover 43 passed; frontend 120 passed + build (Mac). Uçtan uca: gs_e2e_check demo 13/13 geçti (Mac, Fake Rover; D13 canlı 3B harita panele geliyor, anlık durumda değil). Bulut: canlı harita Operasyon ve 3B Harita sekmesinde görüldü (Fake Rover, 1512×900), rover durunca 15 s sonra "bayat" ve soluk; en büyük harita mesajı ~75 kB (kırpılmamış), tam boy (40 000 nokta) ~320 kB test edildi.
- Çalıştırılmayanlar: Gazebo (TURAN) ile canlı harita; `rover_gateway` ROS testleri (`test_gateway_map_cloud.py`, rclpy gerekli) Mac'te ve bulutta koşulmadı, Rover Core'da koşulmalı; fiziksel rover; telsiz bant genişliği ölçümü.
- Git teslimi: Branch feature/gs-live-map; PR #64 (merge edildi, 2026-12-03).
- Handoff ve bağımlılıklar: `workspaces/_shared/HANDOFF.md` 2026-12-03 kaydına Zeynep yanıtı (2) yazıldı. Rover Core: `test_gateway_map_cloud.py` değişikliği ve Gazebo'da canlı harita denemesi.
- Açık riskler ve TBD: Sim yer tutucu bant genişliği (~64 kB/s) gerçek telsizde ölçülmedi. Rover ile Ground Station saatleri farklıysa harita yaşı yanlış görünebilir (diğer konulardaki bayatlık kuralı gibi). 40 000 noktadan büyük haritalar kırpılır (`truncated`); panel bunu yazar.
- Sonraki adım: PR merge; TURAN uyanınca Gazebo'da `sim.launch.py` + ağ geçidi ile canlı harita denemesi.

## 2026-12-03 — GS-OPS-LAYOUT-FIX-001 — Operasyon ekranı görünüm düzeltmesi: 3B harita, sekmeler, 2B harita, Gateway etiketi

- Kayıt durumu: DONE
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu ve testleri Zeynep Çakır yazdı (PR #59 merge'ü sonrası develop üzerinde; bulutta mosquitto + Fake Rover + backend + Vite + başsız Chromium ile 1440×813, 1512×900, 1920×1080 ekran görüntüleri ve EXP_GCS_008 kontrolü). Zeynep Mac'te betikle uyguladı, ekranı kendi tarayıcısında kontrol etti ve PR'ı açtı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Zeynep'in Mac ekran görüntüsü (Safari, ~1440 px genişlik): 3B nokta bulutu kutunun altına kaymış ve kesik; üstteki altı sekme iki satıra bölünüp "Operasyon" yukarıda kesiliyor; 2B harita küçük bir kare, çevresinde boşluk; "Gateway ?" ne demek belli değil. Yalnız görünüm; UI sözleşmesi (UI_CONTRACT_FREEZE.md) dondurulmuş, uçlar aynı kalmalı.
- Başlangıç durumu: develop `320ad08` (PR #59 dahil). Sekmeler `flex-wrap: wrap` ile ikinci satıra iniyor, sayfa pencereden uzun oluyor, 3B satırı 120 px'e sıkışıp paneli taşıyordu; 3B kamera bulutun sınır küresine göre (birkaç uzak nokta yüzünden çok büyük) yerleşiyordu.
- Ayrıntılı yapılanlar: (1) Üst çubuk tek satır: sekmeler sarılmaz, dar ekranda küçülür, 1360 px altında simgeler gizlenir, gerekirse yana kayar. (2) Operasyon satır oranları 0.95/1.25/0.95; 3B satırında alt not yalnız hata/eksik dosya varsa görünür. (3) `scene3d.ts` `robustBox` (yüzde 3–97 kutusu, uzak tek tük noktaları yok sayar) ve `frameBox` (kutuyu pencerenin en/boy oranına göre sığdıran kamera); `CloudView` yüklenince ve pencere şekli değişince (operatör elle çevirmediyse) ortalar, "Ortala" aynı hesabı kullanır. (4) 2B harita kutuyu doldurur: `geometry.ts` `mapViewBox`/`boxToSvg`; 2·kapsam metrelik kare ve tüm çizimler aynı kalır, uzun kenarda fazladan metre gösterilir, ızgara kenara kadar çizilir, tıklama yeni viewBox'a göre çevrilir. (5) Gateway etiketi: yanıt yoksa "Gateway bilinmiyor" + açıklama; `useGateway` yanıt yokken 5 sn, sonra 30 sn'de bir yeniden sorar (önce yalnız bağlantı değişince soruyordu, bir kez kaçarsa "Gateway ?" kalıyordu).
- Değiştirilen/oluşturulan dosyalar: ground_station/frontend/src/CloudView.tsx, MapView.tsx, TopBar.tsx, gateway.ts, gateway.test.ts, geometry.ts, geometry.test.ts, scene3d.ts, scene3d.test.ts, styles.css, useGateway.ts; workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya (GS-H1-ORPHANED-001 kaydı DONE + merge commit).
- Kararlar ve contract etkisi: Yalnız görünüm. HTTP/WS uçları, alanlar, hata kodları, MQTT contract değişmedi; `GET /api/gateway` aynı uç, yalnız daha sık soruluyor. UI_CONTRACT_FREEZE.md'ye ek gerekmedi.
- Doğrulama: frontend 111 passed + build (Mac). Bulut: 1440×813'te sayfa pencereye sığıyor (kaydırma yok), üst çubuk 52 px tek satır, 3B kutu 594×161 ve bulut ortada; 2B harita 452×231 kutuyu dolduruyor; haritaya tıklama doğru koordinatı veriyor (x 10 · y 4 m). EXP_GCS_008 bulutta 11/11 (üst çubuk metinleri değişmedi).
- Çalıştırılmayanlar: Gazebo ve fiziksel rover ile görünüm; 1280 px ve altı (iki sütunlu, kaydırmalı düzen) bu görevde değişmedi.
- Git teslimi: Branch feature/gs-ops-layout-fix; PR #60 (merge edildi, 2026-12-03).
- Handoff ve bağımlılıklar: Yok.
- Açık riskler ve TBD: Çok geniş/kısa 3B kutularda bulut küçük görünebilir; "Ortala" ve fare ile yakınlaştırma çalışır.
- Sonraki adım: PR merge; TURAN uyanınca Gazebo tekrarları; W11 fiziksel Gateway.

## 2026-12-03 — GS-H1-ORPHANED-001 — H1 düzeltmesi: yeniden başlayan roverın unuttuğu görev ekranda aktif kalmasın

- Kayıt durumu: DONE
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu ve testleri Zeynep Çakır yazdı (PR #58 merge'ü sonrası develop üzerinde; bulutta mosquitto + Fake Rover + backend + Vite + başsız Chromium ile EXP_GCS_008 yeniden koşuldu). Zeynep Mac'te betikle uyguladı, testleri ve EXP_GCS_008'i çalıştırdı ve PR'ı açtı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: `ground_station/TESLIM.md` H1 (EXP_GCS_008 ilk koşusunda bulundu): Fake Rover yeniden başlayınca görevi unutuyor, rover kartı "Beklemede" derken görev durumu paneli eski görevi "running" göstermeye devam ediyordu. Dondurma sonrası hata düzeltmesi.
- Başlangıç durumu: develop `8a4e467` (PR #58 dahil). Yalnız yeni bir görev eskisinin yerine geçince (`superseded_by`) ya da hiç yanıt gelmezse (`no_answer_after_s`) Ground Station notu vardı.
- Ayrıntılı yapılanlar: (1) `state.py`: roverın `operating_state` `idle` olduğu an (`_idle_since`) ve her görev için son `mission_status` anı tutulur; `flag_orphaned()`: rover 5 s'den uzun `idle` ve son `accepted`/`running` durumundan beri görevden söz etmiyorsa göreve bir kez `orphaned_after_s` notu; roverın son durumu korunur; görevle ilgili yeni `mission_status` notu siler. (2) `main.py`: saniyede bir `check_orphaned()`, `mission_orphaned` uyarı olayı (`ORPHANED_AFTER_S = 5`). (3) Frontend: `orphaned_after_s` olan görev aktif sayılmaz, listede "sonuç gelmedi" (açıklamalı), olay gelince görev listesi yenilenir. (4) `gs_screen_record.py` S3b: unutulan görev ekranda aktif kalmıyor. (5) TESLIM.md H1 KAPANDI, kılavuza satır.
- Değiştirilen/oluşturulan dosyalar: ground_station/backend/src/gs_backend/state.py, main.py, tests/test_orphaned.py (yeni); ground_station/frontend/src/types.ts, MissionList.tsx, useRover.ts, missions.test.ts; ground_station/tools/gs_screen_record.py; ground_station/TESLIM.md, KULLANIM_KILAVUZU.md, DEMO_PAKETI.md; workspaces/ground_station/experiments/EXP_GCS_008.md ve raw/EXP_GCS_008_*; workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya (GS-HANDOFF-001 kaydı DONE + merge commit).
- Kararlar ve contract etkisi: MQTT contract değişmedi. `orphaned_after_s` görev nesnesinde Ground Station notu (geriye uyumlu ek alan, `superseded_by`/`no_answer_after_s` gibi); UI_CONTRACT_FREEZE sabit alanları değişmedi. Gazebo Gateway görev sürerken `autonomous` bildirdiği için (telemetry_node.py) Gazebo görevleri etkilenmez.
- Doğrulama: backend 207 passed; frontend 104 passed + build. EXP_GCS_008 Mac yeniden koşusu: PASSED, 11/11 kontrol geçti (S0–S8 ve H1 için S3b: rover, broker ve backend kesintisi ve dönüşü ekranda görüldü, unutulan görev aktif kalmadı).
- Çalıştırılmayanlar: Gazebo (TURAN) ile yeniden başlatma denemesi; fiziksel rover.
- Git teslimi: Branch feature/gs-h1-orphaned-mission; PR #59, merge commit `320ad08`.
- Handoff ve bağımlılıklar: Fiziksel roverın yeniden başlayınca görevi nasıl bildireceği Rover Core ile netleşmeli.
- Açık riskler ve TBD: Bir sağlayıcı görev sürerken `idle` bildirirse görev 5 s sonra "sonuç gelmedi" olur; bugünkü Fake ve Gazebo bunu yapmıyor.
- Sonraki adım: PR merge; TURAN uyanınca EXP_GCS_005/006/008 Gazebo tekrarı; W11 fiziksel Gateway.

## 2026-12-03 — GS-HANDOFF-001 — W14 teslim paketi: kaynak etiketleri, UI/backend şeması, metrikler, açık hatalar, kullanım kılavuzu, bağlantı kopması ekran kaydı

- Kayıt durumu: DONE
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu, belgeleri, ekran kaydı aracını ve testleri Zeynep Çakır yazdı (Zeynep'in develop `d0511b5` zip'i üzerinde; bulutta mosquitto + Fake Rover + backend + Vite + başsız Chromium ile denendi). Zeynep Mac'te betikle uyguladı, testleri ve EXP_GCS_008 ekran kaydını çalıştırdı ve PR'ı açtı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: deadlines.pdf Ground W14: "Son demo paketinde Fake/Gazebo/Physical kaynaklarını açık etiketle" ve "UI/backend şeması, metrikler, açık hatalar ve kullanım kılavuzunu teslim et"; W13 ikinci satırın simülasyonda yapılabilen kısmı: "Bağlantı kopması ve operatör görünürlüğü testlerinin ekran kaydını sakla" (Fake Rover, tek bilgisayar). Zeynep'in hedefi: kalan Ground Station işleri Aralık ortasına kadar.
- Başlangıç durumu: develop `d0511b5` (PR #57 dahil, W10 dondurma). Ekranda yalnız "simulated" rozeti vardı, Fake mi Gazebo mu olduğu yazmıyordu; olay kaydı CSV'sinde kaynak yoktu; HTTP şeması yalnız README ve kodda; metrikler ve açık hatalar deney kayıtlarına dağılmıştı; kullanım kılavuzu ve bağlantı kopması ekran kaydı yoktu.
- Ayrıntılı yapılanlar: (1) Kaynak etiketleri: `frontend/src/sources.ts` (rover verisi için roverın `runtime_mode`'u, yoksa Gateway dosyası adı, yoksa "bilinmiyor"; kamera Gateway'e göre; 3B bulut hep "ÖRNEK"), `SourceTag.tsx`, `useGateway.ts`; üst çubukta `KAYNAK:` etiketi, rover kartı, kamera (`KAMERA`/`TESPİT`), 3B harita, Ayarlar'da "Veri kaynakları". (2) Backend olaylarına `source` alanı (`events.py` `data_source`, `fake`/`gazebo`/`physical`/`unknown`; rover `runtime_mode`'u olaydan önce okunur); ekranın CSV'sinde `source` sütunu (ekranın kendi satırları `ekran`). (3) `gs_backend/schema_export.py` + `backend/openapi.json` (19 rota) + `tests/test_handoff.py` (dosya kodla aynı, her rota UI_CONTRACT_FREEZE.md'de). (4) `ground_station/tools/gs_screen_record.py` (EXP_GCS_008): kendi broker/Fake Rover/backend/ekranını boş portlarda açar, tarayıcıyla S0–S8 adımlarını (görev, rover kesintisi, broker kesintisi + 503, backend kesintisi, dönüşler, CSV) alt yazılı kaydeder, her adımı ekranın kendisinden denetler, mp4 + adım resimleri yazar. (5) Belgeler: `ground_station/KULLANIM_KILAVUZU.md`, `TESLIM.md` (şema, WS mesajları, EXP_GCS_001–008 metrikleri, H1–H11 açık hatalar), `DEMO_PAKETI.md` (17 kanıt kaynağıyla). (6) `vite.config.ts` `GS_BACKEND` ile başka backend'e yönlenebilir.
- Değiştirilen/oluşturulan dosyalar: ground_station/backend/src/gs_backend/events.py, main.py, schema_export.py (yeni), openapi.json (yeni), tests/test_sources.py (yeni), tests/test_handoff.py (yeni); ground_station/frontend/src/sources.ts (yeni), sources.test.ts (yeni), SourceTag.tsx (yeni), useGateway.ts (yeni), App.tsx, TopBar.tsx, RoverCard.tsx, DetectionPanel.tsx, CloudView.tsx, InfoPages.tsx, events.ts, events.test.ts, types.ts, styles.css, vite.config.ts; ground_station/tools/gs_screen_record.py (yeni); ground_station/KULLANIM_KILAVUZU.md, TESLIM.md, DEMO_PAKETI.md (yeni), UI_CONTRACT_FREEZE.md; workspaces/ground_station/experiments/EXP_GCS_008.md (yeni), raw/EXP_GCS_008_results.jsonl (yeni), raw/EXP_GCS_008_olay_kaydi.csv (yeni); workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya (GS-GATEWAY-ENDPOINT-001 kaydı DONE + merge commit).
- Kararlar ve contract etkisi: MQTT contract ve şemalar değişmedi. Olay nesnesine `source` alanı eklemesi geriye uyumlu (UI_CONTRACT_FREEZE.md "Additive changes" bölümüne yazıldı); sabit alanlar değişmedi. Kaynak hiçbir yerde tahmin edilmez ("bilinmiyor"). Video ve resimler boyut yüzünden git'e girmez; teslim klasöründe (`~/Desktop/TURAN_Ground_teslim`) ve proje dosyalarında saklanır.
- Doğrulama: backend 203 passed; frontend 103 passed + build (A'da geçti). EXP_GCS_008 Mac koşusu: PASSED, 10/10 kontrol geçti (S0–S8: rover, broker ve backend kesintisi ve dönüşü ekranda görüldü). Ayrıntı `workspaces/ground_station/experiments/EXP_GCS_008.md`.
- Çalıştırılmayanlar: Gazebo (TURAN) ve fiziksel rover ile ekran kaydı; gerçek ağ (Tailscale/saha). Safari ile otomatik kayıt (kayıt Chrome/Chromium ile; ekran Safari'de W08'de elle denenmişti).
- Git teslimi: Branch feature/gs-handoff-package; PR #58, merge commit `8a4e467`.
- Handoff ve bağımlılıklar: Açık hatalar TESLIM.md H1–H11; H1 (rover yeniden başlayınca görev "sürüyor" kalıyor) Ground Station'da ayrı düzeltme görevi; H7 Gazebo kamerası ve H10 fiziksel Gateway değerleri Rover Core'da.
- Açık riskler ve TBD: Tek bilgisayar kaydı; Gazebo tekrarı TURAN uyanınca aynı araçla (`GS_GATEWAY=gazebo`).
- Sonraki adım: PR merge; H1 düzeltmesi; TURAN uyanınca EXP_GCS_005/006/008 Gazebo tekrarı; W11 fiziksel Gateway değerleri gelince `gateway_check.py check`.

## 2026-12-02 — GS-GATEWAY-ENDPOINT-001 — W10 fiziksel Gateway için adres (endpoint) ayarı, UI contract değişmeden

- Kayıt durumu: DONE
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu, prova aracını ve testleri Zeynep Çakır yazdı (Zeynep'in develop `6181da9` zip'i üzerinde; bulutta mosquitto (düz + TLS/şifreli dinleyici) + Fake Rover + backend + tarayıcı ile denendi). Zeynep Mac'te betikle uyguladı, testleri ve EXP_GCS_007 provasını çalıştırdı ve PR'ı açtı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: deadlines.pdf W10 Ground Station: "Fiziksel Gateway'e geçiş için endpoint konfigürasyonu; UI contract değişmesin" ve "31 Aralık'a kadar UI/backend/broker şemalarını, demo ve testleri dondur". Gerçek fiziksel Gateway yok (W11); prova tek bilgisayarda Fake Rover ile.
- Başlangıç durumu: develop `6181da9` (PR #56 dahil). Gateway değiştirmek `.env` içindeki `MQTT_HOST`/`MQTT_PORT`'u elle değiştirmek demekti; TLS yoktu; ekranda hangi Gateway'e bağlı olunduğu görünmüyordu; fiziksel rovera Ground Station'dan hareket komutu gitmesini engelleyen bir şey yoktu; UI contract hiçbir yerde sabitlenmemişti.
- Ayrıntılı yapılanlar: (1) `config.py`: `GS_GATEWAY=<ad>` -> `ground_station/gateways/<ad>.env`; sıra kabuk > uç dosyası > `.env`; uç seçilince `.env`'in broker/video değerleri kullanılmaz; uç dosyasında yalnız adres anahtarları; boş `MQTT_HOST` veya bulunamayan CA dosyasında backend açılmaz (Türkçe neden). İsteğe bağlı `MQTT_TLS`, `MQTT_CA_FILE`, `MQTT_TLS_INSECURE` (`transport.py` `setup_tls`). (2) `gateway.py` + `GET /api/gateway`: uç adı/türü, host:port, TLS, giriş var/yok (şifre asla), video adresi, roverın `runtime_mode`'u ve uyuşmazlık uyarısı. (3) Fiziksel hareket kilidi: uç adı `physical` ile başlıyorsa ya da rover `runtime_mode: real` bildiriyorsa navigate/survey/return_home ve onaylı taslak `409 PHYSICAL_MOTION_BLOCKED`, `command_refused` olayı, broker'a hiçbir şey gitmez; Dur hiç kilitlenmez; `GS_PHYSICAL_MOTION=allowed` yalnız kabuktan okunur. (4) `ground_station/tools/gateway_check.py`: `check` (komut göndermeden ağ, giriş, TLS, rover, video, çalışan backend), `rehearsal` (kendi mosquitto'su: rover için düz yerel dinleyici, Ground Station için TLS + şifreli dinleyici; gerçek backend'i farklı uç dosyalarıyla açıp R1-R7 kontrolleri), `report`. (5) Frontend: üst çubukta Gateway etiketi (kilitliyken turuncu), Ayarlar'da Gateway sütunu, kilit hatası operatör diliyle. (6) UI contract dondurma: `ground_station/UI_CONTRACT_FREEZE.md` ve her uç türü için uçları/alanları sabitleyen `tests/test_ui_contract.py`.
- Değiştirilen/oluşturulan dosyalar: ground_station/backend/src/gs_backend/config.py, gateway.py (yeni), main.py, transport.py, tests/test_gateway.py (yeni), tests/test_ui_contract.py (yeni), README.md; ground_station/gateways/README.md, fake.env, gazebo.env.example, physical.env.example (yeni); ground_station/tools/gateway_check.py (yeni); ground_station/UI_CONTRACT_FREEZE.md (yeni); ground_station/frontend/src/gateway.ts, gateway.test.ts (yeni), TopBar.tsx, InfoPages.tsx, MissionCommands.tsx, api.ts, styles.css, README.md; docs/07_ground_station/real_hardware_migration.md; .gitignore; workspaces/ground_station/experiments/EXP_GCS_007.md (yeni) ve raw/EXP_GCS_007_results.jsonl (yeni); workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md, HANDOFF.md; bu dosya (GS-E2E-DEMO-001 kaydı DONE + merge commit).
- Kararlar ve contract etkisi: MQTT contract ve şemalar değişmedi. `/api/gateway`, `PHYSICAL_MOTION_BLOCKED` ve uç dosyaları yalnız Ground Station'ın kendi alanında (DECISION_AUTHORITY). Fiziksel değerler (adres, TLS/şifre, ROVER_ID, video) tahmin edilmedi, örnek dosyalarda boş/TBD. Ground Station'daki kilit, rover tarafındaki güvenlik kapılarının yerine geçmez; ek bir kilittir. Ekrandaki Dur fiziksel E-stop değildir.
- Doğrulama: backend 190 passed; frontend 97 passed + build (A'da geçti). EXP_GCS_007 Mac provası: PASSED, 24/24 kontrol geçti (fake 5/5, fiziksel prova TLS+şifre 8/8, kilit açık 3/3, yanlış şifre 3/3, yanlış sertifika 3/3, adres boş 1/1, UI contract aynı 1/1). Ayrıntı `workspaces/ground_station/experiments/EXP_GCS_007.md`.
- Çalıştırılmayanlar: Gerçek fiziksel Gateway ve saha/özel ağ (W11, güvenlik kabulü sonrası); Gazebo (TURAN) üzerinden `gazebo.env` ile bağlantı bu görevde koşulmadı; gerçek kamera WHEP adresi (video ADR'ı bekleniyor).
- Git teslimi: Branch feature/gs-gateway-endpoint; commit `ba82f96`; PR #57, merge commit `d0511b5`.
- Handoff ve bağımlılıklar: Oğuzhan: fiziksel Gateway değerleri (HANDOFF.md 2026-12-02), fiziksel `rover_gateway`'in `runtime_mode: real` yayınlaması, broker TLS/kimlik kararı.
- Açık riskler ve TBD: Tek bilgisayar provası; gerçek ağ gecikmesi ve TLS sertifika dağıtımı sahada denenmedi. Kilit, uç adına ve roverın kendi bildirdiği moda dayanır; yanlış adlandırılmış bir uçta rover `real` bildirince yine kilitlenir.
- Sonraki adım: PR merge; W11 fiziksel Gateway değerleri gelince `physical.env` + `gateway_check.py check`; Aralık ortasına kadar kalan GS işleri yalnız hata düzeltme (dondurma).

## 2026-12-02 — GS-E2E-DEMO-001 — W09 uçtan uca simülasyon demosu, kullanıcı hata durumları ve video taşıması

- Kayıt durumu: DONE
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu, ölçüm aracını ve testleri Zeynep Çakır yazdı (Zeynep'in develop `1bcf6ec` zip'i üzerinde; bulutta mosquitto + Fake Rover + backend + MediaMTX + sahte kamera + tarayıcı ile denendi). Zeynep Mac'te betikle uyguladı, testleri ve EXP_GCS_006 koşusunu çalıştırdı ve PR'ı açtı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: deadlines.pdf W09 Ground Station ikinci satırı: "Uçtan uca simülasyon demo, kullanıcı hata durumları ve video taşımasını doğrula." Fake Rover (L0) ile tek bilgisayar; Gazebo (TURAN) kısmı açık.
- Başlangıç durumu: develop `1bcf6ec` (PR #55 dahil). Uçtan uca akışın tek seferde doğrulandığı bir araç yoktu; kesişen alan yalnız ekranda engelleniyordu; kapalı rovera giden komut sonsuza kadar "gönderildi" kalıyordu; düğmeye iki kez hızlı basmak iki görev gönderebiliyordu; sahte kamera `kill` ile durunca ffmpeg arkada yayına devam ediyordu.
- Ayrıntılı yapılanlar: (1) `ground_station/tools/gs_e2e_check.py`: operatör gibi yalnız HTTP API ile çalışır, broker'ı yandan dinleyip gerçekten ne gittiğini sayar; aşamalar demo, hatalar, rover kapalı/geri, broker kapalı/geri, video/kesinti/geri, rapor; eşikler dosyada sabit. Video, aiortc ile tarayıcının yaptığı gibi WebRTC/WHEP üzerinden gerçekten oynatılır. (2) Backend: `polygon.py` ile kesişen ya da 1 m²'den küçük alan `422 POLYGON_INVALID` (onaylı taslak dahil); 10 sn içinde hiç `mission_status` gelmeyen görev komutuna `no_answer_after_s` notu ve tek `command_no_answer` uyarısı; sesli istekte "engeli yok say" güvenlik atlatma olarak reddedilir; çok küçük sesli alan taslağı hazır olmaz. (3) Frontend: görev başlatan düğmeler istek bitene kadar kilitli ("Gönderiliyor…"), Durdur hiç kilitlenmez; yanıtsız görevde "yanıt yok" rozeti ve Görev durumunda açıklama; `POLYGON_INVALID` operatör diliyle. (4) Fake kamera: SIGTERM'de ffmpeg de durur (arkada yetim yayın kalmaz).
- Değiştirilen/oluşturulan dosyalar: ground_station/tools/gs_e2e_check.py (yeni); ground_station/backend/src/gs_backend/polygon.py (yeni), main.py, state.py, drafts.py, tests/test_user_errors.py (yeni), tests/test_gs_e2e_check.py (yeni), tests/test_drafts.py, README.md; ground_station/frontend/src/App.tsx, MissionCommands.tsx, QuickCommands.tsx, MissionList.tsx, MissionStatus.tsx, types.ts, useRover.ts, styles.css, missions.test.ts, README.md; ros2_ws/src/rover_mock/standalone/src/rover_mock_gateway/fake_camera.py, tests/test_fake_camera.py, README.md; workspaces/ground_station/experiments/EXP_GCS_006.md (yeni) ve raw/EXP_GCS_006_results.jsonl (yeni); workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya.
- Kararlar ve contract etkisi: MQTT contract değişmedi. Yeni hata kodu ve görev notu yalnız Ground Station'ın kendi HTTP uçlarında (alan kararı, DECISION_AUTHORITY). Yanıtsız görev aktif kalır, Durdur hep kullanılabilir; komutlar asla bekletilmez veya kendiliğinden yeniden gönderilmez.
- Doğrulama: backend 159 passed, Fake Rover 34 test (A'da geçti), frontend  + build. EXP_GCS_006 Mac koşusu: 46/46 kontrol geçti (uçtan uca demo 12/12, kullanıcı hataları 12/12, rover kesintisi 5/5, broker kesintisi 7/7, video 10/10). Ayrıntı `workspaces/ground_station/experiments/EXP_GCS_006.md`.
- Çalıştırılmayanlar: Gazebo Gateway ve gerçek Gazebo kamerası ile (TURAN uykuda; Gazebo kamerası için RTSP yayıncısı Rover Core'da bekliyor); Safari'nin kendisiyle otomatik oynatma (aynı WHEP ucu aiortc ile oynatıldı; Safari W08'de elle doğrulanmıştı).
- Git teslimi: Branch feature/gs-e2e-demo; commit `04fa374`; PR #56, merge commit `6181da9`.
- Handoff ve bağımlılıklar: Oğuzhan: TURAN uyanınca aynı araçla Gazebo koşusu (`MQTT_HOST` TURAN, video aşamaları RTSP yayıncısı gelince); VIDEO_TRANSPORT ADR'ı.
- Açık riskler ve TBD: Tek bilgisayar ölçümü; Tailscale/saha ağı yok. Gazebo'nun görev yanıt süresi 10 sn'yi aşarsa "yanıt yok" erken görünebilir (geç yanıt notu siler).
- Sonraki adım: PR merge; W10 fiziksel Gateway için endpoint konfigürasyonu (UI contract değişmeden), ardından yazılım dondurma.

## 2026-12-02 — GS-VOICE-DRAFTS-001 — W08 sesli/yazılı istekleri üst düzey görev taslağına çevirme

- Kayıt durumu: DONE
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu ve testleri Zeynep Çakır yazdı (Zeynep'in develop `05b9313` zip'i üzerinde, bulutta mosquitto + Fake Rover + backend + tarayıcı ile denendi). Zeynep Mac'te betikle uyguladı, testleri koşturdu, ekranda denedi ve PR'ı açtı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: deadlines.pdf W08 Ground Station: "Sesli istekleri önce yüksek seviyeli taslak/operatör kontrolü olarak ele al." Backend + frontend; MQTT contract ve Fake Rover değişmedi.
- Başlangıç durumu: develop `05b9313` (PR #54 dahil). Sesli/yazılı istek yolu yoktu; komutlar yalnız düğmelerle gidiyordu.
- Ayrıntılı yapılanlar: (1) Backend `drafts.py`: kural tabanlı Türkçe ayrıştırıcı; tek istek -> tek taslak (navigate_to, survey_area, stop, return_home). Sayılar yalnız metinden; eksikse `needs_input`, tahmin yok. Sürüş sözcükleri, güvenlik atlatma ve WGS84 hedef reddedilir; sözleşmede komutu olmayan eylemler (fotoğraf, incele, rapor) "TBD". Taslak 2 dk yaşar, bir kez onaylanır. (2) API: `POST /api/drafts` (göndermez), `GET /api/drafts`, `POST /api/drafts/{id}/approve` (tek yol, aynı şema denetimi), `.../reject`; olay kaydına draft_created/approved/rejected. (3) Frontend: Görev komutlarında "Sesli İstek" sekmesi; mikrofon (Web Speech API, tr-TR) veya yazı; taslak kartı (durum, eylem, özet, duyulan metin, sorunlar, uyarılar, geri sayım), Onayla ve gönder / Reddet; taslağın hedefi/alanı 2B ve 3B haritada önizlenir.
- Değiştirilen/oluşturulan dosyalar: ground_station/backend/src/gs_backend/drafts.py (yeni), main.py, tests/test_drafts.py (yeni), README.md; ground_station/frontend/src/voice.ts, voice.test.ts, VoiceRequest.tsx (yeni), MissionCommands.tsx, App.tsx, api.ts, styles.css, README.md; workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya.
- Kararlar ve contract etkisi: Contract değişmedi. Ses yalnız tarayıcıda metne çevrilir (Safari/Chrome bunun için Apple/Google sunucusu kullanabilir); backend'e yalnız metin gelir. LLM kullanılmadı; ileride LLM aynı taslak biçimini doldurabilir, onay adımı değişmez. Ekrandaki Durdur fiziksel E-stop değildir.
- Doğrulama: backend 136 test (+2 broker testi; Mac'te mosquitto açıkken 138), frontend 92 test + build. Bulutta Fake Rover ile uçtan uca: "x 5 y 3 noktasına git" -> onay -> görev tamamlandı; "0 0 ile 10 8 arasını tara" -> onay -> tarama başladı; "acil dur" -> onay -> görev iptal (safety_request); "ileri git 2 metre" reddedildi; "alanı tara" eksik bilgi. Mac çıktısı betikte.
- Çalıştırılmayanlar: Gazebo ile (TURAN); gerçek mikrofonla konuşma tanıma bulutta denenemedi, Mac'te Safari/Chrome ile denenir.
- Git teslimi: Branch feature/gs-voice-drafts; commit `f5a5475`; PR #55, merge commit `1bcf6ec`.
- Handoff ve bağımlılıklar: Oğuzhan/İlker: capture_image, inspect, generate_report için sözleşme komutu gelirse ayrıştırıcıya eklenir. W13: onaylı üst düzey eylemin Otonom ile denenmesi.
- Açık riskler ve TBD: Ayrıştırıcı kurallı; beklenmedik cümle "anlaşılmadı" der (güvenli taraf). Konuşma tanıma doğruluğu tarayıcıya bağlı; operatör her zaman özeti ve haritadaki önizlemeyi görüp onaylar.
- Sonraki adım: PR merge; W09 tam simülasyonda sesli görev açıklaması denemesi.

## 2026-12-01 — GS-TURAN-GROUND-LAYOUT-001 — W10 ekranı TURAN Ground tasarımına yaklaştırma

- Kayıt durumu: DONE
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu ve testleri Zeynep Çakır yazdı (Zeynep'in develop `107ab74` zip'i üzerinde, bulutta mosquitto + Fake Rover + backend + tarayıcı ile denendi). Hedef tasarımı Zeynep verdi; Mac'te betikle uyguladı, testleri koşturdu, ekrana Fake Rover ile baktı ve PR'ı açtı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: W10 öncesi ekranın TURAN Ground referans tasarımına (docs/07_ground_station/TURAN_GROUND_REQUIREMENTS.md) yaklaştırılması. Yalnız frontend.
- Başlangıç durumu: develop `107ab74` (PR #53 dahil). Ekran tek sayfa: solda harita/3B sekmesi ve olay kaydı, sağda uzun panel sütunu.
- Ayrıntılı yapılanlar: (1) Üst çubuk: TURAN Ground adı, Operasyon / Görev Planlama / 3B Harita / Modüller / Veri & Raporlar / Ayarlar sekmeleri, Backend/Broker kutusu, saat ve tarih. (2) Operasyon tek ekran: rover kartı (durum, km/sa hız, batarya + varsa volt, RTK = bilinmiyor, local_map konum, yön, sıcaklık = yok, bağlantı), modül kartı, hızlı komutlar (Görevi Başlat, Durdur, Eve Dön, Noktaya Git; Duraklat ve Manuel Kontrol gri), E-stop notu; ön kamera + kamera listesi; harita + araç sütunu + yakınlaştırma; görev komutları sekmeleri (Bölge Taraması, Noktasal Git, Rota Takip Et = TBD, Eve Dön; şerit aralığı ve hız limiti TBD); küçük 3B harita + bilgi kutusu; görev durumu (alan/taranan/kalan/ulaşılamadı, tahmini süre = yok); harita katmanları listesi (iz, rota, şerit, alan, şüpheli, kamera; yasak bölge = TBD); kısa uyarı listesi. (3) Diğer sekmeler aynı panelleri büyük gösterir; Modüller ve Ayarlar salt okunur. (4) Neden-yok metinleri `src/operation.ts` içinde tek yerde, testli.
- Değiştirilen/oluşturulan dosyalar: ground_station/frontend/README.md; src/App.tsx, TopBar.tsx, MapView.tsx, CloudView.tsx, DetectionPanel.tsx, EventPanel.tsx, LayerToggles.tsx, styles.css; yeni src/operation.ts, operation.test.ts, RoverCard.tsx, QuickCommands.tsx, MissionCommands.tsx, MissionStatus.tsx, MissionList.tsx, InfoPages.tsx; silinen src/StatusPanel.tsx, MissionPanel.tsx; workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya.
- Kararlar ve contract etkisi: MQTT contract, backend ve Fake Rover değişmedi. Referans görseldeki değerler (48 V, RTK FIX, cm doğruluk, panorama) gösterilmez; kaynağı olmayan alan "yok/TBD". Ekrandaki Durdur yazılımsal `command/stop`'tur, fiziksel E-stop yerine geçmez.
- Doğrulama: frontend 87 test + build (Mac çıktısı betikte). Fake Rover ile 6 sekme ve alan taraması ekranda denendi.
- Çalıştırılmayanlar: Gazebo ile (TURAN uykuda); gerçek kamera ile canlı video bu görevde yeniden denenmedi.
- Git teslimi: Branch feature/gs-turan-ground-layout; commit `1bf7bb0`; PR #54, merge commit `05b9313`.
- Handoff ve bağımlılıklar: Oğuzhan: RTK fix alanı, duraklat/rota takibi/yasak bölge komutları, şerit aralığı/hız, modül protokolü için ADR/sözleşme kararı.
- Açık riskler ve TBD: 1280 px altı ekranda düzen kaydırmalı; uydu/arazi altlığı WGS84 + RTK kararına bağlı.
- Sonraki adım: W10 hata toplama ve teslim belgeleri.

## 2026-12-01 — GS-PARITY-LATENCY-001 — W09 yer istasyonu eşitliği ve gecikme ölçümü

- Kayıt durumu: DONE
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu, ölçüm aracını, testleri ve betikleri Zeynep Çakır yazdı (Zeynep'in develop zip'i üzerinde, bulutta mosquitto + Fake Rover + backend ile denendi). Zeynep Mac'te betikle uyguladı, testleri ve ölçümleri koşturdu, PR'ı açtı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: W09 (Ground EXP_GCS eşitlik ve gecikme). Ground Station backend + Fake Rover; Gazebo tarafı TURAN uyanınca.
- Başlangıç durumu: develop `d743f8b`. Oğuzhan'ın EXP_GCS_003 Bulgu 1'i (Fake Rover taranmamış zeminle "hepsi ziyaret edildi") ve düşük batarya eşitlik önerisi Zeynep'e açıktı; gecikme hiç ölçülmemişti.
- Ayrıntılı yapılanlar: (1) Fake Rover tarama: tamamlama kuralı Gazebo `coverage.completion` ile aynı (ada ya da bilinmeyen > %2 -> `partial` `PARTIAL_UNSCANNED_OR_UNREACHABLE` + gerekçe); keep-out içindeki rota noktaları silinmeyip kenara taşınıyor, araç içerideyse önce çıkıyor; şeritler poligonun iki kenarına yetişecek şekilde eşit aralıklı. (2) Fake Rover batarya: ≤ %20 yeni tarama `BATTERY_LOW` reddi, ≤ %10 tarama durur ve araç kendi izinden başlangıca döner (`partial`), Gazebo ADR'ıyla aynı. (3) `ground_station/tools/gcs_latency.py`: broker ve `/ws`'yi aynı anda dinleyip eşitlik, süreklilik, gecikme ve komut gidiş-dönüşünü ölçer; eşikler dosyada sabit. (4) Bulgu: ~40 ms bekleme TCP Nagle'dan; backend ve Fake Rover MQTT soketinde `TCP_NODELAY`, geliştirme broker ayarı `ground_station/tools/mosquitto_dev.conf` (`set_tcp_nodelay true`). (5) Deneyler EXP_GCS_004 (Fake eşitlik yeniden koşusu) ve EXP_GCS_005 (gecikme) kaydedildi, ilgili iki handoff'a Zeynep yanıtı yazıldı.
- Değiştirilen/oluşturulan dosyalar: ros2_ws/src/rover_mock/standalone/README.md, src/rover_mock_gateway/survey.py, fake_rover.py, tests/test_survey.py; ground_station/README.md, backend/README.md, backend/src/gs_backend/transport.py, backend/tests/test_gcs_latency.py (yeni), tools/gcs_latency.py (yeni), tools/mosquitto_dev.conf (yeni); workspaces/ground_station/experiments/EXP_GCS_004.md, EXP_GCS_005.md, raw/*.json (yeni), CONTRACT_USAGE.md, ACTIVE_TASK.md, STATUS.md, WORKLOG.md; workspaces/_shared/HANDOFF.md (iki Zeynep yanıtı); bu dosya.
- Kararlar ve contract etkisi: MQTT contract ve şemalar değişmedi. Fake-local tamamlama kodu `PARTIAL_UNREACHABLE_SUBAREA` yerine Gazebo'nun `PARTIAL_UNSCANNED_OR_UNREACHABLE`'ı (ekran bu koda göre dallanmıyor). TURAN broker ayarına dokunulmadı.
- Doğrulama: EXP_GCS_004 3/3; EXP_GCS_005 A PASSED (rover->ekran p95 10.1 ms, durdur p95 10.0 ms), B PASSED (p95 9.6 ms, durdur p95 11.2 ms), 673 mesajda kayıp/değişen 0. Testler Mac'te: betik çıktısında.
- Çalıştırılmayanlar: Gazebo Gateway'e karşı gecikme ölçümü (TURAN uykuda); tarayıcı çizim süresi; Tailscale/saha ağı.
- Git teslimi: Branch feature/gs-parity-latency; develop'a PR açıldı; merge commit TBD.
- Handoff ve bağımlılıklar: Oğuzhan: Bulgu 1 ve batarya handoff'larını kapatma; TURAN `ika-mqtt` ayarına `set_tcp_nodelay true` (karar onun); TURAN uyanınca `gcs_latency.py --label gazebo`.
- Açık riskler ve TBD: Eşikler geçici (ekip hedefi yok); saha ağı gecikmesi ölçülmedi.
- Sonraki adım: W10 yazılım dondurma öncesi hata düzeltme ve teslim belgeleri.

## 2026-12-01 — GS-LIVE-CAMERA-001 — W08 canlı ön kamera

- Kayıt durumu: DONE
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu ve testleri Zeynep Çakır yazdı (Zeynep'in develop `e8e7ab6` zip'i üzerinde). Video yolunu Zeynep seçti (MediaMTX ile WebRTC). Zeynep Mac'e mediamtx ve ffmpeg kurdu, betikle uyguladı, testleri koşturdu, canlı denedi ve PR'ı açtı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: W08 (G05, 13 Ara 2026): Ground Station'da canlı ön kamera görüntüsü. Ground Station + Fake Rover sahte kamerası; rover/Gateway tarafı kapsam dışı.
- Başlangıç durumu: develop `e8e7ab6`. Repo kuralı "video WebRTC/RTSP, MQTT değil"; `VIDEO_TRANSPORT=TBD`; ekranda video yoktu.
- Ayrıntılı yapılanlar: (1) Yol: kamera RTSP ile MediaMTX'e, MediaMTX tarayıcıya WebRTC (WHEP) ile verir; tarayıcı RTSP oynatamadığı için. Ayar dosyası `ground_station/video/mediamtx.yml` (yalnız uzun süredir değişmeyen anahtarlar) ve README. (2) Backend `video.py` + `GET /api/video`: videoyu taşımaz, yalnız adresi söyler. `.env` `VIDEO_TRANSPORT=webrtc` + `GS_VIDEO_URL` (varsayılan `http://127.0.0.1:8889/front/whep`); `TBD`, `rtsp`, geçersiz adres ve bilinmeyen değer için açık sebep. (3) Fake Rover `rover-mock-camera` (`fake_camera.py`): ffmpeg test görüntüsü, sim kamerasıyla aynı 1280×720 15 fps, tarayıcı uyumlu H.264 (baseline, düşük gecikme, saniyede bir anahtar kare), `rtsp://127.0.0.1:8554/front`; ffmpeg durursa 2 sn'de bir yeniden başlar. (4) Ekran: `video.ts` WHEP oynatıcı (yalnız alma teklifi, 201 + cevap; hata, 404 ya da kopmada eski kareyi göstermez, MediaMTX oturumunu kapatır, 2 sn'de bir yeniden dener), `useVideo.ts` (adres, tek bağlantı, fps ve çözünürlük), tespit paneli "Ön kamera ve tespitler": video kutuların arkasında, durum satırı (canlı / bağlanıyor / yayın yok / neden kapalı), "Büyüt". Kutular son tespit mesajından geldiği için videoyla kare kare eşleşmeyebileceği panelde yazıyor.
- Değiştirilen/oluşturulan dosyalar: ground_station/README.md; backend/README.md, src/gs_backend/config.py, main.py, video.py (yeni), tests/test_video.py (yeni); frontend/README.md (v0.7), src/App.tsx, DetectionPanel.tsx, api.ts, styles.css, useVideo.ts (yeni), video.ts (yeni), video.test.ts (yeni); ground_station/video/mediamtx.yml (yeni), README.md (yeni); ros2_ws/src/rover_mock/standalone/README.md, pyproject.toml, src/rover_mock_gateway/fake_camera.py (yeni), tests/test_fake_camera.py (yeni); workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya.
- Kararlar ve contract etkisi: MQTT contract ve şemalar değişmedi; video MQTT'ye girmedi, backend video taşımıyor. Ortak `.env.example` `VIDEO_TRANSPORT=TBD` olarak bırakıldı: ekip genelinde webrtc kararı ve ADR Oğuzhan'ın onayına bağlı. Zeynep kendi `.env`inde webrtc açtı (commit edilmez).
- Doğrulama: Bulutta backend 79 passed 2 skipped, Fake Rover 26 passed 1 skipped, frontend 81 passed, build OK, repo denetimleri OK; tarayıcı tarafı (Chromium) MediaMTX yerine aynı WHEP el sıkışmasını yapan test sunucusuyla: canlı görüntü, sunucu kapanınca "Kamera yayını yok", açılınca kendiliğinden geri geldi. Mac (mediamtx v1.21.4, ffmpeg 9.1): backend 81 passed, Fake Rover 27 passed, frontend 81 passed, build OK. Canlı deneme (sahte kamera, MediaMTX): görüntü panelde oynadı, Büyüt çalıştı, MediaMTX durdurulunca "Kamera yayını yok", yeniden başlatılınca görüntü kendiliğinden geri geldi.
- Çalıştırılmayanlar: Gazebo kamerasıyla deneme (TURAN uykuda; rover tarafında RTSP yayıncısı da henüz yok). Gecikme ölçümü W09'da.
- Git teslimi: Branch feature/gs-live-camera; develop'a PR açıldı; merge commit TBD.
- Handoff ve bağımlılıklar: Oğuzhan (Rover Core/Gateway): `/sensors/camera/front/image_raw` görüntüsünü H.264 olarak `rtsp://<rover>:8554/front` adresine yayınlayan yayıncı ve `VIDEO_TRANSPORT=webrtc` ADR'ı. Tailscale üzerinden 8889/tcp ve 8189/udp gerekir.
- Açık riskler ve TBD: Fiziksel kamera ve saha ağında bant genişliği ölçülmedi; kimlik doğrulama yok (MediaMTX yalnız özel ağda/Tailscale'de açılmalı).
- Sonraki adım: W09 yer istasyonu eşitliği ve gecikme ölçümü; TURAN uyanınca Gazebo kamerası.

## 2026-12-01 — GS-HAZARD-OVERLAY-001 — W07 ikinci yarı: dedektör tehlike overlay'i

- Kayıt durumu: DONE
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu ve testleri Zeynep Çakır yazdı (Zeynep'in develop `f4dfe9f` zip'i üzerinde). Zeynep Mac'te betikle uyguladı, testleri koşturdu, Fake Rover ile canlı denedi ve PR'ı açtı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: W07 ikinci yarısı (G05, 13 Ara 2026): dedektör tehlike overlay'i. Yalnız ground_station.
- Başlangıç durumu: develop `f4dfe9f`.
- Ayrıntılı yapılanlar: (1) Şüpheli nokta hafızası (`frontend/src/hazards.ts`): taramada bildirilen her nokta tutulur; rover yeni listesinde göndermediği noktayı ekran silmez, gri ve kesikli "rover listeden çıkardı" diye gösterir (GROUND_SURVEY_UI.md: hazard event sessizce silinmez); değer değişiklikleri revizyon olarak sayılır; yeni görev yeni liste. (2) Kamera yönleri (`detections.ts` `cameraOverlay`): kameranın görüş üçgeni ve her tespit için sınıf renginde yön çizgisi. `perception/detections` mesajında mesafe olmadığı için yalnız yön çizilir, ekranda "mesafe ?" yazar. Kamera sayıları sim ayarından (90° HFOV, base_link'in 0.64 m önü, ileri bakıyor). (3) Katman düğmeleri (`LayerToggles.tsx`): Tarama / Şüpheli noktalar / Kamera yönleri; 2B ve 3B birlikte, gizler, silmez. (4) Tarama panelinde nokta listesi (güven, okuma, ±m, son görülme, güncelleme sayısı); satıra tıklayınca nokta 2B'de beyaz halka, 3B'de halka + direk ile vurgulanır; "nokta gelmedi" uyarısı artık yalnız ekranda hiç nokta yokken çıkıyor. (5) Backend denetim izi (`events.py`): yeni nokta, güven en az 0.10 değişimi, listeden çıkma (kayıt silinmedi), yeniden listede olayları; olay kaydı dosyada kalır.
- Değiştirilen/oluşturulan dosyalar: ground_station/backend/src/gs_backend/events.py, backend/tests/test_events.py; frontend/src/hazards.ts (yeni), hazards.test.ts (yeni), LayerToggles.tsx (yeni), App.tsx, MapView.tsx, SurveyPanel.tsx, CloudView.tsx, scene3d.ts, scene3d.test.ts, detections.ts, detections.test.ts, roverState.ts, roverState.test.ts, styles.css, frontend/README.md (v0.6); workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya.
- Kararlar ve contract etkisi: Contract değişmedi (MQTT 1.1.0, şemalar 1.0.0). Kamera yönü yalnız gösterim; mesafe alanı istenirse şemaya isteğe bağlı alan olarak ADR ile eklenir (Oğuzhan). Kelimeler DECISIONS.md'ye uygun: "şüpheli / aday", asla "mayın" ya da "güvenli".
- Doğrulama: Bulutta backend 70 passed 2 skipped, frontend 73 passed, build OK, Fake Rover canlı uçtan uca. Mac'te backend 72 passed, frontend 73 passed, build OK; Fake Rover `repeated_anomaly` + `rover-mock-detections --loop` ile canlı: kamera üçgeni ve yön çizgileri, şüpheli nokta listesi ve vurgu, katman düğmeleri, 3B, güven değişimi olayları, listeden çıkarma denemesi.
- Çalıştırılmayanlar: Gazebo ile canlı deneme (TURAN 2026-12-01 uykuda, uzaktan uyandırılamadı).
- Git teslimi: Branch feature/gs-hazard-overlay; develop'a PR açıldı; merge commit TBD.
- Handoff ve bağımlılıklar: İlker/Baran'a bilgi: haritada yalnız yön var; mesafe (ya da derinlik) gelirse nokta çizilebilir. rover_mock'ta GROUND_SURVEY_UI.md'deki "noisy/duplicate reading" senaryosu yok; listeden çıkma canlı olarak elle gönderilen mesajla denendi.
- Açık riskler ve TBD: Fiziksel kameranın açısı ve yeri sim ile farklıysa `detections.ts` içindeki iki sabit güncellenir.
- Sonraki adım: W08 canlı kamera.

## 2026-11-30 — GS-SURVEY-FIXES-001 — G03 Gazebo'da görülen iki GS ekran hatası düzeltildi

- Kayıt durumu: DONE
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu ve testleri Zeynep Çakır yazdı (Zeynep'in develop `5832bf3` zip'i üzerinde). Zeynep Mac'te betikle uyguladı, testleri koşturdu ve PR'ı açtı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: GS-G03-GAZEBO-001 sırasında görülen iki ekran hatası. Yalnız ground_station.
- Başlangıç durumu: develop `5832bf3`.
- Ayrıntılı yapılanlar: (1) Alan tarama panelinde "şüpheli: 0" yazarken rapor 1 şüpheli küme diyordu. Sebep: panel yalnız `perception/ground_anomalies` noktalarını sayıyordu; rover'ın saydığı küme (`suspected_hazard_count`, kapsama ızgarası) ayrı. Survey'in temel anomali yayıncısı bir kümeyi ancak 4 gözlemden sonra nokta olarak yayınlıyor, bu yüzden nokta listesi boş kalabiliyor (TURAN'da konu kaydı yok, kod okumasına dayalı). Panel artık "şüpheli bölge" (rover sayısı), "kesin nokta" ve "belirsiz nokta"yı ayrı gösteriyor; bölge var ama nokta yoksa uyarı satırı çıkıyor. Olay kaydı metni "şüpheli bölge sayısı" oldu. (2) Sim yeniden başlayınca yarım kalan eski görev "running %3" olarak aktif kalıyordu. Backend artık rover başka bir görevi accepted/running bildirince bitmemiş eski görevlere `superseded_by` notu ekliyor (rover durumu değiştirilmiyor); ekran o görevi aktif saymıyor, geçmişte "sonuç gelmedi" gösteriyor.
- Değiştirilen/oluşturulan dosyalar: ground_station/backend/src/gs_backend/state.py, events.py; backend/tests/test_state.py, test_events.py; frontend/src/types.ts, MissionPanel.tsx, SurveyPanel.tsx, styles.css, missions.test.ts (yeni); workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya.
- Kararlar ve contract etkisi: Contract değişmedi (1.1.0). `superseded_by` yalnız GS'nin iç API alanı.
- Doğrulama: Bulutta backend 69 passed 2 skipped, frontend 57 passed, build OK. Mac'te aynı testler betikte koştu.
- Çalıştırılmayanlar: Canlı Gazebo ile yeniden deneme (bir sonraki taramada bakılacak).
- Git teslimi: Branch feature/gs-survey-mission-fixes; develop'a PR açıldı; merge commit TBD.
- Handoff ve bağımlılıklar: Oğuzhan'a bilgi: rover özetinde suspected clusters 1 iken `/perception/ground_anomalies` boş kalabiliyor; istenirse kontrol edilir.
- Açık riskler ve TBD: Yok.
- Sonraki adım: W07 dedektör tehlike overlay.

## 2026-11-30 — GS-G03-GAZEBO-001 — G03 Gazebo kısmı: GS'den çizilen alan Gazebo'da Gateway ile tarandı

- Kayıt durumu: DONE
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Adımları, başlatma komutlarını ve bu kaydın taslağını Zeynep Çakır hazırladı. Zeynep TURAN'da simülasyonu ve Gateway'i başlattı, Mac'teki Ground Station'dan alanı çizip taramayı gönderdi ve izledi.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: GS-G03-REHEARSAL-001'de açık kalan Gazebo + rover_gateway kısmı. Kod değişikliği yok.
- Başlangıç durumu: TURAN develop `2ea4d30`, imaj 29 Kas'ta yeniden kuruldu, colcon 12/12. Mac develop `dffee6a`.
- Ayrıntılı yapılanlar: Kap `sim.launch.py headless:=true navigation:=true` (ROVER_ID ika-dev-zeynep, MQTT_HOST 100.116.115.40), aynı kapta `telemetry.launch.py home_xy:=0,0`. Mac GS `MQTT_HOST=100.116.115.40`; 2B haritada ~(1,0)-(4.5,2.8) civarı 10 m² alan çizilip Alan tarama gönderildi.
- Değiştirilen/oluşturulan dosyalar: workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya.
- Kararlar ve contract etkisi: Contract değişmedi (1.1.0). GS'de kod değişikliği gerekmedi.
- Doğrulama: 2026-11-30 TR. İlk deneme (01:23, `detections:=true` ile) takıldı: `controller_server` follow_path tekrar tekrar abort, "missed its desired rate" 32 kez, LIDAR_STALE; Nav2 geri gitme kurtarmasını `rover_vehicle` map gate engelledi ("reverse zeroed (unobserved ground behind)", backup failed) — güvenlik kuralı doğru çalıştı. İkinci deneme modelsiz: görev b3bf2917 01:27:53 kabul → sürüyor, 01:34 civarı completed %100; 8 m² tarandı / 10 m² istendi, ulaşılamayan 0, ALL_REACHABLE_CELLS_VISITED, goals succeeded 7, suspected clusters 1, body on unscanned ground 1.60 m². Ekran görüntüleri alındı.
- Çalıştırılmayanlar: Tarama + model aynı anda (TURAN'da Docker GPU yok, işlemci yetişmiyor). Canlı 3B bulut (aktarım tanımlı değil; 3B görünüm örnek dosyayı gösterdi).
- Git teslimi: Branch feature/g03-gazebo-kaydi; develop'a PR açıldı; merge commit TBD.
- Handoff ve bağımlılıklar: Oğuzhan'a bilgi: TURAN CPU'da survey + detections birlikte kararsız; GPU için NVIDIA Container Toolkit kararı.
- Açık riskler ve TBD: GS takip işleri: (1) rapor suspected clusters 1 iken panel sayacı "şüpheli: 0"; (2) sim yeniden başlayınca yarım kalan eski görev kartı "running %3" olarak asılı kalıyor.
- Sonraki adım: GS takip işleri; W07 dedektör tehlike overlay.

## 2026-11-30 — GS-LIVE-DETECTIONS-001 — Gerçek model tespitleri Ground Station ekranında doğrulandı (TURAN Gazebo)

- Kayıt durumu: DONE
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Adımları, başlatma komutlarını ve bu kaydın taslağını Zeynep Çakır hazırladı. Zeynep TURAN'ı ssh ile hazırladı, simülasyonu/modeli/Gateway'i başlattı, Mac'te backend ve arayüzü açtı, sonucu ekranda doğruladı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: İlker'in develop'a aldığı canlı tespit zincirini (Gazebo + RF-DETR → Gateway → broker → GS backend → UI) kendi ekranında doğrulamak ve sunum için ekran görüntüsü almak. Kod değişikliği yok.
- Başlangıç durumu: Mac develop `0cc7b78`; `ground_station/` altında #45'ten sonra değişiklik yok. TURAN 16 Kas'tan beri kapalıydı; 29 Kas'ta Oğuzhan açtı ve uyku ayarını kapattı.
- Ayrıntılı yapılanlar: TURAN develop `2ea4d30`'a çekildi; `ika-dev-sim` imajı yeniden kuruldu; `ai/tools/fetch_models.sh` ile `rfdetr-nano` (finetuned, sha256 ok) `~/ika_data` altına indi; kapta `colcon build` 12/12 paket. Sim kabı `IKA_DATA_ROOT=/ika_data` + `-v ~/ika_data:/ika_data`, `ROVER_ID=ika-dev-zeynep`, `MQTT_HOST=100.116.115.40` ile `sim.launch.py headless:=true detections:=true`; aynı kapta `telemetry.launch.py detections:=true`. Test nesneleri `ai/tools/spawn_test_objects.sh` ile kondu. Mac'te `MQTT_HOST=100.116.115.40 uv run --locked gs-backend` + `npm run dev`.
- Değiştirilen/oluşturulan dosyalar: workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya.
- Kararlar ve contract etkisi: Contract değişmedi (Gateway contract 1.1.0). GS'de kod değişikliği gerekmedi; sağlayıcı yalnız `MQTT_HOST` ile değişti.
- Doğrulama: 2026-11-30 00:52-01:04 TR. Model `rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2` (dataset_v0.2+dataset_v0.1), CPU'da kare başına ortalama 65.5 ms, 100/100 kare işlendi. Gateway: `MQTT connected; telemetry and commands for rover 'ika-dev-zeynep'`. GS "Kamera tespitleri": İnsan %94 doğrulandı, İşaret nesnesi %92 doğrulandı, doğrulanan 2, reddedilen 0; kırmızı test kutusu tespit edilmedi (model sınıfı değil). Ekran görüntüsü alındı.
- Çalıştırılmayanlar: Docker'da GPU (NVIDIA Container Toolkit yok, `--gpus all` hata verdi); `navigation:=true` ve tarama bu çalıştırmada açılmadı. Üst durum çubuğunda sağlık "warning" göründü, nedeni incelenmedi.
- Git teslimi: Branch feature/gs-live-detections-check; develop'a PR açıldı; merge commit TBD.
- Handoff ve bağımlılıklar: İlker'e sonuç ve ekran görüntüsü iletilecek. TURAN'da GPU için NVIDIA Container Toolkit kararı Oğuzhan'da.
- Açık riskler ve TBD: Sağlık "warning" nedeninin navigation kapalıyken beklenen durum olup olmadığı.
- Sonraki adım: G03 Gazebo provası (tarama + Gateway) TURAN'da; W07 tehlike overlay.

## 2026-11-26 — GS-HARDWARE-GNSS-001 — W06: donanım teslim durumu paneli ve düşük GNSS fix koruması

- Kayıt durumu: PARTIAL (kod, testler ve Mac canlı denemesi tamam; develop'a merge bekliyor; Gazebo regresyonu TURAN çevrimdışı olduğu için yapılamadı)
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu, testleri ve bu kaydın taslağını Zeynep Çakır yazdı ve önce bulutta çalıştırdı. Zeynep değişikliği kurulum sayfasındaki betikle Mac'ine ekledi, testleri ve Fake Rover ile canlı denemeyi kendisi yaptı. Kod Zeynep'in sıfırdan yazdığı kod olarak gösterilmez.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: deadlines.pdf W06 Ground: "Donanım teslim durumunu 'gelecek/gelmedi/ölçüldü' olarak ayrı göster. GNSS fix kalitesi düşükken mutlak konum iddiasını engelle; Fake/Gazebo regresyonu koş." Donanım dosyalarını (bom.yaml vb.) değiştirmek ve contract'a fix alanı eklemek kapsam dışı.
- Başlangıç durumu: develop `1b47ed9`. Ekran WGS84 konumu "(doğrulanmadı)" notuyla sayı olarak gösteriyordu; donanım durumu ekranda yoktu. `telemetry_pose` 1.0.0'da fix kalitesi alanı yok.
- Ayrıntılı yapılanlar: Backend `hardware.py` (config/hardware/bom.yaml salt okunur; Ölçüldü = verified, Geldi ölçülmedi = received / reported_present_unverified, Gelecek = ordered / selected, Gelmedi = requirement_only / candidate / not_present / not_confirmed, bilinmeyen değer Bilinmiyor, tahmin yok) ve `GET /api/hardware`. Backend `gnss.py`: mutlak konum yalnız `rtk_fixed` ile; fix alanı olmadığı için fix `unknown` ve koruma hep açık; `GET /api/gnss`; WGS84 navigate artık `409 GNSS_FIX_LOW`; olay kaydına `gnss_fix_low` uyarısı (veri akışı başına bir kez). Frontend: `HardwarePanel` (gruplar, sayılar, model/TBD, "Ekranda" kaynağı, simülasyon notu), `gnss.ts` koruması (RTK fixed değilse WGS84 sayıları gösterilmez, "WGS84 gizlendi" + turuncu uyarı). Fake Rover `--wgs84 LAT,LON` seçeneği (varsayılan kapalı; korumayı denemek için fix iddiası olmayan sahte WGS84 konum).
- Değiştirilen/oluşturulan dosyalar: ground_station/backend/src/gs_backend/{hardware.py, gnss.py} (yeni), main.py, events.py, tests/test_hardware.py (yeni), tests/test_api.py, README.md; ground_station/frontend/src/{hardware.ts, hardware.test.ts, HardwarePanel.tsx} (yeni), gnss.ts, gnss.test.ts, StatusPanel.tsx, MissionPanel.tsx, App.tsx, api.ts, styles.css, README.md; ros2_ws/src/rover_mock/standalone/src/rover_mock_gateway/fake_rover.py, tests/test_fake_rover_behavior.py, README.md; workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya.
- Kararlar ve contract etkisi: Contract değişmedi. Kural: alan yoksa iddia yok; RTK fixed dışındaki her durum (bilinmiyor, fix yok, GNSS, RTK float) mutlak konumu kapatır. Fix alanı eklenince yalnız backend `fix_quality()` ve frontend `fixQuality()` değişir. RTK fixed olsa bile WGS84 hedefi georeferans politikası kabul edilene kadar `WGS84_DISABLED` kalır. Donanım durumu ekranda verinin kaynağı değildir; `runtime_mode` "real" olmadıkça ekran simülasyon notu gösterir.
- Doğrulama: Bulutta 2026-11-26: backend 68 passed (gerçek mosquitto yeniden bağlanma testi dahil), frontend 54 passed + build temiz, Fake Rover 22 passed; canlı: Fake Rover `--wgs84 41.0,29.0` ile ekranda "RTK: bilinmiyor", "WGS84 gizlendi" ve uyarı, olay kaydında tek `gnss_fix_low`, WGS84 navigate 409 GNSS_FIX_LOW, local_map navigate ve alan taraması (completed) bozulmadı; donanım paneli bom.yaml'dan Geldi 7, Gelmedi 16, Ölçüldü 0. Mac doğrulaması: 2026-11-26 17:18-17:24 TR, Zeynep'in MacBook'u: backend 68 passed, arayüz 54 passed + build, Fake Rover 23 passed; Fake Rover `--wgs84 41.0,29.0` ile canlı: "RTK: bilinmiyor", "WGS84 gizlendi" + uyarı, olay kaydında tek gnss_fix_low satırı, donanım paneli Ölçüldü 0 / Geldi 7 / Gelecek 0 / Gelmedi 16; regresyon: navigate (5.7, 5.7) completed, 109 m² alan taraması completed %100 (ALL_REACHABLE_CELLS_VISITED).
- Çalıştırılmayanlar: Gazebo regresyonu (TURAN çevrimdışı); gerçek GNSS/RTK alıcısı (donanım yok, bom.yaml'da not_present).
- Git teslimi: Branch feature/ground-station-hardware-gnss; develop'a PR açıldı; merge commit TBD.
- Handoff ve bağımlılıklar: Oğuzhan'a açık soru: `telemetry_pose`'a fix kalitesi alanı (ör. fix_type: none/gnss/rtk_float/rtk_fixed). Donanım durumu değişince yalnız bom.yaml güncellenir, panel kendiliğinden gösterir.
- Açık riskler ve TBD: bom.yaml'daki durumlar 2026-10-25 tarihli; panel dosyada ne yazıyorsa onu gösterir.
- Sonraki adım: TURAN açılınca Gazebo regresyonu (G03 Gazebo kısmıyla birlikte); W07 (AI renkli bulut + dedektör overlay).

## 2026-11-26 — GS-G03-REHEARSAL-001 — G03 uçtan uca prova: Ground Station tarafı (Fake Rover), Gazebo kısmı bekliyor

- Kayıt durumu: PARTIAL (Ground Station + Fake Rover uçtan uca provası tamam; Gazebo + rover_gateway kısmı TURAN çevrimdışı olduğu için yapılamadı)
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Prova planını, kontrol listesini, Mac ve TURAN betiklerini ve bu kaydın taslağını Zeynep Çakır hazırladı. Provayı Zeynep kendi Mac'inde yürüttü (sekmeleri açtı, alanı çizdi, broker kesintisini yaptı, ekran görüntülerini ve kaydı aldı).
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: G03 (29 Kas) ilk uçtan uca simülasyon kapısı için GS'den alan seçip tarama başlatmak; rover'ın taraması, şüpheli nokta, görev durumu, olay kaydı ve 3B görünümün ekranda kanıtı. Oğuzhan'ın Gateway/sim koduna dokunmak kapsam dışı.
- Başlangıç durumu: develop `1ae9db0` (#33, #34, #26, #39 dahil). develop'taki `rover_gateway` survey_area'yı Nav2/SurveyArea'ya çeviriyor (EXP_GATEWAY_001 3/3 PASSED); GS'de kod değişikliği gerekmiyor, sağlayıcı yalnız `MQTT_HOST` ile değişiyor. TURAN (100.116.115.40) Tailscale'de 10 gündür çevrimdışı.
- Ayrıntılı yapılanlar: Gateway başlatma yolu incelendi (`ros2 launch rover_gateway telemetry.launch.py home_xy:=0,0`, `sim.launch.py navigation:=true headless:=true`, ROVER_ID ika-dev-zeynep, broker TURAN Docker mosquitto). TURAN için betikler hazırlandı (güncelleme + imaj kurulumu, sim, hız ölçümü, Gateway, kanıt, kapatma). TURAN'a ulaşılamadığı için prova Mac'te Fake Rover ile yapıldı: `repeated_anomaly`, `--time-scale 4`.
- Değiştirilen/oluşturulan dosyalar: workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya. Kod değişikliği yok.
- Kararlar ve contract etkisi: Contract değişmedi. 7 Kasım'daki salt okunur konum köprüsü artık kullanılmayacak; yerine Gateway (aynı ROVER_ID ile ikisi birlikte çalışmaz).
- Doğrulama: 2026-11-26 16:25-16:43 TR, Zeynep'in MacBook'u, mosquitto 127.0.0.1:1883, ROVER_ID ika-dev-zeynep: 60 m² poligon çizildi → görev accepted → running → completed (16:33:43), 1 şüpheli nokta ("güvenli demek değil, aday"), 3B görünümde tarama alanı + rota + rover; broker 16:35:25'te durduruldu, 4 dk 45 sn sonra 16:40:10'da açıldı, backend aynı anda yeniden abone oldu ve rover verisi aynı saniyede döndü (önceki gün 22 sn). Olay dosyası: broker_lost 2, broker_back 2, rover_silent 9, rover_back 9, command_blocked 1, survey_hazard 1, message_rejected 1 (eski retained status atlandı). Ekran görüntüleri ve ekran kaydı alındı.
- Çalıştırılmayanlar: Gazebo + rover_gateway ile tarama (TURAN çevrimdışı); TURAN sim hızı (RTF) ölçümü.
- Git teslimi: Branch feature/g03-prova-kaydi; develop'a PR açıldı; merge commit TBD.
- Handoff ve bağımlılıklar: TURAN'ın açılması (fiziksel erişim). Açılınca G03 betikleri T1-T9 (develop çekme, sim imajını yeniden kurma, headless sim, Gateway) hazır.
- Açık riskler ve TBD: TURAN'da Docker GPU kullanamıyor; sim yavaş kalırsa tarama alanı küçültülmeli ya da sim Oğuzhan'ın bilgisayarında koşmalı.
- Sonraki adım: TURAN açılınca Gazebo provası; W06 (donanım durumu, düşük GNSS fix uyarısı).

## 2026-11-26 — GS-FAKE-RECONNECT-001 — Fake Rover broker dönünce en geç 10 sn'de yeniden bağlanır

- Kayıt durumu: PARTIAL (kod ve testler tamam; develop'a merge bekliyor)
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu, testi ve bu kaydın taslağını Zeynep Çakır yazdı ve önce bulutta çalıştırdı. Zeynep değişikliği kurulum sayfasındaki betikle Mac'ine ekledi ve testleri kendisi çalıştırdı. Kod Zeynep'in sıfırdan yazdığı kod olarak gösterilmez.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: GS-EVENTS-RECONNECT-001 canlı denemesinde broker geri geldikten sonra Fake Rover verisi ancak 22 sn sonra döndü (paho varsayılan bekleme üst sınırı 120 sn). Bekleme Gateway ve backend ile aynı sınıra (en çok 10 sn) indirilecek. Contract ve davranış değişikliği kapsam dışı.
- Başlangıç durumu: develop `c5e6118`; `fake_rover.py` paho istemcisini varsayılan yeniden bağlanma ayarıyla kuruyordu.
- Ayrıntılı yapılanlar: `make_client()` (kimlik bilgisi + `reconnect_delay_set(min_delay=1, max_delay=10)`), `RECONNECT_MIN_DELAY_S` / `RECONNECT_MAX_DELAY_S` sabitleri; `tests/test_reconnect.py`: ayar testi, kimlik testi ve kendi mosquitto'sunu boş portta açıp 35 sn kapatan gerçek broker testi (dönüş ≤ 12 sn; mosquitto yoksa skip).
- Değiştirilen/oluşturulan dosyalar: ros2_ws/src/rover_mock/standalone/src/rover_mock_gateway/fake_rover.py, tests/test_reconnect.py (yeni); workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya.
- Kararlar ve contract etkisi: Contract değişmedi. 10 sn üst sınırı rover_gateway (R12) ve gs-backend ile aynı seçildi.
- Doğrulama: 2026-11-26, Zeynep'in MacBook'u (macOS, Homebrew mosquitto): `uv run --locked --python 3.10 pytest -q` → 21 passed. Zeynep Çakır bulutta aynı 21 testi çalıştırdı; üst sınır geçici olarak 120 yapıldığında broker testi başarısız oldu (test farkı gerçekten ölçüyor).
- Çalıştırılmayanlar: Ground Station ekranıyla canlı broker kesintisi denemesi bu görevde tekrarlanmadı.
- Git teslimi: Branch feature/fake-rover-reconnect; develop'a PR açıldı; merge commit TBD.
- Handoff ve bağımlılıklar: Yok.
- Açık riskler ve TBD: Yok.
- Sonraki adım: G03 uçtan uca simülasyon provası (TURAN 2026-11-26 itibarıyla 10 gündür çevrimdışı; açılınca ya da Oğuzhan'ın bilgisayarında).

## 2026-11-25 — GS-EVENTS-RECONNECT-001 — Olay kaydı, yeniden bağlanma testi ve 2B/3B senkron (W05)

- Kayıt durumu: PARTIAL (kod, testler ve Mac denemesi tamam; develop'a merge bekliyor)
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu, testleri ve bu kaydın taslağını Zeynep Çakır yazdı ve önce bulutta uçtan uca çalıştırdı. Zeynep dosyaları kurulum sayfasındaki betiklerle ekledi, testleri ve canlı denemeyi kendisi çalıştırdı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: W05 Ground: olay kaydı paneli, backend/ekran yeniden bağlanma testi ve kanıtı, tarama alanı ve rotanın 3B görünümde de çizilmesi. G03 (ilk uçtan uca simülasyon) öncesi.
- Başlangıç durumu: `feature/gs-perception-view` (PR #33, merge bekliyor); paho kendiliğinden yeniden bağlanıyordu ama bunu gösteren kayıt ya da test yoktu; 3B görünümde yalnız bulut ve rover vardı.
- Ayrıntılı yapılanlar: Backend `events.py` (yalnız değişiklikler; kesinti süresi; rover 10 sn sessiz; reddedilen mesaj sınırlaması; JSONL dosyası ve geri okuma), `/api/events`, /ws olayları; `test_reconnect.py` gerçek mosquitto kapat/aç. Frontend olay paneli (filtre, CSV), ekran tarafı bağlantı olayları, "Broker ?" gri, Türkçe hata metni, `scene3d.ts` ile 2B katmanların 3B çizimi.
- Değiştirilen/oluşturulan dosyalar: ground_station/backend/{README.md, src/gs_backend/{config,main,transport,events}.py, tests/{test_events,test_reconnect}.py}; ground_station/frontend/{README.md, src/{types,events,events.test,roverState,roverState.test,useRover,scene3d,scene3d.test}.ts, src/{EventPanel,TopBar,MissionPanel,CloudView,App}.tsx, src/styles.css}; workspaces/ground_station kayıtları.
- Kararlar ve contract etkisi: Contract değişmedi. Komutlar broker yokken bekletilmez (gecikmiş hareket komutu tehlikeli). Olay metinleri "güvenli" demez; şüpheli nokta "aday" olarak yazılır. Eski retained mesaj uyarı değil bilgi.
- Doğrulama: 2026-11-25, Zeynep'in MacBook'u: backend 44 passed, frontend [2m[22m [1m[32m44 passed[39m[22m[90m, build temiz; yeniden bağlanma testi geçti. Zeynep Çakır bulutta aynı akışı ekran görüntüleriyle denedi (broker 15 sn kesinti, backend 6 sn kesinti).
- Çalıştırılmayanlar: Gazebo Gateway ile kesinti; saatlik kesinti; 3B'de alan çizme.
- Git teslimi: Branch feature/gs-events-reconnect; develop'a PR açıldı (PR #33'e dayanır); merge commit TBD.
- Handoff ve bağımlılıklar: Oğuzhan: PR #33 sonra bu PR; G03 provası için Gazebo'da survey_area.
- Açık riskler ve TBD: Olay dosyası büyür (döndürme yok, şimdilik elle silinir); ekran ve backend saatleri aynı makinede olduğu sürece sıralama doğru.
- Sonraki adım: G03 Gazebo provası; W06 donanım teslim durumu ve düşük GNSS fix koruması.

## 2026-11-25 — GS-PERCEPTION-VIEW-001 — AI tespit paneli ve renkli 3B bulut görüntüleyici (W07)

- Kayıt durumu: PARTIAL (kod, testler ve Mac canlı deneme tamam; develop'a merge bekliyor)
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu, testleri, ders planını ve bu kaydın taslağını Zeynep Çakır yazdı ve önce bulutta uçtan uca çalıştırdı. Zeynep dosyaları kurulum sayfasındaki betiklerle ekledi, testleri ve canlı denemeyi kendisi çalıştırdı. Kod Zeynep'in sıfırdan yazdığı kod olarak gösterilmez.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: İlker'in örnek paketiyle (ai/samples/ground_station_v0.1) tespitleri ve renkli 3B bulutu GS'de göstermek; backpack "işaret nesnesi", boş liste "şu an tespit yok", tek kare yanlış alarm filtresi, "simulated" etiketi. Şema değişikliği ve canlı 3B aktarım kapsam dışı.
- Başlangıç durumu: develop `2cfd074`; backend `perception_detections`'a abone ama ekranda tespit ya da 3B görünüm yoktu.
- Ayrıntılı yapılanlar: Fake Rover `rover-mock-detections` replay aracı; backend `cloud.py` + `GET /api/cloud`, `GET /api/cloud/{name}` (izin listesi); frontend `detections.ts`, `DetectionPanel.tsx`, `CloudView.tsx` (Three.js PLYLoader, z yukarı), roverState son 3 tespit mesajı, 2B/3B sekmesi; README'ler.
- Değiştirilen/oluşturulan dosyalar: ros2_ws/src/rover_mock/standalone/{pyproject.toml, README.md, src/rover_mock_gateway/replay_detections.py, tests/test_replay_detections.py}; ground_station/backend/{README.md, src/gs_backend/config.py, main.py, cloud.py, tests/test_cloud.py, tests/test_detections.py}; ground_station/frontend/{README.md, package.json, package-lock.json, vite.config.ts, src/types.ts, api.ts, roverState.ts, roverState.test.ts, App.tsx, styles.css, detections.ts, detections.test.ts, DetectionPanel.tsx, CloudView.tsx}; workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya.
- Kararlar ve contract etkisi: Contract değişmedi. Doğrulama kuralı (son 3 mesajın 2'si) yalnız gösterim kuralıdır, güvenlik kararı değildir. backpack zararsız işaret nesnesi olarak ayrı renkte gösterilir. 3B bulut MQTT'den gelmez; canlı aktarım kararı gelene kadar örnek PLY dosyaları backend üzerinden okunur.
- Doğrulama: 2026-11-25, Zeynep'in MacBook'u: Fake Rover 18 passed, backend 30 passed + 1 skipped, frontend 29 passed, build temiz; canlı replay ile panel ve 3B görünüm. Zeynep Çakır bulutta aynı testler ve uçtan uca deneme (ekran görüntüleri).
- Çalıştırılmayanlar: Gazebo'dan canlı tespit, canlı 3B aktarım, kamera videosu üstüne kutu çizimi.
- Git teslimi: Branch feature/gs-perception-view; develop'a PR açıldı; merge commit TBD.
- Handoff ve bağımlılıklar: İlker'e geri bildirim: PLY biçimi uygun; nesne mesafesi faydalı, `perception_detections` şemasına opsiyonel alan olarak ADR ile (Oğuzhan) eklenmeli. 3B aktarım protokolü Oğuzhan/İlker ortak kararı.
- Açık riskler ve TBD: Canlı 3B aktarım biçimi TBD; `validate_repository.py` yerelde node_modules'u taradığı için `three` kurulu makinede yanlış alarm verebilir.
- Sonraki adım: PR merge; aktarım kararı gelince canlı bulut; mesafe alanı eklenirse panelde "6.6 m önde" gösterimi.

## 2026-11-11 — GS-BAG-CSV-001 — Bag kayıtlarını CSV/Excel'e çevirme ve Kayıtlar paneli

- Kayıt durumu: PARTIAL (kod, testler ve Mac denemesi tamam; develop'a merge bekliyor)
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu, testleri ve bu kaydın taslağını Zeynep Çakır yazdı ve önce bulutta gerçek bag ile çalıştırdı. Zeynep dosyaları kopyalama sayfasındaki betikle ekledi, çeviriyi, testleri ve tarayıcı denemesini kendisi çalıştırdı. Kod Zeynep'in sıfırdan yazdığı kod olarak gösterilmez.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Oğuzhan'ın simülasyon bag'ini CSV/Excel'e çevirmek ve GS arayüzünde bag listesini göstermek. Bag'i oynatmak ve ROS tarafı kapsam dışı.
- Başlangıç durumu: develop `4330338`; GS'de kayıt listesi yok.
- Ayrıntılı yapılanlar: `ground_station/tools/bag_to_csv.py`; backend `bags.py`, `GET /api/bags`, `GET /api/bags/{bag}/files/{dosya}` (path traversal engelli, yalnız .csv/.xlsx); frontend `bags.ts`, `BagsPanel.tsx`, App/CSS ekleri; testler backend +7, frontend +4.
- Değiştirilen/oluşturulan dosyalar: ground_station/tools/bag_to_csv.py; ground_station/backend/src/gs_backend/bags.py, main.py, tests/test_bags.py; ground_station/frontend/src/bags.ts, bags.test.ts, BagsPanel.tsx, App.tsx, styles.css; workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya.
- Kararlar ve contract etkisi: Contract değişmedi. Backend bag içini okumaz, yalnız metadata.yaml ve hazır dosyaları sunar (backend'e rosbags/numpy bağımlılığı eklenmedi). Bag ve CSV'ler repoya konmaz.
- Doğrulama: 2026-11-11, Zeynep'in MacBook'u: 14 topic / 33050 mesaj çevrildi; backend 32 passed; frontend testleri ve build temiz; panel ve Excel indirme tarayıcıda.
- Çalıştırılmayanlar: UI'dan çevirme, bag oynatma.
- Git teslimi: Branch feature/gs-bag-csv; develop'a PR açıldı; merge commit TBD.
- Handoff ve bağımlılıklar: Bag dosyası repoda yok, Oğuzhan elden verdi (yerelde ~/ika_bags). Canlı oynatma TURAN üzerinde ika-dev-ros imajı ve rover_gateway telemetry.launch.py ile denendi, GS tarafında ek değişiklik gerekmedi. PR incelemesi Oğuzhan.
- Açık riskler ve TBD: Bag dosyası repoda olmadığı için başka bilgisayarda elden kopyalanmalı. Çok büyük bag dosyalarında Excel çıktısı yavaş olabilir. Canlı oynatma şimdilik yalnız TURAN üzerinde denendi.
- Sonraki adım: PR merge; TURAN'da bag play ile GS canlı izleme.

## 2026-11-07 — GS-SURVEY-UI-001 — Alan seçip tarama ekranı ve tehlike katmanları (W03)

- Kayıt durumu: PARTIAL (kod, testler ve Mac canlı deneme tamam; develop'a merge bekliyor)
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu, testleri, ders planını ve bu kaydın taslağını Zeynep Çakır yazdı ve önce bulut kopyasında çalıştırdı. Zeynep dosyaları kendi Mac'ine kopyalama sayfasındaki betiklerle ekledi, testleri ve tarayıcıda canlı denemeyi kendisi çalıştırdı. Kod Zeynep'in sıfırdan yazdığı kod olarak gösterilmez.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: W03 — 2B poligon seçiminden survey JSON'u göndermek; tehlike adayları ve belirsiz durum için ayrı katman; W02'den kalan RTK/GNSS kalite göstergesi. MQTT sözleşmesini değiştirmek kapsam dışı.
- Başlangıç durumu: develop `72419ae`; backend v0.1 (survey route yok), frontend v0.2 (yalnız hedef), Fake Rover v0.2 survey destekli.
- Ayrıntılı yapılanlar:
  - Backend: `POST /api/missions/survey` (202), `mission_id` uuid4, local_map/map, `policy_version` varsayılan `survey-policy-v0.1`; envelope şemayla doğrulanır; 3 köşeden az poligon 422.
  - Frontend: poligon çizme/geri al/temizle; kendini kesen, <3 köşe ya da <1 m² poligon gönderilmez (Türkçe sebep gösterilir); tarama alanı, geçilen şerit (2 m), plan rota, şüpheli (elmas + belirsizlik çemberi) ve belirsiz ("?") katmanları ve lejant; SurveyPanel (faz, alan çubuğu, sayılar, route revizyonu, bitiş kodu, eski veri); konum kaynağı satırı (local_map, RTK bilinmiyor, WGS84 doğrulanmadı).
  - Testler: backend +2, frontend `survey.test.ts`, `gnss.test.ts`, görev yolu testi.
- Değiştirilen/oluşturulan dosyalar: ground_station/backend/src/gs_backend/main.py, tests/test_api.py, README.md; ground_station/frontend/README.md, src/types.ts, api.ts, survey.ts (yeni), gnss.ts (yeni), SurveyPanel.tsx (yeni), roverState.ts, MapView.tsx, MissionPanel.tsx, App.tsx, StatusPanel.tsx, styles.css, survey.test.ts (yeni), gnss.test.ts (yeni), roverState.test.ts; workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md, HANDOFF.md; bu dosya.
- Kararlar ve contract etkisi: Contract değişmedi. `telemetry_pose`'da fix kalitesi alanı olmadığı için RTK "bilinmiyor" gösterilir, tahmin edilmez. Şüpheli eşiği UI tarafı gösterim kuralıdır (en az 3 gözlem ve 0.7 güven), güvenlik kararı değildir.
- Doğrulama: 2026-11-04, Zeynep'in MacBook'u (macOS), mosquitto 127.0.0.1:1883, ROVER_ID ika-dev-zeynep, Fake Rover: backend 24 passed + 1 skipped (broker ile 25), frontend 20 passed, `npm run build` temiz; canlı tarama completed (14 m² tarandı, 6 m² ulaşılamaz, 1 şüpheli, route rev 2). Zeynep Çakır bulut kopyasında aynı testler ve uçtan uca tarama.
- Çalıştırılmayanlar: Gerçek Gateway, Gazebo üzerinde tarama, WGS84 poligon, kalan Fake senaryoları.
- Git teslimi: Branch feature/ground-station-survey-ui; develop'a PR açıldı; merge commit TBD.
- Handoff ve bağımlılıklar: Oğuzhan'a sorular: RTK fix alanı, kısmi bitiş completed+partial mı failed mı, Gateway (W06) zamanı.
- Açık riskler ve TBD: Biten taramada "eski veri" etiketi; sayfa yenilenince sınır/şerit kaybı.
- Sonraki adım: PR merge; W04 Fake -> Gazebo geçiş kanıtı (`GS-SIM-BRIDGE-001`, salt okunur köprü 2026-11-07'de TURAN'da çalıştı).

## 2026-11-01 — GS-FAKE-002 — Fake Rover alan taraması v0.2 (survey_area + deterministik senaryolar)

- Kayıt durumu: PARTIAL (kod, testler ve Mac canlı deneme tamam; develop'a merge bekliyor)
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu, testleri, ders planını ve bu kaydın taslağını Zeynep Çakır yazdı ve önce bulut kopyasında çalıştırdı. Zeynep dosyaları kendi Mac'inde ekledi, kodu Zeynep Çakır ile parça parça inceledi (alan/ızgara, şerit rota, yasak bölge, rover bağlantısı; elle `polygon_area` ve rota çıktısı denemeleri), testleri ve canlı broker denemelerini kendisi çalıştırdı. Kod Zeynep'in sıfırdan yazdığı kod olarak gösterilmez.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Yol haritası Hafta 5 ve ekip planı W03 için sahte rover tarafında `survey_area` desteği ve deterministik senaryolar (önce uyarısız, tekrar eden anomali, erişilemeyen alan). Backend/frontend survey dilimi ve kalan senaryolar kapsam dışı.
- Başlangıç durumu: Fake Rover v0.1 (develop'ta, 9 test) yalnız navigate/stop/return_home + 5 dış topic işliyordu; survey topic'leri bilinmeyen topic olarak yok sayılıyordu.
- Ayrıntılı yapılanlar:
  - `survey.py`: shoelace alan, ray-casting içeride testi, kendini kesen poligon reddi, 1-2500 m² sınırı; 0.5 m ızgara (unknown / scanned_no_indication / unreachable); 2 m şeritli lawnmower rota; 1 m dedektör yarı-genişliği; 2.5 m gizli hedef algılama, saniyede en çok bir gözlem, gürültülü konumun ortalaması; ilk gözlemde keep-out ve kutu şeklinde yeniden rota (route_revision 2); m² sayaçları; senaryolar `no_indication`, `repeated_anomaly`, `unreachable_island` (`random.Random(seed)`).
  - `fake_rover.py`: `command/survey_area` aboneliği ve işleyicisi (önce doğrulama, sonra eski görevi iptal), `step_survey`, `mission_survey_status` + `mission_status`, `navigation_survey_route` (10 s'de bir tekrar), `perception_ground_anomalies`; stop/preempt survey'i `cancelled` yapar; `--scenario`, `--seed`, `--time-scale`.
  - `send_command.py`: `survey X,Y X,Y X,Y ...` alt komutu. README: senaryo tablosu ve fake sınırları.
  - 7 test: geometri, kelebek poligon reddi, üç senaryo, stop, aynı tohum = aynı sonuç.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_mock/standalone/{README.md, src/rover_mock_gateway/survey.py, src/rover_mock_gateway/fake_rover.py, src/rover_mock_gateway/send_command.py, tests/test_survey.py}`; `workspaces/ground_station/{ACTIVE_TASK,STATUS,WORKLOG,HANDOFF}.md`; bu dosya.
- Kararlar ve contract etkisi: MQTT registry 1.1.0 / payload 1.0.0 değişmedi; yeni topic/alan yok. Senaryo komutla değil provider ayarıyla seçilir (UI Fake/Gazebo ayrımı yapmaz). Kısmi bitişte `state: completed` + `phase: partial` + `PARTIAL_UNREACHABLE_SUBAREA` (Oğuzhan teyidi TBD). Keep-out alanı `unreachable` m²'ye sayılır. "Güvenli/temiz" ifadesi kullanılmaz; `scanned_no_indication` güvenlik iddiası değildir.
- Doğrulama: 2026-11-01 Zeynep'in MacBook'u (Python 3.10 uv, mosquitto 127.0.0.1:1883, ROVER_ID ika-dev-zeynep): 16 passed; canlı `repeated_anomaly` tek `anomaly-0001`, observation_count 22, confidence 0.95, belirsizlik 0.13 m; canlı `unreachable_island` requested 96 / reachable 82 / unreachable 14 m², completed. Zeynep Çakır bulutta (Ubuntu, CPython 3.10): 16/16 pytest, 6 repo validator, canlı broker'da tüm mesajlar şemaya uydu, kelebek poligon reddedildi.
- Çalıştırılmayanlar: degraded scan, konum kaybı, gürültülü/tekrar okuma, kopma senaryoları; backend/frontend survey; Gazebo/Physical; ekip CI (PR'da çalışacak).
- Git teslimi: Branch `feature/ground-station-fake-survey`, kod commit'i `59a24f2`; origin/develop (PR #8 `2af755f`, PR #9 `05ee06a`) birleştirildi; PR açılacak; develop merge commit TBD.
- Handoff ve bağımlılıklar: Gazebo survey runtime'ı (Oğuzhan) aynı topic ve anlamları üretmeli; `partial` bitiş seçimi teyit edilecek.
- Açık riskler ve TBD: İçbükey poligonlarda şerit uçları alan dışına taşabilir (fake sınırı). Gerçek dedektör genişliği/aralığı TBD; sayılar sahte simülasyon değeridir.
- Sonraki adım: PR review/merge; backend `survey_area` route'u + frontend poligon çizme ve katmanlar; kalan Fake senaryoları.

## 2026-11-01 — GS-FRONTEND-001 — Ground Station ilk ekranı v0.2 (React + TypeScript + Vite)

- Kayıt durumu: PARTIAL (kod, testler ve Mac tarayıcı denemesi tamam; develop'a merge bekliyor)
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu, testleri ve bu kaydın taslağını Zeynep Çakır yazdı ve önce bulut kopyasında Fake Rover + backend ile çalıştırdı. Zeynep dosyaları kendi Mac'inde tek tek oluşturdu, her dosyanın ne/neden açıklamasını inceledi, testleri ve tarayıcıdaki tüm uçtan uca denemeleri kendisi çalıştırdı, görünümü üç seçenek arasından kendisi seçti. Kod Zeynep'in sıfırdan yazdığı kod olarak gösterilmez.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Oğuzhan'ın 2026-10-26 sırası: backend'den sonra `ground_station/frontend/` ayrı dilim. Ekip W01 hedefi: Fake Rover verisi ekran prototipine aksın. Survey ekranı, WGS84/RTK görünümü ve 3B kapsam dışı.
- Başlangıç durumu: `ground_station/frontend/` yalnız sınır README'si içeriyordu. PR #8 henüz birleşmediği için backend `git worktree` ile ayrı klasörde (`~/Projects/IKA-backend`) çalıştırıldı.
- Ayrıntılı yapılanlar:
  - npm projesi: `package.json`, `package-lock.json`, `.gitignore` (node_modules, dist), `tsconfig.json` (strict), `index.html`, `vite.config.ts` (`/api`, `/ws` -> 127.0.0.1:8000).
  - `types.ts`, `api.ts` (tek HTTP çağıran; hata kodunu ekrana taşır, tekrar denemez), `roverState.ts` (saf fonksiyon: snapshot öncesi mesajları yok sayar, local_map izi, WGS84 ayrı, iz 300 nokta, 5 cm'den kısa adım eklenmez), `useRover.ts` (tek WebSocket, 2 sn yeniden bağlanma).
  - `geometry.ts` (metre <-> SVG, y ekseni ters), `MapView.tsx` (ızgara, rover yönü, iz, seçili/gönderilen hedef, rota çizgisi), `MissionPanel.tsx`, `StatusPanel.tsx`, `TopBar.tsx`, `App.tsx`, `styles.css` ("Saha kontrol" koyu tema, renkler `:root` içinde).
  - 10 test: geometry 4, roverState 6. README v0.2 (davranış kuralları ve denenen tarayıcı davranışı).
- Değiştirilen/oluşturulan dosyalar: `ground_station/frontend/{package.json, package-lock.json, .gitignore, index.html, tsconfig.json, vite.config.ts, README.md}`, `ground_station/frontend/src/{main.tsx, App.tsx, TopBar.tsx, MapView.tsx, MissionPanel.tsx, StatusPanel.tsx, api.ts, types.ts, roverState.ts, roverState.test.ts, useRover.ts, geometry.ts, geometry.test.ts, styles.css}`; `workspaces/ground_station/{ACTIVE_TASK,STATUS,WORKLOG,HANDOFF}.md`; bu dosya.
- Kararlar ve contract etkisi: React + TypeScript + Vite ve npm seçildi (yol haritasıyla uyumlu). Harita şimdilik düz SVG (yalnız local_map); WGS84 için Leaflet/MapLibre ve 3B için Three.js sonraki görevlerde. Harita tıklaması komut göndermez (güvenlik). Contract değişikliği yok.
- Doğrulama: 2026-10-29 ve 2026-11-01, Zeynep'in MacBook'u, Safari, mosquitto 127.0.0.1:1883, ROVER_ID=ika-dev-zeynep, Fake Rover + backend: `npm test` 10 passed, `npm run build` temiz; backend kopma/yeniden bağlanma, navigate completed, stop -> cancelled %57, return_home completed, gönderilen hedef görev bitince kalktı, durağan rover izi silmedi. Zeynep Çakır bulutta (Ubuntu, Node 22, Chromium/Playwright) aynı testleri ve uçtan uca akışı denedi.
- Bulunan sorun: Gerçek uvicorn'da `/ws` 404 (WebSocket kütüphanesi eksik; TestClient gizliyordu). `websockets>=13` PR #8'e `a178dc9` ile eklendi.
- Çalıştırılmayanlar: Chrome/Firefox ve telefon ekranı, Gazebo/Physical provider, WGS84/RTK görünümü, survey ekranı, auth/TLS, ekip CI'da npm adımı.
- Git teslimi: Branch `feature/ground-station-frontend-screen`, commitler `f3a1403`, `12ae135`, develop `2af755f` merge'ü; develop'a PR açılacak; origin/develop merge commit TBD.
- Handoff ve bağımlılıklar: Gazebo Gateway hazır olunca ekran değişmeden yalnız backend `.env` broker adresiyle denenecek (Oğuzhan).
- Açık riskler ve TBD: Ekip CI frontend'i derlemiyor (npm adımı yok); WGS84 harita kütüphanesi ve 3B viewer seçimi; kalıcı görev kaydı (DB).
- Sonraki adım: PR review/merge; ardından GS-FAKE-002 (sahte rover tarama senaryoları) kayıt ve PR'ı.

## 2026-10-29 — GS-BACKEND-001 — Ground Station FastAPI backend v0.1 (tek RoverTransport)

- Kayıt durumu: DONE (PR #8 ile develop'a birleşti, `2af755f`)
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu, testleri ve bu kaydın taslağını Zeynep Çakır yazdı ve önce bulut kopyasında çalıştırdı. Zeynep dosyaları kendi Mac'inde tek tek oluşturdu, her dosyanın ne/neden açıklamasını inceledi, testleri ve tüm uçtan uca denemeleri kendisi çalıştırdı. Kod Zeynep'in sıfırdan yazdığı kod olarak gösterilmez.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Oğuzhan'ın 2026-10-26 talimatı: güncel develop'tan `feature/ground-station-backend-*` açıp `ground_station/backend/` içinde FastAPI + tek RoverTransport + schema-valid MQTT akışı; HTTP/WebSocket arayüzü ve testleri kaydedilecek. Frontend ve survey ayrı dilim.
- Başlangıç durumu: `ground_station/backend/` yalnız README içeriyordu. Yerel develop 36 commit gerideydi; büyük/küçük harf çakışan `ROVER_COMMUNICATION_INTERFACE_V1.md`/`rover_communication_interface_v1.md` `sync_develop.sh`'ı engelledi. Yerel develop `git reset --hard origin/develop` ile `83b56a7`'ye eşitlendi, dal oradan açıldı, çakışan dosya `skip-worktree` ile commit dışı bırakıldı.
- Ayrıntılı yapılanlar:
  - `pyproject.toml` (fastapi, uvicorn, paho-mqtt 2, jsonschema, rfc3339-validator, PyYAML; dev: pytest, httpx; `gs-backend` script) ve `uv.lock`.
  - `config.py`: repo `.env` -> Settings; provider seçimi yok, yalnız broker adresi.
  - `contract.py`: registry + şemalar, `stale_after_seconds`, inbound topic listesi, komut envelope + doğrulama.
  - `state.py`: gelen mesaj kuralları (invalid_json, schema_invalid, rover_id_mismatch, duplicate, stale_retained), local_map/wgs84 pose ayrımı, bellek içi görev geçmişi, snapshot'ta `stale` işareti.
  - `transport.py`: tek paho-mqtt client, reconnect sonrası yeniden abonelik, komutlar retain=false, broker kopuksa komut kuyruğa alınmaz.
  - `main.py`: `/api/health`, `/api/rover`, `/api/missions`, `POST /api/missions/navigate` (WGS84 -> 409), `POST /api/missions/{mission_id}/stop`, `POST /api/missions/return_home`, `/ws` (snapshot + canlı olaylar).
  - 23 test: contract 5, state 10, API 7, broker-backed 1. HTTP/WS arayüzü `ground_station/backend/README.md` içinde.
- Değiştirilen/oluşturulan dosyalar: `ground_station/backend/pyproject.toml`, `uv.lock`, `README.md`, `src/gs_backend/{__init__,config,contract,state,transport,main}.py`, `tests/{conftest,test_contract,test_state,test_api,test_broker}.py`; `workspaces/ground_station/{ACTIVE_TASK,STATUS,WORKLOG,HANDOFF}.md`; bu dosya.
- Kararlar ve contract etkisi: MQTT registry 1.1.0 / payload 1.0.0 değişmedi. HTTP route adları bu görevin önerisi. Görev geçmişi DB seçilene kadar bellekte. HTTP sunucusu yalnız 127.0.0.1'e bağlanır (auth yok).
- Doğrulama: 2026-10-28/29, Zeynep'in MacBook'u, Python 3.10.22 (uv), mosquitto 127.0.0.1:1883 (Homebrew arka plan servisi), ROVER_ID=ika-dev-zeynep: 23 passed. Fake Rover + backend + `/docs`: navigate (3,2) completed %100 (11:02:40Z -> 11:02:47Z); WGS84 -> 409 `WGS84_DISABLED`; navigate (100,0) + stop -> cancelled %10.7 (11:48:09Z -> 11:48:26Z); bitmiş görevlere gelen stop güvenle yok sayıldı; açılışta bayat retained mission_status reddedildi. Zeynep Çakır bulutta (Ubuntu, CPython 3.10.20) aynı 23 testi ve broker kopma/yeniden bağlanmayı (503, sonra otomatik bağlantı) denedi.
- Çalıştırılmayanlar: Gazebo/Physical provider, frontend, survey_area ve survey katmanları, WebSocket'in tarayıcıdan elle denenmesi, Mac'te broker kopma testi, auth/TLS, kalıcı DB, ekip CI.
- Git teslimi: Branch `feature/ground-station-backend-transport`; PR #8 (son ek `a178dc9`, `websockets`); origin/develop merge commit `2af755f` (2026-11-01).
- Handoff ve bağımlılıklar: Gazebo Gateway hazır olunca yalnız `.env` broker adresi değişerek denenecek (Oğuzhan).
- Açık riskler ve TBD: DB, auth/TLS, 3D/video transport, survey route'u, frontend. macOS büyük/küçük harf çakışması her develop senkronunda engel çıkarabilir; kalıcı çözüm küçük harfli kopyanın repodan kaldırılması.
- Sonraki adım: PR review/merge; sonra frontend dilimi (`feature/ground-station-frontend-*`).


## 2026-10-26 — GS-PR2-INTEGRATION-017 — PR #2 review ve Ground kod yerleşimi bildirimi

- Kayıt durumu: COMPLETED review/integration; Zeynep'in sonraki uygulama işleri ayrı
- İnsan sahibi: Oğuzhan Elmas (review/entegrasyon isteği); bu kayıt Zeynep Çakır'ın Ground ürün alanına teslim bilgisidir, Zeynep'in yeni uygulama yaptığı iddiası değildir.
- İşi yapan: Oğuzhan Elmas Oğuzhan adına; alttaki `GS-FAKE-001` kaynak uygulaması Zeynep ve Oğuzhan Elmas tarafından yapıldı, commitleri korunur.
- Kişinin bu görevdeki rolü: Zeynep Ground Station'ın tek teknik sahibi ve sonraki backend/Frontend/survey task'larının alıcısıdır; bu 26 Ekim entegrasyonunu şahsen yaptığı iddia edilmez.
- İstek ve kapsam: Zeynep'in 18 Ekim PR sorularına repo kararıyla cevap vermek; açık PR #2'yi güncel develop'a uyarlayıp test etmek ve kişi/teknik hafızasına doğru sınırları geçirmek.
- Başlangıç durumu: PR #2 OPEN/CONFLICTING idi; v0.1 kodu yalnız feature branch'te, backend/frontend ürün klasörü kararsız ve `uv.lock` ekip kararı açık. Current hardware state 25 Ekim'de kısmi platform `reported_present_unverified` oldu; fiziksel Gateway yok.
- Ayrıntılı yapılanlar: Zeynep/Oğuzhan Elmas kaynak commitleri geçmişi korunarak entegrasyon dalına alındı. STATUS conflict'i ve kaybolmaya aday 16 Ekim Ground survey WORKLOG tarihi korundu; 18 Ekim v0.1 kanıtı ayrı girdide kaldı. Backend `ground_station/backend/`, UI `ground_station/frontend/`, Fake Rover ayrı `ros2_ws/src/rover_mock/standalone/` olarak dosyalara işlendi. Standalone `uv.lock` committed kalır; gelecekte backend kendi lock'unu alır. Oğuzhan Elmas unsupported-topic guard ve retained/dedupe/stop/return-home/unknown-topic testlerini ekledi.
- Değiştirilen/oluşturulan dosyalar: `ground_station/` README iskeleti, `ros2_ws/src/rover_mock/standalone/` PR kodu/README/testleri, ilgili GCS/repository/onboarding docs, Ground/shared workspace kayıtları ve kişi günlüğü.
- Kararlar ve contract etkisi: Frozen ROS 1.3.0/MQTT registry 1.1.0/payload schema 1.0.0 değişmedi; dosya yerleşimi/lock kararı ADR gerektiren bir wire değişimi değildir. v0.1 yalnız navigate/stop/return-home + 5 outward topic; survey/anomaly/route ve tam Fake/Gazebo parity hâlâ açık.
- Doğrulama: Zeynep'in eski Mac broker testi tarihsel kaydında korunur. Oğuzhan Elmas bu oturumda Ubuntu locked CPython 3.10.21 `uv lock --check`, 9/9 pytest ve iki CLI smoke testini çalıştırdı. İlk pytest host Jazzy plugin sızıntısıyla başarısız; izole tekrar geçti. Genel schema/repo/ROS/team/person/hardware validatorları geçti.
- Çalıştırılmayanlar: Bu oturumda Zeynep'in Mac'inde test, canlı broker, backend/UI/WebSocket, survey, Gazebo/Physical provider switch.
- Git teslimi: Zeynep'in `3bc8f41`, `1e5c46b`, `dd4c8b7` kaynak commitleri rewrite edilmeden `1a14dc2` merge commit'ine alındı ve `origin/develop`a gönderildi. PR #2 GitHub'da MERGED; feature/develop CI `40368381500`/`40368502295` başarılı. Bu kapanış kaydı takip commit'iyle gönderilir; `main` değişmez.
- Handoff ve bağımlılıklar: Sonraki Zeynep AI sohbeti `ground_station/README.md`, onboarding, `CONTRACT_USAGE.md`, Fake Rover architecture ve canonical Interface v1'i okur. Backend/Frontend implementasyonu ayrı feature görevlerinde; survey Fake senaryoları ayrı kabul kapısı. Her iş sonunda bu kişisel günlük güncellenir.
- Açık riskler ve TBD: Backend henüz yok; full survey/fault/broker/Gazebo parity yok, 3D map transport/video/db seçimi ve physical Gateway kabulü TBD.
- Sonraki adım: `origin/develop`dan temiz sync sonrası Zeynep `feature/ground-station-backend-*` task'ını açıp tek RoverTransport ve schema-valid Fake broker akışını uygular.

## 2026-10-18 14:15 +03 — GS-FAKE-001 — Standalone Fake Rover v0.1 develop düzenine taşındı
- Kayıt durumu: PARTIAL (kod ve testler tamam; develop'a merge bekliyor)
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu ve bu kaydın taslağını Zeynep Çakır yazdı. Zeynep kodu satır satır inceledi, contract.py sürüm kontrolünü ve paket import düzeltmelerini kendisi yazdı, tüm çalıştırmaları kendi Mac'inde yaptı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Fake Rover v0.1'i yeni develop durumuna göre temiz başlatmak, kontrolleri yapmak ve gerekli değişikliklerle develop'a göndermek. MQTT contract'ı değiştirmek kapsam dışı.
- Başlangıç durumu: develop'ta ros2_ws/src/rover_mock/standalone/ altında yalnız README vardı (pyproject + src + tests düzeni istiyor). Zeynep'in yerel Fake Rover v0.1'i (5 düz dosya) contract_version == "1.0.0" kontrolü yüzünden registry 1.1.0 ile açılmıyordu (Unsupported contract_version: 1.1.0).
- Ayrıntılı yapılanlar:
  - Repo develop'tan temiz klonlandı, feature/ground-station-fake-rover dalı açıldı, .env zeynep şablonundan yeniden oluşturuldu (commit edilmedi).
  - contract.py: registry contract_version yerine payload_schema_version major sürümü kontrol ediliyor.
  - Dosyalar README düzenine taşındı: pyproject.toml (rover-mock, rover-mock-send script'leri, pytest dev grubu), src/rover_mock_gateway/ (paket içi .contract import'u), tests/test_contract.py; eski requirements.txt ve run.sh kaldırıldı.
  - 4 test: registry 12 topic yüklüyor; topic yolları rover/<rover_id>/ ile başlıyor; geçerli navigate komutu şemadan geçiyor; target eksik navigate reddediliyor.
  - Dosya başı kullanım notları ve bir hata mesajı yeni komut adlarına güncellendi.
  - ACTIVE_TASK.md (GS-FAKE-001, ACTIVE), STATUS.md, WORKLOG.md güncellendi.
- Değiştirilen/oluşturulan dosyalar: ros2_ws/src/rover_mock/standalone/pyproject.toml, uv.lock, src/rover_mock_gateway/__init__.py, contract.py, fake_rover.py, send_command.py, tests/test_contract.py; workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya.
- Kararlar ve contract etkisi: Contract değişmedi (MQTT registry 1.1.0, payload schemas 1.0.0 yalnızca okunur). Fake Rover 3 komut + 5 dış topic'i kapsar; survey topic'leri uygulanmadı.
- Doğrulama: 2026-10-17/18, Zeynep'in MacBook'u (macOS), Python 3.10.22 (uv), mosquitto 2.1.2 127.0.0.1:1883, ROVER_MODE=fake, ROVER_ID=ika-dev-zeynep: uv run --python 3.10 pytest -q → 4 passed; rover-mock --home 0,0 + rover-mock-send navigate 5 3 → accepted, running, completed (~11 s). Zeynep Çakır bulut kopyasında aynı 4 testi ve navigate + return_home akışını çalıştırdı. Ekip CI kontrolleri (interfaces/tests/validate_*.py, 6/6) Mac ortamında geçti. 2026-10-18 15:40-15:45 macOS: stop (running → cancelled), return_home (completed), aynı message_id ile iki navigate (ikincisi duplicate olarak yok sayıldı).
- Çalıştırılmayanlar: retained/stale/reconnect testleri (README'deki gelecek testler); Gazebo provider; backend/UI/WebSocket.
- Git teslimi: Branch feature/ground-station-fake-rover; develop'a PR açıldı; origin/develop merge commit TBD.
- Handoff ve bağımlılıklar: Yok. Backend/frontend kodunun repodaki yeri için Oğuzhan'dan cevap bekleniyor.
- Açık riskler ve TBD: Fake survey senaryoları yok; uv.lock commit'lenmesi ekip kuralı olarak teyit edilmedi; macOS büyük/küçük harf çakışan ROVER_COMMUNICATION_INTERFACE_V1.md bilerek commit dışı bırakıldı.
- Sonraki adım: PR merge olunca native backend (FastAPI + tek RoverTransport) görevini aç.

2026-10-29: Zeynep Çakır, frontend bağlanırken gerçek uvicorn’da /ws adresinin 404 verdiğini buldu (WebSocket kütüphanesi eksikti, TestClient bunu gizliyordu). websockets>=13 bağımlılığı eklendi, uv.lock yenilendi, 23 test geçti. Değişikliği Zeynep yaptı ve test etti.

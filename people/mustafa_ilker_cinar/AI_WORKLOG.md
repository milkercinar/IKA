# Mustafa İlker Çınar — AI Faaliyet Günlüğü

Newest-first, append-only-by-entry. Yeni kayıt işaretin hemen altına eklenir.

<!-- AI_WORKLOG_ENTRIES_START -->

## 2026-12-28 — OPS-PR81-CONFLICT-001 — Zeynep'in PR #81 çakışmasının giderilmesi

- Kayıt durumu: COMPLETED
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker "githubdaki conflicti hallet açık prdaki" dedi.
- Kişinin bu görevdeki rolü: contributor (PR Zeynep Çakır'ın, `GS-RTK-PREP-001`)
- İstek ve kapsam: PR #81 (`feature/gs-rtk-prep`) `develop` ile çakışıyordu. Yalnız çakışma çözüldü; Zeynep'in kodu ve MQTT 1.3.0 önerisi değiştirilmedi.
- Başlangıç durumu: PR #81 GitHub'da `CONFLICTING`; dal tabanı `913737f`, `develop` `5f3a351`.
- Ayrıntılı yapılanlar: `origin/develop` (`5f3a351`) dala birleştirildi. Tek çakışma `workspaces/_shared/HANDOFF.md`: iki bağımsız yeni kayıt (develop: 2026-12-28 TURAN günü Gazebo tekrarları → Zeynep; dal: 2026-12-22 RTK/MQTT 1.3.0 önerisi → Oğuzhan) ikisi de korundu, en yeni üstte. Develop'un sözleşme/şema dosyalarına dokunmadığı kontrol edildi (gizli sürüm çakışması yok).
- Değiştirilen/oluşturulan dosyalar: `workspaces/_shared/HANDOFF.md` (birleştirme), `people/mustafa_ilker_cinar/AI_WORKLOG.md`.
- Kararlar ve contract etkisi: none. PR'ın HANDOFF kabul ölçütü ("Oğuzhan onayı olmadan merge edilmez") korunur; PR birleştirilmedi.
- Doğrulama: çakışma işareti kalmadı; CI PR üzerinde. Yerel validator çalıştırılmadı (Windows Python'da PyYAML yok).
- Çalıştırılmayanlar: GS backend/frontend testleri (dosyaları değişmedi).
- Git teslimi: birleştirme commit'i `feature/gs-rtk-prep` dalına normal push (force yok).
- Handoff ve bağımlılıklar: Zeynep ve Oğuzhan — PR'ın merge kararı Oğuzhan onayında. Bilgi: 12-28 kaydında D7 (`perception_detections` yok) Oğuzhan'ın makinesinde ONNX modelinin indirilmemesinden; `ai/tools/fetch_models.sh` ile çözülür.
- Açık riskler ve TBD: yok.
- Sonraki adım: CI sonucu; Oğuzhan'ın #81 onayı.

## 2026-12-24 22:45 +03 — AI-FULLTEST-001 — Dondurma sonrası tüm testler + `test_ground_station_sample.py` uyumluluk düzeltmesi

- Kayıt durumu: COMPLETED
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker "tüm testleri yap bittiğinden emin ol yanlış bir şey kalmasın" dedi.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Dondurma (`develop` `c192d7c`) + PR #85 üstünde bütün depo testlerini koşmak; bulunan hatayı düzeltmek, diğer hatlarınkini raporlamak.
- Başlangıç durumu: branch `feature/ai-drop-animal-classes` (`aed7c15`).
- Ayrıntılı yapılanlar: (1) Depo validatörleri 6/6; veri seti validatörleri v0.1/v0.2/v0.3 ve `ground_anomaly_dataset_v0.1` geçti. (2) `ika-dev-sim` içinde temiz `colcon build` (13 paket) ve sıralı `colcon test`: 12 paket hatasız (colorization 49, description 17, gateway 72, hazard 10, localization 9, navigation 131, perception 33, simulation 60, survey 97, vehicle 47). (3) `rover_bringup` 33 başlatma testi: 26 geçti. Kalanlar: Gateway testleri (`survey`, `reconnect`, `stop`) MQTT aracısı olmadan başlatıldığı için düştü; aracıyla (ve `reconnect` için kesinti betiğiyle) yeniden koşuldu: 4/4 geçti. `terrain_hazard_approach` çukura 0.90 m (sınır 0.92): tek başına 2/2 geçti. `terrain_natural` hills: iki koşuda farklı hedefte durdu (zirve; dönüşte bilinen taş (−20, 5)). `terrain_tall_grass` keşif testi (sürüm listesinde koşulmaz). `terrain_ditch` çıkış koduyla hep düşer; zarf kuralı (≥ 7.2 m) 7.83 m ile geçti. (4) AI araç testleri: `test_ground_station_sample.py::test_payload_matches_schema` `ika-dev-sim` içinde (jsonschema 3.2) `Draft202012Validator` olmadığı için düşüyordu; `rover_gateway/contract.py` gibi Draft 7'ye geri düşecek şekilde düzeltildi: sim 17/17, ai imajı 16 + 1 atlandı, jsonschema 4.26 ile 4/4. (5) Bilgi: Zeynep'in Ground Station testleri: backend 262 geçti + 4 atlandı (1 hata yalnız test kabında `git` olmamasından; aynı kontrol makinede geçiyor), frontend 149/149.
- Değiştirilen/oluşturulan dosyalar: `ai/tools/test_ground_station_sample.py`, `people/mustafa_ilker_cinar/AI_WORKLOG.md`, `workspaces/ai_perception/WORKLOG.md`. Repo dışı: `~/ika_data/fulltest/` (build/test günlükleri, `rerun/`, `gs/`).
- Kararlar ve contract etkisi: none. Yalnız test kodu; şema, topic ve model değişmedi.
- Doğrulama: yukarıdaki.
- Çalıştırılmayanlar: Jetson/gerçek donanım; pencereli demo; `terrain_natural` çoklu tekrar.
- Git teslimi: PR #85 (`feature/ai-drop-animal-classes`) üstüne commit.
- Handoff ve bağımlılıklar: Oğuzhan'a bilgi (Rover Core): `terrain_natural` hills ve `hazard_approach` sınırda/değişken; bilinen açık işler.
- Açık riskler ve TBD: tam koşu betiği Gateway testleri için aracıyı kendisi başlatmıyor (testlerin docstring'i gereği elle).
- Sonraki adım: İlker PR #85'i merge eder; Ocak: I20.

## 2026-12-24 20:45 +03 — AI-W10-FREEZE-001 — W10 dondurması: model, veri sürümleri, rapor, demo (MVP I19)

- Kayıt durumu: COMPLETED
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker "tamam w10 dondurmasına başla" dedi.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: `deadlines.pdf` W10: model, veri seti sürümü, demo ve ölçüm raporunu dondurmak. Yeni geliştirme yok.
- Başlangıç durumu: `origin/develop` `3fc827e` (PR #83 merge); `sim-v0.6` = `af44364` (main).
- Ayrıntılı yapılanlar: (1) `ai-models-v1`'den temiz klasöre indirme: iki ONNX kart sha256'sıyla aynı (asıl model ilk denemede GitHub akış hatası, ikinci denemede indi). (2) `ika-dev-sim` imajı güncel `Dockerfile.sim` ile yeniden derlendi (yalnız OpenBLAS ayarı farkı). (3) Temiz `colcon build --symlink-install` 13 paket; `rover_perception` 33/33, `rover_gateway` 72/72. (4) W08 yolu gerçek Gateway ile 60 s: 311 MQTT mesajı, 0 şema hatası, 5.01 Hz, Gateway p95 127 ms, kamera→MQTT p95 302 ms sim / ~403 ms duvar. (5) TURAN Ground ekranı (Zeynep, güncel): İnsan %95, Sırt çantası %91, reddedilen 0; ekran görüntüsü. (6) `docs/06_ai_perception/W10_FREEZE.md`; W09 raporu "frozen"; plan I19 DONE, Current MVP I20.
- Değiştirilen/oluşturulan dosyalar: `docs/06_ai_perception/{W10_FREEZE.md,w10_freeze_path_static.json,AI_METRICS_REPORT_W09.md}`, `people/mustafa_ilker_cinar/sunum_gorselleri/8_turan_ground_w10_canli_tespit.png`, `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`, `workspaces/ai_perception/{ACTIVE_TASK,STATUS,WORKLOG}.md`. Repo dışı: `~/ika_data/freeze_w10/`, `~/ika_data/experiments/W08_detection_path/w10_freeze_static*.json`.
- Kararlar ve contract etkisi: none. Model, eşik, topic ve şemalar değişmedi.
- Doğrulama: yukarıdaki; depo doğrulayıcıları 6/6.
- Çalıştırılmayanlar: pencereli `demo_perception.sh` (Gazebo GUI/RViz) dondurmada yeniden koşulmadı; Jetson; gerçek kamera.
- Git teslimi: Branch `feature/ai-i19-w10-freeze`; `develop`a PR.
- Handoff ve bağımlılıklar: yok. İsteğe bağlı: dondurma noktasına `ai-w10-freeze` etiketi (İlker'in onayıyla).
- Ek (İlker "köpeği kaldır ya zeynep de kaldırsın"): I12 plandan çıkarıldı; Zeynep'e "Köpek" etiketini kaldırma isteği (`workspaces/ai_perception/HANDOFF.md` 2026-12-24); dondurma belgesindeki sınır cümlesi güncellendi.
- Açık riskler ve TBD: tanınmayan dik nesne `person` görülebilir (bilinen sınır); renkli bulut aktarımı TBD.
- Sonraki adım: İlker PR'ı merge eder ve Zeynep'e mesajı iletir; Ocak: I20 zemin türü.

## 2026-12-24 19:50 +03 — AI-DATASET-003 — `dataset_v0.3` doğal arazi + `EXP_AI_013` yeniden eğitim: olumsuz, dağıtılmış model kalır (MVP I22)

- Kayıt durumu: COMPLETED
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker EXP_AI_012 sonrası "Önce yeniden eğitim (Önerilen)" seçti; 12-15 ve 12-24'te "kaldığın yerden devam et" dedi.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Doğal arazide çanta kaçırma ve ağaç gövdesi alarmlarını yeni eğitim verisiyle düzeltmek; geçerse 31 Aralık dondurulan modele girecekti.
- Başlangıç durumu: `origin/develop` `e5b7aaf`; branch PR #70'in (EXP_AI_012) üstünde.
- Ayrıntılı yapılanlar: (1) `build_natural_dataset.py`: Rover Core'un üretecini değiştirmeden çalıştırır; kamera yükseklik ızgarasında ve eğime göre yatık; kişiler dik, araç/çanta zemin düzlemine yatık; ağaç/kaya etiketsiz. (2) `build_sim_dataset.py` geriye uyumlu açılım (v0.2 davranışı aynı). (3) `dataset_v0.3`: test = hills, rocky, orman batı yarısı + yalnız test modelleri. (4) Kuru çalıştırma + 22 karelik önizleme; güneş işaret çizimi bulundu ve gizlendi. (5) Ön kayıt `c43f923` (12-14 20:54). (6) Tam render 1500 kare, validatör geçti. (7) Eğitim iki kez bilgisayar kapanınca yarıda kaldı (kullanılmadı); 12-24 temiz koşu `0d3a940` (1. dönem pilde yavaş, sonra şarjda). (8) Baseline ve aday 3 test setinde. (9) Kurallar 1 (çanta AP +0.042 < +0.10), 2 (v0.3 AP −0.035), 5 (v0.1 0.381 < 0.384) kaldı; 3 ve 4 geçti → olumsuz; 6–9 koşulmadı. (10) Teşhis (bilgi): aday çanta duyarlılığı 0.83→0.90 ama kamyon yanlış alarmı 15→41; dağıtılmış model 300 doğal arazi test karesinde çantaların %83'ünü zaten buluyor, EXP_AI_012'deki %0 tek pozun zorluğu. (11) Rapor §3.7, sunum satırı; plan I22 DONE, Current MVP I19.
- Değiştirilen/oluşturulan dosyalar: `ai/datasets/tools/{build_natural_dataset.py,build_sim_dataset.py}`, `ai/datasets/dataset_v0.3/**`, `ai/experiments/EXP_AI_013/**` (README, mix, manifest, run_config, metrics_*), `docs/06_ai_perception/AI_METRICS_REPORT_W09.md`, `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`, `workspaces/ai_perception/{ACTIVE_TASK,STATUS,WORKLOG}.md`. Repo dışı: `~/ika_data/datasets/dataset_v0.3/`, `~/ika_data/experiments/EXP_AI_013*`.
- Kararlar ve contract etkisi: none. Dağıtılmış model ve eşik değişmedi.
- Doğrulama: veri seti validatörü; 6 çevrimdışı ölçüm; repo validatörleri.
- Çalıştırılmayanlar: ONNX, eşik, canlı doğal arazi tekrarı, düğüm testi (ön kayıt gereği, kurallar 1–5 kalınca).
- Git teslimi: Branch `feature/ai-dataset-v0.3-natural`; `develop`a PR (PR #70'in üstünde; önce #70 merge edilmeli).
- Handoff ve bağımlılıklar: yok.
- Açık riskler ve TBD: tek eğitim koşusu; simülasyon; köpek hâlâ kişi olarak görülüyor (I12; Zeynep "Köpek" etiketini ekledi).
- Sonraki adım: I19 W10 dondurma (31 Aralık) dağıtılmış modelle; yeni eğitim denemesi ancak İlker'in kararıyla, dondurmadan sonra.

## 2026-12-14 21:15 +03 — AI-NATTERRAIN-001 — Dedektör Oğuzhan'ın doğal arazilerinde (`EXP_AI_012`, MVP I21)

- Kayıt durumu: COMPLETED
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker "oğuzun yaptıkları için yeniden model eğitmemiz mi lazım" diye sordu; Mustafa İlker Çınar önce ölçmeyi önerdi; İlker "dediğin sırada yap" dedi.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Yeniden eğitim gerekip gerekmediğini ölçerek göstermek. Rover Core'un 12–13 Aralık doğal arazileri (`natural_terrain*_textured.sdf`). Ön kamera, topic'ler ve ana dünya değişmemişti (kontrol edildi).
- Başlangıç durumu: `origin/develop` `8b6ed48`; demo_ws yeniden derlendi (yeni dünyalar derlemede üretiliyor).
- Ayrıntılı yapılanlar: (1) `plan_scene.py`: manifest başlangıcı, yükseklik ızgarası (bilineer), 182 kaya/25 ağaçtan ≥ 1 m, görüş hattı, kadraj. (2) `run_exp.py` snapshot/record. (3) Kurulum kontrolü: hills'te ızgara yanlış eksen sırasıyla okunmuş (0.3 m tolerans), nesneler ~0.4 m havada; düzeltme (başlangıç z'siyle 5 cm eşleşme) ve kadraj kontrolü. Kurulum karelerinde görülenler ön kayda açıklandı. (4) Ön kayıt `aca649b` 20:17. (5) Kayıt 61/60/60 tarama. (6) `eval_perception_motion.py` isteğe bağlı zemin z; `evaluate.py`. (7) Sonradan teşhis: eşiksiz çıkarımda çanta kutusu doğru yerde ama güven 0.205/0.227 (rocky 0.749); ormanda `person` kutuları ağaç gövdelerinde. (8) Rapor §3.6 ve sunum tablosu; plan I21 DONE, I22 TODO (öneri).
- Değiştirilen/oluşturulan dosyalar: `ai/experiments/EXP_AI_012/{README.md,scenario.yaml,plan_scene.py,run_exp.py,evaluate.py,metrics.json,forest_overlay.jpg,hills_overlay.jpg}`, `ai/eval/eval_perception_motion.py`, `docs/06_ai_perception/AI_METRICS_REPORT_W09.md`, `workspaces/ai_perception/WORKLOG.md`, `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`. Repo dışı: `~/ika_data/experiments/EXP_AI_012/`.
- Kararlar ve contract etkisi: none.
- Doğrulama: yukarıdaki; 6/9 ön kayıtlı hedef; validatörler geçti.
- Çalıştırılmayanlar: hareket halinde; gerçek kamera.
- Git teslimi: Branch `feature/ai-exp-ai-012-natural-terrain`; `develop`a PR. LOCAL_ONLY_NOT_SHARED, merge'e kadar.
- Handoff ve bağımlılıklar: yok (bilgi raporda).
- Açık riskler ve TBD: doğal arazide çanta kaçırma ve ağaç gövdesi alarmları; yeniden eğitim kararı.
- Sonraki adım: İlker'in I22 kararı; I20 Faz 0; W10.

## 2026-12-14 19:45 +03 — AI-TERRAIN-001 — Zemin türü yönüne yanıt; lisans kontrolü; araştırma planı (MVP I20)

- Kayıt durumu: COMPLETED (Faz 0 planı; veri indirme ve EXP_AI_011 sonraki oturumda)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker AskUserQuestion'da "Araştırmayla başla (Önerilen)" seçti. Lisans sayfaları web aramasıyla ve bir web-fetch alt ajanıyla okundu.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Rover Core'un 2026-12-04 "Algı yönü: ot/zemin türü" görüş isteği (`_shared` HANDOFF; `docs/13_roadmap/PERCEPTION_DIRECTION_2026-12.md`; ADR 2026-12-04).
- Başlangıç durumu: `origin/develop` `8b6ed48`.
- Ayrıntılı yapılanlar: (1) Lisanslar: GOOSE ana sayfası "published under the CC BY-SA license" (4.0); RELLIS-3D README "Attribution-NonCommercial-ShareAlike 3.0"; RUGD sayfası iki denemede ECONNRESET, doğrulanamadı. (2) `docs/06_ai_perception/TERRAIN_CLASS_RESEARCH.md`: problem/sınır, veri lisans tablosu, model seçenekleri ve lisansları, Faz 0/1/2 planı, riskler. (3) `_shared` HANDOFF'a yanıt. (4) Plan I20 (onaylı).
- Değiştirilen/oluşturulan dosyalar: `docs/06_ai_perception/TERRAIN_CLASS_RESEARCH.md`, `workspaces/_shared/HANDOFF.md` (yalnız yanıt), `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`.
- Kararlar ve contract etkisi: none (yeni topic yok; ADR Ocak'ta).
- Doğrulama: validatörler geçti.
- Çalıştırılmayanlar: veri indirme, eğitim.
- Git teslimi: Branch `feature/ai-terrain-research`; `develop`a PR. LOCAL_ONLY_NOT_SHARED, merge'e kadar.
- Handoff ve bağımlılıklar: Oğuzhan, Baran — yanıt yazıldı.
- Açık riskler ve TBD: GOOSE alan farkı (Alman orman yolları); su/çamur sınıfları nadir; SAM/MobileSAM lisansı kullanım anında yeniden kontrol.
- Sonraki adım: GOOSE 2B indir, veri seti kartı, sınıf eşlemesi, `EXP_AI_011` ön kaydı. Öncelik yine I19 (W10, 31 Aralık).

## 2026-12-14 19:00 +03 — AI-SHUTDOWN-CHECK-001 — 11 günlük değişiklik incelemesi; Oğuzhan'ın kapanış düzeltmesi denemesi 5/5

- Kayıt durumu: COMPLETED (terrain/zemin türü yönü İlker'in kararında)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker "son değişiklikleri incele ve yapmamız gereken bir şey var mı söyle" dedi.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: develop senkronu ve inceleme; bize açık istekler.
- Başlangıç durumu: `origin/develop` `8b6ed48` (2026-12-14). `90d6be3`'ten beri Oğuzhan 507 commit; `sim-v0.4` `4a3c667` (12-06), `sim-v0.5` `eaf81f3` (12-12) = main; ROS sözleşmesi 1.6.0, MQTT 1.2.0. Zeynep #64–#67 (çanta etiketi "Sırt çantası", canlı 3B harita, ölçüm, rapor dışa aktarma). PR #63 incelenmemiş ve çakışmalı; #47 hâlâ CHANGES_REQUESTED.
- Ayrıntılı yapılanlar: (1) `_shared` HANDOFF'ta İlker'e iki istek: kapanış çökmesi düzeltmesi denemesi (EXP_SHUTDOWN_001) ve "Algı yönü: ot/zemin türü görüntü işlemeyle" görüş isteği (`docs/13_roadmap/PERCEPTION_DIRECTION_2026-12.md`, ADR 2026-12-04). (2) `test_sim_colorized_points` ×5 konteynerde, güncel develop, symlink-install: 5/5 OK, −11 yok. Sonuç `_shared` HANDOFF'a yazıldı; AI HANDOFF'taki bilgi kaydı kapatıldı. (3) PR #63'e develop birleştirildi; AI_WORKLOG çakışması yeni-önce sırasıyla çözüldü (İlker'in 2026-12-09 sponsor kaydı korunarak).
- Değiştirilen/oluşturulan dosyalar: `workspaces/_shared/HANDOFF.md` (yalnız yanıt satırları), `workspaces/ai_perception/HANDOFF.md`, `people/mustafa_ilker_cinar/AI_WORKLOG.md`. Repo dışı: `~/ika_data/shutdown_check/`.
- Kararlar ve contract etkisi: none.
- Doğrulama: 5/5 kapanış temiz; validatörler geçti.
- Çalıştırılmayanlar: zemin türü işi (karar bekliyor).
- Git teslimi: `feature/ai-host-network-and-profiles` (PR #63) ile.
- Handoff ve bağımlılıklar: Oğuzhan — kapanış sonucu yazıldı; PR #63 incelemesi; algı yönü görüşü İlker'in kararından sonra.
- Açık riskler ve TBD: PR #63 on bir gündür incelenmedi.
- Sonraki adım: İlker'in zemin türü yönü kararı; Oğuzhan'ın #63 incelemesi.

## 2026-12-09 16:30 +03 — OPS-SPONSOR-BRIEF-001 — Sponsor için proje bilgilendirme metni (Mustafa İlker Çınar Doc)

- Kayıt durumu: COMPLETED
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker "bizim projemizle ilgili bilgilendirme metni oluşturur musun sponsorumuz istiyor" dedi ve beş ekran görüntüsü paylaştı; ardından "devam et" ile görsel ekleme ve kayıt/teslim önerisini onayladı.
- Kişinin bu görevdeki rolü: owner (operasyon/sponsor rolü ekipte hâlâ TBD; bu iş İlker'in isteğiyle yapıldı)
- İstek ve kapsam: Teknik olmayan sponsor okuyucu için Türkçe bilgilendirme belgesi. Repo kodu, sözleşme veya donanım kaydı değiştirilmedi.
- Başlangıç durumu: `origin/develop` `a723e6a` (çekildi); `sim-v0.1`–`sim-v0.4` etiketli; R17 renkli harita ve TURAN Ground canlı 3B harita/rapor dışa aktarma kayıtlarda.
- Ayrıntılı yapılanlar: (1) Kaynaklar okundu: `TURAN_PRODUCT_ARCHITECTURE.md`, `MINE_AWARE_AREA_SURVEY.md`, `CURRENT_HARDWARE_STATE.md`, `PROJECT_STATUS.md`, `team.md`, Oğuzhan/Zeynep son günlükleri, `EXP_FUSION_002` (yatay hata ortanca 0.154 m), model kartı (4 sınıf). (2) Mustafa İlker Çınar Doc "TURAN İKA — Sponsor Bilgilendirme Metni" ((çevrim içi belge) yalnız İlker'e açık): özet, ihtiyaç, görev akışı, simülasyon başarıları tablosu, bugünkü fiziksel durum, destek alanları tablosu, ekip, güvenlik/etik ilkeler, iletişim. (3) Dört ekran görüntüsü uygulama alanına kırpıldı (tarayıcı sekmeleri, dosya yolları ve pencere çubukları çıkarıldı) ve açıklamalarıyla belgeye eklendi; 2 numaralı yer istasyonu görüntüsünün "FAKE" modda alındığı açıklamada yazıyor.
- Değiştirilen/oluşturulan dosyalar: `people/mustafa_ilker_cinar/AI_WORKLOG.md`, `workspaces/_shared/WORKLOG.md`. Repo dışı: Mustafa İlker Çınar Doc ve dört görsel varlığı; kırpılmış görseller scratchpad'de.
- Kararlar ve contract etkisi: none. Metin iddia sınırlarını korur: başarılar "simülasyonda ölçüldü"; tank/Jetson `reported_present_unverified` dilinde; Airy 96/UM982 "aday"; araç hiçbir alanı "temiz/güvenli" ilan etmez; gerçek patlayıcıyla test yok. Fiyat, miktar, tarih veya sponsora verilecek karşılık uydurulmadı.
- Doğrulama: belge bölümleri ve görseller yazıldı (Docs onayları); görseller yüklemeden önce gözle kontrol edildi.
- Çalıştırılmayanlar: yazılım testi gerekmedi; belgenin dışa aktarımı (Word/PDF) ve sponsorla paylaşımı yapılmadı.
- Git teslimi: `feature/ops-sponsor-brief` → `develop` PR.
- Handoff ve bağımlılıklar: Ekip — iletişim bilgileri, üniversite/bölüm adı ve "sponsorlara sunabileceklerimiz" satırı köşeli parantezle boş; doldurulmalı. Belgenin paylaşımı İlker'in kararı.
- Açık riskler ve TBD: Sponsor kurumu ve istenen destek türü kayıtlı değil (`sponsor_outreach_template.md` TBD). Belge 2026-12-09 durumunu yansıtır; fiziksel kabul veya donanım seçimi değişirse güncellenmeli.
- Sonraki adım: İlker boş alanları doldurup belgeyi gözden geçirir; gerekirse sponsor kaydı `docs/12_operations_competitions/` altında açılır.

## 2026-12-03 22:30 +03 — AI-FULLCHECK-001 — PR #63 hali üzerinde tam test; kapanış çöküşü teşhisi

- Kayıt durumu: COMPLETED
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker "testleri yapar mısın her şey tam mı oluyor mu ve en son yaptıklarımızı develop branchına mı yollamalıyız" dedi.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: `feature/ai-host-network-and-profiles` (develop `90d6be3` + host ağı) üzerinde tam doğrulama.
- Başlangıç durumu: PR #62 merge edilmiş, #63 açık (Oğuzhan incelemesinde).
- Ayrıntılı yapılanlar: (1) Tam betik `~/ika_data/full_check/run.sh`. (2) `test_sim_colorized_points` kapanış kontrolünde `lidar_scan_container` (LidarSelfFilter) SIGSEGV. (3) A/B: aynı test host ×2, bridge ×2 (compose değişikliği geçici olarak stash edilerek). (4) Oğuzhan'a bilgi HANDOFF'u.
- Değiştirilen/oluşturulan dosyalar: `workspaces/ai_perception/HANDOFF.md`, `people/mustafa_ilker_cinar/AI_WORKLOG.md`. Repo dışı: `~/ika_data/full_check/`.
- Kararlar ve contract etkisi: none.
- Doğrulama: `rover_perception` 33/33 ×2; araç testleri 16 + 1 atlandı; symlink-install 12 paket; `rover_gateway` 62/62; `test_sim_detections` OK ("expect detector True"); `test_sim_colorized_points` renklendirme OK ama kapanış çöküşü (5 koşuda 4: host 1/2, bridge 2/2, ilk koşu); W08 durağan 261/262, dönüş 248/249, şema hatası 0, aktarım p95 126/103 ms, kamera→MQTT p95 0.57/0.59 s; validatörler geçti.
- Çalıştırılmayanlar: native ROS ↔ ai konteyneri.
- Git teslimi: `feature/ai-host-network-and-profiles` (PR #63).
- Handoff ve bağımlılıklar: Oğuzhan — kapanış çöküşü (bilgi); PR #63 incelemesi.
- Açık riskler ve TBD: çöküş develop'ta önceden var; PR #63 kaynaklı değil.
- Sonraki adım: Oğuzhan'ın #63 onayı ve çöküş incelemesi.

## 2026-12-03 21:00 +03 — AI-PLATFORM-001 — Oğuzhan'ın isteği: AI konteyneri host ağında; algılama sim/real anahtar listesi

- Kayıt durumu: COMPLETED (PR Oğuzhan'ın incelemesinde)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker Oğuzhan'ın yanıtını yapıştırdı ("Bu değişikliği sen yapar mısın?" host ağı; "Senin kısmını sen hazırlarsan çok iyi olur" anahtar listesi). Önceki adımda Oğuzhan'ın native Humble geçişi ve profil tasarımı incelenmiş, ona mesaj metni verilmişti.
- Kişinin bu görevdeki rolü: owner (compose dosyası Rover Core'un; değişiklik sahibin isteğiyle ve incelemesine)
- İstek ve kapsam: (1) `ai` servisine `network_mode: host`, `ipc: host`, aynı RMW/DOMAIN/cyclonedds; (2) algılama düğümleri ve sim/real'de farklılaşan anahtarlar listesi.
- Başlangıç durumu: `origin/develop` `90d6be3`.
- Ayrıntılı yapılanlar: (1) RMW/DOMAIN/CYCLONEDDS_URI zaten `x-common` ortamında. `ai` yalnız host'a alınırsa konteyner yolu (sim konteyneri + ai konteyneri) bozulacağı için host ağı `x-common`'a kondu (ros/sim/ai). (2) İlk denemede sim konteyneri kapandı: `~/ika_data/demo_ws`'de `rover_localization` eski kurulum artığı (sürümler arası paylaşımlı derleme); temiz yeniden derleme. (3) Çapraz konteyner testi, GS demosu, birim testleri. (4) Dedektör 333–353 ms/kare (Kasım ~100 ms): A/B ile ağ etkisi yok, CPU doygunluğu. (5) `PLATFORM_PROFILE_KEYS.md`: düğümler, common/platform anahtarları, sim değerleri ve kaynakları, real TBD, TBD kapısı önerisi (`profile_status` salt-okunur parametre; sözleşme değişmez), P2 doğrulayıcı listesi; Baran'ın düğümü için not. (6) HANDOFF, ACTIVE_TASK, WORKLOG.
- Değiştirilen/oluşturulan dosyalar: `docker/docker-compose.yml`, `ai/tools/demo_ground_station.sh`, `docs/06_ai_perception/PLATFORM_PROFILE_KEYS.md`, `workspaces/ai_perception/{HANDOFF,ACTIVE_TASK,WORKLOG}.md`, `people/mustafa_ilker_cinar/AI_WORKLOG.md`.
- Kararlar ve contract etkisi: none (öneri: `profile_status` parametresi).
- Doğrulama: yukarıdaki; validatörler geçti.
- Çalıştırılmayanlar: native ROS ↔ ai konteyneri.
- Git teslimi: Branch `feature/ai-host-network-and-profiles`; `develop`a PR, Oğuzhan inceleyici. LOCAL_ONLY_NOT_SHARED, merge'e kadar.
- Handoff ve bağımlılıklar: Oğuzhan — native doğrulama, P1 iskeleti, TBD kapısı biçimi onayı.
- Açık riskler ve TBD: host ağında DDS çok-noktaya yayını LAN'a da çıkar; izolasyon kişisel `ROS_DOMAIN_ID`/`GZ_PARTITION` ile (native ROS'ta da aynı).
- Sonraki adım: P1 sonrası AI değerlerini taşıma + TBD kapısı (testli).

## 2026-12-03 19:15 +03 — AI-SIMV03UI-001 — `sim-v0.3` üzerinde model indirme ve Ground Station ekranı

- Kayıt durumu: COMPLETED
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker "oğuzhanın sürümünü test edelim benim yaptıklarım onda çalışıyor mu" dedi.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: En son sürüm hâlâ `sim-v0.3` (`5832bf3`, main); W09 testlerine ek olarak model dağıtımı ve operatör ekranı aynı sürümde.
- Başlangıç durumu: Aynı gün `sim-v0.3` üzerinde 33/33 ×3, symlink-install, R11 5/5, bringup iki test, W08 yolu geçmişti (AI-W09V03-001).
- Ayrıntılı yapılanlar: (1) `sim-v0.3` worktree; sürümün kendi `fetch_models.sh`'i ile boş köke indirme. (2) Sürümün kendi koduyla sim + dedektör + Gateway + mosquitto + `gs_backend` + frontend + başsız Chromium. (3) Rapor §6 satırları, sunum görseli 7. Worktree temizlendi.
- Değiştirilen/oluşturulan dosyalar: `docs/06_ai_perception/AI_METRICS_REPORT_W09.md`, `people/mustafa_ilker_cinar/sunum_gorselleri/7_ground_station_sim_v0_3.png`, `people/mustafa_ilker_cinar/AI_WORKLOG.md`.
- Kararlar ve contract etkisi: none.
- Doğrulama: indirme 2/2 sha256 ok; ekranda İnsan %95 ve İşaret nesnesi %91 "doğrulandı", Backend/Broker yeşil, reddedilen 0.
- Çalıştırılmayanlar: GUI'li Gazebo demosu (kullanıcının ekranında).
- Git teslimi: `feature/ai-w09-sim-v03` (PR #61).
- Handoff ve bağımlılıklar: none.
- Açık riskler ve TBD: yok.
- Sonraki adım: PR #46 → #61 merge; sunum hazırlığı.

## 2026-12-03 18:30 +03 — AI-REVIEW-003 — Baran'ın PR #47 (B4 `ground_anomaly_node`) incelemesi

- Kayıt durumu: COMPLETED (2026-12-03 İlker onayıyla "Evet, gönder" — PR #47'ye `CHANGES_REQUESTED` review'u İlker'in hesabından gönderildi; önceden mevcut review yoktu)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker "tamam ondan devam edelim" dedi (önerilen: #47 `rover_perception` paketini değiştirdiği için incelemek).
- Kişinin bu görevdeki rolü: reviewer
- İstek ve kapsam: PR #47 (`feature/ai-ground-anomaly-node`, +991/−288): B4 düğümü, paylaşılan kümeleme modülü, `rover_perception` paket değişiklikleri. Baran'ın dosyaları değiştirilmedi.
- Başlangıç durumu: PR açık, CI yeşil, inceleyici yok; açıklamada ROS testlerinin "B5'te" koşulacağı yazıyor.
- Ayrıntılı yapılanlar: (1) Kod incelemesi: sözleşme registry'den, `map`, suspected dili, symlink satırı — uygun. (2) Sim imajı, tam çalışma alanı: `colcon test rover_perception` 39/39. (3) AI imajı: `--packages-select rover_perception` derlemesi `rover_interfaces package.sh` yok diye düşüyor; `--packages-up-to` ile `rover_interfaces` setuptools `canonicalize_version` hatasıyla derlenemiyor → demo/deney/örnek betikleri bozulur. (4) Canlı Gazebo: dedektör ~10 Hz (sim), düğüm "extrapolation into the future" ile 5 sim saniyede 50 okuma düşürüyor (≈ tamamı), araç inert hedefe sürüldü, `/perception/ground_anomalies` mesajı yok; neden: tek thread `spin_once` içinde zaman damgalı `lookup_transform` beklemesi, `TransformListener` ayrı thread'de değil. (5) `eval_ground_anomaly_baseline.py --split all` val/test metrikleri birebir (yalnız `evaluated_at`). (6) Worktree temizlendi; değerlendirmenin yeniden yazdığı dosyalar geri alındı.
- Değiştirilen/oluşturulan dosyalar: `people/mustafa_ilker_cinar/AI_WORKLOG.md`. Repo dışı: inceleme metni (scratchpad), `~/ika_data/pr47_check/` (derleme/test günlükleri).
- Kararlar ve contract etkisi: none.
- Doğrulama: yukarıdaki.
- Çalıştırılmayanlar: R14 `hazard_zone_manager` ile entegre kabul (B5, Oğuzhan).
- Git teslimi: Bu kayıt `feature/ai-w09-sim-v03` (PR #61) ile.
- Handoff ve bağımlılıklar: Baran — iki engelleyici madde (paket ayırma; TF bekleme).
- Açık riskler ve TBD: #47 bu haliyle merge edilirse `demo_perception.sh` ve deney betikleri AI imajında çalışmaz.
- Sonraki adım: Baran düzeltince tekrar deneme (AI imajı derlemesi + canlı Gazebo).

## 2026-12-03 17:30 +03 — AI-W09V03-001 — Bir haftalık değişiklik incelemesi; W09 `sim-v0.3` üzerinde tamamlandı

- Kayıt durumu: COMPLETED (I17 DONE)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker "kaldığımız yerden devam edelim projeyi incele ne değişiklik yapılmış bak ... proje güncel mi" dedi; sonra W09'un ne zaman biteceğini ve görevleri sordu.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: develop senkronu ve değişiklik incelemesi; W09'u R11 içeren sürümde tamamlamak; bize açık notlar.
- Başlangıç durumu: `origin/develop` `d9cd8a2` (2026-12-03); `3d95ec3`'ten beri Oğuzhan 87, Zeynep 27, Baran 3 commit; etiketler `sim-v0.2` `0cc7b78`, `sim-v0.3` `5832bf3` (= main).
- Ayrıntılı yapılanlar: (1) İnceleme: `sim-v0.2/0.3` R11 ve PR #45'e kadar AI işlerini içeriyor; Oğuzhan R18'de; `_shared` HANDOFF'larında İlker'e R17 (yarım küre RGB, sahiplik Rover Core'a geçti; kabul: okundu yazılması) ve öncelik notu; Zeynep canlı tespitleri kendi Mac'inde doğruladı (İnsan %94, İşaret %92, red 0); Baran #19'u 8 maddeyle düzeltip merge etti, #47 (B4) `rover_perception` paketini değiştiriyor. (2) PR #46'ya develop birleştirildi; WORKLOG çakışması iki kayıt korunarak çözüldü; MERGEABLE CLEAN. (3) `sim-v0.3` worktree (`.env` ve yerel override kopyalandı; Docker dosyaları imajların kaynağıyla aynı). (4) Tüm doğrulama betiği arka planda. (5) Dönüş koşusundaki 6 sahipsiz MQTT mesajı incelendi: hepsi boş liste, 182–256 ms önce aynı boş ROS listesi komşu eşe gitmiş. (6) Rapor §6, durum satırı; R17 HANDOFF yanıtı; plan I17 DONE, I19 W10 NEXT.
- Değiştirilen/oluşturulan dosyalar: `docs/06_ai_perception/AI_METRICS_REPORT_W09.md`, `ai/experiments/EXP_AI_010/release_sim_v0.3_{S,T}.json`, `workspaces/_shared/HANDOFF.md` (yalnız okundu satırı), `workspaces/ai_perception/{ACTIVE_TASK,WORKLOG}.md`, `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`. Repo dışı: `~/ika_data/sim_v03_check/`.
- Kararlar ve contract etkisi: none.
- Doğrulama: yukarıdaki; validatörler geçti.
- Çalıştırılmayanlar: tarayıcı arayüzü sürüm üzerinde.
- Git teslimi: Branch `feature/ai-w09-sim-v03`; `develop`a PR (#46 sonrasında). LOCAL_ONLY_NOT_SHARED, merge'e kadar.
- Handoff ve bağımlılıklar: Oğuzhan — R17 okundu; Baran — #47 incelenecek.
- Açık riskler ve TBD: laptop yükü dedektör hızını etkiliyor (4.5 vs 5.9 Hz).
- Sonraki adım: #47 incelemesi; sunum; I19 (31 Aralık).

## 2026-11-27 19:00 +03 — AI-MANUALTEST-001 — Elle Gazebo test rehberi; yer istasyonu ekranı ve köpek için betikler

- Kayıt durumu: COMPLETED
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker "ben yaptıklarımı nasıl test edebilirim elle gazeboda bana detaylıca nasıl yapacağımı açıklar mısın" dedi; ayrıca her şeyin GitHub'a gidip gitmediği, VS Code Source Control görünümü ve dallar soruldu (Mustafa İlker Çınar yerel develop'a geçti, merge edilmiş 8 yerel dalı sildi; gönderilmemiş commit yok).
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: İlker'in kendi gözüyle her işi deneyebileceği adımlar; eksik araçlar (Ground Station'ı tarayıcıda açmak, köpeği sahneye koymak).
- Başlangıç durumu: `origin/develop` `3d95ec3`.
- Ayrıntılı yapılanlar: (1) Konteynerler host ağında değil; frontend `--host 0.0.0.0` ile sim konteynerinin ağında, tarayıcı konteyner IP'sinden. (2) `demo_ground_station.sh` start/stop; `spawn_test_dog.sh`; demo `stop` genişletildi. (3) Headless deneme ve köpek gözlemi: köpek insanın önündeyken tespit edilmedi → davranış sahneye bağlı, rehber ve rapor buna göre. (4) Rehber Ders 7 bölümleri.
- Değiştirilen/oluşturulan dosyalar: `ai/tools/{demo_ground_station.sh,spawn_test_dog.sh,demo_perception.sh}`, `people/mustafa_ilker_cinar/{OGRENME_REHBERI,AI_WORKLOG}.md`, `docs/06_ai_perception/AI_METRICS_REPORT_W09.md`, `workspaces/ai_perception/{WORKLOG,HANDOFF}.md`.
- Kararlar ve contract etkisi: none.
- Doğrulama: yukarıdaki headless deneme; validatörler geçti.
- Çalıştırılmayanlar: GUI demo (kullanıcının ekranında pencere açmamak için), insan gözüyle tarayıcı.
- Git teslimi: Branch `feature/ai-manual-test-guide`; `develop`a PR. LOCAL_ONLY_NOT_SHARED, merge'e kadar.
- Handoff ve bağımlılıklar: none.
- Açık riskler ve TBD: konteyner IP'si makineye göre değişir (betik yazdırır).
- Sonraki adım: İlker rehberle dener; `sim-v0.2`.

## 2026-11-27 18:00 +03 — AI-GSUI-001 — Tespitlerimiz Zeynep'in ekranında canlı (ekran görüntüsüyle)

- Kayıt durumu: COMPLETED
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker "zeynep göremiyor mu ... Node.js kuralım burda da test edelim ... sim-v0.1'de yok bunu nasıl halledeceğiz" dedi. Node host'a değil Docker'a (node:22-slim) kuruldu, sudo gerekmedi.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Arayüzün kendisinde tespitlerin görünüp görünmediğini kanıtlamak; `sim-v0.1` sorusu (cevap: sürüm değişmez; `sim-v0.2` ya da Oğuzhan kararıyla `sim-v0.1.1`; demo için develop).
- Başlangıç durumu: `feature/ai-w09-sim-v01` (PR #44) üzerine; develop `e348d06` sonrası.
- Ayrıntılı yapılanlar: (1) Tam zincir betiği `~/ika_data/gs_ui_check/run.sh`. (2) İlk denemede `mcr.microsoft.com/playwright/python:v1.49.0-jammy` indirmesi "connection reset" ile kesildi; ayrıca yeniden indirildi. (3) Ekran görüntüsü ve sayfa metni alındı, görsel incelendi. (4) Rapor §6 satırı, sunum görseli 6.
- Değiştirilen/oluşturulan dosyalar: `people/mustafa_ilker_cinar/sunum_gorselleri/6_ground_station_canli_tespit.png`, `docs/06_ai_perception/AI_METRICS_REPORT_W09.md`, `workspaces/ai_perception/WORKLOG.md`, `people/mustafa_ilker_cinar/AI_WORKLOG.md`. Repo dışı: `~/ika_data/gs_ui_check/`; Docker imajları `node:22-slim`, `python:3.10-slim`, Playwright 1.49.
- Kararlar ve contract etkisi: none.
- Doğrulama: ekran "KAMERA TESPİTLERİ": İnsan doğrulandı %95, İşaret nesnesi doğrulandı %91, `simulated`, model/veri sürümü; Backend/Broker yeşil; reddedilen 0.
- Çalıştırılmayanlar: insan gözüyle etkileşim; canlı 3B bulut aktarımı (TBD).
- Git teslimi: Branch `feature/ai-gs-ui-live-check`; `develop`a PR (#44 sonrasında). LOCAL_ONLY_NOT_SHARED, merge'e kadar.
- Handoff ve bağımlılıklar: Oğuzhan — `sim-v0.2` ya da `sim-v0.1.1` kararı (bilgi).
- Açık riskler ve TBD: yok.
- Sonraki adım: `sim-v0.2` adayında tekrar.

## 2026-11-27 17:15 +03 — AI-W09V01-001 — `sim-v0.1` üzerinde doğrulama; tespitler Zeynep'in arka ucuna canlı ulaşıyor

- Kayıt durumu: COMPLETED (I17'de `sim-v0.2` tekrarı kaldı)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker "başla ... testleri de yap her şey çalışıyor mu ... zeynebin ekranında bizim yaptığımız değişiklikler ne zaman görünecek, sim-v0.1 nedir" dedi. Ayrıca #42 çakışması soruldu: Mustafa İlker Çınar `origin/develop`ı #42 ve #43 dallarına birleştirdi (gerçek çakışma yoktu), ikisi MERGEABLE CLEAN; Oğuzhan'a mesaj metni verildi.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: W09 "metrikleri sürüm adayıyla teslim et": Oğuzhan `sim-v0.1` = `c78ba95` seçip `main`'e aldı (2026-11-25).
- Başlangıç durumu: `feature/ai-exp-fusion-005-edge-fa` (PR #43) üzerine.
- Ayrıntılı yapılanlar: (1) Hangi AI commit'lerinin `sim-v0.1`'de olduğu çıkarıldı: algılama/renklendirme, `detections:=true`, model ön sürümü, symlink düzeltmesi, test kararsızlığı düzeltmesi var; R11 çevirisi (`dece489`) ve Gateway bağlantısı (`c920a0e`) yok. (2) Etiketten temiz worktree; Docker dosyaları develop ile aynı → mevcut imajlar geçerli. (3) Testler: `rover_perception` 3 koşu; tam çalışma alanı `--symlink-install`; iki bringup testi model dosyasıyla. (4) develop'ta canlı zincir: Zeynep'in `gs_backend`'i Python 3.10 konteynerinde `uv run --locked` ile; `/api/health`, `/api/rover`. (5) Rapor §6 ve durum satırı; plan I17 kriterleri.
- Değiştirilen/oluşturulan dosyalar: `docs/06_ai_perception/AI_METRICS_REPORT_W09.md`, `workspaces/ai_perception/{ACTIVE_TASK,WORKLOG}.md`, `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`. Repo dışı: `~/ika_data/sim_v01_check/` (worktree, betikler, günlükler).
- Kararlar ve contract etkisi: none.
- Doğrulama: 33/33 ×3; `test_sim_detections` OK ("expect detector True"); `test_sim_colorized_points` OK (108 s); arka uç `perception_detections` aldı, red sayaçları 0. Validatörler geçti.
- Çalıştırılmayanlar: tarayıcı arayüzü (host'ta Node/npm yok); `sim-v0.2`.
- Git teslimi: Branch `feature/ai-w09-sim-v01`; `develop`a PR (#43 sonrasında). LOCAL_ONLY_NOT_SHARED, merge'e kadar.
- Handoff ve bağımlılıklar: Oğuzhan — `sim-v0.2` kontrol listesine modelli `test_sim_detections` ve EXP_AI_010 önerisi; aday tarihi.
- Açık riskler ve TBD: yok.
- Sonraki adım: `sim-v0.2` adayında tekrar; W10.

## 2026-11-27 16:15 +03 — AI-EDGEFA-001 — Kenarı dikkate alan yanlış alarm ölçüsü (`EXP_FUSION_005`, MVP I18)

- Kayıt durumu: COMPLETED
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker "Kenardaki yarım nesneleri doğru sayan yanlış alarm ölçüsü bunu da yapalım" dedi; ayrıca #37/#38/#42 linklerini ve W09/W10 adımlarını sordu (sohbette verildi).
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: EXP_FUSION_004'te tanım hatasıyla kalan F1'i doğru tanımla ölçmek. Eski kayıtlara yeni kural uygulamak post-hoc olacağı için taze kayıt.
- Başlangıç durumu: `feature/ai-exp-ai-010-w08` (PR #42) üzerine.
- Ayrıntılı yapılanlar: (1) Kural ve hedef ön kayıt `b98b115` 15:11: nesnenin dik kutusu (yarı genişlik kişi 0.35, çanta 0.25 m; yükseklik 1.7/0.45 m) 8 köşesi kameraya yansıtılıp kırpılır; tespit kutusunun ≥ %50'si aynı sınıftan bir nesne kutusundaysa eşleşir; nesne başına en yüksek skorlu tek tespit; gerisi yanlış alarm. F1e ≤ 1/100. (2) Orkestratör koşu başına `objects`/`red_box`; değerlendirici yeni fonksiyonlar + `--edge-false-alarm-target`; `ai/eval/test_edge_false_alarms.py` 3/3. (3) E1/E2/E3 kaydı. (4) Değerlendirme ve rapor (W09 §3.4, sunum tablosu).
- Değiştirilen/oluşturulan dosyalar: `ai/experiments/EXP_FUSION_005/{README.md,scenario.yaml,run_exp.py,metrics.json}`, `ai/experiments/EXP_FUSION_003/run_exp.py`, `ai/eval/{eval_perception_motion.py,test_edge_false_alarms.py}`, `docs/06_ai_perception/AI_METRICS_REPORT_W09.md`, `workspaces/ai_perception/{ACTIVE_TASK,WORKLOG}.md`, `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`.
- Kararlar ve contract etkisi: none.
- Doğrulama: F1e E1 0/48, E2 0/149, E3 0/64 (hepsi geçti); eski kural 3/4/2; recall kişi/çanta 1.00. E2 kayıt aracı kapanışta "terminate called without an active exception" yazdı, 149 tarama sağlam. E1'de 50 ms kuralıyla atlanan oran %41. Validatörler geçti.
- Çalıştırılmayanlar: gerçek kamera; çok nesneli/karmaşık sahne.
- Git teslimi: Branch `feature/ai-exp-fusion-005-edge-fa`; `develop`a PR (#42 sonrasında). LOCAL_ONLY_NOT_SHARED, merge'e kadar.
- Handoff ve bağımlılıklar: none.
- Açık riskler ve TBD: yaklaşık nesne boyutları; sahne basit.
- Sonraki adım: `sim-v0.1` aday commit'inde W09 tekrar koşusu.

## 2026-11-27 15:30 +03 — AI-W08-001 — W08: tespit yolu ROS → Gateway → MQTT gerçek Gateway ile (`EXP_AI_010`)

- Kayıt durumu: COMPLETED
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker Oğuzhan'ın yanıtını yapıştırdı (#36 onay, R11 bağlantısı, aday `c78ba95`, aralıklı test düzeltmesi) ve "kaldığımız yerden devam edelim" dedi.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: `deadlines.pdf` AI W08 ölçümü; Oğuzhan'ın review notu.
- Başlangıç durumu: `origin/develop` `621301a` (R11 `c920a0e` dahil); `feature/ai-w08-path-probe` (PR #38) üzerine merge.
- Ayrıntılı yapılanlar: (1) Gateway davranışı okundu: en yeni liste kazanır, ≥ 0.19 s aralık, 0.1 s zamanlayıcı. (2) Ön kayıt G1–G4, `b7d296d` 14:40. (3) `detections.py`: bool görüntü boyutu reddi + test (Oğuzhan notu). (4) Koşu script'i `BRIDGE=gateway`. (5) S/T: T'de aktarım 2 s pencereye yapışık; ham veriyle teşhis: newest-wins Gateway + 266/373 boş liste → "en eski eş" eşleştirmesi geriye kayıyor. (6) `match_newest()` + birim testi (10/10); ön kayda sapma ve doğrulama koşuları eklendi, `d75fb16` 14:46. (7) S2/T2. (8) Sahipsiz 6 MQTT mesajı tek tek incelendi: hepsinin 0.19–0.53 s öncesinde aynı içerikli ROS listesi var, komşu eşe harcanmış; eşleştirici yeniden ayarlanmadı, S2-G1 "kaldı". (9) Rapor §4b, plan I17 W08 kriteri.
- Değiştirilen/oluşturulan dosyalar: `ai/experiments/EXP_AI_010/{README.md,metrics_*.json}`, `ai/tools/{detection_path.py,test_detection_path.py,measure_detection_path.py,run_detection_path_check.sh}`, `ros2_ws/src/rover_gateway/{rover_gateway/detections.py,test/test_detections.py}`, `docs/06_ai_perception/AI_METRICS_REPORT_W09.md`, `workspaces/ai_perception/{ACTIVE_TASK,WORKLOG}.md`, `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`.
- Kararlar ve contract etkisi: none. Öneri (ADR gerekir, uygulanmadı): payload'a görüntü damgası eklemek kesin eşleştirme sağlar.
- Doğrulama: yukarıdaki tablolar; `test_detections.py` 5/5; `test_detection_path.py` 10/10; validatörler geçti.
- Çalıştırılmayanlar: radyo bağlantısı, ekran gecikmesi, sürüm adayında tekrar.
- Git teslimi: Branch `feature/ai-exp-ai-010-w08`; `develop`a PR (#37, #38 sonrasında). LOCAL_ONLY_NOT_SHARED, merge'e kadar.
- Handoff ve bağımlılıklar: Oğuzhan — aday commit kesinleşince bildirim.
- Açık riskler ve TBD: eşleştirme dolaylı; tek koşu.
- Sonraki adım: aday commit'te tekrar; W10 dondurma.

## 2026-11-26 15:30 +03 — AI-W08PROBE-001 — W08 tespit yolu ölçüm aracı (MVP I17 parçası)

- Kayıt durumu: COMPLETED (araç hazır; gerçek W08 ölçümü R11 Gateway bağlantısını bekliyor)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. Mustafa İlker Çınar, Oğuzhan'ı beklerken ölçüm aracını hazırlamayı önerdi; İlker "dediğini yapalım" dedi.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: `deadlines.pdf` AI W08 "AI çıktılarının ROS/Gateway/GCS dönüşümünü uçtan uca ölç" için ölçüm aracı; Gateway bağlanınca hemen ölçebilmek. Gateway'e dokunulmadı.
- Başlangıç durumu: `feature/ai-w09-report` (PR #37) üzerine.
- Ayrıntılı yapılanlar: (1) ROS ve MQTT mesajı ortak kimlik taşımadığı için içerik + sıra eşleştirmesi (Gateway yuvarlamasına tolerans). (2) İlk canlı deneme ~%5 sahte kayıp gösterdi; ham kayıtla teşhis: durağan sahnede 369 mesajda yalnız 8 farklı içerik, ROS dinlemesi MQTT'den geç başlayıp erken bitiyordu, köprü ROS mesajını ölçüm aracından önce alıp MQTT kopyası önce gelebiliyordu. Düzeltmeler: ROS boşaltma süresince de dinleniyor, pencere öncesi MQTT ayrı raporlanıyor, 200 ms negatif tolerans (sayılıyor). (3) Sim gerçek zamandan yavaş (0.48–0.60×) olduğu için görüntü yaşı ölçülen hız oranıyla gerçek saate çevrilen tahmin eklendi. (4) Tek komutlu koşu script'i; `BRIDGE=none` + `SIM_ARGS` gerçek Gateway için. (5) Rapor §4b ve "W09 için kalanlar".
- Değiştirilen/oluşturulan dosyalar: `ai/tools/{detection_path.py,test_detection_path.py,measure_detection_path.py,stand_in_detection_bridge.py,run_detection_path_check.sh}`, `docs/06_ai_perception/AI_METRICS_REPORT_W09.md`, `workspaces/ai_perception/{ACTIVE_TASK,WORKLOG}.md`, `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`. Repo dışı: `~/ika_data/tmp_w08/`, `~/ika_data/experiments/W08_detection_path/`; imaj `eclipse-mosquitto:2.0.18`.
- Kararlar ve contract etkisi: none.
- Doğrulama: 9/9 birim testi (sim imajı); canlı: durağan 379/379, dönüş 275/275, repo script'i 283/283; aktarılmayan 0, şema hatası 0. Validatörler geçti.
- Çalıştırılmayanlar: gerçek Gateway; Ground Station ekran gecikmesi (Zeynep).
- Git teslimi: Branch `feature/ai-w08-path-probe`; `develop`a PR (#37'den sonra). LOCAL_ONLY_NOT_SHARED, merge'e kadar.
- Handoff ve bağımlılıklar: Oğuzhan — R11 bağlanınca Gateway'i başlatan launch argümanı.
- Açık riskler ve TBD: Sim hızı laptop yüküne bağlı; uçtan uca gerçek saat tahmini değişken.
- Sonraki adım: R11 bağlantısı → gerçek W08 ölçümü.

## 2026-11-26 14:00 +03 — AI-W09REPORT-001 — W09 metrik raporu taslağı (MVP I17)

- Kayıt durumu: IN_PROGRESS (taslak hazır; aday commit ve W08 ölçümü bekleniyor)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker "başlayalım" dedi (I17) ve Oğuzhan'a mesaj metni istedi (sohbette verildi). Rapor Mustafa İlker Çınar.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: `deadlines.pdf` AI W09 "EXP_AI ve EXP_FUSION metriklerini sürüm adayıyla birlikte teslim et" için taslak; sunumun temeli.
- Başlangıç durumu: `feature/ai-r11-detections-mapping` (PR #36) üzerine; PR #35 merge edilmiş.
- Ayrıntılı yapılanlar: (1) 13 deneyin sonuç bölümleri okundu. (2) Rapor: çıktılar tablosu, model kartı/sürümler/ön sürüm, seçim–simülasyon–3B sahne–hareket bölümleri, ön kayıtlı hedef sayıları (EXP_AI_008 3/3, EXP_AI_009 4/4, EXP_FUSION_002 3/3, 003 20/21, 004 T1 7/8, T2 5 + 2 yeterli veri yok; F1 iki koşuda kaldı ve nedeni), köpek gözlemi, mühendislik kontrolleri, "gösterilmeyenler", W09 için kalanlar, kısa sunum tablosu. (3) Aday commit seçimi Oğuzhan'ın olduğu açıkça yazıldı.
- Değiştirilen/oluşturulan dosyalar: `docs/06_ai_perception/{AI_METRICS_REPORT_W09.md,README.md}`, `workspaces/ai_perception/{ACTIVE_TASK,WORKLOG}.md`, `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`.
- Kararlar ve contract etkisi: none.
- Doğrulama: sayılar kayıtlarla karşılaştırıldı; validatörler geçti.
- Çalıştırılmayanlar: aday commit'te yeniden koşu; W08 uçtan uca ölçüm.
- Git teslimi: Branch `feature/ai-w09-report`; `develop`a PR (#36'dan sonra). LOCAL_ONLY_NOT_SHARED, merge'e kadar.
- Handoff ve bağımlılıklar: Oğuzhan — aday commit ve R11 bağlantısı.
- Açık riskler ve TBD: W08 ölçümü R11 bağlantısının zamanına bağlı.
- Sonraki adım: Oğuzhan'ın incelemesi; W08 ölçüm aracı.

## 2026-11-26 13:00 +03 — AI-R11MAP-001 — R11 AI payı: tespit → MQTT çeviri fonksiyonu (MVP I16)

- Kayıt durumu: COMPLETED (PR Oğuzhan'ın incelemesinde)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker "başla" dedi (önerilen sıranın 5. maddesi, W08 kritik yolu). Tasarım, kod ve testler Mustafa İlker Çınar.
- Kişinin bu görevdeki rolü: owner (Gateway bağlantısının sahibi Oğuzhan)
- İstek ve kapsam: Oğuzhan'ın 2026-11-24 iş bölümü: saf çeviri fonksiyonu + birim testleri, `rover_gateway`'e PR; referans örnek paket, şema doğrulaması dahil.
- Başlangıç durumu: `feature/ai-bringup-followup` (PR #35) üzerine.
- Ayrıntılı yapılanlar: (1) Kalıp `ground_anomalies_data` gibi: fonksiyon yalnız `data` üretir; zarfı (`message_id`, `timestamp`, `rover_id`) Gateway'in `envelope()` ekler. (2) Mesajın taşımadığı girdiler (görüntü boyutu: `camera_info`; sürümler: `/perception_detector` salt-okunur parametreleri) parametre; sabit kodlama yok. (3) Kurallar: yanlış çerçeve, boyut veya sürüm yoksa `None`; boş dizi boş liste olarak gider (Zeynep'in "Şu an tespit yok" durumu); en yüksek skorlu hipotez; sınıfı boş, sonlu olmayan veya 0'a yuvarlanan kutu atılır; skor [0,1], merkez ≥ 0. (4) Mevcut `rover_gateway` dosyalarına dokunulmadı (çakışma yok).
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_gateway/{rover_gateway/detections.py,test/test_detections.py}`, `workspaces/ai_perception/{ACTIVE_TASK,WORKLOG}.md`, `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`.
- Kararlar ve contract etkisi: none (şema 1.0.0 yalnız okunur).
- Doğrulama: `test_detections.py` 5/5 (131/131 örnek payload birebir ve Gateway yükleyicisiyle şemaya uygun); `rover_gateway` tam paket 46/47, 47/47, 47/47 — kalan test Oğuzhan'ın (`test_anomaly_list_is_resent_during_a_survey_for_late_ground_stations`), tek başına 5/5, ara sıra. Validatörler geçti.
- Çalıştırılmayanlar: Gateway aboneliği ve Gazebo uçtan uca test (Rover Core).
- Git teslimi: Branch `feature/ai-r11-detections-mapping`; `develop`a PR (#35'ten sonra merge). LOCAL_ONLY_NOT_SHARED, merge'e kadar.
- Handoff ve bağımlılıklar: Oğuzhan — inceleme, Gateway bağlantısı, ara sıra kalan anomaly testi notu.
- Açık riskler ve TBD: Gateway'in hız sınırı ve camera_info aboneliği Oğuzhan'da.
- Sonraki adım: Oğuzhan bağlar; W08 uçtan uca ölçüm; I17 W09 raporu.

## 2026-11-26 12:00 +03 — AI-BRINGUP-001 — Oğuzhan'ın R11/R15 kararlarının AI tarafı: model ön sürümü, symlink düzeltmesi, bringup denemesi

- Kayıt durumu: COMPLETED
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker "oğuzhan ve zeynep yaptı galiba, kontrol et, sonra nasıl ilerleyelim" dedi; Mustafa İlker Çınar 1–5 sırasını ve GitHub'a yükleme onayını sordu; İlker "başla" dedi.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Oğuzhan'ın AI'dan beklediği işler (ön sürüm, README, `detections:=true` denemesi, `--symlink-install` kalıcı düzeltmesi) ve kayıt kapanışları. Rover Core dosyaları değiştirilmedi.
- Başlangıç durumu: `origin/develop` `694b17c` (Oğuzhan R11/R15 kararları; Zeynep PR #33, #34).
- Ayrıntılı yapılanlar: (1) Kontrol: Oğuzhan Release'i şartlı onayladı, sim imajına onnxruntime ve `sim.launch.py detections:=true` ekledi, R11 çevirisini AI'ya verdi, konum ADR'sini erteledi, `xhost` dokümanını düzeltti; Zeynep tespit paneli (2/3 doğrulama, "İşaret nesnesi", tanımsız sınıf) ve PLY 3B görünümü yaptı. (2) `ai-models-v1` pre-release: `develop` `694b17c`, iki ONNX, başlık "model dosyaları, yazılım sürümü değil", notlarda sha256 ve kurulum. (3) Boş köke `fetch_models.sh all`: 2/2 sha256 ok. (4) İki betiğe `sys.path.insert(0, dirname(abspath(__file__)))`. (5) Sim imajı yeniden derlendi. (6) Doğrulama: ai imajında symlink-install ile iki launch; sim imajında test kopyasında Oğuzhan'ın `perception_pythonpath()` geçici çözümü kapalıyken iki bringup testi. (7) Dokümanlar ve HANDOFF kapanışları; C2 DONE; plan: I13 BLOCKED (takım arkadaşı denemesi), I16 yeni (İlker onayı).
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_perception/scripts/{colorizer_node.py,detection_node.py}`, `ros2_ws/src/rover_perception/README.md`, `ai/models/README.md`, `ai/tools/{fetch_models.sh,demo_perception.sh}`, `workspaces/ai_perception/{ACTIVE_TASK,WORKLOG,HANDOFF}.md`, `workspaces/_shared/HANDOFF.md` (yalnız yanıt satırı), `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`. GitHub: Release `ai-models-v1`. Repo dışı: `~/ika_data/tmp_bringup/` (test kopyası), sim imajı `3364dccd86d3`.
- Kararlar ve contract etkisi: none.
- Doğrulama: yukarıdaki; `validate_repository.py`, `validate_person_history.py` geçti. Ek gözlem: `rover_gateway` tam test paketinde Oğuzhan'ın `test_anomaly_list_is_resent_during_a_survey_for_late_ground_stations` 3 tam koşunun 1'inde kaldı, tek başına 5/5 geçti (ara sıra; AI kodu ilgisiz) — I16 PR'ında Oğuzhan'a not.
- Çalıştırılmayanlar: takım arkadaşının makinesinde indirme/açılış.
- Git teslimi: Branch `feature/ai-bringup-followup`; `develop`a PR. LOCAL_ONLY_NOT_SHARED, merge'e kadar.
- Handoff ve bağımlılıklar: Oğuzhan — `perception_pythonpath()` kaldırılabilir.
- Açık riskler ve TBD: yok.
- Sonraki adım: I16 R11 çevirisi PR'ı.

## 2026-11-25 17:30 +03 — AI-TURNING-001 — Dönüşte ölçüm, yanlış alarmlar ve açık eksiklerin kapatılması (`EXP_FUSION_004`, MVP I15)

- Kayıt durumu: COMPLETED (I15 DONE; `develop` teslimi PR ile)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker: "dönüş testine başla ve şu ana kadar yaptıklarımızda başka eksikler de varsa onları da gider". Eksik listesi, tasarım, kod, kayıt ve düzeltmeler Mustafa İlker Çınar.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: (1) EXP_FUSION_003 W1-C1 açığı; (2) Mustafa İlker Çınar'ın bulduğu eksikler: yanlış alarm hiç ölçülmemişti, `rover_perception` testlerinde kök sebebi bilinmeyen ara sıra hata, 2026-11-04'ten kalma STATUS, rehberde I10 sonrası yok, yerel eski dallar.
- Başlangıç durumu: `origin/develop` `06ab6b1` (PR #31 dahil).
- Ayrıntılı yapılanlar: (1) Nesneler dönüş çemberinin etrafına (−153°, 45°, 90°) engel ve görüş hattı kontrolüyle; T1 40 s, T2 20 s; F1 eşiği hiçbir alarm sayısına bakılmadan yazıldı; ön kayıt `ca6ccca`. (2) Orkestratör `main(here)`; değerlendiriciye yanlış alarm sayımı (EXP_FUSION_003 sonuçları değişmedi). (3) Kayıt: T1 170 tarama/183 bulut, T2 76/75. (4) Sonradan inceleme: her alarmın kutusu görüntü kenarına (x=0/1280) değiyor, nesne merkezi 6–160 px dışarıda; tanım kenarda kesilen nesneyi eşleyemiyor. F1 "kaldı" bırakıldı, kural değiştirilmedi. (5) Test kararsızlığı: 10 tekrarlı koşuda ilk koşuda `test_detection_node[zeroshot]` `assert len(publishers) == 1` → 2; önceki parametrenin (finetuned) yok edilen düğümü DDS grafında kalıyor. Düzeltme: iki node testinde uç nokta sayısı 10 s'ye kadar tek olana dek bekleniyor; `finally`'de düğümler `destroy_node()` ile kapatılıyor. (6) STATUS (Hat I satırları), rehber (Adım 13–18, Ders 9 ve 10), MVP_PLAN I15 (İlker onayı). (7) Yerel eski dallar silindi (hepsi `develop`ta).
- Değiştirilen/oluşturulan dosyalar: `ai/experiments/EXP_FUSION_004/{README.md,scenario.yaml,run_exp.py,metrics.json,metrics_exp003_false_alarms.json}`, `ai/experiments/EXP_FUSION_003/run_exp.py`, `ai/eval/eval_perception_motion.py`, `ros2_ws/src/rover_perception/test/{test_detection_node.py,test_colorizer_node.py}`, `workspaces/ai_perception/{ACTIVE_TASK,STATUS,WORKLOG}.md`, `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG,OGRENME_REHBERI}.md`. Repo dışı: `~/ika_data/experiments/EXP_FUSION_004/`.
- Kararlar ve contract etkisi: none.
- Doğrulama: T1 (0.17 m/s, 0.46 rad/s): kişi 39 / çanta 43 uygun tarama, recall 1.000, destek 1.000, yatay hata medyan 0.131 / 0.158 m; kutu recall 0.995, bleed 0.032; yanlış alarm 5 (2.9/100) → F1 kaldı. T2 (0.35 m/s, 0.93 rad/s): kişi 13 / çanta 18 uygun tarama (yeterli veri yok), recall 1.000; destek 1.000; kutu 0.996; yanlış alarm 2 (2.6/100). EXP_FUSION_003 yanlış alarm: V0 0, V1 6, V2 4, W1 1. Testler 12 taze derlemede 33/33. Validatörler geçti.
- Çalıştırılmayanlar: kenarı dikkate alan yanlış alarm ölçüsü; bulanıklık (simde yok); gerçek donanım.
- Git teslimi: Branch `feature/ai-exp-fusion-004-turning`; `develop`a PR. LOCAL_ONLY_NOT_SHARED, merge'e kadar.
- Handoff ve bağımlılıklar: none.
- Açık riskler ve TBD: Test düzeltmesi kök sebebi gideriyor, ama tekrarsızlığın kesin kanıtı değil (12/12 temiz).
- Sonraki adım: W09 metrik raporu; Oğuzhan Release/bringup yanıtı; Zeynep C2.

## 2026-11-25 16:45 +03 — AI-MOTION-001 — Hareket halinde algılama, konum ve renklendirme (`EXP_FUSION_003`, MVP I14)

- Kayıt durumu: COMPLETED (I14 DONE; `develop` teslimi PR ile)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker "modeli daha iyi eğitmemiz gerekmiyor mu" diye sordu; Mustafa İlker Çınar önce modelin hareket halinde iyi olup olmadığını ölçmeyi önerdi; İlker "başla" dedi. Tasarım, kod, kayıt, değerlendirme Mustafa İlker Çınar.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Önceki tüm ölçümler statikti; tank hareket ederken tespit, tespit konumu ve renklendirmenin kalitesi. Yalnız ölçüm; kod yolu/topic/şema değişmedi.
- Başlangıç durumu: `origin/develop` `8e36c84` (PR #30 dahil).
- Ayrıntılı yapılanlar: (1) Dünya engelleri ve üretilmiş arazi nesneleri çıkarıldı; +x yönünde 9 m düz yolun |y| ≤ 1 m içinde engel olmadığı doğrulandı; nesneler yolun 1.1+ m yanına (ön durdurma bölgesi 0.49 m dışı). (2) Ön kayıt: 4 koşu ve D1/P1/P2/C1 hedefleri, `a2e65a3` 15:21 push. (3) Plan: I14 (İlker onayı), I13 BLOCKED (tek IN_PROGRESS kuralı). (4) Kayıt aracı düzeltmesi (gerçek poz en yakın damga, ≤ 30 ms), yeni renkli bulut kaydedici, orkestratör, değerlendirici. (5) Koşular ve değerlendirme. (6) W1-C1 başarısızlığı incelendi: tank sola döndü (yaw 26° → ~210°), kutu sağda (−28°) kaldı; 61 bulutun hiçbirinde kutu çevresinde nokta yok. Ön kayda göre "kaldı" yazıldı, yeniden koşulmadı.
- Değiştirilen/oluşturulan dosyalar: `ai/experiments/EXP_FUSION_003/{README.md,scenario.yaml,run_exp.py,metrics.json}`, `ai/tools/{record_detection_scans.py,record_colorized_clouds.py}`, `ai/eval/eval_perception_motion.py`, `workspaces/ai_perception/{ACTIVE_TASK,WORKLOG}.md`, `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`. Repo dışı: `~/ika_data/experiments/EXP_FUSION_003/`.
- Kararlar ve contract etkisi: none.
- Doğrulama: V0 (statik) recall 1.0/1.0, yatay 0.154/0.158 m, kutu 0.997. V1 0.27 m/s ve V2 0.54 m/s: kişi ve çanta recall 1.000, destek 1.000, yatay hata medyan 0.157–0.163 m / p95 ≤ 0.174 m, kutu recall 0.994/0.996, bleed 0.015. W1 0.46 rad/s: D1/P1/P2 geçti (3 + 10 uygun tarama), C1 kaldı (0 kutu noktası). Toplam 21 hedeften 20 geçti. `validate_repository.py`, `validate_person_history.py` geçti.
- Çalıştırılmayanlar: dönüşte renklendirme; hareket bulanıklığı/rolling shutter (simde yok); gerçek donanım; birden fazla tekrar.
- Git teslimi: Branch `feature/ai-exp-fusion-003-motion`; `develop`a PR. LOCAL_ONLY_NOT_SHARED, merge'e kadar.
- Handoff ve bağımlılıklar: none.
- Açık riskler ve TBD: Gerçek kamerada bulanıklık algılamayı düşürebilir; sim sonucu üst sınır.
- Sonraki adım: W09 raporu; isteğe bağlı EXP_FUSION_004; I12 kararı İlker'de.

## 2026-11-25 16:15 +03 — AI-MODELDIST-001 — Model dağıtımı ve takım arkadaşı çalıştırma yolu (MVP I13)

- Kayıt durumu: IN_PROGRESS (script ve doküman hazır; GitHub Release yüklemesi Oğuzhan onayını bekliyor)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker "projeyi herkes nasıl çalıştıracak, çözüm bulmamız lazım" dedi; seçenekler (Git, LFS, Drive, Release) anlatıldı; AskUserQuestion'da "Paylaşım hazırlığı (Önerilen)" seçti. Release'in repo sahibine sorulması önerildi.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: ONNX dosyalarını takımın doğrulanmış biçimde edinmesi ve algılamayı kendi makinesinde açması. Bringup entegrasyonu Oğuzhan'ın dosyaları, değiştirilmedi.
- Başlangıç durumu: `origin/develop` `5abb319` (PR #29 merge edilmiş).
- Ayrıntılı yapılanlar: (1) Seçenek değerlendirmesi: Git'e koymak GitHub 100 MB sınırına takılır (113 MB); Git LFS ücretsiz ~1 GB/ay indirme ~9 indirmede dolar; Drive sürüm/doğrulama vermez; GitHub Release (özel repo, pre-release) seçildi. (2) `ai/tools/fetch_models.sh`. (3) `ai/models/README.md` (kartlar tablosu, 4 sınıf sınırı ve köpek gözlemi, hareketin LiDAR'a bağlı olduğu, dosya edinme, başka makinede çalıştırma adımları). Not: `ai/models/*.yaml` test tarafından kart sayıldığı için dağıtım tablosu YAML yerine script içinde. (4) HANDOFF, MVP_PLAN I13, `rover_perception/README.md`.
- Değiştirilen/oluşturulan dosyalar: `ai/tools/fetch_models.sh`, `ai/models/README.md`, `ros2_ws/src/rover_perception/README.md`, `workspaces/ai_perception/{ACTIVE_TASK,WORKLOG,HANDOFF}.md`, `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`.
- Kararlar ve contract etkisi: none (yol/isimler mevcut launch varsayılanları).
- Doğrulama: 7 durum testi (bkz. workspace WORKLOG); `validate_repository.py`, `validate_person_history.py`.
- Çalıştırılmayanlar: Release'ten indirme; başka makinede açılış.
- Git teslimi: `feature/ai-i13-model-distribution`; `develop`a PR. LOCAL_ONLY_NOT_SHARED, merge'e kadar.
- Handoff ve bağımlılıklar: Oğuzhan — pre-release onayı ve bringup kararı.
- Açık riskler ve TBD: Release yüklenmeden takım `--from` (USB/klasör) kullanır.
- Sonraki adım: Oğuzhan onayı → yükleme; bir takım arkadaşının makinesinde deneme.

## 2026-11-25 15:30 +03 — AI-PROBE-001 — "Köpeği insan sanıyor mu?" canlı keşif koşusu ve Oğuzhan entegrasyon açığı

- Kayıt durumu: COMPLETED
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker sordu: "köpek ağaç kaya gibi şeyleri modelimiz insan olarak mı tanıyor ... oğuzhan kendi bilgisayarında çalıştırdığında bizim modelimiz çalışıyor mu ... oğuzhanın neyini beklememiz gerekiyor". Ölçüm, kayıtlar ve HANDOFF'lar Mustafa İlker Çınar.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Soruyu ölçümle cevaplamak; entegrasyon açığını Oğuzhan'a yazmak. Kod/contract değişikliği yok.
- Başlangıç durumu: `origin/develop` `ea1ff68` (PR #28 merge edilmiş).
- Ayrıntılı yapılanlar: (1) Fuel'de hayvan modeli arandı; `GoogleResearch/Dog` (CC-BY 4.0) 23 cm'lik taranmış peluş oyuncak, ×3 ölçekle (~0.7 m) mesh SDF'i olarak 3.5 m öne spawn edildi. (2) Headless sim + `model:=finetuned`; 30 s yalnız köpek: 228 mesaj, 228 `person`, maks skor 0.60. (3) Kontrol: kişi+çanta eklenince 20 s: 148 mesaj, `person` 148 (0.94), `backpack` 148 (0.90). Ağaç/kaya/kutu/duvar hiç tespit üretmedi. (4) `origin/develop` kontrolü: bringup algılamayı başlatmıyor, `onnxruntime` yalnız AI imajında, ONNX Git'te değil. (5) HANDOFF: Oğuzhan (entegrasyon kararı), Zeynep (`person` güvenilirliği bilgisi). (6) MVP_PLAN I12'ye gözlem notu.
- Değiştirilen/oluşturulan dosyalar: `workspaces/ai_perception/{ACTIVE_TASK (Hat I),WORKLOG,HANDOFF}.md`, `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`, `people/mustafa_ilker_cinar/sunum_gorselleri/5_oyuncak_kopek_person_yanilgisi.jpg`. Repo dışı: `~/ika_data/tmp_dogtest/{run.sh,count.py,*.jpg}`.
- Kararlar ve contract etkisi: none.
- Doğrulama: yukarıdaki canlı koşu (tek koşu, ön kayıtlı deney değil).
- Çalıştırılmayanlar: gerçekçi köpek/hayvan modeli, farklı mesafe/açı, zero-shot model ile karşılaştırma.
- Git teslimi: Branch `feature/ai-dog-probe-integration-handoff`; PR #29 ile `develop`ta (`5abb319`).
- Handoff ve bağımlılıklar: Oğuzhan — bringup/imaj/model dağıtımı kararı (R11/R15 öncesi); Zeynep — bilgi.
- Açık riskler ve TBD: Bilinmeyen dik nesneler `person` olarak raporlanabilir; operatör ekranında yanlış alarm.
- Sonraki adım: I12 kararı (İlker); Oğuzhan'ın entegrasyon seçimi; sürüş sırasında tespit testi.

## 2026-11-25 14:30 +03 — AI-GSSAMPLE-001 — Ground Station ortak örnek paketi (MVP I11, deadline W07 hazırlığı)

- Kayıt durumu: COMPLETED (I11 DONE; `develop` teslimi PR ile)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker AskUserQuestion ile "evet ekle ve başla" dedi (I11), PR #19 review'unun kendi hesabından gönderilmesine izin verdi ve hayvan sınıflarını ileride eklemek istediğini, hatırlatılmasını söyledi. Tasarım, kod, kayıt ve doğrulama Mustafa İlker Çınar.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: (1) PR #19 review'unu göndermek; (2) W07 için Zeynep'in Gazebo'suz kullanabileceği örnek paket; (3) hayvan sınıfı hatırlatması. Contract/şema değişikliği yok.
- Başlangıç durumu: `origin/develop` `3ef0e99` (#21, #22, #27 merge).
- Ayrıntılı yapılanlar: (1) PR #19: `gh pr review --request-changes` gönderildi; ancak İlker aynı metni 10:50'de zaten göndermişti — Mustafa İlker Çınar göndermeden önce mevcut review'ları kontrol etmedi, ikinci review'un gövdesi yalnız yeni 8. madde (çakışma notu) olacak şekilde düzenlendi (review 6056458776). (2) Plan: I11 (IN_PROGRESS -> DONE) ve I12 hayvan sınıfları (TODO, İlker kararıyla); kalıcı hatırlatma notu. (3) `ai/tools/ground_station_sample.py` (şema 1.0.0 payload, binary PLY yaz/oku), `export_ground_station_sample.py` (ROS'tan kayıt, birleşik harita voxel seyreltme, manifest), `record_ground_station_sample.sh` (headless sim + test nesneleri + nodlar; ilk 12 s nesnelere bakış, sonra 0.3 rad/s dönüş), `validate_ground_station_sample.py` (host; şema, sha256, PLY), `test_ground_station_sample.py`. (4) İlk kayıt reddedildi (dönüş baştan başladığı için 133 mesajın yalnız 14'ünde kişi; harita 8.3 MB); senaryo ve seyreltme (10 cm) düzeltilip yeniden kaydedildi. (5) Paket README (format notu, Zeynep'ten istenen geri bildirim), `preview_map.jpg`; Zeynep/Oğuzhan HANDOFF.
- Değiştirilen/oluşturulan dosyalar: `ai/tools/{ground_station_sample.py,export_ground_station_sample.py,record_ground_station_sample.sh,validate_ground_station_sample.py,test_ground_station_sample.py}`, `ai/samples/ground_station_v0.1/{README.md,manifest.json,detections.jsonl,detections_index.csv,colorized_scan.ply,colorized_map.ply,preview_map.jpg}`, `workspaces/ai_perception/{ACTIVE_TASK (Hat I),STATUS,WORKLOG,HANDOFF}.md`, `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`. Repo dışı: Mustafa İlker Çınar kalıcı notu `animal-classes-reminder`.
- Kararlar ve contract etkisi: none. Payload'larda `timestamp` = alım anı UTC; simülasyon damgası `detections_index.csv`'de (manifest'te belirtildi).
- Doğrulama: `validate_ground_station_sample.py`: 131 payload şemaya uygun (sınıflar person 72, backpack 62, truck 1), sha256 eşleşiyor, PLY 29 888 / 116 946 nokta; birim testleri konteynerde 3 geçti + 1 atlandı (jsonschema yok), host'ta 4/4; `validate_person_history.py`, `validate_repository.py` geçti. Tek `truck` (0.51) gerçek yanlış alarm, iki kayıtta da dönüş sırasında görüldü; README'de belirtildi.
- Çalıştırılmayanlar: Zeynep'in UI'ında gösterim, 3B aktarım protokolü, gerçek sensör verisi.
- Git teslimi: Branch `feature/ai-i11-ground-station-sample`; `develop`a PR. LOCAL_ONLY_NOT_SHARED, merge'e kadar. Önceki görevler entegre: #21 `2c75c33`, #22, #27 `3ef0e99`.
- Handoff ve bağımlılıklar: Zeynep (örnek paket geri bildirimi + C2), Oğuzhan (R11/R15 bilgi), Baran (PR #19 review).
- Açık riskler ve TBD: Dönüş sırasında tekrarlanan `truck` yanlış alarmı ileride ölçülmeli; 3B aktarım biçimi TBD.
- Sonraki adım: Zeynep geri bildirimi ve C2; W08 uçtan uca ölçüm; I12 kararı İlker'de.

## 2026-11-25 14:00 +03 — AI-REVIEW-002 — Baran'ın PR #19'u (B3, `EXP_GROUND_001`) incelemesi ve yeniden üretimi

- Kayıt durumu: COMPLETED (inceleme metni hazır; GitHub'a İlker gönderecek)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker "bugün baya ilerlememiz gerekiyor" dedi; önerilen sırada Baran'ın PR #19 incelemesi vardı.
- Kişinin bu görevdeki rolü: reviewer
- İstek ve kapsam: PR #19 (`feature/ai-ground-anomaly-baseline`) incelemesi; Baran'ın dosyaları değiştirilmedi.
- Başlangıç durumu: PR #19 açık, review yok.
- Ayrıntılı yapılanlar: (1) PR branch'i geçici worktree'de; raw veri `~/ika_data/datasets/ground_anomaly_dataset_v0.1/raw` 44/44 checksum eşleşti. (2) `eval_ground_anomaly_baseline.py --split all` commit edilen val/test metriklerini birebir üretti (yalnız `evaluated_at` ve klasör adı farklı). (3) Bulgular: `background_mineralized_pocket` hedef sayılıyor (nuisance sayılsa test precision ≈ 0.864, val ≈ 0.842); mükerrer kümeler FP sayılmıyor (test 66 küme / 43 hedef; sayılsa precision 0.652); parametre seçim yöntemi ve kabul kriterlerinin ne zaman yazıldığı belirtilmemiş; val kalibrasyonu 0.9474 < 0.95; val bozuk okuma oranı 0/0 için 1.0 yazılmış; veri yolu repo içi `data/raw` (IKA_DATA_ROOT değil); kümeleme modülü B4 için paylaşılan modüle taşınabilir. (4) Worktree silindi.
- Değiştirilen/oluşturulan dosyalar: `people/mustafa_ilker_cinar/AI_WORKLOG.md`. Repo dışı: inceleme metni (scratchpad).
- Kararlar ve contract etkisi: none.
- Doğrulama: yukarıdaki yeniden üretim ve hesaplar.
- Çalıştırılmayanlar: Baran'ın makinesinde koşu; parametre duyarlılık taraması.
- Git teslimi: Bu kayıt `feature/ai-i10-detection-localization` (PR #27) ile. LOCAL_ONLY_NOT_SHARED, merge'e kadar.
- Handoff ve bağımlılıklar: Baran — PR #19 review maddeleri (İlker gönderir).
- Açık riskler ve TBD: Mineral cebi kararı #11'den beri açık.
- Sonraki adım: İlker review'u gönderir; Baran düzeltir; onay.

## 2026-11-25 13:40 +03 — AI-LOCALIZE-001 — Tespit–LiDAR tutarlılığı ve 3B konum (`EXP_FUSION_002`, MVP I10, deadline W05)

- Kayıt durumu: COMPLETED (I10 DONE; `develop` teslimi PR ile, #21 ve #22'den sonra)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker takvimi sordu (W05, yazılıma 6 hafta), "senin dediğin sıradan devam edelim ... biraz geciktik bugün baya ilerlememiz gerekiyor" dedi; önerilen sıra PR'lar -> rehber -> W05 idi. Tasarım, kod, ölçüm ve kayıtlar Mustafa İlker Çınar.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: `deadlines.pdf` AI W05 "renkli bulut ve görsel tespiti aynı 3B sahnede tutarlılık açısından ölç". Yalnız ölçüm; yeni topic/şema yok.
- Başlangıç durumu: Branch `feature/ai-i10-detection-localization`, `feature/ai-learning-guide` (`e8f5aaa`, PR #22) üzerine; o da `origin/develop` (R13 dilim 1'e kadar) ile merge edilmiş.
- Ayrıntılı yapılanlar: (1) Plan revizyonu I10 (İlker onayı plan satırında). (2) Senaryo konumları terrain özellikleri ve keep-clear engellerine karşı hesapla kontrol edildi (≥ 1.4 m açıklık, görüş hattı açık). (3) Yöntem ve T1–T3 hedefleri kayıttan önce commit ve push (`8dbf114`, 13:29). (4) `rover_perception/localize.py`: kutu %25 küçültülür, renklendiriciyle aynı örtülme testi, en yakın yüzey penceresi (5. persentil + 1.0 m), medyan konum, kameradan yatay mesafe; 3 birim testi. (5) `ai/tools/record_detection_scans.py` (tarama + en yakın tespit + TF + sim gerçek pozu). (6) `ai/experiments/EXP_FUSION_002/run_exp.py` (headless sim + `model:=finetuned`, 5 düzen: spawn -> 30 tarama -> remove). (7) `ai/eval/eval_detection_localization.py` (gerçek konum `base_link`'e, izdüşümle eşleme, hata ve işaretli sapma). (8) Konum yayını için ADR/şema önerisi HANDOFF (Oğuzhan, Zeynep). (9) C2 HANDOFF'u güncel `model_version`, `dataset_version` ve 0.40 eşiğiyle yenilendi.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_perception/{rover_perception/localize.py,test/test_localize.py,CMakeLists.txt}`, `ai/tools/record_detection_scans.py`, `ai/eval/eval_detection_localization.py`, `ai/experiments/EXP_FUSION_002/{README.md,scenario.yaml,run_exp.py,metrics.json}`, `workspaces/ai_perception/{ACTIVE_TASK (Hat I),STATUS,WORKLOG,HANDOFF}.md`, `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`. Repo dışı: `~/ika_data/experiments/EXP_FUSION_002/C1…C5` (158 kayıt).
- Kararlar ve contract etkisi: none; konum yayınlanmıyor (öneri HANDOFF'ta, ADR gerekir).
- Doğrulama: `colcon test` 33/0/0. Kayıt: C1 30, C2 30, C3 32, C4 33, C5 33 tarama (toplu yazma nedeniyle 30'u aşanlar dahil, seçim yok); atlanan: 50 ms içinde tespit yok 29, TF 3. Değerlendirme: 283 eşleşen tespit, 0 kaçırma, 0 eşleşmeyen; T1 destek %100 (gerekli ≥ %90), T2 yatay hata medyan 0.154 m / p95 0.175 m (gerekli ≤ 0.30 / ≤ 0.60), T3 mesafe hatası medyan 0.151 m (≤ 0.30) — üçü geçti. İşaretli mesafe sapması medyan −0.151 m, 283 değerin hepsi negatif (ön yüzey; gerçek referans model orijini). `validate_person_history.py`, `validate_repository.py` geçti.
- Çalıştırılmayanlar: sürüş sırasında ölçüm, örtülme, araç sınıfları (referans anlamlı değil), gerçek kalibrasyon hatası, Jetson.
- Git teslimi: Branch `feature/ai-i10-detection-localization` (`8dbf114` + sonuç commit'i); `develop`a PR. LOCAL_ONLY_NOT_SHARED, PR merge'üne kadar.
- Handoff ve bağımlılıklar: Oğuzhan + Zeynep — tespit konumu önerisi; Zeynep — C2 sınıf listesi (güncellendi).
- Açık riskler ve TBD: Üç PR üst üste (#21 -> #22 -> bu); sırayla merge gerekir. Simde kusursuz TF; gerçek kalibrasyonda hata büyür.
- Sonraki adım: İlker #21, #22 ve bu PR'ı merge eder; Zeynep'e C2 mesajı; Baran PR #19 incelemesi.

## 2026-11-25 — AI-LEARN-001 (ek 4) — Rehber ders formatında yeniden yazıldı; branch güncel develop ile doğrulandı

- Kayıt durumu: COMPLETED (aynı PR #22)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker 2026-11-12'de rehberin daha açıklayıcı, biraz daha kısa ve ders gibi anlatılmasını istedi; 2026-11-25'te "senin dediğin sıradan devam edelim" dedi.
- Kişinin bu görevdeki rolü: owner (öğrenen)
- İstek ve kapsam: `OGRENME_REHBERI.md`'nin yeniden düzenlenmesi; güncel `develop` ile tutarlılık.
- Başlangıç durumu: `feature/ai-learning-guide` (`41b216b`); `origin/develop` R7, R8 ve R13 dilimleriyle ilerlemişti.
- Ayrıntılı yapılanlar: (1) 2026-11-12: `origin/develop` branch'e merge edildi (çakışma yok, `3bec7f6`); `rover_perception` `colcon test` 29/0/0; `demo_perception.sh start` güncel kodla çalıştı (12 s'de 51 mesaj, hepsinde `person` + `backpack`); `/cmd_vel` ile rover 0.81 m ilerleyip durdu; `rover_vehicle` ön engel kapısı (`front_obstacle_blocked`) görüldü. (2) 2026-11-25: Rehber 10 ders + 3 ek olarak yeniden yazıldı (1020 -> 783 satır; bir önceki sürümde "~590" yazılmıştı, düzeltildi); her derste amaç, "Akılda kalsın" özeti ve kendini sınama soruları; eskimiş bilgiler güncellendi (Oğuzhan R6–R8 DONE, R13 sürüyor; ön engel kapısı; W05 takvim durumu; PR #21/#22 açık).
- Değiştirilen/oluşturulan dosyalar: `people/mustafa_ilker_cinar/{OGRENME_REHBERI,AI_WORKLOG}.md`.
- Kararlar ve contract etkisi: none. Ek: `demo_perception.sh` artık ROS çalışma alanını repo dışında (`$IKA_DATA_ROOT/demo_ws`) derliyor; repo içi `ros2_ws/{build,install,log}` `validate_repository.py`'yi bozuyordu (Git'te yok sayılan dosyaları da tarıyor).
- Doğrulama: Yukarıdaki test ve demo koşuları; yeni demo derleme yeriyle `start` (3 node + Gazebo GUI + RViz) ve `stop`; repo temiz; `validate_repository.py` exit 0; `validate_person_history.py` geçti.
- Çalıştırılmayanlar: `drive` etkileşimli klavye testi (yerine `/cmd_vel` yayını ile hareket doğrulandı).
- Git teslimi: `feature/ai-learning-guide` (PR #22, #21 üzerine). LOCAL_ONLY_NOT_SHARED, merge'e kadar.
- Handoff ve bağımlılıklar: None yeni.
- Açık riskler ve TBD: PR #21 ve #22 2026-11-07'den beri açık; I6 `develop`ta değil.
- Sonraki adım: İlker #21 ve #22'yi merge eder; W05 renkli bulut–tespit tutarlılığı (EXP_FUSION_002).

## 2026-11-07 — AI-LEARN-001 (ek 3) — Rehberde "Senin rolün ve kararların", eksik görevler ve PR #11 açık işi

- Kayıt durumu: COMPLETED (aynı PR #22)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker şimdiye kadar yapılanların ve kendisinin ne yaptığının rehberde olup olmadığını sordu.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Rehberin kişisel günlükteki 21 kayıtla karşılaştırılması; eksiklerin eklenmesi.
- Başlangıç durumu: `feature/ai-learning-guide` (`8f56c05`).
- Ayrıntılı yapılanlar: (1) Rehber 7. bölüm 21 günlük kaydıyla karşılaştırıldı; eksikler: AI-PLAN-001, AI-PLAN-002, AI-LEARN-001 ve İlker'in kendi rolü. (2) Yeni 7.0: İlker'in eliyle yaptıkları (I0 kurulumu, bütün PR'ları açıp merge etmesi — GitHub `mergedBy` ile doğrulandı —, PR #11 review'u) ve tarih sıralı kararları ("İşi yapan" satırlarından). (3) Planlama işleri ve AI-LEARN-001 alt başlıkları. (4) Bulgu: PR #11 İlker'in CHANGES_REQUESTED review'u açıkken Baran tarafından merge edildi; `background_mineralized_pocket` metrik rolü ve PR şablonu yapılmadı (`origin/develop` kontrol edildi) -> rehber 12. bölüm ve Baran'a HANDOFF. (5) Sunum Q&A "senin payın" cevabı Mustafa İlker Çınar kullanımını açıkça içerecek şekilde düzeltildi; okulun AI kullanım kuralının kontrolü önerildi.
- Değiştirilen/oluşturulan dosyalar: `people/mustafa_ilker_cinar/{OGRENME_REHBERI,AI_WORKLOG}.md`, `workspaces/ai_perception/HANDOFF.md`.
- Kararlar ve contract etkisi: none.
- Doğrulama: `gh pr view` ile 17 PR'ın yazarı ve merge eden kişi; `gh api .../pulls/11/reviews`; `git grep mineralized origin/develop`; validator'lar geçti.
- Çalıştırılmayanlar: Baran ile iletişim (HANDOFF İlker'in ileteceği bilgi).
- Git teslimi: `feature/ai-learning-guide` (PR #22). LOCAL_ONLY_NOT_SHARED, merge'e kadar.
- Handoff ve bağımlılıklar: Baran — `background_mineralized_pocket` metrik rolü.
- Açık riskler ve TBD: None yeni.
- Sonraki adım: İlker rehberi okur; PR #21 ve #22 merge.

## 2026-11-07 — AI-LEARN-001 (ek 2) — "Algılama neden var" ve hocaya sunum hazırlığı

- Kayıt durumu: COMPLETED (aynı PR #22)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker "İKA neden insanı takip edecek" diye sordu; açıklamanın rehbere eklenmesini ve haftaya hocaya yapılacak sunum için AI tarafında ne anlatması gerektiğinin yazılmasını istedi.
- Kişinin bu görevdeki rolü: owner (sunum yapacak)
- İstek ve kapsam: Rehbere kavramsal açıklama + sunum rehberi; sunum görselleri. Yeni ölçüm yok; tüm sayılar mevcut EXP kayıtlarından.
- Başlangıç durumu: `feature/ai-learning-guide` (`2c73b39`, PR #22).
- Ayrıntılı yapılanlar: (1) Rehber 1. bölüm: görsel algılamanın amacı (durumsal farkındalık, `SYSTEM_ARCHITECTURE.md`), sınıf rolleri, rover'ın algılamaya göre hareket etmediği, renklendirmenin amacı, testlerin neyi kontrol ettiği. (2) Yeni 13. bölüm: ana mesaj, 9 slaytlık akış ve söylenecekler, canlı demo ve yedek video planı, görsel listesi, olası soru-cevaplar, kaçınılacak iddialar; bölüm numaraları ve içindekiler güncellendi. (3) `sunum_gorselleri/`: eski ve yeni model aynı Gazebo karesi (EXP_AI_009 canlı örnekleri), `dataset_v0.2` model önizlemesi, renkli bulut görünümü (EXP_FUSION_001), EXP_AI_008 sonuç grafiği (`exp_ai_003` ortamındaki matplotlib 3.10.9 ile).
- Değiştirilen/oluşturulan dosyalar: `people/mustafa_ilker_cinar/{OGRENME_REHBERI,AI_WORKLOG}.md`, `people/mustafa_ilker_cinar/sunum_gorselleri/{1_eski_vs_yeni_model_gazebo.jpg,2_dataset_v02_gazebo_modelleri.jpg,3_renkli_lidar_bulutu.jpg,4_sonuc_grafigi.png}`.
- Kararlar ve contract etkisi: none.
- Doğrulama: Sunumdaki sayılar EXP_AI_001/002/003/007/008/009 ve EXP_FUSION_001 kayıtlarıyla karşılaştırıldı; görseller açılıp kontrol edildi; `validate_repository.py`, `validate_person_history.py` geçti.
- Çalıştırılmayanlar: Sunum süresi bilinmiyor (akış 8–10 dk varsayımıyla); ekran kaydı alınmadı; demo başka bilgisayarda denenmedi.
- Git teslimi: `feature/ai-learning-guide` (PR #22). LOCAL_ONLY_NOT_SHARED, merge'e kadar.
- Handoff ve bağımlılıklar: None.
- Açık riskler ve TBD: Canlı demo laptop ve NVIDIA'ya bağlı; yedek video önerildi.
- Sonraki adım: İlker sunumdan önce demoyu dener ve kayıt alır; PR #21 ve #22 merge.

## 2026-11-07 — AI-LEARN-001 (ek) — Demo script'ine `start zeroshot` ve `drive`

- Kayıt durumu: COMPLETED (aynı PR #22)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker kendi yaptıklarını Gazebo'da adım adım nasıl test edeceğini sordu.
- Kişinin bu görevdeki rolü: owner (öğrenen)
- İstek ve kapsam: Adım adım test anlatımı; karşılaştırma ve sürüşü tek komuta indirmek.
- Başlangıç durumu: Bilgisayar yeniden başlamıştı (çekirdek 7.0.0-42); demo kapalıydı.
- Ayrıntılı yapılanlar: Yeniden başlatma sonrası `demo_perception.sh start` baştan sona doğrulandı (Gazebo GUI ve RViz NVIDIA'da). Script'e `start [finetuned|zeroshot]` ve `drive` eklendi; rehber güncellendi.
- Değiştirilen/oluşturulan dosyalar: `ai/tools/demo_perception.sh`, `people/mustafa_ilker_cinar/{OGRENME_REHBERI,AI_WORKLOG}.md`.
- Kararlar ve contract etkisi: none.
- Doğrulama: `start zeroshot` -> `model_version` `rfdetr-nano-coco-zeroshot-onnx-fp32-v0.1`, eşik 0.5; 15 s sayım: 60 mesaj, yalnız `person` 60, `backpack` 0. Önceki `start` (fine-tune) yeniden başlatma sonrası da çalıştı.
- Çalıştırılmayanlar: `drive` (etkileşimli klavye gerektirir; komut kontrol listesindekiyle aynı).
- Git teslimi: `feature/ai-learning-guide` (PR #22). LOCAL_ONLY_NOT_SHARED, merge'e kadar.
- Handoff ve bağımlılıklar: None.
- Açık riskler ve TBD: None yeni.
- Sonraki adım: İlker adımları kendisi uygular; PR #21 ve #22 merge.

## 2026-11-07 12:20 +03 — AI-LEARN-001 — Öğrenme rehberi ve Gazebo algılama demosu

- Kayıt durumu: COMPLETED (`develop` teslimi PR ile, #21'den sonra)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker projede baştan bugüne neler yapıldığını, parçaları, ortamları, ne yapılacağını anlatan ve "her şeyi öğreneceği" bir dosya ile Gazebo'da yapılanları kendi gözüyle görmenin yolunu istedi; ardından Gazebo kullanmayı da öğrenmek istediğini yazdı.
- Kişinin bu görevdeki rolü: owner (öğrenen)
- İstek ve kapsam: Kanonik dokümanlara dayalı Türkçe öğrenme rehberi; çalıştığı doğrulanmış Gazebo + algılama + renklendirme demosu. Contract/model/dataset değişikliği yok.
- Başlangıç durumu: Branch `feature/ai-learning-guide`, PR #21 (`c0f4104`) üzerine.
- Ayrıntılı yapılanlar: (1) Kaynaklar okundu: `CURRENT_HARDWARE_STATE.md`, `inventory.md`, `TURAN_SENSOR_AND_GNSS_DESIGN.md`, `TURAN_PRODUCT_ARCHITECTURE.md`, `SYSTEM_ARCHITECTURE.md`, `MINE_AWARE_AREA_SURVEY.md`, `registry.yaml`, `SIM_MANUAL_CHECKLIST.md`, `DOCKER_AND_DEVCONTAINER.md`, Oğuzhan ve Baran planları, `deadlines.pdf`. (2) `OGRENME_REHBERI.md`: 14 bölüm (proje, ekip, mimari, sözleşme, parçalar ve durum kelimeleri, laptop, Docker/ROS 2/Gazebo/Git, adım adım Gazebo + RViz kullanımı ve alıştırmalar, sorun giderme, I0–I9 ve I6 kronolojisi, AI kavramları, dosya haritası, kurallar, takvim, açık işler, öğrenme yol haritası, sözlük). (3) Demo araçları: `ai/tools/demo_perception.sh start|stop`, `ai/tools/detection_viewer.py` (yalnız abone olur, yayın yapmaz), `ai/tools/spawn_test_objects.sh` (çalışan dünyaya test-only insan/çanta/kırmızı kutu), `ros2_ws/src/rover_perception/rviz/perception_demo.rviz` (CMake ile kurulur). (4) Yerel `docker/docker-compose.override.yml` (Git dışı): sim için PRIME değişkenleri, ai için ekran. (5) Bulgu: repo çalışma alanında `--symlink-install` ile `sim.launch.py` çalışmıyor (iki Rover Core script'i Git'te izinsiz); kendi oluşturduğum bozuk `ros2_ws/{build,install,log}` silinip düz `colcon build` yapıldı; `xhost +SI:` büyük harfle reddediliyor, `+si:` çalışıyor. İkisi Oğuzhan'a HANDOFF.
- Değiştirilen/oluşturulan dosyalar: `people/mustafa_ilker_cinar/{OGRENME_REHBERI,PROFILE,AI_WORKLOG}.md`, `ai/tools/{demo_perception.sh,detection_viewer.py,spawn_test_objects.sh}`, `ros2_ws/src/rover_perception/{rviz/perception_demo.rviz,CMakeLists.txt}`, `workspaces/ai_perception/{ACTIVE_TASK (Hat I),WORKLOG,HANDOFF}.md`. Git dışı: `docker/docker-compose.override.yml`, `ros2_ws/{build,install,log}` (yeniden oluşturuldu), `~/ika_data/demo_screen*.jpg`.
- Kararlar ve contract etkisi: none. Demo araçları yeni topic yayınlamaz; test nesneleri yalnız çalışan simülasyonda.
- Doğrulama: Gazebo GUI NVIDIA'da çizildi (`nvidia-smi`: `ign gazebo gui`, `ign gazebo server`); ekran görüntüsünde "IKA detections" penceresinde `person` ve `backpack` kutuları, RViz'de renkli noktalar; `demo_perception.sh start` baştan sona çalıştı (5/5, üç node süreci ayakta); `validate_person_history.py`, `validate_repository.py` geçti.
- Çalıştırılmayanlar: teleop klavye sürüşü bu oturumda denenmedi (komut ekip kontrol listesinden); `demo_perception.sh` başka bir makinede denenmedi; rehberdeki Gazebo fare kısayolları elle tek tek doğrulanmadı.
- Git teslimi: Branch `feature/ai-learning-guide` (#21 üzerine); `develop`a PR. LOCAL_ONLY_NOT_SHARED, PR merge'üne kadar.
- Handoff ve bağımlılıklar: Oğuzhan — sim dokümanındaki `--symlink-install`/izin ve `xhost` komutu.
- Açık riskler ve TBD: Demo İlker'in laptopuna özel override'a dayanır; rehber kanonik dosyaların yerine geçmez.
- Sonraki adım: PR #21 ve bu PR merge; İlker'in onayıyla C2 ve W05 (renkli bulut–tespit tutarlılığı).

## 2026-11-07 11:55 +03 — AI-COLORIZE-001 — Ön kamera RGB–LiDAR renklendirme (`EXP_FUSION_001`, MVP I6)

- Kayıt durumu: COMPLETED (I6 DONE; `develop` teslimi PR ile)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker çıktı düzenini seçti ("Yalnız renkli noktalar"), gerekçeyi sorup "devam senin dediğin gibi" ile onayladı; bir mesajı yanlışlıkla gönderdiğini belirtip "kaldığın yerden devam" dedi. Tasarım, kod, ölçüm ve kayıtlar Mustafa İlker Çınar.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: MVP I6: `/perception/lidar/colorized_points` üretimi, açık geçersiz-girdi politikası, simülasyonda `EXP_FUSION_001`. Fiziksel kalibrasyon kapsam dışı (TBD).
- Başlangıç durumu: `origin/develop` `930d6e1` (#18 `320c102`, #20 `930d6e1` merge; I8/I9 DONE).
- Ayrıntılı yapılanlar: (1) HANDOFF: contract alanları tanımlamadığı için düzen (yalnız renkli noktalar, `x,y,z,rgb`, geçersizse yayın yok) Zeynep/Oğuzhan'a itiraz penceresiyle iletildi. (2) `rover_perception/colorize.py`: camera_info doğrulama, pinhole + OpenCV bozulma, hücre bazlı örtülme, renk örnekleme, numpy ile PointCloud2 okuma/yazma. (3) `scripts/colorizer_node.py` (`perception_colorizer`): contract'tan topic/frame/QoS, en yeni tarama + worker, TF zinciri lidar(t_scan)->map->kamera(t_image), sebep bazlı sayaçlar, temiz Ctrl+C. (4) Launch/config, CMake, `tf2_ros` bağımlılığı. (5) Testler: 10 birim, 1 ROS (sentetik kamera/bulut/TF; renk, frame, alan, QoS, 500 ms politika). İlk ROS test hatası test düzeneğindeydi (`spin_once` callback açlığı), düzeltildi. (6) `ai/eval/eval_colorization.py`: zaman farkı, kapsama, referans hedef (recall, taşma, piksel uzaklığı), dış kalibrasyon hassasiyeti. Hedef metriği iki kez düzeltildi (iç hacim seçimi LiDAR yüzey noktalarını dışlıyordu; zemin bandı ve kenar payı metriği anlamsızlaştırıyordu). (7) Gazebo: test-only kırmızı kutu `create` servisiyle (dünya dosyası değişmedi); kayıt script'inin iki executor hatası (oturum içi yardımcı) düzeltildi. (8) Test süreleri soğuk açılış için uzatıldı (detection 90 s, colorizer 60 s).
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_perception/{CMakeLists.txt,package.xml,README.md,config/colorizer_node.yaml,launch/colorized_points.launch.py,rover_perception/colorize.py,scripts/colorizer_node.py,test/test_colorize.py,test/test_colorizer_node.py,test/test_detection_node.py}`, `ai/eval/eval_colorization.py`, `ai/experiments/EXP_FUSION_001/{README.md,metrics_sim_static.json,colorized_scan_view.jpg}`, `workspaces/ai_perception/{ACTIVE_TASK (Hat I),STATUS,WORKLOG,HANDOFF}.md`, `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`. Repo dışı: `~/ika_data/experiments/EXP_FUSION_001/` (42 kayıt, node logları), `~/ika_data/test_runs/`.
- Kararlar ve contract etkisi: Topic adı/tipi/frame/QoS contract'tan, değişmedi; alan düzeni contract'ta tanımsız olduğundan karar + HANDOFF (ADR gerekip gerekmediği Oğuzhan'da). Plan: I6 DONE, Current MVP C2 (sonraki plan İlker ile).
- Doğrulama: Gazebo canlı ~10 dk: tek yayıncı, `PointCloud2`, `map`, BEST_EFFORT/KEEP_LAST 5, `x,y,z,rgb`, ~32 bin nokta/tarama; 4050 taramada 2992 yayın, 1057 "50 ms içinde kare yok", 148 ms/tarama; Ctrl+C temiz. EXP_FUSION_001 (42 tarama): zaman farkı ort. 15.5 ms (en çok 40); kapsama taramanın %59.8'i, görüntüye düşenlerin %98.2'si; kırmızı kutu recall 0.993, piksel uzaklığı ort. 0.009 / en çok 2 px; 1° yaw: 0.971 / 14 px; 2°: 0.945 / 25 px; 5 cm: 0.972 / 13 px; zemin taşması taban %5.7. `colcon test` 29 test: tekrarlı ve taze konteyner koşuları 0 hata; ancak ~20 koşunun 4'ünde (kod değişikliği sonrası ilk koşular) 1–2 hata, tekrarlanamadı, mesaj yakalanamadı; süre uzatmasından sonra da bir kez görüldü, kök sebep bilinmiyor. `validate_person_history.py`, `validate_repository.py` geçti.
- Çalıştırılmayanlar: sürüş sırasında ölçüm, farklı mesafelerde hedef, fiziksel kamera/LiDAR/kalibrasyon, Ground Station gösterimi, Jetson.
- Git teslimi: Branch `feature/ai-i6-colorized-points`; `develop`a PR. LOCAL_ONLY_NOT_SHARED, PR merge'üne kadar. Önceki görevler entegre: I8 #18 `320c102`, I9 #20 `930d6e1`.
- Handoff ve bağımlılıklar: Zeynep + Oğuzhan — renkli nokta alan düzeni (yeni HANDOFF).
- Açık riskler ve TBD: aralıklı test hatası (kök sebep bilinmiyor; sonuçlar artık `~/ika_data/test_runs/` altına kaydediliyor); ilk canlı koşuda bir kez node çöküşü (traceback alınamadı, tekrarlanmadı); CPU'da 148 ms/tarama; kenarlarda renk taşması; fiziksel kalibrasyon hedefi <1°/5 cm olmalı.
- Sonraki adım: PR merge; Zeynep/Oğuzhan yanıtı; W05 için renkli bulut–tespit tutarlılığı ve sürüş sırasında ölçüm; aralıklı test hatasının izlenmesi.

## 2026-11-07 11:20 +03 — AI-DEPLOY-001 — Fine-tune modelinin `/perception/detections` node'una dağıtımı (`EXP_AI_009`, MVP I9)

- Kayıt durumu: COMPLETED (I9 DONE; `develop` teslimi PR ile, #18'den sonra)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker "18 de conflict var sonrasında da senin dediğin gibi devam edelim" ile I9 önerisini onayladı. Çakışma çözümü, tasarım, kod, ölçüm ve kayıtlar Mustafa İlker Çınar.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: (1) PR #18 çakışmasını çözmek; (2) EXP_AI_008 adayını contract değiştirmeden node'a almak, eski modele geri dönüş yolu korunarak.
- Başlangıç durumu: `origin/develop` `90ec6a8` (Baran PR #11 merge edildi); branch PR #18 üzerine.
- Ayrıntılı yapılanlar: (1) PR #18 çakışması: `workspaces/ai_perception/STATUS.md` (Baran'ın yapılandırılmış sürümü temel alındı, I8 eklendi, "PR #11 merge" maddesi çıkarıldı) — merge commit `0108b8f`. (2) Plan revizyonu I9 ve EXP_AI_009 kuralları ölçümden önce commit/push (`5b79947`). (3) Fine-tune checkpoint ONNX export (opset 17, `labels [1,300,5]`). (4) Logit indeksi eşlemesi iki hipotezle tüm v0.2 test üzerinde ölçüldü: 0-tabanlı AP 0.6803 (= PyTorch 0.6808), 1-tabanlı 0.0623. (5) `rover_perception/model_card.py` + `ai/models/` (zero-shot ve fine-tune kartları); `eval_rfdetr_onnx.py --model-card/--torch-weights`. (6) Node: `classes_file`, `expected_model_sha256`, `model_version_label`, `dataset_version_label` parametreleri yerine `model_card_file`; eşik varsayılanı karttan; launch `model:=finetuned|zeroshot`, `model_path:=`, `model_card:=`; CMake kartları kurar. (7) Testler: node ROS testi iki kartla parametrize; `test_model_card.py`. (8) Gazebo canlı: test-only insan ve sırt çantası `create` servisiyle eklendi (dünya dosyası değişmedi). (9) Gateway HANDOFF'una "değerler karttan, sabit kodlanmamalı" notu.
- Değiştirilen/oluşturulan dosyalar: `ai/models/{rfdetr-nano-coco-zeroshot-onnx-fp32-v0.1,rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2}.yaml`, `ai/eval/eval_rfdetr_onnx.py`, `ros2_ws/src/rover_perception/{CMakeLists.txt,README.md,config/detection_node.yaml,launch/detections.launch.py,rover_perception/model_card.py,scripts/detection_node.py,test/test_detection_node.py,test/test_model_card.py}`, `ai/experiments/EXP_AI_009/{README.md,metrics_*.json}`, `workspaces/ai_perception/{ACTIVE_TASK (Hat I),STATUS,WORKLOG,HANDOFF}.md`, `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`. Repo dışı: `~/ika_data/experiments/EXP_AI_009/` (ONNX 113 MB, tespitler, canlı örnekler).
- Kararlar ve contract etkisi: Varsayılan görsel model fine-tune (`rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2`, `dataset_v0.2+dataset_v0.1`, eşik 0.40); zero-shot geri dönüş. Topic/tip/frame/QoS ve MQTT değişmedi; Gateway'in okuduğu parametre değerleri değişti (HANDOFF notu).
- Doğrulama: Eşdeğerlik: v0.2 test AP ONNX 0.6803 / PyTorch 0.6808; 385/385 güvenli tespit eşleşti (min IoU 0.9999). Eşik: ortalama val F1 0.826 @0.40 vs 0.811 @0.5. Test @0.40: v0.2 micro 0.833/0.833/0.833, backpack R 0.918; v0.1 micro F1 0.742 (zero-shot @0.5: 0.724). `colcon test` 16/0/0; 6 koşunun birinde `test_detection_node` tek hata, tekrarlanamadı, mesaj alınamadı (şüphe: ilk açılışta 30 s alım süresi). Gazebo canlı 60 s fine-tune: 436 mesaj, 436 karede insan (0.949) + sırt çantası (0.924), başka sınıf yok, yaş 161 ms; zero-shot 30 s: 208 karede insan, sırt çantası 0; Ctrl+C temiz 326 ms. `validate_person_history.py`, `validate_repository.py` geçti.
- Çalıştırılmayanlar: Jetson/TensorRT, fiziksel kamera, Gateway/MQTT uçtan uca, sürüş sırasında canlı test, ikinci seed.
- Git teslimi: Branch `feature/ai-i9-finetune-deploy` (#18 üzerine; `5b79947` + sonuç commit'i); `develop`a PR. LOCAL_ONLY_NOT_SHARED, PR merge'üne kadar.
- Handoff ve bağımlılıklar: Oğuzhan — Gateway sürüm meta verisi HANDOFF'u güncellendi (değerler değişti).
- Açık riskler ve TBD: tekrarlanamayan test hatası; canlı sahne tek düzen; eşik seçiminde küçük iyimser yanlılık (val'de eğitim havuzu modelleri).
- Sonraki adım: I6 RGB–LiDAR renklendirme (W04).

## 2026-11-07 10:30 +03 — AI-FINETUNE-002 — `dataset_v0.2` ile fine-tune (`EXP_AI_008`, MVP I8)

- Kayıt durumu: COMPLETED (I8 DONE; `develop` teslimi PR ile)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker 2026-11-05'te "senin dediğin sırada devam edelim" ile önerilen sırayı (fine-tune + I6) onayladı, 2026-11-07'de "devam edelim kaldığımız yerden" dedi ve I6 çıktı kararını AskUserQuestion ile verdi ("Yalnız renkli noktalar"). Kriter tasarımı, kod, eğitim, değerlendirme ve kayıtlar Mustafa İlker Çınar.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: EXP_AI_007'de görülen backpack/SUV açığı için `dataset_v0.2` ile fine-tune; fotoğraf alanında unutmayı önlemek için v0.1 alt kümesi. Node değişikliği kapsam dışı.
- Başlangıç durumu: `origin/develop` `e37a442` (#16 `b956634`, #17 `e37a442` merge; I5 DONE).
- Ayrıntılı yapılanlar: (1) Plan revizyonu: I8 eklendi, I6'dan önce (tek IN_PROGRESS kuralı nedeniyle); İlker onayı plan revizyon satırında. (2) Kabul kriterleri ve eğitim girdisi eğitimden önce `EXP_AI_008/README.md` + `mix.yaml` olarak commit ve push edildi (`a9bc0b8`, 2026-11-05 18:21) — EXP_AI_004'teki "kriter sonradan yazıldı" hatası tekrarlanmadı. (3) `export_rfdetr_mix.py`: dataset'lerin split'lerinden tohumlu alt kümelerle RF-DETR düzeni, id yeniden numaralama, kategori uyum kontrolü, `mix_manifest.json`. `train_rfdetr.py --layout`. (4) 2026-11-05 başlatma oturum kapanınca checkpoint üretmeden kesildi; 2026-11-07'de aynı komutla yeniden başlatıldı (27 dk, 2697 MB). (5) Aynı `exp_ai_003` ortamında fine-tune ve zero-shot kontrol, v0.2 test ve v0.1 test; 0.5 eşiğinde P/R. (6) Karar: fine-tune aday; dağıtım ayrı görev.
- Değiştirilen/oluşturulan dosyalar: `ai/datasets/tools/export_rfdetr_mix.py`, `ai/train/train_rfdetr.py`, `ai/experiments/EXP_AI_008/{README.md,mix.yaml,mix_manifest.json,run_config.json,val_curve.json,metrics_rfdetr-nano-{ft,zs}_v0.{1,2}_test.json,metrics_operating_point_{ft,zs}_v0.{1,2}_test.json}`, `workspaces/ai_perception/{ACTIVE_TASK (Hat I),STATUS,WORKLOG}.md`, `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`. Repo dışı: `~/ika_data/experiments/EXP_AI_008/` (checkpoint `1b21e3a6…`, mix düzeni, log), `~/ika_data/experiments/EXP_AI_008_{ft,zs}_dataset_v0.{1,2}/`.
- Kararlar ve contract etkisi: Fine-tune checkpoint mevcut görsel model adayı; node ve `model_version` değişmedi. I6 çıktı kararı (yalnız renkli noktalar, `x,y,z,rgb`) plana yazıldı; contract'ta alan tanımı yoktu, HANDOFF I6 başında. Contract değişmedi.
- Doğrulama: Val eğrisi epoch 5 en iyi (0.612). Kriterler: v0.2 test AP 0.6071→0.6808 (+0.074, gerekli +0.03), backpack AP 0.3916→0.7123 (+0.321, gerekli +0.10), v0.1 test AP 0.4044→0.3908 (−0.014, sınır −0.02). 0.5 eşiği v0.2: backpack R 0.18→0.90, person R 0.78→0.85, truck P 0.97→0.67, car P 0.97→0.87; v0.1 micro F1 0.724→0.717. Zero-shot kontrol önceki sonuçları tekrarladı. `validate_person_history.py`, `validate_repository.py` geçti.
- Çalıştırılmayanlar: fine-tune ONNX export ve eşdeğerlik, node sınıf eşlemesi, val'de yeni eşik, ikinci seed/hiperparametre taraması, Jetson, gerçek görüntü.
- Git teslimi: Branch `feature/ai-i8-finetune-v0.2` (`a9bc0b8` + sonuç commit'i); `develop`a PR. LOCAL_ONLY_NOT_SHARED, PR merge'üne kadar. Önceki görevler entegre: `AI-OPPOINT-001` #16 `b956634`, `AI-DATASET-002` #17 `e37a442`.
- Handoff ve bağımlılıklar: None.
- Açık riskler ve TBD: Simde araç precision düşüşü (az model); v0.1'de −0.014 sınıra yakın; tek seed; skor kalibrasyonu değişti (eşik yeniden seçilmeli).
- Sonraki adım: I6 RGB–LiDAR renklendirme; İlker onaylarsa fine-tune dağıtım görevi.

## 2026-11-04 23:00 +03 — AI-DATASET-002 — `dataset_v0.2` Gazebo render ve `EXP_AI_007` (MVP I5 ikinci dilim)

- Kayıt durumu: COMPLETED (I5 DONE; `develop` teslimi PR ile, #16'dan sonra)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker "haydı başla" dedi ve iki tasarım kararını AskUserQuestion ile verdi: aynı 4 sınıf; train/val/test ~1500 kare. Tasarım, kod, render, ölçüm ve kayıtlar Mustafa İlker Çınar. İlker ayrıca Baran'ın AI'sının "PR #11 merge'e hazır" mesajının kontrolünü istedi (sonuç aşağıda).
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: I5 ikinci kabul kriteri: sentetik/sim görüntü `dataset_v0.2`, sim-to-real sınırı; mevcut modelin bu veride ölçümü ve saha benzeri eşik. Fine-tune yok (karar İlker'de).
- Başlangıç durumu: Branch `feature/ai-i5-dataset-v0.2`, PR #16 head `d659a27` üzerine (PR #16 CI'ı GitHub Actions arızası nedeniyle kuyrukta).
- Ayrıntılı yapılanlar: (1) Fizibilite: `ika-dev-sim`'de Fortress `boundingbox_camera` + Label sistemi ve Fuel erişimi doğrulandı; spike sahnesinde Gazebo kutuları piksel düzeyinde doğru, mevcut model render edilmiş insanı 0.89 ile buldu. (2) Fuel lisans taraması: CC0/CC-BY-4.0 modeller, sürüm sabitli; animasyonlu aktör modelleri (Male visitor, MaleVisitorPhone) dışarıda. (3) `build_sim_dataset.py`: kanonik `ika_survey_field.sdf` değiştirilmeden kopyalanır (yalnız güneş yönü chunk başına), kamera optiği `sensor_models.yaml` + sim montaj 0.52 m, nesneler ağaç/çalı/engel dışına, test havuzu görülmemiş modeller, Gazebo 2D görünür kutular, sahne başına tohum; `assemble` v0.1 validator formatında. (4) Önizleme: 19 model kontrol; Hatchback red/blue Hatchback ile aynı render (renk uygulanmıyor) -> test havuzuna sızıntı olacağı için çıkarıldı. (5) İlk render 0 truck kutusu üretti (araçlar açıklığa sığmadı, sessizce atlanıyordu): örnekleme simülasyonuyla ayar; kamera açıklık merkezine ±100°, araçlarda küçük kayalar yok sayılır, sınıf ağırlıkları 0.35/0.25/0.3/0.1; yerleşemeyen nesneler `unplaced` olarak kaydediliyor; ilk render `raw_discarded_render1` olarak kenara alındı (silinmedi). Bir `set_pose_vector` zaman aşımı (1/1500) için 3 deneme eklendi. (6) EXP_AI_007: val/test AP, eşik val'de seçildi. (7) Baran'ın PR #11 iddiası kontrol edildi: #13 merge ve yerel doğrulama doğru; "merge'e hazır" yanlış (CONFLICTING, `background_mineralized_pocket` kararı yazılmamış, PR şablonu boş); İlker'e Baran için mesaj verildi.
- Değiştirilen/oluşturulan dosyalar: `ai/datasets/tools/build_sim_dataset.py`, `ai/datasets/dataset_v0.2/{README.md,build_config.yaml,metadata/{classes.yaml,licenses.md,provenance.csv,stats.yaml,checksums.sha256},splits/{train,val,test}.txt}`, `ai/experiments/EXP_AI_007/{README.md,metrics_rfdetr-nano-onnx-cpu_{val,test}.json,metrics_operating_point_{val,test}.json}`, `workspaces/ai_perception/{ACTIVE_TASK (Hat I),STATUS,WORKLOG}.md`, `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`. Repo dışı: `~/ika_data/datasets/dataset_v0.2/` (154 MB görüntü, sahne kayıtları, preview), `~/ika_data/fuel_cache/`, `~/ika_data/experiments/EXP_AI_007/`.
- Kararlar ve contract etkisi: Sınıflar/id'ler v0.1 ile aynı (Gateway/Yer İstasyonu etkilenmez); `score_threshold` 0.5 kaldı (val F1 0.753 vs en iyi 0.754 @0.35). Contract etkisi yok. Kanonik dünya değiştirilmedi; sha256 `stats.yaml`'da.
- Doğrulama: `validate_dataset.py ai/datasets/dataset_v0.2 --with-data --check-images` geçti (train 1000 / val 200 / test 300, 1503 checksum); v0.1 validator da geçti. Kutular: train 952/635/397/260, val 211/108/91/40, test 277/170/149/61 (person/car/truck/backpack). EXP_AI_007: val AP 0.492, test AP 0.608 (v0.1 test 0.404); 0.5'te test micro P 0.980 / R 0.683; backpack recall val 0.05, test 0.18; SUV sık sık truck. `validate_person_history.py`, `validate_repository.py` geçti.
- Çalıştırılmayanlar: v0.2 ile fine-tune, mesafe bazlı recall, canlı node ile v0.2 sahneleri, gerçek kamera, Jetson.
- Git teslimi: Branch `feature/ai-i5-dataset-v0.2` (#16 üzerine); `develop`a PR. LOCAL_ONLY_NOT_SHARED, PR merge'üne kadar.
- Handoff ve bağımlılıklar: None. (Baran'a PR #11 mesajını İlker iletecek.)
- Açık riskler ve TBD: Az model (araçlarda 2+1/2+2) -> sınıf sonuçları modele bağlı; görüntüler GPU/sürücüye göre bit-identik değil; sim-to-real sınırı README'de. Backpack zero-shot neredeyse görülmüyor.
- Sonraki adım: I6 RGB–LiDAR renklendirme (W04); İlker onayıyla v0.2 (+v0.1) train ile fine-tune (EXP_AI_008).

## 2026-11-04 22:20 +03 — AI-OPPOINT-001 — Eşik değerinde precision/recall (`EXP_AI_006`)

- Kayıt durumu: COMPLETED (`develop` teslimi PR ile)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker "devam" dedi ve deadline'a göre durumu sordu; `deadlines.pdf` AI W02'deki precision/recall maddesinin eşik değerinde karşılanmadığını Mustafa İlker Çınar tespit etti ve ölçtü.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Deadline durum değerlendirmesi; W02 açığını kapatmak için node'un `score_threshold` (0.5) değerinde sınıf bazında precision/recall. Model çalıştırılmadı, kayıtlı EXP_AI_004 tespitleri kullanıldı.
- Başlangıç durumu: `origin/develop` `92dfec5` (PR #15 merge; I5 ilk dilim entegre).
- Ayrıntılı yapılanlar: (1) Deadline karşılaştırması: AI W01 (dataset_v0.1) ve W03 (vision_msgs Fake/Gazebo yayını) karşılandı, W03 bir hafta erken; W02'de AP/AR vardı ama eşik değerinde P/R yoktu; W04 (16–22 Kas) renklendirme prototipi I6. (2) `ai/eval/operating_point.py`: IoU 0.5 greedy eşleme, crowd bölgeleri yok sayılır. (3) İlk koşuda sınıf kimliği hatası: script COCO kaynak id'lerini kullanıyordu, kayıtlı JSON dataset id'lerini kullanıyor; truck/backpack 0 ve car yanlış göründü; düzeltildi ve yeniden koşuldu. (4) `EXP_AI_006` kaydı ve node README'sinde eşik açıklaması.
- Değiştirilen/oluşturulan dosyalar: `ai/eval/operating_point.py`, `ai/experiments/EXP_AI_006/{README.md,metrics_operating_point_test.json}`, `ros2_ws/src/rover_perception/README.md`, `workspaces/ai_perception/{ACTIVE_TASK (Hat I),STATUS,WORKLOG}.md`, `people/mustafa_ilker_cinar/AI_WORKLOG.md`.
- Kararlar ve contract etkisi: `score_threshold` varsayılanı 0.5 olarak kaldı (internet fotoğrafı alanı, sahaya aktarılamaz; tespitler güvenlik zincirinde değil; saha benzeri eşik dataset_v0.2'de seçilecek). Contract etkisi yok.
- Doğrulama: `ika-dev-ai` içinde `operating_point.py` (girdi GT sha256 `0fefcee2…`, tespit sha256 `06a6bb3a…`): 0.5'te person P 0.945/R 0.630, car 0.870/0.506, truck 0.781/0.383, backpack 0.789/0.234, micro 0.929/0.593/F1 0.724; F1 en yüksek 0.35 (0.757). `validate_repository.py` geçti; `validate_person_history.py` PR kanıtında.
- Çalıştırılmayanlar: sim/saha görüntüsünde eşik, güven aralıkları, boyut kırılımı.
- Git teslimi: Branch `feature/ai-operating-point`; `develop`a PR. LOCAL_ONLY_NOT_SHARED, PR merge'üne kadar. Önceki görev `AI-SIMLIVE-001` PR #15 ile `92dfec5`te entegre (önceki kayıttaki LOCAL_ONLY notu kapanır).
- Handoff ve bağımlılıklar: None.
- Açık riskler ve TBD: 0.5'te recall 0.59 (backpack 0.23); alan farkı nedeniyle saha recall'u bilinmiyor.
- Sonraki adım: I5 ikinci dilim `dataset_v0.2`.

## 2026-11-04 21:50 +03 — AI-SIMLIVE-001 — Gazebo canlı test ve en yeni kare politikası (MVP I5 ilk dilim)

- Kayıt durumu: COMPLETED (I5 ilk dilim; `develop` teslimi PR ile)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker PR #12/#14'ü merge etti ve "devam edelim" dedi; kod, ölçümler ve kayıtlar Mustafa İlker Çınar. PR #12'nin GitHub'da eski commit'te takılı kalması Mustafa İlker Çınar tarafından feature branch'e `develop` merge edilip push'lanarak çözüldü (`1bcbf9e`).
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: I5'in ilk kabul kriteri: Gazebo ön kamerası -> `/perception/detections`; I4'te görülen kuyruk sorunu için bayat kare politikası. `dataset_v0.2` bu görevin dışında (sonraki görev). Simülasyon paketleri değiştirilmedi.
- Başlangıç durumu: `origin/develop` `329fd6a` (I3 #12 `3160473`, I4 #14 `329fd6a` entegre); oturum ortasında `26ba4de` (ROS contract 1.4.0, Oğuzhan R6) branch'e merge edildi; kamera/detections girdileri değişmedi.
- Ayrıntılı yapılanlar: (1) `rover_perception/latest_frame.py`: tek yuvalı tampon; callback yalnız en yeni kareyi saklar, worker thread çıkarım yapar, işlenmeden üzerine yazılan kare sayılır. (2) Periyodik log: işlenen, düşen bayat kare, ortalama işlem süresi ve görüntü yaşı. (3) Kapanış hataları: Ctrl+C node'a iki kez ulaşıyor (süreç grubu + launch iletimi) ve I4 node'u `destroy_node` içinde `KeyboardInterrupt` ile ölüyordu; temizlikte ikinci SIGINT yok sayılıyor. İlk sürümdeki worker'ın kapanışta boşta dönmesi (join 5 s) ve bağlam kapandıktan sonra uçuştaki publish hatası düzeltildi. (4) Sim imajı `ika-dev-sim` (`50cc5dcf9667`) build edildi; `rover_bringup sim.launch.py headless:=true` GPU render ile çalıştı (RTF 0.93). (5) `EXP_AI_005` kaydı: canlı Gazebo + 15 Hz replay I4/I5 karşılaştırması.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_perception/{CMakeLists.txt,README.md,rover_perception/latest_frame.py,scripts/detection_node.py,test/test_latest_frame.py}`, `ai/experiments/EXP_AI_005/{README.md,metrics_gazebo_live.json,metrics_replay_15hz.json}`, `workspaces/ai_perception/{ACTIVE_TASK (Hat I),STATUS,WORKLOG}.md`, `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`. Repo dışı: `~/ika_data/experiments/EXP_AI_005/gazebo_live/` (summary + 6 örnek kare).
- Kararlar ve contract etkisi: none. Topic/tip/frame/QoS aynı; en yeni kare politikası node içi davranış.
- Doğrulama: `ika-dev-ai`: `colcon build` + `colcon test` 10 test / 0 hata / 0 atlanan. Gazebo 60 s (`use_sim_time:=true`): `ros2 topic info -v` tek yayıncı `perception_detector`, RELIABLE/VOLATILE/KEEP_LAST 10; `model_version`/`dataset_version` okunuyor; 427 tespit mesajı (7.1 Hz), frame `camera_front_optical_frame`, işlem 132.9 ms, 85/586 kare düştü, görüntü yaşı 170/224 ms (ort./p95, sim saati), 0 tespit. SIGINT süreç grubuna: "finished cleanly", 334 ms. 15 Hz replay (sim kapalı, I4/I5 dönüşümlü ×2): yaş 407/416 -> 136/137 ms; çıkış 11.1/10.5 -> 10.0/9.8 Hz. `validate_person_history.py` ve `validate_repository.py` PR kanıtında.
- Çalıştırılmayanlar: hedef sınıflı nesne içeren sim sahnesi (recall), rover sürüşü sırasında test, Gateway, GPU/TensorRT çıkarım, Jetson, fiziksel kamera.
- Git teslimi: Branch `feature/ai-i5-gazebo-live`; kod commit `0a8a678` + kayıt commit'i; `develop`a PR. LOCAL_ONLY_NOT_SHARED, PR merge'üne kadar. Önceki görevlerin entegrasyonu doğrulandı: I3 PR #12 `3160473`, I4 PR #14 `329fd6a` (önceki kayıtlardaki LOCAL_ONLY_NOT_SHARED notları bununla kapanır; 16:39 kaydındaki "önce #11" merge sırası uygulanmadı, #11 Baran'ın #13 düzeltmelerini beklediği için #12/#14 önce girdi).
- Handoff ve bağımlılıklar: Yeni handoff yok. Açık olanlar sürüyor (Gateway sürüm meta verisi, imaj setuptools; Baran PR #11/#13).
- Açık riskler ve TBD: Kanonik sahne hedef sınıf içermiyor, tespit kalitesi simde ölçülmedi; CPU çıkarım Gazebo ile CPU paylaşınca ~133 ms; score_threshold ölçülmüş çalışma noktası değil.
- Sonraki adım: I5 ikinci dilim `dataset_v0.2` (sentetik/sim görüntü, sim-to-real sınırı).

## 2026-11-04 17:05 +03 — AI-DETNODE-001 — `/perception/detections` ROS 2 node (MVP I4)

- Kayıt durumu: COMPLETED (I4; `develop` teslimi PR ile, #12'den sonra)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker "mimari boşluk için önerini uygula" ve "devam et" dedi; tasarım, kod, testler ve kayıtlar Mustafa İlker Çınar.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: MVP I4: ön kamera görüntüsünden contract'a uygun `/perception/detections` yayınlayan node; sürüm meta verisi için önerilen yolun node tarafını uygulamak. Gateway değişikliği yok (Oğuzhan'ın alanı).
- Başlangıç durumu: Branch PR #12 (`feature/ai-i3-onnx`, `6318d65`) üzerine `feature/ai-i4-detections-node`; `rover_perception` yalnız iskeletti.
- Ayrıntılı yapılanlar: (1) Ortak `rover_perception/rfdetr_onnx.py` (ön/son işlem + onnxruntime sarmalayıcı); `ai/eval/eval_rfdetr_onnx.py` bu modüle geçirildi, EXP_AI_004 tespitleri byte-identical (sha256 `06a6bb3a…`). (2) `scripts/detection_node.py`: topic/frame/QoS kurulu `compatibility` kopyalarından çalışma anında; `classes.yaml` sınıf eşlemesi; skor ≥ 0.5 (yazılım başlangıç değeri), en çok 100 tespit; header görüntüden; salt-okunur `model_version`, `dataset_version`, `model_sha256`; beklenen model sha256 uyuşmazlığında başlamaz; MQTT yok, motor komutu yok. (3) Launch, config, CMake (modül script yanına kuruluyor; setuptools'suz), package.xml. (4) Testler: 3 birim + 1 süreç-içi ROS testi (gerçek ONNX + dataset görseli; veri yoksa gerekçeli atlama). (5) İmaj bulgusu: torch'un getirdiği setuptools 84 ile Jammy packaging 21.3 `ament_python_install_package` build'ini kırıyor; 79.0.1 ve 59.6.0 geçici container'da denendi; ekip imajı değiştirilmedi, HANDOFF açıldı. (6) Gateway sürüm meta verisi için Oğuzhan'a HANDOFF. (7) Yan gözlem: Docker Hub taban imaj yine yeni digest (`d9bcf2e6…`), digest sabitleme önerisini destekliyor.
- Değiştirilen/oluşturulan dosyalar: `ros2_ws/src/rover_perception/{CMakeLists.txt,package.xml,README.md,rover_perception/__init__.py,rover_perception/rfdetr_onnx.py,scripts/detection_node.py,launch/detections.launch.py,config/detection_node.yaml,test/test_rfdetr_onnx.py,test/test_detection_node.py}`, `ai/eval/eval_rfdetr_onnx.py`, `workspaces/ai_perception/{ACTIVE_TASK (Hat I),STATUS,HANDOFF,WORKLOG}.md`, `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`.
- Kararlar ve contract etkisi: Topic/tip/frame/QoS değişmedi. Sürüm meta verisi için salt-okunur ROS parametresi önerisi (yeni topic/mesaj yok); Gateway tarafı ve ADR ihtiyacı Oğuzhan'ın kararı.
- Doğrulama: `ika-dev-ai` Humble: `colcon build` + `colcon test` 6 test / 0 hata / 0 atlanan. `ros2 launch rover_perception detections.launch.py` + 1280x720 replay @15 Hz (358 kare): `ros2 topic info -v` tek yayıncı `perception_detector`, RELIABLE/VOLATILE/KEEP_LAST 10; `ros2 param get` sürüm parametreleri doğru; örnek mesaj `person` 0.92, frame `camera_front_optical_frame`; çıkış ~8.6 Hz, işlem 84–96 ms/kare (CPU ORT). Repository validator'ları geçti (PR kanıtında).
- Çalıştırılmayanlar: Gazebo canlı kamera (I5), Gateway entegrasyonu, GPU/TensorRT, Jetson, bayat kare atlama.
- Git teslimi: Branch `feature/ai-i4-detections-node` (PR #12 üzerine); `develop`a PR. LOCAL_ONLY_NOT_SHARED, PR'lar merge edilene kadar.
- Handoff ve bağımlılıklar: Oğuzhan -> Gateway sürüm meta verisi yolu; Oğuzhan/Baran -> imaj setuptools sorunu.
- Açık riskler ve TBD: CPU'da 15 Hz'e yetişmiyor (kareler kuyrukta bekleyebilir); score_threshold ölçülmüş bir çalışma noktası değil; imajdaki setuptools/packaging çatışması.
- Sonraki adım: I5: Gazebo (Oğuzhan R3) kamerasıyla canlı test ve bayat kare politikası.

## 2026-11-04 16:51 +03 — AI-GROUND-001 (review fixes) — Baran'ın PR #11'i için düzeltme PR'ı

- Kayıt durumu: COMPLETED (öneri PR'ı; kabul Baran'da)
- İnsan sahibi: Mustafa İlker Çınar (bu katkının talep sahibi). Görevin (`AI-GROUND-001`, MVP B1) sahibi Baran Azabağaoğlu'dur; bu kayıt Baran'ın işini İlker'e mal etmez.
- İşi yapan: Mustafa İlker Çınar, İlker'in "sen düzeltebilir misin" talebiyle.
- Kişinin bu görevdeki rolü: contributor / reviewer
- İstek ve kapsam: PR #11 review'unda bulunan sorunları düzeltmek; Baran'ın branch'ine doğrudan yazmadan, onun branch'ine öneri PR'ı olarak sunmak. Semantik karar (`background_mineralized_pocket`) Baran'a bırakıldı.
- Başlangıç durumu: PR #11 head `4289c5d` (Baran/AI IDE); tanım ile üretim uyuşmazlıkları vardı.
- Ayrıntılı yapılanlar: `build_ground_anomaly_dataset.py` artık bütün parametreleri `build_config.yaml`'dan, hedef kataloğunu `metadata/target_types.yaml`'dan, montaj orijinini `config/simulation/sandbox_dimensions.yaml`'dan (0.48, 0, 0.02) okuyor; kullanılmayan elle yazılmış YAML ayrıştırıcı kaldırıldı (PyYAML). Hata semantiği R3 ile aynı yapıldı (dropout = okuma yayınlanmaz, false spike +0.8, degraded kalite 0.30). Hedef `z_m = -depth_m`. `provenance.csv` LF satır sonu; `stats.yaml` zaman damgası sabit tanım tarihi. `build_config.yaml` tek kaynak olarak güncellendi (R3 hizalı sensör varsayılanları, mount kaynağı). README sayıları/model açıklaması ve lisans ifadesi güncellendi. Veri yeniden üretildi: 22 senaryo, 225,726 okuma, 98 hedef.
- Değiştirilen/oluşturulan dosyalar: `ai/datasets/tools/build_ground_anomaly_dataset.py`, `ai/datasets/ground_anomaly_dataset_v0.1/{build_config.yaml,README.md,metadata/checksums.sha256,metadata/provenance.csv,metadata/stats.yaml,metadata/licenses.md}`, `people/mustafa_ilker_cinar/AI_WORKLOG.md`. Baran'ın workspace kayıtlarına ve kişisel günlüğüne dokunulmadı.
- Kararlar ve contract etkisi: none (contract değişmedi). Dataset içeriği değişti; v0.1 henüz merge edilmediği için yeni sürüm gerekmiyor (Baran onaylarsa).
- Doğrulama: `ika-dev-ai` (Python 3.10) içinde iki bağımsız yeniden üretim byte-identical (checksums/provenance/stats); repo metadata ile eşleşti; `validate_ground_dataset.py --data-dir` geçti (SHA-256 dahil); test split health: OK 97,150 / DEGRADED 2,004; `validate_repository.py` geçti.
- Çalıştırılmayanlar: Baran'ın makinesinde tekrar; `EXP_GROUND_*` metrikleri; Gazebo R3 ile karşılaştırma.
- Git teslimi: Branch `feature/ai-ground-anomaly-dataset-review-fixes` (base Baran'ın `4289c5d`), PR hedefi `feature/ai-ground-anomaly-dataset` (develop değil). LOCAL_ONLY_NOT_SHARED; Baran kabul edip PR #11 `develop`a girince paylaşılmış olur.
- Handoff ve bağımlılıklar: Baran -> öneri PR'ını incele/kabul et; `background_mineralized_pocket` metrik kararı; PR #11 açıklamasını doldur.
- Açık riskler ve TBD: Baran farklı değer seçmek isteyebilir (config değerleri onun yazdığı değerler korundu); HEALTH_FAULT v0.1'de üretilmiyor.
- Sonraki adım: Baran öneri PR'ını değerlendirir; İlker PR #11'e review gönderir.

## 2026-11-04 16:39 +03 — AI-PLAN-002 — MVP plan revizyonu (renklendirme) ve PR #11 review taslağı

- Kayıt durumu: COMPLETED
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker plan revizyonunu açıkça onayladı ("onaylıyorum") ve önerilen merge sırasını kabul etti; review metnini Mustafa İlker Çınar hazırladı, GitHub'a İlker gönderecek.
- Kişinin bu görevdeki rolü: owner (plan), reviewer (PR #11)
- İstek ve kapsam: Onaylı MVP plan revizyonunu uygulamak; Baran'ın PR #11'i için review hazırlamak; merge sırasını açıklamak.
- Başlangıç durumu: Branch `feature/ai-i3-onnx` (`f3ef2d7`, PR #12 açık); PR #11 (Baran, `AI-GROUND-001`) açık.
- Ayrıntılı yapılanlar: (1) MVP plan: yeni I6 minimum ön kamera RGB–LiDAR renklendirme (`/perception/lidar/colorized_points`, `EXP_FUSION_001`), Jetson I6 -> I7 (kapı: raporlanan Orin NX doğrulanmalı), I5 bağımlılığında R3 DONE, C1 DONE, I3 satırında `EXP_AI_002` -> `EXP_AI_004` düzeltmesi; "Plan Revizyonları" bölümüne tarihli kayıt. (2) PR #11 incelendi: dosyalar okundu, R3 config ile karşılaştırıldı, Baran'ın branch'i geçici worktree'de iki kez yeniden üretildi (checksum'lar birbiriyle ve commit'le aynı; validator geçti). Bulgular: `build_config.yaml` script tarafından okunmuyor ve koddaki sabit değerlerle uyuşmuyor; montaj ofseti (0.40/-0.05) `sandbox_dimensions.yaml` (0.48/0.02) ile uyuşmuyor ve kopyalanmış; degraded quality 0.35 vs R3 0.30; `provenance.csv` yeniden üretimde CRLF ile farklılaşıyor; `stats.yaml` `created_utc` her çalıştırmada değişiyor; `background_mineralized_pocket` hedef mi rahatsız edici kaynak mı tanımsız; lisans "Internal Academic / Apache-2.0" belirsiz; PR açıklaması şablonu doldurulmamış. Geçici worktree silindi.
- Değiştirilen/oluşturulan dosyalar: `people/mustafa_ilker_cinar/MVP_PLAN.md`, `people/mustafa_ilker_cinar/AI_WORKLOG.md`. Review taslağı repo dışında (scratchpad).
- Kararlar ve contract etkisi: none (plan sırası değişti; contract yok).
- Doğrulama: `validate_person_history.py` (MVP plan tutarlılığı) ve `validate_repository.py` geçti; PR #11 iki yeniden üretim + validator koşuldu.
- Çalıştırılmayanlar: PR #11'in yorum/onay olarak GitHub'a gönderilmesi (İlker yapacak); Baran'ın makinesinde tekrar.
- Git teslimi: `feature/ai-i3-onnx` üzerinde ek commit, PR #12 ile. LOCAL_ONLY_NOT_SHARED, PR merge'üne kadar.
- Handoff ve bağımlılıklar: Baran -> PR #11 review düzeltmeleri. Merge sırası: önce PR #11, sonra PR #12 (çakışma Mustafa İlker Çınar tarafından çözülecek).
- Açık riskler ve TBD: PR #11 düzeltilmeden merge edilirse `ground_anomaly_dataset_v0.1` immutable olarak tanım/üretim tutarsızlığıyla donar.
- Sonraki adım: İlker review'u PR #11'e gönderir; ardından I4 `/perception/detections` node.

## 2026-11-04 16:26 +03 — AI-ONNX-001 — RF-DETR-N ONNX export ve `EXP_AI_004` (MVP I3)

- Kayıt durumu: COMPLETED (I3; `develop` teslimi PR ile)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker "devam edelim" dedi ve PR #7'yi merge etmişti; export, değerlendirme yolu, deneyler ve kayıtlar Mustafa İlker Çınar.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: MVP I3: mevcut görsel modeli ONNX'e çevirmek, PyTorch ile eşdeğerliği doğrulamak ve aynı ortamda masaüstü zamanlaması. ROS node yok (I4).
- Başlangıç durumu: `origin/develop` `c998a41` (PR #7 merge `d0a6ca0`; Oğuzhan R2–R5 dahil sim kamera 1280x720@15 Hz; Zeynep GS backend/frontend/fake survey; Baran PR #11 `AI-GROUND-001` açık).
- Ayrıntılı yapılanlar: (1) PR #7 entegrasyonu doğrulandı, eski branch silindi, `feature/ai-i3-onnx` açıldı. (2) `rfdetr[onnx]==1.11.2` ayrı ortama (`exp_ai_004`) kuruldu; imajdaki onnx/onnxruntime 1.23.2 ve sistem OpenCV kullanıldı; kilit dosyası. (3) `RFDETRNano().export(opset 17)`: input `[1,3,384,384]`, outputs `dets [1,300,4]`, `labels [1,300,91]`; `onnx.checker` geçti. (4) `ai/eval/eval_rfdetr_onnx.py`: `rfdetr` içermeyen ön/son işlem (I4 node'un temeli), PyTorch ham çıktı + güvenli tespit eşleme karşılaştırması. (5) Ham çıktı farkının yalnız düşük skorlu arka plan sorgularında olduğu (DETR encoder top-k) güvenli tespit eşlemesiyle doğrulandı. (6) `EXP_AI_004` kaydı; kabul ölçütünün sonuçlardan sonra yazıldığı kayıtta açıkça belirtildi. (7) MVP planında I3 DONE, I4 NEXT; plandaki `EXP_AI_002` yazım hatası not edilerek düzeltildi.
- Değiştirilen/oluşturulan dosyalar: `ai/eval/eval_rfdetr_onnx.py`, `ai/eval/requirements-exp-ai-004.lock.txt`, `ai/experiments/EXP_AI_004/{README.md,metrics_rfdetr-nano-onnx-cpu_test.json,metrics_rfdetr-nano-pytorch-gpu_test.json}`, `workspaces/ai_perception/{ACTIVE_TASK (Hat I),STATUS,WORKLOG}.md`, `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`. Repo dışı: `~/ika_data/pyenv/exp_ai_004/`, `~/ika_data/experiments/EXP_AI_004/` (ONNX 107.8 MB, sha256 `06b14d3e…698c`).
- Kararlar ve contract etkisi: none. Ekip imajı değişmedi.
- Doğrulama: Test 1994 görsel: ONNX AP 0.4044 / AP50 0.6283; PyTorch AP 0.4044 / AP50 0.6279. 200 görsel: 1037 güvenli tespit, 0 eşleşmeyen, min IoU 0.9997, max skor farkı 0.0004; 17/200 görselde ham logit farkı > 0.01 (arka plan). Zaman: PyTorch GPU 17.4/18.8 ms, 154 MB; ORT CPU (i7-11800H) 76.7–89.5 ms ort. İki ONNX koşusu aynı tespit sha256'sı. Repository validator'ları geçti (PR kanıtında).
- Çalıştırılmayanlar: ONNX GPU/CUDA/TensorRT (imajda CPU EP), FP16/INT8, Jetson (reported-present, doğrulanmamış), ROS node, Gazebo kamera ile canlı test.
- Git teslimi: Branch `feature/ai-i3-onnx` (base `c998a41`); commit'ler `3b3f0d4`, `1fa51d1` + kayıt commit'i; `develop`a PR. PR #7 entegre commit `d0a6ca0`. LOCAL_ONLY_NOT_SHARED, PR merge'üne kadar.
- Handoff ve bağımlılıklar: I4 için Oğuzhan'ın R3 `/sensors/camera/front/image_raw` (sim) girdisi kullanılacak; yeni handoff açılmadı. Baran'ın PR #11'inin İlker tarafından review'u önerildi.
- Açık riskler ve TBD: CPU gecikmesi ~%17 değişken; ONNX 108 MB FP32; Jetson hedefi doğrulanmadı.
- Sonraki adım: I4 `/perception/detections` node'u ONNX + bu ön/son işlem yoluyla `rover_perception`'da yazmak.

## 2026-10-26 17:49 +03 — AI-BASELINE-001 — `EXP_AI_003` RF-DETR-N fine-tune; I2 tamamlandı

- Kayıt durumu: COMPLETED (I2 implementation ve deneyler; `develop` teslimi PR ile)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker eğitimi başlatma talimatını verdi; eğitim, değerlendirme ve kayıtlar Mustafa İlker Çınar.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: RF-DETR-N'yi `dataset_v0.1` üzerinde fine-tune etmek ve test split'inde zero-shot ile karşılaştırmak.
- Başlangıç durumu: Branch `feature/ai-i2-finetune` (`a9fc625`); `origin/develop` 6 commit ilerideydi (Oğuzhan 2026-10-25: mod `SIMULATION_PRIMARY_PHYSICAL_PREINTEGRATION`, Jetson Orin NX 16 GB reported-present/unverified, kamera/LiDAR yok; ROS contract 1.3.0; RGB–LiDAR renklendirme core).
- Ayrıntılı yapılanlar: (1) `origin/develop` çakışmasız birleştirildi (`5329d35`). (2) Eğitim bağımsız (detached) container `ika-exp-ai-003` ile başlatıldı (VS Code kapanırsa sürsün diye); 10 epoch, batch 4 x accum 4, seed 20261021; 71 dk, tepe VRAM 2697 MB. (3) Val mAP50:95 epoch 1'de 0.435 zirve, sonra 0.420'ye düşüş; train loss düşmeye devam (aşırı öğrenme). (4) Fine-tuned checkpoint sınıf eşlemesi örnek tahminlerle doğrulandı (index -> `class_names`) ve değerlendiriciye eklendi (`638f660`). (5) Test: fine-tuned AP 0.391 vs zero-shot 0.404; zero-shot aynı ortamda yeniden koşturuldu, tespitler byte-identical. Gecikmenin ortama bağlı olduğu (17.8 vs 40.2 ms) tespit edildi. (6) `ai/experiments/EXP_AI_003/` kaydı, val eğrisi, run config. (7) Karar: mevcut görsel model zero-shot RF-DETR-N; fine-tune hattı `dataset_v0.2` için. (8) MVP planında I2 DONE, I3 NEXT; renklendirme sırası için plan revizyonu yalnız öneri olarak yazıldı.
- Değiştirilen/oluşturulan dosyalar: `ai/eval/eval_candidates_coco.py`, `ai/README.md`, `ai/experiments/EXP_AI_003/{README.md,run_config.json,val_curve.json,metrics_rfdetr-nano-finetuned_test.json,metrics_rfdetr-nano-zeroshot-env003_test.json}`, `workspaces/ai_perception/{ACTIVE_TASK,STATUS,WORKLOG}.md`, `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`. Repo dışı: `~/ika_data/experiments/EXP_AI_003*/`.
- Kararlar ve contract etkisi: none (contract değişmedi). Görsel model kararı: zero-shot RF-DETR-N (İlker'in devrettiği yetkiyle).
- Doğrulama: Eğitim exit 0; test değerlendirmesi temiz commit `638f660`; zero-shot kontrol sha256 `6034966df416…` (EXP_AI_002 ile aynı); checkpoint sha256 `74168b27…`. Repository validator'ları geçti (PR kanıtında).
- Çalıştırılmayanlar: Hiperparametre taraması (düşük lr, donmuş backbone, early stopping), çoklu seed, ONNX, Jetson (reported-present ama doğrulanmamış), Gazebo.
- Git teslimi: Branch `feature/ai-i2-finetune`; commit'ler `a9fc625`, merge `5329d35`, `638f660` + kayıt commit'i; `develop`a PR. PR #6 entegre commit `eca2140`. LOCAL_ONLY_NOT_SHARED, PR merge'üne kadar.
- Handoff ve bağımlılıklar: None yeni. Renklendirme işi için gelecekte Oğuzhan ile koordinasyon gerekecek (Gazebo kamera + LiDAR).
- Açık riskler ve TBD: Fine-tune kazancı için domain verisi gerekiyor (Gazebo/rover kamera); gecikme ölçümleri ortama bağlı; tek seed.
- Sonraki adım: İlker PR'ı merge eder ve plan revizyonunu onaylar/reddeder; ardından I3 ONNX export (`EXP_AI_004`).

## 2026-10-22 19:27 +03 — AI-BASELINE-001 — RF-DETR-N seçimi ve fine-tune hazırlığı (MVP I2)

- Kayıt durumu: PARTIAL (hazırlık tamam; `EXP_AI_003` eğitimi başlatılmadı, İlker bilgisayarı kapatıyor)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker PR #6'yı merge etti; eğitimin bilgisayar açıkken yapılmasını istedi.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Fine-tune adayını seçmek ve eğitimi hazırlamak; Baran'ın rebuild'inin gerekip gerekmediğini açıklamak.
- Başlangıç durumu: `origin/develop` `eca2140` (PR #6 merge, İlker). Eğitim ortamı yoktu.
- Ayrıntılı yapılanlar: (1) Seçim RF-DETR-N: en yüksek zero-shot AP (0.404) ve backpack AP (0.223), aktif bakım, pip kurulumu, NMS'siz resmi ONNX export; YOLOX-S yedek. (2) `rfdetr[train]==1.11.2` ayrı ortama (`PYTHONUSERBASE=~/ika_data/pyenv/exp_ai_003`) kuruldu; 70 paketlik kilit `ai/eval/requirements-exp-ai-003.lock.txt`. numpy 1.26.4 korundu; bu ortam `opencv-python-headless 4.11.0.86` ve `setuptools 84.2.1` getiriyor (yalnız bu ortamda cv2 4.11 yükleniyor; colcon uyarısı) - ROS/ekip imajı etkilenmez. (3) `ai/datasets/tools/export_rfdetr_layout.py`: `processed/rfdetr_coco/{train,valid,test}` göreli symlink + `_annotations.coco.json` (8000/1000/1994). (4) `ai/train/train_rfdetr.py`: argüman/sürüm/git kaydıyla RF-DETR fine-tune. (5) `compose run` `--shm-size` desteklemediği için repo dışı override (`shm_size: 2gb`) kullanıldı. (6) 1 epoch deneme: batch 4 x accum 4 sığdı (GPU 3.2/4 GB, %100), ~1.4 s/adım, epoch ≈ 12 dk; 350/500 adımda bilerek durduruldu. (7) Karar: eğitim paketleri ekip imajına girmeyecek; dağıtım ONNX + imajdaki onnxruntime ile.
- Değiştirilen/oluşturulan dosyalar: `ai/datasets/tools/export_rfdetr_layout.py`, `ai/train/train_rfdetr.py`, `ai/eval/requirements-exp-ai-003.lock.txt`, `workspaces/ai_perception/{ACTIVE_TASK,STATUS,WORKLOG}.md`, `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`. Repo dışı: `~/ika_data/pyenv/exp_ai_003/`, `~/ika_data/datasets/dataset_v0.1/processed/rfdetr_coco/`, `~/ika_data/experiments/EXP_AI_000_smoke/probe_e1_b4x4/`.
- Kararlar ve contract etkisi: none. Model seçimi RF-DETR-N (İlker yetkisiyle Mustafa İlker Çınar). Eğitim bağımlılıkları ekip imajı dışında.
- Doğrulama: Ortam import kontrolü (numpy 1.26.4, torch 2.14.1, lightning 2.6.6, torchmetrics 1.8.2, cv_bridge); layout export sayıları; 1 epoch probe bellek/hız ölçümü. Repository validator'ları geçti.
- Çalıştırılmayanlar: Tam fine-tune (`EXP_AI_003`), fine-tune sonrası test değerlendirmesi, ONNX; probe doğrulama adımı.
- Git teslimi: Branch `feature/ai-i2-finetune` (base `eca2140`), yerel commit ve yedek amaçlı push; PR henüz açılmadı (EXP_AI_003 sonrası). PR #6 entegre commit `eca2140`. LOCAL_ONLY_NOT_SHARED.
- Handoff ve bağımlılıklar: Baran rebuild yalnız kendi makinesinde pycocotools gerektiren iş için gerekli; İlker'in işi beklemiyor.
- Açık riskler ve TBD: Pretraining train2017'yi gördüğü için fine-tune kazancı sınırlı olabilir; 2-2.5 saatlik eğitim bilgisayarın açık/uyanık kalmasını gerektirir.
- Sonraki adım: Bilgisayar açıkken `EXP_AI_003` 10 epoch fine-tune'u MVP planındaki komutla başlatmak.

## 2026-10-22 18:49 +03 — AI-BASELINE-001 — `EXP_AI_002` YOLOX-S ve RF-DETR-N aday karşılaştırması (MVP I2)

- Kayıt durumu: PARTIAL (karşılaştırma tamam; aday seçimi İlker'de; fine-tune sırada)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker planı onayladı ve PR #5'i merge etti; kurulum testleri, script, koşular ve kayıtlar Mustafa İlker Çınar.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Onaylı I2 planının B adımı: iki Apache-2.0 adayı (YOLOX-S, RF-DETR-N) `dataset_v0.1` test split'inde EXP_AI_001 ile aynı protokolde ölçmek. Ekip imajını adaylar için şişirmemek.
- Başlangıç durumu: `origin/develop` `0e79943` (PR #5 merge, 2026-10-21 İlker). Aday paketleri kurulu değildi.
- Ayrıntılı yapılanlar: (1) PR #5 entegrasyonu doğrulandı, branch temizlendi, `feature/ai-i2-candidates` açıldı. (2) `rfdetr==1.11.2` geçici container'da test edildi: numpy 1.26.4 ve sistem cv2/cv_bridge korunuyor. (3) YOLOX PyPI 0.3.0 ve git kurulumu Jammy setuptools/packaging uyumsuzluğu (`canonicalize_version(strip_trailing_zero)`) ile başarısız; kaynak commit `6ddff48`'e sabitlenip `PYTHONPATH` ile kullanıldı. (4) Aday paketleri `PYTHONUSERBASE=~/ika_data/pyenv/exp_ai_002` altına kuruldu; 46 paketlik kilit dosyası `ai/eval/requirements-exp-ai-002.lock.txt`. (5) `ai/eval/eval_candidates_coco.py` (yolox/rfdetr backend; EXP_AI_001 ile aynı metrik fonksiyonları; RF-DETR için RGB doğrulandı). (6) 50 görsellik deneme, sonra temiz commit `c72fad3` ile tam koşular. (7) `ai/experiments/EXP_AI_002/` kaydı ve metrik JSON'ları.
- Değiştirilen/oluşturulan dosyalar: `ai/eval/eval_candidates_coco.py`, `ai/eval/requirements-exp-ai-002.lock.txt`, `ai/experiments/EXP_AI_002/{README.md,metrics_yolox-s_test.json,metrics_rfdetr-nano_test.json}`, `workspaces/ai_perception/{ACTIVE_TASK,STATUS,WORKLOG}.md`, `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`. Repo dışı: `~/ika_data/pyenv/exp_ai_002/`, `~/ika_data/third_party/YOLOX` (`6ddff48`), `~/ika_data/weights/{yolox,rfdetr}/`, `~/ika_data/experiments/EXP_AI_002/`.
- Kararlar ve contract etkisi: none. Aday bağımlılıkları ekip imajına eklenmedi (yalnız seçilen model eklenecek).
- Doğrulama: Test split 1994 görsel. YOLOX-S AP 0.363 / AP50 0.574 / backpack 0.143 / 32.0 ms ort. / 84 MB; RF-DETR-N AP 0.404 / AP50 0.628 / backpack 0.223 / 40.2 ms / 154 MB. Ağırlık bütünlüğü: YOLOX sha256 `f55ded71…`, RF-DETR MD5 `fb6504cc…` (kütüphane beklentisiyle eşleşti). Repository validator'ları geçti (PR kanıtında).
- Çalıştırılmayanlar: Fine-tune, ONNX export, Jetson; skor eşiği eşitlenmiş YOLOX koşusu (0.001); RF-DETR-S veya YOLOX-Tiny/Nano varyantları; Baran makinesinde tekrar.
- Git teslimi: Branch `feature/ai-i2-candidates` (base `0e79943`); commit `c72fad3` + kayıt commit'i; `develop`a PR. PR #5 entegre commit `0e79943` (2026-10-21, İlker). Bu iş LOCAL_ONLY_NOT_SHARED, PR merge'üne kadar.
- Handoff ve bağımlılıklar: None yeni. Önceki açık: Baran rebuild, Oğuzhan digest sabitleme.
- Açık riskler ve TBD: RF-DETR `checkpoint_best` val2017 seçim yanlılığı olabilir; skor eşikleri farklı; YOLOX bakımsız ve kurulum workaround'u gerektiriyor; RF-DETR büyük bağımlılık zinciri getiriyor.
- Sonraki adım: İlker fine-tune/ONNX adayını seçer (öneri: RF-DETR-N birincil, YOLOX-S yedek).

## 2026-10-21 23:06 +03 — AI-BASELINE-001 — I1 kapanışı, pycocotools ve `EXP_AI_001` referans baseline (MVP I2)

- Kayıt durumu: PARTIAL (I2 sürüyor: `EXP_AI_001` tamam; `EXP_AI_002` ve fine-tune sırada)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. İlker I2 planını onayladı (torchvision referansı -> YOLOX-S/RF-DETR-N karşılaştırması -> fine-tune; Ultralytics yok) ve PR #4'ü merge etti. Script, imaj değişikliği, koşular ve kayıtlar Mustafa İlker Çınar.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: I1'i kapatmak; offline pretrained detection baseline'ını `dataset_v0.1` test split'inde ölçmek. ROS, Gazebo, donanım yok.
- Başlangıç durumu: `origin/develop` `3357ad8` (PR #4 merge; `dataset_v0.1` paylaşıldı). `ika-dev-ai` imajında COCO değerlendirme aracı yoktu.
- Ayrıntılı yapılanlar: (1) I1 DONE: PR #4 entegre commit `3357ad8` `origin/develop` üzerinde doğrulandı; remote branch repo ayarı (`delete_branch_on_merge`) ile otomatik silinmişti, yerel branch silindi. (2) `pycocotools==2.0.11` önce geçici container'da `numpy<2` ile test edildi, sonra `Dockerfile.ai`'ye ayrı katman olarak eklendi. Docker Hub `ros:humble-ros-base-jammy` yeni digest'e (`566b87e6…`) geçtiği için imaj 25.5 dk'da tam yeniden build edildi; yeni imaj (`sha256:78d93752…`) doğrulandı. (3) `ai/eval/eval_torchvision_coco.py` yazıldı (etiket eşleme, COCOeval, sınıf bazında AP, laptop gecikme/VRAM, git/env meta). İlk deneme `pycocotools` `loadCats` davranışında hata verdi, düzeltildi. (4) `EXP_AI_001` (`fasterrcnn_mobilenet_v3_large_fpn` COCO_V1) önce kirli ağaçta, sonra temiz commit `f89de9e`'de koşturuldu: byte-identical tespitler. (5) Deney kaydı `ai/experiments/EXP_AI_001/`. (6) HANDOFF: Baran'a imaj rebuild, Oğuzhan'a taban imajı digest sabitleme önerisi.
- Değiştirilen/oluşturulan dosyalar: `docker/Dockerfile.ai`, `docs/04_software/DOCKER_AND_DEVCONTAINER.md`, `ai/README.md`, `ai/eval/eval_torchvision_coco.py`, `ai/experiments/EXP_AI_001/{README.md,metrics_fasterrcnn_mobilenet_v3_large_fpn_test.json}`, `workspaces/ai_perception/{ACTIVE_TASK,STATUS,HANDOFF,WORKLOG}.md`, `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`. Repo dışı: `~/ika_data/torch_cache/`, `~/ika_data/experiments/EXP_AI_001/`.
- Kararlar ve contract etkisi: none (contract/schema değişmedi). Ortak `Dockerfile.ai` bu görevde sahiplenildi. Deney kayıt konumu `ai/experiments/EXP_AI_###/` olarak belirlendi.
- Doğrulama: Yeni imajda numpy 1.26.4, cv2 4.5.4, torch 2.14.1+cu130 CUDA + 2048² matmul, cv_bridge 1280x720 bgr8, vision_msgs, onnx/onnxruntime 1.23.2, pycocotools 2.0.11. `EXP_AI_001` test (1994 görsel): AP 0.273, AP50 0.495, AP75 0.263; person 0.440, car 0.285, truck 0.267, backpack 0.100; laptop ortalama 42.9 ms (p95 48.1), tepe VRAM 313 MB; tespit sha256 `4e603bb3…2ebe` iki koşuda aynı. Repository validator'ları geçti (PR kanıtında).
- Çalıştırılmayanlar: YOLOX-S/RF-DETR-N (`EXP_AI_002`), fine-tune, ONNX; Baran makinesinde rebuild; Jetson. Gecikme tek laptop gözlemidir.
- Git teslimi: Branch `feature/ai-i2-baseline` (base `3357ad8`); commit `f89de9e` + kayıt commit'i; `develop`a PR ile teslim. Entegre commit sonraki kayıtta; o zamana kadar LOCAL_ONLY_NOT_SHARED.
- Handoff ve bağımlılıklar: Baran -> `ika-dev-ai` rebuild; Oğuzhan -> taban imaj digest sabitleme kararı.
- Açık riskler ve TBD: Taban imaj etiketle çekildiği için ekip makineleri farklı imaj üretebilir; backpack zayıf (küçük nesne); pretraining train2017'yi gördü, fine-tune yalnız test ile değerlendirilmeli.
- Sonraki adım: YOLOX-S ve RF-DETR-N bağımlılıklarını geçici container'da test edip `EXP_AI_002`'yi koşturmak.

## 2026-10-21 20:12 +03 — AI-DATASET-001 — Görsel `dataset_v0.1` üretildi ve doğrulandı (MVP I1)

- Kayıt durumu: PARTIAL (implementation ve doğrulama tamam; `develop` teslimi PR #3 merge'ünü bekliyor)
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. Kararları İlker onayladı: sınıflar `person/car/truck/backpack`, NoDerivs hariç lisans politikası, test = COCO val2017 / train+val = seed'li 9000 görsel. Araştırma, script'ler, üretim ve doğrulamayı Mustafa İlker Çınar yaptı; İlker veriyi elle incelemedi.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Değiştirilemez görsel `dataset_v0.1` (DATASET_STANDARD) oluşturmak; yalnız public lisanslı veri; Git'te yalnız tanım/metadata. Model, ROS, Gazebo yok.
- Başlangıç durumu: Branch `feature/ai-dataset-v0.1`, PR #3 branch'i (`3d7140a`) üzerine kurulu. `ai/` klasörü yoktu; dataset yoktu.
- Ayrıntılı yapılanlar: Kaynak araştırması: COCO annotation CC BY 4.0 + görsel başına Flickr lisansı; Open Images V7 resmi boxable sınıf listesi indirildi, `Traffic cone` yok, `Barrel/Helmet/Backpack` var. COCO 2017 annotation arşivi `~/ika_data/sources/coco2017/` altına indirildi (sha256 `113a836d…0268`, config'te pinli). `build_coco_subset.py` (build/download/checksum) ve `validate_dataset.py` yazıldı. Seçim: lisans 3/6 (NoDerivs) hariç; test = uygun val2017'nin tamamı (1994), train/val = train2017'den seed `20261021` ile nadir-sınıf-öncelikli 9000 görsel, val 1000 en nadir sınıfa göre stratified. Crowd kutuları `iscrowd=1` olarak korundu; segmentation polygonları saklandı. 10994 görsel (1.8 GB) indirildi; 10997 satırlık sha256 manifest üretildi. README (zorunlu alanlar, bias/sınırlar), `licenses.md`, `classes.yaml` (barrel/helmet/traffic_cone v0.2'ye ertelendi, gerekçeli), `ai/README.md`. Zeynep'e sınıf listesi HANDOFF'u, MVP planı I1 kriterleri güncellendi.
- Değiştirilen/oluşturulan dosyalar: `ai/README.md`; `ai/datasets/dataset_v0.1/{README.md,build_config.yaml,metadata/classes.yaml,metadata/licenses.md,metadata/provenance.csv,metadata/stats.yaml,metadata/checksums.sha256,splits/train.txt,splits/val.txt,splits/test.txt}`; `ai/datasets/tools/{build_coco_subset.py,validate_dataset.py}`; `workspaces/ai_perception/{ACTIVE_TASK,STATUS,HANDOFF,WORKLOG}.md`; `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`. Repo dışı: `~/ika_data/sources/coco2017/`, `~/ika_data/datasets/dataset_v0.1/{annotated,raw/images}`.
- Kararlar ve contract etkisi: none. `class_id` serbest string; detection schema 1.0.0 değişmedi. Yeni `ai/datasets/` ürün klasörü açıldı.
- Doğrulama: (1) build host Python 3.12 ve `ika-dev-ai` Python 3.10.12'de byte-identical (split/provenance/stats/annotated JSON birleşik sha256 `a64f9120…33ae`). (2) `validate_dataset.py ai/datasets/dataset_v0.1 --with-data --check-images` geçti, 10997 checksum. (3) Negatif testler: train/val örtüşmesi ve `mine_marker` sınıfı reddedildi. (4) Container'da 10994 görsel OpenCV ile decode edildi, 0 boyut uyuşmazlığı. (5) Repository validator'ları bu branch'te geçti (PR kanıtında).
- Çalıştırılmayanlar: Görsel içerik insan tarafından gözle incelenmedi; model/eğitim/metrik yok (I2); YOLO formatı üretilmedi; Baran'ın makinesinde tekrar üretim yapılmadı; CI'da dataset validator yok (veri CI'da bulunmuyor).
- Git teslimi: Branch `feature/ai-dataset-v0.1`; feature commit `a22785f`; PR #3 (`b6c93e6`) merge edildikten sonra `origin/develop` birleştirildi ve `develop`a PR ile teslim edildi. Entegre commit bir sonraki görevin kaydında yazılacak; o zamana kadar LOCAL_ONLY_NOT_SHARED.
- Handoff ve bağımlılıklar: Zeynep -> sınıf listesi (UI legend). Ekip veri paylaşım deposu TBD (Oğuzhan ile). Baran aynı dataset'i README'deki komutlarla kendi makinesinde üretebilir.
- Açık riskler ve TBD: Domain gap (Flickr şehir/iç mekân vs rover/arazi); negatif görsel yok; train/val near-duplicate olasılığı; NC lisanslar ticari kullanımı engeller; COCO görsel URL'leri ileride erişilemez olabilir (yerel kopya + checksum tutuluyor).
- Sonraki adım: İlker `dataset_v0.1` PR'ını CI yeşilken merge eder; ardından I2 (`EXP_AI_001`) başlar.

## 2026-10-21 19:50 +03 — AI-PLAN-001 — İş bölümü, MVP planı ve AI-DATASET-001 açılışı

- Kayıt durumu: COMPLETED
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. Kararları İlker verdi: iş bölümünü eşit ikiye bölme talebi, offline fixture üreteci önerisinin kabulü, inert işaret sınıfının eklenmesi ve kişisel MVP planı. Bölme ve plan metnini Mustafa İlker Çınar hazırladı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: 2026-10-16 mine-aware kapsam değişikliğinden sonra AI/Perception işini Baran ile eşit bölmek, İlker için MVP planı açmak, görsel `dataset_v0.1` görevini (AI-DATASET-001, MVP I1) başlatmak. Kod, contract veya dataset dosyası değişmedi.
- Başlangıç durumu: `origin/develop` `ac52fe7`. AI workspace'te sahipsiz ground-anomaly HANDOFF, tek-görevli `ACTIVE_TASK.md`, kişisel plan yok. Baran (`gfbaran`) GitHub collaborator listesinde.
- Ayrıntılı yapılanlar: (1) İş bölümü: Hat I İlker görsel algılama (`dataset_v0.1` -> `/perception/detections`, `EXP_AI_###`); Hat B Baran zemin anomalisi (`ground_anomaly_dataset_v0.1` -> `/perception/ground_anomalies`, `EXP_GROUND_###`, B1-B6). Baran'ın onayı HANDOFF ile istendi; Baran'ın günlüğüne yazılmadı. (2) Fixture kararı: R3'ü beklemeden B hattında yalnız birim test amaçlı, dosya üreten, canonical topic'e yayın yapmayan seed'li okuma üreteci; Oğuzhan R3 ile parametre hizalaması için HANDOFF açıldı. (3) `people/mustafa_ilker_cinar/MVP_PLAN.md` (I0 DONE, I1 IN_PROGRESS, I2-I5 TODO, I6 GATED, C1/C2 koordinasyon) oluşturuldu ve registry/profile/people README'ye bağlandı. (4) `ACTIVE_TASK.md` iki hatlı yapıldı; Hat I `AI-DATASET-001` ACTIVE. (5) I1 kararları kaydedildi: public lisanslı kaynak, COCO-eşlenebilir çekirdek + inert işaret sınıfı (kaynak yoksa v0.2'ye kayıtlı erteleme), COCO JSON, Git'te yalnız metadata `ai/datasets/dataset_v0.1/`, veri `~/ika_data/`. (6) AI `HANDOFF.md` içindeki eskimiş "açık teslim yok" satırı kaldırıldı.
- Değiştirilen/oluşturulan dosyalar: `people/mustafa_ilker_cinar/MVP_PLAN.md` (yeni), `people/mustafa_ilker_cinar/PROFILE.md`, `people/mustafa_ilker_cinar/AI_WORKLOG.md`, `people/registry.yaml`, `people/README.md`, `workspaces/ai_perception/{ACTIVE_TASK,STATUS,README,HANDOFF,WORKLOG}.md`.
- Kararlar ve contract etkisi: none (ROS 1.2.0 / MQTT registry 1.1.0 / payload 1.0.0 değişmedi). İş bölümü Baran onayına bağlı bir ekip içi karar önerisidir.
- Doğrulama: Repository validator'ları (`validate_examples`, `validate_repository`, `validate_ros_contract`, `validate_team_workflow`, `validate_person_history` + PR log kontrolü, `validate_hardware_state`) bu branch'te yerelde çalıştırıldı; sonuç PR kanıtında. `show_person_history.py ilker` MVP planını gösteriyor.
- Çalıştırılmayanlar: Dataset indirme/işleme, model, ROS, Gazebo testi yok (planlama görevi).
- Git teslimi: Branch `feature/ai-workplan-record-sync` (base `ac52fe7`; AI-ENV-001 kayıt düzeltmesi commit `103fdcf` ile birlikte). PR into `develop`; entegre commit sonraki görevin kaydında yazılacak, o zamana kadar LOCAL_ONLY_NOT_SHARED. [2026-10-21 teslim notu: PR #3 İlker tarafından merge edildi; entegre commit `b6c93e6` `origin/develop` üzerinde doğrulandı, CI `validate` geçti.]
- Handoff ve bağımlılıklar: Baran -> iş bölümü onayı; Oğuzhan -> fixture/R3 parametre hizalaması (B2'de aktif). Oğuzhan'ın K1 (Baran GitHub erişimi) ve K2 (AI iş bölümü kaydı) maddeleri bu bilgiyle güncellenebilir; onun planına dokunulmadı.
- Açık riskler ve TBD: Baran onayı yok; inert işaret sınıfı için lisanslı public kaynak bulunmayabilir; ekip içi veri paylaşım deposu TBD.
- Sonraki adım: AI-DATASET-001 kapsamında public kaynakların lisans/sınıf uygunluğunu araştırıp `classes.yaml` taslağını çıkarmak.

## 2026-10-21 19:27 +03 — AI-ENV-001 — Delivery record synced to integrated commit `7a9beeb`

- Kayıt durumu: CORRECTION
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar, İlker'in talebiyle ("Aşama 0"). İlker PR #1'i 2026-10-09'da kendisi merge etmişti; Mustafa İlker Çınar yalnız kayıtları doğruladı ve güncelledi.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: AI-ENV-001 kayıtlarındaki `LOCAL_ONLY_NOT_SHARED` ifadesini gerçek entegrasyon kanıtıyla güncellemek ve kayıt tutarsızlıklarını düzeltmek. Kod, contract, Dockerfile veya ortam değişikliği yok.
- Başlangıç durumu: `origin/develop` `ac52fe7`. AI `ACTIVE_TASK.md`, AI `WORKLOG.md` ve bu günlüğün AI-ENV-001 kaydı hâlâ "push + PR pending / LOCAL_ONLY_NOT_SHARED" diyordu; oysa PR #1 2026-10-09'da merge edilmişti.
- Ayrıntılı yapılanlar: Git/GitHub kanıtı doğrulandı: `git branch -r --contains e057fd3` -> `origin/develop`; `gh pr view 1` -> merged by `milkercinar` 2026-10-09 08:27:39Z (11:27 +03), merge commit `7a9beeb`; `gh pr checks 1` -> `validate` pass; `feature/ai-env-pin` yerelde ve GitHub'da silinmiş. Güncel durum belgeleri (`ACTIVE_TASK.md`, `STATUS.md`) doğrudan düzeltildi. Append-only kayıtlardaki (AI `WORKLOG.md`, bu günlük) eski `LOCAL_ONLY_NOT_SHARED` cümlesi silinmedi; yanına tarihli "superseded" teslim notu eklendi. Düzeltme 1: Önceki AI-ENV-001 kaydının başlık saati `13:30 +03` hatalıdır; feature commit `e057fd3` 11:11 +03, merge `a68c563` 11:17 +03 ve PR merge 11:27 +03'tür, dolayısıyla kayıt en geç 11:17 civarında yazılmıştır. Başlık geçmiş kanıtı olarak korunmuş, düzeltme burada yapılmıştır. Düzeltme 2 (yalnız not): Önceki workspace kaydı imaj boyutunu "3.64 GB" yazıyor; 2026-10-09'da `docker images` `ika-dev-ai:latest` için 11.2 GB gösterdi. "3.64 GB" değerinin neyi ölçtüğü doğrulanamadı.
- Değiştirilen/oluşturulan dosyalar: `workspaces/ai_perception/ACTIVE_TASK.md`, `workspaces/ai_perception/STATUS.md`, `workspaces/ai_perception/WORKLOG.md`, `people/mustafa_ilker_cinar/AI_WORKLOG.md`.
- Kararlar ve contract etkisi: none.
- Doğrulama: Yukarıdaki Git/`gh` kanıtları 2026-10-21'de okundu. `ika-dev-ai` GPU/import kontrolü 2026-10-09 oturumunda tekrar geçti (torch 2.14.1+cu130 CUDA True, cv2 4.5.4, cv_bridge, vision_msgs, onnx/onnxruntime 1.23.2). Repository validator sonuçları bu branch'in PR kanıtında.
- Çalıştırılmayanlar: Dockerfile/imaj yeniden build edilmedi (değişiklik yok); model, dataset, Gazebo veya donanım testi yok.
- Git teslimi: Branch `feature/ai-env-record-sync` (base `ac52fe7`); PR into `develop` ile teslim edilecek. Entegre commit, merge sonrası bir sonraki AI görevinin kaydında yazılacak; o zamana kadar bu düzeltme LOCAL_ONLY_NOT_SHARED. [2026-10-21 teslim notu: branch push edilmeden önce `feature/ai-workplan-record-sync` olarak yeniden adlandırıldı (commit `103fdcf`); PR #3 ile `origin/develop`a entegre commit `b6c93e6`.]
- Handoff ve bağımlılıklar: None. Baran, `develop` güncel olduğunda `ika-dev-ai` imajını yeniden build etmeli; GPU için host driver >= 580 + NVIDIA Container Toolkit + yerel `gpus: all` override gerekir.
- Açık riskler ve TBD: Mine-aware kapsam değişikliği (ADR 2026-10-16) sonrası ilk AI görevinin seçimi ve İlker/Baran iş paylaşımı henüz kaydedilmedi.
- Sonraki adım: İlker/Baran görev paylaşımını kararlaştırıp ilk görevi (`dataset_v0.1` veya `ground_anomaly_dataset_v0.1`) gerçek sahibiyle `feature/ai-*` branch'inde açmak.

## 2026-10-09 13:30 +03 — AI-ENV-001 — Laptop AI container pinned and GPU-verified

- Kayıt durumu: COMPLETED
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar together with İlker. İlker installed Docker, NVIDIA Container Toolkit and host driver 595 and wrote the pip pin line; Mustafa İlker Çınar diagnosed the failures, fixed the `ppython3` typo, wrote comments/docs/records, resolved the `origin/develop` merge conflict and ran verification.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: İlker asked to set up his Ubuntu 24.04.4 laptop for AI/Perception work. Scope: host tooling (Docker, NVIDIA toolkit, driver), personal `.env`/local Compose override, and making the generic laptop `ika-dev-ai` image usable with GPU. No contract, topic, schema or hardware state change.
- Başlangıç durumu: No Docker; host NVIDIA driver 535 (CUDA 12.2) with a broken `linux-modules-nvidia-535` upgrade blocking unattended-upgrades. Unpinned `Dockerfile.ai` pip install pulled torch 2.14.1 (CUDA 13.0) and NumPy 2.2.6, so `torch.cuda` failed and `import cv2`/cv_bridge crashed against Jammy NumPy 1.x builds.
- Ayrıntılı yapılanlar: Host: Docker 29.8.2 + Compose, NVIDIA Container Toolkit, `nvidia-driver-595-open` (595.99.02, CUDA 13.2). Local-only (gitignored): `.env` from `compatibility/env/ilker.env.example` (validated), `docker/docker-compose.override.yml` with `gpus: all` for `ai`/`sim`. Repo: `Dockerfile.ai` pip line pinned to `numpy<2`, torch 2.14.1, torchvision 0.29.1, onnx 1.23.2, onnxruntime 1.23.2 with a comment on the driver >= 580 requirement; Docker doc updated; `origin/develop` merged into the feature branch and the AI `STATUS.md` conflict resolved keeping develop's SIMULATION/DATA-ONLY wording.
- Değiştirilen/oluşturulan dosyalar: `docker/Dockerfile.ai`, `docs/04_software/DOCKER_AND_DEVCONTAINER.md`, `workspaces/ai_perception/ACTIVE_TASK.md`, `workspaces/ai_perception/STATUS.md`, `workspaces/ai_perception/WORKLOG.md`, `people/mustafa_ilker_cinar/AI_WORKLOG.md`.
- Kararlar ve contract etkisi: none. Image-level package pins only; not a frozen platform/version change and not Jetson evidence.
- Doğrulama: On İlker's laptop (host Ubuntu 24.04.4 amd64, RTX 3050 Ti 4 GB, driver 595.99.02): `docker run --gpus all ubuntu nvidia-smi` passed; `ika-dev-ai` rebuild exit 0; inside the container via Compose `ai` profile, profile ilker (domain 42, `ika_ilker`, `ika-dev-ilker`), user `ika`: numpy 1.26.4, cv2 4.5.4, torch 2.14.1+cu130 `cuda.is_available()=True`, 2048x2048 CUDA matmul finite, cv_bridge 1280x720 bgr8 conversion, `vision_msgs/Detection2DArray` import, onnx/onnxruntime 1.23.2 import. Repository validators: see Git teslimi/PR evidence.
- Çalıştırılmayanlar: Baran's machine; opening `.devcontainer/ai-perception` from VS Code; GPU onnxruntime/TensorRT (image has CPU provider only); any model, dataset, camera, Gazebo or Jetson test.
- Git teslimi: Branch `feature/ai-env-pin`; feature commit `e057fd3` plus merge of `origin/develop` (`7a1c16a`). LOCAL_ONLY_NOT_SHARED until İlker pushes the branch and the PR into `develop` is merged. [2026-10-21 delivery note: superseded — PR #1 merged into `develop` by İlker on 2026-10-09 11:27 +03; integrated commit `7a9beeb` verified on `origin/develop`; see newer `AI-ENV-001` CORRECTION record.]
- Handoff ve bağımlılıklar: Baran should rebuild `ika-dev-ai` after merge; GPU use needs host driver >= 580, NVIDIA Container Toolkit and a local `gpus: all` override.
- Açık riskler ve TBD: 4 GB VRAM limits training model/batch size. onnxruntime is CPU-only here. Jetson board/JetPack/CUDA/TensorRT TBD; project is SIMULATION_ONLY with no hardware.
- Sonraki adım: Push `feature/ai-env-pin`, open the PR into `develop`, and after merge open the `dataset_v0.1` task.


# Worklog - AI / Perception

## 2026-12-24 - AI-FULLTEST-001 dondurma sonrası tüm testler

- 13 paket derlendi; 12 paket hatasız; `rover_bringup` 33 testten 26 ilk koşuda, Gateway 4/4 aracıyla yeniden koşuda geçti; kalan terrain hataları Rover Core'un bilinen sınırda testleri (`hazard_approach` tek başına 2/2, `natural` hills değişken, `tall_grass` keşif, `ditch` zarfla geçti).
- `test_ground_station_sample.py` jsonschema 3.2 uyumu (Draft 7'ye geri düşer). GS: backend 262 + 4 atlandı, frontend 149/149.

## 2026-12-24 - AI-W10-FREEZE-001 W10 dondurması (MVP I19 DONE)

- Dondurma noktası `develop` `3fc827e`; model `rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2` (sha256 `3d5ab2c9…`, eşik 0.40); veri v0.1/v0.2/v0.3. Kayıt: `docs/06_ai_perception/W10_FREEZE.md`.
- Kontroller: model indirme sha256 OK; temiz derleme; 33/33 + 72/72; W08 yolu 0 şema hatası, 5 Hz, kamera→MQTT p95 ~0.40 s; TURAN Ground'da İnsan %95, Sırt çantası %91.

## 2026-12-24 - AI-DATASET-003 `EXP_AI_013` sonucu: olumsuz, dağıtılmış model kalır (MVP I22 DONE)

- Aday (v0.3+v0.2+v0.1 karışımı, 10 dönem): v0.3 çanta AP 0.668→0.710 (+0.10 gerekiyordu), v0.3 AP 0.692→0.657, v0.1 0.381 (taban 0.384). Kişi ve v0.2 geçti. Kurallar 6–9 koşulmadı.
- Teşhis: kamyon yanlış alarmı 15→41; dağıtılmış model doğal arazi testinde çantaların %83'ünü buluyor (EXP_AI_012'deki %0 tek pozun zorluğu).

## 2026-12-20 - AI-GROUND-005 B6 Hafif ML Mineral Cebi Sınıflandırıcısı (`EXP_GROUND_003`)

- İnsan sorumlu: Baran Azabağaoğlu
- Çalışan: Baran Azabağaoğlu, Baran'ın talebi ve onayıyla
- Görev: `AI-GROUND-005`, branch `feature/ai-ground-anomaly-b6-classifier` (PR #79 üzerine)
- Yapılanlar:
  - `ros2_ws/src/rover_ground_anomaly/rover_ground_anomaly/ground_classifier.py` yazıldı: 6 yorumlanabilir küme özelliği (`peak_signal`, `mean_signal`, `p90_signal`, `std_signal`, `peak_over_uncertainty`, `log1p_obs_count`) üzerinde sınıf-dengeli saf NumPy L2 lojistik regresyon (`GroundAnomalyClassifier`) ve JSON kaydet/yükle.
  - `ai/eval/eval_ground_classifier_b6.py` eklendi: yalnız `train` (36 küme) üzerinde eğitim, yalnız `val` üzerinde eşik seçimi (`0.20`), sıfır test sızıntısıyla tek koşuda `test` değerlendirmesi (`ai/experiments/EXP_GROUND_003/`).
  - `test/test_ground_clustering.py` içine `test_b6_classifier_separates_strong_inert_from_flat_nuisance` birim testi eklendi.
  - Güvenlik sınırı korundu: düşük öncelikli nuisance kümeleri ham kayıttan silinmez, hiçbir alana "safe/cleared" denmez.
  - W09/W10 Hat B dönem sonu metrik raporu (`docs/06_ai_perception/GROUND_ANOMALY_METRICS_REPORT_W09.md`) yazılıp `docs/06_ai_perception/README.md` içine bağlandı (EXP_GROUND_001–003 karşılaştırması, W07 dedektör-görsel ayrımı ve W10 açık kalemleri).
- Doğrulama (actually run):
  - `test_ground_clustering.py`: 5/5 birim test geçti.
  - `eval_ground_classifier_b6.py`:
    - Val (16 inert, 3 nuisance): Inert Prec **1.0000**, Recall `0.8750` (14/16), F1 **0.9333**, Nuisance Trigger Rate **0.00** (0/3).
    - Test (38 inert, 5 nuisance): Inert Prec **0.9231** (+4.5 puan), Recall **0.9474** (36/38, sıfır ek kayıp), F1 **0.9351**, Screen Prec **0.9231** (39 işaret, 1.03/hedef), Nuisance Trigger Rate **0.60** (3/5), CLE **7.5 cm**, Cal **1.0000**.
  - `validate_repository.py`, `validate_person_history.py`, `validate_hardware_state.py` tam geçti.
- Çalıştırılmayan: Fiziksel bench verisiyle yeniden eğitim (fiziksel dedektör henüz mevcut değil), ROS 2 konteyner koşusu.
- Sonuç: B6 (`EXP_GROUND_003`) DONE.
- Sonraki adım: PR #47 → PR #79 → B6 PR merge sırası; ardından W09/W10 Hat B dönem sonu raporu.
- Handoff: None.

## 2026-12-20 - AI-GROUND-004 Çoklu Şerit Mükerrer Küme Birleştirme (`EXP_GROUND_002`)

- İnsan sorumlu: Baran Azabağaoğlu
- Çalışan: Baran Azabağaoğlu, Baran'ın talebi ve onayıyla
- Görev: `AI-GROUND-004`, branch `feature/ai-ground-anomaly-consolidation` (PR #47 üzerine)
- Yapılanlar:
  - PR #47'ye İlker için güncelleme ve yeniden inceleme yorumu bırakıldı.
  - `merge_radius_m` yalnız `val` splitinde `{0.0, 0.50, 0.55, 0.60, 0.65, 0.70}` aralığında tarandı ve `0.55 m` (`0.50 m` şerit aralığı + `0.05 m` pay) seçildi (test'e hiç bakılmadan).
  - `rover_ground_anomaly/ground_clustering.py` içinde `IncrementalAnomalyTracker` (daha eski `anomaly_id`'yi koruyarak birleştirme) ve `SpatialTemporalClusterer` güncellendi; `ground_anomaly_node.py` ve `ground_anomaly_node.yaml`'a `merge_radius_m: 0.55` parametresi eklendi.
  - `test/test_ground_clustering.py` içine `test_incremental_tracker_consolidates_adjacent_lanes` birim testi eklendi (4/4 geçti).
  - `ai/eval/eval_ground_anomaly_baseline.py`'ye `--merge-radius` argümanı eklendi ve `ai/experiments/EXP_GROUND_002/` üretildi.
- Doğrulama (actually run):
  - `test_ground_clustering.py` (4/4) ve `py_compile` geçti.
  - `EXP_GROUND_002` (`--merge-radius 0.55`):
    - Val (16 inert, 3 nuisance): Duplicate Ratio `0.4375 → 0.0000`, Screen Prec `0.5926 → 0.8333`, CLE Mean `13.5 → 9.0 cm`, Unc Cal `1.0000`, Inert Recall `0.9375` (15/16).
    - Test (38 inert, 5 nuisance): Duplicate Ratio `0.5789 → 0.0000` (≤ 0.10 geçti), Markers/target `1.74 → 1.08` (≤ 1.10 geçti), Screen Prec `0.5758 → 0.8780`, CLE Mean `13.2 → 7.5 cm`, Unc Cal `1.0000`, Inert Recall `0.9474` (36/38, ≥ 0.90 geçti), Degraded Reject `1.0000` (2004/2004).
  - `validate_repository.py`, `validate_person_history.py`, `validate_hardware_state.py` tam geçti.
- Çalıştırılmayan: Jammy/Humble konteynerinde `colcon test` ve canlı Gazebo B5 koşusu.
- Sonuç: `EXP_GROUND_002` ön-kayıtlı tüm hedefleri geçti.
- Sonraki adım: PR #47 merge sonrası bu PR'ın merge edilmesi, B5 canlı Gazebo testi ve W09/W10 Hat B raporu.
- Handoff: None.

## 2026-12-14 - AI-DATASET-003 `dataset_v0.3` doğal arazi + `EXP_AI_013` ön kaydı (MVP I22, devam ediyor)

- `ai/datasets/tools/build_natural_dataset.py` (yeni) ve `build_sim_dataset.py` geriye uyumlu açılımı; `dataset_v0.3` config: araziye ve model havuzuna göre ayrık test (hills, rocky, orman batı).
- Kuru çalıştırma 1500 sahne, önizleme 22 kare: nesneler zeminde, etiketler doğru; güneş işaret çizimi gizlendi.
- `EXP_AI_013` ön kaydı (9 kural) tam render ve eğitimden önce push'landı.

## 2026-12-14 - AI-NATTERRAIN-001 dağıtılmış dedektör doğal arazilerde (`EXP_AI_012`, MVP I21)

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar
- Görev: `AI-NATTERRAIN-001`, branch `feature/ai-exp-ai-012-natural-terrain`
- Yapılanlar: Sahne planlayıcı (`plan_scene.py`: manifest başlangıcı, yükseklik ızgarası, kaya/ağaç açıklığı, görüş hattı, kadraj); kurulum kontrolü (ilk sürümde ızgara eksen sırası hatası bulundu ve düzeltildi); ön kayıt `aca649b`; 3 dokulu doğal arazi kaydı; değerlendirici zemin z desteği; sonradan teşhis (eşiksiz çıkarım, kutu çizimi).
- Doğrulama (actually run): kişi 1.000 (hills/rocky/forest); çanta rocky 1.000, hills 0.000, forest 0.000 (eşiksiz güven 0.205/0.227); F1e forest 97/60 (ağaç gövdesi `person` 0.40–0.63); 6/9 hedef. `test_edge_false_alarms.py` 3/3.
- Çalıştırılmayan: hareket halinde doğal arazi; gerçek kamera.
- Sonuç: I21 DONE; I22 yeniden eğitim önerildi (karar İlker'de).
- Sonraki adım: I20 zemin türü Faz 0; W10.
- Handoff: Oğuzhan/Zeynep bilgi (W09 raporu §3.6).

## 2026-12-08 - AI-GROUND-003 PR #47 review düzeltmeleri (`rover_ground_anomaly` ayrımı + TF kuyruğu)

- İnsan sorumlu: Baran Azabağaoğlu
- Çalışan: Baran Azabağaoğlu, Baran'ın talebi ve onayıyla
- Görev: `AI-GROUND-003`, branch `feature/ai-ground-anomaly-node`
- Yapılanlar:
  - `origin/develop` (`b497d03`) merge edildi; `WORKLOG.md` çakışması iki hattın kayıtları korunarak çözüldü.
  - İlker'in PR #47 üzerindeki 2 engelleyici review maddesi çözüldü:
    1. B4 düğümü ve paylaşılan `ground_clustering.py` yeni `ros2_ws/src/rover_ground_anomaly/` paketine (`ament_cmake`) taşındı; `rover_perception` paketi `origin/develop` haline (`rover_interfaces` bağımlılığı olmadan) geri alındı ki `ika-dev-ai` derlemesi kırılmasın. `ai/eval/ground_clustering.py` yeni pakete yönlendirildi.
    2. `ground_anomaly_node.py` içinde `TransformListener(self.tf_buffer, self, spin_thread=True)` ve 20 ms'de bir boşaltılan engellemesiz bekleyen okuma kuyruğu (`tf_wait_timeout_s = 0.5`) eklendi; canlı Gazebo'da okuma damgasının TF'den birkaç ms önde gelmesinden doğan `extrapolation into the future` düşüşleri giderildi.
    3. `test/test_ground_anomaly_node.py` içine okumadan 20 ms sonra dinamik `/tf` yayınlayan `test_ground_anomaly_node_delayed_tf` testi eklendi.
    4. `HANDOFF.md` içindeki `duplicate_cluster_ratio <= 0.10` hedefinin B5 ölçümünden önce belirlendiği açıkça not edildi.
- Doğrulama (actually run):
  - `test_ground_clustering.py` (3/3), `py_compile`, `eval_ground_anomaly_baseline.py --split val`, `validate_repository.py`, `validate_person_history.py`, `validate_hardware_state.py` tam geçti.
- Çalıştırılmayan: Jammy/Humble konteynerinde `colcon test --packages-select rover_ground_anomaly` ve canlı Gazebo sürüş testi (Windows hostta ROS 2 yok; İlker'in tekrar denemesine veya Ubuntu kurulumuna hazır).
- Sonuç: PR #47 review maddeleri DONE.
- Sonraki adım: PR #47 tekrar inceleme ve merge.
- Handoff: `HANDOFF.md` güncellendi.
## 2026-12-03 - AI-PLATFORM-001 AI konteyneri host ağı; algılama sim/real profil anahtarları

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar
- Görev: `AI-PLATFORM-001`, branch `feature/ai-host-network-and-profiles`
- Yapılanlar: Oğuzhan'ın 2026-12-03 yanıtı üzerine `docker-compose.yml` `x-common` `network_mode: host` + `ipc: host` (ros/sim/ai); `demo_ground_station.sh` host ağı adresi (127.0.0.1) ve 5 dk bekleme; `docs/06_ai_perception/PLATFORM_PROFILE_KEYS.md`; HANDOFF.
- Doğrulama (actually run): `ika-demo`/`hn-*` konteynerleri host ağında: sim ↔ ai tespit ve renklendirme görünür; GS demosu 127.0.0.1:5173 (person 0.948, backpack 0.914, red 0); `rover_perception` 33/33; A/B host 353 ms / bridge 333 ms işlem süresi. `~/ika_data/demo_ws` eski kurulum artığı (`rover_localization` lib yok) nedeniyle temizlenip yeniden derlendi.
- Çalıştırılmayan: native ROS ↔ ai konteyneri (İlker'de native ROS yok; Oğuzhan doğrulayacak).
- Sonuç: PR'da Oğuzhan incelemesine.
- Sonraki adım: P1 iskeleti.
- Handoff: Oğuzhan.

## 2026-12-03 - AI-W09V03-001 W09 `sim-v0.3` doğrulaması; R17 okundu

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar
- Görev: `AI-W09V03-001`, branch `feature/ai-w09-sim-v03`
- Yapılanlar: Bir haftalık değişiklik incelemesi (Oğuzhan `sim-v0.2`/`sim-v0.3`, R18; Zeynep GS-LIVE-DETECTIONS-001 ve 12 PR; Baran #19 merge, #47 açık). PR #46 develop ile birleştirildi (WORKLOG çakışması iki kayıt korunarak). `sim-v0.3` etiketinden worktree; tam doğrulama; W09 raporu §6; `_shared` R17 HANDOFF'una okundu yanıtı.
- Doğrulama (actually run): 33/33 ×3; symlink-install; R11 5/5; `test_sim_detections` (dedektör açık) ve `test_sim_colorized_points` OK; W08 durağan 275/277, dönüş 267/273, şema hatası 0, p95 146/151 ms, kamera→MQTT p95 0.55 s; dönüşte 6 sahipsiz boş liste (eşleştirme belirsizliği, teşhis edildi).
- Çalıştırılmayan: tarayıcı (sürüm üzerinde; develop'ta 27 Kasım'da yapıldı).
- Sonuç: I17 DONE; I19 (W10) NEXT.
- Sonraki adım: #47 incelemesi.
- Handoff: `_shared` R17 okundu.

## 2026-11-27 - AI-GROUND-003 `/perception/ground_anomalies` ROS 2 node'u ve paylaşılan modül (MVP B4)

- İnsan sorumlu: Baran Azabağaoğlu
- Çalışan: Baran Azabağaoğlu, Baran'ın talebi ve onayıyla
- Görev: `AI-GROUND-003`, branch `feature/ai-ground-anomaly-node`
- Yapılanlar:
  - `ai/eval/ground_clustering.py` içindeki deterministik filtreleme/kümeleme mantığı `ros2_ws/src/rover_perception/rover_perception/ground_clustering.py` altına paylaşılan modül olarak taşındı; `ai/eval/ground_clustering.py` geriye dönük re-export sarmalayıcısı olarak korundu (sıfır kod tekrarı).
  - Paylaşılan modüle canlı akış için durumlu (stateful) `IncrementalAnomalyTracker` sınıfı eklendi (kararlı `anomaly_id`, sinyal karesi ağırlıklı merkez, 2-sigma belirsizlik, `suspected_hazard` değişmezi).
  - `ros2_ws/src/rover_perception/scripts/ground_anomaly_node.py` yazıldı: `topic_contract.yaml` ve `qos_profiles.yaml` üzerinden `/sensors/ground_detector/reading` (`GroundDetectorReading`) dinler, TF2 ile `map <- ground_detector_link` dönüşümünü alır ve onaylanan kümeleri `/perception/ground_anomalies` (`GroundAnomalyArray`, `frame_id: map`) üzerinden yayınlar.
  - `config/ground_anomaly_node.yaml`, `launch/ground_anomalies.launch.py`, `CMakeLists.txt` ve `package.xml` güncellendi.
  - `test/test_ground_clustering.py` (saf Python birim testleri) ve `test/test_ground_anomaly_node.py` (ROS 2 in-process contract testi) eklendi.
- Doğrulama (actually run):
  - `test_ground_clustering.py`: 3/3 birim test geçti (filtre reddi, spike bastırma + kararlı ID, payload şema/`suspected_hazard` kontrolü).
  - `py_compile`: `ground_anomaly_node.py`, `ground_anomalies.launch.py`, `test_ground_anomaly_node.py` sözdizimi kontrolü geçti.
  - `eval_ground_anomaly_baseline.py --split val`: re-export sarmalayıcısıyla birebir aynı metrikleri üretti.
  - `validate_repository.py` (115 JSON, 52 YAML, 16 XML, 524 link), `validate_person_history.py` (9 profil) ve `validate_hardware_state.py` tam geçti.
- Çalıştırılmayan: Jammy/Humble ROS 2 konteynerinde `colcon build/test`, `test_ground_anomaly_node.py` (`rclpy` Windows hostta yok) ve Gazebo R3/R14 canlı entegrasyon testi (B5 kapsamında).
- Sonuç: B4 kod ve birim/sözleşme altyapısı DONE.
- Sonraki adım: PR merge ve Jammy/Humble konteynerinde B5 Gazebo canlı dedektör + R14 keep-out entegrasyonu.
- Handoff: Oğuzhan Elmas (`HANDOFF.md` üzerinden `/perception/ground_anomalies` R14 geçişi için bildirim).

## 2026-11-27 - AI-MANUALTEST-001 elle test rehberi, Ground Station demo betiği, köpek betiği

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar
- Görev: `AI-MANUALTEST-001`, branch `feature/ai-manual-test-guide`
- Yapılanlar: `ai/tools/demo_ground_station.sh` (çalışan demoya mosquitto + Gateway + `gs_backend` + frontend; konteyner IP adresinden tarayıcı), `ai/tools/spawn_test_dog.sh`, `demo_perception.sh stop` bunları da kapatır. OGRENME_REHBERI Ders 7: 7.5 yer istasyonu ekranı, 7.6 köpek, 7.7 kontrol listesi, sorun giderme.
- Doğrulama (actually run): headless `ika-demo-sim` + `detections:=true` + nesneler; `demo_ground_station.sh start` 55 s; host'tan `http://172.18.0.2:5173` sayfa ve `/api/rover` (person 0.948, backpack 0.914, red 0); köpek spawn OK; köpek insanın önündeyken köpek tespiti yok (3 okuma); `stop` ile tüm konteynerler kapandı.
- Çalıştırılmayan: GUI'li `demo_perception.sh start` (kullanıcı ekranında pencere açmamak için); insan gözüyle tarayıcı.
- Sonuç: DONE.
- Sonraki adım: İlker elle dener.
- Handoff: none (köpek HANDOFF'una güncelleme satırı).

## 2026-11-27 - AI-GROUND-002 PR #19 review düzeltmeleri ve `origin/develop` senkronizasyonu (MVP B3)

- İnsan sorumlu: Baran Azabağaoğlu
- Çalışan: Baran Azabağaoğlu, Baran'ın talebi ve onayıyla
- Görev: `AI-GROUND-002`, branch `feature/ai-ground-anomaly-baseline`
- Yapılanlar:
  - `origin/develop` (`3d95ec3`) güncel dalı merge edildi ve `workspaces/ai_perception/{STATUS,WORKLOG}.md` çakışmaları iki hattın kayıtları da korunarak çözüldü.
  - İlker'in PR #19 üzerindeki 8 review maddesi tamamlandı:
    1. `eval_ground_anomaly_baseline.py` içinde `background_mineralized_pocket` doğal jeolojik bozulma / nuisance alarm kaynağı olarak ayrıldı; birincil Recall/Precision yalnız 5 inert hedef sınıfı üzerinde hesaplandı (eski 6-sınıflı karşılaştırma ayrıca korundu).
    2. Operatör ekranında görünen toplam işaret sayısı (`markers_per_inert_target`) ve mükerrerleri ekstra alarm sayan `operator_screen_precision_with_duplicates` eklendi; B4/B5 durumlu küme birleştirme planı ve `duplicate_cluster_ratio <= 0.10` kabul kriteri belgelendi.
    3. Parametre seçim yöntemi ($\tau=0.28, \epsilon=0.45$ yalnız `val`; $N_{\min}=4$ `test` spike çiftleri sonrası ayarlandığı için tuned gözlem olduğu) ve tablo hedeflerinin post-hoc olduğu `EXP_GROUND_001/README.md` içine şeffaf biçimde yazıldı.
    4. Val birleşik belirsizlik kalibrasyonunun (`0.9474 < 0.95`) hedefin hafif altında kaldığı açıkça belirtildi (Inert-only: Val `1.0000`, Test `0.9737`).
    5. `degraded_rejection_rate` 0/0 durumunda `1.0000` yerine `null` / `N/A (0/0)` raporlanacak şekilde düzeltildi.
    6. `--data-root` argümanı ve `$IKA_DATA_ROOT` ortam değişkeni desteği eklendi.
    7. B4'te `ground_clustering.py`'nin `rover_perception` altına paylaşılan modül olarak taşınacağı not edildi.
- Doğrulama (actually run):
  - `eval_ground_anomaly_baseline.py --split all`:
    - Val (inert-only: 16 inert, 3 nuisance): TP 16, FP 4 (0 spurious + 4 nuisance), FN 0, Recall **1.0000**, Precision **0.8000**, F1 **0.8889**, CLE Mean **0.1347 m**, Screen Prec **0.5926** (27 işaret), Degraded **N/A (0/0)**.
    - Test (inert-only: 38 inert, 5 nuisance): TP 38, FP 6 (1 spurious + 5 nuisance), FN 0, Recall **1.0000**, Precision **0.8636**, F1 **0.9268**, CLE Mean **0.1321 m** (p95 **0.2151 m**), Unc Cal **0.9737**, Screen Prec **0.5758** (66 işaret), Degraded **1.0000 (2004/2004)**.
  - `--data-root` testi, `validate_repository.py` (115 JSON, 51 YAML, 16 XML, 527 link), `validate_person_history.py` (9 profil) ve `validate_hardware_state.py` 0 hata ile geçti.
- Çalıştırılmayan: Fiziksel saha testi (donanım henüz mevcut değil), canlı ROS 2 node'u (B4 kapsamında).
- Sonuç: B3 PR #19 review maddeleri DONE, merge'e hazır.
- Sonraki adım: PR #19 merge sonrası B4 `/perception/ground_anomalies` ROS 2 node'u.
- Handoff: None (B4 sonrası Oğuzhan R14 handoff'u).

## 2026-11-27 - AI-GSUI-001 Ground Station ekranında canlı tespit kontrolü

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar
- Görev: `AI-GSUI-001`, branch `feature/ai-gs-ui-live-check`
- Yapılanlar: develop'ta sim + dedektör → Gateway → mosquitto → `gs_backend` → Zeynep'in frontend'i (Node 22 konteyneri, `npm ci && npm run dev`) → başsız Chromium (Playwright 1.49) ekran görüntüsü. Host'a Node kurulmadı (Docker ile).
- Doğrulama (actually run): "KAMERA TESPİTLERİ" panelinde İnsan %95 ve İşaret nesnesi %91 "doğrulandı", kutular, `simulated` etiketi, model/veri sürümü; reddedilen 0. Görsel `sunum_gorselleri/6_ground_station_canli_tespit.png`.
- Çalıştırılmayan: insan gözüyle etkileşimli kullanım; 3B bulut sekmesi canlı (aktarım TBD, örnek dosya).
- Sonuç: develop'ta tespitler operatör ekranına ulaşıyor.
- Sonraki adım: `sim-v0.2`.
- Handoff: none.

## 2026-11-27 - AI-W09V01-001 `sim-v0.1` doğrulaması ve Ground Station arka ucuna canlı zincir

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar
- Görev: `AI-W09V01-001`, branch `feature/ai-w09-sim-v01`
- Yapılanlar: `sim-v0.1` etiketinden temiz worktree (`~/ika_data/sim_v01_check/IKA`); Docker dosyaları develop ile aynı. Testler; ayrıca develop'ta sim + dedektör + Gateway + mosquitto + `gs_backend` (Python 3.10 konteyneri, `uv run --locked`). Rapor §6.
- Doğrulama (actually run): `rover_perception` 33/33 ×3; symlink-install derleme OK; `test_sim_detections` modelli yol OK; `test_sim_colorized_points` OK (108 s). Arka uç: broker bağlı, son `perception_detections` person 0.948 / backpack 0.91, red sayaçları hepsi 0.
- Çalıştırılmayan: tarayıcı arayüzü (Node/npm yok); `sim-v0.2` (seçilmedi).
- Sonuç: `sim-v0.1` AI kısmı doğrulandı; R11 `sim-v0.1`'de yok.
- Sonraki adım: `sim-v0.2`.
- Handoff: Oğuzhan (sim-v0.2 listesine AI maddeleri önerisi, mesajla).

## 2026-11-27 - AI-EDGEFA-001 kenarı dikkate alan yanlış alarm (`EXP_FUSION_005`, MVP I18)

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar
- Görev: `AI-EDGEFA-001`, branch `feature/ai-exp-fusion-005-edge-fa`
- Yapılanlar: Ön kayıt `b98b115` (kural: tespit kutusunun ≥ %50'si aynı sınıftan nesnenin kırpılmış yansıtılmış kutusunda; eski kayıtlar kullanılmadı). Orkestratöre koşu başına sahne; değerlendiriciye `projected_box`/`inside_share`/`edge_false_alarms` + 3 birim testi. E1 düz 0.54 m/s, E2 0.46 rad/s, E3 0.92 rad/s.
- Doğrulama (actually run): F1e 0/48, 0/149, 0/64 → 3/3 geçti; eski kural aynı kayıtlarda 3/4/2. Recall 1.00. Testler 3/3.
- Çalıştırılmayan: gerçek kamera, karmaşık sahne.
- Sonuç: I18 DONE.
- Sonraki adım: W09 aday commit.
- Handoff: none.

## 2026-11-27 - AI-W08-001 W08 tespit yolu ölçümü gerçek Gateway ile (`EXP_AI_010`)

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar
- Görev: `AI-W08-001`, branch `feature/ai-exp-ai-010-w08`
- Yapılanlar: Oğuzhan R11'i bağladı (`c920a0e`, PR #36 merge). Ön kayıt `b7d296d`; S/T koşuları; eşleştirici sapması teşhis edildi (newest-wins Gateway'de "en eski eşi" seçmek aktarımı şişiriyor) → `match_newest` + test; doğrulama koşuları S2/T2 ön kaydı `d75fb16`; S2/T2. Oğuzhan'ın review notu (bool görüntü boyutu) düzeltildi + test. Koşu script'ine `BRIDGE=gateway`. W09 raporu §4b gerçek sonuçla.
- Doğrulama (actually run): S 4/4; T 2/4 (G3/G4 eşleştirici yapaylığı); S2 3/4 (G1 %1.33 > %1); T2 4/4. Şema hatası 0/1218. Aktarım p95 147–159 ms; kamera → MQTT p95 0.46–0.48 s; Gateway hızı 4.8–5.0 Hz.
- Çalıştırılmayan: radyo/Wi-Fi bağlantısı, Ground Station ekran gecikmesi, sürüm adayında tekrar.
- Sonuç: W08 ölçüldü.
- Sonraki adım: sürüm adayı.
- Handoff: Oğuzhan/Zeynep bilgi (sonuçlar).

## 2026-11-26 - AI-W08PROBE-001 W08 tespit yolu ölçüm aracı (MVP I17 parçası)

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar
- Görev: `AI-W08PROBE-001`, branch `feature/ai-w08-path-probe`
- Yapılanlar: `ai/tools/detection_path.py` (içerik + sıra eşleştirme, istatistik; 9 birim testi), `measure_detection_path.py` (ROS + MQTT dinleyici, Gateway'in şema yükleyici geri dönüşü), `stand_in_detection_bridge.py` (YALNIZ TEST: R11 çevirisi + çıplak MQTT yayını), `run_detection_path_check.sh` (headless sim + `detections:=true` + mosquitto 2.0.18 + nesneler + köprü + ölçüm; `BRIDGE=none` gerçek Gateway için). Rapor §4b.
- Doğrulama (actually run): ilk sürümde pencere kayması ve negatif aktarım yüzünden sahte "aktarılmadı/eşleşmedi" (~%5) — ham veriyle teşhis edilip düzeltildi. Son: durağan 379/379, dönüş 275/275, aktarılmayan 0, şema hatası 0, aktarım p50 ~1 ms; gerçek saat uçtan uca ≈ 0.25–0.36 s (durağan) / 0.34 s (dönüş), sim hızı 0.48–0.60×. Script repo sürümüyle 283/283.
- Çalıştırılmayan: gerçek Gateway ile ölçüm (R11 bağlantısı yok); Ground Station ekran gecikmesi.
- Sonuç: araç DONE; W08 ölçümü bekliyor.
- Sonraki adım: Oğuzhan R11'i bağlayınca `BRIDGE=none` ile ölçüm.
- Handoff: Oğuzhan (Gateway başlatma argümanı bilgisi).

## 2026-11-26 - AI-W09REPORT-001 W09 metrik raporu taslağı (MVP I17)

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar
- Görev: `AI-W09REPORT-001`, branch `feature/ai-w09-report`
- Yapılanlar: `docs/06_ai_perception/AI_METRICS_REPORT_W09.md`: çıktılar, model/veri sürümleri, EXP_AI_001–009 ve EXP_FUSION_001–004 sonuçları (her satır kayda bağlı), ön kayıtlı hedef sayıları, köpek gözlemi, mühendislik kontrolleri, gösterilmeyenler, W09 için kalanlar, sunum tablosu. `docs/06_ai_perception/README.md` bağlantısı.
- Doğrulama (actually run): sayılar deney README'leriyle tek tek karşılaştırıldı; `validate_repository.py`, `validate_person_history.py`.
- Çalıştırılmayan: sürüm adayı commit'inde yeniden koşu (aday yok); W08 ölçümü (R11 bağlantısı yok).
- Sonuç: Taslak DONE; I17 IN_PROGRESS.
- Sonraki adım: aday commit ve W08 ölçümü.
- Handoff: none.

## 2026-11-26 - AI-R11MAP-001 tespit → MQTT çevirisi (R11 AI payı, MVP I16)

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar
- Görev: `AI-R11MAP-001`, branch `feature/ai-r11-detections-mapping`
- Yapılanlar: `rover_gateway/detections.py` `detections_data(msg, width_px, height_px, model_version, dataset_version)` (zarfı Gateway ekler); `test/test_detections.py` 5 test (örnek paket 131 payload geri dönüşü + şema, boş dizi, çerçeve/boyut/sürüm yokken gönderme yok, kullanılamaz tespitler ve aralık sıkıştırma, bilinmeyen sınıf).
- Doğrulama (actually run): sim imajında `test_detections.py` 5/5; `rover_gateway` tam paket 3 koşu: 46/47, 47/47, 47/47 (kalan Oğuzhan'ın `test_anomaly_list_is_resent...`, tek başına 5/5).
- Çalıştırılmayan: Gateway bağlantısı ve Gazebo uçtan uca (Rover Core'da).
- Sonuç: I16 DONE.
- Sonraki adım: Oğuzhan incelemesi.
- Handoff: Oğuzhan (PR).

## 2026-11-26 - AI-BRINGUP-001 model ön sürümü, symlink düzeltmesi, `detections:=true` denemesi

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar
- Görev: `AI-BRINGUP-001`, branch `feature/ai-bringup-followup`
- Yapılanlar: Oğuzhan'ın 2026-11-24 kararları (ADR "R11/R15 Algılama") ve Zeynep'in PR #33/#34'ü okundu. `ai-models-v1` pre-release (`694b17c`, iki ONNX) yayınlandı; boş köke indirme denendi. `colorizer_node.py`/`detection_node.py` symlink-safe `sys.path` satırı. Sim imajı yeniden derlendi (`3364dccd86d3`). Dokümanlar `detections:=true`/`colorized_points:=true`. HANDOFF kapanışları: entegrasyon kararı, köpek gözlemi, örnek paket, renkli nokta alanları, C2; `_shared` 2026-11-23 symlink handoff'una yanıt.
- Doğrulama (actually run): indirme 2/2 sha256 ok (39 s); `ika-dev-ai`'da symlink-install ile iki launch modül hatasız açıldı; test kopyasında `perception_pythonpath()` kapalıyken `test_sim_detections.py` (dedektör çalıştı, `camera_front_optical_frame`) ve `test_sim_colorized_points.py` (168 s) OK.
- Çalıştırılmayan: takım arkadaşının makinesinde deneme.
- Sonuç: DONE.
- Sonraki adım: I16 R11 çevirisi.
- Handoff: Oğuzhan (`perception_pythonpath()` kaldırılabilir).

## 2026-11-25 - AI-TURNING-001 dönüşte algılama/renklendirme, yanlış alarmlar, test kararsızlığı (`EXP_FUSION_004`, MVP I15)

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar
- Görev: `AI-TURNING-001`, branch `feature/ai-exp-fusion-004-turning`
- Yapılanlar: Ön kayıt `ca6ccca` (15:42). EXP_FUSION_003 orkestratörü yeniden kullanılabilir yapıldı; değerlendiriciye yanlış alarm, `--min-eligible`, `--experiment`. T1 (0.46 rad/s) ve T2 (0.93 rad/s) kaydı. Yanlış alarmların sonradan incelemesi. `rover_perception` testlerindeki ara sıra hata yakalandı ve giderildi. STATUS ve OGRENME_REHBERI güncellendi.
- Doğrulama (actually run): T1 7/8 hedef (F1 kaldı); T2 P1/P2/C1 geçti, D1 yeterli veri yok (13/18 < 20), F1 kaldı. Kutu recall 0.995/0.996. 18 yanlış alarmın 18'i kenarda yarım görünen gerçek nesne; olmayan nesne 0/560 tarama. Testler: düzeltme öncesi 10 koşunun 1'inde `assert 2 == 1` (test_detection_node, ikinci model), sonrası 12 taze derlemede 33/33. Validatörler geçti.
- Çalıştırılmayan: kenar farkında yanlış alarm ölçüsü (yeni ön kayıt gerekir); gerçek donanım.
- Sonuç: I15 DONE.
- Sonraki adım: W09 raporu.
- Handoff: none.

## 2026-11-25 - AI-MOTION-001 hareket halinde algılama/konum/renklendirme (`EXP_FUSION_003`, MVP I14)

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar
- Görev: `AI-MOTION-001`, branch `feature/ai-exp-fusion-003-motion`
- Yapılanlar: Yöntem ve hedefler kayıttan önce commit/push (`a2e65a3`, 15:21). `record_detection_scans.py` sim gerçek pozunu en yakın damgadan alacak şekilde düzeltildi (hareket halinde 5–15 cm hatayı önler); yeni `record_colorized_clouds.py`, `EXP_FUSION_003/run_exp.py`, `ai/eval/eval_perception_motion.py`. Dört koşu: V0 statik, V1 0.25 m/s, V2 0.5 m/s, W1 dönüş.
- Doğrulama (actually run): V1/V2 tüm hedefler geçti (recall %100, destek %100, yatay hata ~0.16 m, kutu recall ≥ 0.994, bleed 0.015). W1: tespit/konum geçti (az uygun tarama: 3 kişi, 10 çanta), C1 kaldı: kutu hiç görüş alanına girmedi (senaryo tasarım hatası). 21 hedeften 20 geçti.
- Çalıştırılmayan: dönüşte renklendirme, bulanıklık/rolling shutter (sim yok), gerçek donanım.
- Sonuç: I14 DONE.
- Sonraki adım: W09 raporuna tablo; isteğe bağlı EXP_FUSION_004 (dönüşte kutu).
- Handoff: none.

## 2026-11-25 - AI-MODELDIST-001 model dağıtımı (MVP I13)

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar
- Görev: `AI-MODELDIST-001`, branch `feature/ai-i13-model-distribution`
- Yapılanlar: `ai/tools/fetch_models.sh` (release / `--from` / `--export`; kart sha256'sı tutmazsa kurmaz), `ai/models/README.md` (kartlar, sınıf sınırı, dosya edinme, başka makinede çalıştırma), `rover_perception/README.md` işaretçisi, Oğuzhan HANDOFF'una pre-release önerisi.
- Doğrulama (actually run): 7 durum: yerinde, export, boş kökte `--from` (iki model, sha ok), tekrar (korundu), bozuk dosya (kurulmadı, rc 1), yayınlanmamış release (açık mesaj, rc 1), hatalı argüman (rc 2).
- Çalıştırılmayan: release'ten gerçek indirme (yayınlanmadı); başka bir makinede uçtan uca açılış.
- Sonuç: IN_PROGRESS (Release yüklemesi Oğuzhan onayında).
- Sonraki adım: Oğuzhan onayı -> `gh release create ai-models-v1 --prerelease` + ekler; bir takım arkadaşında deneme.
- Handoff: Oğuzhan (güncellendi).

## 2026-11-25 - AI-PROBE-001 köpek keşif koşusu ve entegrasyon açığı HANDOFF

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar
- Görev: `AI-PROBE-001`, branch `feature/ai-dog-probe-integration-handoff`
- Yapılanlar: Headless sim + fine-tune dedektör; Fuel `GoogleResearch/Dog` (×3) 3.5 m önde. Sonuç: 228/228 karede `person` (maks 0.60); ağaç/kaya/kutu tespit yok. Görsel `sunum_gorselleri/5_...jpg`. Oğuzhan'a algılamanın bringup/imaj/model dağıtımı açığı HANDOFF'u; Zeynep'e gözlem HANDOFF'u; MVP_PLAN I12 notu.
- Doğrulama (actually run): yukarıdaki canlı koşu; kontrol olarak kişi+çanta eklendiğinde ikisi de her karede.
- Çalıştırılmayan: gerçekçi köpek modeli, farklı açılar/mesafeler, ön kayıtlı deney.
- Sonuç: DONE (bilgi + karar HANDOFF'ları).
- Sonraki adım: Oğuzhan entegrasyon kararı; İlker I12 kararı.
- Handoff: Oğuzhan, Zeynep.

## 2026-11-25 - AI-GSSAMPLE-001 Ground Station ortak örnek paketi (MVP I11, W07 hazırlığı)

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar
- Görev: `AI-GSSAMPLE-001`, branch `feature/ai-i11-ground-station-sample`
- Yapılanlar: Payload üretici ve PLY yazıcı/okuyucu (struct, numpy'siz), ROS kaydedici, headless kayıt script'i (önce nesnelere bakış, sonra 0.3 rad/s dönüş), host validator'ı, 4 birim testi; `ai/samples/ground_station_v0.1` (131 payload, 29 888 + 116 946 nokta, önizleme). Zeynep/Oğuzhan HANDOFF.
- Doğrulama (actually run): validator (şema 131/131, sha256, PLY); testler konteynerde 3 + 1 atlanan, host'ta 4/4 (şema dahil); repository validator.
- Çalıştırılmayan: Zeynep'in ekranında gösterim (W07), 3B aktarım protokolü (TBD).
- Sonuç: I11 DONE.
- Sonraki adım: Zeynep geri bildirimi; W08.
- Handoff: Zeynep (+Oğuzhan bilgi).

## 2026-11-25 - AI-LOCALIZE-001 tespit–LiDAR tutarlılığı ve 3B konum (`EXP_FUSION_002`, MVP I10, W05)

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar
- Görev: `AI-LOCALIZE-001`, branch `feature/ai-i10-detection-localization`
- Yapılanlar: Yöntem ve hedefler kayıttan önce commit/push (`8dbf114`). `localize.py` (+3 birim testi), `record_detection_scans.py`, `EXP_FUSION_002/run_exp.py` (headless sim + dedektör, 5 düzen spawn/kayıt/kaldır), `eval_detection_localization.py`. Konum yayını için ADR/şema önerisi HANDOFF. C2 HANDOFF'u güncel model/eşik bilgisiyle yenilendi.
- Doğrulama (actually run): `colcon test` 33/0/0; 158 kayıt, 283 eşleşen tespit; T1 %100, T2 medyan 0.154 / p95 0.175 m, T3 medyan 0.151 m — geçti; sapma işaretli: hep 0.12–0.16 m önde.
- Çalıştırılmayan: sürüş sırasında, örtülme altında, araç sınıfları, gerçek kalibrasyon.
- Sonuç: I10 DONE.
- Sonraki adım: PR merge; C2; Baran #19 incelemesi.
- Handoff: Oğuzhan + Zeynep (konum önerisi); Zeynep (C2 güncel).

## 2026-11-07 - AI-LEARN-001 öğrenme rehberi ve Gazebo algılama demosu

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar
- Görev: `AI-LEARN-001`, branch `feature/ai-learning-guide`
- Yapılanlar: `people/mustafa_ilker_cinar/OGRENME_REHBERI.md` (proje, ekip, mimari, parçalar ve durumları, ortamlar, Gazebo/RViz kullanımı, I0–I9/I6 kronolojisi, AI kavramları, takvim, sözlük). Demo araçları: `ai/tools/demo_perception.sh` (tek komut), `detection_viewer.py` (salt-okunur pencere), `spawn_test_objects.sh` (test-only nesneler), `rover_perception/rviz/perception_demo.rviz`. Yerel override'a PRIME/ekran ayarları (Git dışı).
- Doğrulama (actually run): Gazebo GUI NVIDIA'da (`nvidia-smi`: `ign gazebo gui`); demo script `start` baştan sona; ekran görüntüsünde tespit penceresi insan+çanta, RViz'de renkli noktalar.
- Çalıştırılmayan: rehberdeki teleop adımı bu oturumda klavyeyle denenmedi (komut SIM_MANUAL_CHECKLIST'ten).
- Sonuç: DONE.
- Sonraki adım: PR merge; İlker'in onayıyla C2/W05.
- Handoff: Oğuzhan (symlink-install izinleri, xhost komutu).

## 2026-11-07 - AI-COLORIZE-001 ön kamera RGB–LiDAR renklendirme (`EXP_FUSION_001`, MVP I6)

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar
- Görev: `AI-COLORIZE-001`, branch `feature/ai-i6-colorized-points`
- Yapılanlar: Alan düzeni HANDOFF'u (Zeynep/Oğuzhan). `colorize.py` (izdüşüm, örtülme, renk, PointCloud2 yardımcıları), `colorizer_node.py` (en yeni tarama, lidar(t_scan)->map->kamera(t_image), açık politika ve sayaçlar), launch/config, birim + ROS testleri, `eval_colorization.py`. Test süreleri soğuk açılış için uzatıldı.
- Doğrulama (actually run): `colcon test` 29 test; Gazebo canlı ~10 dk (4050 taramada 2992 yayın, %26 zaman farkı politikasıyla atlandı); EXP_FUSION_001 42 tarama: kutu recall 0.993, 0.009 px; 1°/5 cm hatada 0.97.
- Çalıştırılmayan: sürüş sırasında ölçüm, fiziksel kalibrasyon, Ground Station gösterimi.
- Sonuç: I6 DONE.
- Sonraki adım: Zeynep/Oğuzhan yanıtı; sonraki plan.
- Handoff: Zeynep/Oğuzhan (alan düzeni).

## 2026-11-07 - AI-DEPLOY-001 fine-tune modelinin node'a dağıtımı (`EXP_AI_009`, MVP I9)

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar
- Görev: `AI-DEPLOY-001`, branch `feature/ai-i9-finetune-deploy`
- Yapılanlar: Kurallar önceden commit/push (`5b79947`). Fine-tune ONNX export (sha256 `3d5ab2c9…`, 5 logit); logit eşlemesi deneysel belirlendi (0..3 = person, car, truck, backpack). Model kartları `ai/models/`; node ve değerlendirici kartı okuyor; launch `model:=finetuned|zeroshot`. Gateway HANDOFF'una not.
- Doğrulama (actually run): eşdeğerlik geçti (AP Δ 0.0005, 385/385); eşik val'de 0.40; `colcon test` 16/0/0 (6 koşuda 1 tekrarlanamayan hata); Gazebo canlı fine-tune 436/436 insan + sırt çantası, zero-shot 0/208 sırt çantası; Ctrl+C temiz.
- Çalıştırılmayan: Jetson/TensorRT, fiziksel kamera, Gateway uçtan uca.
- Sonuç: I9 DONE; varsayılan model fine-tune.
- Sonraki adım: I6.
- Handoff: Oğuzhan (Gateway sürüm meta verisi) notu güncellendi.

## 2026-11-07 - AI-FINETUNE-002 `dataset_v0.2` ile fine-tune (`EXP_AI_008`, MVP I8)

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar
- Görev: `AI-FINETUNE-002`, branch `feature/ai-i8-finetune-v0.2`
- Yapılanlar: Kabul kriterleri eğitimden önce commit/push (`a9bc0b8`). `export_rfdetr_mix.py` (versiyonlu dataset'lerden karışık RF-DETR düzeni), `train_rfdetr.py --layout`. RF-DETR-N 10 epoch, v0.2 train 1000 + v0.1 train 2000; seçim karışık val (en iyi epoch 5). İlk başlatma oturum kapanınca checkpoint'siz kesildi, değişmeden yeniden başlatıldı.
- Doğrulama (actually run): aynı ortamda ft/zs, v0.2 ve v0.1 test: üç kriter geçti; 0.5 eşiğinde v0.2 backpack recall 0.18→0.90, truck precision 0.97→0.67.
- Çalıştırılmayan: ONNX export/eşdeğerlik, node sınıf eşlemesi, val'de yeni eşik, ikinci seed.
- Sonuç: I8 DONE; fine-tune aday, node değişmedi.
- Sonraki adım: I6; dağıtım İlker onayıyla.
- Handoff: None.

## 2026-11-04 - AI-DATASET-002 `dataset_v0.2` (Gazebo render) ve `EXP_AI_007` (MVP I5 ikinci dilim)

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar
- Görev: `AI-DATASET-002`, branch `feature/ai-i5-dataset-v0.2`
- Yapılanlar: Kararlar İlker'de (aynı 4 sınıf; train/val/test ~1500). `build_sim_dataset.py` (render/assemble): kanonik dünya değiştirilmeden, RGB + `boundingbox_camera` rig, sürümü sabit CC0/CC-BY Fuel modelleri, sahne başına tohumlu yerleşim, test havuzu görülmemiş modeller. Önizleme ile 19 model kontrol edildi; Hatchback red/blue Hatchback ile aynı render olduğu için çıkarıldı (sızıntı). İlk render 0 truck üretti (yerleşim kısıtı); ayarlar düzeltildi, ilk render atıldı, `unplaced` kayda eklendi; servis zaman aşımı için tekrar eklendi.
- Doğrulama (actually run): `validate_dataset.py dataset_v0.2 --with-data --check-images` (1503 checksum); EXP_AI_007: val AP 0.492, test AP 0.608; val'de seçilen eşik 0.5 (F1 0.753 vs en iyi 0.754).
- Çalıştırılmayan: fine-tune, mesafe bazlı analiz, gerçek görüntü.
- Sonuç: I5 DONE.
- Sonraki adım: I6; v0.2 fine-tune İlker onayıyla.
- Handoff: None.

## 2026-11-04 - AI-OPPOINT-001 eşik değerinde precision/recall (`EXP_AI_006`)

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar
- Görev: `AI-OPPOINT-001`, branch `feature/ai-operating-point`
- Yapılanlar: `ai/eval/operating_point.py` (kayıtlı COCO tespitlerinden sabit eşiklerde sınıf bazında P/R/F1; model çalıştırmaz). EXP_AI_004 ONNX tespitleriyle 0.30–0.70.
- Doğrulama (actually run): eşik 0.5 micro P 0.929 / R 0.593 / F1 0.724; F1 en yüksek 0.35 (0.757). İlk koşuda sınıf kimliği hatası (COCO id yerine dataset id) truck/backpack'i 0 gösterdi; düzeltildi, girdi sha256'ları kayıtlı.
- Çalıştırılmayan: sim/saha görüntüsünde eşik seçimi (dataset_v0.2).
- Sonuç: DONE; varsayılan 0.5 korundu ve belgelendi.
- Sonraki adım: I5 ikinci dilim `dataset_v0.2`.
- Handoff: None.

## 2026-11-04 - AI-SIMLIVE-001 Gazebo canlı test ve en yeni kare politikası (MVP I5 ilk dilim)

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar
- Görev: `AI-SIMLIVE-001`, branch `feature/ai-i5-gazebo-live`
- Yapılanlar: `latest_frame.py` (tek yuvalı en yeni kare tamponu) + worker thread; düşen bayat kareler sayılıyor. Ctrl+C'de çift SIGINT ile `destroy_node` ortasında ölme hatası (I4'ten beri) ve kapanışta uçuştaki publish hatası düzeltildi. `EXP_AI_005`.
- Doğrulama (actually run): colcon build/test 10/0/0; `rover_bringup sim.launch.py headless:=true` + node `use_sim_time:=true` 60 s: tek yayıncı, state_reliable, frame doğru, 7.1 Hz çıkış, görüntü yaşı 170 ms ort., 0 tespit (sahnede hedef sınıf yok); SIGINT temiz kapanış 334 ms. 15 Hz replay I4/I5 dönüşümlü ×2: yaş 407/416 -> 136/137 ms, çıkış 10.5–11.1 -> 9.8–10.0 Hz.
- Çalıştırılmayan: hedef sınıflı sim nesneleri (dataset_v0.2), Gateway, GPU/TensorRT, Jetson, sürüş sırasında test.
- Sonuç: I5 ilk kabul kriteri DONE; `dataset_v0.2` kaldı.
- Sonraki adım: `dataset_v0.2`.
- Handoff: None (yeni yok).

## 2026-11-04 - AI-DETNODE-001 `/perception/detections` node (MVP I4)

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar
- Görev: `AI-DETNODE-001`, branch `feature/ai-i4-detections-node`
- Yapılanlar: `rover_perception` node + ortak `rfdetr_onnx.py` modülü, launch/config/testler; topic/QoS/frame registry'den; salt-okunur `model_version`/`dataset_version`/`model_sha256`. Modül setuptools'suz CMake ile kuruluyor (imaj setuptools/packaging çatışması).
- Doğrulama (actually run): colcon build/test 6/0/0; launch + 1280x720@15 Hz replay: tek yayıncı, state_reliable QoS, doğru parametreler, ~8.6 Hz çıkış; eval refactor byte-identical.
- Çalıştırılmayan: Gazebo canlı, Gateway, GPU/TensorRT, Jetson.
- Sonuç: DONE (I4).
- Sonraki adım: I5 Gazebo kamera canlı testi.
- Handoff: Oğuzhan (Gateway sürüm meta verisi), Oğuzhan/Baran (imaj setuptools).

## 2026-11-04 - AI-ONNX-001 RF-DETR-N ONNX ve `EXP_AI_004` (MVP I3)

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar
- Görev: `AI-ONNX-001`, branch `feature/ai-i3-onnx`
- Yapılanlar: RF-DETR-N ONNX export (opset 17, FP32); `rfdetr`siz ön/son işlemli onnxruntime değerlendiricisi; PyTorch eşdeğerlik kontrolü; aynı ortamda zamanlama. Ekip imajı değişmedi (`exp_ai_004` kilitli ortam).
- Doğrulama (actually run): ONNX AP 0.4044 = PyTorch; 1037 güvenli tespit birebir (min IoU 0.9997); PyTorch GPU 17.4 ms, ORT CPU 77–90 ms; repository validator'ları.
- Çalıştırılmayan: ONNX GPU/TensorRT, FP16/INT8, Jetson, ROS node, Gazebo.
- Sonuç: DONE (I3).
- Sonraki adım: I4 `/perception/detections` node.
- Handoff: None.

## 2026-11-02 - AI-GROUND-001 ground_anomaly_dataset_v0.1 spesifikasyonu ve validasyonu (MVP B1)

- İnsan sorumlu: Baran Azabağaoğlu
- Çalışan: Baran Azabağaoğlu, Baran'ın talebi ve onayıyla
- Görev: `AI-GROUND-001`, branch `feature/ai-ground-anomaly-dataset`
- Yapılanlar: Baran Azabağaoğlu AI/Perception Hat B (Zemin anomalisi hattı) görev sahipliğini kabul etti. `ground_anomaly_dataset_v0.1` mimarisi kuruldu: `README.md`, `build_config.yaml` (master seed `20261102`), `metadata/{schema.yaml,target_types.yaml,metrics_definition.yaml,licenses.md,provenance.csv,stats.yaml,checksums.sha256}` ve `splits/{train.txt,val.txt,test.txt}` (12 train, 4 val, 6 test senaryosu). `ai/datasets/tools/build_ground_anomaly_dataset.py` ile 235.163 normalize gözlem ve 82 inert hedef içeren sentetik test fixture'ı üretildi. `validate_ground_dataset.py` ile sıfır veri sızıntısı (disjointness), schema sınırları, SHA-256 bütünlüğü ve güvenlik kuralları (yalnız `suspected_hazard` ve `scanned_no_indication`, asla 'mine' veya 'cleared' yok) doğrulandı.
- Doğrulama (actually run): `python ai/datasets/tools/build_ground_anomaly_dataset.py` (exit 0; 22 senaryo, 235.163 kayıt, 82 hedef); `python ai/datasets/tools/validate_ground_dataset.py ai/datasets/ground_anomaly_dataset_v0.1` (exit 0; tüm kontroller PASS).
- Çalıştırılmayan: ROS 2 node çalıştırma, Gazebo canlı sensör entegrasyonu, Jetson testi.
- Sonuç: DONE (MVP B1).
- Sonraki adım: B2/B3 offline filtreleme ve kümeleme baseline'ı (`EXP_GROUND_001`).
- Handoff: Oğuzhan Elmas (R3 sentetik dedektör parametreleri ile tam uyum sağlandı).

## 2026-10-26 - AI-BASELINE-001 `EXP_AI_003` fine-tune; I2 DONE

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar
- Görev: `AI-BASELINE-001`, branch `feature/ai-i2-finetune`
- Yapılanlar: RF-DETR-N 10 epoch fine-tune (71 dk, 2.7 GB VRAM); val mAP epoch 1'de zirve (0.435) sonra düşüş. Fine-tuned test AP 0.391 < zero-shot 0.404. Değerlendiriciye fine-tuned sınıf eşlemesi. Mevcut görsel model: zero-shot RF-DETR-N.
- Doğrulama (actually run): eğitim exit 0; test değerlendirmesi temiz commit `638f660`; aynı ortamda zero-shot kontrol byte-identical; repository validator'ları.
- Çalıştırılmayan: hiperparametre taraması, çoklu seed, ONNX, Jetson, Gazebo.
- Sonuç: DONE (I2).
- Sonraki adım: I3 ONNX export (`EXP_AI_004`).
- Handoff: None.

## 2026-10-22 - AI-BASELINE-001 RF-DETR-N seçimi ve fine-tune hazırlığı (MVP I2)

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar; seçim İlker yetkisiyle
- Görev: `AI-BASELINE-001`, branch `feature/ai-i2-finetune`
- Yapılanlar: RF-DETR-N seçildi (YOLOX-S yedek). `rfdetr[train]` ayrı kilitli ortamda (`exp_ai_003`); `export_rfdetr_layout.py`, `train_rfdetr.py`. Eğitim paketleri ekip imajına girmiyor.
- Doğrulama (actually run): ortam importları; layout 8000/1000/1994; 1 epoch probe batch 4x4 sığdı (3.2/4 GB), ~12 dk/epoch.
- Çalıştırılmayan: tam `EXP_AI_003`, test değerlendirmesi, ONNX.
- Sonuç: PARTIAL; eğitim bilgisayar açıkken başlatılacak.
- Sonraki adım: `EXP_AI_003` 10 epoch.
- Handoff: None.

## 2026-10-22 - AI-BASELINE-001 `EXP_AI_002` aday karşılaştırması (MVP I2)

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar; plan İlker onaylı
- Görev: `AI-BASELINE-001`, branch `feature/ai-i2-candidates`
- Yapılanlar: YOLOX-S (kaynak `6ddff48`, PYTHONPATH) ve RF-DETR-N (`rfdetr==1.11.2`) deneye özel kilitli ortamda (`~/ika_data/pyenv/exp_ai_002`, lock dosyası repo'da) kuruldu; ekip imajı değişmedi. `ai/eval/eval_candidates_coco.py`; `EXP_AI_002` kaydı.
- Doğrulama (actually run): test 1994 görsel, temiz commit `c72fad3`: YOLOX-S AP 0.363 (32.0 ms, 84 MB); RF-DETR-N AP 0.404, backpack 0.223 (40.2 ms, 154 MB); ağırlık hash'leri doğrulandı; repository validator'ları.
- Çalıştırılmayan: fine-tune, ONNX, Jetson, eşit skor eşiği koşusu, diğer varyantlar.
- Sonuç: PARTIAL (aday seçimi İlker'de).
- Sonraki adım: aday seçimi -> `Dockerfile.ai` bağımlılıkları -> `EXP_AI_003` fine-tune.
- Handoff: None.

## 2026-10-21 - AI-BASELINE-001 `EXP_AI_001` ve pycocotools (MVP I2)

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar; plan İlker onaylı
- Görev: `AI-BASELINE-001`, branch `feature/ai-i2-baseline`
- Yapılanlar: I1 PR #4 `3357ad8` ile kapandı. `Dockerfile.ai`'ye `pycocotools==2.0.11` ayrı katmanda eklendi; yeni taban imaj digest'i nedeniyle tam rebuild + yeniden doğrulama. `ai/eval/eval_torchvision_coco.py`; `EXP_AI_001` torchvision Faster R-CNN MobileNetV3-FPN zero-shot.
- Doğrulama (actually run): yeni imaj import/CUDA kontrolü; `EXP_AI_001` test AP 0.273 / AP50 0.495 (backpack 0.100), laptop 42.9 ms ort., 313 MB VRAM; iki koşu byte-identical; repository validator'ları.
- Çalıştırılmayan: YOLOX-S/RF-DETR-N, fine-tune, ONNX, Baran rebuild, Jetson.
- Sonuç: PARTIAL (I2 sürüyor).
- Sonraki adım: `EXP_AI_002`.
- Handoff: Baran (rebuild), Oğuzhan (digest sabitleme önerisi).

## 2026-10-21 - AI-DATASET-001 görsel `dataset_v0.1` (MVP I1)

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar; kararlar İlker'in onayıyla
- Görev: `AI-DATASET-001`, branch `feature/ai-dataset-v0.1`
- Yapılanlar: COCO 2017'den `person/car/truck/backpack` alt kümesi; NoDerivs lisanslar hariç; test = val2017 uygun görsellerin tamamı (1994), train/val = seed `20261021` ile 8000/1000. Git'te tanım/metadata (`ai/datasets/dataset_v0.1/`), veri `~/ika_data`. Build/validator script'leri `ai/datasets/tools/`.
- Doğrulama (actually run): host Python 3.12 ve `ika-dev-ai` Python 3.10.12 build byte-identical; `validate_dataset.py --with-data --check-images` 10997 checksum; negatif örtüşme/yasak sınıf testleri reddedildi; container'da 10994 görsel decode/boyut 0 hata; repository validator'ları geçti.
- Çalıştırılmayan: Model/metrik (I2), görsel gözle inceleme, Baran makinesinde tekrar üretim, CI'da veri kontrolü.
- Sonuç: Implementation DONE; PR #3 (`b6c93e6`) sonrası `develop` birleştirildi, `develop`a PR ile teslim ediliyor.
- Sonraki adım: `develop`a PR; ardından I2 `EXP_AI_001`.
- Handoff: Zeynep (sınıf listesi).

## 2026-10-21 - AI-PLAN-001 iş bölümü ve AI-DATASET-001 açılışı

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar, İlker'in talebi ve kararlarıyla
- Görev: `AI-PLAN-001`, branch `feature/ai-workplan-record-sync`
- Yapılanlar: Çekirdek iş iki hatta eşit bölündü (İlker görsel, Baran zemin anomalisi; Baran onayı HANDOFF'ta). B hattı için yalnız test amaçlı offline fixture üreteci kararı ve Oğuzhan R3 hizalama handoff'u. İlker MVP planı oluşturuldu. `ACTIVE_TASK.md` iki hatlı yapıldı; Hat I `AI-DATASET-001` ACTIVE. Eskimiş HANDOFF satırı temizlendi.
- Doğrulama: Repository validator'ları yerelde; kod/dataset/model değişikliği yok.
- Sonuç: DONE (planlama); AI-DATASET-001 ACTIVE. Teslim: PR #3, entegre commit `b6c93e6` (2026-10-21, İlker merge etti).
- Sonraki adım: `dataset_v0.1` kaynak/lisans/sınıf araştırması.
- Handoff: Baran (iş bölümü onayı), Oğuzhan (R3 fixture hizalaması).

## 2026-10-21 - AI-ENV-001 delivery record synced to `7a9beeb`

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar, İlker'in talebiyle
- Görev: `AI-ENV-001` kayıt düzeltmesi, branch `feature/ai-env-record-sync`
- Yapılanlar: PR #1 (`feature/ai-env-pin`) 2026-10-09'da İlker tarafından merge edilmiş; merge commit `7a9beeb` `origin/develop` üzerinde, CI `validate` geçti, branch silinmiş (`gh pr view/checks 1` ve `git branch -r --contains e057fd3` ile doğrulandı). `ACTIVE_TASK.md`/`STATUS.md` güncellendi; aşağıdaki eski kayıttaki `LOCAL_ONLY_NOT_SHARED` cümlesi silinmeden tarihli teslim notu eklendi. Kişisel günlükte hatalı başlık saati ve doğrulanamayan "3.64 GB" imaj boyutu için CORRECTION kaydı açıldı.
- Doğrulama: Git/`gh` kanıtı; repository validator'ları (PR kanıtında). Kod/imaj değişmedi.
- Sonuç: DONE (kayıt düzeltmesi).
- Sonraki adım: İlker/Baran ilk mine-aware-era AI görevini gerçek sahibiyle açar.
- Handoff: None.

## 2026-10-16 - Ground-anomaly evidence boundary assigned to İlker + Baran

- İnsan sorumlu: Oğuzhan Elmas; ortak mimari sahibi. Gelecek implementation sahipleri Mustafa İlker Çınar ve Baran Azabağaoğlu.
- Çalışan: Oğuzhan Elmas; kullanıcı talebiyle ortak mimari/dokümantasyon çalışması
- Görev: `MINE-SURVEY-ARCH-013`
- Yapılanlar: İlker/Baran için `/sensors/ground_detector/reading` + TF/localization girdisinden versioned filtering/clustering ile `/perception/ground_anomalies` üretme sınırı, dataset kaynakları ve metrikler yazıldı. Çıktı yalnız suspected indication'dır; AI confirmed-mine/cleared state veremez ve aracı doğrudan süremez.
- Contract etkisi: ROS `1.2.0`; `GroundAnomalyArray` canonical custom message. Exact detector/model/dataset yoktur.
- Doğrulama: Interface build ve statik contract kontrolleri geçti; model, dataset, inference ve saha testi yapılmadı.
- Sonuç: Ortak teslim; İlker veya Baran'ın implementation yaptığı anlamına gelmez.
- Sonraki adım: Gerçek görev sahibiyle deterministic baseline + `ground_anomaly_dataset_v0.1` taskı açmak.

## 2026-10-16 - Active ownership corrected to İlker + Baran

- İnsan sorumlu: Oğuzhan Elmas; takım/rol koordinasyonu
- Çalışan: Oğuzhan Elmas; kullanıcı talebiyle repository bağlamı güncellemesi
- Görev: `TEAM-ROLE-ELECTRICAL-012`
- Yapılanlar: Muhammed Ali aktif projeden çıkarıldı; Baran AI/Perception'a döndü ve İlker ile eş sorumlu oldu. Registry, profiles, onboarding, workspace, runtime ve validators güncel role bağlandı.
- Tarihçe politikası: Aşağıdaki 2026-10-14 kaydı gerçekleşmiş repository değişikliğinin tarihsel kanıtıdır fakat aktif ownership kaynağı değildir; bu kayıt onu supersede eder.
- Contract etkisi: ROS 1.1.1, MQTT 1.0.0 ve `/perception/detections` sözleşmesi değişmedi.
- Sonuç: Aktif sahipler İlker + Baran; teknik AI implementation yapılmadı.
- Sonraki adım: İlk dataset/detection görevi gerçek sahibiyle açılır.

## 2026-10-14 - Active AI/Perception ownership reassigned to İlker + Muhammed Ali

- İnsan sorumlu: Oğuzhan Elmas; takım/rol koordinasyonu
- Çalışan: Oğuzhan Elmas; kullanıcı talebiyle repository bağlamı güncellemesi
- Görev: `TEAM-ROLE-REALIGN-011`
- Yapılanlar: Mustafa İlker Çınar'ın AI/Perception eş sorumlusu Muhammed Ali Taştan olarak kaydedildi. Muhammed Ali için kişi profili, boş başlangıç faaliyet günlüğü, runtime kimliği (`ROS_DOMAIN_ID=45`, `GZ_PARTITION=ika_muhammed_ali`, `ROVER_ID=ika-dev-muhammed-ali`) ve environment şablonu oluşturuldu; onboarding, workspace, takım tablosu ve validator bağlantıları güncellendi.
- Tarihçe politikası: Baran'ın bu dosyadaki 2026-10-14 öncesi AI/Perception kayıtları tarihsel kanıt olarak korunur; yeniden adlandırılmaz veya Muhammed Ali'ye aktarılmaz. Bu tarihten sonraki yeni AI/Perception görevleri yalnız gerçek insan sahibinin kişisel günlüğüne yazılır.
- Contract etkisi: ROS 1.1.1, MQTT 1.0.0, topic/frame/schema adları ve Fake/Gazebo/Physical parity değişmedi.
- Doğrulama: Kişi registry, onboarding/workspace sahipliği ve Muhammed Ali runtime profili validatorlarla kontrol edildi; model, dataset, Jetson, kamera veya fiziksel donanım testi yapılmadı.
- Sonuç: DONE; aktif sahipler İlker + Muhammed Ali.
- Sonraki adım: İlker ve Muhammed Ali görev sahibini açıkça seçerek ilk dataset/detection baseline görevini feature branch'te açar.
- Handoff: Baran'ın yeni teknik alanı `workspaces/ground_station/`; Muhammed Ali bu workspace'in yeni eş sorumlusudur.

## 2026-10-09 - AI-ENV-001 laptop AI image pinned and GPU-verified

- İnsan sorumlu: Mustafa İlker Çınar
- Çalışan: Mustafa İlker Çınar with İlker; İlker wrote the pip pin line, Mustafa İlker Çınar fixed the `ppython3` typo, updated comments/docs and ran verification.
- Görev: `AI-ENV-001` on branch `feature/ai-env-pin`
- Başlangıç durumu: Unpinned pip install pulled torch 2.14.1 (CUDA 13.0) and NumPy 2.2.6; `import cv2` failed (Jammy OpenCV/cv_bridge built for NumPy 1.x) and `torch.cuda` failed with host driver 535 (CUDA 12.2).
- Yapılanlar: Host driver upgraded by İlker to `nvidia-driver-595-open` (595.99.02, CUDA 13.2). `Dockerfile.ai` pip line pinned to `numpy<2`, torch 2.14.1, torchvision 0.29.1, onnx 1.23.2, onnxruntime 1.23.2; comment documents driver >= 580 requirement. `DOCKER_AND_DEVCONTAINER.md` updated.
- Etkilenen dosyalar: `docker/Dockerfile.ai`, `docs/04_software/DOCKER_AND_DEVCONTAINER.md`, AI workspace records.
- Doğrulama (actually run): Image rebuild exit 0 (3.64 GB). In `ika-dev-ai` via Compose `ai` profile + local `gpus: all` override, profile ilker (domain 42, `ika_ilker`, `ika-dev-ilker`): numpy 1.26.4, cv2 4.5.4, torch 2.14.1+cu130 `cuda.is_available()=True` on RTX 3050 Ti Laptop GPU, 2048x2048 CUDA matmul finite, cv_bridge 1280x720 bgr8 conversion, `vision_msgs/Detection2DArray` import, onnx/onnxruntime 1.23.2 import. `interfaces/tests/validate_repository.py` passed (19 JSON, 17 YAML, 11 XML, 128 links / 172 Markdown).
- Çalıştırılmayan: `validate_examples.py` (jsonschema not in AI image; schemas unchanged); Baran's machine; AI Dev Container (`.devcontainer/ai-perception`) open-in-VS Code path; Jetson.
- Sonuç: DONE (laptop environment only; not Jetson evidence)
- Açık risk/TBD: onnxruntime is CPU-only in this image (no CUDA EP); acceptable for export checks, GPU ORT/TensorRT belongs to the Jetson stack (JetPack TBD). Hosts with driver < 580 get CPU-only torch. 4 GB VRAM limits training batch/model size.
- Git teslimi: `feature/ai-env-pin`, commit `e057fd3` + merge of `origin/develop` `7a1c16a`; LOCAL_ONLY_NOT_SHARED until pushed and merged into `develop`. [2026-10-21 delivery note: superseded — PR #1 merged into `develop` by İlker on 2026-10-09 11:27 +03; integrated commit `7a9beeb` verified on `origin/develop`; see newer `AI-ENV-001` CORRECTION record.]
- Sonraki adım: Push branch and open PR into `develop`; then open `dataset_v0.1` task.
- Handoff: None (Baran should rebuild `ika-dev-ai` after merge and confirm host driver >= 580 if using GPU).

## 2026-10-07 - No-camera/no-Jetson hardware gate recorded

- İnsan sorumlular: Mustafa İlker Çınar + Baran Azabağaoğlu
- Çalışan: Mustafa İlker Çınar; cross-cutting documentation task
- Görev: `MECH-DIGITAL-TWIN-003`
- Yapılanlar: No camera or Jetson is selected/available; Jetson Orin Nano assumption removed. AI team supplies workload/FOV/resolution/interface/benchmark requirements to H0-H2; exact board/JetPack and camera enter the BOM only after cross-review and then go to Ahmet's CAD package. Laptop AI and Jetson deployment images remain separate.
- Doğrulama: Detection schema/repository checks passed; no model, camera, GPU or Jetson test was performed or attributed to İlker/Baran.
- Sonuç: DONE for documentation boundary.
- Sonraki adım: Assign actual task owner and produce dataset v0.1/offline baseline plus hardware requirements.

## 2026-10-02 - Exact AI/Perception contract guide added

- İnsan sorumlular: Mustafa İlker Çınar + Baran Azabağaoğlu
- Çalışan: Mustafa İlker Çınar; user-requested architecture/documentation task
- Görev: `HOST-ROLE-CONTRACT-002`
- Yapılanlar: Exact front-camera inputs, optical frame/QoS, `vision_msgs` detection output, Gateway ownership, separate İlker/Baran environment templates, laptop-vs-Jetson boundary and mandatory session record loop documented.
- Etkilenen dosyalar: AI onboarding, `CONTRACT_USAGE.md`, topic/MQTT registries and detection schema/example.
- Doğrulama: Detection fixture passed JSON Schema validation; no model/GPU/Jetson/camera test run.
- Sonuç: DONE (documentation/contract only)
- Açık risk/TBD: Camera model, classes/dataset and JetPack stack.
- Sonraki adım: Assign İlker or Baran and open `dataset_v0.1` baseline task.
- Handoff: None.

## 2026-09-28 - İlker ve Baran alanları birleştirildi

- İnsan sorumlular: İlker + Baran
- Çalışan: Mustafa İlker Çınar; proje dokümantasyon görevi
- Görev: `DOC-WORKSTREAMS-001`
- Başlangıç durumu: İlker ve Baran için ayrı kişi klasörleri vardı; ikisinde de yalnızca başlangıç şablonları bulunuyordu.
- Yapılanlar: İki kişi klasörü tek `workspaces/ai_perception/` teknik bölümünde birleştirildi; her görev için gerçek görev sahibini yazma alanı eklendi.
- Etkilenen dosyalar: Önceki `workspaces/ilker/` ve `workspaces/baran/`; güncel alan `workspaces/ai_perception/`.
- Kararlar: Bölüm ortak kalacak; Gazebo runtime profilleri paralel test izolasyonu için kişi bazında ayrı kalacak.
- Doğrulama: Eski iki klasörde teknik uygulama veya aktif görev olmadığı doğrulandı.
- Sonuç: DONE
- Sonraki adım: İlk AI görevinin sahibini, model/dataset/config dosyalarını ve kabul kriterlerini yazmak.
- Handoff: None

## 2026-09-28 - Önceki başlangıç kayıtlarının özeti

- İlker ve Baran için ayrı çalışma alanları ekip tarafından hazırlanmıştı.
- Her iki alan da `PLANNING/IDLE` durumundaydı.
- Model, dataset, Gazebo veya ROS2 testi çalıştırılmamıştı.
- İnsan ekip üyelerine tamamlanmış teknik iş atfedilmemişti.

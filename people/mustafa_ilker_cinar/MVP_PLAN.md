# Mustafa İlker Çınar — MVP Planı

Current MVP: I20
Son güncelleme: 2026-10-21
Çalışma modu: `SIMULATION_PRIMARY_PHYSICAL_PREINTEGRATION`; Jetson reported-present/unverified, cameras/LiDAR/detector absent ([CURRENT_HARDWARE_STATE.md](../../docs/03_hardware/CURRENT_HARDWARE_STATE.md))

Bu dosya İlker'in AI/Perception işlerinin sıralı, küçük ve tek tek test edilebilir MVP'lere bölünmüş halidir. Hangi AI açılırsa açılsın **nerede kalındığını ve sıradaki işi buradan okur.** Ayrıntılı geçmiş [AI_WORKLOG.md](AI_WORKLOG.md) içindedir; bu dosya ileriye dönük plandır. Plan İlker'in 2026-10-21 talebi ve onayıyla oluşturuldu.

## İş Bölümü (İlker + Baran)

AI/Perception iki çekirdek akışa eşit bölünmüştür (İlker'in önerisi; Baran'ın onayı `workspaces/ai_perception/HANDOFF.md` üzerinden bekleniyor):

| Hat | Sahip | Akış | Çıktı topic'i | Dataset / deney |
| --- | --- | --- | --- | --- |
| I | Mustafa İlker Çınar | Görsel algılama (ön RGB kamera) | `/perception/detections` | `dataset_v0.1`, `EXP_AI_###` |
| B | Baran Azabağaoğlu | Zemin anomalisi kanıt hattı | `/perception/ground_anomalies` | `ground_anomaly_dataset_v0.1`, `EXP_GROUND_###` |

Ortak kurallar: her iki kişi diğerinin PR'ını review eder; `docker/Dockerfile.ai` ve `rover_perception` paket yapısı gibi ortak dosyalara ilk ihtiyaç duyan, değişikliği `ACTIVE_TASK.md` içinde "Ortak bileşen" olarak sahiplenir; kişisel günlükler ayrı kalır. Baran'ın B hattı ayrıntısı [workspaces/ai_perception/README.md](../../workspaces/ai_perception/README.md) içindedir; Baran kendi planını isterse ayrıca oluşturur.

## Plan Revizyonları

- 2026-11-04 16:39 +03 — İlker onayıyla (2026-10-25 `develop` teslim sırasına uyum): yeni I6 minimum ön kamera RGB–LiDAR renklendirme eklendi; Jetson MVP'si I6'dan I7'ye taşındı ve kapısı "raporlanan Orin NX'in doğrulanması" olarak güncellendi; I5 bağımlılığındaki Oğuzhan R3 tamamlandı olarak işaretlendi; C1 DONE (Baran B1'i `AI-GROUND-001` olarak kendi adına açtı); I3 satırındaki `EXP_AI_002` yazım hatası `EXP_AI_004` olarak düzeltildi.

- 2026-11-05 — İlker onayıyla ("senin dediğin sırada devam edelim", EXP_AI_007 sonrası öneri): yeni I8 `dataset_v0.2` ile fine-tune (`EXP_AI_008`) I6'dan önce çalışır; eğitim GPU'da arka planda sürerken I6 için yalnız okuma/araştırma yapılır, I8 kapanınca I6 IN_PROGRESS olur. Kabul kriterleri eğitimden önce `EXP_AI_008` içinde sabitlendi.
- 2026-11-07 — İlker onayıyla ("senin dediğin gibi devam edelim", I8 sonrası öneri): yeni I9 fine-tune modelinin node'a dağıtımı (ONNX + eşdeğerlik + model kartı ile sınıf eşleme + val'de eşik) I6'dan önce; I6 kararı (yalnız renkli noktalar `x,y,z,rgb`) korunur.
- 2026-11-25 — İlker onayıyla ("senin dediğin sıradan devam edelim"; önerilen sıra: PR'lar, rehber, W05): yeni I10, `deadlines.pdf` AI W05 hedefi "renkli bulut ve görsel tespiti aynı 3B sahnede tutarlılık açısından ölç" (`EXP_FUSION_002`). Yalnız ölçüm; tespit konumunu yayınlamak ADR/şema değişikliği gerektirdiği için kapsam dışı (HANDOFF ile öneri). C2 NEXT olarak kalır.
- 2026-12-24 — I19 DONE: W10 dondurması `develop` `3fc827e` ([W10_FREEZE.md](../../docs/06_ai_perception/W10_FREEZE.md)). Sıradaki I20 (zemin türü, Ocak); I12 hayvan sınıfları İlker'in kararında.
- 2026-12-24 — I22 DONE (olumsuz, `EXP_AI_013`): dağıtılmış model W10'a girer. Sıradaki I19 W10 dondurma (31 Aralık). Yeni bir eğitim denemesi ancak İlker'in kararıyla ve dondurmadan sonra.
- 2026-12-14 — İlker kararı "Önce yeniden eğitim": I22 IN_PROGRESS (`dataset_v0.3` + `EXP_AI_013`), bitince I20 Faz 0, sonra W10.
- 2026-12-14 — İlker onayıyla ("dediğin sırada yap": önce doğal arazide ölçüm, sonra zemin türü, sonra W10): I21 `EXP_AI_012` eklendi ve aynı gün DONE. Ön kayıtlı karar kuralı gereği I22 (yeniden eğitim) TODO olarak önerildi; başlatma İlker'in kararında.
- 2026-12-14 — İlker onayıyla (AskUserQuestion: "Araştırmayla başla (Önerilen)"): yeni I20, Rover Core'un 2026-12-04 "algı yönü" isteğine yanıt. Bu dönem yalnız offline araştırma (lisans, GOOSE, ön kayıtlı temel ölçüm); ROS entegrasyonu Ocak'ta ADR ile. W10 (I19) önceliği değişmez.
- 2026-12-03 — I17 DONE (W09 `sim-v0.3` doğrulaması); takvimdeki W10 için I19 eklendi (deadlines.pdf gereği, NEXT).
- 2026-11-27 — İlker onayıyla ("Kenardaki yarım nesneleri doğru sayan yanlış alarm ölçüsü bunu da yapalım"): yeni I18, `EXP_FUSION_005`; aynı gün DONE.
- 2026-11-26 — İlker onayıyla ("başla", önerilen 1–5 sıra): yeni I16 — Oğuzhan'ın 2026-11-24 R11 iş bölümüne göre tespit çeviri fonksiyonu (W08 kritik yolu); C2 Zeynep'in PR #33'üyle DONE; I13 ön sürüm yayınlandı, takım arkadaşı denemesi bekleniyor.
- 2026-11-25 — İlker onayıyla ("dönüş testine başla ve ... başka eksikler varsa onları da gider"): yeni I15 — `EXP_FUSION_004` (dönüşte renklendirme + yanlış alarm), eski "ara sıra kalan test"in kök sebebi, eski STATUS ve öğrenme rehberi.
- 2026-11-25 — İlker onayıyla ("başla", sürüş testi önerisine): yeni I14 hareket halinde ölçüm (`EXP_FUSION_003`); önceki tüm algılama ölçümleri statikti. Sonuç W09 raporuna girer; I12 sonrasına kalır.
- 2026-11-25 — İlker onayıyla (AskUserQuestion: "Paylaşım hazırlığı (Önerilen)"): yeni I13 model dağıtımı — ONNX dosyalarını herkesin aynı sha256 ile edinmesi ve algılamayı kendi makinesinde açabilmesi; W08 (R11/R15) öncesi engel kaldırma. GitHub Release yüklemesi repo sahibi Oğuzhan onaylayınca.
- 2026-11-25 — İlker onayıyla (AskUserQuestion: "evet ekle ve başla"): yeni I11 `deadlines.pdf` AI W07 hazırlığı "renkli 3B bulut çıktısını GCS ile ortak örnek üzerinden göster" — Ground Station için şemaya uygun örnek paket (tespit payload'ları + renkli bulut PLY + manifest + format notu). Zeynep'in cevabı beklenmeden; format değişirse güncellenir. Aynı onayda İlker hayvan sınıflarını (ör. `dog`) "ilerleyen süreçte eklemeyi düşünüyorum, hatırlat" dedi: I12 TODO olarak kaydedildi.

## AI Oturum Kuralları

1. Oturum başında `python3 scripts/show_person_history.py ilker` çalıştır; `Current MVP` ve son günlük kaydını İlker'e bir cümleyle özetle.
2. İlker başka bir şey istemedikçe yalnız `Current MVP` üzerinde çalış. I hattında aynı anda tek MVP `IN_PROGRESS` olur.
3. İşe başlarken MVP'yi `NEXT` → `IN_PROGRESS` yap; branch adı `feature/ai-<mvp-id>-<kısa-ad>` olsun.
4. Kabul kriterlerini kutu kutu işaretle. Bir kriter gerçekten çalıştırılıp geçmeden `[x]` yapılmaz.
5. Oturum biterken MVP bölümündeki **Son oturum** satırını güncelle ve kişisel `AI_WORKLOG.md` kaydında MVP ID'sini yaz.
6. Bütün kriterler geçince MVP'yi `DONE` yap, `Current MVP` satırını sıradakine çevir ve onu `NEXT` yap.
7. Plan değişikliği yalnız İlker'in onayıyla yapılır ve günlüğe yazılır. `GATED` MVP'ler kapısı açılmadan başlatılmaz.

Durumlar: `DONE`, `IN_PROGRESS`, `NEXT`, `TODO`, `BLOCKED`, `GATED`.

## Sıra

| ID | MVP | Durum | Bağımlı | Kabul özeti |
| --- | --- | --- | --- | --- |
| I0 | Laptop AI ortamı ve kayıt senkronu | DONE | — | `ika-dev-ai` GPU doğrulandı; AI-ENV-001 `7a9beeb` ile `origin/develop`ta |
| I1 | Görsel `dataset_v0.1` | DONE | I0 | Değiştirilemez sınıf/provenance/lisans/split/checksum tanımı ve validator |
| I2 | Offline pretrained baseline + ilk fine-tune | DONE | I1 | `EXP_AI_001` test split metrikleri (precision/recall/mAP), model lisansı kayıtlı |
| I3 | ONNX export ve masaüstü ölçümü | DONE | I2 | PyTorch-ONNX çıktı eşleşmesi; laptop FPS/latency (`EXP_AI_004`), Jetson iddiası yok |
| I4 | `/perception/detections` ROS 2 node | DONE | I3 | Replay görüntüsünden contract'a uygun `Detection2DArray`; QoS/frame testleri |
| I5 | Gazebo kamera canlı testi + `dataset_v0.2` | DONE | I4 (Oğuzhan R3 DONE) | Sim kamera -> node -> topic; sentetik inert işaret verisi versiyonlu |
| I8 | `dataset_v0.2` ile fine-tune (backpack, SUV/truck) | DONE | I5 | `EXP_AI_008`: önceden sabitlenmiş kriterler (v0.2 test AP +0.03, backpack AP +0.10, v0.1 test AP en çok −0.02) |
| I9 | Fine-tune modelinin `/perception/detections` node'una dağıtımı | DONE | I8 | `EXP_AI_009`: ONNX eşdeğerlik, model kartı, val'de eşik, node testleri ve Gazebo canlı |
| I6 | Minimum ön kamera RGB–LiDAR renklendirme | DONE | I4, I5, Oğuzhan R3/R6 | `/perception/lidar/colorized_points` (frame `map`, `sensor_stream`); görüş alanı içi noktalar renkli; `EXP_FUSION_001` |
| I10 | Renkli bulut ile tespit tutarlılığı ve 3B konum (W05) | DONE | I6, I9 | `EXP_FUSION_002`: önceden sabitlenmiş destek, konum ve mesafe hedefleri |
| I11 | Ground Station ortak örnek paketi (W07 hazırlığı) | DONE | I6, I9, I10 | Şemaya uygun tespit payload'ları + renkli bulut PLY + manifest; Zeynep'e HANDOFF |
| I13 | Model dağıtımı ve takım arkadaşı çalıştırma yolu | BLOCKED | I9 | `fetch_models.sh` (sha256), `ai/models/README.md`; Release yüklemesi Oğuzhan onayıyla |
| I14 | Hareket halinde algılama, konum ve renklendirme ölçümü (`EXP_FUSION_003`) | DONE | I6, I9, I10 | Ön kayıtlı D1/P1/P2/C1; W09 metrik raporuna girdi |
| I15 | Dönüşte algılama/renklendirme, yanlış alarmlar ve test kararsızlığı (`EXP_FUSION_004`) | DONE | I14 | Ön kayıtlı; W1-C1 açığını kapatır |
| I16 | R11 AI payı: `/perception/detections` → MQTT `perception/detections` çeviri fonksiyonu ve testleri (`rover_gateway`) | DONE | I11, I13 | ADR 2026-11-24 iş bölümü; Oğuzhan inceler ve Gateway'e bağlar; W08 kritik yolu |
| I17 | W09 metrik raporu taslağı (EXP_AI + EXP_FUSION, sunum tablosu) | DONE | I14, I15 | İlker "sonra yapacağız" dedi (2026-11-25) |
| I18 | Kenarı dikkate alan yanlış alarm ölçüsü (`EXP_FUSION_005`) | DONE | I15 | Ön kayıtlı F1e; taze kayıt; 3/3 geçti |
| I19 | W10 dondurma (31 Aralık): model kartı, veri sürümleri, rapor, demo komutları | DONE | I17 | 2026-12-24 `develop` `3fc827e`; [W10_FREEZE.md](../../docs/06_ai_perception/W10_FREEZE.md) |
| I20 | Kameradan zemin türü araştırması (ot/toprak/taş/su-çamur), Faz 0 offline | NEXT | I9 | Rover Core 2026-12-04 isteği; `docs/06_ai_perception/TERRAIN_CLASS_RESEARCH.md`; ön kayıtlı `EXP_AI_011` |
| I21 | Doğal arazi + dokulu zemin ölçümü (`EXP_AI_012`) | DONE | I9 | Kişi 3/3 arazide %100; çanta tepeler/orman %0; ormanda ağaç gövdesi alarmları |
| I22 | `dataset_v0.3` doğal arazi render'ları + yeniden fine-tune (çanta, ağaç gövdesi negatifleri) | DONE | I21 | `EXP_AI_013` olumsuz (kural 1, 2, 5 kaldı): dağıtılmış model kalır; aday çantada daha iyi ama kamyon yanlış alarmı arttı |
| I12 | Hayvan sınıfları (ör. `dog`), İlker'in ileride kararıyla | TODO | I11 | Ekip kararı + Zeynep sınıf listesi; `dataset_v0.3`; yeniden fine-tune ve ölçüm |
| I7 | Jetson ONNX/TensorRT ölçümü | GATED | Jetson doğrulanmış (carrier/JetPack/güç/soğutma) | Raporlanan Orin NX doğrulanmadan başlamaz |
| C1 | Baran ile iş bölümü onayı | DONE | — | Baran B hattını kabul etti veya değişiklik önerdi; kayıt güncellendi |
| C2 | Zeynep'e görsel sınıf listesi handoff | DONE | I1 | Ground Station etiket/legend için `classes.yaml` teslim edildi |

## AI/Perception Görsel MVP'leri

### I0 — Laptop AI ortamı ve kayıt senkronu

- Durum: DONE
- Özet: `Dockerfile.ai` pinleri (`numpy<2`, torch 2.14.1+cu130, torchvision 0.29.1, onnx/onnxruntime 1.23.2); RTX 3050 Ti 4 GB, driver 595.99.02 üzerinde container içi GPU doğrulaması.
- Kanıt: AI-ENV-001; PR #1 merge `7a9beeb`; kayıt senkronu PR #3 merge `b6c93e6`.

### I1 — Görsel `dataset_v0.1`

- Durum: DONE
- Görev: `AI-DATASET-001`, branch `feature/ai-dataset-v0.1`.
- Hedef: Ön kamera detection çalışması için ilk değiştirilemez dataset tanımı ([DATASET_STANDARD.md](../../docs/06_ai_perception/DATASET_STANDARD.md)).
- Kararlar (İlker, 2026-10-21):
  - Kaynak: v0.1 yalnız lisansı kayıtlı public veri. Gazebo sentetik veri I5/`dataset_v0.2`; ekibin çektiği görüntüler onay/KVKK süreciyle daha sonra.
  - Sınıflar: COCO'ya eşlenebilir küçük çekirdek (ör. `person` ve araç sınıfları; exact liste bu MVP'de kayıtla dondurulur) + inert işaret nesnesi sınıf(lar)ı. İşaret sınıfı için lisanslı public kaynak bulunamazsa bu karar kayıtla `dataset_v0.2`'ye ertelenir. Mayın/patlayıcı/mühimmat sınıfı yoktur.
  - Konum: Git'te yalnız tanım/metadata `ai/datasets/dataset_v0.1/`; ham ve işlenmiş veri repo dışında `~/ika_data/datasets/dataset_v0.1/`, container'a yerel override ile bağlanır. Ekip içi paylaşım deposu TBD (Oğuzhan ile).
  - Etiket formatı: kanonik COCO JSON; gerekiyorsa YOLO formatı `processed/` altında tekrar üretilir.
- Kabul kriterleri:
  - [x] Exact sınıf listesi ve kaynak eşlemesi `metadata/classes.yaml` içinde; işaret sınıfı kaynağı veya erteleme kararı kayıtlı.
  - [x] `README.md` DATASET_STANDARD zorunlu alanlarını içeriyor (amaç, sahip, tarih, kaynak, lisans, sınıflar, bias, preprocessing, split yöntemi, sayılar, checksum/depolama, sınırlar).
  - [x] `metadata/provenance.csv`, `metadata/licenses.md`, `splits/{train,val,test}.txt` ve sha256 manifest Git'te; ham veri Git'te değil.
  - [x] Seed'li build script'i iki ayrı çalıştırmada aynı split ve checksum'ı üretiyor.
  - [x] Validator: split'ler ayrık, her ID provenance'ta, sınıflar tutarlı, checksum'lar eşleşiyor.
  - [x] Workspace + kişisel kayıtlar güncel; PR #4 `develop`a merge edildi, entegre commit `3357ad8` (2026-10-21, İlker).
- Son oturum: 2026-10-21 — `dataset_v0.1` üretildi ve doğrulandı (COCO 2017, `person/car/truck/backpack`, NoDerivs hariç; train 8000 / val 1000 / test 1994; host Python 3.12 ve container Python 3.10 build'leri byte-identical; 10997 checksum ve 10994 görsel decode/boyut kontrolü geçti). PR #4 ile `origin/develop`a entegre: `3357ad8`. MVP tamamlandı.

### I2 — Offline pretrained baseline + ilk fine-tune

- Durum: DONE
- Görev: `AI-BASELINE-001`, branch `feature/ai-i2-baseline`.
- Onaylı plan (İlker, 2026-10-21): A) torchvision Faster R-CNN MobileNetV3-FPN referansı (`EXP_AI_001`); B) YOLOX-S ve RF-DETR-N zero-shot karşılaştırma (`EXP_AI_002`); seçilen modelle fine-tune; Ultralytics (AGPL-3.0) kullanılmaz.
- Hedef: Hazır bir detection modelini `dataset_v0.1` test split'inde eğitimsiz ölçmek, sonra 4 GB VRAM'e uygun küçük bir fine-tune denemesi.
- Kapsam: Model ailesi seçimi lisans (ör. AGPL vs izin verici) ve gelecekte Jetson taşınabilirliğiyle birlikte kaydedilir; gerekli paketler `Dockerfile.ai`'ye pinli eklenir.
- Kabul kriterleri:
  - [x] `EXP_AI_001` kaydı: commit, dataset sürümü, config, seed, `hardware: none`, host bilgisi.
  - [x] Precision, recall, mAP@0.5 ve mAP@0.5:0.95 test split'inde raporlandı (`EXP_AI_001`: AP 27.3 / AP50 49.5; AR100 40.2).
  - [x] Ağırlıklar Git dışında; konum ve checksum kayıtlı.
  - [x] `EXP_AI_002`: YOLOX-S ve RF-DETR-N aynı test split'inde ölçüldü (yapıldı: YOLOX-S AP 0.363, RF-DETR-N AP 0.404); fine-tune/ONNX adayı seçildi (2026-10-22): seçim RF-DETR-N; YOLOX-S yedek; gerekçe `EXP_AI_002` ve kişisel günlükte.
  - [x] Seçilen modelle fine-tune sonucu test split'inde raporlandı (`EXP_AI_003`: fine-tuned AP 0.391 < zero-shot 0.404; val epoch 1'de zirve, sonra düşüş). Karar: mevcut görsel model zero-shot RF-DETR-N (4 sınıfa filtreli); fine-tune hattı `dataset_v0.2` için hazır.
- Son oturum: 2026-10-26 17:49 +03 — `EXP_AI_003` 10 epoch fine-tune (71 dk, tepe VRAM 2.7 GB) tamamlandı; test AP 0.391, zero-shot 0.404. Aynı ortamda zero-shot kontrol koşusu byte-identical; gecikme ortama bağlı (17.8 vs 40.2 ms). MVP tamamlandı; teslim `develop`a PR ile.

### I3 — ONNX export ve masaüstü ölçümü

- Durum: DONE
- Görev: `AI-ONNX-001`, branch `feature/ai-i3-onnx`.
- Hedef: Mevcut görsel modeli (zero-shot RF-DETR-N, 4 sınıfa filtreli) ONNX'e çevirmek ve laptop üzerinde tek, sabit bir ortamda ölçmek (`EXP_AI_004`).
- Kabul kriterleri:
  - [x] ONNX ve PyTorch çıktıları tanımlı toleransla eşleşiyor (`EXP_AI_004`: test AP 0.4044 her iki yolda; 200 görselde skor ≥ 0.5 olan 1037 tespitin tamamı eşleşti, min IoU 0.9997, max skor farkı 0.0004).
  - [x] `EXP_AI_004` (plan metnindeki `EXP_AI_002` etiketi yazım hatasıydı): laptop FPS/latency/VRAM aynı ortamda; PyTorch GPU 17.4 ms / 154 MB, onnxruntime CPU 77–90 ms; "masaüstü baseline" olarak etiketli.
- Son oturum: 2026-11-04 16:26 +03 — RF-DETR-N ONNX (opset 17, FP32, 107.8 MB) export edildi; `rfdetr` içermeyen ön/son işlem yolu yazıldı ve doğrulandı. İmajdaki onnxruntime yalnız CPU. MVP tamamlandı; sıradaki I4.

### I4 — `/perception/detections` ROS 2 node

- Durum: DONE
- Görev: `AI-DETNODE-001`, branch `feature/ai-i4-detections-node`.
- Hedef: `rover_perception` içinde kamera görüntüsünü tüketip contract'a uygun detection yayınlayan node.
- Kapsam: Girdi `/sensors/camera/front/image_raw` + `camera_info` (`sensor_stream`, `camera_front_optical_frame`); çıktı `/perception/detections` `vision_msgs/msg/Detection2DArray` (`state_reliable`). Topic/QoS/frame registry'den okunur; MQTT yok, motor komutu yok.
- Kabul kriterleri:
  - [x] Replay görüntüsüyle node yayın yapıyor; `ros2 topic info -v`: `Detection2DArray`, tek yayıncı `perception_detector`, RELIABLE/VOLATILE/KEEP_LAST 10 (`state_reliable`), frame `camera_front_optical_frame`.
  - [x] Model ve dataset sürümü salt-okunur ROS parametreleri (`model_version`, `dataset_version`, `model_sha256`); Gateway yolu Oğuzhan'a HANDOFF.
  - [x] Humble (`ika-dev-ai`) içinde `colcon build` ve `colcon test` geçiyor (6 test, 0 hata, 0 atlanan; gerçek ONNX ile ROS testi dahil).
- Son oturum: 2026-11-04 17:05 +03 — Node, launch, config, testler; ortak `rfdetr_onnx.py` modülü (eval ile aynı kaynak; EXP_AI_004 tespitleri byte-identical). Launch ile 1280x720@15 Hz replay: ~8.6 Hz çıkış, 85–95 ms/kare (CPU ORT). MVP tamamlandı.

### I5 — Gazebo kamera canlı testi + `dataset_v0.2`

- Durum: DONE
- İlerleme: canlı test dilimi DONE 2026-11-04 (`EXP_AI_005`); `dataset_v0.2` DONE 2026-11-04 (`EXP_AI_007`).
- Bağımlılık: I4. Oğuzhan'ın R3 MVP'si DONE (2026-10-28): sim kamera `/sensors/camera/front/image_raw` 1280x720 @ 15 Hz, simulation-only değerler (`config/simulation/sensor_models.yaml`).
- Not: I4'te CPU ORT ile çıkış ~8.6 Hz (< 15 Hz kamera); eski karelerin kuyrukta beklemesi Gazebo testinde ele alınmalı (ör. bayat kare atlama).
- Kabul kriterleri:
  - [x] Gazebo kamera görüntüsü node'a ulaşıyor ve tespitler topic'te. (2026-11-04 `EXP_AI_005`: contract tip/frame/QoS, sim saati; en yeni kare politikası ile görüntü yaşı ~137 ms (replay); kanonik sahnede hedef sınıf olmadığından 0 tespit.)
  - [x] Sentetik inert işaret görüntüleri `dataset_v0.2` olarak versiyonlu; sim-to-real sınırı belgelenmiş. (2026-11-04: Gazebo render, aynı 4 sınıf, train 1000 / val 200 / test 300, test yalnız eğitimde görülmeyen modellerle; kutular Gazebo `boundingbox_camera`; sim-to-real sınırı `dataset_v0.2/README.md`. `EXP_AI_007`: zero-shot test AP 0.608; backpack recall 0.05–0.18; eşik val'de seçildi, 0.5 kaldı.)
- Son oturum: 2026-11-04 `AI-DATASET-002` (AI_WORKLOG).

### I8 — `dataset_v0.2` ile fine-tune

- Durum: DONE
- Bağımlılık: I5 (`dataset_v0.2`, `EXP_AI_007`).
- Kapsam: RF-DETR-N, v0.2 train + v0.1 train alt kümesi; seçim karışık val; değerlendirme v0.2 test (görülmemiş modeller) ve v0.1 test. Node değişikliği yok (geçerse ayrı görev: ONNX + eşdeğerlik + sınıf eşleme).
- Kabul kriterleri:
  - [x] `EXP_AI_008` önceden sabitlenmiş üç kriter raporlandı (2026-11-07: üçü de geçti; v0.2 test AP +0.074, backpack AP +0.321, v0.1 test AP −0.014).
  - [x] Mevcut görsel model kararı kayıtla güncellendi: fine-tune checkpoint (`1b21e3a6…`) aday; node değişene kadar zero-shot ONNX çalışmaya devam eder (dağıtım ayrı görev, İlker onayına bağlı).
- Son oturum: 2026-11-07 `AI-FINETUNE-002` (AI_WORKLOG).

### I9 — Fine-tune modelinin node'a dağıtımı

- Durum: DONE
- Bağımlılık: I8 (`EXP_AI_008` adayı).
- Kapsam: Fine-tune checkpoint'in ONNX'i, EXP_AI_004 tarzı eşdeğerlik, model kartı (`ai/models/*.yaml`: sha256, sürüm etiketleri, logit indeksi -> sınıf, eşik), node'un kartı okuması, val'de eşik. Contract değişmez; zero-shot kartı geri dönüş için kalır.
- Kabul kriterleri:
  - [x] `EXP_AI_009` önceden sabitlenmiş eşdeğerlik ve eşik kuralları raporlandı (2026-11-07: ONNX AP 0.6803 vs PyTorch 0.6808, 385/385 güvenli tespit eşleşti; eşik val'de 0.40).
  - [x] Node model kartıyla çalışıyor; `colcon test` 16/0/0 ve ROS testi her iki kartla geçti; Gazebo canlı: fine-tune 436/436 karede insan + sırt çantası, zero-shot sırt çantasını hiç bulamadı.
- Son oturum: 2026-11-07 `AI-DEPLOY-001` (AI_WORKLOG).

### I6 — Minimum ön kamera RGB–LiDAR renklendirme

- Durum: DONE
- Karar (İlker, 2026-11-07): çıktıda yalnız renklendirilebilen noktalar, alanlar `x,y,z,rgb` (PCL paketli float rgb); geçerli kare/TF/kalibrasyon yoksa o tarama yayınlanmaz ve sayılır. Zeynep/Oğuzhan'a HANDOFF I6 başında.
- Bağımlılık: I4, I5; Oğuzhan'ın sim LiDAR'ı (R3) ve harita/TF ürünleri (R6). Oğuzhan ile birlikte yürür (`AI_ARCHITECTURE.md` teslim sırası 3, [RGB_LIDAR_FUSION_ADVANCED.md](../../docs/15_research/RGB_LIDAR_FUSION_ADVANCED.md)).
- Kapsam: `/sensors/camera/front/image_raw` + `camera_info` + `/sensors/lidar/points` + TF -> `/perception/lidar/colorized_points` (`sensor_msgs/msg/PointCloud2`, frame `map`, `sensor_stream`). Görüş alanı dışındaki/örtülen noktalar renksiz kalabilir. Simülasyon TF'i fiziksel kalibrasyon sayılmaz; gerçek intrinsics/extrinsics TBD.
- Kabul kriterleri:
  - [x] Topic ad/tip/frame/QoS registry ile aynı; Gazebo'da yayın yapıyor. (2026-11-07: `perception_colorizer`, `PointCloud2`, `map`, `sensor_stream`; ~32 bin renkli nokta/tarama.)
  - [x] Zaman senkronu ve TF/kalibrasyon geçersizken nokta renklendirilmiyor (açık politika). (`camera_info` yok/geçersiz, 50 ms içinde kare yok, TF yok -> tarama yayınlanmaz ve sayılır; ROS testi 500 ms farkta yayın olmadığını doğruluyor; canlıda taramaların %26'sı bu politikayla atlandı.)
  - [x] `EXP_FUSION_001`: simülasyonda bilinen TF ile reprojection hatası, görünür-nokta kapsaması ve zamanlama farkı raporlandı. (Kutu recall 0.993, ortalama 0.009 px; 1° ya da 5 cm hatada recall 0.97, en çok 14 px; kapsama taramanın %59.8'i; zaman farkı ort. 15.5 ms.)
- Son oturum: 2026-11-07 `AI-COLORIZE-001` (AI_WORKLOG).

### I10 — Renkli bulut ile tespit tutarlılığı ve 3B konum (W05)

- Durum: DONE
- Bağımlılık: I6 (renklendirme), I9 (dağıtılmış model).
- Kapsam: Tespit kutusunun arkasındaki LiDAR noktalarından nesnenin 3B konumu ve mesafesi; Gazebo'da konumu bilinen test nesneleriyle ölçüm. Yeni topic veya şema alanı yok; Gateway'e konum taşımak için öneri HANDOFF ile.
- Kabul kriterleri:
  - [x] `EXP_FUSION_002` önceden sabitlenmiş T1–T3 hedefleri geçti/kaldı olarak raporlandı. (2026-11-25: üçü de geçti; destek %100, yatay hata medyan 0.154 m / p95 0.175 m, mesafe hatası medyan 0.151 m; hata sabit ön-yüzey sapması.)
  - [x] Konum önerisi (şema/ADR ihtiyacı) Oğuzhan ve Zeynep'e HANDOFF ile iletildi (2026-11-25).
- Son oturum: 2026-11-25 `AI-LOCALIZE-001` (AI_WORKLOG).

### I11 — Ground Station ortak örnek paketi (W07 hazırlığı)

- Durum: DONE
- Bağımlılık: I6 (renkli bulut), I9 (dağıtılmış model), I10 (konum).
- Kapsam: Gazebo demosundan kaydedilmiş, `simulated` etiketli örnek paket: `perception/detections` MQTT payload'ları (şema 1.0.0), renkli bulut tek tarama ve birleşik harita PLY, manifest (sha256, frame, birim). Gateway eşlemesi (R11) Oğuzhan'ın; 3B aktarım protokolü TBD, bu yalnız ortak örnek.
- Kabul kriterleri:
  - [x] Payload'ların tamamı `interfaces/schemas/perception_detections.schema.json` ile doğrulanıyor (2026-11-25: 131/131).
  - [x] PLY dosyaları geri okunup nokta sayısı/renk/frame manifest ile tutarlı (test) (`validate_ground_station_sample.py` + 4 birim testi).
  - [x] Paket ve format notu Zeynep'e (ve R11 için Oğuzhan'a) HANDOFF ile iletildi (2026-11-25).
- Son oturum: 2026-11-25 `AI-GSSAMPLE-001` (AI_WORKLOG).

### I12 — Hayvan sınıfları (İlker'in ileride kararıyla)

- Durum: TODO
- Not: 2026-11-25'te İlker "ilerleyen süreçte eklemeyi düşünüyorum, bana hatırlat" dedi. Model şu an COCO'daki `dog` vb. tespitleri atıyor (yalnız 4 sınıf). Eklemek: ekip kararı, Zeynep'in sınıf listesi, `dataset_v0.3` (Gazebo hayvan modelleri), yeniden fine-tune ve ölçüm (~1 hafta). Başlamadan İlker onayı gerekir. Hareketi etkilemez (Nav2 ve güvenlik katmanı LiDAR kullanır); amaç operatöre doğru bilgi.
- Gözlem: 2026-11-25 keşif gözlemi (AI-PROBE-001, ön kayıtlı değil): Gazebo'da peluş oyuncak köpek modeli (Fuel `GoogleResearch/Dog`, ×3) fine-tune modelde 228/228 karede `person` (maks 0.60) olarak tespit edildi. Yani hayvan sınıfı yokken sorun "görmemek" değil, insan sanmak olabilir; I12 ya da negatif örneklerle yeniden eğitim bunu ölçmeli.
- Son oturum: —

### I13 — Model dağıtımı ve takım arkadaşı çalıştırma yolu

- Durum: BLOCKED
- Engel: son kriter bir takım arkadaşının kendi makinesinde denemesini bekliyor. 2026-11-24 Oğuzhan onayı (ADR "R11/R15 Algılama"); 2026-11-26 ön sürüm yayınlandı.
- Bağımlılık: I9 (dağıtılmış model kartları).
- Kapsam: ONNX dosyaları Git dışında (113 MB > GitHub 100 MB sınırı). Takımın aynı dosyayı sha256 doğrulamasıyla edinmesi ve algılamayı kendi makinesinde açması; W08 (Oğuzhan R11/R15) öncesi engel kaldırma. Bringup entegrasyonu Oğuzhan'ın kararı.
- Kabul kriterleri:
  - [x] `ai/tools/fetch_models.sh`: kart sha256'sı tutmayan dosyayı kurmaz; `--from` ve `--export` çalışır (2026-11-25, 7 durum testi).
  - [x] `ai/models/README.md`: başka makinede çalıştırma adımları.
  - [x] Oğuzhan onayıyla `ai-models-v1` pre-release yüklendi ve release'ten indirme denendi (2026-11-26: boş köke iki dosya, sha256 tutuyor; `sim.launch.py detections:=true` İlker'in makinesinde geçti).
  - [ ] Bir takım arkadaşının makinesinde algılama açıldı.
- Son oturum: 2026-11-25 `AI-MODELDIST-001` (AI_WORKLOG).

### I14 — Hareket halinde algılama, konum ve renklendirme (`EXP_FUSION_003`)

- Durum: DONE
- Bağımlılık: I6, I9, I10.
- Kapsam: Gazebo'da düz sürüş (0.25 ve 0.5 m/s) ve dönüş (0.4 rad/s); statik kontrol koşusu. Yalnız ölçüm.
- Kabul kriterleri:
  - [x] Yöntem ve hedefler kayıttan önce commit/push (ön kayıt).
  - [x] Dört koşu kaydedildi, D1/P1/P2/C1 geçti/kaldı olarak raporlandı (2026-11-25: 21 hedefin 20'si geçti; W1-C1 kaldı, kutu dönüşte görüş alanına hiç girmedi — dönüşte renklendirme ölçülmedi).
- Son oturum: 2026-11-25 `AI-MOTION-001` (AI_WORKLOG).

### I15 — Dönüşte algılama/renklendirme, yanlış alarmlar ve açık eksikler (`EXP_FUSION_004`)

- Durum: DONE
- Bağımlılık: I14.
- Kapsam: EXP_FUSION_003'ün W1-C1 açığı (dönüşte renklendirme ölçülmedi); yanlış alarm sayımı; `rover_perception` testlerindeki ara sıra hatanın kök sebebi; eski kayıtların güncellenmesi.
- Kabul kriterleri:
  - [x] Ön kayıt kayıttan önce push (`ca6ccca`); T1/T2 kaydedildi ve raporlandı (dönüşte kutu recall 0.995/0.996 geçti; F1 tanım gereği kaldı: 18 alarmın hepsi kenarda yarım görünen gerçek nesne, olmayan nesne tespiti 0/560 tarama).
  - [x] Test kararsızlığı yakalandı (`assert 2 == 1`, önceki testin DDS grafında kalan yayıncısı) ve giderildi; 12 taze derlemede 33/33.
  - [x] STATUS ve öğrenme rehberi güncel.
- Son oturum: 2026-11-25 `AI-TURNING-001` (AI_WORKLOG).

### I16 — R11 AI payı: tespit → MQTT çeviri fonksiyonu

- Durum: DONE
- Bağımlılık: I11 (referans payload'lar), I13.
- Kapsam: ADR 2026-11-24 "R11/R15 Algılama" iş bölümü. İlker `vision_msgs/Detection2DArray` → `perception/detections` (şema 1.0.0) saf çeviri fonksiyonunu ve birim testlerini `rover_gateway`'e PR olarak yazar. Oğuzhan inceler ve Gateway'e bağlar (abonelik, camera_info, sürüm parametreleri, hız, etkinlik); Gazebo uçtan uca testi onun.
- Kabul kriterleri:
  - [x] Örnek paketteki 131 payload ROS mesajına geri çevrilip aynı veriyi ve şemaya uygun sonucu veriyor (Gateway'in kendi yükleyicisiyle) (2026-11-26, `test_detections.py`).
  - [x] Çerçeve/boyut/sürüm yoksa gönderilmiyor; boş dizi "tespit yok" olarak gidiyor; kullanılamaz tespitler atılıyor (5/5 test).
  - [x] PR Oğuzhan'ın incelemesine açıldı (2026-11-26).
- Son oturum: 2026-11-26 `AI-R11MAP-001` (AI_WORKLOG).

### I17 — W09 metrik raporu taslağı

- Durum: DONE
- Bağımlılık: I14, I15.
- Kapsam: `deadlines.pdf` AI W09 "EXP_AI ve EXP_FUSION metriklerini sürüm adayıyla birlikte teslim et". Bütün ölçümler tek rapor ve sunum tablosunda; simülasyon/laptop sınırları açık.
- Kabul kriterleri:
  - [x] Rapor taslağı ve sunum tablosu, her sayı bir deney kaydına bağlı (2026-11-26, `docs/06_ai_perception/AI_METRICS_REPORT_W09.md`).
  - [x] Rover Core sürüm adayı commit'i seçince testler o commit'te yeniden koşuldu ve rapora işlendi (2026-11-27: `sim-v0.1` = `c78ba95`: 33/33 ×3, symlink-install derleme, `test_sim_detections` modelli yol OK, `test_sim_colorized_points` OK; rapor §6).
  - [x] `sim-v0.2` adayında §6 ve W08 yolu (EXP_AI_010) tekrarlandı (R11 `sim-v0.1`'de yok). (2026-12-03: güncel sürüm `sim-v0.3` = `5832bf3` üzerinde: 33/33 ×3, symlink-install, R11 5/5, bringup iki test OK, W08 durağan G1–G4 / dönüş G2–G4, şema hatası 0.)
  - [x] W08 uçtan uca ölçümü (R11 Gateway bağlantısından sonra) rapora eklendi (2026-11-27, `EXP_AI_010`: T2 4/4, S2 3/4 — G1 1.33 % > %1, eşleştirme belirsizliği; şema hatası 0/1218; kamera → MQTT p95 < 0.5 s).
- Son oturum: 2026-11-26 `AI-W09REPORT-001` (AI_WORKLOG).

### I18 — Kenarı dikkate alan yanlış alarm ölçüsü (`EXP_FUSION_005`)

- Durum: DONE
- Bağımlılık: I15.
- Kapsam: EXP_FUSION_004'te kalan F1'in tanım hatasını, kuralı önceden yazıp taze kayıtla ölçmek.
- Kabul kriterleri:
  - [x] Ön kayıt `b98b115`; E1/E2/E3 kaydedildi; F1e üçünde de geçti (261 taramada 0 yanlış alarm; eski kural aynı kayıtta 9 sayıyor).
- Son oturum: 2026-11-27 `AI-EDGEFA-001` (AI_WORKLOG).

### I19 — W10 dondurma (31 Aralık)

- Durum: DONE
- Bağımlılık: I17.
- Kapsam: `deadlines.pdf` AI W10 "31 Aralık'a kadar model, dataset sürümü, demo ve ölçüm raporunu dondur".
- Kabul kriterleri:
  - [x] Dondurulan commit (`develop` `3fc827e`) belgede: model kartı + `ai-models-v1` sha256 (temiz klasöre indirme ile doğrulandı), veri sürümleri v0.1/v0.2/v0.3 checksums, W09 raporu "frozen", demo komutları.
  - [x] Denendi ve kaydedildi: temiz derleme 13 paket; `rover_perception` 33/33, `rover_gateway` 72/72; W08 yolu gerçek Gateway ile (0 şema hatası, 5 Hz, kamera→MQTT p95 ~0.40 s duvar saati); TURAN Ground ekranında İnsan %95, Sırt çantası %91. Pencereli `demo_perception.sh` dondurmada yeniden koşulmadı (kayıtta).
- Son oturum: 2026-12-24 `AI-W10-FREEZE-001` (AI_WORKLOG).

### I20 — Kameradan zemin türü araştırması (Faz 0)

- Durum: NEXT
- Bağımlılık: I9 (ONNX/model kartı yolu).
- Kapsam: `docs/06_ai_perception/TERRAIN_CLASS_RESEARCH.md` Faz 0: lisans kontrolü, GOOSE (CC BY-SA 4.0) 2B veri seti kartı, sınıf eşlemesi, ön kayıtlı `EXP_AI_011` (LR-ASPP-MobileNetV3 temel çizgisi). Dağıtım yok; yeni topic yok.
- Kabul kriterleri:
  - [x] Veri seti lisansları kaynaklarından kontrol edildi (2026-12-14: GOOSE CC BY-SA 4.0 seçildi; RELLIS-3D NC; RUGD doğrulanamadı).
  - [ ] `terrain_dataset_v0.1` kartı + sınıf eşlemesi.
  - [ ] `EXP_AI_011` ön kayıt → eğitim → sonuç.
- Son oturum: 2026-12-14 `AI-TERRAIN-001` (AI_WORKLOG).

### I21 — Doğal arazide algılama (`EXP_AI_012`)

- Durum: DONE
- Bağımlılık: I9.
- Kabul kriterleri:
  - [x] Ön kayıt `aca649b`; 3 arazi kaydedildi; D1/F1e raporlandı (6/9 hedef). Kişi %100; çanta tepeler/orman %0 (güven 0.21–0.23 < 0.40); ormanda 97 ağaç gövdesi alarmı.
- Son oturum: 2026-12-14 `AI-NATTERRAIN-001` (AI_WORKLOG).

### I22 — `dataset_v0.3` doğal arazi + yeniden fine-tune

- Durum: DONE
- Bağımlılık: I21.
- Kapsam: EXP_AI_012 karar kuralı: dokulu doğal arazide çanta ve ağaç gövdesi negatifleri içeren render'lar, yeniden fine-tune, ön kayıtlı ölçüm. Eşik ayarı değil.
- Kabul kriterleri:
  - [x] İlker'in başlama kararı ve önceliği: 2026-12-14 "Önce yeniden eğitim" (I22 → I20 → W10).
  - [x] `dataset_v0.3` (1500 render, araziye göre ayrık test) ve `EXP_AI_013` ön kaydı push'landı (`c43f923`).
  - [x] EXP_AI_013 kuralları 1–5 raporlandı: 1, 2, 5 kaldı → olumsuz; 6–9 ön kayıt gereği koşulmadı; `ai-models-v2` yok.
- Son oturum: 2026-12-24 `AI-DATASET-003` (AI_WORKLOG).

### I7 — Jetson ONNX/TensorRT ölçümü

- Durum: GATED
- Kapı: Raporlanan Jetson Orin NX 16 GB'ın modül/carrier/JetPack/depolama/güç/soğutma durumu canonical kayıtlarda doğrulanmadan başlamaz; masaüstü sonuçları Jetson sonucu gibi sunulmaz.
- Son oturum: —

## Koordinasyon (kod dışı)

### C1 — Baran ile iş bölümü onayı

- Durum: DONE
- Yapılacaklar:
  - [x] Baran B hattını (zemin anomalisi) kabul etti: 2026-11-02 `AI-GROUND-001` (MVP B1) kendi adına açıldı (PR #11).
  - [x] Karar `workspaces/ai_perception/` kayıtlarına işlendi; iş bölümü HANDOFF'u Baran'ın PR #11'inde kaldırıldı.
- Son oturum: 2026-10-21 — İş bölümü İlker'in talebiyle önerildi ve HANDOFF açıldı.

### C2 — Zeynep'e görsel sınıf listesi handoff

- Durum: DONE
- Yapılacaklar:
  - [x] `dataset_v0.1` sınıf listesi Ground Station etiket/legend için `workspaces/ai_perception/HANDOFF.md` üzerinden Zeynep'e iletildi (2026-11-26: Zeynep PR #33'te `CLASS_INFO` ile uyguladı; backpack "İşaret nesnesi").
- Son oturum: 2026-10-21 — HANDOFF kaydı `feature/ai-dataset-v0.1` içinde yazıldı; `develop`a ulaşınca işaretlenecek.

# Mustafa İlker Çınar — MVP Planı

Current MVP: I2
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
| I2 | Offline pretrained baseline + ilk fine-tune | IN_PROGRESS | I1 | `EXP_AI_001` test split metrikleri (precision/recall/mAP), model lisansı kayıtlı |
| I3 | ONNX export ve masaüstü ölçümü | TODO | I2 | PyTorch-ONNX çıktı eşleşmesi; laptop FPS/latency (`EXP_AI_002`), Jetson iddiası yok |
| I4 | `/perception/detections` ROS 2 node | TODO | I3 | Replay görüntüsünden contract'a uygun `Detection2DArray`; QoS/frame testleri |
| I5 | Gazebo kamera canlı testi + `dataset_v0.2` | TODO | I4, Oğuzhan R3 | Sim kamera -> node -> topic; sentetik inert işaret verisi versiyonlu |
| I6 | Jetson ONNX/TensorRT ölçümü | GATED | Gerçek kart received/verified | Yalnız Oğuzhan kartın geldiğini canonical kayıtlara işlerse |
| C1 | Baran ile iş bölümü onayı | IN_PROGRESS | — | Baran B hattını kabul etti veya değişiklik önerdi; kayıt güncellendi |
| C2 | Zeynep'e görsel sınıf listesi handoff | TODO | I1 | Ground Station etiket/legend için `classes.yaml` teslim edildi |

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

- Durum: IN_PROGRESS
- Görev: `AI-BASELINE-001`, branch `feature/ai-i2-baseline`.
- Onaylı plan (İlker, 2026-10-21): A) torchvision Faster R-CNN MobileNetV3-FPN referansı (`EXP_AI_001`); B) YOLOX-S ve RF-DETR-N zero-shot karşılaştırma (`EXP_AI_002`); seçilen modelle fine-tune; Ultralytics (AGPL-3.0) kullanılmaz.
- Hedef: Hazır bir detection modelini `dataset_v0.1` test split'inde eğitimsiz ölçmek, sonra 4 GB VRAM'e uygun küçük bir fine-tune denemesi.
- Kapsam: Model ailesi seçimi lisans (ör. AGPL vs izin verici) ve gelecekte Jetson taşınabilirliğiyle birlikte kaydedilir; gerekli paketler `Dockerfile.ai`'ye pinli eklenir.
- Kabul kriterleri:
  - [x] `EXP_AI_001` kaydı: commit, dataset sürümü, config, seed, `hardware: none`, host bilgisi.
  - [x] Precision, recall, mAP@0.5 ve mAP@0.5:0.95 test split'inde raporlandı (`EXP_AI_001`: AP 27.3 / AP50 49.5; AR100 40.2).
  - [x] Ağırlıklar Git dışında; konum ve checksum kayıtlı.
  - [x] `EXP_AI_002`: YOLOX-S ve RF-DETR-N aynı test split'inde ölçüldü (yapıldı: YOLOX-S AP 0.363, RF-DETR-N AP 0.404); fine-tune/ONNX adayı seçildi (2026-10-22): seçim RF-DETR-N; YOLOX-S yedek; gerekçe `EXP_AI_002` ve kişisel günlükte.
  - [ ] Seçilen modelle fine-tune sonucu test split'inde raporlandı (val iyimser; pretraining train2017'yi gördü).
- Son oturum: 2026-10-22 19:27 +03 — RF-DETR-N seçildi. Eğitim ortamı `exp_ai_003` (`rfdetr[train]==1.11.2`, lock dosyası repo'da) ve RF-DETR klasör düzeni hazır. 1 epoch deneme: batch 4 x grad-accum 4 belleğe sığıyor (GPU 3.2/4 GB), ~1.4 s/adım, epoch ≈ 12 dk + doğrulama; deneme İlker bilgisayarı kapatacağı için 350/500 adımda durduruldu. Sonraki adım: bilgisayar açıkken `EXP_AI_003` 10 epoch (~2-2.5 saat) başlatmak: `docker compose --env-file .env -f docker/docker-compose.yml -f docker/docker-compose.override.yml -f <shm2g.yml> --profile ai run --rm -v ~/ika_data:/data/ika -e IKA_DATA_ROOT=/data/ika -e PYTHONUSERBASE=/data/ika/pyenv/exp_ai_003 -e RF_HOME=/data/ika/weights/rfdetr ai python3 ai/train/train_rfdetr.py --dataset ai/datasets/dataset_v0.1 --experiment EXP_AI_003 --run nano_e10_b4x4 --epochs 10 --batch-size 4 --grad-accum-steps 4` (`<shm2g.yml>` = `services: {ai: {shm_size: "2gb"}}`; `compose run` has no `--shm-size`).

### I3 — ONNX export ve masaüstü ölçümü

- Durum: TODO
- Hedef: Modeli ONNX'e çevirmek ve laptop üzerinde ölçmek.
- Kabul kriterleri:
  - [ ] ONNX ve PyTorch çıktıları tanımlı toleransla eşleşiyor.
  - [ ] `EXP_AI_002`: laptop FPS/latency/VRAM; sonuç "masaüstü baseline" olarak etiketli.
- Son oturum: —

### I4 — `/perception/detections` ROS 2 node

- Durum: TODO
- Hedef: `rover_perception` içinde kamera görüntüsünü tüketip contract'a uygun detection yayınlayan node.
- Kapsam: Girdi `/sensors/camera/front/image_raw` + `camera_info` (`sensor_stream`, `camera_front_optical_frame`); çıktı `/perception/detections` `vision_msgs/msg/Detection2DArray` (`state_reliable`). Topic/QoS/frame registry'den okunur; MQTT yok, motor komutu yok.
- Kabul kriterleri:
  - [ ] Replay/rosbag görüntüsüyle node yayın yapıyor; `ros2 topic info -v` ad/tip/QoS doğru.
  - [ ] Model ve dataset sürümü yayın meta verisinde/kayıtta izlenebilir.
  - [ ] Humble container içinde `colcon build` ve `colcon test` geçiyor.
- Son oturum: —

### I5 — Gazebo kamera canlı testi + `dataset_v0.2`

- Durum: TODO
- Bağımlılık: Oğuzhan'ın R3 MVP'si (sim kamera canonical topic'te).
- Kabul kriterleri:
  - [ ] Gazebo kamera görüntüsü node'a ulaşıyor ve tespitler topic'te.
  - [ ] Sentetik inert işaret görüntüleri `dataset_v0.2` olarak versiyonlu; sim-to-real sınırı belgelenmiş.
- Son oturum: —

### I6 — Jetson ONNX/TensorRT ölçümü

- Durum: GATED
- Kapı: Jetson kartı canonical kayıtlarda `received`/`verified` olmadan başlamaz; masaüstü sonuçları Jetson sonucu gibi sunulmaz.
- Son oturum: —

## Koordinasyon (kod dışı)

### C1 — Baran ile iş bölümü onayı

- Durum: IN_PROGRESS
- Yapılacaklar:
  - [ ] Baran B hattını (zemin anomalisi) kabul etti veya değişiklik önerdi.
  - [ ] Karar `workspaces/ai_perception/` kayıtlarına işlendi; HANDOFF kapatıldı.
- Son oturum: 2026-10-21 — İş bölümü İlker'in talebiyle önerildi ve HANDOFF açıldı.

### C2 — Zeynep'e görsel sınıf listesi handoff

- Durum: TODO
- Yapılacaklar:
  - [ ] `dataset_v0.1` sınıf listesi Ground Station etiket/legend için `workspaces/ai_perception/HANDOFF.md` üzerinden Zeynep'e iletildi.
- Son oturum: 2026-10-21 — HANDOFF kaydı `feature/ai-dataset-v0.1` içinde yazıldı; `develop`a ulaşınca işaretlenecek.

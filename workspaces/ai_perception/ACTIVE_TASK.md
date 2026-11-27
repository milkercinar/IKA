# Aktif Görev - AI / Perception

İki paralel hat vardır (iş bölümü: [README.md](README.md)). Her hat kendi görevini, sahibini ve dosyalarını ayrı yazar; aynı ortak dosya iki hatta aynı anda sahiplenilmez.

## Hat I — Mustafa İlker Çınar (görsel algılama)

Status: ACTIVE

- Son güncelleme: 2026-11-27
- Görev sahibi: Mustafa İlker Çınar
- Çalışan AI/kişi: ekip, İlker'in talebi ve onayıyla
- Görev kimliği: AI-W08-001 (`EXP_AI_010`, MVP I17 W08 kriteri)
- Branch: `feature/ai-exp-ai-010-w08` (PR #38 üzerine, `origin/develop` R11 bağlantısı `c920a0e` dahil)
- Amaç: Görsel hattın bütün EXP_AI/EXP_FUSION sonuçlarını tek raporda ve sunum tablosunda toplamak; sürüm adayı ve W08 ölçümü gelince tamamlamak.
- Ortak bileşen: None (`docs/06_ai_perception/`).
- Planlanan dosyalar: `ai/tools/{ground_station_sample.py,export_ground_station_sample.py,record_ground_station_sample.sh,validate_ground_station_sample.py,test_ground_station_sample.py}`, `ai/samples/ground_station_v0.1/`, AI workspace kayıtları (Hat I + HANDOFF), `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`.
- Mevcut kontrol noktası: W08 ölçüldü (EXP_AI_010). I17'de kalan: sürüm adayı `sim-v0.1` (Oğuzhan `c78ba95` öneriyor, kesinleşince) commit'inde yeniden koşu.
- Son doğrulama: 2026-11-25 paket validator'ı, 4 birim testi, repository validator'ları.
- Sonraki adım: Oğuzhan aday commit'i kesinleştirince testler + EXP_AI_010 tekrar; W10 dondurma.
- Çakışma kontrolü: 2026-11-25; dosyalar Hat I'e ait.

Önceki görevler: `AI-R11MAP-001` (I16) PR #36. `AI-BRINGUP-001` PR #35. `AI-TURNING-001` (I15) PR #32 `34228ab`. `AI-MOTION-001` (I14) PR #31 `06ab6b1`. `AI-MODELDIST-001` (I13) PR #30 `8e36c84`. `AI-PROBE-001` PR #29 `5abb319`. `AI-GSSAMPLE-001` (I11) PR #28 `ea1ff68`. `AI-LOCALIZE-001` (I10) PR #27 `3ef0e99`. `AI-LEARN-001` PR #22. `AI-COLORIZE-001` (I6) PR #21 `2c75c33`. `AI-DEPLOY-001` (I9) PR #20 `930d6e1`. `AI-FINETUNE-002` (I8) PR #18 `320c102`. `AI-DATASET-002` (I5) PR #17 `e37a442`. `AI-OPPOINT-001` PR #16 `b956634`. `AI-SIMLIVE-001` PR #15 `92dfec5`. `AI-DETNODE-001` (I4) PR #14 `329fd6a`. `AI-ONNX-001` (I3) PR #12 `3160473`. `AI-BASELINE-001` (I2) PR #5/#6/#7. `AI-DATASET-001` (I1) PR #4 `3357ad8`. `AI-ENV-001` PR #1 `7a9beeb`. Ayrıntı `WORKLOG.md`.

## Hat B — Baran Azabağaoğlu (zemin anomalisi)

Status: ACTIVE

- Son güncelleme: 2026-11-04
- Görev sahibi: Baran Azabağaoğlu
- Çalışan AI/kişi: ekip, Baran'ın talebi ve onayıyla
- Görev kimliği: AI-GROUND-001 (MVP B1)
- Branch: `feature/ai-ground-anomaly-dataset`
- Amaç: `ground_anomaly_dataset_v0.1` spesifikasyonu, veri şeması, validatör ve seed'li offline fixture üreteci ve metrik çerçevesi.
- Ortak bileşen: Yok (bu görev yalnız zemin anomalisi veri kümesi ve doğrulama araçlarını kapsar).
- Planlanan dosyalar: `ai/datasets/ground_anomaly_dataset_v0.1/*`, `ai/datasets/tools/build_ground_anomaly_dataset.py`, `ai/datasets/tools/validate_ground_dataset.py`, `workspaces/ai_perception/{ACTIVE_TASK,STATUS,HANDOFF}.md`, `people/baran_azabagaoglu/AI_WORKLOG.md`.
- Mevcut kontrol noktası: B1 tamamlandı; İlker'in PR #11 review düzeltmeleri (`3af2988`) incelendi, test edildi, `feature/ai-ground-anomaly-dataset` dalına merge edilip GitHub'a pushlandı. PR #11 `develop` merge'e hazır.
- Son doğrulama: `validate_ground_dataset.py` (22 senaryo, 225.726 okuma, 98 hedef) ve `validate_repository.py` tam geçti.
- Sonraki adım: PR #11'in `develop`a merge edilmesi; ardından B2/B3 filtreleme ve kümeleme baseline'ı (`EXP_GROUND_001`).
- Çakışma kontrolü: Diğer aktif görevlerle çakışan dosya bulunmamaktadır.

# Baran Azabağaoğlu — AI Faaliyet Günlüğü

Newest-first, append-only-by-entry. Yeni kayıt işaretin hemen altına eklenir.

<!-- AI_WORKLOG_ENTRIES_START -->

## 2026-11-02 19:15 +03 — AI-GROUND-001 — ground_anomaly_dataset_v0.1 spesifikasyonu ve validasyonu (MVP B1)

- Kayıt durumu: COMPLETED
- İnsan sahibi: Baran Azabağaoğlu
- İşi yapan: Baran Azabağaoğlu, Baran'ın talebi ve onayıyla
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Baran'ın "oradan başlayalım" onayıyla AI/Perception Hat B (Zemin anomalisi hattı) görev sahipliğini kabul edip MVP B1 adımını başlatmak; `ground_anomaly_dataset_v0.1` spesifikasyonunu, veri şemasını, hedef tiplerini, metrik tanımlarını, seed'li offline fixture üretecini ve validatör aracını oluşturup doğrulamak.
- Başlangıç durumu: Hat B IDLE durumundaydı (`workspaces/ai_perception/ACTIVE_TASK.md`). Baran'ın iş bölümü onayı bekleniyordu. Zemin anomalisi için versiyonlanmış sentetik veri kümesi spesifikasyonu ve offline validasyon aracı yoktu.
- Ayrıntılı yapılanlar:
  - `workspaces/ai_perception/HANDOFF.md` üzerinde iş bölümü ve görev sahipliği kabul edildi (`ACCEPTED`).
  - `feature/ai-ground-anomaly-dataset` dalı açıldı.
  - `workspaces/ai_perception/ACTIVE_TASK.md` üzerinde Hat B `AI-GROUND-001` kimliğiyle ACTIVE yapıldı.
  - `ai/datasets/ground_anomaly_dataset_v0.1/` altında `README.md`, `build_config.yaml` (master seed `20261102`), `metadata/schema.yaml`, `metadata/target_types.yaml`, `metadata/metrics_definition.yaml`, `metadata/licenses.md` ve `splits/{train.txt,val.txt,test.txt}` yazıldı.
  - `ai/datasets/tools/build_ground_anomaly_dataset.py` (standart kütüphane Python 3) geliştirildi; 22 senaryo (12 train, 4 val, 6 test) ve 235.163 normalize gözlem ile 82 inert hedef içeren test fixture'ı üretildi.
  - `metadata/provenance.csv`, `metadata/stats.yaml` ve `metadata/checksums.sha256` üretildi.
  - `ai/datasets/tools/validate_ground_dataset.py` geliştirilerek ayrık split'ler (sıfır sızıntı), schema sınırları, SHA-256 bütünlüğü ve güvenlik terminolojisi (mine/cleared iddiası yok, yalnız `suspected_hazard` ve `scanned_no_indication`) doğrulandı.
  - `.gitignore` dosyasına `ai/datasets/**/data/` eklenerek ham büyük verinin git'e girmesi engellendi.
  - `workspaces/ai_perception/STATUS.md` ve `WORKLOG.md` güncellendi.
- Değiştirilen/oluşturulan dosyalar:
  - `workspaces/ai_perception/ACTIVE_TASK.md`
  - `workspaces/ai_perception/STATUS.md`
  - `workspaces/ai_perception/HANDOFF.md`
  - `workspaces/ai_perception/WORKLOG.md`
  - `.gitignore`
  - `ai/datasets/ground_anomaly_dataset_v0.1/README.md`
  - `ai/datasets/ground_anomaly_dataset_v0.1/build_config.yaml`
  - `ai/datasets/ground_anomaly_dataset_v0.1/metadata/schema.yaml`
  - `ai/datasets/ground_anomaly_dataset_v0.1/metadata/target_types.yaml`
  - `ai/datasets/ground_anomaly_dataset_v0.1/metadata/metrics_definition.yaml`
  - `ai/datasets/ground_anomaly_dataset_v0.1/metadata/licenses.md`
  - `ai/datasets/ground_anomaly_dataset_v0.1/metadata/provenance.csv`
  - `ai/datasets/ground_anomaly_dataset_v0.1/metadata/stats.yaml`
  - `ai/datasets/ground_anomaly_dataset_v0.1/metadata/checksums.sha256`
  - `ai/datasets/ground_anomaly_dataset_v0.1/splits/train.txt`
  - `ai/datasets/ground_anomaly_dataset_v0.1/splits/val.txt`
  - `ai/datasets/ground_anomaly_dataset_v0.1/splits/test.txt`
  - `ai/datasets/tools/build_ground_anomaly_dataset.py`
  - `ai/datasets/tools/validate_ground_dataset.py`
  - `people/baran_azabagaoglu/AI_WORKLOG.md`
- Kararlar ve contract etkisi: Interface v1 ve `rover_interfaces/msg/GroundDetectorReading.msg` ile tam uyumlu; yeni topic veya frame eklenmedi. R3 sentetik dedektör parametreleri ve montaj ofseti ($x=+0.40$ m, $z=-0.05$ m) referans alındı.
- Doğrulama:
  - `python ai/datasets/tools/build_ground_anomaly_dataset.py` (exit 0; 22 senaryo, 235.163 kayıt, 82 hedef).
  - `python ai/datasets/tools/validate_ground_dataset.py ai/datasets/ground_anomaly_dataset_v0.1` (exit 0; tüm split disjointness, checksums ve invariant kontrolleri PASS).
- Çalıştırılmayanlar: Canlı Gazebo sensör entegrasyonu, Jetson testi, ROS 2 node testi (B4 aşamasında).
- Git teslimi: `feature/ai-ground-anomaly-dataset`; commit `9747bd1` `origin/feature/ai-ground-anomaly-dataset` üzerine push edildi. PR bağlantısı: https://github.com/oguzhanelmas0/IKA/pull/new/feature/ai-ground-anomaly-dataset
- Handoff ve bağımlılıklar: Oğuzhan Elmas (R3 Gazebo sentetik dedektör modeliyle parametre uyumu sağlandı; B2/B3 baseline sonrası B4 node'u için hazır).
- Açık riskler ve TBD: Gerçek dedektör fiziksel sensör modeli TBD; şu anki hat simülasyon ve sentetik parite üzerinedir.
- Sonraki adım: B2/B3 — Offline deterministik filtreleme ve uzamsal-zamansal kümeleme algoritması baseline'ı (`EXP_GROUND_001`).

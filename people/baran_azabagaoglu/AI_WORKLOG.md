# Baran Azabağaoğlu — AI Faaliyet Günlüğü

Newest-first, append-only-by-entry. Yeni kayıt işaretin hemen altına eklenir.

<!-- AI_WORKLOG_ENTRIES_START -->

## 2026-11-07 10:05 +03 — AI-GROUND-001 — PR #11 develop merge çakışmalarının çözülmesi (MVP B1)

- Kayıt durumu: COMPLETED
- İnsan sahibi: Baran Azabağaoğlu
- İşi yapan: Baran Azabağaoğlu, Baran'ın talebi ve onayıyla
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Baran'ın "githubda conflict gözüküyor bakar mısın pr 11" talebiyle, `origin/develop` dalındaki yeni PR'ların (#12, #14, #15, #16, #17, autonomy R6) merge edilmesinden kaynaklanan çakışmaları çözmek, PR #11'i senkronize etmek ve doğrulamak.
- Başlangıç durumu: PR #11 dalı `origin/develop`tan 20+ commit geride kalmıştı; `people/mustafa_ilker_cinar/AI_WORKLOG.md`, `workspaces/ai_perception/STATUS.md` ve `workspaces/ai_perception/WORKLOG.md` dosyalarında içerik çakışması (content conflict) vardı.
- Ayrıntılı yapılanlar:
  - `origin/develop` güncel dalı çekildi ve `feature/ai-ground-anomaly-dataset` dalına merge başlatıldı.
  - 3 çakışan dosya çözüldü: İlker'in I3-I5 ve operating point logları ile durumları Hat B (B1) kayıtlarıyla birleştirildi; `AI_WORKLOG.md` ve `WORKLOG.md` girdileri kronolojik (newest-first) sıraya dizildi.
  - Repository ve veri doğrulayıcıları koşturuldu: `validate_repository.py`, `validate_person_history.py`, `validate_hardware_state.py` ve `validate_ground_dataset.py` (22 senaryo, 225.726 gözlem, 98 hedef) hepsi 0 hata ile PASS geçti.
  - Merge commit'i oluşturuldu ve `origin/feature/ai-ground-anomaly-dataset` dalına push edildi; GitHub üzerindeki PR #11 çakışması çözüldü.
- Değiştirilen/oluşturulan dosyalar:
  - `people/mustafa_ilker_cinar/AI_WORKLOG.md`
  - `workspaces/ai_perception/STATUS.md`
  - `workspaces/ai_perception/WORKLOG.md`
  - `people/baran_azabagaoglu/AI_WORKLOG.md`
- Kararlar ve contract etkisi: none (contract değişmedi). Geliştirme dalındaki tüm yeni otonomi ve görsel algılama ilerlemeleri dalımıza entegre edildi.
- Doğrulama:
  - `python interfaces/tests/validate_repository.py` (exit 0).
  - `python interfaces/tests/validate_person_history.py` (exit 0).
  - `python interfaces/tests/validate_hardware_state.py` (exit 0).
  - `python ai/datasets/tools/validate_ground_dataset.py ai/datasets/ground_anomaly_dataset_v0.1` (exit 0; %100 SHA-256 eşleşmesi).
- Çalıştırılmayanlar: Canlı Gazebo sensör entegrasyonu, Jetson testi, ROS 2 node testi.
- Git teslimi: `feature/ai-ground-anomaly-dataset`; merge commit'i `origin/feature/ai-ground-anomaly-dataset` üzerine push edildi (`195e538`). PR #11 conflict-free ve yeşil.
- Handoff ve bağımlılıklar: PR #11 `develop`a merge edilmeye hazır.
- Açık riskler ve TBD: Real hardware detector models TBD.
- Sonraki adım: PR #11'in `develop`a merge edilmesi; ardından B2/B3 offline filtre ve kümeleme baseline'ı (`EXP_GROUND_001`).

## 2026-11-04 18:30 +03 — AI-GROUND-001 — PR #11 review önerilerinin incelenmesi ve birleştirilmesi (MVP B1)

- Kayıt durumu: COMPLETED
- İnsan sahibi: Baran Azabağaoğlu
- İşi yapan: Baran Azabağaoğlu, Baran'ın talebi ve onayıyla
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Baran'ın "11. merge de arkadaşım değişiklik yapmış kontrol et dedi bi bakar mısın" talebiyle, İlker'in PR #11 için açtığı `feature/ai-ground-anomaly-dataset-review-fixes` dalındaki `3af2988` commit'ini incelemek, test etmek ve onaylayarak dalımıza birleştirmek.
- Başlangıç durumu: PR #11 dalımız `feature/ai-ground-anomaly-dataset` üzerindeydi (head `4289c5d`). İlker (reviewer) `3af2988` commit'iyle config-driven mimari, R3 sensör ve hata semantiği hizalaması, mount orijininin `sandbox_dimensions.yaml` üzerinden okunması ve LF/tarih standardizasyonu öneren bir inceleme dalı sunmuştu.
- Ayrıntılı yapılanlar:
  - `origin/feature/ai-ground-anomaly-dataset-review-fixes` dalı çekildi; `3af2988` diff'i satır satır incelendi.
  - Değişiklikler incelendi: `build_config.yaml` tek doğruluk kaynağı yapıldı, R3 synthetic detector ile hata davranışları (dropout=atlama, spike=+0.8, degraded=0.30 kalite) eşitlendi, hedef derinliği tutarlı hale getirildi ($z_m = -\text{depth}_m$).
  - `feature/ai-ground-anomaly-dataset-review-fixes` dalı `feature/ai-ground-anomaly-dataset` dalımıza fast-forward olarak merge edildi.
  - Python host ortamına `pyyaml` kuruldu, `build_ground_anomaly_dataset.py` ile veri kümesi yerelde yeniden üretildi (22 senaryo, 225.726 gözlem, 98 hedef).
  - `validate_ground_dataset.py` ile SHA-256 bütünlüğü, ayrıklık ve schema sınırları doğrulandı (%100 PASS).
  - Repository doğrulayıcıları (`validate_repository.py`, `validate_person_history.py`, `validate_hardware_state.py`) koşturuldu (hepsi PASS).
  - Dal `origin/feature/ai-ground-anomaly-dataset` üzerine pushlandı; PR #11 güncellendi.
- Değiştirilen/oluşturulan dosyalar:
  - `ai/datasets/ground_anomaly_dataset_v0.1/build_config.yaml`
  - `ai/datasets/ground_anomaly_dataset_v0.1/README.md`
  - `ai/datasets/ground_anomaly_dataset_v0.1/metadata/{checksums.sha256,provenance.csv,stats.yaml,licenses.md}`
  - `ai/datasets/tools/build_ground_anomaly_dataset.py`
  - `workspaces/ai_perception/{ACTIVE_TASK,STATUS}.md`
  - `people/baran_azabagaoglu/AI_WORKLOG.md`
- Kararlar ve contract etkisi: none (contract değişmedi). Dataset üreticisi config-driven hale getirildi, R3 Gazebo dedektör parametreleriyle tam hizalandı.
- Doğrulama:
  - `python ai/datasets/tools/build_ground_anomaly_dataset.py` (exit 0; 22 senaryo, 225.726 kayıt, 98 hedef).
  - `python ai/datasets/tools/validate_ground_dataset.py ai/datasets/ground_anomaly_dataset_v0.1` (exit 0; %100 SHA-256 eşleşmesi).
  - `python interfaces/tests/validate_repository.py` (exit 0).
  - `python interfaces/tests/validate_person_history.py` (exit 0).
  - `python interfaces/tests/validate_hardware_state.py` (exit 0).
- Çalıştırılmayanlar: Canlı Gazebo sensör entegrasyonu, Jetson testi, ROS 2 node testi (B4 aşamasında).
- Git teslimi: `feature/ai-ground-anomaly-dataset`; `origin/feature/ai-ground-anomaly-dataset` üzerine push edildi (`3af2988`). PR #11 güncellendi.
- Handoff ve bağımlılıklar: Mustafa İlker Çınar (öneri PR'ı incelendi, kabul edildi ve ana PR dalına entegre edildi; PR #11 develop merge'e hazır).
- Açık riskler ve TBD: Real hardware detector models TBD.
- Sonraki adım: PR #11'in `develop`a merge edilmesi; ardından B2/B3 offline filtre ve kümeleme baseline'ı (`EXP_GROUND_001`).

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
- Git teslimi: `feature/ai-ground-anomaly-dataset`; `origin/feature/ai-ground-anomaly-dataset` üzerine push edildi (`4289c5d`).
- Handoff ve bağımlılıklar: Oğuzhan Elmas (R3 Gazebo sentetik dedektör modeliyle parametre uyumu sağlandı; B2/B3 baseline sonrası B4 node'u için hazır).
- Açık riskler ve TBD: Gerçek dedektör fiziksel sensör modeli TBD; şu anki hat simülasyon ve sentetik parite üzerinedir.
- Sonraki adım: B2/B3 — Offline deterministik filtreleme ve uzamsal-zamansal kümeleme algoritması baseline'ı (`EXP_GROUND_001`).

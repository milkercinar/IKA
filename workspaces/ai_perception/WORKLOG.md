# Worklog - AI / Perception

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

# Aktif Görev - Ortak Entegrasyon

## 2026-11-07 — SHARED-AUTHORITY-030 kapanış

- Status: DONE; PR #24 merge commit `e1c4ab8` `origin/develop` üzerindedir. Aşağıdaki `IN_PROGRESS` satırı entegrasyon öncesi kayıttır.
- Feature CI: GitHub Actions `validate` run `42385448569` yeşil; `main` değişmedi.
- Sonraki adım: Zeynep `feature/gs-sim-bridge` işini kendi test/PR akışıyla sürdürür; ekip yeni oturumda `origin/develop`ı çeker.

## 2026-11-07 — SHARED-AUTHORITY-030

- Status: IN_PROGRESS (CI ve `origin/develop` teslimi bekleniyor)
- İnsan sahibi: Oğuzhan Elmas; işi yapan: Oğuzhan Elmas (AI)
- Kapsam: Oğuzhan'ın kişisel mikro-onay kapısını kaldırmak; Zeynep'in sim köprüsü/RTK/kısmi tarama/GPU sorularını kayda bağlamak; iki ROS betiğinin execute bit'ini düzeltmek.
- Branch: `feature/shared-delegated-ownership` (ayrı worktree, `origin/develop` tabanı `4721810`).
- Contract: ROS/MQTT/schema sürümleri değişmez; yeni topic/frame/API eklenmez.
- Sonraki adım: repo doğrulamalarını çalıştır, feature CI sonrası `origin/develop`a entegre et.

## 2026-11-04 — TURAN-MVP-ROUTE-025

- Status: DONE (teslim Git satırında)
- İnsan sahibi: Oğuzhan Elmas; işi yapan AI: Oğuzhan Elmas.
- Amaç: Oğuzhan'ın MVP rotasını TURAN ürün yönüne göre güncellemek ve repo incelemesinde bulunan eski/çelişkili kayıtları düzeltmek.
- Branch: `feature/shared-turan-mvp-route` (develop `97ff273` tabanı).
- Sonuç: R sırası korundu; R6'ya Airy uyarlanabilirliği ve `/localization/pose` üreticisi kriteri, yeni T1-T5 TURAN hattı, H1'e Airy/UM982 aday kaydı ve MCU rolü eklendi; K2 Git kanıtıyla güncellendi. Kendi/ortak kayıtlardaki eski R2/R3, ROS 1.2, "SLAM baseline tamam" ve çelişkili paylaşım ifadeleri düzeltildi. Kod ve contract değişmedi.
- Sonraki adım: MVP R6 karar ADR'si (`feature/autonomy-r6-mapping`).


## 2026-11-04 — TURAN-MODULAR-DOCS-024

- Status: DOCUMENTATION_SHARED_ON_ORIGIN_DEVELOP
- İnsan sahibi: Oğuzhan Elmas; işi yapan AI: Oğuzhan Elmas.
- Amaç: Oğuzhan'ın TURAN Robotics/TURAN İKA modüler ürün yönünü mevcut frozen sözleşmeler ve doğrulanmış repo durumu ile tutarlı belgelemek.
- Sınır: Yalnız doküman. Uygulama kodu, package install, ROS/Gazebo/runtime ve donanım ayarı yapılmadı. İlk oturumda commit/push yasaktı; Oğuzhan'ın sonraki açık talimatıyla teslim edildi (aşağıdaki Git satırı).
- Çıktı: Ürün, Airy 96/UM982/RGB, çıkarılabilir görev modülü, TURAN Ground ve sim doğrulama kaynakları; root/rol/hardware/interface/roadmap bağlantıları; 2026-11-04 ADR.
- Durum ayrımı: okul yazılım kabulü `SIMULATION_ONLY`; fiziksel kısmi platform `reported_present_unverified` ve pre-integration. R1-R5 generic Gazebo kanıtı yeni Airy/UM982/modül/panorama kanıtı değildir.
- Contract: ROS 1.3.0, MQTT 1.1.0, payload 1.0.0 ve frozen Humble/Jammy/Fortress/CycloneDDS değişmedi. Yeni frame/topic/schema yok.
- Git: İlk dokümantasyon commit'i `4c67692`, feature CI `41823016571` başarılı, fast-forward ile `origin/develop`a gönderildi. Bu paylaşım kullanıcının sonraki açık commit/push talimatıyla yapıldı. Diğer üyelerin sohbetleri kendi temiz kopyalarında `origin/develop`ı fetch/pull ederek görür; kendiliğinden yerel dosyaları değişmez.
- Sonraki kapı: Oğuzhan sonuçları inceler; sonraki ayrı kod/ADR görevleri kendi sahipleri ve kabul testleriyle açılır.


Status: COMPLETED

- Son güncelleme: 2026-10-26
- İnsan sorumlu: Oğuzhan Elmas (PR inceleme ve ortak repo entegrasyonu); ürün alanı sahibi Zeynep Çakır
- Çalışan AI/kişi: Oğuzhan Elmas; Zeynep'in PR #2 kodu/commitleri ona ve Oğuzhan Elmas'a aittir
- Görev kimliği: `GS-PR2-INTEGRATION-017`
- Amaç: Zeynep'in açık `GS-FAKE-001` PR #2'sini güncel `develop` ile çakışmaları çözerek incelemek; Fake Rover v0.1 dilimini doğru sınırla entegre etmek; Ground Station backend/frontend klasör ve uv.lock politikasını netleştirmek.
- Ortak bileşen: `ros2_ws/src/rover_mock/standalone/`, `ground_station/`, Ground Station onboarding/architecture ve shared Git kayıtları; frozen ROS/MQTT/TF şemaları değiştirilmez.
- Planlanan dosyalar: PR #2 kaynak dosyaları/kişisel Zeynep kaydı (korunarak), `ground_station/{backend,frontend}/` iskeleti, ilgili docs/README ve shared/Ground görev kayıtları; Oğuzhan/Zeynep AI_WORKLOG.
- Sonuç: Zeynep'in üç kaynak commit'i ve `1a14dc2` entegrasyon merge commit'i `origin/develop` üzerindedir; PR #2 GitHub'da MERGED. Feature Actions `40368381500`, develop Actions `40368502295` başarılı. `main` değişmedi.
- Son doğrulama: Ubuntu uv CPython 3.10.21 kilitli ortamında 9/9 pytest, `uv lock --check`, iki CLI smoke; schema/repository/ROS/team/person/hardware validatorları ve CI geçti. Canlı broker/Mac/Gazebo/backend/UI/survey bu oturumda çalıştırılmadı.
- Sonraki adım: Zeynep güncel develop'tan backend tek RoverTransport ve ayrı survey Fake senaryo görevlerini açar; Oğuzhan R2'ye döner.
- Engel/TBD: Survey/anomaly/route Fake senaryoları, backend/UI ve Gazebo/Physical parity henüz uygulanmadı; bunlar v0.1 kabulü gibi gösterilmez.
- Çakışma kontrolü: AI workspace ACTIVE fakat dosyalar ayrıdır; Ground workspace local IDLE olsa da açık PR #2'nin Zeynep kodunu koru. Rover Core R2 NEXT.

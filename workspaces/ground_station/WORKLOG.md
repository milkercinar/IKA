# Worklog - Ground Station

## 2026-10-16 - Survey UI and Fake/Gazebo/Physical parity contract

- İnsan sorumlu: Oğuzhan Elmas; ortak mimari sahibi. Gelecek implementation sahibi Zeynep Çakır.
- Çalışan: Oğuzhan Elmas; kullanıcı talebiyle ortak mimari/dokümantasyon çalışması
- Görev: `MINE-SURVEY-ARCH-013`
- Yapılanlar: Polygon seçimi -> backend mission JSON -> MQTT -> Gateway -> ROS `SurveyArea` akışı; ters yönde survey status, suspected anomaly, candidate route ve map layer'ları tanımlandı. Fake Rover bu MQTT/schema davranışını ROS sensörü taklit etmeden sağlar; Gazebo ve future Physical provider'a geçişte UI/backend contract değişmez.
- Contract etkisi: MQTT registry `1.1.0`, payload schemas `1.0.0`; yeni `command/survey_area`, `mission/survey_status`, `perception/ground_anomalies`, `navigation/survey_route` şemaları. Raw point cloud/detector/video MQTT ile taşınmaz.
- Doğrulama: 13 geçerli örnek ve 4 beklenen-negatif schema vakası geçti; broker/backend/UI/WebSocket entegrasyonu çalıştırılmadı.
- Sonuç: Ortak teslim; Zeynep'in implementation yaptığı anlamına gelmez.
- Sonraki adım: Zeynep sahibiyle native backend + bağımsız Fake Rover survey provider görevi açmak.

## 2026-10-16 - Active ownership corrected to Zeynep only

- İnsan sorumlu: Oğuzhan Elmas; takım/rol koordinasyonu
- Çalışan: Oğuzhan Elmas; kullanıcı talebiyle repository bağlamı güncellemesi
- Görev: `TEAM-ROLE-ELECTRICAL-012`
- Yapılanlar: Baran Ground Station aktif sahipliğinden çıkarılıp AI/Perception'a döndü. Zeynep Ground Station / Backend / IoT / Remote Communication alanının tek sahibi olarak registry, profile, onboarding, workspace ve validators içinde kaydedildi.
- Tarihçe politikası: Aşağıdaki 2026-10-14 kayıt tarihsel kanıttır; güncel sahiplik için bu kayıt ve 2026-10-16 ADR esas alınır.
- Contract etkisi: Gateway/MQTT/API contract'ı ve Fake/Gazebo/future Physical parity değişmedi.
- Sonuç: Aktif sahip Zeynep; Ground Station implementation yapılmadı.
- Sonraki adım: Backend + Fake Rover görevi Zeynep sahibiyle açılır.

## 2026-10-14 - Active Ground Station ownership expanded to Zeynep + Baran

- İnsan sorumlu: Oğuzhan Elmas; takım/rol koordinasyonu
- Çalışan: Oğuzhan Elmas; kullanıcı talebiyle repository bağlamı güncellemesi
- Görev: `TEAM-ROLE-REALIGN-011`
- Yapılanlar: Baran Azabağaoğlu Ground Station / Backend / IoT / Remote Communication alanında Zeynep Çakır'ın eş sorumlusu yapıldı. İki kişi aynı Gateway/MQTT/API contract'ı, aynı `RoverTransport` sınırı ve aynı Fake -> Gazebo -> future Physical provider parity kuralını kullanacak şekilde onboarding, workspace, takım tablosu, runtime ve validator kayıtları bağlandı. Zeynep macOS/native günlük akışını, Baran Linux/container akışını kullanabilir; uygulama contract'ı işletim sistemine göre değişmez.
- Kişisel kayıt politikası: Ortak workspace iki kişiye otomatik faaliyet atfetmez. Görevi fiilen yürüten Zeynep ise yalnız Zeynep'in, Baran ise yalnız Baran'ın; gerçekten ortak iş ise ikisinin kişisel günlükleri kanıtla güncellenir.
- Contract etkisi: ROS 1.1.1, MQTT 1.0.0, topic/frame/schema adları ve Fake/Gazebo/Physical parity değişmedi. Baran yeni isim veya paralel Fake Rover contract'ı oluşturmayacaktır.
- Doğrulama: Kişi registry, onboarding/workspace sahipliği ve Baran Ground Station rol eşleşmesi validatorlarla kontrol edildi; broker, backend, UI, WebSocket veya rover runtime testi yapılmadı.
- Sonuç: DONE; aktif sahipler Zeynep + Baran.
- Sonraki adım: İki kişi görev sahibini belirleyip native backend + ayrı Fake Rover provider işini feature branch'te açar.
- Handoff: Baran'ın 2026-10-14 öncesi AI/Perception kayıtları tarihsel olarak kendi kişisel günlüğünde ve AI workspace worklog'unda kalır.

## 2026-10-07 - Hardware-independent Ground Station migration boundary refreshed

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır; cross-cutting documentation task
- Görev: `MECH-DIGITAL-TWIN-003`
- Yapılanlar: Zeynep'in Fake Rover'ının ROS sensor taklidi değil Gateway/MQTT contract provider olduğu; aynı `RoverTransport` ve schemas ile Fake -> Gazebo -> Physical geçişi; required local-map pose and gated WGS84; Python Gateway boundary clarified in onboarding/contract/status records.
- Doğrulama: 9 valid and 2 expected-invalid schemas and repository checks passed. No Zeynep implementation or broker/backend/UI end-to-end test was performed or attributed.
- Sonuç: DONE for documentation boundary.
- Sonraki adım: Zeynep opens native macOS backend + separate Fake Rover implementation task without introducing new topic/schema names.

## 2026-10-02 - Ground Station and Fake Rover parity guide added

- İnsan sorumlu: Zeynep Çakır
- Çalışan: Zeynep Çakır; user-requested architecture/documentation task
- Görev: `HOST-ROLE-CONTRACT-002`
- Yapılanlar: Exact MQTT QoS/retain/schema registry, executable JSON Schemas, Zeynep environment template, macOS workflow, single transport abstraction and ROS-independent separate Fake Rover provider/migration behavior documented.
- Etkilenen dosyalar: Ground Station onboarding/contract docs, Fake Rover docs/package README, schemas/examples/tests and MQTT registry.
- Doğrulama: 9 valid examples and 2 negative cases passed; no frontend/backend broker, WebSocket or Gazebo runtime test run.
- Sonuç: DONE (documentation/contract only)
- Açık risk/TBD: DB/map/video/broker-auth decisions.
- Sonraki adım: Open native macOS backend + separate Fake Rover implementation task.
- Handoff: None.


## 2026-09-28 - Bölüm bazlı yapıya geçirildi

- İnsan sorumlu: Zeynep
- Çalışan: Zeynep Çakır; proje dokümantasyon görevi
- Görev: `DOC-WORKSTREAMS-001`
- Yapılanlar: Önceki `workspaces/zeynep/` alanı içerik kaybı olmadan `workspaces/ground_station/` olarak yeniden adlandırıldı.
- Doğrulama: Önceki alanda teknik uygulama kaydı veya aktif görev yoktu.
- Sonuç: DONE
- Sonraki adım: İlk Ground Station teknik görevini bölüm alanında açmak.
- Handoff: None

## 2026-09-28 - Çalışma alanı oluşturuldu

- İnsan sorumlu: Zeynep
- Çalışan: Zeynep Çakır; proje dokümantasyon görevi
- Görev: Kişi bazlı çalışma ve ilerleme kayıt sistemini kurmak
- Başlangıç durumu: Zeynep'e özel durum/günlük alanı yoktu.
- Yapılanlar: Ground Station alanı için `README`, `STATUS`, `ACTIVE_TASK`, `WORKLOG` ve `HANDOFF` yapısı oluşturuldu.
- Etkilenen dosyalar: Önceki `workspaces/zeynep/`; güncel alan `workspaces/ground_station/`
- Kararlar: Fake, kişisel Gazebo ve ortak entegrasyon rover kimlikleri karıştırılmayacak.
- Doğrulama: Dosya yapısı kontrol edildi; uygulama veya bağlantı testi çalıştırılmadı.
- Sonuç: DONE
- Sonraki adım: İlk teknik görevde aktif görev kaydını açmak.
- Handoff: None

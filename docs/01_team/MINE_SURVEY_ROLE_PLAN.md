# Mine-Aware Survey — Rol, İş Paketi ve Handoff Planı

Status: Current core plan. Current mode simulation-primary physical pre-integration; detector and major sensors are absent, while a partial tank/drive/compute platform is reported present but unverified.

Bu belge ortak kapsamı kişilere böler. Her görev başlamadan ilgili `workspaces/<alan>/ACTIVE_TASK.md` gerçek insan sahibiyle açılır; iş bitince teknik kayıt ve yalnız gerçek sahibin kişisel `AI_WORKLOG.md` kaydı güncellenir. Ortak sorumluluk, her işi otomatik olarak iki kişiye mal etmez.

## Oğuzhan Elmas — System/Rover Core

Sahip olduğu işler:

1. 3B SLAM/mapping entegrasyonu ve `map -> odom` tek-yayıncı kuralı.
2. 3B haritadan Nav2 için 2.5B traversability/cost katmanı.
3. Alan kapsama planlayıcısı, geçiş takibi ve mission state machine.
4. Şüpheli bölge polygonlarını Nav2 keep-out katmanına ekleme ve operatör onayı beklemeden geçerli alternatif rotaya yeniden planlama.
5. Dedektör adapter sınırı, `ground_detector_link`, timestamp/TF doğrulaması ve Fake/Gazebo/Physical contract parity.
6. Gazebo sentetik dedektörü ve inert hedef dünyaları; sensor-loss/degraded-scan fail-safe davranışı.
7. Gateway'in ROS tarafında `SurveyArea` action, survey status, route ve anomaly dönüşümü.

Oğuzhan dedektör modelini veya hassasiyetini donanım gelmeden uydurmaz. 3B mapper 2026-11-04'te sim kanıtıyla GLIM seçildi (ADR); Jetson ve saha benchmark'ı gelmeden fiziksel performans iddiası yapılmaz.

## Mustafa İlker Çınar + Baran Azabağaoğlu — AI/Perception

Ortak alan, görev başına gerçek owner:

1. Normalize edilmiş dedektör okumalarının filtrelenmesi, zemin/EMI kaynaklı gürültü analizi ve kalite bayrakları.
2. Zaman-konum penceresinde tekrar ölçümlerin kümelenmesi; tekil sinyal yerine `GroundAnomaly` olayı ve konum belirsizliği üretimi.
3. Sentetik/replay/inert-hedef dataset standardı, provenance, train/val/test ayrımı ve sürümleme.
4. Precision/recall, false-positive/false-negative, localization error, latency ve robustness metrikleri.
5. Daha sonra erişilebilirse çoklu başlık verisinin füzyon değerlendirmesi; v1'de tek başlık contract'ı korunur.

AI pipeline ham/normalize edilmiş şüpheli sinyali sessizce bastıramaz. Model confidence düşük olsa bile raw evidence ve sensor quality loglanır; güvenlik/keep-out politikası Oğuzhan'ın autonomy katmanında uygulanır. İlker/Baran motor komutu üretmez.

## Zeynep Çakır — Ground Station

Sahip olduğu işler:

1. Yerel `map` koordinatında survey polygon çizme/düzenleme ve backend validasyonu.
2. 3B/elevation görünümü, 2.5B traversability, coverage state, şüpheli bölgeler ve aday rotayı ayrı katmanlar halinde gösterme.
3. Renk/etiket dili: `scanned_no_indication` güvenli yeşil olarak gösterilmez; legend her durumu açıkça tanımlar.
4. Görev ilerlemesi, taranan/geçersiz/erişilemeyen alan, anomaly sayısı, sensor health ve hata geçmişi.
5. Fake Rover'da sentetik anomaly, degraded scan, bağlantı kesilmesi ve erişilemeyen alan senaryoları.
6. Fake -> Gazebo -> future Physical provider geçişinde aynı MQTT/JSON contract ve tek `RoverTransport` kullanımı.

Zeynep'in frontend/backend'i ROS veya DDS import etmez. Tam point cloud MQTT ile taşınmaz; 3B map artefact/stream yöntemi ayrı API/WebSocket kararıyla freeze edilecektir.

## Nisa Koyak — Elektrik/Elektronik

Donanım gelmeden requirement/checklist; geldikten sonra kanıta dayalı tasarım:

1. Dedektör güç, izolasyon, seviye/protokol, konnektör ve cable/harness gereksinimleri.
2. Motor/compute/radio ile dedektör arasındaki EMI/grounding/shielding riski ve kontrollü bench planı.
3. Detector health/self-test, güç kaybı ve kablo kopması sinyallerinin elektriksel kaynağı.
4. Güç bütçesi, koruma, E-stop power domains ve fail-safe state review.
5. Gelecekte çoklu başlık düşünülürse cross-talk ve besleme etkisi değerlendirmesi.

Exact voltaj/akım/pinout/filter değerleri model/datasheet/ölçüm olmadan TBD kalır. Nisa'nın dokümanı gerçek saha güvenliği sertifikası değildir.

## Ahmet Bağcı + Sümeyye — Mechanical

Ahmet lead, Sümeyye atanmış mekanik contributor:

1. Accepted detector envelope geldikten sonra ayarlanabilir, servis edilebilir ve kablosu korunan ön başlık montajı.
2. Başlık-yüzey yüksekliği/orientasyonu, zemin takibi, darbe/breakaway ve rover footprint/swept-path analizi.
3. Tek başlıktan gelecekte gerekçelendirilmiş çoklu başlığa genişleyebilen parametric CAD; v1'de tek `ground_detector_link`.
4. Dedektör keep-out, kablo güzergâhı, sensör görüş/erişim ve üretim/as-built ölçüleri.
5. Gerekirse head-height sensor bracket; exact sensör seçimi BOM sürecine tabidir.

Canonical üretim CAD'i accepted exact BOM olmadan başlamaz. Ön konseptler `generic/non-canonical/not-for-fabrication` etiketlidir.

## Tuna Çakar — Advisor

- Araştırma sorusu, yöntem ve literatür kapsamı review.
- “Detection/indication” ile “confirmed mine/clear land” iddialarının ayrılması.
- Deney tasarımı, etik/yasal sınır, sonuç/tartışma ve yayın metni review.

## Ortak İş Paketleri ve Sıra

| Paket | Çıktı | Birincil owner | Bağımlılık |
| --- | --- | --- | --- |
| MS0 | Scope, terminology, safety and ADR | Oğuzhan/coordinator | none |
| MS1 | Detector/BOM requirement matrix | Oğuzhan + Nisa + Ahmet + AI input | hardware phase explicit gate |
| MS2 | Fake/Gazebo normalized detector and schema | Oğuzhan; Zeynep Fake provider | MS0 |
| MS3 | Core 3D mapping + 2.5D traversability | Oğuzhan | R2/R3/R5 |
| MS4 | Coverage planner and survey action | Oğuzhan | MS3 |
| MS5 | Reading filter + anomaly clustering | İlker veya Baran (task owner) | MS2 |
| MS6 | Hazard zones + Nav2 keep-out/replan | Oğuzhan | MS4/MS5 |
| MS7 | Ground Station survey UI/Fake scenarios | Zeynep | schemas from MS0/MS2 |
| MS8 | Mechanical mount concept/final CAD | Ahmet/Sümeyye | accepted BOM; final CAD gated |
| MS9 | Electrical/EMI integration | Nisa | accepted model/datasheet |
| MS10 | Inert-target controlled validation | Shared; Oğuzhan coordinates | all acceptance gates |
| MS11 | Multi-head evaluation | Shared optional decision | single-head evidence first |

## Ortak Satın Alma Matrisi

Oğuzhan system/interface uyumu, Nisa electrical/power/EMI, Ahmet mechanical envelope/mount, İlker-Baran signal/data/test needs, Zeynep outward telemetry/UI needs alanlarını doldurur. Bir model ancak canonical BOM'da accepted state'e geçince “seçildi” sayılır.

## İlk Paralel Görevler — Donanım Yokkken

- Oğuzhan: R2/R3 ile birlikte sentetik `ground_detector_link` ve 3B-map pipeline tasarımı.
- İlker/Baran: sentetik normalized reading -> anomaly clustering dataset/metric specification.
- Zeynep: Fake Rover survey polygon/status/anomaly/route senaryoları.
- Nisa: unknown-input detector electrical/EMI requirement matrix.
- Ahmet/Sümeyye: yalnız parametric generic single-head envelope/mount study, `not-for-fabrication`.

Bu işler ayrı feature branch/task kayıtlarıyla yürür; `origin/develop` ortak baseline, `main` yalnız çalışan release'tir.

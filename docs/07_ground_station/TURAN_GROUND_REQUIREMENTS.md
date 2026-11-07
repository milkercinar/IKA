# TURAN Ground — Ürün Gereksinimleri ve Mevcut Dilim

Durum: 2026-11-04 ürün hedefi. Ekran konseptleri uygulanmış UI/gerçek telemetri kanıtı değildir. Güncel kod durumu `ground_station/{backend,frontend}/README.md` ve `workspaces/ground_station/STATUS.md`; dış tel sözleşmesi [Interface v1](../10_interfaces_protocols/ROVER_COMMUNICATION_INTERFACE_V1.md). Zeynep Çakır Ground Station'ın tek ürün sahibidir.

## Ekran ailesi ve veri kaynağı

| Bölüm | Hedef içerik | Bugünkü durum / sınır |
| --- | --- | --- |
| Operasyon | Araç/görev/bağlantı, 2B harita, ön video veya panorama, kritik uyarılar, temel komutlar | React/TypeScript v0.2 temel 2B local-map, status, navigate/stop/return-home; panorama/RTK/video yok |
| Görev Planlama | Poligon alanı, haritalama/zemin araştırması, rota, yasak alan, görev taslağı/onayı/ilerleme | Fake Rover survey v0.2 `develop`ta (PR #10); tam UI/backend survey akışı yok |
| 3B Harita | Renkli/renksiz bulut, araç pozu, katmanlar, ölçüm ve export | R6 mapper, R15 renklendirme ve transfer protokolü bekleniyor |
| Modüller | Takılı modül kimliği, kilit, health, kalibrasyon, yetenek ve görev izinleri | Tanıma protokolü, modül donanımı ve UI uygulanmadı |
| Veri ve Raporlar | Zaman damgalı olay/uyarı, görev geçmişi, veri kökeni ve export | Temel geçmiş mevcut; kapsamlı rapor/3B arşiv yok |
| Ayarlar | Endpoint, görünüm ve yetkili parametreler | Rol/yetki ve gerçek saha konfigürasyonu TBD |

Koyu tema, okunaklı kritik uyarılar ve operatör odaklı yerleşim tasarım hedefidir. Referans görseldeki 48 V batarya, RTK FIX, santimetre doğruluğu, canlı panorama ve renkli 3B harita gerçek proje ölçümü sayılmaz. UI yalnız kaynakta bulunan birimi/kaliteyi/zamanı gösterir; eksik veri için `unavailable/stale/simulated` durumu belirgindir. Ekrandaki yazılımsal **Stop** fiziksel E-stop'un yerini almaz.

## 2B görev haritası

Yerel `map` x/y metre ve küresel WGS84 lat/lon ayrı veri tipleri/görünümler olarak tutulur. Bugün local-map görevleri aktiftir; WGS84 komutları georeference/RTK kalite kararı gelene kadar kapalıdır. Çevrimdışı temel harita/uydu/terrain görünümünün veri lisansı, depolama ve offline tile stratejisi ayrıca seçilir. Hedef katmanlar: araç/heading/iz, planlanan ve gerçekleşen rota, görev poligonu, taranmış/unknown/degraded/partial/unreachable, şüpheli tehlike, yasak bölge, engel ve home. Yaklaşık 500 m² yalnız örnek görev büyüklüğüdür; performans hedefi ölçülüp kabul edilmemiştir.

Operatör poligon/rota/taslak oluşturur, backend doğrular, Gateway'in desteklediği yüksek seviyeli göreve dönüştürür; onay ve kabul/ret/timeout açık görünür. `scanned_no_indication` güvenli/temiz, `suspected_hazard` doğrulanmış mayın ve candidate route insanlar için güvenli yol olarak gösterilmez.

## Komut olgunluk matrisi

| Komut / etkileşim | Mevcut dış sözleşme | Ürün hedefi ve kapı |
| --- | --- | --- |
| Navigate, Stop, Return Home | MQTT `command/navigate`, `command/stop`, `command/return_home` mevcut | Gerçek hareket için Nav2, lokalizasyon ve safety kabulü gerekir; Return Home başarı garantisi değildir |
| Survey Area | MQTT `command/survey_area` + `SurveyArea` action mevcut | Modül gerektiren zemin taraması ile genel alan haritalama ayrımı ve modül-gate semantiği ADR ile netleşir |
| Pause/Resume/Cancel, Follow Route, Set Home, No-Go, Speed Zone, Replan | Bugün canonical MQTT komutu değildir | UI taslağı olabilir; backend/Gateway/ROS şeması, önkoşul ve eylem durumu için ayrı ADR/contract sürümü gerekir |
| Manual Control | Yerel `/cmd_vel_teleop` güvenli zinciri için plan | Ağ üzerinden teleop yetkisi ve ölü-adam/timeout kabulü olmadan dış API komutu açılmaz |
| Modül tak/çıkar | Bugün tel sözleşmesi yok | Modül tanıma/lock/health/kalibrasyon ve güvenli profil geçişi kabulü sonrası |

## Panorama/video ve renkli 3B harita

Çoklu kamera ile 360° panoramik operatör deneyimi, sürükle-bak/yakınlaştırma, ileri sürüş ve tek kamera modları hedeftir. FoV/örtüşme/kalibrasyon/kamera sayısı ve stitching maliyeti ölçülür; eksik açı boş/unknown gösterilir. Jetson üzerinde birleştirme ve sıkıştırma, WebRTC/RTSP ile video taşıma adaylarıdır; video MQTT payload'ına girmez. Aktif tek ön kamera sözleşmesi korunur.

3B harita Jetson/rover tarafında üretilen birikimli, sürümlü veridir; navigasyonun canlı costmap'iyle karıştırılmaz. Ağ önceliği: **kontrol/kritik telemetri > canlı video ve görev durumları > harita metadatası > büyük 3B harita parçaları**. 3B parçalar seyreltilir/sıkıştırılır, kimlik/sürüm/zaman/checksum ile teslim edilir, kayıp parça istenir ve aktarım kaldığı yerden sürer; zayıf ağda harita kuyruğu yavaşlar veya durur. PCD/PLY, octree/Potree ve API/artifact transport adaydır; format/protokol henüz frozen değildir. Ham nokta bulutu MQTT ile taşınmaz. UI parça son güncelleme zamanı ve backlog'u gösterir.

## Telemetri, güvenlik ve parite

Hedef göstergeler: hız/heading, tahrik/odometri, batarya/BMS, Jetson yük/ısı/disk, LiDAR/kamera/RTK kalite ve age, modül health, bağlantı latency/loss/throughput, video/harita kuyruk durumu, uyarı ve görev raporu. Bu alanların tümü mevcut JSON şemalarında yoktur; yeni alanlar kontrat revizyonu ve gerçek kaynak kanıtı gerektirir. Fake/Gazebo/Physical aynı outward sözleşmeyi sağlar; test verisi açık `simulated` etiketi taşır. Fiziksel E-stop ve bağlantı kaybı davranışı araç tarafında bağımsızdır.

Zeynep macOS'ta web/backend/Fake geliştirmeyi sürdürür. Linux Gazebo/gelecek physical Gateway özel IP/Tailscale üzerinden bağlanır; DDS internete veya Tailscale'e ana uygulama sınırı olarak açılmaz. İnternetsiz saha için özel IP bağlantısı, offline tile/cache ve kimlik doğrulama araştırılır; radyo/mesh ürünü seçilmiş sayılmaz.

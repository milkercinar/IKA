# Karar Yetkisi ve Onay Beklemeden İlerleme

Status: Accepted, 2026-11-07. Oğuzhan Elmas'ın “benim onayımı kaldır ki daha rahat devam edebilsinler” talimatı bu ekip içi çalışma yetkisidir. Her AI sohbeti bunu rol onboarding'iyle birlikte okur. Bu belge, mevcut ROS/MQTT contract'ını veya fiziksel güvenlik kapılarını değiştirmez.

## Günlük çalışma: görev sahibinin yetkisi

Zeynep Ground Station; İlker ve Baran AI/Perception; Oğuzhan Rover Core/Gazebo/Gateway ROS tarafı; Nisa elektrik; Ahmet ve ekibi mekanik alanında kendi feature branch'ini açar, uygulanabilir çözümü seçer, kod/CAD/tasarım/test/doküman ve rol planını günceller, CI yeşilse `develop` PR'ını merge edip `origin/develop`a gönderir. Her küçük seçim veya commit için kaptana mesaj atıp izin bekleme. Aynı dosyayı başka aktif görev düzenliyorsa sahiplerle doğrudan koordine et. Başka alanın işi veya kaydı adına başarı iddiası yazma.

Alan içi FastAPI route, frontend bileşeni/view model, veri tabanı düzeni, test, Fake Rover senaryosu, salt okunur geliştirme köprüsü ve makineye özel (Git dışında) Compose override, dış Gateway/ROS wire sözleşmesini değiştirmediği sürece ilgili alan sahibinin kararıdır. Yerel araç/bağımlılık kurulumu için kaptan onayı gerekmez; makinenin sahibi/admin hakları ve gerçek kurulum izinleri ayrı konudur.

## Paylaşılan sınır: ADR ve uyumluluk

Canonical ROS topic/type/frame/QoS, MQTT topic/envelope/schema, dış Gateway API, fiziksel arayüz ve güvenlik semantiği değişiyorsa işi açan rol sahibi ADR'yi yazar; producer ve tüketicileri `HANDOFF.md` üzerinden haberdar eder. Etkilenen alan sahipleri teknik incelemeyi birlikte yapar. Oğuzhan'ın kişisel onayı, kendisi doğrudan etkilenen Rover Core sahibi değilse, özel bir kapı değildir; etkilendiğinde de kabul gerekçesi rol teknik incelemesidir. ADR, canonical docs, registry, schema/örnek, parity ve contract testleri aynı değişiklikte bulunur. Uyumlu yeni arayüz önce sürümlenir; tüketiciler hazır olmadan mevcut arayüz kırılmaz. Yanıt beklerken kendi alanındaki izole prototip/test ilerler, canonical wire sözleşmesi sessizce değiştirilmez.

`main` release ayrı kapıdır: yalnız release coordinator, ilan edilmiş kabul testleriyle `develop`tan yükseltir. Şu an coordinator Oğuzhan'dır; bunu yazılı olarak başka birine devredebilir. Bu kapı günlük `develop` tesliminin onayı değildir. GitHub/CI veya araç sandbox'ının teknik izin istemesi bu dokümanla kaldırılmış sayılmaz.

GitHub API kontrolü (2026-11-07): `main` için required approving review count `0`; `develop` için required PR review yok, `validate` status check var. Sohbetin tekrar tekrar “Oğuzhan onayı lazım” demesi GitHub kuralından değil, eski belge yorumundan kaynaklanıyordu. Hesap erişimi ve CI gereklilikleri devam eder.

## Fiziksel ve dış dünya kapıları

Rapor edilmiş parçalar doğrulanmış/kurulmuş sayılmaz. Exact donanım modeli, pinout, voltaj, kalibrasyon veya ölçüm yoksa `TBD` yaz ve parçayı elinde bulunduran/sorumlu kişiden kanıt iste; kaptan onayı yerine veri gerekir. Nisa elektrik kabulü ve fiziksel E-stop/interlock, Rover Core hareket interlock doğrulaması olmadan gerçek aracı enerjilendirme veya hareket ettirme. Harcama, satın alma, dış saha erişimi ve gerçek şüpheli tehlike alanı faaliyeti ayrıca yetkili insan/kurum kararına bağlıdır. Sim/Fake geliştirmesi bu kapılar nedeniyle durmaz.

## Zeynep'in 2026-11-07 sorularının çözümü

| Konu | Karar ve sahibi |
| --- | --- |
| Gazebo'dan Ground'a geçici köprü | Zeynep `ground_station/tools` altında salt okunur, development-only adapter tutabilir. Linux sim ROS tarafında çalışır, Ground backend'e MQTT/Gateway sınırından veri verir; UI/`RoverTransport` aynı kalır. Komut/safety yetkisi eklenmez. Rover Gateway hazır olduğunda adapter config ile çıkarılır, parity testi yapılır. Oğuzhan onayı beklenmez; Rover Core'a handoff yapılır. |
| 2B LiDAR görselleştirmesi | `/sensors/lidar/scan` ROS içinde zaten var. ~180 nokta/2 Hz fikri dış MQTT contract'ına otomatik eklenmez. Zeynep, mevcut köprüde yalnız geliştirme amaçlı salt okunur, bounded/throttled HTTP/WebSocket preview prototipi yapabilir; kalıcı Gateway akışı gerekirse Zeynep + Gateway sahibi ADR, bant genişliği, stale/backpressure, schema, auth ve provider parity belirler. Tam point cloud/video MQTT'ye konmaz. |
| RTK kalitesi | Mevcut `telemetry/pose` v1 fix-quality alanı içermez; gerçek GNSS/RTK kanıtı yokken UI `bilinmiyor` der. `no_fix/float/fixed` kalıcı gösterim için Zeynep ve Rover Core birlikte GNSS kaynağı, georeference ve schema/ADR belirler; sahte `FIX` üretilmez. UI tasarımını bekletmez. |
| Kısmi alan taraması | `unreachable_island` için Fake Rover'ın mevcut `state: completed`, `phase: partial`, `completion_code: PARTIAL_UNREACHABLE_SUBAREA` semantiği geçerlidir: erişilebilir hücreler tamamlanmış, ulaşılamayan alan metrikte görünür. Görev hiç yürütülemiyor/önkoşul geçersiz/yararlı ilerleme yoksa `failed`. `completed` tek başına “bütün alan temiz/güvenli” demek değildir. Zeynep bu UI/test işini onay beklemeden bitirir. |
| Sim GPU | Referans Ubuntu host'ta `nvidia-container-cli 1.20.0` mevcut; 2026-11-07 bu oturumdaki `nvidia-smi` sürücüye erişemedi, dolayısıyla GPU runtime hazır sayılmaz. Makine sahibi önce host sürücü erişimini ve container `nvidia-smi`yi doğrular; makineye özel Compose override/PRIME ayarları `docs/04_software/DOCKER_AND_DEVCONTAINER.md` içindedir. Ortak Compose'a koşulsuz `gpus: all` eklenmez. macOS yerel NVIDIA yolu değildir. %2–5 hızın nedeni ölçülmeden çözülmüş sayılmaz. |
| Betiklerin `launch not found` hatası | `rover_vehicle_node.py` ve `synthetic_ground_detector.py` kaynaklarında Git execute bit'i düzeltilir; bu bir paketleme düzeltmesidir, contract değişikliği değildir. |

Bu kararlar kişisel sohbet onayı yerine repo kaydıdır. Her sohbet kendi role ait loga test/kanıt/sonraki adımı yazar; tüm ekip `origin/develop`a entegre edilmiş commit'i çekince görür.

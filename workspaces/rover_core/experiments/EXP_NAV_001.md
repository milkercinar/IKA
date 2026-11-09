# EXP_NAV_001 — R8 Nav2 + teleop komut zinciri kabulü

## Deney Başlığı

MVP R8: projenin Nav2 parametreleriyle (`rover_navigation/config/nav2_simulation.yaml`) kanonik güvenli komut zinciri (`safe_navigation.launch.py`), R6 3B harita ürünleri ve R7 araç kilidi birlikte, headless Gazebo'da.

## Hipotez

Eşikler koşudan önce `rover_bringup/test/test_sim_navigation.py` içinde sabitlendi:

1. Her komut aşamasının yayıncısı tam beklenen kümedir; `/cmd_vel`'in tek yayıncısı `collision_monitor`, `/navigation/status`'unki `navigation_status_relay`.
2. Başlangıçtan düz çizgisi `obstacle_box_large`'ın (dünya 6, 2; 1 × 1 m) merkezinden 0.09 m geçen (10.0, 3.5) hedefine NavigateToPose **SUCCEEDED** biter; gerçek konum hedefe **≤ 0.5 m**; araç merkezi kutuya hiçbir anda ayak izinin çevrel yarıçapından (**0.873 m**) yakın değildir (yani gövde/ön modül kutuya değemez); `/navigation/status` hedefi SUCCEEDED bildirir.
3. `spin` (1.57 rad) ve `backup` (0.3 m, 0.1 m/s) SUCCEEDED; dönüş **> 1.2 rad**, geri gidiş **> 0.2 m**; komutlar `/cmd_vel_nav`'dan zincirle `/cmd_vel`'e ulaşır.
4. Etkin bir Nav2 hedefi sırasında `/cmd_vel_teleop` 2.0 rad/s dönüşü mux'ta önceliklidir (`/cmd_vel_selected` = teleop), `/cmd_vel`'de smoother sınırını (**0.8 rad/s**) aşmaz ve 0.5'in üstüne çıkar; teleop bitince Nav2 devam eder.
5. 2-4 boyunca yarım saniyede bir örneklenen `/cmd_vel` yayıncı kümesi hiç `{collision_monitor}` dışına çıkmaz.

## Ortam

Gazebo

- Experiment ID: EXP_NAV_001
- Tarih/saat: 2026-11-11 (yerel saat geride; sistem 2026-11-09 gösteriyor)
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch / dirty state: `feature/autonomy-r8-nav2` (`develop` `b704fdb` + değişiklikler, commit öncesi)
- Container image / config: `ika-dev-sim:latest` `4690f94ab62b` (Humble, Nav2 1.1.20, GLIM 1.2.2 CPU); `nav2_simulation.yaml`, `safe_control_simulation.yaml`, `sandbox_v0.6_nav_footprint_and_stop_zone`, `sim_vehicle_v0.2`, `config/map_projection.yaml`
- World/environment: `ika_survey_field` + `terrain_v0.2_wooded_rocky_clearing`, headless, izole rastgele partition, gerçek zaman oranı ~0.3-0.4
- Dataset version (varsa): yok (canlı simülasyon)

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- BOM revision: N/A
- CAD revision: N/A
- URDF/Xacro revision: as-is zarf + Airy aday montajı + ön modül işareti
- Digital-twin fidelity: L1
- Firmware/driver version: N/A
- As-built deviation: N/A

## Prosedür

1. `colcon test --packages-select rover_bringup --ctest-args -R test_sim_navigation` (`sim.launch.py headless:=true navigation:=true`).
2. Gerçek konum, `/mapping/traversability` ve saat beklenir; `navigate_to_pose`, `spin`, `backup` eylem sunucuları beklenir.
3. Testler sırayla: yayıncılar; hedef; spin + backup (hedef noktasında); geri başlangıca yeni hedef verilip Nav2 sürerken 4 sim-saniye teleop, bırakınca devam, hedef iptali.

## Sonuç

- Koşu 1 (yalnız navigasyon testi) ve koşu 2 (tam suit, 124 test, 0 hata, 2 atlanan): **PASSED** (4/4 + kapanış). Hedef öncesi elle iki deneme yapıldı (aşağıda), eşikler o denemelerden sonra değişmedi.
- Elle deneme 1 (hedef 7.5, 1.5, durdurma bölgesi önde 1.15 m): araç kutunun güneyinden dolaşıp hedefe 0.27 m'ye geldi, sonra hedefin 0.95 m yakınındaki kaya (8.31, 2.34) Collision Monitor bölgesinin ön-sağ köşesine girdi; Humble `stop` bölgesi dönüşü ve geri gitmeyi de durdurduğu için araç kilitlendi (500 s). Sonuç: bölge ince son çare bandına daraltıldı (önde 1.00 m), test hedefi engellerden ≥ 1.8 m uzağa alındı. Bu bir parametre seçimi bulgusudur, gizlenmedi.
- Simülasyondur; fiziksel navigasyon, engel algılama veya güvenlik kanıtı değildir.

## Ölçümler

| Metrik | Değer | Eşik |
| --- | --- | --- |
| Yayıncılar | `/cmd_vel_nav` {controller_server, behavior_server}, `/cmd_vel_selected` {twist_mux}, `/cmd_vel_smoothed` {velocity_smoother}, `/cmd_vel` {collision_monitor}, `/navigation/status` {navigation_status_relay} | tam eşleşme |
| Hedef sonucu | SUCCEEDED (4); `/navigation/status` aynı hedef için 4 | SUCCEEDED |
| Hedef hatası (gerçek) | 0.37 m, konum (9.71, 3.73) | ≤ 0.5 m |
| Kutuya en yakın merkez mesafesi | 1.18 m (kuzeyden dolaştı) | > 0.873 m |
| Hedef süresi | 83.5 s duvar | 420 s |
| Spin | 1.59 rad | > 1.2 rad |
| Backup | 0.29 m geri | > 0.2 m |
| Teleop | 123 `/cmd_vel_selected` örneğinin hepsi teleop; `/cmd_vel` en fazla 0.80 rad/s; bırakınca Nav2 devam | öncelik, ≤ 0.8, devam |
| Direkt `/cmd_vel` yayıncısı | 0 örnek | 0 |
| Koşu 2 (tam suit) | SUCCEEDED, hata 0.38 m, kutuya 1.18 m; spin 1.57 rad, backup 0.30 m; teleop 124 örnek, en fazla 0.80 rad/s, Nav2 devam; R7 `test_freshness_interlock` ve R6 `test_sim_mapping` aynı suitte geçti | aynı eşikler |
| Elle deneme 2 (aynı hedef, daraltılmış bölgeyle) | SUCCEEDED, kutuya 1.18 m, `/cmd_vel` en fazla 1 yayıncı | — |

## Ek (2026-11-11): Kilitlenme bulgusu, yöne duyarlı ön kapı ve Ground Station komutları

- Bulgu (GUI sim, Oğuzhan): teleop ile kutuya sürülen araç Collision Monitor `stop` bölgesinde durdu, sonra geri gitme ve dönüş de sıfırlandı; araç yalnız zinciri atlayan doğrudan `/cmd_vel` ile kurtarıldı (0.5 m geri).
- İzole ölçüm (gerçek Humble `collision_monitor` 1.1.20, sentetik duvar, 1.5 s komut):

| Bölge tipi | Duvar 0.95 m (bölge içi): ileri / geri / dönüş | Duvar 1.3 m | Duvar 2.0 m |
| --- | --- | --- | --- |
| `stop` (önde 1.00) | 0 / çıkış yok / çıkış yok | geçer | geçer |
| `approach` (time_before_collision 1 s ve 3 s) | 0.3 / -0.2 / 0.5 (hiç tetiklenmedi) | geçer | geçer |
| `slowdown` 0.4 (önde 1.50) | 0.12 / -0.08 / 0.2 | 0.12 / -0.08 / 0.2 | geçer |

- Karar (ADR "R8 ek"): `rover_vehicle` yöne duyarlı ön kapı + Collision Monitor `slowdown` 0.5.
- Koşu 3 (yeni ayarlar, tam suit 142 test, 0 hata, 2 atlanan): hedef SUCCEEDED, hata 0.26 m, kutuya en az 1.12 m (eşik 0.873); spin 1.59 rad, backup 0.30 m; teleop 201 örnek, `/cmd_vel` en fazla 0.80 rad/s, Nav2 devam; R7 testi tarama kaybında 0.228 s, komut kaybında 0.452 s durdu.
- `test_freshness_interlock` `test_2`: duvar önde → Collision Monitor ileri 0.10 m/s (yavaşlatma), aktüatör 0; geri -0.10 m/s geçer. Canlı GUI: kutuya 0.3 m/s teleop → ön modül ucu kutudan 0.17 m'de durdu (15 nokta), 0.26 m geri ve yerinde dönüş çalıştı.
- Ground Station → Gateway → Nav2 (ADR "Gateway Komut Dilimi"), canlı GUI sim, `gs-backend` API: (10, 3.5) `completed` 41 s (ilerleme %0 → %100), eve dönüşte "Durdur" 1 s içinde `cancelled` ve araç durdu, ikinci eve dönüş (0.22, 0.11) `completed`, (3, 1.5) `completed`, alan tarama `failed SURVEY_NOT_AVAILABLE`; görev sırasında `autonomous`; backend reddi 0.

## Ek 2 (2026-11-11): Harita kapısı (geri gitme ve dönüş hatırlanan haritaya göre)

- `test_freshness_interlock` `test_3` (gerçek Collision Monitor, sentetik ızgara): arkada haritalı engel varken Collision Monitor −0.20 m/s geçirir, aktüatör 0.0; engel ızgaradan kalkınca −0.20 m/s serbest.
- `test_sim_navigation` (lokal maliyet haritasında traversability katmanı + `rover_vehicle` harita kapısı, GUI sim aynı anda açıkken, yük ortalaması ~38/16 çekirdek): SUCCEEDED, hata 0.26 m, kutuya 1.11 m; spin 1.60 rad, backup 0.30 m (arka, gelinen yol olarak gözlenmiş); teleop 214 örnek ≤ 0.80 rad/s. Hedef süresi 133 s (GUI sim kapalıyken 83 s; fark makine yükü). Bu koşuda Humble `collision_monitor` testler bittikten sonra SIGINT temizliğinde −11 ile çöktü (upstream kapanış yarışı); kapanış testi yalnız o düğüm ve o kod için bunu kabul eder.

- Tam suit (harita kapısı dahil): 150 test, 0 hata, 2 atlanan; bu koşuda gerçek-hedef hatası **0.50 m** (eski eşik 0.5) çıktı.
- **Eşik revizyonu (sonuçları gördükten sonra, açıkça):** altı koşuda gerçek-hedef hatası 0.26-0.50 m dağıldı. Eski tek eşik Nav2'nin harita çerçevesindeki varış toleransını (0.3 m) ve haritanın dünya çerçevesine göre başlangıç kaymasını topluyordu. Yeni ölçüm: hedef harita çerçevesinde ≤ **0.35 m**; harita pozu, iki çerçeve başlangıç pozlarına hizalanarak gerçek konumla ≤ **0.35 m**. Sonraki iki koşu: harita hatası 0.26 / 0.26 m, harita-gerçek **0.01 / 0.00 m** (lokalizasyon doğru; 0.5 m'lik fark harita çerçevesinin spawn'a göre küçük kaymasıydı, R6'daki gibi başlangıca hizalayınca kayboldu).
- Canlı GUI sim (harita kapısı): açılışta geri komutu 0.00 m ("unobserved ground behind"); kutuya ileri → ön kapı; kutu önünde 180° dönüş serbest; kutuya doğru geri → arka kenar kutu yüzüne **0.27 m** kala durdu ("mapped obstacle behind", kutu LiDAR'ın görmediği arkadaydı); ileri serbest.
- İşlemci: aynı simde gölge süreç olarak R7 sürümü %29.3, yeni sürüm %33.2 (taban yük rclpy'nin 250 Hz `/clock` uyanmaları; tarama kontrolü sonra numpy'ye alındı).

## Sınırlar

- Humble Collision Monitor bölgeleri yönden bağımsızdır; sert durdurma bu yüzden `rover_vehicle` ön kapısındadır (yukarıdaki ek).
- LiDAR montaj düzleminin arkası kördür; arka/yan bölge ve geri gidiş yalnız haritadaki eski gözleme dayanır.
- Tek hedef, tek engel, statik dünya; dinamik engel ve dar geçit yok. Gerçek zaman oranı düşük headless sim.
- Hız/ivme/mesafe değerleri sim yer tutucusudur; fiziksel hareket kapısı kapalıdır.

# Simülasyon Elle Kontrol Listesi (R1-R8)

Gazebo simülasyonunda şu ana kadar teslim edilen Rover Core işinin (R1 model, R2 dünya/spawn/clock, R3 sensörler ve sentetik dedektör, R4 palet sürüşü ve watchdog, R5 lokal EKF) gözle ve elle kontrolü. Otomatik testlerin yerine geçmez; otomatik testler "passed" kanıtıdır, buradaki maddeler gözlemdir. Sonucu kendi `AI_WORKLOG.md`/`WORKLOG.md` kaydına yaz; eşikli ölçüm gerekiyorsa `EXP_*` kaydı aç ([TEST_AND_EXPERIMENT_STANDARD.md](TEST_AND_EXPERIMENT_STANDARD.md)).

Bu liste L1 simülasyon davranışını kontrol eder; fiziksel doğruluk, güvenlik veya mayın tespiti performansı iddiası taşımaz. Dedektörde "sinyal yok" bölgesi asla güvenli/temiz değildir ([MINE_AWARE_AREA_SURVEY.md](../00_overview/MINE_AWARE_AREA_SURVEY.md)).

## 0. Hazırlık

1. Sim image'ı güncel olmalı (R4'ten beri DART 6.13 build içerir). Kendi `.env` profilin yüklü olmalı.
2. Sim container içinde:

   ```bash
   source /opt/ros/humble/setup.bash
   cd /workspace/IKA/ros2_ws && colcon build --symlink-install && source install/setup.bash
   ros2 launch rover_bringup sim.launch.py rviz:=true
   ```

   Gazebo ve RViz (`rover_bringup/rviz/sim.rviz`, sabit frame `map`; `map` GLIM ilk pozunu verince, birkaç saniye içinde oluşur) açılır. Hibrit GPU'lu laptopta PRIME değişkenleri: [DOCKER_AND_DEVCONTAINER.md](../04_software/DOCKER_AND_DEVCONTAINER.md).
3. Her yeni terminalde iki `source` gerekir; yalnız `/opt/ros/humble` yüklenirse `rover_interfaces` mesajları "invalid" görünür:

   ```bash
   source /opt/ros/humble/setup.bash && source /workspace/IKA/ros2_ws/install/setup.bash
   ```

4. Klavye ile sürüş (ayrı terminal, tuşlar o terminale odaklıyken):

   ```bash
   ros2 run teleop_twist_keyboard teleop_twist_keyboard
   ```

   `i` ileri, `,` geri, `j`/`l` yerinde dönüş, `u o m .` kavis, `k` dur, `q`/`z` hız. Tuşu **basılı tut**: `rover_vehicle` 0.5 s komut gelmezse durdurur. Teleop'un doğrudan `/cmd_vel` yayınlaması yalnız Nav2'siz test içindir. R8 entegre zinciri `navigation:=true` ile açılır (aşağıda 5). Ayrık açılan bir terminal emülatörü `docker exec -it` tuşlarını iletmezse teleop'u VS Code terminalinden çalıştır.

5. R8 Nav2 zinciri (`/cmd_vel_nav` + `/cmd_vel_teleop` -> `twist_mux` -> `velocity_smoother` -> Collision Monitor -> `/cmd_vel`):

   ```bash
   ros2 launch rover_bringup sim.launch.py rviz:=true navigation:=true
   # ayrı terminal: operatör teleop'u artık yalnız /cmd_vel_teleop'a yazar
   ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -r cmd_vel:=/cmd_vel_teleop
   ```

   `navigation:=true` iken teleop'u **remap'siz** çalıştırma: doğrudan `/cmd_vel` ikinci yayıncı olur ve tek-otorite kuralını bozar (`check_velocity_authority.py` FAIL verir).

## 1. Kontroller

| # | MVP | Ne yap | Beklenen |
| --- | --- | --- | --- |
| 1 | R1/R2 | Gazebo'ya bak | Tek paletli rover orijinde, zeminde düz duruyor; 30×30 m alan çerçevesi, 2 kutu, duvar, sütun, rampa, ağaçlık-kayalık toprak açıklık (alanda dağınık ağaç/çalı/kaya, çevrede orman halkası; toprak engebesi yalnız görsel, paletler birkaç cm gömülü görünebilir) ve 4 zararsız hedef işaretçisi görünüyor. Başlangıç bölgesi ve hedeflere giden koridorlar boştur. |
| 2 | R2 | `ros2 topic hz /clock` | Tek, ilerleyen saat (~250 Hz, 4 ms adım). |
| 3 | R1/R5 | RViz TF/RobotModel; `ros2 run tf2_ros tf2_echo odom base_link` | Model `odom` içinde; sensör ve palet frame'leri bağlı. `map` frame'i **henüz yok** (R6). |
| 4 | R3 | RViz LiDAR ve kamera paneli | LiDAR (Airy 96 aday profili, kubbe öne yatık) rover'ın önündeki yarım uzayı gösteriyor: önde zemin ve engeller yoğun, arkada anlık kör alan var (beklenen); kamera ön sahneyi gösteriyor. |
| 5 | R3 | `ros2 topic hz` ile: `/sensors/lidar/points`, `/sensors/imu/data`, `/sensors/gnss/fix`, `/sensors/camera/front/image_raw`, `/sensors/ground_detector/reading` | Yaklaşık 10 / 100 / 5 / 15 / 10 Hz (GPU ile 2026-10-29 ölçümü). Yazılımsal render'da LiDAR/kamera biraz düşük olabilir. |
| 6 | R3 | `ros2 topic echo /sensors/gnss/fix --field latitude` | ~41.0082 civarı, metre düzeyinde gürültülü (sim-only georeferans). |
| 7 | R4 | Teleop `i` basılı | Rover ileri gidiyor; bırakınca ~0.5 s içinde duruyor. |
| 8 | R4 | Teleop `j` / `l` | Yerinde sola / sağa dönüş. |
| 9 | R4 | `ros2 topic echo /vehicle/status --field status` | Sürerken `driving`, bırakınca `no fresh /cmd_vel: actuator command zeroed`. |
| 10 | R4 | Rover'ı bir kutuya yavaşça sür | Engeller sabit (static); rover durur/kayar, engel kıpırdamaz. Doğrudan teleop Collision Monitor'den geçmediği için (R8) çarpışmayı hiçbir şey engellemez (beklenen). |
| 11 | R5 | RViz "EKF /localization/odometry" okları | Sürülen rotayı takip eden mavi oklar; "Track odometry" katmanı açılırsa turuncu oklar yakın. |
| 12 | R5 | `ros2 run rover_bringup localization_error_monitor.py` açıkken sür | Düz sürüşte hata ~0; kavisli sürüşte birkaç metrede birkaç cm-dm (aşağıdaki L1 notu). Yaw hatası < 1°. |
| 13 | R3 | Dedektör kafasını (gövde merkezinin 0.75 m önü, ön modül varsayımı) `inert_01` turuncu işaretinin (x 3.0, y 1.5; 2026-11-07'ye kadar işaretler hatalı olarak orijinde görünüyordu) üstüne sür; `ros2 topic echo /sensors/ground_detector/reading --field normalized_signal` | Hedefe yaklaşınca sinyal ~0.9'a yükseliyor, uzaklaşınca 0'a iniyor; `health: 1` (OK). Sinyal 0 bölgesi "temiz" anlamına gelmez. |
| 14 | R5 | Rampaya (merkez x -6, y 4; alçak ucu batıda x ≈ -8) batıdan doğuya doğru çık | Gözlem: rover tırmanıyorsa monitördeki `z` ve RViz eğimi artmalı. Takılırsa kaydet; rampa davranışı henüz otomatik test edilmedi. |
| 15 | R6 | `ros2 run tf2_ros tf2_echo map odom`; RViz "Map pose" okları | `map -> odom` var ve yavaş değişiyor; yeşil harita pozu oklar rotayı izliyor. Kavisli sürüşte EKF okları (mavi) birkaç dm sapabilir, harita pozu sapmaz. |
| 16 | R6 | Alanda birkaç tur at, RViz "3D map /mapping/points" | Ağaçlar, kayalar, engeller ve zemin birikmiş 3B voksel haritası olarak görünüyor; harita yaklaşık saniyede bir büyür (LiDAR'ın gördüğü yer ~1 s içinde haritaya girer), 20 m'den uzak dönüşler alınmaz. |
| 17 | R6 | RViz "Scan /sensors/lidar/scan" katmanını aç | Sarı tarama `base_link` çevresinde yalnız önde; arkada nokta yok (LiDAR öne yatık, arka anlık kör; boşluk 'serbest alan' değildir). |
| 18 | R6 | RViz "2D map /mapping/map" (ve isteğe bağlı "Traversability") katmanı | Ağaç gövdeleri, kayalar, kutular ve duvar siyah (dolu); görülen zemin açık; taç altı ve gölgeler bilinmiyor (gri). Boş hücre yalnız navigasyon doluluğudur, güvenli/temiz alan değildir. |
| 19 | R7 | Teleop `i` basılıyken başka terminalde `pkill -f __node:=lidar_scan_container` (öz-filtre + tarama bileşen konteyneri); sonra `ros2 launch rover_navigation scan_projection.launch.py use_sim_time:=true` | Tarama kesilince rover ~0.3 s içinde durur, `/vehicle/status` `no fresh /sensors/lidar/scan: actuator command zeroed`; tarama geri gelince `i` hâlâ basılıysa rover sarsıntısız (ivme sınırlı) yeniden hızlanır. 2026-11-07 ölçümü (GUI, tarama düğümü): 0.22 s'de durma, 0.58 s'de devam; headless konteyner: 0.50 s / 1.28 s (gerçek zaman oranı ~0.33). `rover_vehicle` logunda `actuator zeroed: scan not fresh` WARN görünür. |
| 20 | R8 | `navigation:=true`; `ros2 run rover_navigation check_velocity_authority.py --full-chain` | Dört `PASS`; `/cmd_vel`'in tek yayıncısı `collision_monitor`. |
| 21 | R8 | RViz araç çubuğunda "2D Goal Pose" ile büyük kutunun (x 6, y 2) arkasına, örn. (10, 3.5)'e hedef ver | Turuncu plan kutunun yanından geçer; araç dolaşarak hedefe gider, yeşil ayak izi (gövde + ön modül) kutuya değmez; `ros2 topic echo /navigation/status --field status_list` son durumda `status: 4` (SUCCEEDED). Kırmızı Collision Monitor yavaşlatma bölgesi aracın önünde 1.5 m'ye uzanır. |
| 22 | R8 | Araç hedefe giderken teleop terminalinde `j`'ye basılı tut, sonra bırak | Teleop önceliklidir: araç yerinde döner (en fazla 0.8 rad/s, smoother sınırı); bıraktıktan ~0.5 s sonra Nav2 kaldığı yerden devam eder. |
| 23 | R8 | Teleop ile aracı bir kayaya/kutuya doğru sür (`i`), sonra geri çek (`,`) ve yerinde döndür (`j`) | Engel önde ~1.5 m'ye girince hız yarıya iner (Collision Monitor yavaşlatma); ön modülün ~0.15 m önünde araç durur, `/vehicle/status` "obstacle in front stop zone: forward motion zeroed", Ground Station'da `OBSTACLE_AHEAD`. `,` ile geri ve `j`/`l` ile dönüş **çalışır** (ADR 2026-11-11 "R8 ek"); engel bölgeden çıkınca ileri yeniden serbest. |
| 25 | R8 | Aracı bir kutuya burnu dönük durdur, yerinde 180° döndür (`j`), sonra kutuya doğru geri git (`,` basılı) | Araç kutuyu önceden haritaladığı için geri giderken arka kenarı kutuya ~0.3 m kala durur; `/vehicle/status` "map gate: mapped obstacle behind: motion zeroed", Ground Station'da `REVERSE_BLOCKED`. İleri (`i`) serbest. Açılışta hiç geri gitmeden önce `,`: arkası hiç gözlenmediği için geri kapalıdır ("unobserved ground behind"); önce dönüp bakınca açılır. |
| 26 | R13 | Ground Station'da başlangıcın güneydoğusuna (x 1..5, y −3..0) bir dörtgen çiz → "Alan tarama" | Tank 4 şeridi Nav2 ile sürer, durum `autonomous`; görev kartı ilerler, faz `surveying` → `completed` ya da `partial` (şerit geçişlerinde küçük kalıntı kalabilir, dilim 2); alanlar 12 m² civarı. RViz'de `/mapping/survey_state` (Map, renk şeması `map`) ve `/navigation/survey_route` eklenebilir. Hiçbir yerde "güvenli/temiz" yazmaz. |
| 24 | R8/R9 | Gateway `home_xy:=0,0` ile açıkken Ground Station'da haritaya tıkla → "Hedefe git"; yolda "Durdur"; sonra "Eve dön" | Görev kartı `running` ve ilerleme yüzdesi, durum `autonomous`; varınca `completed`; "Durdur" ~1 s içinde `cancelled` ve araç durur; "Eve dön" başlangıca götürür. "Alan tarama" `failed SURVEY_NOT_AVAILABLE` (R13). |

## 2. Bilinen L1 Davranışları

- Kavisli sürüşte (ileri + dönüş) simüle paletler kayar; palet odometrisi mesafeyi ~%7 eksik verir (2026-10-29 gözlemi: ~1.5 m'de 0.11 m). EKF yaw'ı IMU ile doğru tutar, konum farkı R6 `map -> odom` ile düzelir. Düz sürüş ve yerinde dönüşte hata milimetre düzeyindedir (`EXP_SLAM_002`).
- Mutlak IMU yaw kullanılmaz; uzun sürüşte yön yavaşça kayabilir.
- `/diagnostics` robot_localization tarafından oluşturulur; sözleşme akışı değildir.
- `/sim/*` topic'leri (ör. gerçek konum) yalnız test/değerlendirme içindir; üretim kodu tüketmez.
- `navigation:=false` (varsayılan) iken teleop doğrudan `/cmd_vel`'e yazar; Collision Monitor ve Nav2 devrede değildir, rover engellere çarpabilir. `navigation:=true` iken teleop `/cmd_vel_teleop`'a yazılır ve zincirden geçer. `rover_vehicle` tazelik kilidi (R7) her iki durumda da yalnız komut veya tarama bayatlığında durdurur.

## 3. Otomatik Testler

```bash
cd /workspace/IKA/ros2_ws && colcon test && colcon test-result --verbose
```

2026-10-28 itibarıyla 62 test (R1 model, R2 smoke, R3 sensör kontratı ve dedektör, R4 sürüş/watchdog, R5 EKF config/IMU adaptörü/lokalizasyon) iki koşuda yeşildir. Repo validatörleri: `python3 interfaces/tests/validate_ros_contract.py` ve aynı klasördeki diğer `validate_*.py`.

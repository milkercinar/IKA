# Simülasyon Telemetrisi → Ground Station (canlı ve rosbag tekrar oynatma)

2026-11-08. Gateway telemetri dilimi (`rover_gateway`, R9'un öne çekilen ilk parçası) simülasyonun konum, durum ve batarya bilgisini Fake Rover'ın kullandığı aynı MQTT sözleşmesiyle yayınlar. 2026-11-11: komut dilimi eklendi; canlı simülasyonda (`navigation:=true`) UI'nın "Hedefe git / Durdur / Eve dön" düğmeleri Nav2'yi sürer ve görev durumu UI'ya döner. Ground Station backend/UI'da kod değişikliği gerekmez; sağlayıcı yalnız broker adresi ve `ROVER_ID` ile değişir.

```text
Gazebo sim  ──or──  ros2 bag play
      │ /localization/pose, /localization/odometry, /vehicle/status, /vehicle/battery
      ▼
rover_gateway telemetry_gateway ──MQTT──► broker ──► gs-backend ──HTTP/WS──► UI
```

Bu bir **simülasyon gösterimidir** (`SIMULATION_ONLY`). Gerçek tank otonom ya da UI'dan sürülebilir değildir; fiziksel hareket kapısı kapalıdır.

## UI'da ne görünür

| Görünür | Kaynak |
| --- | --- |
| Konum, yön, hız, iz (`local_map`, metre) | `rover/{id}/telemetry/pose`, 2 Hz |
| Durum: `idle` (komut yok), `manual` (operatör sürüyor), `stopped` + `LIDAR_STALE` (R7 LiDAR kilidi), `fault` | `rover/{id}/telemetry/status`, değişince hemen, yoksa 2 s'de bir |
| Batarya (sim değeri; gerilim/akım bilinmiyor → `null`) | `rover/{id}/telemetry/battery`, 10 s |
| Görev kartı: `running` + ilerleme %, `completed` / `cancelled` / `failed` + hata kodu; görev sırasında durum `autonomous` | `rover/{id}/mission/status` (yalnız canlı sim + Nav2) |

Alan tarama (2026-11-11, R13 dilim 1): UI'da poligon çiz → "Alan tarama": tank şeritleri Nav2 ile sürer; `mission/survey_status` faz/ilerleme/alanları (istenen, ulaşılabilir, geçerli taranan, bozulmuş, bilinmeyen, erişilemeyen) ve `navigation/survey_route` aday rotayı taşır; sonuç `completed` ya da `partial`. "Taranmış, belirti yok" güvenli/temiz demek değildir. Şüpheli bölgeden kaçınma (keep-out) R14'te.

Görünmez: 2D/3B harita ve hücre hücre tarama ızgarası (MQTT sözleşmesinde yok; RViz'de gösterilir), kamera. Bag tekrar oynatmada Nav2 olmadığından "Hedefe git" `failed NAV2_UNAVAILABLE` alır; bu beklenir.

Gateway'in ürettiği `fault_codes`: `LIDAR_STALE`, `VEHICLE_ERROR`, `VEHICLE_STATUS_STALE`, `LOCALIZATION_STALE`, `LOW_BATTERY`, `OBSTACLE_AHEAD` (aracın önünde engel; ileri kapalı, geri/dönüş serbest), `REVERSE_BLOCKED` (haritada arkada engel ya da hiç gözlenmemiş zemin; geri kapalı), `TURN_BLOCKED` (dönüş süpürmesinde haritalı engel; o yöne dönüş kapalı). Bir girdi 3 s (konum) / 5 s (araç durumu, batarya) gelmezse eski konum yayınlanmaz ve durum `fault`/`warning` olur.

## A. Canlı: Oğuzhan'ın bilgisayarı (GUI simülasyon)

1. Simülasyon Nav2 ile (`ros2 launch rover_bringup sim.launch.py rviz:=true navigation:=true`, bkz. `SIM_MANUAL_CHECKLIST.md`) çalışıyor olmalı. GUI ilk açılışta rover ekleme isteği zaman aşımına uğrarsa (`spawn_rover ... timed out`, Gazebo'da araç yok) simülasyonu yeniden başlatın.
2. Broker. Sim konteyneri broker'a Docker köprüsünden (`172.17.0.1`) ulaşır; Ubuntu'nun `apt` mosquitto'su varsayılan olarak yalnız `localhost` dinlediği için Docker mosquitto kullanılır ve port yalnız localhost'a ve Docker köprüsüne açılır (ağa açık değil):

   ```bash
   mkdir -p ~/ika-mqtt && printf 'listener 1883\nallow_anonymous true\n' > ~/ika-mqtt/mosquitto.conf
   docker run -d --name ika-mqtt -p 127.0.0.1:1883:1883 -p 172.17.0.1:1883:1883 \
     -v ~/ika-mqtt/mosquitto.conf:/mosquitto/config/mosquitto.conf:ro eclipse-mosquitto:2.0.18
   ```

3. Gateway, sim konteynerinin içinde (`172.17.0.1` = konteynerden host'taki broker):

   ```bash
   docker exec -it -e ROVER_ID=ika-dev-oguzhan -e ROVER_MODE=gazebo -e MQTT_HOST=172.17.0.1 ika-sim-gui \
     bash -c 'source /tmp/IKA/ros2_ws/install/setup.bash && ros2 launch rover_gateway telemetry.launch.py home_xy:=0,0'
   ```

   `home_xy:=0,0`: "Eve dön" hedefi harita orijini (simülasyonda spawn noktası). Verilmezse "Eve dön" `failed HOME_NOT_CONFIGURED` alır; ev asla uydurulmaz.

4. Backend ve UI (repo kökünden; `ROVER_ID` Gateway ile aynı olmalı):

   ```bash
   cd ground_station/backend && ROVER_ID=ika-dev-oguzhan MQTT_HOST=127.0.0.1 uv run --locked gs-backend
   cd ground_station/frontend && npm ci && npm run dev    # http://127.0.0.1:5173
   ```

5. UI'da haritaya tıkla → "Hedefe git": tank Nav2 ile gider, görev kartı ilerler, durum `autonomous`. "Durdur" Nav2 hedefini iptal eder. Teleop yalnız `/cmd_vel_teleop`'a (`--ros-args -r cmd_vel:=/cmd_vel_teleop`); teleop sürüşünde durum `manual`.

İki bilgisayarlı canlı gösterim (UI Zeynep'in bilgisayarında): broker Oğuzhan'ın bilgisayarında ağa açık dinler (yukarıdaki komutta `-p 1883:1883`), Zeynep'in backend'i `MQTT_HOST=<Oğuzhan'ın IP'si>` ile bağlanır. Kimlik doğrulama henüz yok; bunu yalnız sunum için kurulan ayrı, internete kapalı Wi-Fi/Ethernet ağında yapın.

## B. Kayıt: Oğuzhan'ın bilgisayarı

GPU'lu GUI simülasyonla kaydedin (headless yazılımsal render ~0.3× gerçek zamanda koşar; kayıt da o hızda oynar ve araç durumu seyrek gelir).

```bash
docker exec -it ika-sim-gui bash -c 'source /tmp/IKA/ros2_ws/install/setup.bash && mkdir -p /tmp/bags && cd /tmp/bags && ros2 run rover_bringup record_demo_bag.sh demo_drive'
# teleop ile sür, haritala; bitince bu terminalde Ctrl-C
docker cp ika-sim-gui:/tmp/bags/demo_drive ./demo_drive
```

`demo_drive/` klasörü (`metadata.yaml` + `demo_drive_0.db3`) birlikte, zip'lenip verilir. Ham LiDAR bulutu ve kamera yoktur; boyut ~0.8 MB/s, çoğu canlı 3B harita (`/mapping/points`); zip ~%25'e indirir. 2026-11-08 gösterim kaydı `demo_drive_20261108`: GUI sim, otomatik rota (iki hedef işareti, başlangıca dönüş, yerinde tam tur), 101 s, 79 MB, zip 18.5 MB; sürüşte LiDAR kilidi duruşu 0, durum `idle → manual → idle`.

## C. Tekrar oynatma: Zeynep'in Ubuntu bilgisayarı

Kendi makinesine ROS kurmak gerekmez; projenin ROS imajı yeterlidir.

```bash
# bir kez (repo kökünden)
docker build -f docker/Dockerfile.ros -t ika-dev-ros .
sudo apt install mosquitto

# her gösterimde: ROVER_ID backend'inkiyle aynı (zeynep.env: ika-dev-zeynep)
docker run --rm -it --network host -e ROVER_ID=ika-dev-zeynep -e ROVER_MODE=gazebo -e MQTT_HOST=127.0.0.1 -e ROS_DOMAIN_ID=44 \
  -v "$PWD":/workspace/IKA:ro -v /path/to/demo_drive:/bags/demo_drive:ro ika-dev-ros bash -c '
    cp -r /workspace/IKA /tmp/IKA && cd /tmp/IKA/ros2_ws && source /opt/ros/humble/setup.bash &&
    colcon build --packages-select rover_gateway > /tmp/build.log &&
    source install/setup.bash &&
    (ros2 launch rover_gateway telemetry.launch.py &) && sleep 3 &&
    ros2 bag play /bags/demo_drive --clock --loop'
```

Backend ve UI her zamanki gibi (`uv run --locked gs-backend`, `npm run dev`). İlk birkaç saniye, kayıttan veri gelene kadar durum `fault` (`VEHICLE_STATUS_STALE`) görünür; bu beklenir. `--loop` kaydı sürekli tekrarlar; her turun başında iz kayıt başlangıcına atlar. Oynatma bir komutu değiştirmez; bu kayıtlı bir sürüştür.

## Doğrulama (2026-11-08)

- `rover_gateway/test/test_telemetry.py`: 14 test (şema geçerliliği, durum eşlemesi, bayat girdi, batarya `null`, ihlal reddi).
- Canlı headless sim → mosquitto 2.0.18 → `gs-backend` → UI: konum/durum/batarya alındı, backend reddi 0; sürüşte `idle → manual → idle`, LiDAR kesilince `stopped/LIDAR_STALE`, geri gelince `manual`.
- Kayıt + `Dockerfile.ros` tabanlı imajda yalnız `rover_gateway` derlenip `ros2 bag play` → aynı backend: reddi 0.
- Aynı `ROVER_ID` ile iki Gateway aynı broker'a bağlanırsa birbirini düşürür (log uyarısı); rover başına tek Gateway çalıştırın.

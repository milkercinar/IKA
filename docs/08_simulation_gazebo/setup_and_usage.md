# Gazebo Setup and Usage

Status: Platform frozen; package/hardware-specific details may remain TBD.

Bu rehber, İKA digital twin ortamını kurma, günlük kullanma ve test çıktısını kaydetme akışını tanımlar. Donanım gelene kadar Gazebo, otonomi, AI ve Ground Station için ortak çalışma ortamıdır.

## Frozen Compatibility Matrix

Aşağıdaki host/runtime matrisi frozen’dır; ADR olmadan değiştirilmez:

| Karar | Durum |
| --- | --- |
| Linux host OS | Ubuntu 24.04.4 LTS amd64 |
| Container OS | Ubuntu 22.04 Jammy |
| ROS2 dağıtımı | Humble |
| Gazebo ailesi ve sürümü | Fortress |
| ROS2-Gazebo bridge paketi | Humble/Fortress compatible ros_gz packages |
| Nav2/SLAM paket sürümleri | TBD |
| GPU ve görüntü sürücüsü gereksinimleri | TBD |
| Native, container veya ikili geliştirme yaklaşımı | Docker + VS Code Dev Containers; Ground Station macOS native allowed |

Hostta Docker/VS Code çalışır; bütün Humble/Fortress komutları Jammy container içinde çalışır. Host ROS kurulumu proje runtime’ı değildir.

## Hedef Simülasyon Yapısı

Canonical sorumluluk ayrımı mevcut ROS 2 package yapısıdır:

```text
ros2_ws/src/
  rover_description/   Xacro/URDF, reviewed visual/collision assets and TF mounts
  rover_simulation/    Fortress worlds, plugins, bridges, scenarios and sim tests
  rover_bringup/       Integrated launch and parameter composition
  rover_localization/  Local/global mode-specific estimation
  rover_navigation/    GLIM 3D mapping + lio_map_bridge, scan projection, Nav2, teleop/safety command chain
  rover_vehicle/       Watchdog and sim/physical actuator adapter boundary
```

Mechanical native CAD is not stored as an informal simulation fork. Ahmet's accepted CAD/BOM handoff is imported into the single `rover_description`; behavior stays in `rover_simulation`. Personal experiments do not become authoritative without review.

## İlk Kurulum Akışı

1. `compatibility/env/oguzhan.env.example` dosyasını root `.env` olarak kopyala ve validator'ı çalıştır.
2. Ubuntu 24.04.4 host üzerinde `docker/Dockerfile.sim` / `sim` Compose profile ile Jammy-Humble-Fortress image'ını build et.
3. Container içinde rosdep/colcon ile ROS 2 çalışma alanı bağımlılıklarını doğrula ve paketleri build et.
4. Build/test kaydında host ve container sürümlerini ayrı yaz.
5. Boş bir dünya ile Gazebo'nun görsel veya headless çalıştığını doğrula.
6. Rover modelini spawn et; link, joint ve collision uyarılarını incele.
7. `/clock`, TF ve en az bir simüle sensör akışını doğrula.
8. Sonucu ilgili kişinin `WORKLOG.md` dosyasına kaydet.

Frozen sürümler uygulanır. Canonical Gazebo rover launch'ı `rover_bringup/sim.launch.py`'dir (R2-R5); profil `.env` içindeki `ROVER_ID`/`GZ_PARTITION`/`ROS_DOMAIN_ID` ile seçilir:

```bash
source /opt/ros/humble/setup.bash
cd /workspace/IKA/ros2_ws
colcon build --symlink-install
source install/setup.bash
ros2 launch rover_bringup sim.launch.py rviz:=true   # GUI + RViz; headless:=true sunucu
```

Elle kontrol adımları (teleop, RViz, EKF hatası, dedektör): [../11_testing/SIM_MANUAL_CHECKLIST.md](../11_testing/SIM_MANUAL_CHECKLIST.md).

Nav2/control katmanı eklendiğinde Humble'ın upstream navigation launch'ı yerine
`ros2 launch rover_navigation safe_navigation.launch.py` kullanılır. Gazebo
spawn/sensor smoke testi ile control-chain acceptance ayrı kaydedilir.

## Günlük Kullanım Akışı

### 1. Görev ve Profil Seç

- Kendi `ACTIVE_TASK.md` kaydını aç.
- [multi_user_profiles.md](multi_user_profiles.md) içinden kişisel profilini seç.
- Ortak dosya veya ortak entegrasyon gerekiyorsa diğer aktif görevleri kontrol et.

### 2. Oturumu İzole Et

Modern Gazebo kullanıldığında kişisel profile ait değerler oturum başında ayarlanır:

```bash
export ROS_DOMAIN_ID=<PERSONAL_DOMAIN_ID>
export GZ_PARTITION=<PERSONAL_GZ_PARTITION>
export ROVER_ID=<PERSONAL_ROVER_ID>
```

`ROVER_ID` tek canonical environment değişkenidir; launch, gateway, Fake Rover and tests use it. `IKA_ROVER_ID` kullanılmaz. Fortress için `GZ_PARTITION` zorunludur. Fortress'ın haberleşme kütüphanesi (ign-transport 11) yalnız `IGN_PARTITION` okur; `GZ_PARTITION`'ı yok sayar. Proje kimlik değişkeni `GZ_PARTITION` olarak kalır ve `rover_simulation/launch/world.launch.py` bunu `IGN_PARTITION`'a aktarır; `GZ_PARTITION` yoksa launch hata verir. Launch dışında elle `ign` komutu çalıştırırken `IGN_PARTITION=$GZ_PARTITION` verilmelidir (2026-10-28 R2'de doğrulandı).

### 3. Bileşenleri Sırayla Başlat

Canonical tek komut (R2): `ros2 launch rover_bringup sim.launch.py` (GUI) veya `headless:=true`. Dünya `ika_survey_field`, rover adı `ROVER_ID`'den gelir. Ayrıntı: `ros2_ws/src/rover_bringup/README.md`.

Önerilen sıra:

1. Gazebo world ve `/clock`.
2. Rover description, controller ve sensör plugin'leri.
3. ROS2-Gazebo bridge.
4. State estimation, SLAM/localization ve Nav2.
5. AI/perception node'ları.
6. Rover Gateway, MQTT ve Ground Station.

Bir launch dosyasının bütün sistemi açması hedeflenebilir; hata ayıklarken katmanlar ayrı açılmalıdır.

### 4. Sağlık Kontrolü Yap

En az şu kontroller uygulanır:

```bash
ros2 node list
ros2 topic list
ros2 topic hz <SENSOR_TOPIC>
ros2 topic echo <HEALTH_OR_STATUS_TOPIC> --once
```

Ayrıca:

- `/clock` ilerliyor mu?
- Simülasyon kullanan node'larda `use_sim_time` açık mı?
- `map -> odom -> base_link` ve sensör frame'leri kopuksuz mu?
- Topic adları ve türleri canonical Interface v1 ile birebir uyumlu mu?
- Rover entity, namespace ve MQTT rover kimliği kişisel profile ait mi?
- Ground Station yalnızca hedef profilden veri alıyor mu?

### 5. Senaryoyu Çalıştır

Her senaryo şu bilgileri taşımalıdır:

- Senaryo kimliği ve sürümü.
- World ve başlangıç pozu.
- Etkin sensörler.
- Beklenen görev akışı.
- Başarı/başarısızlık ölçütleri.
- Kullanılan config ve mümkünse rastgelelik seed'i.
- Log, rosbag, ekran kaydı veya test raporu konumu.

### 6. Oturumu Kapat ve Kaydet

- Süreçleri kontrollü kapat.
- Geçici entity veya retained MQTT mesajı kaldıysa temizlendiğini doğrula.
- Test sonucunu görev sahibinin `WORKLOG.md` dosyasına yaz.
- Mevcut seviye ve sonraki adımı `STATUS.md` içinde güncelle.
- Başka kişiye ihtiyaç varsa `HANDOFF.md` kaydı oluştur.

## Simülasyon Zamanı Kuralları

- Gazebo ile çalışan bütün zaman bağımlı ROS2 node'ları `use_sim_time:=true` kullanmalıdır.
- Aynı ROS domain'inde iki farklı `/clock` kaynağı çalıştırılmamalıdır.
- Timeout ve rate testleri simülasyon hız faktörünü hesaba katmalıdır.
- Kayıtlı veriyi replay ederken clock kaynağı açıkça seçilmelidir.

## Sık Hata Sınıfları

| Belirti | İlk kontrol |
| --- | --- |
| Başkasının robotu/topic'leri görünüyor | `ROS_DOMAIN_ID`, namespace ve profile bak |
| Gazebo entity adı zaten var | Kişisel entity/rover kimliğini doğrula |
| Node'lar zamanı bekliyor | `/clock` ve `use_sim_time` kontrolü yap |
| Sensör var ama Nav2/AI görmüyor | Bridge, topic adı, QoS ve frame kontrolü yap |
| Ground Station verileri karışıyor | MQTT rover kimliği ve retained mesajları kontrol et |
| TF ağacı kopuk | Frame adları, static transform ve timestamp kontrolü yap |
| Simülasyon kararsız/yavaş | Gerçek zaman faktörü, sensör rate'i, mesh/collision karmaşıklığı ve GPU kullanımını incele |

Kesin çözüm ve çalıştırılan komutlar iş günlüğüne yazılmalıdır; aynı sorun tekrarlandığında yalnızca sohbet geçmişine bağımlı kalınmamalıdır.

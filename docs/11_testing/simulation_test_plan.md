# Simulation Test Plan

## Amaç

Gazebo ve fake data ile gerçek donanım olmadan sistem parçalarını test etmek.

## Test Ön Koşulları

- Test eden kişi kendi profilini [../08_simulation_gazebo/multi_user_profiles.md](../08_simulation_gazebo/multi_user_profiles.md) içinden seçmelidir.
- Ortak testte `integration` profili ve tek koordinatör kullanılmalıdır.
- Simülasyon zamanı kullanan node'larda `use_sim_time` açık olmalıdır.
- Aynı ROS domain'inde tek `/clock` kaynağı bulunmalıdır.
- Kullanılan world, scenario, config, rover kimliği ve interface sürümü kaydedilmelidir.

## Testler

- Ground Station fake telemetry gösterimi.
- Haritadan waypoint seçimi.
- Mission JSON üretimi.
- MQTT command publish.
- Rover Gateway simülasyon bridge.
- Gazebo navigation goal.
- Simüle LiDAR ile obstacle avoidance.
- Simüle kamera ile AI detection.
- AI event'in UI'da görünmesi.
- Kişisel ROS domain ve Gazebo partition izolasyonu.
- TF ağacının `map -> odom -> base_link -> sensor frames` boyunca tutarlılığı.
- Sensör kesintisi, bağlantı kaybı ve eski timestamp senaryoları.
- Simülasyon kaynağı gerçek driver ile değiştirildiğinde üst seviye interface'in korunması.
- Zorlu arazi (R16, [ROUGH_TERRAIN_TEST_WORLD.md](../08_simulation_gazebo/ROUGH_TERRAIN_TEST_WORLD.md)): eğime gir/çık, sınır üstü eğim ve yan eğim, çukur/hendek/uçurum/merdiven boşluğuna giriş 0, merdiven çık/in, basamak, taşlık, devrilme bekçisi, eğimli alanda tarama. Her biri 3 tekrar, eşikler koşudan önce.

## Başarı Kriteri

Görev akışı simülasyonda uçtan uca çalışmalıdır:

```text
UI -> backend -> MQTT -> gateway -> ROS2/Gazebo -> telemetry/event -> UI
```

Test sonucu ilgili teknik bölümün `WORKLOG.md` dosyasına; birden fazla alanı kapsayan test sonucu ayrıca `workspaces/_shared/WORKLOG.md` dosyasına yazılmalıdır.

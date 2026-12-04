# EXP_SHUTDOWN_001 — `lidar_scan_container` kapanış çökmesi (SIGSEGV)

## Deney Başlığı

- **İlker (HANDOFF 2026-12-03, AI-FULLCHECK-001):** `test_sim_colorized_points` kapanışında `component_container` −11 ile çöküyor. Kendi konteynerinde 5 koşunun 4'ünde.
- **Yerli kurulumda (Oğuzhan'ın makinesi):**
  - önce 13 denemede 0 (sentetik bulut 8, renkli bulut testi 5);
  - EXP_RELEASE_005 deneme 2'nin ilk 28 koşusunda 1 kez: `test_sim_terrain_rough` koşu 8, "component_container-17 crashed". Sürüş ölçütleri geçmişti, koşu kapanış denetiminden düştü.
- **Çekirdek günlüğü (2026-12-03 21:20:47):**
  - `component_conta[186626]: segfault ... ip 000074be1fea8651 ... in librclcpp.so[74be1fe63000+e9000]`;
  - ana iş parçacığı.
- **Sembol çözümü** (`ros-humble-rclcpp-dbgsym` 16.0.23, kurulu sürümle aynı derleme kimliği; kurulmadan açıldı), adres 0xf3651:
  - `AllocatorMemoryStrategy::~AllocatorMemoryStrategy`
  - → `std::vector<std::shared_ptr<rclcpp::Waitable>>::~vector`
  - → `_Sp_counted_base::_M_release`.
- **Mekanizma:**
  - Hazır `component_container` kapanışta önce `ComponentManager`'ı yıkıyor; bileşen kütüphaneleri boşaltılıyor (dlclose).
  - Yürütücü ondan sonra yıkılıyor. Bellek stratejisi, süreç içi iletim (intra-process) aboneliklerinin `Waitable` kopyalarını hâlâ tutuyor.
  - Bu nesnelerin denetim blokları boşaltılan kütüphanelerin kodunu kullanıyor; son bırakma okunamayan bellekte çöküyor.
  - Çökme bizim filtre kodumuzda değil; kapanış sırası ile süreç içi iletimin birleşimi.

## Değişiklik (tek değişken: kabın kapanış sırası)

- `rover_navigation/scan_container` (yeni, `src/scan_container.cpp`):
  - aynı `rclcpp_components::ComponentManager` ve tek iş parçacıklı yürütücü;
  - `spin` bitince önce yürütücü yıkılır (kütüphaneler yüklüyken), sonra yönetici ve bileşenleri.
- `scan_projection.launch.py`: `lidar_scan_container` artık bu programla açılır.
- Değişmeyenler:
  - bileşenler, parametreler, süreç içi iletim, konu adları;
  - sözleşmeler.

## Hipotez ve kabul ölçütleri

Koşudan önce sabit (2026-12-03 21:40). Koşu sonrası değişmez.

1. Derleme ve birim testleri: `rover_navigation` `colcon test` hatasız.
2. İşlev aynı:
   - `test_sim_smoke` ×1, `test_sim_mapping` ×1, `test_sim_colorized_points` ×1 `PASSED`;
   - `/sensors/lidar/scan` yayınlanıyor (smoke testinin denetimi).
3. Kapanış:
   - EXP_TERRAIN_007 ×10 serileri (eğim, dağ, çukur) ve sonraki sürüm denemesinin bütün koşularında "component_container ... crashed" ya da `scan_container` için −11 **0**;
   - çekirdek günlüğünde `scan_container` segfault **0**.
4. İlker'in konteynerinde `test_sim_colorized_points` ×5 kapanış temiz. İlker koşar, sonucu HANDOFF'a yazar; bu ölçüt bilgi amaçlıdır, yerli sürüm eşiği değildir.

Düşerse: çekirdek günlüğünden yeni adres çözülür; süreç içi iletimi kapatmak ayrı bir deney olarak değerlendirilir (bulut başına ~2.7 MB kopya).

## Ortam

- Experiment ID: EXP_SHUTDOWN_001
- Tarih: 2026-12-03 –
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Dal: `feature/scan-container-shutdown` (`0988dbb` üstüne). EXP_RELEASE_005 deneme 2 bitmeden derlenmez ve koşulmaz (tek Gazebo, koşu sırasında derleme yok).
- Fiziksel donanım: yok.

## Sonuçlar

Ara sonuç, 2026-12-04 00:50. Aday `4dde894` ve sonrası, yerli koşucu:

1. Derleme: `scan_container` derlendi, kuruldu. `rover_navigation` Python birim testleri hatasız (pytest). C++ `colcon test` bu gece ayrıca koşulmadı.
2. İşlev:
   - `test_sim_smoke` ×1 ve `test_sim_colorized_points` ×1 `PASSED` (`~/ika_r18_runs/night/n1`);
   - `test_sim_mapping` ×1 bu gece koşulmadı (eksik).
3. Kapanış:
   - EXP_VEG_002 (6) ve EXP_TERRAIN_007 (21) koşularının **27/27**'sinde `lidar_scan_container` "process has finished cleanly";
   - −11 **0**; çekirdek günlüğünde `scan_container` segfault'u **0**.
   - Aynı aralıkta 4 kapanışta `collision_monitor` −11 (Humble bilinen kapanış çökmesi, testlerin muaf tuttuğu); bu deneyle ilgisiz.
4. İlker'in konteynerinde ×5: İlker'de (HANDOFF).

Ölçüt 3 sonraki serilerde (EXP_TERRAIN_010/008/009) sayılmaya devam eder.

### Son durum (2026-12-04 07:26)

- `test_sim_mapping` ×1 `PASSED` (`~/ika_r18_runs/night/tdel`, `night/deliver-2` `3b43038`). Ölçüt 2'nin eksiği kapandı.
- Kapanış, gece boyunca `~/ika_r18_runs/night/` altındaki bütün koşular (t*, veg2, n1, diag):
  - **78/78**'inde `lidar_scan_container` "process has finished cleanly";
  - −11 ve segfault 0;
  - seriler: EXP_VEG_002, EXP_TERRAIN_007 / 010 / 008 / 009 / 013, EXP_NAV_003, tanı koşuları ve teslim denetimi.
- C++ `colcon test` ayrıca koşulmadı.
- İlker'in konteynerinde ×5 denemesi İlker'de (HANDOFF).

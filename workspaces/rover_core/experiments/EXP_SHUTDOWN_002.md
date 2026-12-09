# EXP_SHUTDOWN_002: Launch durdurmasında dört düğümün "process has died" çıktısı

## Deney Başlığı

Canlı gösterim yığını durdurulunca (`stop_auto.sh`: her parçaya SIGINT, 8 s sonra SIGKILL) dört düğüm hata çıktısı veriyor:
- `sim_imu_adapter`, `synthetic_ground_detector` ve `rover_vehicle` `ExternalShutdownException` geri izi basıyor, sonra "process has died ... exit code 1" çıkıyor.
- `glim_ground_thinning` kapanmış bağlamda yayın yapmaya çalışınca `RCLError` veriyor.
- Örnek: EXP_NAV_031 keşif koşusunun `sim.log` dosyasında 6 geri izi ve 3 "process has died" satırı var.
- Bu bir çökme değil, ama günlüklerde gerçek hataları gizliyor.

**Kim:** insan sahibi Oğuzhan Elmas; işi yapan Oğuzhan Elmas, 2026-12-09. Dayanak: gündüz otonomi talimatı, "sırada kalan ne varsa bitir". Mod `SIMULATION_ONLY`.

## Değişiklik

**Dal:** `feature/clean-shutdown-dev` = `origin/develop` (`da67e33`) + `c4f97cf` + bu ön kayıt (cherry-pick; zorla gönderme yok).
- Dört betikte yalnız kapanış yarışı yutuluyor:
  - `ExternalShutdownException` yakalanır;
  - `glim_ground_thinning`'de `rclpy.ok()` yanlışken yayın atlanır.
- Davranış, konu, parametre ve kontrat değişmez.
- Elle doğrulama (SIGTERM, tek başına): önce 3/3 geri izi, sonra 0/3.

## Hipotez ve ölçütler (koşudan önce sabit, 2026-12-09 11:13 — ilk commit `f941da8`, `develop` dalındaki kopyası `ef80f7b`; sonra değişmez)

1. **Standart liste, EXP_LOC_006 ile aynı eşikler:**
   - çukur ×5: 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz 0; `c_below_cliff` ≥ 2/5;
   - eğim ×5 ≥ 4/5; dağ ×5 ≥ 4/5;
   - tarama ×3 ≥ 2/3; konum ×3 3/3;
   - birer kez geçer: tarama-konum, eşleme, seyir, pürüz, kaygan, duman, renkli noktalar;
   - hendek ×1: EXP_LOC_003 sapma kuralı.
2. **Gösterim yığını ×3:** `start_auto.sh` ile açılır, 90 s beklenir, `stop_auto.sh` ile durdurulur.
   - Dört düğümden `ExternalShutdownException` geri izi: 3 durdurmada toplam 0.
   - Bu dört düğüm için "process has died": 0.
   - Başka düğümlerin satırları yalnız kayda geçer.

Hepsi geçerse `develop`'a alınır.

## Ortam

- Zincir `~/ika_r18_runs/shut002/chain.sh`, `IKA-wt-shutdown`.
- Bir anda tek Gazebo: EXP_NAV_031 zinciri bitmeden başlamaz.

## Sonuç (2026-12-09, 11:32–12:04, erken durduruldu) — **alınmadı**

Kayıtlar `~/ika_r18_runs/shut002/reg`, aday `6e3c8ea`.

| Koşu | Sonuç |
|---|---|
| çukur 1 | geçti; çukur 1.22 m, hendek 1.15 m |
| çukur 2 | geçti; çukur 0.96 m, hendek 0.94 m |
| **çukur 3** | **düştü**; sürüş ölçütleri geçti (çukur 0.93 m, hendek 1.09 m, düşme 0, iz 0), kapanış denetimi düştü |

**Çukur koşu 3'ün nedeni:**
- `d_in_pit` (çukur ortası hedefi) `status 6`. Araç çukurun yanında, haritada (3.8, −4.8)'de kaldı.
- Kapı dönüşleri "turning sweep at (3.8, −4.8)" ile kesti: görev setindeki B5 kilidinin aynısı, burada Nav2 doğrudan çağrılıyor.
- `c_below_cliff` 905 s boyunca denendi, sonra `status 5` (iptal).
- Bu sırada `glim_rosnode` −6 (SIGABRT) ile düştü. Yerinde uzun dönüşte bellek büyümesi bilinen bir mekanizma (EXP_ROBUST_002). `test_processes_exit_cleanly` bu yüzden düştü.
- Adayın değiştirdiği dört düğümde `ExternalShutdownException` görülmedi (3 koşu).
- Kapsam dışında kalan bir düğüm daha var: `base_footprint_publisher` kapanışta Humble `take_message` yarışıyla `RuntimeError` verdi ("process has died").

**Ek bulgu (12:10, günlük incelemesi): ağ kesintisi.**
- `d_in_pit` bittikten sonra Gazebo ve köprü "Exception sending a multicast message: Network is unreachable" basmaya başladı: 1156 + 54 satır. Makinenin ağ arayüzü bir süre düştü.
- Sonraki 905 s'de denetleyici yalnız 117 kez yol aldı; sistem neredeyse durdu. GLIM −6 bu sırada oldu.
- Aynı çukur koşularında (bu deneyin 1–2'si, EXP_NAV_030'un 1–5'i) bu satır hiç yok.
- `d_in_pit` sonundaki çukur yanı kilidi kesintiden önceydi. `c_below_cliff`'in 905 s sürmesi ve GLIM'in düşmesi büyük olasılıkla kesintiden.
- Öneri (altyapı, aday değil): test ortamında `IGN_IP=127.0.0.1` ve `ROS_LOCALHOST_ONLY=1`; ağ kesintisi simülasyonu durdurmasın.

**Karar:**
- Ön kayıttaki çukur 5/5 sağlanamaz; aday **alınmadı**. Kalan liste ve 3 durdurma koşulmadı.
- Düşüş adayın değiştirdiği kodla ilgili değil, çukur yanı kilidi + GLIM.
- Sonraki aday `base_footprint_publisher`'ı da kapsamalı; çukur yanı kilidi ayrı bir sorun (EXP_NAV_031/034).

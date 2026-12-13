# EXP_TERRAIN_NAT_005: ilerlemeyi harita (GLIM) konumunda ölçmek — palet kayınca kurtarma çalışsın

## Deney Başlığı

EXP_TERRAIN_NAT_003'te `mountain` koşularının üçünde de araç zirvenin yanındaki 0,18 m'lik taşa oturdu. Sonra 1800 s boyunca yerinden kımıldamadı. Bu sürede Nav2 bir kez bile "ilerleme yok" demedi, bu yüzden kurtarma turu (temizle, bekle, geri çekil) hiç çalışmadı.

Sebep: `controller_server` ilerlemeyi odom çerçevesindeki konumla ölçüyor. Palet odometrisi yerinde dönen paletleri hareket sayıyor. GLIM'in harita konumu ise yerinde duruyordu: 15 s'lik pencerelerde medyan 0,18 m, pencerelerin %97'si 0,3 m'nin altında.

**Kim:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- Mod: `SIMULATION_ONLY`. Belirti görülmeyen zemin güvenli, temiz ya da mayınsız sayılmaz.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Aday:**
- `feature/nav-map-progress`, commit `e0c92e7`. Üstünde NAT_004 adayı (`3bebcf9`) var.
- `rover_navigation::MapFrameProgressChecker`: Nav2'nin `PoseProgressChecker`'ı. Parametreler aynı (0,3 m, 0,3 rad, 15 s); tek fark, konumu `map` çerçevesine çevirip ölçmesi. Dönüşüm yoksa verilen konumu kullanır.
- gtest 3/3: palet kayması ilerleme sayılmaz, gerçek hareket sayılır, duran araç sayılmaz.
- Güvenlik zinciri, harita kuralları ve contract değişmez.
- NAT_004 adayı alınmazsa bu aday veri toplanmadan `develop` üzerine yeniden kurulur ve bu dosyaya not düşülür.

**Aşama A (doğal arazi; NAT_003/004 ile aynı 10 koşu, harita dökümüyle):**
- A1 (hedef hata): hiçbir koşuda, gezinme etkinken araç gerçek konumda ≥ 120 s boyunca 0,3 m'den az hareket edip bu sürede hiç `follow_path` iptali ya da kurtarma görülmemiş olmaz. 5 s'lik `pose sim` satırları ve günlükteki iptal satırlarıyla ölçülür.
- A2 (gerileme yok): `hills` + `mountain` zirve `SUCCEEDED` (≤ 0,6 m) **≥ 5/6**.
- Bilgi:
  - kurtarma turlarının sayısı;
  - geri çekilmenin aracı taştan kurtarıp kurtarmadığı;
  - hedef sonuçları ve düşüş türleri.

**Aşama B (eski parkurlar, gerileme yok):** NAT_003/004 aşama B ile aynı.
- ×5, her biri **≥ 4/5 `PASSED`**: `slopes`, `mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar`, `hazard_approach`.
- `ditch` ×3, zarf kuralıyla ≥ 2/3.
- `test_sim_survey` ×1.

**Karar:**
- A1, A2 ve B geçerse aday `develop`'a girer.
- Biri düşerse girmez.
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası için.

**Veri öncesi ek (2026-12-13 03:33): A1 ölçüm aracı.**
- `~/ika_r18_runs/nat005/tools/a1_eval.py`. Ölçüt aynı, yalnız nasıl sayılacağı yazıldı:
  - Gezinme etkin: `bt_navigator` "Begin navigating" ile "Goal succeeded/failed/canceled" arası.
  - Olay: `follow_path` iptali, `behavior_server` "Running <davranış>" ya da "Failed to make progress". Olay, kendinden önceki son `pose sim` satırının zamanına bağlanır.
  - İhlal: gezinme etkinken bir `pose sim` noktasından başlayıp ≥ 120 s boyunca o noktanın 0,3 m'si içinde kalan ve arada olay olmayan dönem.
- Aracın sınaması, eski kodun NAT_003 kayıtlarıyla yapıldı: `mountain` 3/3 ihlal (1101–1748 s sessiz takılma), diğer 7 koşu temiz. Eski davranış A1'den düşüyor, beklendiği gibi.

**Veri öncesi ek 2 (2026-12-13 05:27): aday `develop` üzerinde, aşama W üçüncü dünya.**
- NAT_004 alınmadı (A1 4/6). Ön kayıttaki kurala göre aday, veri toplanmadan `develop` (`f9b5a65`) üzerine yeniden kuruldu: `feature/nav-map-progress-2`, commit **`dc85470`**. İçerik `e0c92e7` ile aynı (yalnız ilerleme denetçisi). Testler 63/63 (ilerleme denetçisi 3/3, `terrain_hazards`).
- Aşama W (yalnız bilgi, kararı etkilemez): üçüncü doğal dünya (`ridge`, `basin`, `benches`) ×2. A'dan sonra, B'den önce koşulur.
- A1, A2, B ölçütleri ve karar kuralı değişmedi.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo. NAT_004 bittikten sonra koşulur.

## Sonuç

(koşudan sonra)

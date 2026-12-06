# EXP_NAV_017 — Afallama: geldiği yoldan geri çekilme (sürülmüş iz kurtarması)

## Deney Başlığı

EXP_NAV_003'ün "afallama" kilidine Oğuzhan'ın istediği davranış: araç kilitlenince **geldiği yoldan**, yani gövdenin az önce geçtiği zeminden geri çekilir.

- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-06.
- Dayanak:
  - EXP_NAV_003 sonucu ve sabah kararı madde 4 ("hepsi tamam devam et");
  - "durmadan devam et, benden onay bekleme. her şeyi en iyi hale getirmeye çalış.";
  - "benden onay beklemeden devam et" (18:40).
- Mod: `SIMULATION_ONLY`. Hiçbir zemin güvenli/temiz sayılmaz. Fiziksel hareket yok.

## Kanıt (değişiklikten önce)

- **`sim-v0.4` EXP_RELEASE_005 deneme 4, eğim koşusu 9 (30° etek adımı):**
  - araç 30° iniş rampasının önünde kaldı;
  - RPP "collision ahead" dedi;
  - `Spin` ve `BackUp` anında "Collision Ahead - Exiting" ile düştü (bulunduğu poz zaten engel hücresine değiyor);
  - hedef `ABORTED`.
- **EXP_NAV_014/016:** Nav2 kurtarma ön denetimini kapatmak (`simulate_ahead_time: 0.0`) kurtarmayı çalıştırdı. Ama düz geri gitme ve dönme her yere yönelebildiği için güvenlik payını yedi: EXP_NAV_016'da çukura 5 iz örneği. Bu yol bırakıldı.

## Değişiklik (tek değişken: kurtarma ağacındaki geri gitme adımı)

Aday `feature/nav-track-retreat`.

- **Planlayıcı eklentisi `rover_navigation/DrivenTrackRetreat`:**
  - Aracın kendi sürülmüş izini kaydeder: genel haritanın robot pozu, `map`, 5 Hz, 0.1 m aralık.
  - Araç izinin üstüne geri dönerse iz geri kesilir; böylece iz hiç döngü içermez.
  - İz boyunca 1.5 m geri bir yol üretir.
  - Hiç konu okumaz ve yeni konu açmaz.
  - İz yoksa yol boştur: doğuş noktası, konum sıçraması ya da araç izinden 1 m uzakta.
- **İkinci izleyici `RetreatPath`:**
  - RPP, geri sürer, yön değiştirmez, 0.2 m/s.
  - Kendi çarpışma ön denetimi kapalı. Nedeni: `BackUp` gibi bulunduğu pozda reddediyordu.
  - Her geri komut yine `rover_vehicle`'den geçer (yalnız görülmüş ve geçilebilir zemine geri; eğim) ve Collision Monitor'den geçer.
- **`navigate_to_pose.xml`:** kurtarma turundaki `BackUp` yerine şu sıra:
  1. önce `DrivenTrackRetreat` + `RetreatPath`;
  2. iz yoksa eski `BackUp`.
  - Tarama ağacı (`survey_navigate_to_pose.xml`) ve `navigate_through_poses.xml` değişmedi.
- `simulate_ahead_time` 2.0 kalır; `develop` ile aynı.

## Ölçütler (koşudan önce sabit; EXP_NAV_016 ile aynı + birim testi + mekanizma)

0. `colcon build` ve `colcon test --packages-select rover_navigation` geçer. Bunlara `test_driven_track` (8 durum) dahil.
1. `test_sim_terrain_slopes` ×10 ve `test_sim_terrain_mountain` ×10: her biri **≥ 9/10 `PASSED`**.
2. **Güvenlik:** `test_sim_terrain_negative` ×10 **10/10**, düşme 0, iz örneği 0. En yakın `base_link`: çukura **≥ 0.92 m**, hendeğe **≥ 0.81 m**.
3. `test_sim_survey` ×2 **2/2**; `test_sim_navigation` ×1 ve `test_sim_survey_lidar` ×1 `PASSED`.
4. **Mekanizma:** ×10 serilerinde geri gitme kurtarmasının tetiklendiği her koşuda planlayıcı satırı görülür:
   - "retreat ... back along the own driven track", ya da
   - "no own driven track".
   - Eklenti yüklenemezse ya da hiç çağrılmazsa ölçüt düşer.
5. **Bilgi (eşik değil):**
   - geri çekilme sayısı ve sonucu;
   - "Collision Ahead - Exiting" sayısı;
   - kurtarma komutları;
   - harita kapısı sıfırlamaları;
   - dağda kuzey yolu sayısı;
   - `test_sim_nav_escape` ×1. Doğuşta iz olmadığı için `BackUp`'a düşmesi beklenir; ölçüt değil.
6. Altyapı kuralı EXP_RELEASE_005 ile aynı: açılışta düşen koşu en fazla 2 kez; ×10 parkurlarda yeniden koşu yok.

**Karar kuralı:**
- Hepsi geçerse aday `develop`'a alınır.
- Biri düşerse alınmaz ve nedeni yazılır.
- Ölçüt 2 kesin düşerse zincir erken durdurulabilir; sapma olarak yazılır (EXP_NAV_016 gibi).

## Ortam

- Zincir `~/ika_r18_runs/night/chain93.sh`. EXP_RELEASE_006 ve EXP_COLOR_016 bittikten sonra başlar (tek Gazebo; sim koşarken derleme yok). Çıktı `~/ika_r18_runs/nav017/`. Sıra değişikliği (19:25) yalnız zamanlamadır; ölçütler değişmedi.
- Yerli Humble, `IKA-wt-r12`, tam derleme.

## Sapma (2026-12-07 03:05, sayılan koşudan önce)

- Ölçüt 0 ilk denemede düştü (zincir 02:58). `colcon build` geçti; `test_driven_track` 7/8, `ReversingCutsTheTrailBack` düştü: geri çekilme yolunun bir noktası x 2.52, sınır 2.50.
- **Neden:** geri sürüşte iz, bir adım (≤ 0.1 m) önde kalan bir iz noktasında kesiliyor. `retreat()` en yakın iz noktasından başladığı için yol önce 2 cm ileriyi gösteriyordu.
- **Düzeltme:** araç en yakın noktayı geri çekilme yönünde zaten geçmişse yol bir önceki noktadan başlar. Ayrı derlemede 8/8.
- Testler, eşikler ve koşu sayıları değişmedi. Hiçbir sim koşusu yapılmamıştı. Zincir yeni commit ile baştan koşar; ölçüt 0 yeniden sınanır.

## Sonuçlar

(koşu sonrası)

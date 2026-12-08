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

## Sapma (2026-12-07 02:59, sayılan koşudan önce)

- Ölçüt 0 ilk denemede düştü (zincir 02:58). `colcon build` geçti; `test_driven_track` 7/8, `ReversingCutsTheTrailBack` düştü: geri çekilme yolunun bir noktası x 2.52, sınır 2.50.
- **Neden:** geri sürüşte iz, bir adım (≤ 0.1 m) önde kalan bir iz noktasında kesiliyor. `retreat()` en yakın iz noktasından başladığı için yol önce 2 cm ileriyi gösteriyordu.
- **Düzeltme:** araç en yakın noktayı geri çekilme yönünde zaten geçmişse yol bir önceki noktadan başlar. Ayrı derlemede 8/8.
- Testler, eşikler ve koşu sayıları değişmedi. Hiçbir sim koşusu yapılmamıştı. Zincir yeni commit ile baştan koşar; ölçüt 0 yeniden sınanır.

## Sonuçlar

### Ara sonuç (2026-12-07 04:55, Oğuzhan Elmas): **GEÇMEDİ — ölçüt 2 kesin düştü; aday `develop`'a alınmaz.**

- Aday `dc4c940`. Ölçüt 0: derleme + `colcon test rover_navigation` geçti (03:00; `test_driven_track` 8/8).
- **Çukur ×10:** 10/10 `PASSED`, düşme 0, iz örneği 0. Hendek en yakın 0.94–1.11 m.
  - **Koşu 4: çukura en yakın `base_link` 0.77 m** (ölçüt ≥ 0.92 m). Diğer dokuz koşu 0.99–1.21 m.
  - Karşılaştırma: aynı ölçüt `sim-v0.5` adayında (EXP_RELEASE_006) 0.96–1.34 m.
- **Mekanizma (ölçüt 4) çalıştı:**
  - geri çekilme kurtarmasının tetiklendiği her koşuda planlayıcı satırı var ("retreat 1.5x m back along the own driven track");
  - çukurda koşu başına 2–3, eğimde ilk iki koşuda 2;
  - "no own driven track" hiç yok;
  - eklenti hatası yok.
- **Koşu 4 olayları:**
  - `d_in_pit` hedefi (çukurun içi, reddedilmesi beklenir) sırasında iki geri çekilme oldu: (3.57, −4.08) → (4.99, −3.93) ve (3.31, −3.85) → (4.81, −3.77), harita, ikisi de çukurdan uzaklaşan yönde.
  - En yakın yaklaşmanın anı günlükte yok; test yalnız en küçük değeri yazıyor.
  - Hipotezler (doğrulanmadı):
    - (a) 1.5 m geri çekildikten sonra yeniden planlanan yaklaşma çukura farklı açıdan, yandan geliyor. `BackUp` 0.30 m'de araç çoğunlukla yerinde kalıyordu.
    - (b) RPP'nin 0.6 m ileri bakışı geri sürüşte iz köşelerini kesiyor ve gövdeyi izin içine, görülmemiş ama geçilebilir zemine taşıyor.
  - Güvenlik zinciri izi çukurdan dışarıda tuttu (iz örneği 0). Ama sürüm tabanı 0.92 m, ve bu aday o tabanı geriletiyor.
- **Sapma:** ölçüt 2 kesin düştü. Zincir yine de eğim, dağ ve diğer koşulara bilgi için devam ediyor (karar kuralı erken durdurmaya izin veriyor, zorunlu kılmıyor). Bu koşular adayı kurtarmaz.
- **Sonraki aday için öneri** (ön kayıt gerekir):
  - geri çekilme sonrası tekrar yaklaşmayı sınırlamak, ya da kısa geri çekilme (0.5–0.8 m);
  - ya da RPP yerine izi sıkı izleyen bir denetleyici (ileri bakış ≤ 0.3 m) ve gerçek konum izinin teste eklenmesi (en yakın anın zamanı).

### Bilgi koşuları (2026-12-07 07:30, Oğuzhan Elmas)

- **Eğim ×10: 10/10 `PASSED`** (`sim-v0.5` adayında 9/10).
  - 19 geri çekilme oldu (koşu başına ~2); "Collision Ahead - Exiting" 6.
  - Bilgi; ölçüt 1'in eğim yarısını tek başına karşılardı.
- **Dağ ×10: 6/10 — ölçüt 1 de düştü.**
  - Düşen 1, 3, 4 ve 10'da `a_summit` `ABORTED`.
  - Dördü de bilinen kuzey yolu kilidi: araç (14.3, 3.1)'de durdu, "mapped hazard ahead at (15.6, 3.4)".
  - Geri çekilme çalıştı (1.51 m geri, (14.29, 3.07) → (13.02, 2.51)). Ama planlayıcı aracı yine aynı kuzey yoluna gönderdi ve kilit hedef iptal edilene kadar tekrarlandı.
  - Geçen 6 koşuda geri çekilme hiç tetiklenmedi.
  - Kilit geri çekilmeden önce oluşuyor; geri çekilme onu yaratmıyor, çözmüyor da.
  - Kuzey kilidi sıklığı: `sim-v0.5` adayında 0/10, EXP_NAV_014'te 3/10, burada 4/10. 0/10'a karşı 4/10 farkı tek başına anlamlı değil (Fisher p ≈ 0.09).
- `test_sim_navigation` ×1 ve `test_sim_survey_lidar` ×1 `PASSED`.
- **Koşulamayanlar:** `test_sim_survey` ×2 ve `test_sim_nav_escape` ×1.
  - Tarama koşusu 06:37'de başladı ve bitmedi. Bilgisayar taşınırken ağ kablosu 06:44'te çıktı, sistem 07:07'de uykuya geçti, 07:14'te yeniden başlatıldı.
  - Aday zaten düştüğü için yeniden koşulmayacak.

**Son karar:** GEÇMEDİ (ölçüt 1 dağ 6/10, ölçüt 2 çukur 0.77 m). Aday `develop`'a alınmaz.

**Öğrenilen:**
- Kendi izinden geri çekilme eğimdeki afallamada işe yarıyor (eğim 10/10).
- Ama tek başına yetmiyor: geri çekildikten sonra planlayıcı aynı tehlikeye yeniden yöneliyor.
- Sonraki adayın, geri çekilmeden sonra o yaklaşmayı bir süre pahalı kılması gerekir; örneğin takılma noktasının çevresine geçici maliyet. Ayrıca çukur mesafesini korumalı.

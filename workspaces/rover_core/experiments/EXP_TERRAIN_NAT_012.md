# EXP_TERRAIN_NAT_012: doğal arazi paketi (NAT_011) + lattice cost_penalty 3,0; tüm aşamalar sonuna kadar

## Deney Başlığı

NAT_011 (paket: düzlem zemini, sütun düzeltmesi, State Lattice, harita çerçevesinde ilerleme denetçisi) 4 koşudan sonra durdu, 6/12.

- `hills` 1 ve `mountain` 1: 6/6.
- Mekanizma ölçütleri geçti (yakalama %49 / %62, sütun ortancası 3,5, en uzun sessiz takılma 5 s).
- `gullies` 1 ve `rocky` 1: araç bir engelin dibine sokuldu; kaya yan yüzünden gövdeye ~0,18 m kaldı.
  - O yan yüzü yalnız 1 m'lik tarama dilimi görüyordu. Tarama gövdeyle eğik; 6,7° yatışta yan tarafta yerden ~0,08 m'ye iniyor.
  - Gövde payının içine engel düşünce RPP, BackUp ("Collision Ahead - Exiting DriveOnHeading") ve lattice ("Starting point in lethal space") hareket etmedi.
  - NAT_008 (NavFn) de aynı noktada aynı biçimde takılmıştı.

**Canlı oturum** (`natcolor/rocky`, paket, kayıt + `coll_*.png`): rota, iki kaya kümesinin engel paylarının üst üste bindiği yarıktan geçiyor; araç sonunda her yanı engelli bir cebe giriyor.

**Çevrimdışı karşılaştırma** (`rocky` 1'in tuzaktan önceki haritası; gerçek `planner_server` + lattice, 25 rastgele çift + zirve yaklaşması):

| Ayar | Rastgele çiftler | Zirve yaklaşması |
|---|---|---|
| Engel payı genişletme (`cost_scaling` 2,0, yarıçap 1,6) | değişmedi | değişmedi |
| `cost_penalty` 3,0 | yol/kuş uçuşu oranı 1,42 → 1,55 | 3,1 m → 9,8 m; lethal hücreye en yakın 0,63 → 0,72 m |

**Aday:** paket + `cost_penalty` 3,0. Değerlendirilen ama seçilmeyenler:
- Harita eşiğini 0,13 m'ye indirmek: çevrimdışı, sürülmüş hücrede yanlış engel 27 → 112.
- Tarama dilimini yataylamak: rampaları engel yapar (R16) ve güvenlik zincirinin girdisidir.

**Kim:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- Sahip yetkisi (2026-12-13 ~05:45): "en iyi çalışan sürümü çıkarmalıyız ... onay beklemeden devam et". Ek talimat: "tamam devam et durma".
- Mod: `SIMULATION_ONLY`. Belirti görülmeyen zemin güvenli, temiz ya da mayınsız sayılmaz.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Aday:**
- `feature/nav-natural-bundle`, commit `ead98bb`. Bu, NAT_011 adayı `300c990` + `cost_penalty` 3,0; `develop` `7f678b1` üzerinde.
- Birim testleri 66/66 (`terrain_hazards`, ilerleme denetçisi).
- 2B tarama dilimi, eşikler, güvenlik zinciri (map gate, tilt guard), davranış ağaçları (6 tekrar) ve contract değişmez.

**Ölçüm araçları:**
- `nat008/tools/live_eval.py`: yayınlanan engel katmanı.
- `nat010/tools/columns.py`: sütunlar.
- `nat005/tools/a1_eval.py`: sessiz takılma.
- `nat005/tools/classify.py`: düşüş türleri.

**Aşama A (doğal arazi; NAT_006/008 ile aynı 10 koşu, harita dökümüyle):**
- A1: doğal hedef `SUCCEEDED` **≥ 23/30** (taban 16–21/30; NAT_008 18/30).
- A2: `hills` + `mountain` zirve **≥ 5/6**.
- A3 (taş): 0,15–0,20 m taş yakalama **≥ %36**, 0,20–0,25 m **≥ %55**.
- A4 (yanlış engel):
  - 0,10–0,15 m taş yakalama **≤ %25**.
  - Taş ve ağaçtan uzak, sürülmüş hücrede engel toplamı **≤ 60**.
- A5 (sütun): 5 m'den fazla yukarı sabitlenmiş sütun, koşu başına ortanca **≤ 5** (taban 48–49).
- A6 (sessiz takılma, NAT_005 A1 aynen): hiçbir koşuda ≥ 120 s, gerçek konumda < 0,3 m hareket ve hiç iptal/kurtarma görülmeyen dönem yok.

**Aşama W (`natural_terrain_3`, ×2):** `ridge`, `basin`, `benches`.
- W1: `ridge` hedef **≥ 3/6** (taban 0/3).
- Bilgi: `basin`, `benches`.

**Aşama B (eski parkurlar, gerileme yok):**
- ×5, her biri **≥ 4/5 `PASSED`**: `slopes`, `mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar`, `hazard_approach`.
- `ditch` ×3, zarf kuralıyla ≥ 2/3.
- Birer kez geçer: `test_sim_survey`, `test_sim_colorized_points`, `test_sim_navigation`, `test_sim_hazard`.
- `test_sim_nav_escape` ×2 ve `test_sim_ramp_over` ×2: **2/2**.

**Erken durdurma yok:** A, W ve B sonuna kadar koşulur, bir ölçüt düşse bile. Böylece her parça ve eski parkurlar için tam veri olur.

**Karar:**
- Hepsi geçerse paket `develop`'a girer. Sonraki sim sürümünün adayı olur; `main`/etiket için sahip onayı gerekir.
- Biri düşerse paket girmez. Düşen parça mekanizma ölçütlerinden belirlenir; geçen parçalar için yeni bir ön kayıt yazılır.
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası için. Bellek yetmezliği ve saat sıçraması bağımsız sayılmaz.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo, `bash ~/ika_r18_runs/nat012/run.sh` (A, W, B sırasıyla).

## Sonuç

**A ve W** (13:29–15:28). B koşuyor; karar B'den sonra yazılır. A1, A4 ve W1 düştüğü için paket bu deneyle `develop`'a giremez.

| Ölçüt | Eşik | Sonuç | Durum |
|---|---|---|---|
| A1: doğal hedef | ≥ 23/30 | 19/30 | düştü |
| A2: zirve | ≥ 5/6 | 6/6 | geçti |
| A3: 0,15–0,20 / 0,20–0,25 m taş yakalama | ≥ %36 / ≥ %55 | 106/227 = %47 / 65/87 = %75 | geçti |
| A4: 0,10–0,15 m taş yakalama | ≤ %25 | %16 | geçti |
| A4: uzak sürülmüş hücrede engel | ≤ 60 | 133 (119'u `hills` 1) | düştü |
| A5: yüksek sütun ortancası | ≤ 5 | 4,5 | geçti |
| A6: en uzun sessiz takılma | 120 s içinde iptal/kurtarma | 34 s | geçti |
| W1: `ridge` | ≥ 3/6 | 0/6 | düştü |

**Koşu başına hedef:**
- `hills` 2, 2, 3.
- `mountain` 3, 3, 3.
- `gullies` 0, 0.
- `rocky` 2, 1.
- W: `ridge` 0, 0; `basin` 1, 3; `benches` 0, 0.

**Düşüş nedenleri:**
- **`hills` 1 dönüşü — yükseklik kaydı:**
  - 383–398 s'de GLIM dikey kaydı. Yükseklik kaydı önce kazançla izledi; ofset -0,11 → -0,37 m.
  - Bu arada yeni zemin çapaları kaymış yükseklikte yazıldı.
  - Sonra -0,49 m'lik artık, 20 tarama boyunca sürdüğü için "gerçek sıçrama" sayılıp benimsendi.
  - Haritada iki zemin katmanı oluştu: başlangıç bölgesinde, sürülmüş 119 hücre engel oldu.
- **`hills` 2 dönüşü:** 15° yan eğimde palet kayması. Harita çerçevesinde ilerleme yok; çevrede ölümcül hücre yok. NAT_006 `hills` 2 de aynı noktadaydı.
- **`gullies` 1:** vadi ağzında gölge şeridi (97 hücre). Araç dudağa güneye bakarak yaklaştı; dudağın ötesi görünmedi.
- **`gullies` 2:** zirveye 6 m kala, 20° tırmanışta sağdaki basamak kenarının dibinde kilitlendi.
- **`rocky` 2:** zirveden 1,7 m sonra sabit tuzak (NAT_006, NAT_008'de de aynı nokta). Önde 0,151 m'lik taş (haritada sınırda, taramada engel), arkada kaya.
- **`ridge`:** sırt gövde için fazla dardı; lattice 21 kez yol bulamadı. Test dünyası düzeltildi (`develop` `9ee224d`).
- **`benches`:** zirve 0,3 m basamak kenarlarıyla çevrili, en dik nokta 36,7°. Harita bunları engel sayıyor; araç zirvenin 0,67–0,74 m yanında kaldı. Test dünyası sorunu; açık.
- **Ortak kilitlenme deseni** (`status 6` ve ≤ 0,5 m sürülen hedefler: A'da 4, W'de 5): engel gövde payının içinde; RPP, BackUp ve planlayıcı hareket etmiyor. NAT_013'te EscapeBackUp eklendi.

**B** (15:28–16:02): `slopes` 1/3. Koşu 1 geçti; koşu 2 ve 3'te `e_30deg_top` düştü.
- Test, aracın 30°'lik rampanın ulaşılabilir en yakın noktasına 4,5 m içinde varmasını bekliyor. Araç 7,73 / 7,84 m'de kaldı; 42–50 s sonra `status 6`.
- Nedeni aynı kilitlenme: 25° rampanın üstünden sonraki hedefe geçerken RPP "collision ahead" verdi, BackUp "Collision Ahead - Exiting DriveOnHeading" ile reddetti.
- `slopes` ölçütü (≥ 4/5) tutamaz hale geldi.

**Karar: alınmadı** (2026-12-13 16:02). A1, A4, W1 ve B `slopes` düştü.

**Ön kayıttan sapma:** ön kayıtta "erken durdurma yok" yazıyordu. B 16:02'de, `slopes` 3'ten sonra durduruldu.
- Gerekçe: kararın bütün ölçütleri belirlenmişti. Kaçış eklenmiş aday (NAT_013) sıradaydı ve kendi tam B verisini toplayacak. Kalan ~4,5 saatlik B bu aday için yeni karar bilgisi üretmeyecekti.
- Eski parkurlardaki tam gerileme verisi NAT_013'ten gelecek.

**Düzeltme (2026-12-13 16:32, commit `745983c`): çevrimdışı karşılaştırma geçersizdi.**
- Ne oldu: tezgâh betiği yalnız `ros2 run` sarmalayıcısını kapatıyordu. Önceki ayarların `planner_server`'ları ayakta kaldı ve aynı eylemi yanıtladı.
- Hangi sonuçlar etkilendi: "engel payını genişletmek etkisiz" ve "`cost_penalty` 3 zirve yaklaşmasında 0,63 → 0,72 m" sonuçları.
- Temiz tekrar (her süreç kendi grubunda, sonda grup olarak kapatılıyor; aynı harita, 25 çift + zirve yaklaşması):

| Ayar | Rastgele çiftler (yol/kuş uçuşu) | Zirve yaklaşması |
|---|---|---|
| Taban (`cost_scaling` 3,0, yarıçap 1,0, `cost_penalty` 2,0) | 1,42 | 3,12 m, 0,63 m |
| `cost_penalty` 3,0 | 1,40 | 3,12 m, 0,63 m (fark yok) |
| `cost_scaling` 2,0, yarıçap 1,6 | 1,47 | 3,21 m, 0,72 m |
| `cost_scaling` 2,0, yarıçap 1,6 + `cost_penalty` 3,0 + `rotation_penalty` 1,0 | 1,42; en yakın ortanca 1,00 → 1,17 m | 3,12 m, 0,63 m |

- Sonuç:
  - Bu adayın `cost_penalty` 3,0 seçimi bir yanılgıya dayanıyordu. Etkisi yok ya da çok küçük.
  - Engel payını genişletmek yolları biraz açıyor.
  - NAT_012 kararı değişmez.


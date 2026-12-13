# EXP_TERRAIN_NAT_014: doğal arazi paketi — kaçış öncesi yerel harita temizliği, yerinde dönüş, geniş planlama payı

## Deney Başlığı

**NAT_013 aşama A** (paket + EscapeBackUp):
- Hedef 20/30 (bu seride en yüksek; taban 16–21).
- Zirve 6/6.
- Taş yakalama %55 / %74.
- Yanlış engel 29.
- Sütun ortancası 3,5.
- En uzun sessiz takılma 63 s.
- Düşen ölçütler: A1 (20 < 23) ve A7 (kıpırdamadan düşen hedef 5 > 2).

İki kalan düşüş nedeni:

1. **Kaçış reddi.** `rocky` 1 ve `gullies` 2'de 16 kaçışın 14'ü "newly covered lethal or unknown cell behind" ile reddedildi.
   - O anda `/mapping/traversability`'de aracın arkasında ölümcül ya da bilinmeyen hücre yoktu (`gullies` 2: 15 hücre, 10'u sürülmüş).
   - Kaçış yerel maliyet haritasına bakıyor. 2B taramanın işaretleri, ön kubbe LiDAR'ın kör bölgesinde (arkada) ışın izlemeyle hiç temizlenmiyor; önceki yönlerden kalan bayat işaretler kaçışı kesiyor.
   - Düzeltme: kaçıştan hemen önce yerel harita temizlenir. Kaçış kuralı ve aracın geri map gate'i aynen kalır.
2. **Hedef çevresinde döngü.** Lattice hedefe istenen yönle varmak için 2 m'lik yaylarla döngü çiziyor.
   - Örnekler: `hills` 1 zirvesi 134 m, `hills` 3 zirvesi 228 m / 700 s (rota 27 m).
   - Yerinde dönüş cezası 5,0 (Nav2 varsayılanı); paletli araç yerinde dönebiliyor.
   - Çevrimdışı (temiz tezgâh, `hills` haritası, 25 çift): `rotation_penalty` 1,0 ile yol/kuş uçuşu oranı 1,48 → 1,35, engelden uzaklık biraz arttı.

Ek: NAT_012'nin `cost_penalty` 3,0'ı geri alınır (dayanağı kirli bir karşılaştırmaydı). Global maliyet haritasında engel payı genişler; temiz tekrarda yollar engel yan yüzlerinden açıldı.

**Kim:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- Sahip yetkisi (2026-12-13 ~05:45): "en iyi çalışan sürümü çıkarmalıyız ... onay beklemeden devam et". Ek talimatlar: "tamam devam et durma", "tamam devam et, durma". Kaçış ADR'si 2026-12-10'da kabul edildi.
- Mod: `SIMULATION_ONLY`. Belirti görülmeyen zemin güvenli, temiz ya da mayınsız sayılmaz.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Aday:**
- `feature/nav-natural-bundle-3`, commit `acef6d2`. Bu, NAT_013 adayı `e18152e` (paket + EscapeBackUp + dünya 3 gövdeye sığıyor) ve şunlar:
  - lattice `rotation_penalty` 5,0 → 1,0;
  - `cost_penalty` 3,0 → 2,0 (NAT_012 düzeltmesi);
  - yalnız global maliyet haritasında engel payı: `cost_scaling_factor` 2,0, `inflation_radius` 1,6;
  - davranış ağaçlarında kaçıştan hemen önce yerel harita temizliği;
  - kaçış reddinde hücre, maliyet ve konum günlüğü.
- Birim testleri 73/73.
- Birim testleri 66/66 (`terrain_hazards`, ilerleme denetçisi).
- 2B tarama dilimi, eşikler, güvenlik zinciri (map gate, tilt guard; aracın geri map gate'i kaçışta da yürürlükte) ve contract değişmez. Davranış ağacında: BackUp → yerel harita temizliği + `escape_backup` (6 tekrar aynı). Yerel maliyet haritası (RPP ve davranışlar) değişmez.

**Ölçüm araçları:**
- `nat008/tools/live_eval.py`: yayınlanan engel katmanı.
- `nat010/tools/columns.py`: sütunlar.
- `nat005/tools/a1_eval.py`: sessiz takılma.
- `nat005/tools/classify.py`: düşüş türleri.

**Aşama A (doğal arazi; NAT_006/008 ile aynı 10 koşu, harita dökümüyle):**
- A1: doğal hedef `SUCCEEDED` **≥ 23/30** (taban 16–21/30; NAT_008 18, NAT_012 19, NAT_013 20).
- A2: `hills` + `mountain` zirve **≥ 5/6**.
- A3 (taş): 0,15–0,20 m taş yakalama **≥ %36**, 0,20–0,25 m **≥ %55**.
- A4 (yanlış engel):
  - 0,10–0,15 m taş yakalama **≤ %25**.
  - Taş ve ağaçtan uzak, sürülmüş hücrede engel toplamı **≤ 60**.
- A5 (sütun): 5 m'den fazla yukarı sabitlenmiş sütun, koşu başına ortanca **≤ 5** (taban 48–49).
- A6 (sessiz takılma, NAT_005 A1 aynen): hiçbir koşuda ≥ 120 s, gerçek konumda < 0,3 m hareket ve hiç iptal/kurtarma görülmeyen dönem yok.
- A8 (bilgi): hedef başına sürülen yol / doğrusal mesafe; en uzun hedef süresi (NAT_013 `hills` 3 zirve: 228 m, 700 s).
- A7 (kilitlenme): `status 6` ile biten ve hedef süresince ≤ 0,5 m sürülen hedef sayısı **≤ 2** (NAT_013 A: 5; NAT_012 A: 4).

**Aşama W (`natural_terrain_3`, ×2):** `ridge`, `basin`, `benches`.
- W1: `ridge` hedef **≥ 3/6** (taban 0/3).
- Bilgi: `basin`, `benches`.

**Aşama B (eski parkurlar, gerileme yok):**
- ×5, her biri **≥ 4/5 `PASSED`**: `slopes`, `mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar`, `hazard_approach`.
- `ditch` ×3, zarf kuralıyla ≥ 2/3.
- Birer kez geçer: `test_sim_survey`, `test_sim_colorized_points`, `test_sim_navigation`, `test_sim_hazard`.
- `test_sim_ramp_over` ×2: **2/2**.
- `test_sim_nav_escape` ×2: bilgi. Bu test `develop`'ta geçmiyor (EXP_NAV_003 tabanı 0/2). Sahnede aracın arkası bilinmeyen hücre ve kaçış tasarım gereği oraya gitmiyor (EXP_NAV_045). NAT_007–012 ön kayıtlarında bu test yanlışlıkla 2/2 ölçütü olarak yazılmıştı.

**Erken durdurma yok** (NAT_012 gibi): A, W ve B sonuna kadar koşulur, bir ölçüt düşse bile. Böylece her parça ve eski parkurlar için tam veri olur.

**Karar:**
- Hepsi geçerse paket `develop`'a girer. Sonraki sim sürümünün adayı olur; `main`/etiket için sahip onayı gerekir.
- Biri düşerse paket girmez. Düşen parça mekanizma ölçütlerinden belirlenir; geçen parçalar için yeni bir ön kayıt yazılır.
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası için. Bellek yetmezliği ve saat sıçraması bağımsız sayılmaz.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo, `bash ~/ika_r18_runs/nat014/run.sh` (A, W, B sırasıyla).

**Sıra:** NAT_013 W bittikten sonra. NAT_013 B koşulmaz; gerekçe NAT_013 belgesinde.

## Sonuç

**Karar: alınmadı** (2026-12-13 20:29). A1, A4, A5 ve W1 düştü.

**Aşama A** (18:15–19:55):

| Ölçüt | Eşik | Sonuç | Durum |
|---|---|---|---|
| A1: doğal hedef | ≥ 23/30 | 19/30 | düştü |
| A2: zirve | ≥ 5/6 | 6/6 | geçti |
| A3: 0,15–0,20 / 0,20–0,25 m taş yakalama | ≥ %36 / ≥ %55 | 110/226 = %49 / 61/85 = %72 | geçti |
| A4: 0,10–0,15 m taş yakalama | ≤ %25 | %22 | geçti |
| A4: uzak sürülmüş hücrede engel | ≤ 60 | 123 (117'si `hills` 1) | düştü |
| A5: yüksek sütun ortancası | ≤ 5 | 6,5 | düştü |
| A6: en uzun sessiz takılma | 120 s içinde iptal/kurtarma | 68 s | geçti |
| A7: kıpırdamadan düşen hedef | ≤ 2 | 1 (NAT_013'te 5) | geçti |

- A4 notu: `hills` 1'de araç 0,111 m'lik taşa gövdeyle oturdu. Aynı taş NAT_010 `hills` 1 ve NAT_013 `hills` 3'te de aynı sonucu verdi; simdeki gövde altı açıklığı 0,10 m. Engeller bu sırada gövdenin altında oluştu.
- A5 notu: kalan yüksek sütunlar (koşu başına 2–16) gerçek yüksek yüzeyleri de içeriyor (ağaç taçları). Bu koşularda 63–465 sütun aşağı kaydırıldı.

**Koşu başına hedef ve kaçış** (kaçış çağrı / tamamlanan):

| Koşu | Hedef | Kaçış |
|---|---|---|
| `hills` 1 | 1 | 4/2 |
| `hills` 2 | 2 | 2/2 |
| `hills` 3 | 3 | — |
| `mountain` 1–3 | 3, 3, 3 | 1/1 |
| `gullies` 1 | 1 | 4/2 |
| `gullies` 2 | 1 | 6/4 |
| `rocky` 1 | 2 | 3/3 |
| `rocky` 2 | 0 | 6/6 |

- Kaçış toplamı 26 çağrı, 20 tamamlandı (%77). NAT_013 `rocky` 1 + `gullies` 2'de bu oran 2/16'ydı.
- Reddedilen kaçışlarda engel hücresi 3B haritadan geliyordu (maliyet 254, yerel harita temizlendikten sonra).
- Döngü azaldı: `hills` 1 zirvesi 100 s / 30,6 m (NAT_013'te 423 s / 134 m).

**Aşama W** (19:55–20:29): 9/18.
- `ridge` 2/6, W1 düştü. İki koşuda da zirveye 2,8–7,8 m kala lattice yol bulamadı. Sırttaki ~2,5 m'lik koridorda tek bir basamak hücresi var; dönüşler başarılı.
- `basin` 6/6.
- `benches` 1/6. `benches` zirvesine ilk kez ulaşıldı.

**B koşulmadı** (ön kayıttaki "erken durdurma yok" kuralından sapma; 20:29'da B'nin ilk testi başlamadan durduruldu).
- Gerekçe: karar belirlenmişti. Develop'a aday olan, bu paketin hata düzeltmesi parçaları (NAT_015) sıradaydı ve kendi tam B verisini toplayacak.
- Not: bu kural NAT_012–014'te üç kez çiğnendi. Bundan sonra bu kural yalnız gerçekten uygulanacaksa yazılacak.

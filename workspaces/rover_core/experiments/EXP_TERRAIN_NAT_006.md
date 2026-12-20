# EXP_TERRAIN_NAT_006: 0,05 m yükseklik dilimi — 0,15 m engel eşiği gerçekten 0,15 m'de çalışsın

## Deney Başlığı

EXP_TERRAIN_NAT_003'te araç `mountain` zirvesinin yanında 0,18 m'lik bir taşa üç koşuda da oturdu.

Engel bandı 0,15 m'den başlıyor, ama yükseklik 0,1 m'lik voksellerin **alt kenarından** ölçülüyor. Bir taşın tepe vokselinin alt kenarı, taşın tepesinden 0,1 m'ye kadar aşağıda kalabiliyor. Bu yüzden eşik pratikte 0,20–0,25 m gibi çalışıyor. NAT_003 dökümlerinden ölçüm (10 koşu, son döküm):

| Taş yüksekliği | Taş sayısı | Engel olarak yakalanan |
|---|---|---|
| 0,10–0,15 m | 249 | %7 |
| 0,15–0,20 m | 241 | **%24** |
| 0,20–0,25 m | 92 | **%53** |

Ayrıca taşlara ve ağaçlara uzak olup aracın üstünden geçtiği hücrelerde toplam 63 engel hücresi var (sahte engel ölçüsü).

**Sahip kararı (2026-12-13 ~05:45):** "hepsine daha iyi çalışacak şekilde karar ver ... tankın gerçek yüksekliği bir süre yok ... şimdilik mantıklı kararlar ver".
- Simdeki gövde altı açıklığı (0,10 m) değişmiyor. Benzer boyda paletli platformlar 90–120 mm (AgileX Bunker 90 mm, Bunker Pro 120 mm). Gerçek değer CAD'den gelecek.
- Engel eşiği 0,15 m kalıyor (ot kararı, EXP_VEG_002).
- Değişen yalnız ölçümün inceliği.

**Kim:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- Mod: `SIMULATION_ONLY`. Belirti görülmeyen zemin güvenli, temiz ya da mayınsız sayılmaz.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Aday:**
- `feature/nav-zbin-fine`, commit `67313b9` (`develop` `3fc11b9` üzerinde).
- `map_projection.yaml`: `z_bin_m` 0,1 → **0,05**. Yeni `points_z_bin_m: 0.1`.
- `/mapping/points` 0,1 m voksellerde birleştirilerek yayınlanır. Interface v1'deki "0.2 m × 0.1 m" tanımı değişmez.
- Bant hesabı bin indeksleriyle yapılır. Eski hesapla birebir aynı sonucu verdiği birim testle gösterildi.
- Hız: 300×300 hücre, 200 dilimde üç bant hesabı 0,15 s. Eski hesap 100 dilimde 0,24 s'ydi.
- Eşikler, güvenlik zinciri, topic'ler ve contract değişmez.
- `rover_navigation` `terrain_hazards` testleri 61/61.
- NAT_005 adayı (`dc85470`) alınırsa bu aday, veri toplanmadan `develop`'un yeni ucuna yeniden kurulur ve bu dosyaya not düşülür.

**Aşama A (doğal arazi; NAT_003/004/005 ile aynı 10 koşu, harita dökümüyle):**
- A1 (hedef): son dökümlerde taş yakalama (`~/ika_r18_runs/nat006/tools/stone_eval.py`, döküm `z_bin`'iyle):
  - 0,15–0,20 m taşlar **≥ %45**;
  - 0,20–0,25 m taşlar **≥ %70**.
- A2 (gerileme yok): `hills` + `mountain` zirve `SUCCEEDED` (≤ 0,6 m) **≥ 5/6**.
- A3 (sahte engel sınırı):
  - taşlara ve ağaçlara uzak, sürülen hücrelerde engel toplamı **≤ 126** (NAT_003'ün iki katı);
  - 0,10–0,15 m taşların yakalanma oranı **≤ %25**.
- Bilgi: `mountain` zirve taşına oturma var mı; bütün test sonuçları; harita döngü süresi.

**Aşama B (eski parkurlar, gerileme yok):** NAT_003/004/005 ile aynı, artı renkli noktalar.
- ×5, her biri **≥ 4/5 `PASSED`**: `slopes`, `mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar`, `hazard_approach`.
- `ditch` ×3, zarf kuralıyla ≥ 2/3.
- `test_sim_survey` ×1.
- `test_sim_colorized_points` ×1 (`/mapping/points` tüketicisi).

**Karar:**
- A1, A2, A3 ve B geçerse aday `develop`'a girer.
- Biri düşerse girmez.
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası için. Bellek yetmezliği ve saat sıçraması bağımsız sayılmaz.

**Veri öncesi ek (2026-12-13 08:00): ek gerekçe ve bilgi ölçüsü; ölçütler değişmedi.**
- NAT_005 alınmadı. Aday `develop` üzerinde kaldığı için yeniden kurulmadı.
- NAT_003–005'te en sık düşüş türü RPP "önde çarpışma" (24 hedef).
- `develop` ile koşulan `mountain` renk oturumu (`~/ika_r18_runs/natcolor/mountain`, maliyet haritası kaydı, `collision_view.py`) mekanizmayı gösterdi:
  - Yerel maliyet haritasında aracın burnunda 2D taramadan gelen küçük bir ölümcül leke var. Lekenin 0,26–0,42 m yakınında 0,16 m ve 0,17 m'lik taşlar duruyor.
  - Tarama dilimi 0,15 m'nin üstünü engel sayıyor. 3D harita aynı taşları 0,1 m dilim yüzünden "pürüz" saydığı için planlayıcı yolu taşın üstünden çiziyor, RPP de duruyor.
  - 0,05 m dilimle iki algılayıcı aynı taşa aynı kararı vermeli.
- Bilgi (karar dışı): koşu başına "detected collision ahead" ve "Controller patience exceeded" sayısı; `classify.py` düşüş türleri. NAT_005 aşama A ile karşılaştırılacak.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo. NAT_005 bittikten sonra koşulur.

## Sonuç

**Karar: alınmadı** (2026-12-13 11:03). A1 ve A3 düştü. B aşaması kurala göre 11:03'te, ilk B testinin (`slopes`) başında durduruldu. Bu yüzden B verisi yok.

**Aşama A** (08:43–11:03; 10 koşu, `eval_a.sh nat006`):

| Ölçüt | Eşik | Sonuç | Durum |
|---|---|---|---|
| A1: 0,15–0,20 m taş yakalama | ≥ %45 | 64/218 = %29 | düştü |
| A1: 0,20–0,25 m taş yakalama | ≥ %70 | 36/83 = %43 | düştü |
| A2: zirve | ≥ 5/6 | 5/6 | geçti |
| A3: taş/ağaçtan uzak, sürülmüş hücrede engel | ≤ 126 | 164 | düştü |
| A3: 0,10–0,15 m taş yakalama | ≤ %25 | 22/245 = %9 | geçti |

- `hills` 2'deki zirve düşüşü bir takılma (stall) ve ardından GLIM sıçraması.
- Bilgi:
  - Doğal hedef başarısı 16/30.
  - Düşüş türleri: `collision` 11, `stall_timeout` 1, `glim_jump` 2. `gullies` iki koşuda da 3/3 çarpışma, yerel (4,3, 4,9) civarında.
  - Harita döngüsü değişmedi.

**Sonuç notu:**
- Yükseklik çözünürlüğü (0,05 m) taş yakalamayı çok az artırdı (taban %24 → %29).
- Darboğaz zemin modeli: eğim sınırlı zemin, hücre başına 0,168 m yükselebiliyor ve taşın kapladığı hücre kendi zemini oluyor.
- Bu bulgu NAT_008'e (sağlam yerel düzlem zemini) götürdü.

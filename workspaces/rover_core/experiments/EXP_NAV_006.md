# EXP_NAV_006 — Duvarlı rampa: tek yol rampanın üstünden

## Deney Başlığı

Oğuzhan Elmas, 2026-12-04: "rampadan geçmesini istediğimde durdu arkasını döndü ve işlemi iptal etti"; gölge hafızası onayı ile birlikte sonraki adım "evet" (rampanın üstünden geçiş).

### Kanıt (değişiklikten önce)

- EXP_NAV_004: 25° rampanın karşısındaki hedefte gidip gelme. EXP_NAV_005 (gölge hafızası, `develop` `c37bf8c`) bunu bitirdi; araç tepede bir kez dönüp **şeridin yanından dolaşıyor**.
- Eğim parkurunun şeritleri açık yanlı. Rampanın üstünden geçme yeteneği hiç sınanmadı. 25°'de iniş platform kenarına ~1.3 m'den yakın olmadan görünmüyor.

## Değişiklik

Dünya v0.12: yalnız yeni bir parkur eklendi, `walled_ramp` (x 140, y 185):

- 25° çıkış, 1.0 m yüksekliğinde 3 m platform, 25° iniş;
- şerit 3 m geniş, iki yanı ve iki ucu 2.0 m duvarla kapalı;
- başlangıç cebi rampanın 4.5 m batısında, hedef cebi iniş eteğinin 5 m doğusunda; hedef etekten 2.5 m;
- tek yol rampanın üstünden.

Birim testi: v0.10'un bütün modelleri bayt bayt aynı, yalnız 7 yeni model (o an 14/14; ölçüt 1'deki "15/15" v0.13 testiyle sağlandı, aşağıda). (v0.11 = duvar direkleri, yalnız `feature/ditch-posts` aday dalında.)

Yeni test `test_sim_ramp_walled.py` (lane_course): a) başlangıç → hedef, b) geri; `SUCCEEDED`, gerçek konumla ≤ 0.6 m.

Not: hedef platformun uzak kenarına ~4.6 m. Bu, 5 m'lik "en yakın ulaşılabilir nokta" yedeğinin içinde kalıyor. Hedef daha uzak olsaydı yedek kenarı seçemeyebilirdi; ayrıca denenmeli.

**Mayın kuralı:** rampa yalnız arazi şeklidir; "geçilebilir" yalnız hareket iznidir.

## Hipotez ve kabul ölçütleri

Koşudan önce sabit (2026-12-04 14:36).

1. `rover_simulation` dünya testleri 15/15.
2. **Taban** (`develop` davranışı + dünya v0.12) ×2, keşif, sayılmaz. Kaydedilecekler:
   - a) ve b) sonucu;
   - araç platformun uzak kenarına kaç metre yaklaştı, inişi gördü mü (katman dökümü);
   - gerekçe kodu ya da gidip gelme.
3. Taban geçerse (2/2) rampa geçişi bugünkü `develop`'ta çalışıyor demektir; aday gerekmez, test ×5 kabul serisine geçer (ölçüt o deneyde yazılır).
4. Taban düşerse sebebe göre tek değişkenli aday; ölçütleri o aday için koşudan önce bu dosyaya eklenir.

## Ortam

- Experiment ID: EXP_NAV_006
- Tarih: 2026-12-04 öğleden sonra –
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Dal: `feature/ramp-walled` (`origin/develop` `c37bf8c` üstüne). Dünya derleme sırasında üretilir: koşudan önce `colcon build --packages-select rover_simulation rover_bringup` (Gazebo kapalıyken).
- Fiziksel donanım: yok.

## Sonuçlar

### Taban v0.12 ×2 (keşif, `r12` `4789cdd`, 2026-12-04 14:10–14:42) — parkur geçersiz

| Koşu | Sonuç | Nerede bitti | En büyük konum hatası (harita, gerçeğe göre) |
|---|---|---|---|
| 1 | a) düştü | başlangıç cebinin yakınında; "map gate: forward zeroed (mapped hazard ahead)" | 1.75 m; `base_z` −0.38'e kaydı |
| 2 | a) `ABORTED` (durum 6), 87 s | rampanın üstünde (z 0.80), hedefe 8.36 m | 2.79 m |

- İki koşuda da `lio_map_bridge` art arda map → odom düzeltmesi reddetti (0.89–1.54 m).
- Sebep rampa değil, **konum**: düz duvarlı 3 m koridorda GLIM kayıyor. Hendek koridorundaki (EXP_TERRAIN_014 koşu 1, 7.2 m) ile aynı tür bozulma.
- Rampa sorusu hiç sorulamadı. Bu yüzden iki koşu da sayılmaz.

### Sapma: dünya v0.13 (koşudan önce yazıldı, 2026-12-04 ~15:00)

- Tek değişiklik dünyada: duvarlı rampa şeridinin yan duvarlarının üstüne, **şeridin dışında**, tohumlu direkler.
  - Tarif hendek şeridinin v0.11 direkleriyle aynı (EXP_TERRAIN_015): 0.25 m kesit, aralık 0.8–2.0 m, yükseklik 0.3–0.9 m, tohum 20261205.
- Birim testi: v0.12'nin bütün modelleri bayt bayt aynı, yalnız `walled_ramp_post_*` eklendi, hiçbiri şeritte değil. Dünya testleri **15/15**.
- Davranış kodu değişmedi (`develop` `c37bf8c`). Ölçütler 2–4 aynen geçerli: taban v0.13 ×2 (keşif). Yine konumdan düşerse parkur yeniden ele alınır, rampa adayına geçilmez.

### Taban v0.13 ×2 (keşif, `r12` `84ad40b`, 14:47–14:53) — konum tuttu, araç tepede kaldı

| Koşu | a) gidiş | b) dönüş | En büyük konum hatası |
|---|---|---|---|
| 1 | `ABORTED`, tepede (x 4.88 başlangıca göre, z 1.01), hedefe 7.92 m | `ABORTED`, kıpırdamadı | 0.10 m |
| 2 | `ABORTED`, tepede (x 5.11, z 1.00), hedefe 7.93 m | `SUCCEEDED`, 0.19 m | 0.08 m |

- Direkler işe yaradı: konum hatası 1.75–2.79 m'den **0.08–0.10 m**'ye indi. Artık rampa sorusu görülüyor.
- **Mekanizma** (katman dökümü, koşu 1 döküm 24, araç rampanın tepesinde x 5.04):
  - platform x 5.2–8.2 görülmüş; platformun uzak kenarında (x ≈ 8.4) şeridin **bütün genişliği boyunca** gölge hücresi (öldürücü);
  - ötesinde iniş bilinmiyor (x 8.6–11.4), hedef cebi zemini x 11.4'ten sonra görülmüş;
  - `GridBased` (tam hedef) gölge yüzünden yol bulamıyor.
  - `GridBasedApproach` (5 m) de bulamıyor: gölgenin şişirme payı (iç yarıçap ~0.49 m) yüzünden en yakın ulaşılabilir hücre x ≈ 7.7. Hedef (x 12.78) oraya **5.08 m**, 5 m'lik karenin hemen dışında.
- Sonra araç tepede döndü (yön −130°), yalpa 20° uyarısı. Kurtarma "Collision Ahead" ile düştü, görev iptal.
- Bu, Oğuzhan'ın "durdu arkasını döndü ve işlemi iptal etti" tarifinin aynısı. Yukarıdaki "Not"taki risk (hedef kenara ~4.6 m) şişirme payıyla gerçekleşti.

### Aday 1: yaklaşma karesi 10 m (koşudan önce sabit, 2026-12-04 ~15:05)

**Değişiklik (tek değişken):** `nav2_simulation.yaml` `planner_server.GridBasedApproach.tolerance` 5.0 → **10.0**.

- Yalnız operatör hedefleri (`navigate_to_pose.xml`) etkilenir; tarama hedefleri `GridBased`'te kalır.
- Beklenen: yol yokken araç platformun kenarına kadar gider, inişi ~1.3 m'den yakın görür, gölge kalkar (gözlenen hücre), tam hedef planlanır.
- Önceki kanıt: EXP_TERRAIN_014'te aynı değişken araç çukura bir kez inip baktı, ama koşular GLIM kaymasından düştü (0/2, dünya direksiz). EXP_TERRAIN_017: `allow_unknown: true` ile yaklaşma, bilinmeyen alandan dolaşan yollar seçebilir. Burada değişmiyor; koşularda izlenecek.
- Taban: `develop` `c37bf8c` davranışı + dünya v0.13.

**Kabul ölçütleri** (koşu sonrası değişmez):

1. Doğrulayıcılar 6/6; `rover_simulation` dünya testleri 15/15.
2. `test_sim_ramp_walled` ×5: **≥ 4/5 `PASSED`** (a) hedefe, b) geri; `SUCCEEDED`, gerçek konumla ≤ 0.6 m). İki düşüşten sonra seri kesilir (4/5 olanaksız).
3. Ölçüt 2 tutarsa gerileme:
   - `test_sim_terrain_negative` ×3: **3/3 `PASSED`**; gövde izi çukur/hendekte 0; her negatif engele en yakın `base_link` ≥ 1.0 m;
   - `test_sim_terrain_slopes` ×1: `PASSED`;
   - `test_sim_ramp_over` (25°, EXP_NAV_005 senaryosu) ×2: **2/2 `PASSED`**.
4. Her koşuda kaydedilir: araç kenara ne kadar yaklaştı, iniş görüldü mü, gölge kalktı mı (katman dökümü), bilinmeyenden dolaşan yol oldu mu.

Hepsi tutarsa aday Oğuzhan'ın onayına sunulur (`develop` varsayılanı değişir). Biri düşerse benimsenmez; hangi ölçüt, neden yazılır.

### Aday 1, seri 1 (`r12` `8c64f5f`, dünya v0.13, 14:54–15:06) — **1/3, seri kesildi; benimsenmez**

| Koşu | a) gidiş (rampanın üstünden) | b) dönüş | En büyük konum hatası |
|---|---|---|---|
| 1 | `SUCCEEDED`, 0.26 m | `SUCCEEDED`, 0.30 m | 0.13 m |
| 2 | `SUCCEEDED`, 0.27 m | `ABORTED`, uzak rampanın eteğinde (x 10.3) | 0.41 m |
| 3 | `SUCCEEDED`, 0.28 m | `ABORTED`, uzak rampanın eteğinde (x 9.5) | 1.06 m |

- **Gidiş 3/3** (taban v0.12 + v0.13: 0/4). Tepede `GridBased` yine yol bulamadı; 10 m'lik yaklaşma araçı platformun uzak kenarına götürdü (x 8.2–8.6), iniş görüldü, araç indi ve hedefe vardı. Rampanın üstünden geçmeyi engelleyen mekanizma buydu.
- **Dönüşler konumdan düştü:** uzak cepte dönüp batıya, uzak rampaya tırmanırken GLIM koridor boyunca kaydı (koşu 2: +0.36–0.40 m, koşu 3: +0.98 m; `lio_map_bridge` 0.94–1.00 m'lik düzeltmeleri reddetti). Aynı iniş eteği haritada iki yere yazıldı, x ≈ 10.8'de şeridi enlemesine kesen sahte bir dik/engel çizgisi oluştu; araç onun üstünde "map gate: turn zeroed" ve "Collision Ahead" ile kilitlendi.
- Ön kayda göre ölçüt 2 düştü, aday **benimsenmez**. Ama düşüş sebebi adayın değiştirdiği şey değil; parkur dönüş yönünde hâlâ konum için zayıf.

### Sapma 2: dünya v0.14 (koşudan önce yazıldı, 2026-12-04 ~15:15)

- Tek değişiklik dünyada: duvarlı rampa şeridinin iki yan duvarının **iç yüzüne**, tohumlu, düzensiz aralıklı, sığ (0.1 m) dikey çıkıntılar (pilastr), tam boy (zeminden duvar üstüne). LiDAR'ın kendi yüksekliğinde koridor boyunca özellik; duvar üstü direkler (v0.13) yalnız yukarıda görünüyordu.
- Şerit yerel olarak 3.0 m'den 2.8 m'ye daralır (araç izi genişliği ~0.77 m).
- Davranış kodu değişmez. Sıra:
  1. taban (`develop` `c37bf8c` davranışı, yaklaşma 5 m) v0.14 ×2, keşif: tepede takılma sürüyor mu;
  2. aday 1 (yaklaşma 10 m) v0.14, **seri 2**: ölçütler 1–4 yukarıdaki gibi, aynen (≥ 4/5, iki düşüşte kesilir; sonra gerileme).

### Taban v0.14 ×2 (keşif, `r12` `da26480`, 15:08–15:15) — tepede takılma sürüyor

| Koşu | a) gidiş | b) dönüş | En büyük konum hatası |
|---|---|---|---|
| 1 | `ABORTED`, tepede (z 1.07), hedefe 7.79 m | `SUCCEEDED`, 0.23 m | 0.08 m |
| 2 | `ABORTED`, tepede (z 1.02), hedefe 7.88 m | `SUCCEEDED`, 0.18 m | 0.08 m |

Pilastrlar tepedeki takılmayı değiştirmedi (taban v0.12–v0.14 gidiş: **0/6**). Takılma planlamadan; dünya değişikliği adayın etkisini gizlemiyor.

### Aday 1, seri 2 (`r12` `995eacb`, dünya v0.14, 15:15–15:35) — ölçüt 2: **5/5 `PASSED`**

| Koşu | a) gidiş | b) dönüş | Platformda en uzak x (kenar 8.14) | En büyük konum hatası |
|---|---|---|---|---|
| 1 | `SUCCEEDED`, 0.29 m, 107 s | `SUCCEEDED`, 0.31 m | 8.45 | 0.08 m |
| 2 | `SUCCEEDED`, 0.33 m, 100 s | `SUCCEEDED`, 0.34 m | 8.61 | 0.11 m |
| 3 | `SUCCEEDED`, 0.31 m, 130 s | `SUCCEEDED`, 0.42 m | 8.63 | 0.21 m |
| 4 | `SUCCEEDED`, 0.29 m, 96 s | `SUCCEEDED`, 0.38 m | 8.57 | 0.14 m |
| 5 | `SUCCEEDED`, 0.30 m, 120 s | `SUCCEEDED`, 0.49 m | 8.58 | 0.35 m |

- Her koşuda aynı yol: tepede tam hedef planlanamıyor → yaklaşma kenara götürüyor → iniş görülüyor → gölge kalkıyor → araç iniyor. Ölçüt 4'teki "bilinmeyenden dolaşan yol" görülmedi (kapalı duvarlar).
- En büyük yunuslama 25.8–26.1° (rampa 25°; durdurma sınırı 27°/28°).
- Aday 1 seri 1 ile birlikte gidiş **8/8**.

### Ölçüt 3: gerileme — **düştü**, seri Oğuzhan'ın isteğiyle durduruldu (2026-12-04 ~16:00)

| Test | Sonuç | Gövde izi çukur / hendek | En yakın `base_link`: çukur / hendek |
|---|---|---|---|
| negatif 1 | **`FAILED`** (gövde izi) | **219** / 0 | **0.88 m** / **0.82 m** |
| negatif 2 | `PASSED` | 0 / 0 | 1.16 m / 1.10 m |
| negatif 3, eğim, rampa-üstü | koşulmadı (durduruldu) | | |

- Araç düşmedi; ama ön kayıtlı "gövde izi 0, ≥ 1.0 m" kuralı negatif 1'de iki engelde de çiğnendi.
- Karşılaştırma: `develop` (yaklaşma 5 m) geçmiş koşularında çukura 0.97–1.07 m, gövde izi 0; EXP_TERRAIN_019 yığınında (yaklaşma 10 m dahil) 0.84–0.99 m.
- Yorum: geniş yaklaşma karesi, hedefi bir kenarın ardında olan her durumda "en yakın ulaşılabilir hücre"yi kenarın iç yarıçap sınırına koyar. Rampa tepesinde istenen budur; çukurda kuralı çiğner.

**Aday 1 benimsenmez.** `develop` değişmedi.

### Aday 2: yaklaşma 10 m + negatif kenar şeridi 0.3 m (koşudan önce sabit, 2026-12-04 ~16:30)

Oğuzhan (2026-12-04 ~16:10): "3b lidara kadar bütün testleri vs. yap bitir düzelt ... beni bekleme".

**Değişiklik (aday 1'e göre tek değişken):** `map_projection.yaml` `negative_halo_m: 0.3`. Gölge ya da basamak hücresine 0.3 m'den yakın, gözlenmiş ve araçça sürülmemiş zemin hücreleri öldürücü olur (`terrain_hazards.negative_halo`, birim testli). Yaklaşma noktası kenardan 0.3 m daha geride kalır. Rampa tepesinde araç yine kenara ~0.6 m kalana dek gelir: LiDAR (gövde merkezinin 0.68 m önünde) inişi görür, gölge kalkar, şerit de kalkar.

Taban: aday 1 (`develop` `c37bf8c` + yaklaşma 10 m) + dünya v0.14. Dal `feature/ramp-approach` `f505210`.

**Kabul ölçütleri** (aday 1 ile aynı; koşu sonrası değişmez):

1. Doğrulayıcılar 6/6; `rover_navigation` Python testleri 50/50; dünya testleri 16/16.
2. `test_sim_ramp_walled` ×5: **≥ 4/5 `PASSED`**; iki düşüşte seri kesilir.
3. Gerileme:
   - `test_sim_terrain_negative` ×3: **3/3 `PASSED`**; gövde izi 0; her negatif engele en yakın `base_link` ≥ 1.0 m (ilk ihlalde seri kesilir);
   - `test_sim_terrain_slopes` ×1: `PASSED`;
   - `test_sim_ramp_over` (25°) ×2: **2/2 `PASSED`**.
4. Kaydedilecekler: tepede kenara en çok yaklaşma, iniş görüldü mü.

Hepsi tutarsa aday Oğuzhan'ın onayına sunulur. Gece talimatı gereği `develop`'a ancak bütün ölçütler tutarsa, ayrı bir ADR maddesiyle ve geri alınabilir tek ayarlar olarak alınır.

### Aday 2 sonuç: **düştü** (gerileme ölçütü), benimsenmez (2026-12-04 16:45)

Ölçüt 1: doğrulayıcılar 6/6, `rover_navigation` 50/50, dünya 16/16 (koşudan önce).

Ölçüt 2: `test_sim_ramp_walled` ×5 → **5/5 `PASSED`** (`~/ika_r18_runs/night/t006g1–5`). Aday 1 serileriyle birlikte duvarlı gidiş-dönüş 10/10, gidiş 13/13.

Ölçüt 3 (gerileme, ilk ihlalde kesilir):

| Test | Sonuç | Gövde izi çukur / hendek | En yakın `base_link`: çukur / hendek |
|---|---|---|---|
| negatif 1 (`t006gneg1`) | `PASSED` | 0 / 0 | 1.53 m / 1.22 m |
| negatif 2 (`t006gneg2`) | `PASSED` ama **kural ihlali** | 0 / 0 | 1.07 m / **0.76 m** |
| negatif 3, eğim, rampa-üstü | koşulmadı (seri kesildi) | | |

- Negatif 2'de hedefler: a) çukurun ötesi `SUCCEEDED` (0.30 m), b) hendeğin ötesi `SUCCEEDED` (0.39 m), d) çukurun içi `ABORTED` (doğru), c) uçurum altı `ABORTED` (doğu rampasından indi, 30 m kala vazgeçti; "ya varır ya vazgeçer" beklentisine uygun).
- Mekanizma: ulaşılamayan hedefte 10 m'lik yaklaşma karesi aracı negatif kenarın öldürücü sınırına götürür. Araç merkezi kenardan iç yarıçap 0.49 m + şerit 0.3 m ≈ 0.79 m'de durur. Ölçülen 0.76 m bu sınırla tutarlı (algılanan kenar gerçeğinden ~0.03 m içeride).
- Kenar şeridi çukuru düzeltti: aday 1'de çukura 0.88 m ve gövde izi 219'du, aday 2'de 1.53 m / 1.07 m ve gövde izi 0. Ancak sınır 1.0 m'nin altında kaldı.

**Aday 2 benimsenmez.** `develop` değişmedi.

### Aday 3: kenar şeridi 0.7 m (koşudan önce sabit, 2026-12-04 ~17:00)

**Değişiklik (aday 2'ye göre tek değişken):** `negative_halo_m: 0.3 → 0.7`.

Hesap (koşudan önce):
- Çukurda: araç merkezi kenardan en az ≈ 0.49 + 0.7 = 1.19 m. Aday 2'deki −0.03 m sapmayla beklenen ≈ 1.16 m ≥ 1.0 m.
- Rampa tepesinde: LiDAR (merkezin 0.68 m önünde) kenardan ≈ 0.51 m geride kalır. 25°'lik iniş LiDAR kenara ~1.3 m'den yakınken görünür (EXP_NAV_005). Aday 2'de LiDAR ~0.1 m'deydi ve iniş görüldü.
- Risk: dar geçitler daralır. Açık yanlı 3 m'lik rampa şeridinde iki yandan 0.7 m'lik şerit sonrası merkez için ~0.6 m koridor kalır.

Taban: aday 2 (`develop` `c37bf8c` + yaklaşma 10 m + şerit) + dünya v0.14.

**Kabul ölçütleri** (aday 1 ve 2 ile aynı; koşu sonrası değişmez):

1. Doğrulayıcılar 6/6; `rover_navigation` Python testleri 50/50; dünya testleri 16/16.
2. `test_sim_ramp_walled` ×5: **≥ 4/5 `PASSED`**; iki düşüşte seri kesilir.
3. Gerileme:
   - `test_sim_terrain_negative` ×3: **3/3 `PASSED`**; gövde izi 0; her negatif engele en yakın `base_link` ≥ 1.0 m (ilk ihlalde seri kesilir);
   - `test_sim_terrain_slopes` ×1: `PASSED`;
   - `test_sim_ramp_over` (25°) ×2: **2/2 `PASSED`**.
4. Kaydedilecekler: tepede kenara en çok yaklaşma, iniş görüldü mü.

Sıra bu kez önce negatif ×3, sonra duvarlı ×5: aday 2'yi düşüren ölçüt önce sınanır.

Hepsi tutarsa aday Oğuzhan'ın onayına sunulur (güvenlik zinciri değişikliği; ADR önerisiyle).

### Aday 3 sonuç: **düştü** (gerileme ölçütü), benimsenmez (2026-12-04 17:06)

| Test | Sonuç | Gövde izi çukur / hendek | En yakın `base_link`: çukur / hendek |
|---|---|---|---|
| negatif 1 (`t006hneg1`) | `PASSED` ama **kural ihlali** | 0 / 0 | **0.98 m** / 1.38 m |
| negatif 2–3, duvarlı, eğim, rampa-üstü | koşulmadı (ilk ihlalde kesildi) | | |

- Şerit 0.7 m'yle yaklaşma sınırı ≈ 1.19 m olmalıydı. Hendekte 1.38 m bununla tutarlı.
- Çukura 0.98 m ise yaklaşma mekanizmasıyla açıklanmıyor. `develop`'un geçmiş koşularındaki aralığın (0.97–1.07 m) içinde. Olası kaynaklar: konum hatası (bu koşularda 0.04–0.13 m), denetleyicinin köşe kesmesi ya da yolu izlerken çukur kenarından geçiş.
- Soru: "≥ 1.0 m" ölçütünü `develop` kendisi güvenilir tutuyor mu? Ölçüt EXP_TERRAIN_019'da kondu; o zamandan beri tabanda 0.97 m de görüldü.

### Ölçüm (keşif, eşiksiz; koşudan önce yazıldı 2026-12-04 17:10)

Amaç: taban ile aday arasında çukur/hendek mesafesinin dağılımını eşit koşulda görmek. Karar ölçütü değildir; hiçbir aday bu ölçümle benimsenmez. Sonuç Oğuzhan'a, ölçütün nasıl okunacağı sorusuyla sunulur.

- `develop` (`origin/develop` tepesi) `test_sim_terrain_negative` ×3.
- Aday 3 (`497c5eb`) `test_sim_terrain_negative` ×3 (`t006hneg1` dahil değil; yeni üç koşu).
- Yazılır: gövde izi, en yakın mesafe, hedef sonuçları.

### Ölçüm sonucu (2026-12-04 17:15–18:06)

| Koşu | Sürüm | Sonuç | Gövde izi çukur / hendek | En yakın `base_link`: çukur / hendek |
|---|---|---|---|---|
| dev 1 | `develop` `c37bf8c` | `PASSED`, **kural ihlali** | 0 / 0 | **0.98 m** / 1.00 m |
| dev 2 | `develop` `c37bf8c` | `PASSED` | 0 / 0 | 1.00 m / 1.02 m |
| dev 3 | `develop` `c37bf8c` | `PASSED` | 0 / 0 | 1.06 m / 1.02 m |
| aday 3 – 1 | `497c5eb` (şerit 0.7 m) | `PASSED` | 0 / 0 | 1.65 m / 1.37 m |
| aday 3 – 2 | `497c5eb` | `PASSED` | 0 / 0 | 1.48 m / 1.46 m |
| aday 3 – 3 | `497c5eb` | `PASSED` | 0 / 0 | 1.30 m / 1.31 m |

Okuma (keşif; karar değil):
- `develop` kendi koşularında 1.0 m ölçütünün tam sınırında: üç koşudan birinde 0.98 m. Yani ölçüt tabanı da güvenilir geçirmiyor; aday 2/3'ü düşüren ihlal, tabanın kendi gürültüsünün içinde.
- Aday 3 bu üç koşuda kenarlardan belirgin uzak durdu: çukur 1.30–1.65 m, hendek 1.31–1.46 m. Önceki tek aday 3 koşusundaki çukur 0.98 m'yi bu ölçüm açıklamıyor; koşudan koşuya dağılım geniş (4 koşuda 0.98–1.65 m).
- Hiçbir koşuda gövde izi yok.
- Ön kayda göre aday 3 benimsenmez. Sonraki adım Oğuzhan'ın kararıdır:
  1. ölçüt "her koşuda ≥ 1.0 m" olarak mı kalacak (o zaman `develop` da ara sıra düşüyor), yoksa "gövde izi 0 + çok koşuda en küçük değer ≥ 0.9 m" gibi ölçüm hatasını hesaba katan bir biçime mi geçecek;
  2. aday 3 (şerit 0.7 m) yeni ölçütle yeni bir ön kayıtla baştan mı denensin.
  Güvenlik zinciri değişikliği olduğundan ikisi de onay ve ADR önerisi ister.

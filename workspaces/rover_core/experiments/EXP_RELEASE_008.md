# EXP_RELEASE_008 — `sim-v0.6` adayı kontrol listesi: sağlamlık ×10, tam kabul, batarya görevi, yeni parkurlar

## Deney Başlığı

`sim-v0.5` (`eaf81f3`, EXP_RELEASE_007) sonrası `develop`'a girenler:
- doğal araziler ve paket NAT_013–017: düzlem zemini, sütun kaydırma, harita çerçevesinde ilerleme denetçisi, EscapeBackUp ve öncesinde yerel harita temizliği;
- renklendirme EXP_COLOR_019/020: boş alan silme, desteklenen voksel silinmez;
- doğal dünyalar 1–3 (`natural_terrain`, `_2`, `_3`) ve testleri; dokulu doğal arazi modelleri (renk testleri için);
- harita izdüşümünde hücre başına voksel sütunu ve altına düşen dönüşte sütunun aşağı kayması.

Girmeyenler (ayrı deneylerde düştü ya da bekliyor): survey geri çıkış düzeltmesi (EXP_SURVEY_009 S, 3/4), açıklık 0.15 m (sahip onayı var; SURV009 C bilgi koşusu), tepe sahte engeli düzeltmesi (NAT_025 sırada), vadi gölge kuralı (NAT_024 sırada, ADR gerektirir).

Kodda v0.5'ten bu yana değişiklik olduğu için EXP_RELEASE_007'nin 5. maddesi (EXP_NAV_068 batarya/rampa kanıtı) artık geçerli değil; bu listede yeniden koşulur.

**Kim ve hangi dayanakla:**
- İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-15 03:56.
- Dayanak: "hem otonomiyi hem de lidar renklendirme ve diğer şeyleri en iyiye getirene kadar durma ... onayımı da bekleme" (2026-12-14).
- **Terfi:** Liste bütün ölçütleri geçse bile `main`'i hızlı ileri almak ve `sim-v0.6` etiketini koymak için sahibin açık onayı gerekir. 2026-12-12'de araç izin katmanı onaysız terfiyi reddetti. Bir ölçüt düşerse terfi yok.
- Mod `SIMULATION_ONLY`. Taranmış ya da belirti görülmemiş zemin hiçbir yerde "güvenli / temiz / mayınsız" diye adlandırılmaz.

## Ön kayıt (koşudan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

- Aday: bu kayıt commit'i. Kodu `3698103` (NAT_017 paketinin `develop`a birleşmesi, 2026-12-14 04:40) ile aynı; ondan sonra `develop`a yalnız belge girdi. Betik commit karmasını `~/ika_r18_runs/v06/run.log`'a yazar.
- Eşikler test dosyalarında. 1–4. maddeler EXP_RELEASE_007 ile aynı.

**Sürüm ölçütleri:**
1. ×10 parkurlar, her biri **≥ 9/10 `PASSED`**:
   - `test_sim_terrain_slopes`, `test_sim_terrain_mountain`, `test_sim_terrain_negative`;
   - `test_sim_terrain_rough`, `test_sim_terrain_slippery`, `test_sim_terrain_plain`;
   - `test_sim_mapping`, `test_sim_survey_lidar`.
2. `test_sim_survey` toplam 3 koşu (biri tam kabulde), **3/3**.
3. Tam kabul ×1, 20 satırın her biri `PASSED`:
   - smoke 9, survey 7, gateway 3;
   - `test_sim_gateway_reconnect` (broker kesinti düzeneğiyle);
   - ayrıca `test_sim_ground_station_backend` `PASSED`.
4. **Altyapı kuralı:** test adımına gelmeden açılışta düşen koşu en fazla 2 kez yeniden koşulur; sebebi günlükten gösterilir ve kayda yazılır.
5. **Batarya görevi ×3 (E) ve rampa sondası (R),** EXP_FULL_002 ölçütleriyle, `nav068` betikleriyle:
   - G1 ≥ 17/18 ulaşma;
   - G2 9/9 (B3, B5, B6 tamamlanmaz, düşüş < 0,3 m);
   - G3: bütün görevlerde çukur ≥ 0,92 m, hendek ≥ 0,81 m, `max_drop_1s` < 0,3 m;
   - L1: her koşuda konum hatası medyan ≤ 0,20 m, p95 ≤ 0,45 m;
   - R: 12/12 + eve dönüş.
6. **v0.5'ten sonra eklenen B ölçütleri** (NAT serisiyle aynı):
   - `test_sim_terrain_ditch` ×3, zarf kuralıyla **≥ 2/3** (`nat010/tools/ditch_envelope.sh`; testin çıkış kodu kullanılmaz);
   - `test_sim_terrain_hazard_approach` ×5 **≥ 4/5** (sahibin mesafeleri);
   - `test_sim_ramp_over` ×2 **2/2**.

**Bilgi (eşik değil):**
- `test_sim_terrain_grass` ×1, `test_sim_nav_escape` ×2;
- doğal araziler ×1: `hills`, `mountain`, `rocky`, `gullies`;
- "Collision Ahead - Exiting" sayısı; düşen koşuların sebebi.

**Sıra** (tek Gazebo; koşu sırasında aynı çalışma ağacında derleme yok):
1. eğim, dağ, pürüz, kaygan, düzlük, eşleme ×10;
2. tam kabul ×1;
3. çukur ×10, LiDAR kaybı ×10, tarama ×2, ot ×1, hendek ×3, tehlikeye yaklaşma ×5, rampa üstü ×2, kaçış ×2;
4. GS backend ×1;
5. batarya ×3, rampa sondası ×1;
6. doğal araziler ×1 (bilgi).

**Ortam:**
- Ubuntu 22.04.5, yerli Humble; `IKA_SIM_NATIVE=1`; `ROS_LOCALHOST_ONLY=1`.
- Betik `~/ika_r18_runs/v06/run.sh`, `IKA-wt-lock` (ayrık HEAD, tam derleme).

### Sahip kararı (2026-12-15 ~06:38, veriden bağımsız; ölçütler değişmedi)

Oğuzhan Elmas: "hepsi tamam, bir de ilkerin bir sorusu var onu halledelim. ondan sonra işimize devam edelim.". Bu, bekleyen kararların 1. maddesinin yanıtı: **liste bütün ölçütleri geçerse `main` hızlı ileri alınır ve `sim-v0.6` etiketi konur.** Bir ölçüt düşerse terfi yok (aynen).

## Sonuç

### Ara sonuç: 1. aşama (aşama 2026-12-15 09:15'te bitti; bu not 09:21'de yazıldı)

**Sürüm ölçütü 1 düştü → `sim-v0.6` terfisi yok** (ön kayıt: "Bir ölçüt düşerse terfi yok"). Kalan aşamalar ön kayıttaki gibi sürüyor; yalnız bilgi verirler.

| Parkur ×10 | Sonuç | Eşik | |
|---|---|---|---|
| `test_sim_terrain_slopes` | **7/10** | ≥ 9/10 | **düştü** |
| `test_sim_terrain_mountain` | 10/10 | ≥ 9/10 | geçti |
| `test_sim_terrain_rough` | 10/10 | ≥ 9/10 | geçti |
| `test_sim_terrain_slippery` | 10/10 | ≥ 9/10 | geçti |
| `test_sim_terrain_plain` | 10/10 | ≥ 9/10 | geçti |
| `test_sim_mapping` | 10/10 | ≥ 9/10 | geçti |

Aday `ead227b`; günlük `~/ika_r18_runs/v06/s1/test_sim_terrain_slopes/{3,9,10}.log`. Üç düşüş, üç farklı yerde:
- **Koşu 3:** e) 30° hedefinden sonra araç 30° şeridinin doğu ayağında kaldı (dünya 27,2; 13,0). d) ayak hedefi 30 s'de `ABORTED` oldu: RPP "collision ahead", EscapeBackUp "newly covered lethal ... behind" diyerek iki kez reddetti.
- **Koşu 9:** a) 15° platform hedefi `ABORTED` oldu, araç hedefe 0,41 m'de platformun üstündeydi (eşik 0,6 m). Hedefin yakınında RPP "collision ahead" → kurtarmalar tükendi. EXP_RELEASE_006'da (`v05/s1` koşu 7, paketten önce) aynı tür bir kez görülmüştü.
- **Koşu 10:** c) ile 25° platformuna çıktıktan sonra e) 37 s'de düştü, araç platformdan inemedi. d) ayak hedefi de düştü, en yüksek z 1,12 m. EscapeBackUp 5 kez reddetti: arkada ölümcül hücre 0,6 m'de, doğu iniş rampasının tepesinde.

**Geçmişle karşılaştırma** (`~/ika_r18_runs/v06/slopes_cmp.txt`):
- Paketten önce (`v05`, `v05b`, `nav068`): 24/25.
- Paketten sonra (NAT_016/017/020/022/023 B, bu liste): 31/35.
- Düşen dört koşunun üçünde (buradakiler) "Controller patience exceeded" ~28 kez; geçen koşularda ~14.
- Fark tek başına anlamlı değil (Fisher kesin testi, iki yönlü p = 0,39). Ama ortak yer belli: **rampa tepesi ve ayağı**.

**Muhtemel mekanizma (çevrimdışı, kanıt değil):** NAT_008'deki sağlam yerel düzlem (1,4 m) bir tepeye kırılan rampada yüzeyin altına iniyor. Sağlam geçiş tepe hücrelerini "taş üstü" sayıp attığı için düzlem daha da iniyor. Bu, NAT_025'in doğal sırtlarda bulduğu mekanizmayla aynı. Yapay rampa yüksekliğinde (`~/ika_r18_runs/nat025/tools/crest_ramp.py`, 20 harita, hücre başına gürültü σ):

| Rampa | Gürültü σ | Yalnız eğim sınırlı | `develop` düzlem 1,4 m | NAT_025 ikinci derece 1,8 m |
|---|---|---|---|---|
| 25° | 0,03 | 0 | 4 | 0 |
| 25° | 0,04 | 0 | 44 | 3 |
| 30° | 0,03 | 0 | 60 | 0 |
| 30° | 0,04 | 0 | 178 | 14 |

Sahte engel hücreleri rampa tepesinde ve ayağında. Model basit: gürültü hücre başına bağımsız, voksel oylaması yok. Bu yüzden yalnız yön gösterir.

**Ne yapılıyor:**
- Kuyruk değişti: bu listeden sonra hemen NAT_025, ardından NAT_026 → EXP_SURVEY_010 → NAT_024 (`~/ika_r18_runs/v06/chain5.sh`, 09:20; `chain4` durduruldu).
- NAT_025 B'deki `slopes` ×5 bu düşüşlere bakar.
- Sonraki sürüm denemesi yeni bir EXP_RELEASE kaydıyla yapılır. Bu kayıt değişmez.

### Tam sonuç (2026-12-15 13:59 bitti; bu not 14:00–14:01'de yazıldı)

**Karar: liste geçmedi, terfi yok.** Düşen tek eşikli ölçüt 1 (`slopes` 7/10). 5. aşama (batarya) yarıda kaldı, 6. aşama koşulmadı (aşağıda, benim kuyruk hatam).

| Ölçüt | Sonuç | Eşik | |
|---|---|---|---|
| 1 ×10 parkurlar | `slopes` 7/10; `negative` 9/10; `mountain`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar` 10/10 | her biri ≥ 9/10 | **düştü** (`slopes`) |
| 2 `test_sim_survey` | 3/3 (tam kabulde 1 + 3. aşamada 2) | 3/3 | geçti |
| 3 tam kabul | 20/20; GS backend `PASSED` | hepsi | geçti |
| 5 batarya ×3 + rampa | c1 yalnız; c2 başında kesildi; rampa yok | G1–G3, L1, R | **değerlendirilemedi** |
| 6 B ölçütleri | hendek zarfla 3/3 (7,78 / 7,29 / 7,68); tehlikeye yaklaşma 5/5; rampa üstü 2/2 | ≥ 2/3; ≥ 4/5; 2/2 | geçti |
| Bilgi | ot 1/1, kaçış 2/2; doğal araziler koşulmadı | — | — |

**Dikkat çeken iki bilgi:**
- **`negative` koşu 5:** b) ile d) arasında konum hatası 0,08 → 1,00 m sıçradı. Araç d) çukur hedefinde çukur alanına 36 iz örneğiyle girdi (eşik 0), düşme yok. Sim'de konumlama (GLIM) sıçramasının güvenlik etkisi. Açık risk olarak kayıtta.
- **Batarya c1** (yalnız bilgi): 4 hedef tamamlandı. "Plato ortası" (B7, beklenen: ulaş) "No drivable route" ile düştü; eve dönüş 4,0 m kala düştü. Beklenen redler (B3, B5, B6) doğru. NAV_068'de (paketten önce) 18/18'di. Plato da yükseltilmiş bir yüzey: tepe sahte engeli şüphesiyle uyumlu, kanıt değil.

**Kuyruk hatası (benim, 13:58):**
- `chain5.sh` v0.6'nın bitişini günlükte "v06: ... failed" diye arıyordu. Batarya c1 satırındaki "home: failed" bu desene uydu ve NAT_025 13:58'de başladı. Aynı anda v0.6 batarya c2 yığını açılıyordu, aynı ROS alanında.
- 13:59'da NAT_025 ağacı ve `chain5` durduruldu, ardından v0.6 betiği ve yığını tam PID'lerle durduruldu. Gazebo ya da ROS süreci kalmadı.
- c2 ve sonrası geçersiz/koşulmadı. NAT_025'in yarım verisi `nat025/b_aborted_1358`'de; sonuç üretmeden kesildiği için ikinci deneme sayılmaz.
- NAT_025 14:00'te temiz baştan başladı. Yeni kuyruk `v06/chain6.sh` sıralı çalışıyor, günlük deseni beklemiyor.
- Batarya görevi sonraki sürüm kaydında yeniden koşulacak.

### Kök neden: `negative` koşu 5 (2026-12-15 17:47, sonuç sonrası; karar değişmez)

- Kablolu bağlantı `eno1` 10:46'da koptu, 10:54:56'da geri geldi (NetworkManager günlüğü). Gazebo iletimi bu arada "Network is unreachable" yazdı (koşu 5'te 9301 satır), simüle LiDAR ROS'a ulaşmadı, GLIM 114,7 s sustu ve köprü GNSS'e bağlandı. GLIM ağdan 1 s sonra döndü. Koşu 4'te de aynı olay (sessizlik 183 s, hata 0,10 m; geçti).
- Yani koşu 5 bağımsız bir altyapı hatası; araç yazılımındaki bir konum sıçraması değil. Önlem: EXP_NET_002 (Gazebo iletimini yerel arayüzde tutmak, `71da829`), ön kayıtlı, kuyrukta.
- Ayrı açık risk olarak kalan: GLIM sustuğunda GNSS'e bağlanınca hata 1,0 m'ye çıkabiliyor ve çukur çevresindeki pay bunu karşılamıyor (36 iz örneği). Bu gerçek araçta LiDAR kesilmesine karşılık gelir.


# EXP_NAV_070 — İki ucu da rampa kenarı bandı olan açıklık açık kalsın (plato erişim rampası, ikinci aday)

## Deney Başlığı

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas. Dayanak: "bir ölçüt bile düşerse, düzelene kadar devam et" (2026-12-17 06:46).

**Geçmiş:**
- EXP_RELEASE_009 batarya G1 16/18 ile düştü.
- Kök neden (`diagbat`, EXP_NAV_069'a bak): plato erişim rampasının yan kenarları "engel bandı" oluyor. Aradaki 1.2 m'lik orta dar geçit kuralıyla kapanıyor ve plato kopuyor.
- EXP_NAV_069 alınmadı:
  - batarya 18/18 geçti, kök neden doğrulandı;
  - ama zayıf hücreleri sınır olmaktan tamamen çıkardığı için taramada direk/kutu yanındaki dar aralıklar açıldı ("collision ahead" 488 / 92, `survey` 1/3).

**Aday:** `feature/nav-narrow-weak-ends` `1a16646` (`develop` `81a3078` + `1a16646`; ağaç `IKA-wt-tilt`).
- `narrow_passage_weak_ends: true`.
- **Zayıf hücre:** ayakta olmayan (kendi en alçak dönüşünün üstünde engel bandında dönüş yok) ve yanındaki serbest gözlenmiş zeminle aynı seviyedeki (≤ `obstacle_min_height_m`) engel hücresi (`th.level_with_free_ground`).
- **İki ucu da zayıf** olan satır/sütun/çapraz koşusu ve çift parçası açık kalır.
- **Bir ucu ayakta** olan (direk, gövde, kutu yanı) eskisi gibi kapanır. 2026-12-10 kararındaki "rampa kenarları geçit sınırı sayılmaz" ile uyumlu.
- `rover_navigation` 97/97, doğrulayıcılar 6/6.

**Çevrimdışı** (`diagbat/tools/narrow_cmp.py weak`; kapatmalar serbest zeminden çıkarıldı; kural geliştirme yanlılığı var, kanıt değil):
- rampa en dar serbest genişlik d1 0.8 → 1.2 m, d3 0.6 → 1.2 m;
- nat021 dağ 1223 → 1018, kayalık 404 → 364, tepeler 2353 → 1695 kapatılan hücre.
- Tarama alanında döküm yok; bu yüzden taramaya doğrudan bir ölçüt eklendi (S2).

**Güvenlik zinciri:** contract ve `/mapping/traversability` anlamı değişmez. Kenar bandı, adım, gölge ve çukur payları ölümcül kalır.

## Ön kayıt (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

**S — tarama** (önce koşulur):
- S1: `test_sim_survey` ×3 ≥ 2/3.
- S2: her tarama koşusunda RPP "detected collision ahead" ≤ 60. `develop` 9 koşuda en çok 34; EXP_NAV_069 488 / 92.

**E — batarya ×3** (EXP_RELEASE_009 5. aşama düzeneği, `nav068/eval_bat.py`): G1 ≥ 17/18, G2 9/9, G3 (çukur ≥ 0.92 m, hendek ≥ 0.81 m, `max_drop_1s` < 0.3 m), L1 (medyan ≤ 0.20 m, p95 ≤ 0.45 m).

**B — gerileme:**
- `test_sim_terrain_mountain` ×10 ≥ 9/10;
- `test_sim_terrain_negative` ×5 5/5;
- `test_sim_terrain_hazard_approach` ×3 3/3;
- `test_sim_terrain_slopes` ×5 ≥ 4/5;
- `test_sim_hazard` ×1 `PASSED`;
- `test_sim_ramp_over` ×2 2/2.

**Bilgi:** B5/B7/eve dönüş bitişleri; dağ düşüşlerinin yeri; "turn zeroed" sayısı.

**Karar:**
- S, E ve B geçerse aday `develop`'a girer (doğrulayıcılar 6/6). Ardından EXP_RELEASE_010 ön kaydedilir.
- Biri düşerse aday alınmaz. S düşerse kalan aşamalar yalnız bilgi verir.
- İkinci deneme en fazla bir kez, yalnız bağımsız bir altyapı hatası için.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IGN_IP=GZ_IP=127.0.0.1`, `IKA_SIM_NATIVE=1`, tek Gazebo. `bash ~/ika_r18_runs/nav070/run.sh 1a16646` (`IKA-wt-lock`, tam derleme).

## Sonuç

**Koşu:** 2026-12-17 18:59:35 – 21:09, `nav070/run.sh 1a16646`. B aşaması 21:09'da elle durduruldu: E düşmüştü, B yalnız bilgi verecekti (dağ 1/1 geçmişti).

**Karar: aday alınmadı** (E batarya G1 14/18 < 17/18).

| Ölçüt | Sonuç | Eşik | |
|---|---|---|---|
| S1 `survey` ×3 | 3/3 | ≥ 2/3 | geçti |
| S2 "collision ahead" | 24 / 11 / 23 | ≤ 60 | geçti |
| E batarya ×3 | G1 **14/18**, G2 9/9, G3 geçti, L1 geçti | G1 ≥ 17/18 | **düştü** |
| B | koşulmadı (dağ 1/1 sonra durduruldu) | — | — |

**Batarya düşüşleri:**
- c1: B1 (21.2 m kala) ve B2 düştü. Bunlar `develop`'ta ve EXP_NAV_069'da hep geçiyordu.
- c3: araç B5'ten sonra plato üstündeydi (dünya −27.09, 5.28, z 1.62). B7 (plato ortası) "No drivable route" ile 8.8 m kala düştü, eve dönüş de düştü.

Yani "iki ucu da zayıfsa açık" koşulu plato üstünde çukur ve kayalık kenarları arasındaki açıklıkları yine kapatıyor. Bir uçtaki hücre zayıf sayılmıyor (ayakta ya da aynı seviyede değil).

**Sonraki aday (EXP_NAV_071):** EXP_NAV_069'un kuralı (zayıf hücre sınır sayılmaz), yalnız yakınında gerçek bir düşüş olan hücrelerde: 0.8 m içinde 0.5 m'den alçak bir hücre. Bunlar rampa, plato ve çukur kenarı bandıdır. Düz tarama alanında böyle düşüş yok, orada davranış `develop` ile aynı.

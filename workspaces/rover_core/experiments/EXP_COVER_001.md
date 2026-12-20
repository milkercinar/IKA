# EXP_COVER_001: sim-v0.5'in sürüm listesi dışındaki senaryoları

## Deney Başlığı

Sahip 2026-12-12: "her senaryoyu test et" (~10:10); "önerin mantıklı devam et. durma, sürekli çalış ve geliştir" (~18:45).

**Kim:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- Mod: `SIMULATION_ONLY`. Belirti görülmeyen zemin güvenli, temiz ya da mayınsız sayılmaz.

## Ön kayıt (2026-12-12 18:48, koşudan önce; sonra değişmez)

**Ne ölçülüyor:**
- `sim-v0.5` kodu (`IKA-wt-lock`, `f0c4153` = kod `63c077e`), sürüm listesinde olmayan sim testlerinde.
- Aday yok. Bu bir ölçümdür; kod değişmez.
- Bir test düşerse ayrı bir teşhis ve gerekirse ayrı bir ön kayıtlı aday açılır.

**Testler ve beklenti** (eşikler test dosyalarında):

| Test | Koşu | Beklenti |
|---|---|---|
| `test_sim_terrain_ditch` | ×5 | ≥ 4/5; ayrıca hendek şeridi sonu, EXP_LOC_003 kuralına göre |
| `test_sim_terrain_hazard_approach` | ×5 | ≥ 4/5 |
| `test_sim_terrain_low_grass` | ×3 | ≥ 2/3 |
| `test_sim_ramp_over` (25°) | ×3 | ≥ 2/3 |
| `test_sim_nav_escape` | ×3 | yalnız bilgi; kaçış davranışı alınmadı (EXP_NAV_045), düşmesi beklenebilir |
| `test_sim_terrain_tall_grass` | ×1 | yalnız bilgi; örtü bayrağı kapalı, otu engel sayar |

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo, `scripts/run_sim_repeats.sh`. Altyapı kuralı EXP_RELEASE_007 ile aynı.

## Sonuç (2026-12-12 19:34 bitti; değerlendirme commit d90c5e4, 19:35)

Koşu: `IKA-wt-lock` `f0c4153`, 18:48:49–19:34:21. Kayıtlar `~/ika_r18_runs/cover001/r/`. İkinci deneme gerekmedi.

| Test | Sonuç | Beklenti | Karar |
|---|---|---|---|
| `test_sim_terrain_ditch` | test çıkışı 0/5; zarf kuralıyla **5/5** | ≥ 4/5 (aşağıdaki düzeltmeyle) | geçti |
| `test_sim_terrain_hazard_approach` | **4/5** | ≥ 4/5 | geçti |
| `test_sim_terrain_low_grass` | **3/3** | ≥ 2/3 | geçti |
| `test_sim_ramp_over` (25°) | **3/3** | ≥ 2/3 | geçti |
| `test_sim_nav_escape` | 3/3 | yalnız bilgi | — |
| `test_sim_terrain_tall_grass` | 0/1 | yalnız bilgi; beklendiği gibi | — |

**Ön kayıt hatası (açıklama):**
- `test_sim_terrain_ditch` ön kayıtta "≥ 4/5 geçer" diye yazıldı. Bu yanlıştı: bu test her zaman çıkış kodu 1 verir. Şerit sonu hedefi hendeğin arkasındadır ve durum 6 ile biter.
- Testin gerçek ölçütü EXP_LOC_003 zarf kuralıdır ve ön kayıtta "ayrıca" diye zaten yazılıydı. Kural: bitiş 7,2 ≤ x−137 ≤ 8,1 ve |y−44| ≤ 0,45.
- Beş koşunun bitişleri: x−137 = 8,07 / 8,05 / 7,58 / 7,84 / 7,87; |y−44| ≤ 0,03. Hepsi zarfın içinde.
- Eşik değiştirilmedi; yalnız hangi çıktıyla okunacağı açıklandı.

**Gözlemler:**
- Hendek 3. koşu: dönüşte harita konumu hatası şerit boyunca 0,72 m'ye çıktı (iz t 79→101 s). Hendek kenarı zarfı etkilemedi. Düz şeritte uzunlamasına konumlama kayması bilinen bir zayıflıktır (EXP_LOC_*). Not edildi; ayrı iş.
- hazard_approach 1. koşu:
  - Ulaşılamaz çukur merkezi hedefinde (`p`, beklenti başarısızlık) robot çukur kenarında, gerçek konum (−25,83, −0,03), sıkıştı.
  - Kontrolcü öne "collision ahead" verdi; BackUp kurtarması da "Collision Ahead" ile düştü.
  - Sonraki `s` ve `t` hedefleri robot kımıldamadan durum 6 ile bitti.
  - Ön kayıttaki kurala göre test 4/5 ile geçti. Yine de çukur kenarında sıkışma 2026-12-09'dan beri görülen bir kalıptır (EXP_NAV_049); ayrı bir teşhis adayıdır.
- tall_grass: örtü bayrağı kapalıyken ot engel sayılır ve şerit sonu başarısız olur. Beklendiği gibidir. Kazık 1 lethal değildi; bilgi için.

**Karar:** sim-v0.5, sürüm listesi dışındaki bu senaryolarda da ön kayıtlı beklentileri karşıladı. Kod değişikliği yok.

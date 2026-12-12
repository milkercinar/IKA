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

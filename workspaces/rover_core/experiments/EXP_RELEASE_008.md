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

(koşudan sonra)

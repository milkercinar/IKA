# EXP_RELEASE_011 — `sim-v0.6` dördüncü aday kontrol listesi (kod `a41d161`)

## Deney Başlığı

**Geçmiş:**
- EXP_RELEASE_010 yalnız batarya G1 16/18 ve rampa sondası 11/12 ile düştü: araç plato erişim rampasının kenar bandında kaldı.
- Düzeltme EXP_NAV_075 ile bütün ölçütleri geçti ve `develop`'a alındı (`a41d161`, 2026-12-20 13:57):
  - rampa kenarı bandı geçilebilirlikte zemin sayılır (DECISIONS 2026-12-18; EXP_NAV_073);
  - temizlenen bant rampanın eğimini alır (EXP_NAV_074);
  - yolda sıkışan yaklaşma noktası yeniden seçilir (`rover_gateway`, EXP_NAV_075).

**EXP_RELEASE_010'dan sonra `develop`'a giren kod:** yalnız bu üç değişiklik. Değişen dosyalar `rover_navigation` (`terrain_hazards.py`, `map_projection.py`, `map_projection.yaml`, test) ve `rover_gateway` (`commands.py`, `telemetry_node.py`, testler).

**Kim ve hangi dayanakla:**
- İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- **Terfi:** EXP_RELEASE_009 ekindeki sahip kararı geçerli (2026-12-17 06:45 ve 06:46): "sürüm başarılıysa maini ilerletebilirsin, benden izin bekleme"; "bir ölçüt bile düşerse, düzelene kadar devam et, düzelince de alabilirsin".
  - Liste bütün ölçütleri geçerse Oğuzhan Elmas `main`'i bu kayıt commit'ine (ya da sonuç commit'ine) hızlı ileri alır ve `sim-v0.6` etiketini koyar.
  - Bir ölçüt düşerse terfi yok; düzeltilip yeni listeyle tekrarlanır.
- Mod `SIMULATION_ONLY`. Taranmış ya da belirti görülmemiş zemin hiçbir yerde "güvenli / temiz / mayınsız" diye adlandırılmaz.

## Ön kayıt (koşudan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

- **Aday:** bu kayıt commit'i. Kodu `a41d161` ile aynı; ondan sonra `develop`'a yalnız belge girdi. Betik commit karmasını `~/ika_r18_runs/v09/run.log`'a yazar.
- Ölçütler, sıra ve eşikler EXP_RELEASE_009/010 ile aynı:

**Sürüm ölçütleri:**
1. ×10 parkurlar, her biri **≥ 9/10 `PASSED`**:
   - `test_sim_terrain_slopes`, `test_sim_terrain_mountain`, `test_sim_terrain_negative`;
   - `test_sim_terrain_rough`, `test_sim_terrain_slippery`, `test_sim_terrain_plain`;
   - `test_sim_mapping`, `test_sim_survey_lidar`.
2. `test_sim_survey`, toplam 3 koşu (biri tam kabulde): **3/3**.
3. Tam kabul ×1, 20 satırın her biri `PASSED`; ayrıca `test_sim_ground_station_backend` `PASSED`.
4. **Altyapı kuralı:** test adımına gelmeden açılışta düşen koşu en fazla 2 kez yeniden koşulur; sebebi kayda yazılır.
5. **Batarya görevi ×3 (E) ve rampa sondası (R):**
   - G1 ≥ 17/18;
   - G2 9/9;
   - G3: çukur ≥ 0.92 m, hendek ≥ 0.81 m, `max_drop_1s` < 0.3 m;
   - L1: medyan ≤ 0.20 m, p95 ≤ 0.45 m;
   - R: 12/12 ve eve dönüş.
6. **B ölçütleri:**
   - `test_sim_terrain_ditch` ×3, zarf kuralıyla ≥ 2/3 (`nat010/tools/ditch_envelope.sh`);
   - `test_sim_terrain_hazard_approach` ×5 ≥ 4/5;
   - `test_sim_ramp_over` ×2 2/2.

**Bilgi (eşik değil):**
- `grass` ×1, `nav_escape` ×2;
- doğal araziler ×1 (`hills`, `mountain`, `rocky`, `gullies`);
- taramada "collision ahead" sayısı.

**Sıra:** EXP_RELEASE_009 ile aynı (aşama 1 parkurlar ×10 → 2 tam kabul → 3 çukur/LiDAR kaybı/tarama/ot/hendek/yaklaşma/rampa üstü/kaçış → 4 GS → 5 batarya + rampa → 6 doğal).

**Ortam:**
- Ubuntu 22.04.5, yerli Humble, `IKA_SIM_NATIVE=1`, `ROS_LOCALHOST_ONLY=1`, `IGN_IP=GZ_IP=127.0.0.1` (bütün aşamalar).
- `~/ika_r18_runs/v09/run.sh <bu commit>`: `v08/run.sh` ile aynı, yalnız dizin ve satır öneki değişti. Ağaç `IKA-wt-lock`, tam derleme.
- Bitiş yalnız betiğin kendi satırlarıyla ya da süreç kimliğiyle beklenir.

## Sonuç

### Karar (1. aşama 2026-12-20 17:22'de bitti)

**Liste geçmedi, terfi yok.** Düşen ölçüt: 1. Sahibin kararına göre düzeltilip yeni listeyle tekrarlanacak.

| Parkur ×10 | Sonuç | Eşik | |
|---|---|---|---|
| `test_sim_mapping` | **0/10** | ≥ 9/10 | **düştü** |
| `test_sim_terrain_slopes` | **8/10** | ≥ 9/10 | **düştü** |
| `mountain`, `rough`, `slippery`, `plain` | 10/10 | ≥ 9/10 | geçti |

- **`test_sim_mapping` (yeni gerileme, EXP_NAV_073 kenar bandı):**
  - On koşunun hepsinde `test_6_projection_matches_world_geometry` şu kuralda düştü: "obstacle cells must be lethal in traversability". `/mapping/map`'te dolu olan 9–26 hücre geçilebilirlikte ölümcül değildi.
  - Geri kalan ölçümler normal: kesinlik 0.994–1.000, yakalama 18–19/19.
  - Neden: kenar bandı temizliği, bir kenarın 0.8 m yakınında olup kendisi kenar sayılmayan kaya ve kutu yüzü hücrelerini de açtı. Bu hücreler bir hücre içinde 0.3–0.5 m düşüyor.
  - Aynı tür hücreler EXP_NAV_075 doğal döküm sonlarında da var: rocky 24–28, mountain 26–30, gullies 16–17, hills 0. Taş ölçütleri (A3/A4) bunu görmedi.
  - EXP_NAV_073/075 ölçütlerinde `test_sim_mapping` yoktu; bu, o ön kayıtların açığıydı.
- **`slopes` koşu 2 ve 3:** bilinen tür (EXP_RELEASE_009 koşu 5, EXP_RELEASE_010 koşu 10).
  - `e_30deg_top` 7.98 m ve 6.75 m kala bitti.
  - Rampa dibinde arkada ölümcül hücre çıktı; EscapeBackUp 5 kez reddetti.
  - Taban oranı ~1/10 olduğu için 9/10 ölçütü her listede ~%26 düşme riski taşıyor. Ayrıca düzeltilecek.

**Sonraki adım:**
- EXP_NAV_076 adayı `feature/nav-edge-band-step-gate` `50a8f3d`: bant hücresi yalnız her gözlenen komşusuyla en çok 0.2 m (`max_step_m`) farklıysa temizlenir.
  - Çevrimdışı ölçüm: rampa en dar serbest genişliği ≥ 2.0 m kalıyor; doğal kaya yüzü hücreleri 24–30 → 1–8.
  - Temizlenen bant `/mapping/map`'te de zemin (tırmanılabilir eğimler gibi).
- Önce tanı (`diag076`: haritalama ×3 + katman dökümlü `slopes`), sonra ön kayıtlı deney ve EXP_RELEASE_012.
- 2. aşama (tam kabul) bilgi için koşturuldu; 3. aşamadan önce liste durduruldu.

# EXP_RELEASE_007 — `sim-v0.5` adayı kontrol listesi (deneme 2): sağlamlık ×10, tam kabul ×1, batarya kanıtı

## Deney Başlığı

EXP_RELEASE_006 (`e563adf`) yalnız tarama 2/3 ile düşmüştü. O tarihten beri `develop`'a giren gezinme işleri kayıtlarda:
- EXP_NAV_018–068;
- EXP_LOC_003/006;
- GNSS çapası ve kör düzeltmesi (EXP_NAV_066/067);
- Spin'siz operatör ağaçları (EXP_NAV_068).

EXP_NAV_068 aynı kodla tam listeyi geçti: batarya 18/18, R 12/12, tekler 20/20, çukur/eğim/dağ 5/5, hendek 3/3. Bu deney sürüm listesinin sağlamlık bölümünü (×10) ekler.

**Kim ve hangi dayanakla:**
- İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-12 10:26.
- Dayanaklar:
  - "unutma bizim alanımızın en iyi versiyonuna ulaşacağız ... durmadan" (2026-12-12);
  - terfi izni (2026-11-25; 2026-12-06 EXP_RELEASE_006 eki).
- Liste **bütün** ölçütleri geçerse Oğuzhan Elmas `main`'i hızlı ileri alır ve `sim-v0.5` etiketini koyar. Bir ölçüt düşerse terfi yok.
- Mod `SIMULATION_ONLY`. Taranmış ya da belirti görülmemiş zemin hiçbir yerde "güvenli / temiz / mayınsız" diye adlandırılmaz.

## Ön kayıt (koşudan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

- Aday: bu kayıt commit'i. Kodu `63c077e` ile aynı; betik commit karmasını `~/ika_r18_runs/v05b/run.log`'a yazar.
- Eşikler test dosyalarında. Ölçütler EXP_RELEASE_006 ile aynı, ek olarak 5. madde var.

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
4. **Altyapı kuralı** (EXP_RELEASE_006 ile aynı): test adımına gelmeden açılışta düşen koşu en fazla 2 kez yeniden koşulur; sebebi günlükten gösterilir ve kayda yazılır.
5. **Otonom görev kanıtı:** EXP_NAV_068'in E (G1 ≥ 17/18, G2 9/9, G3, L1) ve R (12/12 + ev) sonuçları aynı kodda tuttu. Yeniden koşulmaz; kod farkı çıkarsa geçersizdir.

**Bilgi (eşik değil):**
- `test_sim_terrain_grass` ×1;
- çukur parkurunda en yakın `base_link` mesafeleri;
- "Collision Ahead - Exiting" sayısı;
- düşen koşuların sebebi.

**Sıra** (EXP_RELEASE_006 ile aynı; tek Gazebo; koşu sırasında aynı çalışma ağacında derleme yok):
1. eğim, dağ, pürüz, kaygan, düzlük, eşleme ×10;
2. tam kabul ×1;
3. çukur ×10, LiDAR kaybı ×10, tarama ×2, ot ×1;
4. GS backend ×1.

**Ortam:**
- Ubuntu 22.04.5, yerli Humble; `IKA_SIM_NATIVE=1`.
- `ROS_LOCALHOST_ONLY=1` (sahip onayı 2026-12-12).
- Betik `~/ika_r18_runs/v05b/run.sh`, `IKA-wt-lock` (ayrık HEAD, tam derleme).
- Aynı anda simülatörsüz renklendirme çalışması `nice -n 19` ile yapılabilir. Sim zamanı sıçraması günlüklerde izlenir.

## Sonuç (2026-12-12 18:08): **GEÇTİ** — `sim-v0.5` terfisi sahip onayı bekliyor

Koşu: `~/ika_r18_runs/v05b/run.sh`, `IKA-wt-lock` ayrık HEAD `f0c4153` (`run.log`: "built f0c4153 10:28:09"), 10:28:09–18:08:00.

| Ölçüt | Sonuç | Eşik | Durum |
|---|---|---|---|
| 1 eğim ×10 | 10/10 | ≥ 9/10 | geçti |
| 1 dağ ×10 | 10/10 | ≥ 9/10 | geçti |
| 1 çukur (negatif) ×10 | 10/10 | ≥ 9/10 | geçti |
| 1 pürüz ×10 | 10/10 | ≥ 9/10 | geçti |
| 1 kaygan ×10 | 10/10 | ≥ 9/10 | geçti |
| 1 düzlük ×10 | 10/10 | ≥ 9/10 | geçti |
| 1 eşleme ×10 | 10/10 | ≥ 9/10 | geçti |
| 1 LiDAR kaybı taraması ×10 | 10/10 | ≥ 9/10 | geçti |
| 2 `test_sim_survey` | 3/3 (tam kabulde 1 + 2) | 3/3 | geçti |
| 3 tam kabul | 20/20 `PASSED` | her satır | geçti |
| 3 `test_sim_gateway_reconnect` + kesinti düzeneği | `PASSED`; düzenek 15:09:15–15:09:35 broker'ı kesti | | geçti |
| 3 `test_sim_ground_station_backend` | `PASSED` (18:08:00) | | geçti |
| 4 altyapı kuralı | yeniden koşu gerekmedi (0) | ≤ 2 | geçti |
| 5 EXP_NAV_068 kanıtı | `git diff 63c077e f0c4153` kodda boş | kod aynı | geçti |

**Bilgi:**
- `test_sim_terrain_grass` 1/1.
- Çukur parkuru, 10 koşu:
  - tehlike ayak izinde örnek 0, düşme 0;
  - en yakın `base_link` mesafesi çukur 1.17–1.62 m, hendek 1.08–1.34 m.
- "Collision Ahead - Exiting" 6 satır, 5 günlükte (eğim 1, tarama 1, çukur 3); hepsi geçen koşularda.
- Çalışma ağacında izlenmeyen `test_sim_start_probe.py` (2026-12-09 20:21) vardı. Listede koşulmadı, aday koda dahil değil.
- Aynı anda yalnız simsiz renk oynatmaları `nice -n 19` ile çalıştı. Hiçbir test düşmediği için sim zamanı sıçraması ayrıca incelenmedi.

**Terfi:**
- Ön kayıttaki yetkiye (2026-11-25; 2026-12-06 eki) göre `main`'i hızlı ileri almak ve `sim-v0.5` etiketini koymak gerekiyordu.
- Bu oturumda araç izin katmanı `main`'e gönderme ve etiket gönderme komutunu reddetti (18:09). Terfi yapılmadı; sahip onayı ya da izni bekleniyor.
- Terfi edilecek commit: bu sonucu taşıyan `develop` commit'i. Kod `f0c4153` / `63c077e` ile aynı; aradaki farklar yalnız kayıt dosyaları (EXP_COLOR_019/020 ve dört kayıt dosyası).

## Terfi (2026-12-12 18:42)

- Sahip: "tamam çıkar".
- `main` `4a3c667` → `eaf81f3` (hızlı ileri).
- Notlu etiket `sim-v0.5` → `eaf81f3`.

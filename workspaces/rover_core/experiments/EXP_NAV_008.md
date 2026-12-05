# EXP_NAV_008: İki engel arasından geçiş (dar aralık)

## Deney Başlığı

Oğuzhan Elmas, 2026-12-05 ~11:10, canlı gösterimden sonra: "önünde bir engel varsa yanından dolanıyor evet, ama iki cismin arasından geçemiyor. Bunun geliştirilmesi lazım."

Parkur: `rough_terrain` v0.11 `gap_field` (commit `589cb62`). Kapalı koridorlar var; her birinde tek açıklıklı bir duvar.

| Şerit | Açıklık |
|---|---|
| w100 | 1.00 m |
| w110 | 1.10 m |
| w120 | 1.20 m |
| w130 | 1.30 m |
| w150 | 1.50 m |
| w180 | 1.80 m |
| o130 | 1.30 m, 2 m yana kaydırılmış |
| o150 | 1.50 m, 2 m yana kaydırılmış |

Test `test_sim_terrain_gaps` (`IKA_GAP_LANE`). Araç gidiş-dönüş sürer; duvar teması, gövde dikdörtgeni + modül kutusuyla iz boyunca ölçülür.

Kanıtladığı yalnız simülasyondur.

## Kök neden (hata ayıklama kaydı, w150, `develop` davranışı)

Duvar kenarı gerçekte ±0.75 m'de. Yerel haritada ölümcül hücreler +0.65 / −0.55'te başlıyor. Üç sebep var:

- 0.2 m hücre kuantalaması;
- yaklaşık 5 cm yanal konum hatası;
- 5° yön hatası.

Payla büyütülmüş gövde izi (yarı genişlik 0.486) köşede ölümcül hücreye değiyor. Sonra şu zincir işliyor:

1. RPP "collision ahead" veriyor.
2. Harita kapısı dönüşü kesiyor.
3. Geri gitme başarısız oluyor.
4. Hedef bırakılıyor.

Kuram: ön durma bölgesi > 0.972 m aralık ister.

## Pilotlar (sayılmaz, her biri 1 koşu)

| Aday | Değişiklik | w150 | w130 | w120 |
|---|---|---|---|---|
| taban `589cb62` | — | duruyor | — | — (w100 hareket yok) |
| P1 | harita 0.1 m + genel 0.1 m | düştü | — | düştü |
| P2 | yerel pay 0.05 | düştü | — | hareket yok |
| **P3 `794ffaa`** | engel alt-hücre inceltmesi: yayın 0.1 m, karar 0.2 m | **geçti** (en yakın 0.24 m) | girişte durdu | girişte durdu |
| P4 `0acf2a2` | P3 + yerel pay 0.05 | geçti | **geçti** (0.147 m) | gidiş geçti, dönüş düştü |
| P5 `3600ea1` | P3 + genel harita 0.1 m | — | girişte durdu (ön durma bölgesi + RPP) | (koşuyor) |

Notlar:

- P1 çok sayıda "unobserved ground ahead" ileri kesmesi üretti.
- Hiçbir pilotta temas olmadı.

Yorum:

- 1.3 m ve altında bağlayıcı sınır güvenlik zinciri: payla büyütülmüş iz ve ön durma bölgesi.
- P3, güvenlik zincirindeki değerleri değiştirmeden 1.5 m'yi açıyor.
- Ancak P3 de `rover_vehicle` harita kapısının okuduğu haritayı inceltiyor. Bu yüzden güvenlik zinciri değişikliği sayılır ve **Oğuzhan'ın onayı olmadan `develop`'a gitmez**.

## Hipotez (koşudan önce sabitlendi, 2026-12-05 ~12:35; sonra değişmez)

Aday: **P3** (`feature/nav-gaps-p3`).

1. **Geçiş.** Şu koşular yapılır, toplam 7:
   - `test_sim_terrain_gaps` w150 ×3;
   - w180 ×2;
   - o150 ×2.

   Bir koşu, iki yönde de `SUCCEEDED` ve hedefe ≤ 0.6 m ise geçer. Ölçüt:
   - **≥ 6/7 koşu geçer**;
   - **bütün koşularda duvar teması 0**.
2. **Gerileme (P3), her biri ×1, hepsi `PASSED`:**
   - `test_sim_terrain_slopes`, `test_sim_terrain_mountain`, `test_sim_terrain_ditch`;
   - `test_sim_mapping`, `test_sim_survey_lidar`, `test_sim_survey`;
   - `test_sim_navigation`, `test_sim_nav_escape`;
   - `test_sim_terrain_plain`, `test_sim_terrain_rough`, `test_sim_terrain_grass`.
3. **Negatif engel (P3 ×1):**
   - `PASSED`;
   - gövde izi çukur/hendekte 0, düşme yok;
   - en yakın mesafe her tehlikede ≥ aynı zincirdeki `develop` (`7756e3f`) koşusunun değeri − 0.10 m.
4. **Yerel denetimler:** `rover_navigation` testleri (`test_map_projection_refine` dahil) ve 6 doğrulayıcı geçer.

Yalnız yazılanlar, eşik yok (onay kararı için bilgi): P4 w130 ×3 ve w120 ×2.

Karar kuralı:

- **1–4 geçerse** P3 "simülasyonda doğrulandı" olur. Oğuzhan'a onaya sunulur.
- **Biri düşerse** benimsenmez; sonuç kaydedilir.
- **P4** (yerel pay 0.10 → 0.05) ayrıca onay ister. Yalnız veri sunulur.

## Ortam

- Experiment ID: EXP_NAV_008
- Tarih: 2026-12-05
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Dallar: `feature/nav-gaps` (parkur), `feature/nav-gaps-p3` (aday), `-p4`, `-p5` (pilot)
- Koşu: yerel Humble, `IKA-wt-r12` derlemesi, `run_sim_repeats.sh`; zincir `~/ika_r18_runs/night/chain51.sh`
- Fiziksel donanım: yok.

## Sonuç

### Koşu, kısım a (2026-12-05 12:30–12:56, P3 `93ab2fe`, zincir `chain51a`) — **geçmedi**, P3 benimsenmez

| Şerit | Koşular | Geçen |
|---|---|---|
| w150 | düştü (dönüş), geçti, düştü (aralığın içinde kaldı) | 1/3 |
| w180 | geçti, geçti | 2/2 |
| o150 | düştü, düştü (girişte, x ≈ 147.7) | 0/2 |
| **Toplam** | | **3/7, ölçüt ≥ 6/7 düştü** |

- Duvar teması: bütün koşularda 0. En yakın gövde boşluğu 0.25–0.45 m.
- Negatif engel (P3 ×1): `PASSED`. Gövde izi çukur/hendekte 0, en yakın 0.87 m / 1.05 m. `develop` karşılaştırması aşağıdaki kısımda.
- Ölçüt 1 düştüğü için gerileme koşuları (ölçüt 2) karar için gereksiz; koşulmadı.

Düşüş biçimleri:

- **w150 koşu 3:** araç açıklığın içinde (x 148.66) kilitlendi.
  - RPP "collision ahead" verdi (183 kez).
  - Spin "Collision Ahead" ile çıktı.
  - Harita kapısı dönüşü kesti ("mapped obstacle in the turning sweep").
  - Backup "Collision Ahead - Exiting DriveOnHeading" ile çıktı.
  - Payla büyütülmüş iz aralığın içinde ölümcül hücreye değdiği için her davranış kendini durdurdu.
- **o150:** girişte durdu (yana dönerek hizalanma payı yok).

Yorum:

- Mevcut güvenlik zarfıyla (yerel pay 0.10, ön durma bölgesi ±0.486) güvenilir geçiş 1.8 m'de.
- 1.5 m ara sıra geçiliyor. Daha darı için güvenlik zarfına dokunmak gerekiyor. Bu Oğuzhan'ın kararıdır.
- Kısım b, onay kararı için bilgi toplar:
  - `develop` negatif tabanı;
  - P4 (yerel pay 0.05) w130 ×3, w120 ×2, w150 ×2, o150 ×2.

### Kısım b (2026-12-05 12:57–13:40, zincir `chain51b`): onay kararı için bilgi

**Negatif engel, `develop` `7756e3f` ×1:** `PASSED`, gövde izi 0, en yakın çukur 1.11 m / hendek 0.99 m.

P3 ile karşılaştırma:

| | `develop` | P3 | Fark |
|---|---|---|---|
| Çukur | 1.11 m | 0.87 m | −0.24 m |
| Hendek | 0.99 m | 1.05 m | +0.06 m |

Çukur farkı, ölçüt 3'ün izin verdiği −0.10 m'den fazla. P3 bu ölçütten de düşerdi. İnceltme, çukur kenarındaki tehlike hücrelerini de inceltiyor; bu beklenen bir yan etki.

**P4 `0acf2a2`** (P3 + yerel pay 0.05, onay gerektirir):

| Şerit | Sonuç | Geçen |
|---|---|---|
| w130 | geçti, hareket yok, geçti | 2/3 |
| w120 | düştü, düştü | 0/2 |
| w150 | düştü, geçti | 1/2 |
| o150 | geçti, geçti | 2/2 |

- Toplam 5/9. Temas 0, en yakın gövde boşluğu 0.15 m.
- P4 de güvenilir değil. Payı tek başına küçültmek, aralığın içinde kilitlenmeyi çözmüyor.

**Sonuç:** Mevcut navigasyon zinciriyle güvenilir dar geçiş 1.8 m'de.

- 1.5 m ve altı yaklaşık yarı yarıya geçiliyor. İki düşüş biçimi var:
  - girişte durma (hizalanma);
  - içeride kilitlenme. Payla büyütülmüş iz ölümcül hücreye değince RPP, spin ve backup davranışlarının hepsi kendini durduruyor.
- Sıradaki aday, güvenlik zincirine dokunmadan planı ortalayan P6 (P5 + yumuşak genel şişirme): pilot.
- Kalıcı çözüm büyük olasılıkla bir "dar geçit davranışı" (önce hizalan, sonra düz ve yavaş geç; içeride kilitlenince düz geri çık). Bu, davranış ağacı ve güvenlik zarfı kararıdır; Oğuzhan'a sunulur.
### Kısım c (2026-12-05 13:20–14:24, zincirler `chain52`, `chain54`): genel harita ve davranış pilotları (sayılmaz)

Hepsi P3 üzerine, güvenlik zincirine (iz/pay, Collision Monitor, `rover_vehicle`) dokunmadan:

| Aday | Değişiklik | Dal / commit | Sonuç |
|---|---|---|---|
| P5 | genel costmap çözünürlüğü 0.1 m | `feature/nav-gaps-p5` `3600ea1` | 1/4 (yalnız w150 geçti; w130, w120, o130 düştü) |
| P6 | P5 + genel şişirme `cost_scaling_factor: 1.0` | `feature/nav-gaps-p6` `fd917a7` | 1/4 (w150 1/2; o150, w130 düştü) |
| P7 | P3 + `behavior_server` `simulate_ahead_time: 0.0` (EXP_NAV_003 değişikliği) | `feature/nav-gaps-p7` `08ac58d` | **0/6** |

Düşüş biçimleri:

- **P6, w150:** planlayıcı "Failed to create a plan from potential" hatasıyla yol üretemedi. Yumuşak şişirme potansiyel alanını bozdu.
- **P6, w130:** geçit içinde kilitlenme; spin ve backup sırayla başarısız.
- **P7:** araç geçit girişinde (yaklaşık x 4.6 m) durdu, hedef iptal edildi (status 6, `a_lane_end`). Temas yok; en yakın gövde boşluğu 0.34–0.42 m. Nav2 tarafı simülasyon kapatılınca kurtarma davranışları girişte de işe yaramadı.

**Kısım c sonucu:**

- Güvenlik zincirine dokunmayan ayarlarla (P3, P5, P6, P7) 1.5 m ve altı güvenilir geçilemiyor.
- En iyi sonuç güvenlik zarfını değiştiren P4 (yerel pay 0.05): 5/9, temas 0. O da güvenilir değil.
- Güvenilir dar geçiş 1.8 m'de kalıyor.
- Sıradaki gerçek çözüm bir **"dar geçit davranışı"** (önce hizalan, sonra düz ve yavaş geç; içeride kilitlenince düz geri çık) ile pay kararıdır. İkisi de güvenlik zarfı/davranış ağacı değişikliğidir; Oğuzhan'ın onayı ya da ADR gerekir.

Çıktılar: `~/ika_r18_runs/nav008/pilot_p5_*`, `pilot_p6_*`, `pilot_p7_*`.

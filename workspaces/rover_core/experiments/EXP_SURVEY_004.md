# EXP_SURVEY_004 — R13 dilim 2c: bozulmuş dedektör, yeniden tarama ve araç tutma

## Deney Başlığı

MVP R13 dilim 2c (ADR 2026-11-22 "R13 Dilim 2c"): bozulmuş kanıtın boşluk turunda yeniden taranması, tamamlanmanın (bilinmeyen + bozulmuş) payına bakması, dedektör geçersizken aracın yerinde tutulması (`detector_watch`), boşluk turu dönüşlerinin yalnız geçerli taranmış zeminde yapılması.

## Hipotez

Eşikler `rover_bringup/test/test_sim_survey_faults.py`'de koşudan önce sabitlendi (ön koşu 2'den önce, davranış tutma olarak değiştiğinde):

1. Engelsiz 4 × 3 m alanda (EXP_SURVEY_001 poligonu), ≥ 2 m² geçerli tarandıktan sonra dedektör 20 s duvar boyunca `force_degraded`: bu pencerede araç ≤ **0.5 m** yer değiştirir; dedektör düzelince tarama sürer ve **`completed`** biter; bozulmuş / ulaşılabilir ≤ **%2**; geçerli / ulaşılabilir ≥ **0.98**; gövde geçerli kanıtsız zeminde ≤ **0.5 m²**; şüpheli 0.
2. Dedektör baştan sona bozukken ikinci tarama (−3..−1, −1..1): **`partial`**, geçerli 0, detayda "survey stopped", gövde geçerli kanıtsız zeminde ≤ 0.5 m².
3. Kapanış kontrolü (test_sim_survey ile aynı dar istisnalar).
4. 3 tekrar; ayrıca engelli regresyon EXP_SURVEY_003 (3 tekrar) dilim 2c koduyla.

## Ortam

Gazebo

- Experiment ID: EXP_SURVEY_004
- Tarih/saat: 2026-11-22
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch / dirty state: `feature/survey-r13-slice2c-degraded` (`develop` `9c27f95` + değişiklikler, commit öncesi)
- Container image / config: `ika-dev-sim:latest` `4690f94ab62b`; `survey_simulation.yaml` (`detector_watch` 5 / 3 / 60 s, `holes.max_rounds` 3), sentetik dedektör `force_degraded` test kancası
- World/environment: `ika_survey_field` + `terrain_v0.2_wooded_rocky_clearing`, headless, izole partition

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1

## Sonuç

### Ön koşu 1 (araç tutma yokken; davranışı ölçmek için)

- Kısmi arıza: 1.56 m² bozuldu, boşluk turu yeniden taradı, `completed` 12.00 / 12.00; **gövde geçerli kanıtsız zeminde 1.08 m²** (dedektör bozukken araç sürmeye devam etti).
- Tamamen bozuk: `partial`, geçerli 0, bozulmuş 4.00 m²; **gövde geçerli kanıtsız zeminde 4.00 m²**.
- Sonuç: kanıt kuralları doğru ama hareket kuralı eksik → `detector_watch` (araç tutma) eklendi; eşikler buna göre ön koşu 2'den önce yazıldı.

### Ön koşu 2 (dilim 2c kodu) — PASSED

- Kısmi arıza: araç tuttu (pencerede 0.40 m, durma mesafesi), "valid again, resuming", `completed` 12.00 / 12.00, bozulmuş 0, gövde geçerli kanıtsız zeminde 0.08 m² (1.08'den).
- Tamamen bozuk: araç yerinde bekledi, 60 s sim sonra "survey stopped where it stood", `partial`, geçerli 0, gövde 0.00 m² (4.00'ten).

### Kabul — **PASSED (3/3)**

| Tekrar | Kısmi arıza: pencerede yer değiştirme | Sonuç | Tamamen bozuk dedektör | Test |
| --- | --- | --- | --- | --- |
| 1 | 0.38 m | `completed` 12.00 / 12.00, bozulmuş 0, 297 s | `partial`, geçerli 0, "survey stopped" | 2/2 + kapanış OK |
| 2 | 0.38 m | `completed` 12.00 / 12.00, bozulmuş 0, 295 s | `partial`, geçerli 0, "survey stopped" | 2/2 + kapanış OK |
| 3 | 0.40 m | `completed` 12.00 / 12.00, bozulmuş 0, 293 s | `partial`, geçerli 0, "survey stopped" | 2/2 + kapanış OK |

### Engelli regresyon (EXP_SURVEY_003 testi, dilim 2c koduyla) — **PASSED (3/3)**

| Tekrar | Büyük kutu (geçerli / ulaşılabilir, erim dışı, gövde) | Sütun | Küçük kutu |
| --- | --- | --- | --- |
| 1 | 12.96 / 13.00, 1.1, 0.00 | 6.60 / 6.60, 1.1, 0.16 | 6.08 / 6.16, 1.9, 0.00 |
| 2 | 13.68 / 13.72, 0.6, 0.00 | 6.48 / 6.52, 1.1, 0.00 | 4.36 / 4.36, **3.5**, 0.08 |
| 3 | 13.44 / 13.52, 0.9, 0.12 | 6.76 / 6.76, 1.0, 0.00 | 4.56 / 4.56, **3.4**, 0.00 |

- 9/9 `completed`, engelden > 1.2 m bilinmeyen 0, gövde geçerli kanıtsız zeminde en çok 0.16 m².
- **Bulunan kusur (dilim 2d'de düzeltilir):** "erim dışı" işareti kalıcıydı; taranmış zeminde dönme kuralı yüzünden 1. turda yaklaşma dairesi henüz taranmadığı için ulaşılamaz görünen hücreler sonraki turlarda yeniden denenmedi (küçük kutuda 101 hücre / 3.5 m²). Ölçütler geçti ama kapsama gereksiz düştü.

### Dilim 2d kodu ile kabul — **PASSED (3/3)**

Aynı test ve eşikler; `feature/survey-r13-slice2d-lane-turns`; her tekrar temiz konteyner yeniden başlatmasıyla.

| Tekrar | Kısmi arıza: pencerede yer değiştirme | Sonuç | Gövde geçerli kanıtsız zeminde | Tamamen bozuk dedektör | Test |
| --- | --- | --- | --- | --- | --- |
| 1 | 0.37 m | `completed` 12.00 / 12.00, bozulmuş 0, 309 s | 0.00 m² | `partial`, geçerli 0, "survey stopped" | 2/2 + kapanış OK |
| 2 | 0.37 m | `completed` 12.00 / 12.00, bozulmuş 0, 368 s | 0.16 m² | `partial`, geçerli 0, "survey stopped" | 2/2 + kapanış OK |
| 3 | 0.37 m | `completed` 12.00 / 12.00, bozulmuş 0, 357 s | 0.12 m² | `partial`, geçerli 0, "survey stopped" | 2/2 + kapanış OK |

- Gövde hücreleri: dedektör tutmasındaki durma mesafesi (1 hücre) ve boşluk turu yaklaşma pozlarına Nav2 eğrisel varışı (≤ 3 hücre). Açık iş (Nav2 geçişleri).

### R14 kodu ile regresyon — **PASSED (3/3)**

Aynı test ve eşikler; `feature/hazard-r14-keepout` `c42f082` (anomali üreticisi ve `rover_hazard` açık). EXP_SURVEY_003 kabul 3 zinciri (r14q1–3), her tekrar temiz konteyner yeniden başlatmasıyla.

| Tekrar | Kısmi arıza: pencerede yer değiştirme | Sonuç | Gövde geçerli kanıtsız zeminde | Tamamen bozuk dedektör | Test |
| --- | --- | --- | --- | --- | --- |
| r14q1 | 0.37 m (pencere 20 s) | `completed` 12.00 / 12.00, bozulmuş 0, 375 s | 0.16 m² | `partial`, geçerli 0, "survey stopped" | 2/2 + kapanış OK |
| r14q2 | 0.38 m (pencere 20 s) | `completed` 12.00 / 12.00, bozulmuş 0, 376 s | 0.24 m² | `partial`, geçerli 0, "survey stopped" | 2/2 + kapanış OK |
| r14q3 | 0.37 m (pencere 20 s) | `completed` 12.00 / 12.00, bozulmuş 0, 375 s | 0.16 m² | `partial`, geçerli 0, "survey stopped" | 2/2 + kapanış OK |

- Boşluk turundaki yeni dedektör beklemesi (`c42f082`) tamamen bozuk dedektör senaryosunu değiştirmedi: tarama 60 s beklemeden sonra yine "survey stopped where it stood" ile `partial` biter.
- Süre dilim 2d'den ~20 s uzun (309–368 → 375–376 s); R14 dönüş denetimi her dönüş hedefinde saniyede bir harita okur. Ölçüt dışı bir fark değil.

- Simülasyondur; dedektör performansı, güvenlik veya temizlik iddiası değildir. `force_degraded` yalnız test kancasıdır.

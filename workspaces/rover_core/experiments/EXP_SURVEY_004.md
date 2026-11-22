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

### Kabul (3 tekrar) ve engelli regresyon

Aşağıda.

- Simülasyondur; dedektör performansı, güvenlik veya temizlik iddiası değildir. `force_degraded` yalnız test kancasıdır.

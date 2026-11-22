# EXP_HAZARD_001 — R14 dilim 1: şüpheli tehlike bölgesi, keep-out ve yeniden planlama

## Deney Başlığı

MVP R14 dilim 1 (ADR 2026-11-22 "R14 Dilim 1"): tarama sırasında dedektör belirtileri kümelenip `/perception/ground_anomalies`'e (Rover Core geçici üreticisi, B4 gelene kadar), oradan `rover_hazard` ile `/mapping/hazard_zones` ve Nav2 KeepoutFilter maskesine dönüşür. Tarama hedefi iptal edilir, araç taranmış izde geri çekilir, bölgenin etrafından yeniden planlanır ve operatör onayı olmadan devam edilir (AREA_SURVEY_AND_HAZARD_ROUTING madde 5).

## Hipotez

Eşikler `rover_bringup/test/test_sim_hazard.py`'de koşudan önce sabitlendi:

1. Sanal inert hedef `inert_01` (3.0, 1.5) çevresindeki 3.5 × 2.8 m poligonda (1.0..4.5, 0.0..2.8) tarama: yalnız **1** anomali; hedefe uzaklığı ≤ **0.35 m**; `observation_count` ≥ 4; `confidence` < 1; `evidence_source` geçici üretici etiketi.
2. Tek bölge, sınıfı `SUSPECTED_HAZARD`, çokgeni hedefi içerir. Nav2 global maliyet haritası yayınında hedef hücresi ölümcül (`OccupancyGrid` 100 = maliyet 254; KeepoutFilter zinciri çalışır; yerel haritada bilerek yok).
3. En az bir `hazard replans`. İlk bölgeden **60 s duvar** sonra (~20 s sim, headless RTF ~0.35) yer gerçeği ayak izi hedefi **hiç** örtmez (düğümden bağımsız ölçüm). Düğümün kendi ölçümü "body in keep-out after reaction" = **0.00 m²** (bölge hücresi `keepout.reaction_s` 20 s sim'den eskiyse sayılır). Gövde geçerli kanıtsız zeminde ≤ 0.5 m².
4. Tarama **`completed`**; keep-out alanı > 0 ve `unreachable_area_m2` içinde; şüpheli ≥ 1; geçerli / ulaşılabilir ≥ 0.98; ayrıntıda "safe / clear / cleared / mine-free" yok.
5. Kapanış kontrolü (test_sim_survey ile aynı dar istisnalar). 3 tekrar; ayrıca EXP_SURVEY_003/004 regresyonu R14 koduyla (anomali üreticisi ve `rover_hazard` artık her navigasyonlu simde çalışır).

## Ortam

Gazebo

- Experiment ID: EXP_HAZARD_001
- Tarih/saat: 2026-11-22
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch / dirty state: `feature/hazard-r14-keepout`
- Container image / config: `ika-dev-sim:latest` `4690f94ab62b`; `survey_simulation.yaml` (`anomaly_baseline` 0.45 m / 4 / 0.20 m, `keepout.reaction_s` 20, `keepout.extra_hole_rounds` 2), `hazard_simulation.yaml` (`hazard-policy-v0.1`: pay 0.30 m, 16 köşe, maske 0.20 m)
- World/environment: `ika_survey_field` + `terrain_v0.2_wooded_rocky_clearing`, headless, izole partition

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1

## Sonuç

Koşulmadı (dilim 2d doğrulaması bitince koşulacak).

- Simülasyondur; dedektör performansı, güvenlik veya temizlik iddiası değildir. Anomali, onaylanmış mayın değil, şüpheli belirtidir; bölge dışındaki zemin "güvenli" sayılmaz.

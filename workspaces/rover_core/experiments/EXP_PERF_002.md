# EXP_PERF_002 — Yerli (native) sim yükü: OpenBLAS iş parçacıkları

## Deney Başlığı

Oğuzhan (2026-12-02 gece): "Performans testleri yap ve bu sistemin çok yormasını çöz ... bu gücü elimizden geldiğince optimize edelim." EXP_PLATFORM_001 deneme 2'de (yerli 22.04, ekran kartı çalışıyor) dağ koşusunda süreç örneklemesi: `glim_ground_thinning.py` ~%530 işlemci (5 çekirdek, 26 iş parçacığı), `lio_map_bridge.py` ~%140, `map_projection.py` ~%125. GLIM'in kendisi %90, Gazebo %115.

Bu düğümler numpy kullanıyor. Kullanıcı alanındaki numpy 1.26.4 (Docker imajında da aynısı, `Dockerfile.sim`) OpenBLAS 0.3.23 ile geliyor. OpenBLAS her matris çarpımında çekirdek sayısı kadar iş parçacığı açar ve iş bitince onları bir süre boşta döndürür. Düğümlerdeki çarpımlar küçük (ör. 59 000 × 3 nokta dönüşümü); paralellikten kazanç yok, döndürme yalnız işlemci yakıyor.

## Hipotez ve karar ölçütü

Koşudan önce sabit (2026-12-02 23:35):

- Tek değişken: `OPENBLAS_NUM_THREADS=1` ve `OMP_NUM_THREADS=1` (B). A: bugünkü davranış (değişken yok). Kod, parametre ve dünya aynı.
- Hipotez: B'de toplam meşgul çekirdek-saniye belirgin düşer. Sonuçlar ve süre değişmez (aynı hesap, yalnız iş parçacığı sayısı).
- Koşular: `test_sim_terrain_mountain` ×3 ve `test_sim_mapping` ×3, her biri A ve B için. Kaymayı dengelemek için dönüşümlü: A, B, A, B, A, B (önce dağ, sonra eşleme). Aynı anda tek Gazebo. Her koşudan önce önceki koşunun süreçleri öldürülür (`run_sim_repeats.sh` yerli kipi).
- Ölçüm: `/proc/stat` ile koşu boyunca bütün makinenin meşgul çekirdek-saniyesi. 5 s'de bir süreç bazında işlemci (`ps`) ve ekran kartı kullanımı. Araç: `~/ika_r18_runs/perf_tools/perf_runs.sh`.
- Benimseme ölçütü (hepsi):
  1. B'nin 12 koşusunun hepsi `PASSED` (A'nın da hepsi; A düşerse karşılaştırma geçersiz).
  2. İki testte de B'nin çekirdek-saniye ortancası A'dan en az %15 düşük.
  3. B'nin süre ortancası A'dan en fazla %10 uzun.
- Benimsenirse: değişken `scripts/native_env.sh`'de (yerli) ve sim kapsayıcısının ortamında aynı değerle verilir; parite korunur.
- Makinede masaüstü uygulamaları (VS Code vb.) açık kalabilir: gürültü iki kola da eşit düşer, ortanca bununla karşılaştırılır.

## Ortam

- Experiment ID: EXP_PERF_002
- Tarih: 2026-12-02/03
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Ana makine: EXP_PLATFORM_001 ile aynı (Ubuntu 22.04.5, i7-13620H 16 iş parçacığı, 15 GB + 16 GB takas, RTX 5060 595.112.07 open)
- Kod: `91864b7` (`feature/platform-gpu-native-humble`)

## Sonuçlar

Koşu 2026-12-02 23:50 – 2026-12-03 00:20 (dönüşümlü A/B, aynı anda tek Gazebo). Günlükler ve örnekler `~/ika_r18_runs/perf2` (`perf.tsv`, `*.top`, `*.gpu`).

| Test | Kol | Sonuç | Süre (s) | Meşgul çekirdek-s | 16 çekirdeğin % |
|---|---|---|---|---|---|
| dağ | A | 3/3 | 226 / 226 / 235 | 2683 / 2694 / 2805 | 74.9 / 75.0 / 75.3 |
| dağ | B | 3/3 | 222 / 222 / 226 | 1454 / 1598 / 1631 | 41.8 / 45.9 / 46.2 |
| eşleme | A | 3/3 | 67 / 67 / 67 | 755 / 769 / 752 | 71.3 / 72.5 / 71.0 |
| eşleme | B | **2/3** | 63 / 63 / 63 | 317 / 318 / 309 | 32.0 / 32.1 / 31.4 |

Ortancalar: dağ A 2694 → B 1598 çekirdek-s (**−%40.7**), süre 226 → 222 s. Eşleme A 755 → B 317 (**−%58.0**), süre 67 → 63 s. Süreç örnekleri (dağ, 100 = 1 çekirdek): `glim_ground_thinning` ~520 → ~40, `lio_map_bridge` ~127 → ~23, `map_projection` ~115 → ~51; GLIM ve Gazebo değişmedi.

Ölçütler:

1. Hepsi `PASSED`: **karşılanmadı.** B_1 eşleme `test_4` "/mapping/points is not updating live" (3 sim-s'de 1 harita, ≥2 bekleniyor). Konum hatası 0.015 m, sürüş temiz; düşen yalnız yayın sıklığı kontrolü. Aynı kontrol EXP_PLATFORM_001 deneme 2'de A koşulunda (değişken yok) da düşmüştü: düşüş yükle açıklanmıyor, testte ayrı bir aralıklı sorun var.
2. Çekirdek-s ortancası ≥%15 düşük: karşılandı (−%40.7, −%58.0).
3. Süre ortancası ≤%10 uzun: karşılandı (ikisinde de kısa).

Karar: önceden yazılmış ölçüt 1 karşılanmadığı için değişken **benimsenmedi**. Eşik gevşetilmez. Önce `test_4` aralıklı düşüşünün kök sebebi ayrı ele alınır, sonra aynı değişken yeni bir deneyde (EXP_PERF_003) aynı ölçütlerle yeniden sınanır.

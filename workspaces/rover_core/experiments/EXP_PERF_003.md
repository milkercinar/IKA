# EXP_PERF_003 — OpenBLAS iş parçacıkları, DDS düzeltmesiyle yeniden

## Deney Başlığı

EXP_PERF_002'de `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1` makinenin meşgul çekirdek-saniyesini dağda %41, eşlemede %58 düşürdü. Süre de kısaldı. Ama B'nin bir eşleme koşusu `test_4`'ten düştü ve önceden yazılmış ölçüt 1 karşılanmadı. EXP_NET_001 o düşüşün sebebini buldu ve düzeltti: küçük UDP alım tamponunda `/mapping/points` kaybı (`5709287`). Bu kayıt aynı değişkeni, düzeltme iki kolda da varken aynı plan ve aynı ölçütle yeniden sınar.

## Hipotez ve karar ölçütü

Koşudan önce sabit (2026-12-03 07:43). EXP_PERF_002 ile aynı:

- Tek değişken: `OPENBLAS_NUM_THREADS=1` ve `OMP_NUM_THREADS=1` (B). A: değişken yok. İki kolda da `compatibility/cyclonedds.xml` 8 MiB ve `net.core.rmem_max=8388608` (EXP_NET_001).
- Koşular: `test_sim_terrain_mountain` ×3 ve `test_sim_mapping` ×3 her kol, dönüşümlü A, B, A, B, A, B (önce dağ, sonra eşleme). Aynı anda tek Gazebo. Araç `~/ika_r18_runs/perf_tools/perf_runs.sh`.
- Benimseme ölçütü (hepsi):
  1. B'nin 6 koşusunun hepsi `PASSED` (A'nın da hepsi; A düşerse karşılaştırma geçersiz).
  2. İki testte de B'nin çekirdek-s ortancası A'dan en az %15 düşük.
  3. B'nin süre ortancası A'dan en fazla %10 uzun.
- Benimsenirse: `scripts/native_env.sh` (yerli; tank da bunu kullanır) ve `docker/Dockerfile.sim` `ENV` aynı değerle. Parite korunur.

## Ortam

- Experiment ID: EXP_PERF_003
- Tarih: 2026-12-03
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Ana makine: EXP_PLATFORM_001 ile aynı. Kod `5709287` (`feature/platform-gpu-native-humble`)

## Sonuçlar

Koşu 2026-12-03 07:43–08:13. Günlükler `~/ika_r18_runs/perf3` (`perf.tsv`, `*.top`, `*.gpu`, `repeat_*`).

| Test | Kol | Sonuç | Süre (s) | Meşgul çekirdek-s | 16 çekirdeğin % |
|---|---|---|---|---|---|
| dağ | A | 3/3 | 242 / 232 / 226 | 2920 / 2755 / 2724 | 76.0 / 74.9 / 75.5 |
| dağ | B | 3/3 | 226 / 221 / 224 | 1579 / 1579 / 1628 | 45.1 / 45.7 / 46.1 |
| eşleme | A | 3/3 | 68 / 67 / 67 | 794 / 780 / 779 | 73.5 / 73.5 / 73.4 |
| eşleme | B | 3/3 | 63 / 64 / 64 | 315 / 332 / 317 | 32.0 / 32.8 / 31.6 |

Ortancalar: dağ 2755 → 1579 çekirdek-s (**−%42.7**), süre 232 → 224 s. Eşleme 780 → 317 (**−%59.4**), süre 67 → 64 s.

Sonuç ölçüleri (eşik değil, yorum): dağ zirve hedefe uzaklık A 0.07 / 0.20 / 0.45 m, B 0.48 / 0.04 / 0.22 m; dönüş A 0.09 / 0.27 / 0.16, B 0.30 / 0.37 / 0.25 m (aynı dağılım, R18 C2 en kötü zirve 0.42 m). Eşleme konum hatası A 7 / 10 / 8 mm, B 13 / 10 / 7 mm.

Ölçütler: (1) 12/12 `PASSED` ✓. (2) −%42.7 ve −%59.4 ✓. (3) süre ikisinde de kısa ✓.

Karar: **benimsendi** (2026-12-03). `scripts/native_env.sh` (yerli, tank), `docker/Dockerfile.sim` ve `docker/Dockerfile.ros` `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`. AI çıkarım kapsayıcısına konmaz (`x-common` ortamı ona da gittiği için compose'a değil imajlara yazıldı). GLIM'in OpenMP iş parçacıkları kendi yapılandırmasında açık (`num_threads` 2 ve 4), etkilenmez. Sonra: EXP_PLATFORM_001 deneme 3.

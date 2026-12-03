# EXP_NET_001 — `/mapping/points` kaybı: UDP alım tamponu

## Deney Başlığı

EXP_PLATFORM_001 deneme 2 ve EXP_PERF_002'de `test_sim_mapping` `test_4` ara sıra düştü ("/mapping/points is not updating live": 3 sim-s'de 1 harita, ≥2 bekleniyor). Bir kez değişkensiz (A), bir kez OpenBLAS tek iş parçacığıyla (B): yükle açıklanmıyor.

Tanı (2026-12-03, test değil; `~/ika_r18_runs/diag_t4b`, araç `perf_tools/map_probe.py`): eşleme testi 4 kez, yanında ayrı bir dinleyici. Aynı zamanlayıcı çağrısında art arda yayınlanan iki konu karşılaştırıldı:

- `/mapping/map` (güvenilir, RELIABLE): 4 koşuda 42/42, hiç boşluk yok. Yayıncı zamanında yayınlıyor.
- `/mapping/points` (en iyi çaba, BEST_EFFORT; 87–750 kB): 42/37/39/38 alındı, 12/168 örnek (%7) yolda kayboldu. Kayıplar art arda iki yayına denk gelince test penceresinde 1 harita kalıyor.

Olası sebep: makinede `net.core.rmem_max` = 212992 B. CycloneDDS 0.10 (Humble) varsayılanda soket alım tamponu için 1 MiB ister, alamazsa sessizce elindekiyle devam eder (Cyclone 0.10 `options.md`, `Internal/SocketReceiveBufferSize`). 750 kB'lık bir örneğin parçaları 208 kB tampona sığmayınca örnek bütünüyle düşer (en iyi çaba, yeniden gönderim yok). Docker kapsayıcıları ana makinenin çekirdeğini kullandığı için aynı sınır orada da geçerli.

## Hipotez ve karar ölçütü

Koşudan önce sabit (2026-12-03 07:32):

- Tek değişken: alım tamponu boyutu. A: bugünkü hali (`rmem_max` 212992, `compatibility/cyclonedds.xml` olduğu gibi). B: `sysctl net.core.rmem_max=8388608` ve Cyclone'a `<SocketReceiveBufferSize min="default" max="8MiB"/>` (8 MiB ister, alamazsa hata vermez; ayarı yapılmamış makinede bugünkü davranış sürer). Kod, konu, QoS, parametre ve dünya aynı. OpenBLAS değişkeni ikisinde de yok.
- Koşular: `test_sim_mapping` ×4 her kol, dönüşümlü A, B, A, B, A, B, A, B. Her koşuda yanında `map_probe.py` (tanıdaki gibi). Aynı anda tek Gazebo.
- Benimseme ölçütü (hepsi):
  1. B'nin 4 koşusu `PASSED`.
  2. B'de dinleyicide kayıp `/mapping/points` örneği toplam 0 (kayıp = `/mapping/map`'te görülüp `/mapping/points`'te görülmeyen zaman damgası).
  3. A'da en az 1 kayıp görülür. Görülmezse karşılaştırma sonuçsuz sayılır, ölçüt 2 tek başına benimsetmez.
  4. B'nin meşgul çekirdek-s ortancası A'dan en fazla %10 yüksek.
- Benimsenirse: `compatibility/cyclonedds.xml`'e aynı satır. `/etc/sysctl.d/60-ika-dds.conf` kurulum betiğine (`setup_native_humble.sh`) ve belgeye (NATIVE_HUMBLE.md, Jetson dahil). Docker kullanan makinede ana makinede aynı sysctl.

## Ortam

- Experiment ID: EXP_NET_001
- Tarih: 2026-12-03
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Ana makine: EXP_PLATFORM_001 ile aynı. Kod `462da61` (`feature/platform-gpu-native-humble`)
- CycloneDDS 0.10.5 (`ros-humble-cyclonedds 0.10.5-2jammy`), `rmw-cyclonedds-cpp` 1.3.6

## Sonuçlar

Koşu 2026-12-03 07:33–07:43. Günlükler `~/ika_r18_runs/net1` (`results.tsv`, `probe_*.log`, `repeat_*`).

| Kol | Sonuç | Süre (s) | Meşgul çekirdek-s | Kayıp `/mapping/points` (dinleyici) |
|---|---|---|---|---|
| A (`rmem_max` 212992) | 4/4 | 69 / 69 / 70 / 69 | 763 / 768 / 766 / 772 | 0 / 2 / 1 / 0 (3/169) |
| B (8 MiB) | 4/4 | 70 / 70 / 70 / 70 | 791 / 792 / 788 / 790 | 0 / 0 / 0 / 0 (0/168) |

Ölçütler: (1) B 4/4 `PASSED` ✓. (2) B'de kayıp 0 ✓. (3) A'da 3 kayıp ✓ (karşılaştırma geçerli). (4) Çekirdek-s ortancası 767 → 790.5 (+%3.1, sınır %10) ✓. Tanıdaki 4 koşuyla birlikte A'da 15/337 örnek kayıp, B'de 0/168.

A'nın dört koşusu da geçti: kayıp art arda iki yayına denk gelmedikçe test düşmez. Testin aralıklı düşüşünün sebebi bu kayıp; B'de kayıp hiç görülmedi.

Karar: **benimsendi** (2026-12-03). `compatibility/cyclonedds.xml`'e `<SocketReceiveBufferSize min="default" max="8MiB"/>`; `setup_native_humble.sh` adım 5b `/etc/sysctl.d/60-ika-dds.conf` (`net.core.rmem_max=8388608`) yazar; bu makinede uygulandı. NATIVE_HUMBLE.md ve DEVELOPMENT_ENVIRONMENT.md'ye Jetson ve kapsayıcı ana makineleri için not. Konu, QoS ve sözleşme değişmedi. Sonra: OpenBLAS değişkeni EXP_PERF_003'te bu düzeltmeyle yeniden sınanır.

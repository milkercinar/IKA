# EXP_PLATFORM_001 — Doğrudan (native) Ubuntu 22.04 + Humble ilk kabul koşusu

## Deney Başlığı

ADR 2026-12-02 (platform yolu B): geliştirme makinesi Ubuntu 22.04.5'e geçti, ROS 2 Humble + Gazebo Fortress + GLIM Docker'sız kuruldu (`scripts/setup_native_humble.sh`). Bu kayıt, doğrudan kurulumun kapsayıcıdaki sonuçlarla aynı testleri geçtiğini ve yükün EXP_PERF_001'deki ekran kartlı kapsayıcıdan kötü olmadığını gösterir. Yalnız simülasyon kanıtıdır (`SIMULATION_ONLY`).

## Hipotez ve kabul ölçütü

Koşudan önce sabit (2026-12-02 23:10). Sonradan değişmez:

- Koşu planı (NATIVE_HUMBLE.md §4): `test_sim_smoke` ×1, ardından `test_sim_terrain_mountain` ×3, `test_sim_terrain_rough` ×3, `test_sim_mapping` ×3.
- Kabul: her koşu `PASSED`. Testlerin kendi eşikleri kullanılır; hiçbir eşik gevşetilmez.
- Yorum (eşik değil): süre ve gerçek zaman oranı, EXP_PERF_001'deki ekran kartlı kapsayıcıyla karşılaştırılır (eşleme 56 s, dağ ~215 s). Gazebo'nun NVIDIA kartta çizdiği `nvidia-smi` ile kontrol edilir.

## Ortam

- Experiment ID: EXP_PLATFORM_001
- Tarih: 2026-12-02
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Ana makine: HP Victus 15-fa2, Ubuntu 22.04.5, çekirdek 6.8.0-149, i7-13620H (16 iş parçacığı), 15 GB RAM + 16 GB takas, RTX 5060 Laptop (sürücü 595.112.07 open)
- Kod: dal `feature/platform-gpu-native-humble` `1fe0f1d` + `setup_native_humble.sh` düzeltmesi (6. adımda ROS setup dosyası `set -u` altında `AMENT_TRACE_SETUP_FILES` yüzünden düşüyordu)
- Kurulum: `setup_native_humble.sh` çıkışı 0. Paket kayması: 10 ROS paketi imajdan daha yeni yama derlemesinde (aynı sürüm numaraları, Kasım 2026 derlemeleri; yalnız `robot-localization` 3.5.4 → 3.5.5 ve `rmw-cyclonedds-cpp` 1.3.5 → 1.3.6 yama sürümü). Ayrıntı: `~/ika_native_setup_2302.log`
- Derleme: `colcon build --symlink-install`, 12/12 paket. Uyarı: kullanıcı alanındaki `numpy` 1.26.4 (adım 5, `numpy<2`) ile sistem SciPy'nin beklediği <1.25 arasında uyarı; hata değil
- Kurulum notu: ilk denemede DART derlemesi 16 paralel işle belleği bitirdi (takas yoktu, OOM VS Code'u kapattı). 16 GB `/swapfile` eklendi, derleme 6 çekirdekle yapıldı

## Sonuçlar

### Deneme 1 (2026-12-02 23:04–23:10): geçersiz, ortam hatası

- `test_sim_smoke` ×1: `FAILED (exit 124)` (zaman aşımı, 182 s). Seri durduruldu, dağ koşusu yarıda kesildi.
- Sebep test değil, ekran kartı: 22:50:35'te DART derlemesi belleği bitirdiğinde (takas yoktu) NVIDIA sürücüsü de düştü (`GSP unload failed at suspend`, `Xid 154 ... GPU Reset Required`). Sonrasında `nvidia-smi`: "Unable to determine the device handle for GPU0: Unknown Error". Gazebo ekran kartsız kaldı.
- Sürücü (595.112.07 open) bu açılışta yeniden başlatmadan yüklenmişti.
- Karar: deneme 1 sayılmaz. Aynı plan ve aynı ölçütle yeniden başlatmadan sonra baştan koşulur. Ölçüt değişmedi. Günlükler `~/ika_r18_runs/native1`.
- İzlenecek: Xid 154 bellek baskısı olmadan da tekrar ederse sebep, ekran kartının çalışırken uykuya geçmesi (runtime D3) olabilir. O zaman `NVreg_DynamicPowerManagement` ayarı ayrı bir deneyle ele alınır.

### Deneme 2 (2026-12-02 23:21–23:50, yeniden başlatma sonrası): 9/10, ölçüt karşılanmadı

Ekran kartı çalışıyor (Xid yok; Gazebo `--headless-rendering` NVIDIA'da). Aday `91864b7`. Günlükler `~/ika_r18_runs/native2`.

| Test | Sonuç | Süre (yerli) | EXP_PERF_001 ekran kartlı kapsayıcı | Ana ölçüler (ortalama / en kötü) | R18 C2 kapsayıcı (en kötü) |
|---|---|---|---|---|---|
| duman | 1/1 | 16 s | | | |
| dağ | 3/3 | 233 / 221 / 223 s | 214 / 216 s | zirve 0.26 / 0.39 m, dönüş 0.15 / 0.21 m, harita hatası 0.28 / 0.40 m | zirve 0.42 m |
| pürüz | 3/3 | 258 / 257 / 257 s | | şerit sonu 0.17 / 0.27 m, dönüş 0.30 / 0.47 m, harita hatası 0.75 / 1.03 m, geçilmez pay 0 | 0.43 / 0.46 / 1.33 m |
| eşleme | **2/3** | 61 / 60 / 61 s | 56 / 56 s | konum hatası 0.010 / 0.015 m, geri çağırma 0.965, kesinlik 0.999 | |

- Düşen koşu (eşleme 1): `test_4`, "/mapping/points is not updating live". Sürüş sonrası 3 sim-saniyede ≥2 harita yayını bekleniyor (yaklaşık 1 Hz); 1 geldi. Konum hatası 7 mm, harita doğru: düşen yalnız yayın sıklığı kontrolü.
- Aynı dakikalarda süreç örneklemesi: `map_projection.py` ~%125, `glim_ground_thinning.py` ~%530 (26 iş parçacığı), `lio_map_bridge.py` ~%140 işlemci. Yayını yapan `map_projection` zamanlayıcısının bu yük altında gecikmesi olası sebep (doğrulanmadı). EXP_PERF_002 bunu ölçüyor.
- Kapsayıcıdaki sonuçlarla parite: dağ ve pürüzün hata ölçüleri R18 C2 aralığında veya altında. Süreler ekran kartlı kapsayıcıya yakın (dağ +%5, eşleme +%8). Sim gerçek zaman oranıyla sınırlı, yerli kurulum hızı tek başına artırmıyor.
- Karar: ölçüt (her koşu `PASSED`) karşılanmadı. Eşik değişmez. Yük düzeltmesinden (EXP_PERF_002) sonra aynı planla deneme 3.

### Deneme 3 (2026-12-03, yük ve DDS düzeltmeleriyle): plan

Aynı plan, aynı ölçüt (her koşu `PASSED`; eşik gevşetilmez). Aday `39d661e`: EXP_NET_001 (8 MiB DDS alım tamponu, `net.core.rmem_max=8388608` bu makinede uygulandı) ve EXP_PERF_003 (`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`, `native_env.sh`). Her koşuda meşgul çekirdek-s de ölçülür (`perf_runs.sh`). Günlükler `~/ika_r18_runs/native3`.

### Deneme 3 (2026-12-03 08:14–08:41): 10/10, ölçüt karşılandı

| Test | Sonuç | Süre | Meşgul çekirdek-s (16 çekirdeğin %) | Ana ölçüler (her koşu) | Deneme 2 (aynı makine, düzeltmesiz) |
|---|---|---|---|---|---|
| duman | 1/1 | 23 s | 83 (%23) | | 1/1 |
| dağ | 3/3 | 219 / 220 / 219 s | 1560 / 1587 / 1557 (%46) | zirve 0.42 / 0.36 / 0.47 m, dönüş 0.20 / 0.05 / 0.24 m, en büyük harita hatası 0.29 / 0.25 / 0.30 m | 3/3, ~%75 (EXP_PERF_002 A) |
| pürüz | 3/3 | 262 / 259 / 256 s | 1867 / 1836 / 1825 (%46) | şerit sonu 0.38 / 0.03 / 0.26 m, dönüş 0.21 / 0.45 / 0.22 m, en büyük harita hatası 0.27 / 0.47 / 0.37 m, geçilmez pay 0 | 3/3 |
| eşleme | 3/3 | 63 / 63 / 63 s | 322 / 318 / 320 (%32) | konum hatası 0.003 / 0.010 / 0.009 m, kesinlik 0.997–0.998, geri çağırma 1.000 | **2/3** (`test_4`), ~%72 |

- Karar: ölçüt (her koşu `PASSED`) **karşılandı**. Yerli Ubuntu 22.04 + Humble kurulumu kapsayıcıyla aynı testleri geçiyor. Hata ölçüleri R18 C2 kapsayıcı aralığında (zirve en kötü 0.42 m'ye karşı 0.47 m; pürüz 0.43 / 0.46 / 1.33 m'ye karşı 0.38 / 0.45 / 0.47 m).
- Yük: EXP_PERF_001'deki ekran kartlı kapsayıcı dağda ~%55 idi. Yerli kurulum + EXP_PERF_003 ile %46, süreler aynı. Kalan yükün büyüğü Gazebo (`ruby`/fizik) ve GLIM.
- Deneme 2'deki `test_4` düşüşünün sebebi EXP_NET_001'de bulundu (DDS alım tamponu) ve düzeltildi. Günlükler `~/ika_r18_runs/native3`.

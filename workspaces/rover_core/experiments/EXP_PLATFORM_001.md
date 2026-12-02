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

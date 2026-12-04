# EXP_COLOR_003 — R17: sürüşte yarım küre renkli harita ve hareket düzeltmesi

## Deney Başlığı

EXP_COLOR_002'nin devamı. Kamera düzeni sim tankına takılır (`camera_rig`; varsayılan kapalı ve URDF bire bir aynı). Kanonik `ika_survey_field`'da test için doğrudan `/cmd_vel` ile yaklaşık 45 s sürülür: 4 m ileri, yerinde 180° dönüş, geri, 90° dönüş, ileri. Kayıt: LiDAR, kamera görüntüleri ve sim gerçek konumu. Renkli harita kayıttan sonra üretilir. Hareket düzeltmeli (`comp`) ve düzeltmesiz (`nocomp`) sonuçlar karşılaştırılır. `SIMULATION_ONLY`. Renk görünüştür, zemin güvenliği hakkında hiçbir şey söylemez.

## Hipotez (koşudan önce sabitlendi, 2026-12-04 16:45; sonra değişmez)

Koşu sayısı: düzen başına **1 sürüş** (B, A, C sırasıyla). Altyapı hatasında (hazır olmama, kayıt boş) bir kez yeniden koşulur ve kayda yazılır.

1. **Kayıt:** ≥ 80 tarama kullanılır. Her kamera ≥ 50 görüntü. Konumlarda tarama zamanını kapsayan boşluk yok (kullanılan tarama = kaydedilen tarama).
2. **Kapsama (`comp`):** sürülen yola 4 m içindeki LiDAR voksellerinin boyanan payı A ≥ %80, B ve C ≥ %65.
3. **Tutarlılık (`comp`):** yola yakın vokseller için taramalar arası renk yayılımı ortancası ≤ 15 (0–255).
4. **Hareket düzeltmesi zarar vermez:** yayılım ortancası `comp` ≤ `nocomp` + 0.5.
5. **Çökme yok:** simülasyon kameralarla açılır, kapanışta süreç kalmaz.

Yalnız yazılan değerler: görüntü–tarama zaman farkı, RTF, harita görüntüleri.

## Ortam

Gazebo

- Experiment ID: EXP_COLOR_003
- Tarih/saat: 2026-12-04 (gece)
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Git commit / branch: `feature/r17-camera-coverage`
- World/environment: `ika_survey_field` (kanonik), headless, `navigation:=false`, kamera düzeni `r17_rig_renders.py` (iğne deliği görüntüleri %50 boyut, balıkgözü yüzleri 512 px, 2 Hz)
- Komut: `r17_drive_run.sh OUT LAYOUT` (`chain30.sh`)
- Ön kayıttan sonra, koşudan önce yapılan düzeltmeler (eşikler değişmedi; açıklık için): sürüş deseni ve kayıt süresi duvar saati yerine **simülasyon saatiyle** ölçülür, çünkü RTF ~0.3'te duvar saatiyle 45 s yalnız ~15 s sim eder ve eşik 1 yapı gereği tutmazdı. Kayıt 45 sim-s. Voksel biriktirme vektörel hâle getirildi; yayılım, tarama başına voksel ortalamalarının taramalar arası standart sapmasıdır.

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1

## Sonuç

@@R@@

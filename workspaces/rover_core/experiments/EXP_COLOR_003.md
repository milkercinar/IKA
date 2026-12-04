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

### Deneme 1 — **geçmedi** (2026-12-04 16:48–16:55, `~/ika_r18_runs/r17/drive_*`, commit `5ba89bb`)

İlk başlatma (16:46) kaydedicinin LiDAR bulutunu okuyamaması yüzünden boşa gitti: Humble'daki `read_points_numpy` bütün alanların aynı türde olmasını istiyor. Ayrıştırma düzeltildi, sürüşler yeniden koşuldu. Altyapı hatasıdır, deneme sayılmadı.

| Düzen | Tarama (kayıt / kullanılan) | Kamera başına en az görüntü | Yola 4 m içinde boyanan | Yol çevresi yayılım: comp / nocomp | Bütün harita yayılım ortancası: comp / nocomp | p90: comp / nocomp |
|---|---|---|---|---|---|---|
| B (13 görüntü) | 90 / **89** | 90 | %95.6 | **22.7** / 23.6 | 1.8 / 7.8 | 26.8 / 48.7 |
| A (7) | 90 / **89** | 90 | %97.4 | 4.0 / 4.2 | 0.9 / 4.6 | 21.4 / 47.7 |
| C (12) | 90 / 90 | 90 | %96.9 | **27.2** / 27.2 | 1.3 / 1.3 | 28.0 / 28.0 |

Ölçütler:
- Ölçüt 1 A ve B'de düştü: ilk tarama ilk konum mesajından 0.024 s önce geldi ve yerleştirilemedi.
- Ölçüt 2 üç düzende tuttu.
- Ölçüt 3 B ve C'de düştü.
- Ölçüt 4 ve 5 tuttu.

Bulgular:
- **Hareket düzeltmesi işe yarıyor:** görüntü ile tarama arasında 0.2 s fark olan B ve A düzenlerinde bütün haritanın yayılım ortancası 7.8 → 1.8 ve 4.6 → 0.9'a, p90 değeri ~48 → 21–27'ye indi. C'de kamera ve tarama damgaları çakıştığı için iki mod aynı çıktı.
- **Yol çevresindeki yüksek yayılımın sebebi tankın kendisi.**
  - Yayılım uzaklığa göre: 0–2.5 m'de 25–30, 4–8 m'de 3, 8 m'den sonra 0.7.
  - Aşağı bakan balıkgözü yüzleri gövdeyi, paletleri, ön modülü ve tankın gölgesini görüyor. LiDAR gövdenin altını görmediği için gövdenin ardındaki zemin noktaları gövde rengini alıyor.
  - Gerçek tankta da olacak bir durum. A düzeninde (balıkgözü yok) aynı değer 4.0.
- **Keşif (sayılmaz), aynı B kaydı üzerinde:**
  - Zamana dayalı gövde maskesi (sürüş boyunca değişmeyen pikseller) ters çalıştı. Sim zemini tek renk olduğu için maskelendi; gövde dönüşlerde ışığı değiştirdiği için maskelenmedi.
  - URDF geometrisinden üretilen gövde maskesiyle (`bodymask.py`; aşağı yüzlerin %57'si, yan yüzlerin %27–28'i) yol çevresi yayılımı **22.7 → 4.8** oldu, boyanan pay %95.6'da kaldı.

### Deneme 2 (koşudan önce sabit, 2026-12-04 ~17:05)

Değişiklik (tek değişken, renk tarafı): renkli harita URDF'ten üretilen **gövde maskesiyle** yapılır (`r17_drive_map.py --body-mask`). Kameranın tankı gördüğü piksellere düşen noktalar o kameradan boyanmaz.

Altyapı düzeltmesi (renk ölçülerini etkilemez): kaydedici ilk konum mesajından önceki taramaları yazmaz.

Eşikler ve koşu sayısı deneme 1 ile aynı (yukarıdaki Hipotez 1–5; düzen başına 1 sürüş, B, A, C).

### Deneme 2 — **PASSED** (2026-12-04 17:08–17:15, `~/ika_r18_runs/r17/drive2_*`, commit `2277b0b` + `43f1926`)

| Düzen | Tarama (kayıt / kullanılan) | Kamera başına en az görüntü | Yola 4 m içinde boyanan | Yol çevresi yayılım: comp / nocomp | Bütün harita: comp / nocomp | p90: comp / nocomp |
|---|---|---|---|---|---|---|
| B | 90 / 90 | 89 | %95.5 | **4.8** / 5.0 | 0.9 / 3.5 | 18.1 / 41.0 |
| A | 90 / 90 | 90 | %96.3 | **4.3** / 4.6 | 1.2 / 5.2 | 20.7 / 47.7 |
| C | 90 / 90 | 89 | %94.2 | **4.1** / 4.3 | 0.8 / 3.3 | 17.9 / 41.7 |

- Ölçüt 1–5 üç düzende de tuttu.
- Gövde maskesinin kapladığı alan: balıkgözü aşağı yüzleri %57, yan yüzleri %27–28, A'nın aşağı halka kamerası %23. Köşe ve arka kameralarda %0.
- Hareket düzeltmesi bütün haritada yayılımı 3.3–5.2'den 0.8–1.2'ye, p90 değerini 41–48'den 18–21'e indiriyor.
- Gözlem: kayıtların başında `rover_vehicle` 1–3 kez "scan not fresh" ile sürüşü sıfırladı (kameralar açıkken LiDAR yaşı 0.3 s). Sürüş tamamlandı. Kameralı simde tazelik kilidinin bu davranışı ayrıca izlenmeli.
- Sim yapaylığı (bulgu): kanonik dünyadaki güneş ışığı (`sun`, konum 0 0 20) `gpu_lidar` tarafından geometri gibi görülüyor. Haritada başlangıcın 20 m üstünde 1.3 m'lik bir kare oluşuyor. Bütün sim LiDAR verisinde olabilir (GLIM haritası dahil). Seyrüseferi etkilemez. Düzeltme kanonik dünyada ayrı işte yapılmalı (`ika_survey_field.sdf`).
- Görseller: `drive2_*/map/view.png` (`r17_map_view.py`), renkli harita `comp_map.ply`.

Sonuç: sim tankında, kameralar araçla giderken yarım küre renkli 3B harita üretildi; hareket düzeltmesi ve gövde maskesi gerekli ve yeterli çıktı. Yalnız simülasyon; gerçek kamera, zamanlama ve ışık farkları ayrıca doğrulanmalı.

### Sonradan gözlem (keşif, eşiksiz; 2026-12-04 ~18:50): gövde maskesi dolgusu

- `drive2_*` kayıtları, yeni gövde maskesiyle (`bodymask`: dolu dörtgenler, arka yüz gizli) çevrimdışı yeniden boyandı (`map_quadmask`, yalnız `comp`).
- Eski maske, A'nın `ring_up` kamerasının 2 cm önündeki gövde parçasını seyrek noktalarla örtüyordu (%4.7; gerçekte %56). Parçanın rengi arkadaki noktalara bulaşıyordu.

| Düzen | p90 yayılma: eski → yeni | ortanca | yol yakını ortanca | boyanan (yol yakını) |
|---|---|---|---|---|
| A | 20.7 → **7.6** | 1.2 → 0.2 | 4.3 → 3.9 | %96.3 → %96.0 |
| B | 18.1 → **9.3** | 0.9 → 0.3 | 4.8 → 4.0 | %95.5 → %95.5 |
| C | 17.9 → **8.4** | 0.8 → 0.3 | 4.1 → 3.1 | %94.2 → %94.1 |

Deneme 2 eşikleri (yol yakını ortanca) yeni maskeyle de tutuyor. Bu, yeni bir deneme sonucu değil, gözlemdir. Ölçüt koşusu değildir.

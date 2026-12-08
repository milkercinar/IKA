# EXP_NAV_019 — Teşhis: çukur kenarında durma payı (`develop` tabanı)

## Deney Başlığı

2026-12-07 akşamı `test_sim_terrain_negative` serilerinde çukur mesafesi ön kayıtlı 0.92 m eşiğinin altına iki kez indi:
- dokulu dünya serisinde 0.90 m (EXP_COLOR_017);
- renk dalı tek başına, koşu 4'te 0.89 m, testin dikdörtgen izi çukura 32 örnek değdi.

Renk dalında testlerin gördüğü kod ve dünya `develop` ile aynı (kurulu dünya md5'i aynı, gezinme paketlerinde fark yok). Bu yüzden sınır durumu `develop`'un kendisinde olabilir.

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-07.
- Dayanak: "tamam sabaha kadar düzeltmelere devam et, durma benden haber bekleme".
- Mod: `SIMULATION_ONLY`.

## Bilinenler

**`d_in_pit` ayağı:**
- Hedef çukurun içinde, planlayıcı yol bulamaz.
- Araç bir önceki yolda RPP "collision ahead" ve harita kapısı "mapped hazard ahead" ile kenarda durur.
- Harita kapısı ileri yönde en az `min_forward_check_m` 0.5 m'yi denetler (`config/simulation/vehicle_model.yaml`, "placeholder").

**Geçmiş çukur mesafeleri:**
- `develop` serileri (`v04c`, `v04d`, `v05`, `m006dev`, yaklaşık 40 koşu): 0.96–1.34 m; iz örneği hep 0.
- İz değmesi yalnız adaylarda görüldü: EXP_NAV_016 (5 örnek, ön denetimler kapalı) ve 12-04 gece adayları.

**Pahlı iz:** gerçek pahlı burun köşesi `base_link`'ten 0.873 m (EXP_NAV_016). 0.89 m'de gerçek gövde girmez, test izi girer.

## Ön kayıt (2026-12-07 20:30, kalan veriden önce sabit)

- **Yalnız teşhis; aday yok, karar ölçütü yok.**
- **Veri:**
  - renk dalı tek başına regresyon serisi `~/ika_r18_runs/color017/reg_alone` (`b7ddc16`). Testlerin gördüğü kod `develop` ile aynı olduğu için `develop` tabanı sayılır.
  - geçmiş `develop` serileri.
- **Çıkarılacaklar:**
  1. Bu dizinin bütün testlerindeki sonuçlar (`develop` için ilk tek seri tam liste).
  2. Çukur ve hendek durma mesafesi dağılımı, bugün ve geçmiş.
  3. Bugün mesafeler neden daha düşük (makine yükü, denetim döngüsü gecikmesi "Control loop missed its desired rate")?
- **Sahip için karar seçenekleri** (Oğuzhan Elmas değiştirmez, güvenlik zincirine dokunur):
  - (a) `min_forward_check_m`'i 0.5'ten 0.6'ya çıkarmak: çukurda yaklaşık 0.1 m pay kazanılır. Ama 30° rampa yaklaşması (zaten aralıklı olarak 4.5 m sınırını aşıyor) ve dar geçişler kötüleşebilir.
  - (b) Testin iz örneğini pahlı gerçek izle saymak. Bu bir ölçüt gevşetmesidir, ancak sahip kararıyla olur.
  - (c) Durumu olduğu gibi bırakıp eşiği seri bazında yorumlamak. Önerilmez.

## Sonuç (2026-12-07 22:00)

**`develop` eşdeğeri tam dizi** (`color017/reg_alone`, `b7ddc16`; 20:02–21:57):

| Test | Sonuç |
|---|---|
| çukur ×5 | 4/5; çukur 1.20 / 1.04 / 0.96 / **0.89 (iz 32)** / 1.08 m, hendek 1.04 / 0.98 / 0.83 / 1.08 / 1.08 m |
| eğim ×5 | 4/5 (koşu 2: 30° etek hedefi `status 6`) |
| dağ ×5 | 4/5 (koşu 1: zirve `status 6`) |
| tarama ×3, konum ×3 | 3/3, 3/3 |
| hendek şeridi ×1 | düştü (`a_lane_end`, (7.76, 0.44)); geçmişte de sürekli |
| diğer tekliler | geçti |

- **Makine yükü farkı yok.** Denetim döngüsü kaçırma uyarıları her koşuda 2–11; `v05` serisiyle aynı düzey.
- **Bugünkü düşük çukur mesafeleri** 0.89 / 0.90 / 0.96 / 0.97 m, dört ayrı seride. Geçmiş `develop` en düşük değeri 0.96 m. Kuyruk büyük olasılıkla hep vardı; seri sayısı arttıkça görünüyor.
- **Yorum:** `develop` çukur kenarında `base_link`'i yaklaşık 0.9–1.3 m'de durduruyor. Testin dikdörtgen izi yaklaşık 0.9 m'nin altında değiyor, pahlı gerçek iz 0.873 m'ye kadar değmiyor. Pay dar.
- Karar sahibin: yukarıdaki (a), (b) ya da (c). Oğuzhan Elmas güvenlik zincirine dokunmadı.

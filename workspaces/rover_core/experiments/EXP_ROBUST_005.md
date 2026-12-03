# EXP_ROBUST_005 — Z4 kaygan şerit

## Deney Başlığı

MVP R18.5 ([ROBUSTNESS_AND_REALISTIC_GROUND.md](../../../docs/11_testing/ROBUSTNESS_AND_REALISTIC_GROUND.md)).

Parkur (dünya `rough_terrain_v0.6`, `courses.slippery_field`; yer tutucu):

- 14 × 6 m, 2 cm yüksekliğinde düz levha; kenarda 0.6 m geçiş, 1 cm gömük.
- Sürtünme μ 0.3; dünyanın geri kalanı 1.0. Çamur ya da ıslak çim yer tutucusu.
- Başlangıç `slippery_field` (137, 162).

Neyi zorlar:

- palet kayması;
- EKF'nin palet odometrisi hatası;
- köprünün kayma payı (güncelleme başına hız sınırı 0.02 m + 0.25 × yol).

## Hipotez

Koşudan önce sabit (2026-11-30; `test_sim_terrain_slippery.py`):

- a) Şerit sonuna ve b) başlangıca dönüş: `SUCCEEDED`, gerçek konumla hedefe ≤ 0.6 m.
- Şerit sonunda levha içinde gözlenen hücrelerin en çok %5'i geçilmez (levha düz).
- 10 koşu; R18 ölçütü ≥ 9 `PASSED`.

## Ortam

Gazebo

- Experiment ID: EXP_ROBUST_005
- Tarih/saat: 2026-11-30 –
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch: `feature/robustness-r18-1-multirun`
- Container image / config: `ika-r8` (ekransız)
- World/environment: `rough_terrain_v0.6`, başlangıç `slippery_field`.

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Simülasyon: Gazebo Fortress, ROS 2 Humble, GLIM 1.2.2, Nav2.

## Sonuçlar

Keşif (sayılmaz):

- Yavaş dünyada (`b681f62`, RTF 0.13): gidiş 0.54 m; dönüş 0.79 m (> 0.6, düştü), en büyük harita konum hatası 1.09 m. Köprü hızlı düzeltmeleri 2 s tutup 0.25–0.58 m sıçratıyordu.
- Hızlı dünyada (`68e9803`, düzeltme kaydırma açık, bekçi 2.5): gidiş 0.38 m, dönüş 0.30 m, en büyük harita konum hatası 0.55 m; geçti.

Sayılı koşular (2026-12-01 gece, `e8a94ce`; eşikler değişmedi): **10/10 `PASSED`**.

- Şerit sonu: ortalama 0.26 m, en kötü 0.52 m; dönüş: ortalama 0.43 m, en kötü 0.59 m (eşik 0.6).
- Levhada geçilmez pay 0; en büyük eğim 1.7°.
- En büyük harita konum hatası ortalama 0.77 m, en kötü 1.02 m: konum, açık seyrek şeritte GLIM sınırına dayanıyor (EXP_ROBUST_003). Dönüş payı eşiğe yakın; kayganlık değil konum doğruluğu sınırlıyor.

Sayılı C2 (`6a1509a`, ROS 1.5.0; 2026-12-01 16:02–16:54): **10/10 `PASSED`**.

- Şerit sonu: ortalama 0.20 m, en kötü 0.45 m (A: 0.26 / 0.52 m).
- Dönüş: ortalama 0.34 m, en kötü 0.49 m (A: 0.43 / 0.59 m); eşik payı arttı.
- En büyük harita konum hatası ortalama 0.70 m, en kötü 1.10 m (GNSS hizalanmadan önceki ilk 10 m).

## Yorum

## Karar

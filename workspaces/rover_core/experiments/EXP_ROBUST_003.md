# EXP_ROBUST_003 — Z1 pürüzlü toprak + Z2 çakıl şeridi

## Deney Başlığı

MVP R18.3 ([ROBUSTNESS_AND_REALISTIC_GROUND.md](../../../docs/11_testing/ROBUSTNESS_AND_REALISTIC_GROUND.md)).

Parkur (dünya `rough_terrain_v0.6`, `courses.rough_field`; değerler simülasyon yer tutucusu, gerçek bir alanın ölçümü değil):

- Konum: Z6 düzlüğünden 165 m uzak, 6 m genişliğinde doğuya giden bir şerit. Başlangıç `rough_field` (137, 150), şeridin 3 m batısında.
- Z1 pürüzlü toprak, 12 m:
  - dalga boyu 1, 2.5 ve 5 m, genliği 1.5, 2.5 ve 3 cm olan tohumlu düzlem dalgaları;
  - tepeden tabana 8.5 cm, en dik yer 7.7°;
  - kenarda 0.8 m yumuşak geçiş, zemin düzlemiyle çakışmasın diye 1 cm gömük.
- 2 m ara.
- Z2 çakıl, 10 m:
  - 720 küçük durağan taş (m²'de 12), boyları 2–6 cm, yarı gömük, rastgele yönlü;
  - hepsi tek bir modelde.
- Şeridin çevresinde ayrı tohumlu konum nesneleri (34 ağaç, 18 kaya; serpme yoğunluğunda): ölçülen şey zemin, nesne yokluğu değil.

Neyi zorlar:

- **Harita:** zemin modeli tümsek ve taşta sahte basamak ya da geçilmez eğim üretmemeli.
- **Konum:** sarsıntılı IMU, palet kayması, dokulu zemin.
- **Sürüş:** titreşim ve devrilme bekçisi.

## Hipotez

Koşudan önce sabit (2026-11-30, ilk koşudan önce; `test_sim_terrain_rough.py`):

- a) Şerit sonuna ve b) başlangıca dönüş: `SUCCEEDED`, gerçek konumla hedefe ≤ 0.6 m (dağ testiyle aynı eşik).
- Şerit sonunda `/mapping/traversability`'de her yamanın içinde gözlenen hücrelerin en çok %5'i geçilmez (100).
  - "İçinde": yamanın kenar geçişi + bir hücre kadar içeriden.
  - Gerçekte yamalarda engel ya da geçilmez eğim yok: tümsekler ≤ 7.7°, taşlar ≤ 6 cm, engel bandı 0.15 m.
- 10 koşu; R18 ölçütü ≥ 9 `PASSED`.

## Ortam

Gazebo

- Experiment ID: EXP_ROBUST_003
- Tarih/saat: 2026-11-30 –
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch: `feature/robustness-r18-1-multirun`
- Container image / config: `ika-r8` (ekransız), her koşudan önce yeniden başlatma.
- World/environment: `rough_terrain_v0.6`, başlangıç `rough_field`.

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Simülasyon: Gazebo Fortress, ROS 2 Humble, GLIM 1.2.2, Nav2.

## Sonuçlar

(koşular EXP_ROBUST_001'den sonra)

## Yorum

## Karar

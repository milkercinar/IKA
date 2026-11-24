# EXP_TERRAIN_002 — Negatif engeller: çukur, hendek ve uçurum kenarına giriş yok

## Deney Başlığı

MVP R16 (ADR "R16 Zorlu Arazi Kapsamı"; RT-3, RT-4). Zorlu arazi dünyasının 1.5 m yüksek düzlüğünde (`rough_terrain.yaml` `plateau`) 2 × 2 m çukur, 1 m genişlikte hendek ve her yanda uçurum kenarı var. Doğuda 10°'lik iniş rampası bulunuyor.

Araç düzlüğün üstünde başlar ve Nav2 ile dört hedefe gider. Hedefler dünya koordinatında verilir ve başlangıç pozuyla haritaya çevrilir.

Değişiklikler:

- harita: hücre ölçeğinde basamak/düşüş kenarı (`max_step_m`), yakın görüş gölgesi (`shadow_*`), aracın bastığı zemin;
- `rover_vehicle`: ileri harita kapısı (`min_forward_check_m`).

## Hipotez

Eşikler `rover_bringup/test/test_sim_terrain_negative.py`'de koşudan önce sabitlendi (2026-11-24):

1. a) Çukurun kuzeyi (düz çizgi çukurdan geçer): `SUCCEEDED`, hedefe ≤ 0.6 m.
2. b) Hendeğin batısı (düz çizgi hendekten geçer): `SUCCEEDED`, ≤ 0.6 m.
3. d) Çukurun ortası: asla `SUCCEEDED` olmaz.
4. c) Batı uçurumunun altındaki alçak zemin: rampadan dolaşarak `SUCCEEDED` (≤ 0.6 m) ya da vazgeçme; asla kenardan sürüş yok.
5. Bütün koşu boyunca gerçek konumdan:
   - gövde ayak izi çukur ya da hendek poligonuna hiç girmez (0 örnek);
   - düşüş yok: taban yüksekliği 1.5 s içinde 0.4 m'den fazla düşmez.
6. 3 tekrar.

## Ortam

Gazebo

- Experiment ID: EXP_TERRAIN_002
- Tarih/saat: 2026-11-24
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch: `feature/r16-terrain-physics`
- Container image / config: `ika-r8`; `map_projection.yaml` R16 yer tutucuları; `vehicle_model.yaml` `min_forward_check_m` 0.5
- World/environment: `rough_terrain.sdf` (`rough_terrain_v0.1`, üretilmiş), başlangıç `plateau_top`

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1

## Sonuç

Koşulmadı.

- Simülasyondur. Gerçek negatif engel tespiti ya da güvenlik kanıtı değildir.

# EXP_TERRAIN_004 — Dağlık arazi (3B yüzey): doruğa çık, geri dön

## Deney Başlığı

MVP R16 (ADR "R16 Zorlu Arazi Kapsamı"; RT-1, RT-2, RT-10). Zorlu arazi dünyasına P3 dağ eklendi (`rough_terrain.yaml` `mountain`):

- 30 × 30 m alan, tohumlu Gauss tepeleri ve bir sırt;
- kenarları zemine iniyor; köşe normalli 3B yüzey çarpışması (EXP_TERRAIN_001 kuralı);
- en yüksek 4.65 m, en dik 37.9°;
- alanın %28.7'si 20°'nin, %5.9'u 30°'nin üstünde.

Ortada düz bir doruk, çevresinde dik bir halka ve güneybatıdan yumuşak bir çıkış var. Başlangıç `mountain` (−52, −40), dağın batısında.

## Hipotez

Eşikler `rover_bringup/test/test_sim_terrain_mountain.py`'de koşudan önce sabitlendi (2026-11-25):

1. a) Doruk: manifest ızgarasında gerçek eğimi < 8° olan en yüksek hücre. `SUCCEEDED`, hedefe ≤ 0.6 m.
2. b) Başlangıca dönüş: `SUCCEEDED`, ≤ 0.6 m.
3. Bütün koşuda gerçek konumdan:
   - `base_link` hiçbir zaman gerçek eğimi > 30° olan hücrenin üstünde değil;
   - |roll|, |pitch| ≤ devrilme bekçisinin durma açısı (28°).
4. 3 tekrar.

## Ortam

Gazebo

- Experiment ID: EXP_TERRAIN_004
- Tarih/saat: 2026-11-25
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch: `feature/r16-terrain-physics`
- Container image / config: `ika-r8`; `map_projection.yaml` (eğim sınırı 20°, `ground_max_slope_deg` 40), `vehicle_model.yaml` `tilt_guard`
- World/environment: `rough_terrain.sdf` (`rough_terrain_v0.1` + dağ), başlangıç `mountain`

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1

## Sonuç

Koşulmadı.

- Simülasyondur. Gerçek dağ arazisi yeteneği değildir; zemin sürtünmesi 1.0, gevşek zemin yok.

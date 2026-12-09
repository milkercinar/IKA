# EXP_NAV_041: Tehlike yaklaşma senaryoları (çukur ortası doğudan, hendek ucu güneyden) — `develop` taban ölçümü

## Deney Başlığı

**Neden:**
- Sahip 19:23'te onayladı: "çukur ortası yaklaşma ve hendek köşesi senaryolarını regresyona ekle" (sıra madde 4).
- EXP_NAV_040'ta hendek 0.76 m'ye indi (eşik 0.81). Neden: hendek ucu sığ açıyla görülüyor, uç ~0.4–0.6 m geçilebilir görünüyor.
- Bu test o köşeyi doğrudan ölçer. Önce `develop`'un bugünkü davranışı ölçülür, sonra düzeltme adayı aynı testle sınanır.

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-10. Mod `SIMULATION_ONLY`. Kontrat değişmez.

## Değişiklik

- Yalnız yeni test: `feature/hazard-approach-test-2` `8649a0e` = `develop` `fe16871` + `test_sim_terrain_hazard_approach.py` (+ CMake kaydı, kabul betiği zaman aşımı). Çalışan kodda fark yok.
- Hedefler (dünya çerçevesi):
  - `e_ramp_top` (−22.5, −4.0) ulaşılır;
  - `p_pit_centre_from_east` (−27, 2) ulaşılmaz;
  - `s_south_of_pit` (−28.2, −2.4) ulaşılır;
  - `t_round_trench_end` (−36.5, 2.5) ulaşılır.

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

**Ölçüm:** `test_sim_terrain_hazard_approach` ×5, her koşuda katman kaydı (`MAP_PROJECTION_DEBUG_DIR`).

Kayda geçenler: koşu sonucu, hedef durumları, gerçek konumdan çukura ve hendeğe en yakın `base_link` mesafesi, düşme, ayak izi.

**Karar kuralı:**
- 5/5 geçerse test olduğu gibi `develop`'a ve standart regresyon listesine girer (çukur ×5'in yanında ×3, ≥ 3/3).
- Bir eşik düşerse:
  - Test yine `develop`'a girer. Kabul listesine "yalnız adla koşulur, bugün düşüyor" notuyla girer (kaçış parkuru emsali).
  - Hendek ucu düzeltme adayının (EXP_NAV_042) ölçütü olur. Aday bu testi ×5'te 5/5 geçmeli, standart regresyon da geçmeli.
- Bu deney bir adayı almaz ya da reddetmez. Yalnız tabanı ölçer.

## Ortam

- Zincir `~/ika_r18_runs/nav041/chain.sh 8649a0e`, `IKA-wt-approach`. Teşhis bataryası (`~/ika_r18_runs/diagwedge`) bittikten sonra başlar. Bir anda tek Gazebo.

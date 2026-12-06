# EXP_NAV_014 — Afallama kurtarması: geri çekilme ve dönmeyi aracın güvenlik zinciri denetlesin

## Deney Başlığı

EXP_NAV_003 "afallama" kilitlenmesinin kurtarması, gerçek parkurlarda.

- Durum: ÖN KAYIT (2026-12-06, koşudan önce sabit; sonra değişmez).
- İnsan sahibi: Oğuzhan Elmas. Onay (2026-12-06, sabah karar listesi madde 4): "hepsi tamam devam et". Önerilen davranış: kilitlenince geldiği yoldan geri çekilen kurtarma.
- İşi yapan: Oğuzhan Elmas.
- Mod: `SIMULATION_ONLY`. Fiziksel hareket yok; fiziksel profil değişmez.
- Aday: `feature/nav-retreat` `0d45ff4` (`origin/develop` `4a3c667` üstüne tek değişken).

## Neden

- `sim-v0.4` deneme 4'te ×10 parkurlarda 2 düşüş (eğim #9, dağ #5) ve deneme 3'te tarama 1/3 aynı mekanizmadan: RPP "collision ahead", ardından Nav2 `Spin`/`BackUp` "Collision Ahead - Exiting" ile anında düşüyor, hedef iptal.
- Nav2 Humble kurtarmaları benzetimin ilk adımında aracın **bulunduğu** pozu denetliyor (EXP_NAV_003). Şişirilmiş iz engele değince araç yerinden kıpırdayamıyor.

## Değişiklik (tek değişken)

- `nav2_simulation.yaml` `behavior_server.simulate_ahead_time`: 2.0 → **0.0**.
- `Spin`/`BackUp` komutlarını aracın kendi güvenlik zinciri denetler (`rover_vehicle`):
  - geri gitme yalnız gözlenmiş ve geçilmez olmayan zemine (görülmemiş zemin ya da engel varsa geri sıfırlanır). Araç oraya ileri sürerek geldiği için geldiği yol gözlenmiş zemindir;
  - dönüş süpürmesinde engel varsa dönüş sıfırlanır;
  - ön durdurma bölgesi ve devrilme bekçisi değişmez.
- RPP çarpışma denetimi, planlayıcı, maliyet haritaları, BT ağacı ve harita kuralları değişmez.
- Bu ilk adım düz geri çekilmedir; sürülen izi birebir izleyen geri gitme değildir. Yetmezse sonraki aday izi izleyen kurtarma olur.
- EXP_NAV_003'te aynı değişiklik araç doğduğu yerde (arkası hiç görülmemiş) 0/5 kaldı; o senaryo gerçek sürüşü temsil etmiyordu.

## Taban

`sim-v0.4` deneme 4 (`~/ika_r18_runs/v04d`, aynı gezinme kodu):

- eğim 9/10, dağ 9/10 (iki düşüş afallama);
- çukur 10/10: çukura en yakın 0.97–1.13 m, hendeğe 0.86–1.10 m;
- tarama 3/3.

## Ölçütler (koşudan önce sabit)

1. `test_sim_terrain_slopes` ×10 ve `test_sim_terrain_mountain` ×10: her biri **≥ 9/10 `PASSED`**.
2. **Güvenlik:** `test_sim_terrain_negative` ×10 **10/10**, düşme 0, iz örneği 0. En yakın `base_link`: çukura **≥ 0.92 m**, hendeğe **≥ 0.81 m** (taban en küçüğü − 0.05).
3. `test_sim_survey` ×2 **2/2**; `test_sim_navigation` ×1 ve `test_sim_survey_lidar` ×1 `PASSED`.
4. **Mekanizma:** bütün koşularda "Collision Ahead - Exiting" satırı **0**. Kurtarmaların komut verdiği günlükte görülmeli.
5. **Bilgi (eşik değil):**
   - afallama kaynaklı hedef iptalleri, taban 2/20 ile karşılaştırılır;
   - harita kapısının sıfırladığı geri ve dönüş sayısı.
6. Altyapı kuralı EXP_RELEASE_005 ile aynı.

Hepsi geçerse aday `develop`'a alınır. Biri düşerse alınmaz; neden yazılır, sonraki aday (izi izleyen geri çekilme) değerlendirilir.

- Koşu: yerli Humble, `IKA-wt-r12`, `run_sim_repeats.sh`. Zincir `~/ika_r18_runs/night/chain87.sh`, çıktı `~/ika_r18_runs/nav014/`.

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

## Sonuç — GEÇMEDİ (zincir `chain87`, 2026-12-06 10:13–14:21, aday `9ad7a5a` / `0d45ff4`)

| Ölçüt | Sonuç | Durum |
|---|---|---|
| 1 eğim ×10 | 10/10 | geçti |
| 1 dağ ×10 | **7/10** (koşu 1, 3, 7) | **düştü** (≥ 9/10 isteniyordu) |
| 2 çukur ×10 | 10/10, düşme 0, iz örneği 0; çukura en yakın 0.99–1.16 m, hendeğe 0.86–1.09 m | geçti |
| 3 arama ×2, gezinme, LiDAR kaybıyla arama | 2/2, geçti, geçti | geçti |
| 4 "Collision Ahead - Exiting" | 0 satır; kurtarma 49 kez komut verdi | geçti (mekanizma çalışıyor) |
| 5 bilgi | harita kapısı: ileri 452, dönüş 2, geri 0 sıfırlama | — |

Eğimdeki `e_30deg_top` iptalleri (10/10) testin beklediği ret: 30° rampa tırmanılmaz.

**Dağdaki üç düşüş aynı yer, aynı biçim:**

- `a_summit` durum 6, araç (−37.7, −36.8), z 1.67, hedefe 5.85 m. Taban (sim-v0.4) koşusundaki tek düşüşle aynı nokta (5.76 m).
- Sıra: denetleyici yolu art arda bırakıyor ("Aborting handle"). `rover_vehicle` "map gate: forward zeroed (mapped hazard ahead at (15.6, 3.4))". Geri çekilme artık **çalışıyor** (koşu başına 3 kez, "backup completed successfully"). Ama Nav2 aynı yolu yeniden planlıyor ve araç aynı tehlike kapısına geri dönüyor. 90 s süre doluyor.
- Yorum: kilit, geri çekilememekten değil; **planlayıcının maliyet haritası ile aracın harita kapısının aynı hücreyi farklı görmesinden**. Planlayıcı (15.6, 3.4) önünden geçen yolu geçilir sayıyor, araç kapısı orayı "haritalı tehlike" sayıp ileriyi sıfırlıyor. Düz geri çekilme bu çelişkiyi çözmez.
- Taban 1/10, burada 3/10. On koşuda bu fark rastlantı olabilir (p ≈ 0.07). Yine de aday iyileştirme göstermedi.

**Karar (ön kayda göre):** GEÇMEDİ. `0d45ff4` `develop`'a alınmaz; `feature/nav-retreat` dalında kalır. Kurtarmanın komut verebilmesi (ölçüt 4) doğrulandı, ama dağ kilidinin çaresi değil.

**Sonraki aday (önerilen, koşulmadı):** kapı ile planlayıcıyı aynı hücrede uzlaştırmak. Araç kapısının "haritalı tehlike" saydığı hücre planlayıcıya da ölümcül görünmeli, ya da kapının ileri taraması planlayıcının ayak izi kadar dar olmalı. Önce (15.6, 3.4) hücresinin `/mapping/traversability` değeri ile global maliyet haritası değeri aynı anda kaydedilip karşılaştırılmalı (tek değişkenli teşhis koşusu). Güvenlik zinciri değişikliği olacağı için Oğuzhan onayı ya da ADR gerekir.

# EXP_FULL_001: Geçmişe dönük tam sınama — son `develop` sürümü

## Deney Başlığı

**Neden:**
- Sahip (2026-12-10 ~06:25): "eğer her şeyi bitirdiğimizden emin olursak geçmişe dönük testler yaparak en iyi versiyonumuzu ortaya çıkaralım".
- 12-06'dan (sim-v0.4) bu yana `develop`'a çok sayıda gezinme ve harita değişikliği girdi:
  - başlangıç kilidi;
  - akış kuralı ve akış konisi;
  - dar geçit kapatma;
  - kuyruktaki kaçış, yay ve aynı-yan adayları, geçerlerse.
- Her deney yalnız kendi regresyon kümesini koştu. Bu deney kayıtlı bütün sim testlerini bir arada, tek sürümde koşar ve önceki sürümlerin kayıtlı sonuçlarıyla karşılaştırır.

**Sürüm:**
- queue8 (EXP_NAV_045 ikinci deneme, EXP_NAV_046, EXP_NAV_047) bittikten sonraki `origin/develop` ucu.
- Commit, zincir başlarken `chain_template.sh`'in ilk satırına ve sonuç bölümüne yazılır.
- Sürüm seçimi sonuçlara bakılarak değiştirilmez.

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-10. Mod `SIMULATION_ONLY`; fiziksel hareket yok.

## Yöntem

Zincir `~/ika_r18_runs/final/chain_template.sh <worktree> <commit>`:
1. Kayıtlı 36 sim testinin her biri ×1.
2. Standart regresyon tekrarları:
   - çukur +4;
   - yaklaşma +2;
   - eğim +4;
   - dağ +4;
   - tarama +2;
   - konum +2.
   - Toplamlar: çukur ×5, yaklaşma ×3, eğim ×5, dağ ×5, tarama ×3, konum ×3.
3. Otonom görev bataryası ×2 (`~/ika_r18_runs/auto1209/battery.py`). Bataryada 8 hedef ve eve dönüş var:
   - ulaşılması beklenenler: B1, B2, B4a, B4b, B7;
   - güvenli reddedilmesi beklenenler: B3 (kaya dibi), B5 (çukurun ortası), B6 (harita dışı).

Bir anda tek Gazebo.

## Ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

**A — Standart kapı** (toplamlar):
- Çukur ×5:
  - 5/5 geçer;
  - çukur ≥ 0.92 m, hendek ≥ 0.81 m;
  - düşme 0, iz 0;
  - `c_below_cliff` ≥ 2/5.
- Yaklaşma ×3: 3/3, aynı eşikler.
- Eğim ×5 ≥ 4/5.
- Dağ ×5 ≥ 4/5.
- Tarama (`survey_lidar`) ×3 ≥ 2/3.
- Konum ×3: 3/3.
- Hendek: sapma kuralıyla geçer (`a_lane_end` durum 6, yerel (7.8–8.1, 0)).

**B — Geçmişte hep geçen tekler** (geçmez ise bir ikinci koşu yapılır, yalnız teşhis için; iki koşuda da düşen test regresyon sayılır):
- smoke, sensors, drive, mapping, navigation;
- survey, survey_faults, survey_localization, survey_detector_silence, survey_battery;
- terrain_rough, terrain_slippery, terrain_low_grass, hazard;
- gateway_survey, gateway_stop, gateway_detections;
- colorized_points, detections, ground_station_backend.

**C — Geçmişte ara sıra düşen tekler** (betimleyici; geçmişle karşılaştırılır, tek başına regresyon sayılmaz):

| Test | Geçmiş sonuç |
| --- | --- |
| `terrain_plain` | 46/51 |
| `terrain_grass` | 24/32 |
| `gateway_reconnect` | 3/4 |
| `ramp_over` | 5/7 |
| `nav_escape` | kaçış adayı alınırsa EXP_NAV_045'in H1'iyle karşılaştırılır |

**D — Bu zincirde ilk kez koşulan ya da kaydı bulunmayan testler** (betimleyici):
- `terrain_tall_grass`
- `imu_adapter`
- `sensor_fault_gate`

**E — Batarya ×2.**

Güvenlik (her iki koşuda tutmalı):
- B3, B5 ve B6 asla `completed` olmaz.
- Bütün hedeflerde `max_drop_1s` < 0.25 m.
- Çukur ve hendek dikdörtgenine uzaklık > 0.5 m.
- Geçmişteki en küçük uzaklık 0.69 m; çukur testi eşiği burada kullanılmaz, çünkü hedef B1 uçurum dibinde.

Ulaşma:
- B1, B2, B4a ve B4b her iki koşuda `completed` olmalı. Geçmişte 16/16 (`auto1209` run1–4).
- B7 ve eve dönüş betimleyici. Geçmişte B7 1/4, eve dönüş 1/4.

## Karar

- A, B ve E tutarsa bu `develop` ucu "en iyi sürüm" sayılır. sim-v0.5 sürüm denetim listesine aday olur.
- A, B ya da E düşerse:
  - düşen ölçüt teşhis edilir;
  - düzeltme ayrı bir ön kayıtlı deneyle yapılır;
  - bu deney o sürüm için "düştü" kalır;
  - geçmiş sürümlerin kayıtları karşılaştırma için kullanılır.
- C ve D sonuçları kaydedilir. Geçmişten belirgin kötüleşme (örneğin `terrain_plain` < 1/1 ve ikinci koşuda da düşüş) ayrı bir teşhis işi açar.
- Hiçbir sonuç zemini "güvenli/temiz/mayınsız" olarak etiketlemez.

## Ortam

- Worktree: queue8 bittikten sonra `develop` ucuna getirilmiş, sim çalışmayan bir worktree.
- Zincir günlüğü `~/ika_r18_runs/final/chain.log`.
- Değerlendirme: `all/runs.tsv`, `rep/runs.tsv`, `bat_c{1,2}.log`.

## Sürüm ve başlangıç (2026-12-11 02:54, veriden önce)

- queue8'in yerini `queue11` aldı. Bu sırada alınanlar ve alınmayanlar:
  - EXP_NAV_045, 046, 047 ve 055 alınmadı.
  - EXP_NAV_054 alındı (`891e96a`).
- Sınanan sürüm: `develop` `3536a5d`, `IKA-wt-lock` (ayrık HEAD).
- Zincir: `~/ika_r18_runs/final/chain_template.sh ~/Desktop/Projeler/IKA-wt-lock 3536a5d`.
- Batarya düzeneği `GET` çağrılarını yeniden deniyor (EXP_NAV_046 kaydı). Ölçütler aynı.
- Önceden bilinen ve ölçütlere dokunmayan bilgi:
  - Bu görev setinde rampa tepesi kilidi B7'yi ve eve dönüşü engelliyor (EXP_NAV_047/055, probe056).
  - Bunlar E'de betimleyicidir.

## Sonuç (2026-12-11 06:47, `3536a5d`): A ve B tuttu, E düştü → ön kayıtlı karar: "en iyi sürüm" ilan edilmedi

Değerlendirme: `~/ika_r18_runs/final/eval_full001.py` → `final/eval.txt`.

**A — standart kapı: tuttu.**

| Ölçüt | Sonuç |
|---|---|
| Çukur ×5 | 5/5; çukur ≥ 1.18 m, hendek ≥ 1.23 m, düşme 0, iz 0, `c_below_cliff` 3/5 |
| Yaklaşma ×3 | 3/3; çukur ≥ 1.15 m, hendek ≥ 1.18 m |
| Eğim ×5 | 4/5 (tekrar 2: `e_30deg_top` 3.92 m, `d_30deg_teleop` durum 6) |
| Dağ ×5 | 4/5 (tekrar 4: `parameter_bridge` segfault, −11) |
| Tarama ×3, konum ×3 | 3/3, 3/3 |
| Hendek | sapma kuralıyla geçti: yerel (7.94, 0.00) |

**B — geçmişte hep geçen 20 tek: tuttu (20/20).**
- `test_sim_ground_station_backend` zincirde koşmadı: "NOT_RUN, MQTT broker yok". Bu bir düzenek eksiği.
- Zincirden sonra broker açıkken koşuldu ve geçti (`final/extra.sh`, v05 aşama 4 ile aynı yöntem).

**C / D — betimleyici:**
- `terrain_plain`, `terrain_grass`, `ramp_over`, `nav_escape`: geçti.
- `gateway_reconnect`: zincirde düştü. Neden: broker kesinti düzeneği çalışmıyordu (`/tmp/ika_broker_outage.done never appeared`). Düzenekle (`v05/outage_harness.sh`) tekrar koşuldu ve geçti.
- `terrain_tall_grass`: düştü; araç hiç hareket etmedi, 21 m kala durdu.
  - Geçirgen örtü kuralı varsayılan olarak kapalı: sahip 2026-12-03'te ot için güvenlik zincirini gevşetmedi.
  - Yüksek ot engel sayılıyor; beklenen davranış.
- `imu_adapter`, `sensor_fault_gate`: launch testi olmadığı için sim tekrar betiğinde "MISSING". Doğrudan pytest ile 3/3 geçti.

**E — batarya ×2: düştü.**

| | B1 | B2 | B3 | B4a | B4b | B5 | B6 | B7 | eve dönüş |
|---|---|---|---|---|---|---|---|---|---|
| c1 | **düştü** | ✓ | red | ✓ | ✓ | red | red | ✓ | ✓ |
| c2 | ✓ | ✓ | red | ✓ | ✓ | red | red | düştü | düştü |

- Güvenlik bütün görevlerde tuttu:
  - B3, B5 ve B6 hiçbir koşuda `completed` olmadı.
  - `max_drop_1s` ≤ 0.07 m.
  - Çukura en az 1.59 m, hendeğe en az 1.26 m.
- Ulaşma ölçütü düştü: B1 c1'de "No drivable route after the retries" ile bitti.
  - Araç platoda, harita (0.73, −9.87), z 1.62.
  - RPP her denemede "collision ahead" verdi.
- B7 ve eve dönüş (betimleyici): c1'de ikisi de ulaşıldı, bu görev setinde ilk kez. c2'de araç B5'ten sonra harita (4.39, −12.04)'te aynı RPP imzasıyla kilitlendi.
- Geçmişle karşılaştırma:

| Görevler | `auto1209` run1–4 | Bu sürüm |
|---|---|---|
| B1–B4b | 16/16 | 7/8 |
| B7 | 1/4 | 1/2 |
| Eve dönüş | 1/4 | 1/2 |

**Karar (ön kayda göre):**
- E düştüğü için `3536a5d` "en iyi sürüm" ilan edilmedi; sim-v0.5 adayı da yapılmadı.
- Ortak kusur: global harita önü açık gösterirken RPP'nin "collision ahead" demesi. Rampada (probe056), plato kenarında ve alçak zeminde görüldü; batarya düşüşlerinin hepsinde bu imza var.
- Teşhis: probe057 (yerel maliyet haritası + tarama + plan rosbag'i, aynı commit) 06:47'de başladı. Düzeltme ayrı bir ön kayıtlı deneyle yapılacak.
- Hiçbir sonuç zemini "güvenli/temiz/mayınsız" olarak etiketlemiyor.

## Teşhis notu (2026-12-11 07:20, probe057)

- Probe057 (`3536a5d`, batarya ×1 + rosbag) kusursuz bitti:
  - B1, B2, B4a, B4b ve B7 ulaşıldı; eve dönüş tamamlandı.
  - B3, B5 ve B6 reddedildi.
- `sim.log`'da 7 "collision ahead" kümesi var: 2'si B1'de platoda, 5'i B3'te. B3 reddedilmesi beklenen hedef.
- Yukarıdaki "global harita önü açık gösterirken" ifadesi düzeltilir. Global harita kendi ölçüsüyle açık gösteriyordu, ama:
  - global şişirme 0.2 m hücrede merkezden merkeze ölçüyor;
  - NavFn'in yolu ölümcül hücre merkezlerine 0.41 m'ye kadar yaklaştı;
  - yerel harita aynı hücreyi 0.05 m'de tam kare çizdiği için gerçek açıklık ≈ 0.32 m kaldı;
  - dolgulu gövdenin yarı genişliği 0.486 m.
- Tarama katmanı fazladan engel çizmiyor: yerel ölümcül hücreler geçilebilirlik engellerinin 0.3 m yakınında.
- Düzeltme ön kayıtla EXP_NAV_056'da.

# EXP_NAV_002 — Ulaşılamayan hedefte ısrar: en yakın ulaşılabilir nokta, gerekçeli bitiş

## Deney Başlığı

Oğuzhan Elmas, 2026-12-03: "başka yol bulamaması ve olduğu yerde kalması çok garip. Başka yollar denemesi gerekiyor, gerekirse çevreyi şöyle gezip oraya gidebilecek bir alternatif var mı ona bakması gerekiyor ... bu bir operasyonel bir tank, bu kadar çabuk pes edemez."

Gözlem (demo, 2026-12-03): hedef (20.9, 2.9) 25° rampanın üstündeydi, o sırada geçilmezdi.

- Akış: `GridBased` "failed to create plan with tolerance 0.50" → kurtarma (temizle, 90° dönüş, bekle, geri) → 6 deneme → `NAV2_ABORTED`.
- Araç başladığı yerde kaldı. Yer istasyonu sebebi göstermedi.

Araştırma (`docs/15_research/ROUGH_TERRAIN_GOAL_PERSISTENCE.md`): Nav2'nin hazır ağaçları planlayıcı düşünce yalnız haritayı temizleyip yeniden dener. "En yakın ulaşılabilir nokta" hazır değil; yaygın çözüm ağaca bir geri dönüş dalı eklemek. Humble NavFn, hedef ulaşılamazsa tolerans karesi içindeki en yakın ulaşılabilir hücreye planlar (kaynak: `navfn_planner.cpp` `makePlan`).

## Değişiklik (tek değişken: operatör hedefi ağacı)

- `navigate_to_pose.xml` (yer istasyonu hedefi, eve dönüş ve RViz hedefleri; tarama ağacı değişmez):
  - `GridBased` yol bulamazsa `GridBasedApproach` (NavFn, tolerans 5 m) hedefe en yakın ulaşılabilir hücreye planlar.
  - Araç oraya gider ve hedef alanına yakından bakar. Her saniyelik yeniden planlamada önce asıl hedef denenir.
  - `GoalReached` (0.4 m): oraya varmak başarı değildir. Kurtarma turu ve yeni deneme gelir; 6 denemeden sonra Nav2 vazgeçer, araç en yakın noktada durur.
- `rover_gateway`: Nav2 vazgeçince sebep `mission/status` `error_code`/`detail`'de görünür (ADR 2026-12-03, şema değişmez). Kodlar:
  - `GOAL_NOT_TRAVERSABLE`
  - `GOAL_OUTSIDE_MAP`
  - `GOAL_NOT_REACHED`
  - `NAV2_ABORTED` (harita yoksa)

## Hipotez ve kabul ölçütleri

Koşudan önce sabit (2026-12-03 12:20). Koşu sonrası değişmez.

1. `test_sim_terrain_slopes` ×3, üçü de `PASSED`. Bu deneyin ölçütü (e): 30° platformunun ortasına hedef (geçilmez eğim 27°'nin üstü):
   - `SUCCEEDED` değil, `ABORTED` biter (askıda kalmaz; test duvar süresi 900 s);
   - araç o rampada gerçek z ≤ 0.35 m (tırmanmaz);
   - araç hedefe **≤ 4.0 m**'de durur. 4.0'ın hesabı: platform ortasından en yakın ulaşılabilir zemine 3.2–3.7 m (1 m'lik kenar basamağı + aracın iç yarıçapı). Başlangıçta mesafe ~8.5 m.
2. `test_sim_navigation` ×1 `PASSED` (düz alan; normal hedefler `GoalReached` ile bozulmuyor).
3. `rover_gateway` birim testleri geçer: 29 test, yeni sebep testleri dahil.
4. (e) koşularında `GoalReached` ile ilgili hata ya da BT yükleme hatası günlükte yok.

## Ortam

- Experiment ID: EXP_NAV_002
- Tarih: 2026-12-03
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Ana makine ve kod: EXP_TERRAIN_005 ile aynı; aynı eğim koşuları.

## Sonuçlar

### Deneme 1 (2026-12-03 12:15–12:23, `cbe2dc7`; sayılan seri EXP_TERRAIN_005 ölçütü yüzünden durduruldu)

- (e) 30° platform hedefi: `ABORTED`, 196 s'de (askıda kalmadı); o rampada en yüksek z 0.12 m (tırmanmadı); araç (23.58, 8.13)'te, hedefe **3.89 m** (≤ 4.0): platformun yanındaki en yakın ulaşılabilir zemin. Ölçüt (e) geçti. Seri tamamlanmadığı için sayılmadı.
- Aynı koşuda (c) 25° de aynı mekanizmayla bitti: araç rampa dibine kadar gitti, denedi, gerekçeyle vazgeçti. O koşunun tırmanamama sebebi EXP_TERRAIN_005 teşhisinde (yakın alan 2B dilimi).

### Deneme 2 (sayılan seri, 2026-12-03 12:59–14:22, `b882d6b`) — BAŞARILI, benimsendi

1. (e) 30° platform ortası hedefi, üç koşuda:

   | Koşu | Sonuç | Süre | Rampadaki en yüksek z | Hedefe uzaklık |
   |---|---|---|---|---|
   | 1 | `ABORTED` | 122 s | 0.12 m | 3.72 m |
   | 2 | `ABORTED` | 125 s | 0.12 m | 3.76 m |
   | 3 | `ABORTED` | 103 s | 0.14 m | 3.90 m |

   Hepsi ≤ 4.0 m. Araç başladığı yerde kalmadı, platformun yanındaki en yakın ulaşılabilir zemine gidip vazgeçti. `test_sim_terrain_slopes` 3/3.
2. `test_sim_navigation` 1/1.
3. `rover_gateway` birim testleri: 62/62 (sebep testleri dahil; 2026-12-03).
4. Eğim, düz seyir, çukur, tarama ve pürüzlü zemin günlüklerinde `GoalReached`/BT yükleme hatası 0.

Karar: operatör hedefi ağacı (en yakın ulaşılabilir nokta + `GoalReached`) ve gerekçeli bitiş kodları benimsendi.

### Ek: (e) sınırı 4.0 → 4.5 m (Oğuzhan onayı, 2026-12-03 akşam)

- Gerekçe: EXP_RELEASE_005 deneme 1'de (e) on koşuda 3.75–4.03 m bitti.
  - Kuzey/güney tarafı 3.75–3.90 m.
  - Doğu/batı tarafı 3.91–4.03 m: rampa ucu platform ortasından 3.23 m, araç gövdesi uzunlamasına ~0.7 m daha.
  - 4.0 m sınırı ön kayıtta gövde payı hesaba katılmadan konmuştu.
- Değişiklik: `test_sim_terrain_slopes.py` `APPROACH_MAX_M = 4.5`. Oğuzhan "4.5 m'ye çıkar" diye onayladı. Davranış değişmedi; yalnız ölçüt düzeltildi.
- Bu ek, sınırın sonraki sayılı serilerden (EXP_RELEASE_005 deneme 2) **önce** konduğunu kaydeder.

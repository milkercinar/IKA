# EXP_ROBUST_004 — Z3 ot şeridi (önce keşif, sonra sayılı)

## Deney Başlığı

MVP R18.4 ([ROBUSTNESS_AND_REALISTIC_GROUND.md](../../../docs/11_testing/ROBUSTNESS_AND_REALISTIC_GROUND.md)).

Parkur (dünya `rough_terrain_v0.6`, `courses.grass_field`; yer tutucu):

- 14 × 6 m şerit; başlangıç `grass_field` (137, 138).
- Ot: m²'de 3 demet, demette 8 ince sap (yarıçap 6 mm), 0.10–0.40 m.
- Yalnız görsel, çarpışmasız: LiDAR görür, palet içinden geçer.
- Sınır: Gazebo otu eğemez ya da ayıramaz; yalnız gözenekli bir örtünün LiDAR dönüşlerine yaklaşır.

Mayın kuralı: ot belirti gizleyebilir. Otun altındaki "belirti yok" zemin asla "güvenli / temiz / mayınsız" değildir.

## Hipotez

İki aşama:

1. **Keşif koşuları (sayılmaz, eşik yok).** Bugünkü harita ve planlayıcının otla ne yaptığını görmek:
   - otu engel mi sayıyor;
   - içinden mi, çevresinden mi gidiyor, yoksa duruyor mu;
   - zemin yüksekliği ve konum nasıl etkileniyor.
   
   `test_sim_terrain_grass` yalnız hedef hatası sınırını uygular, geçilmez payını yalnız yazar.
2. **İstenen davranış ve eşikler**, keşiften sonra ve sayılı koşulardan önce bu kayda yazılır. Kural ([plan](../../../docs/11_testing/ROBUSTNESS_AND_REALISTIC_GROUND.md)): ot geçilebilir ama belirsiz örtüdür; ayrım yapılamıyorsa "belirsiz", asla "güvenli".

## Ortam

Gazebo

- Experiment ID: EXP_ROBUST_004
- Tarih/saat: 2026-11-30 –
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch: `feature/robustness-r18-1-multirun`
- Container image / config: `ika-r8` (ekransız)
- World/environment: `rough_terrain_v0.6`, başlangıç `grass_field`.

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Simülasyon: Gazebo Fortress, ROS 2 Humble, GLIM 1.2.2, Nav2.

## Sonuçlar

## Yorum

## Karar

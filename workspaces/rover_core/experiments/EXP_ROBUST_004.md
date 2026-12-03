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

### Aşama 2 tanımı (2026-11-30 22:00, keşiften sonra, sayılı koşulardan önce)

Keşif (sayılmaz):

- Yavaş dünyada (RTF 0.13, ayrı şekiller): gidiş geçti (0.07 m), dönüş sıkıştı (`ABORTED`); ot hücrelerinin %5.5'i geçilmez.
- Hızlı dünyada (tek ağ, RTF 0.42; `68e9803`, bekçi 2.5): gidiş 0.11 m, dönüş 0.11 m, geçilmez pay %5.6, en büyük harita konum hatası 0.66 m.

Tanım:

- İstenen davranış: araç seyrek ot şeridini geçip döner. En uzun demetlerin bir kısmının geçilmez sayılması kabul edilir (ihtiyatlı). Tek ince demetler 10–40 cm'lik kazıktan LiDAR geometrisiyle ayrılamaz; bu yüzden "ot/engel ayrımı" bu deneyde iddia edilmez ve açık iş olarak kalır.
- Eşikler (`test_sim_terrain_grass.py`, değişmedi): a) şerit sonu ve b) dönüş `SUCCEEDED`, hedefe ≤ 0.6 m. Geçilmez pay yalnız raporlanır.
- 10 koşu; R18 ölçütü ≥ 9 `PASSED`.
- Mayın kuralı değişmez: otun altındaki "belirti yok" zemin asla "güvenli / temiz / mayınsız" değildir.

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

Sayılı koşular A (2026-12-01 gece, `e8a94ce`; eşikler değişmedi): **6/10 `PASSED`** (R18 ölçütü ≥ 9 sağlanmadı).

| Ölçü | ortalama | p95 | en kötü |
|---|---|---|---|
| şerit sonu hedef hatası | 1.77 m | 9.12 m | 16.40 m |
| dönüş hedef hatası | 2.81 m | 12.16 m | 17.33 m |
| ot hücrelerinde geçilmez pay | %5.8 | %7.0 | %7.6 |
| en büyük harita konum hatası | 0.62 m | 0.74 m | 0.75 m |

Düşüşler:

- Koşu 1 (gidişte), 3 ve 7 (dönüşte) aynı kilitlenme. Örnek, koşu 1:
  - araç otun kenarında durdu; geçilmez sayılan bir demet aracın kendi gövde izinin içinde, ön sağda (gövde ekseninde ~0.67 m ileride);
  - demet ancak çok yakından yeterli oy aldı ve engel oldu;
  - Nav2 aracın ayak izini "çarpışmada" gördü: RPP "collision ahead", Spin ve BackUp anında "Collision Ahead";
  - araç düğümünün harita kapısı da dönüşü kesti ("mapped obstacle in the turning sweep");
  - hiçbir hareket mümkün olmadı.
- Koşu 9: iki hedef de geçti (0.18 / 0.08 m). Test sonunda kapanırken Nav2 `behavior_server` çöktü: "feedback publisher is invalid", çıkış −6. Bu, Nav2 Humble'ın kapanıştaki bir yarış hatası; ~70 koşuda bir kez görüldü. Ölçüt (çöken süreç yok) değişmedi, düşüş sayılır.

Sayılı C2 (`6a1509a`, ROS 1.5.0 + gövde altı serbest; 2026-12-01 13:58–14:58): **8/10 `PASSED`** (A 6/10; R18 ölçütü sağlanmadı).

| Ölçü | ortalama | p95 | en kötü |
|---|---|---|---|
| şerit sonu hedef hatası | 0.21 m | 0.36 m | 0.40 m |
| dönüş hedef hatası | 2.43 m | 12.08 m | 17.18 m |
| ot hücrelerinde geçilmez pay | %5.7 | %6.1 | %6.2 |
| en büyük harita konum hatası | 0.66 m | 0.89 m | 0.99 m |

- Gidiş 10/10. İki düşüş de dönüşte (koşu 4 ve 5): araç ot şeridinin kenarından dolaşırken demetlerin arasında kaldı. Dönüş taramasında demet var (gövdenin dışında, 0.75 m), Spin ve BackUp "Collision Ahead"; gövde altı serbest bırakma burada yetmiyor.
- Kök neden aynı: tek ince demetler LiDAR geometrisiyle kazıktan ayrılamıyor ve sert engel sayılıyor (yalnız 3B harita değil, 2B tarama katmanı da 1 m içinde işaretliyor).
- Açık karar (Oğuzhan): ot/örtü ayrımı kamerayla (R17 renkli harita) ya da LiDAR gözeneklilik kuralıyla (ışın arkadaki zemini görüyorsa "pahalı ama geçilebilir"; ince sert direği de geçilebilir sayma riski) yapılmadıkça bu parkurda ≥ 9/10 beklenmez.

## Yorum

## Karar

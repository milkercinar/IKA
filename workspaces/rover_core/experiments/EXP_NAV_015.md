# EXP_NAV_015: Dağ kilidi teşhisi — kuzey yolu, plan ve maliyet haritası kaydı

## Deney Başlığı

EXP_NAV_014 ve sim-v0.4'te dağ `a_summit` düşüşleri hep aynı yerde: araç haritada (14.3, 3.1), z 1.67, yan eğim 20°. Önünde haritalı tehlike var (15.6, 3.4). Denetleyici "RegulatedPurePursuitController detected collision ahead!" diyor, planlayıcı aynı yolu yeniden veriyor, araç 90 s'de hedefe varamıyor.

Koşu izleri iki yol gösteriyor (sim ~40 s, x ≈ 9.6):

- **güney:** y −0.75'e iner, düz tırmanır. Bu yolu seçen her koşu geçti;
- **kuzey:** y +1.4 → +3.1, yamaçta yan yatarak gider. Bu yolu seçen her koşu kilitlendi (EXP_NAV_014 koşu 1, 3, 7).

- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-06. Dayanak: "durmadan devam et, benden onay bekleme. her şeyi en iyi hale getirmeye çalış."
- Mod: `SIMULATION_ONLY`. Hiçbir zemin güvenli/temiz sayılmaz. Bu bir teşhis koşusudur; kod değişmez, sayım ölçütü yoktur.

## Sorular (koşudan önce sabit)

1. Kuzey yolunu seçen koşularda planlayıcının yolu (15.6, 3.4) hücresine ne kadar yaklaşıyor? O hücre küresel maliyet haritasında ölümcül mü?
2. RPP'nin çarpışma gördüğü yer ile planın geçtiği yer arasındaki fark ne: ayak izinin burnu mu (nokta planlayıcı NavFn, ayak izi 0.95 m ileri uzanıyor), yoksa yerel ile küresel haritanın farkı mı?
3. Kuzey/güney seçimi neye bağlı: o anda güneyde bilinmeyen alan mı, maliyet mi?

## Kurulum

- Kod `origin/develop` (zincir anındaki uç), `IKA-wt-r12`, yerli Humble.
- `test_sim_terrain_mountain` ×8. Aynı anda `ros2 bag record`: `/plan`, `/global_costmap/costmap`, `/local_costmap/costmap`, `/mapping/traversability`, `/localization/pose`.
- Zincir `~/ika_r18_runs/night/chain90.sh` (EXP_COLOR_015'ten sonra, tek Gazebo); çıktı `~/ika_r18_runs/nav015/`.
- Sonraki aday bu teşhise göre seçilir, ayrı ön kayıtla koşulur. Güvenlik kapıları (`rover_vehicle`, Collision Monitor, devrilme bekçisi) gevşetilmez.

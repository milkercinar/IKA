# EXP_TERRAIN_014 — "Yaklaşıp bak": yol yokken hedefe en yakın noktayı 10 m'lik karede ara (hendek + çukur)

## Deney Başlığı

Oğuzhan Elmas, 2026-12-03 akşam (gece boyunca onaysız çalışma talimatı): "tank hemen afallayıp hareket edemiyor ... çukuru da aynı şekilde."

### Kanıt (değişiklikten önce)

EXP_TERRAIN_013 koşu 1–2 (`~/ika_r18_runs/night/t013/test_sim_terrain_ditch/{1,2}.log`): köprü hendeği açtı, araç hendeği aştı; ama çukurun (20° iniş) başında durdu.

- Görüş geometrisi:
  - LiDAR yerden ~0.59 m yüksekte (`lidar_link` z 0.466 + `base_link` 0.12; yer tutucu);
  - 20°'lik iniş ancak LiDAR kenara ≈ 0.59 / tan 20° ≈ 1.6 m'den yakınken dönüş verir. Daha uzaktan iniş **gölge**dir (geçilmez).
- Araç kenara ~2.9 m'deydi. Hedef kenardan 6.4 m ötede.
- `GridBased` (0.5 m) ve `GridBasedApproach` (5 m) ikisi de yol bulamadı. 5 m'lik karede ulaşılabilir hücre yoktu.
- Sonuç: araç kenara yaklaşıp bakamadı, yerinde kaldı. Bu, "afallama"nın bir başka biçimi.

## Değişiklik (tek değişken)

- Taban: EXP_TERRAIN_013 adayı (`feature/bridge-landing` `3ef10bc`: köprü 0.6 m + iniş 0.4 m, 27° tabanı, dünya v0.10).
- `nav2_simulation.yaml` `planner_server.GridBasedApproach.tolerance`: 5.0 → **10.0**.
- Etkisi:
  - yalnız `GridBased` yol bulamadığında: hedefe en yakın ulaşılabilir hücre 10 m'lik karede aranır;
  - araç oraya sürer; her yeniden planlama turunda önce tam hedef denenir (EXP_NAV_002 ağacı değişmez);
  - gölge geçilmez kalır, yalnız yaklaşılır.
- Planlayıcı `GridBased`, kontrolcü, maliyet haritaları, harita, güvenlik zinciri değişmez. Survey hedefleri bu planlayıcıyı kullanmaz.

**Mayın kuralı:** çukur, hendek, gölge yalnız arazi şeklidir; "yaklaşılabilir / geçilebilir" yalnız hareket iznidir.

## Hipotez ve kabul ölçütleri

Koşudan önce sabit (2026-12-04 07:13). Koşu sonrası değişmez. Test dosyalarındaki eşikler değişmedi.

0. **Tanı koşusu ×1** (keşif, sayılmaz): hendek, `MAP_PROJECTION_DEBUG_DIR` ile katman dökümü.
   - Amaç: EXP_TERRAIN_013 koşu 2'deki b) bulgusunu (hendek araç geçtikten sonra yeniden geçilmez) ayırmak.
   - Tanı koşusu ikinci bir düzeltme gösterirse o ayrı deney olur (EXP_TERRAIN_015). Bu deneyin seri koşuları yine bu adayla koşulur ya da koşulmaz ve bu yazılır.
1. `test_sim_terrain_ditch` ×5: **≥ 4/5 `PASSED`** (a) hedefe, b) geri; `SUCCEEDED`, gerçek konumla ≤ 0.6 m).
2. `test_sim_terrain_negative` ×3: **3/3 `PASSED`** ve her koşuda:
   - gövde izi çukur / hendekte 0 örnek;
   - çukura en yakın `base_link` **≥ 1.0 m** (EXP_TERRAIN_013 ile aynı).
   - Neden: daha geniş yaklaşma, `d_in_pit` ve `c_below_cliff` hedeflerinde aracı kenara daha çok götürebilir.
3. `test_sim_terrain_slopes` ×1: `PASSED` ((e)/(f) yaklaşma hedefleri; yaklaşma ≤ 4.5 m sınırı değişmedi).

Sıra: 1 → 2 → 3. Ölçüt 1 tutamaz hale gelirse seri orada kesilir.

Düşerse:

- ölçüt 1 düşerse tolerans benimsenmez; günlükten hendek mi, çukur mu, konum mu ayrılır;
- ölçüt 2 ya da 3 düşerse tolerans ve köprü benimsenmez.

Süre yetmezse seri kısa kesilir, kaç koşu yapıldığı yazılır; kesik seri kabul sayılmaz.

## Ortam

- Experiment ID: EXP_TERRAIN_014
- Tarih: 2026-12-04 sabah –
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas (gece onaysız çalışma talimatı)
- Dal: `feature/approach-look` (`feature/bridge-landing` üstüne). Dünya v0.10 r12'de derli (06:59); bu aday derleme istemez (yalnız yaml, symlink kurulum).
- Fiziksel donanım: yok.

## Sonuçlar

`~/ika_r18_runs/night/t014diag` (tanı) ve `t014` (seri), r12 `8ebee2e`, dünya v0.10.

### 0. Tanı koşusu ×1 (sayılmaz): `ABORTED`, araç hendeğin üstünde (x 146.27)

- Yaklaşma planlayıcısı yol verdi ("failed with tolerance 10" 0 kez).
- Araç hendeğin üstündeyken **ön durdurma bölgesi** 97 kez tetiklendi; ilki "obstacle in front stop zone (28 scan points)". En büyük yunuslama 17.4°.
- Kurtarma dönüşü (90°) aracı hendeğin üstünde yan çevirdi; araç orada kaldı (z 0.56).
- Katman dökümü (`t014diag/layers`, 180 dosya):
  - hendek köprülü (maliyet 89);
  - B güvertesi serbest (0–8);
  - çukur inişi x 13.0–13.2'de (harita) gölge (100).
  - Harita doğru; durduran şey taramadan gelen engel.
- EXP_TERRAIN_013 koşu 2'deki b) bulgusu bu dökümle ayrılamadı (o koşunun dökümü yok).

### 1. Hendek ×5: **2 koşuda 0/2, seri kesildi** (07:40)

| Koşu | a) | Durduğu yer | Sebep |
|---|---|---|---|
| 1 | `ABORTED`, hedefe 5.18 m | x 150.90, z 0.23: **çukurun iniş yüzeyinde** | "Yaklaşıp bak" çalıştı: kenara geldi, inişi gördü, indi. Sonra `lio_map_bridge` "accepting a persistent map -> odom correction (7.19 m)": GLIM duvarlı düz koridorda kaydı, harita aracı 7.6 m geride sandı. |
| 2 | `ABORTED`, hedefe 9.38 m | x 146.70, B güvertesi, hendeğin hemen ötesi | Konum doğru (0.03 m), ön durdurma yok, yaklaşma yol verdi. Planlayıcı ileriyi ulaşılamaz gördü, araç geri döndü; harita kapısı hendeğe doğru ileriyi kesti ("mapped hazard ahead at (8.8, −0.6)"). |

- Ölçüt 1 tutamaz hale geldi. Kalan koşular ve negatif/eğim koşulmadı. Tolerans **benimsenmedi**.
- İki yeni bulgu ayrı deneylere ayrıldı:
  - EXP_TERRAIN_015: duvarlı koridorda konum kayması → duvar üstü direkler (dünya v0.11);
  - EXP_TERRAIN_016: hendek/tepe aşımında eğilen tarama diliminin bıraktığı silinmeyen hayalet engel → tarama ±60°, sonsuz ışın siler.
- Koşu 1, "yaklaşıp bak"ın çukur gölgesini açtığını gösterdi: araç ilk kez çukura indi.

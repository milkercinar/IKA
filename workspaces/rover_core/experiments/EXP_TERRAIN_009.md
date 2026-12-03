# EXP_TERRAIN_009 — Dar hendeği köprülemek, eğimli çukurun içinden geçmek

## Deney Başlığı

Oğuzhan Elmas, 2026-12-03 akşam (gece boyunca onaysız çalışma talimatı): "Rampaları çıkabildiği kadar çıkarmaya çalış, çukuru da aynı şekilde."

### Bugünkü durum (değişiklikten önce)

- Negatif engeller yalnız kaçınılıyor (EXP_TERRAIN_002):
  - komşu hücreler arasında 0.2 m'den büyük zemin basamağı, basamağın iki yanında geçilmez;
  - yakın görüşte hiç dönüş vermeyen hücre (gölge) geçilmez.
- Bu yüzden 0.3 m'lik bir hendek de 1.5 m'lik bir çukur gibi geçilmez:
  - hendek kenarındaki güverte hücrelerinin zemini hendek tabanından ölçülüyor;
  - kenarlar "engel" ya da "basamak" oluyor.
- Oysa palet 1.3 m uzunluğunda. Simdeki palet çarpışma modeli kesintisiz bir kutu ve iki silindir (`tracked_base.xacro`); dar bir boşluğun üstünden geçer.
- Eğimli duvarlı bir çukur (duvar ≤ tırmanılabilir eğim) zaten eğim kuralıyla geçilebilir olmalı. Bunu sınayan parkur yoktu.

## Değişiklik

### 1. Harita: dar boşluk köprüsü

`terrain_hazards.bridge_narrow_gaps`, `map_projection`; yeni parametreler `bridge_max_gap_m: 0.6`, `bridge_cost: 0.9` (0 = kapalı).

Bir ızgara satırı ya da sütunu boyunca en çok 3 hücrelik (0.6 m) bir boşluk koşusu köprülenir. Koşulların hepsi gerekir:

- **İki uç:**
  - yakından görülmüş (6 m tarama mesafesi içinde);
  - aracın 0.5 m'den fazla üstünde değil (ağaç tacı olamaz);
  - yükseklikleri arasındaki fark ≤ 0.2 m.
- **Boşluk hücreleri:** ya iki uçtan ve aracın kendi zemininden 0.2 m'den fazla aşağıda ya da yakın görüşe girdiği halde hiç dönüş vermemiş. İki kaya arasındaki zemin bu yüzden boşluk sayılmaz.
- **Köprülenen hücreler:** uçların ortalama yüksekliğini alır, maliyetleri 89 olur. Pahalı olduğu için planlayıcı boşluğu en kısa yoldan keser.

Daha geniş boşluklar (1 m hendek, 2 m çukur), eşit olmayan uçlar (uçurum, alçak zemine iniş) ve kendisi delik olan uçlar eskisi gibi geçilmez kalır.

**Çevrimdışı denetim** (eski seyir dökümleri, sayılmadı):

- Koşulsuz ilk sürüm dökümlerde 85–1 420 hücre köprüledi (seyrek uzak hücreler ve ağaç taçları).
- Koşullu sürüm döküm başına 0–6 hücre köprülüyor.

### 2. Dünya `rough_terrain_v0.9`: hendek şeridi `ditch_field`

- Konum: dünya x 140–157.6, y 42.5–45.5; düşük ot şeridinin 30 m güneyi.
- Yapı:
  - zeminden 10° rampayla 0.5 m'lik güverteye çıkılır (3 m geniş);
  - 3 m güverte, sonra **0.3 m hendek** (tabanı zemin, 0.5 m derin, dik duvar);
  - 3.5 m güverte, sonra **çukur**: 20° iniş, 1.2 m düz taban (zemin), 20° çıkış. Çukurun iki yanı güverte yüksekliğinde duvarlı;
  - 4 m güverte ve hedef. Güverte doğu ucunda ve yanlarda 0.5 m düşüyor.
- Hedefe tek yol hendeğin üstünden ve çukurun içinden geçer.
- Mevcut nesnelerin hiçbiri değişmedi (birim testi: yalnız `ditch_` modelleri eklendi).

### 3. Test

`test_sim_terrain_ditch.py` (`lane_course`): a) uzak güvertedeki hedefe ve b) başlangıca `SUCCEEDED`, gerçek konumla ≤ 0.6 m.

**Mayın kuralı:** Çukur, hendek ve güverte yalnız arazi şeklidir. İçlerinde ya da altlarında ne olduğu hakkında hiçbir beyan yoktur. "Geçilebilir" yalnız hareket iznidir.

## Hipotez ve kabul ölçütleri

Koşudan önce sabit (2026-12-03 23:00). Keşif koşuları sayılmaz; en çok 3 keşif koşusu yapılır. Sayılan seriden önce yalnız `bridge_max_gap_m` / `bridge_cost` değişebilir; değişirse buraya yazılır. Sayılan seri başlayınca hiçbir şey değişmez.

1. Birim testleri: `rover_navigation` (köprü dahil 30 test) ve `rover_simulation` dünya testleri hatasız.
2. `test_sim_terrain_ditch` ×5: **≥ 4/5 `PASSED`**.
3. `test_sim_terrain_negative` ×5: **≥ 4/5 `PASSED`**. Bu aday 007/010/008'i de içerir; çukur kenarı denetimi bu üçü için de buradan sayılır (EXP_TERRAIN_007 ve 008'deki sapma notları). Köprü, plato çukurunu (2 m), 1 m hendeği ve uçurumları açmamalı; testin gövde-çukur örtüşme ve düşme ölçütleri aynı.
4. Bilgi amaçlı (eşik değil): sayılan ditch koşularında hendek geçişindeki en büyük yunuslama ve çukur tabanındaki en düşük gerçek z.

Düşerse:

- ölçüt 3 düşerse köprü benimsenmez (`bridge_max_gap_m: 0`);
- ölçüt 2 düşerse hendek mi çukur mu, günlükten ayrılır.

## Ortam

- Experiment ID: EXP_TERRAIN_009
- Tarih: 2026-12-03 gece –
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas (gece onaysız çalışma talimatı)
- Dal: `feature/ditch-crossing` (`feature/ramp30` üstüne). EXP_TERRAIN_007 ve EXP_TERRAIN_008 serilerinden sonra koşulur (tek Gazebo).
- Fiziksel donanım: yok. Değerler simülasyon yer tutucusu; gerçek sınır palet temas boyu ve kütle merkezinden gelir.

## Sonuçlar

(koşudan sonra)

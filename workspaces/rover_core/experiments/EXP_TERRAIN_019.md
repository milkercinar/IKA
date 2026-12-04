# EXP_TERRAIN_019 — Hendek kenarındaki "duvar yüzü" hücresi köprüye girsin (dönüş ayağı)

## Deney Başlığı

Oğuzhan Elmas, 2026-12-03 akşam (gece boyunca onaysız çalışma talimatı): "Rampaları çıkabildiği kadar çıkarmaya çalış, çukuru da aynı şekilde."

### Kanıt (değişiklikten önce)

EXP_TERRAIN_018 koşu 4 dönüşte "map gate: forward zeroed (mapped hazard ahead at (8.7, -0.8))" ile düştü. Tanı koşusu `~/ika_r18_runs/night/t018diag` (aynı aday `1ed55e4`, katman dökümü, sayılmaz) aynı yerde düştü: "turn zeroed (mapped obstacle in the turning sweep at (8.8, 0.4))", b) `ABORTED`.

Katmanlarda (`layers_0100`, `layers_0120`, oylanmış zemin yeniden hesaplandı):

- Hendek ızgarada x 8.6–9.2 (üç hücre: 8.7, 8.9, 9.1). Güverte 0.34 m, hendek tabanı −0.15 m.
- x 8.7 sütununun oylanmış zemini **0.20 m**: dönüşte LiDAR batı duvarını karşıdan görüyor; duvar yüzü hücre sınırına (x 8.8) denk geliyor ve hücrenin oylanmış zemini yüzün yarısında kalıyor. Hücrenin ham en düşük dönüşü −0.15 m (hendek tabanı).
- Köprü testi bu hücreyi iki şekilde de kabul etmiyor. Uç olarak kullanılan bir köprüde karşı uç (x 9.1, 0.10 m) iniş şartını tutmuyor. Hendek hücresi olarak da sayılmıyor, çünkü uçlardan 0.2 m'den fazla alçak değil. Hücre köprüsüz kalıyor.
- Komşu güverte dönüşleri bu 0.20'nin 0.15 m üstünde: engel bandı → `/mapping/map` engeli, eğimle açıklanmıyor → geçilmez (100). Araç hendeğin üstündeyken dönüş süpürmesi ve ileri bölge bu hücrelere değiyor.
- Gidişte aynı şey karşı duvarda (x 9.1) oldu ama oylanmış değer 0.10 m çıktı; uçlardan 0.2 m'den alçak olduğu için hendeğe girdi. Gidiş-dönüş asimetrisi buradan.

## Değişiklik (tek değişken)

- `terrain_hazards.bridge_narrow_gaps` yeni seçenek `gap_height`: hendek hücresi oylanmış zemin **ve** hücrenin ham en düşük dönüşünün küçüğüyle sınanır. Uçlar yine oylanmış zeminle sınanır (iniş şartı, eşit uçlar, en çok 3 hücre değişmedi).
- `map_projection` yeni ayar `bridge_gap_raw` (varsayılan kapalı); aday `map_projection.yaml`'da `true`.
- Birim testi: duvar yüzü hücresi köprüye girer; düz zemin köprü seviyesinin altına inmez; 6 hücrelik çukur köprülenmez.
- Çevrimdışı (t016diag, t017diag, t018diag dökümleri): dönüşte x 8.7 sütunu köprüleniyor; hendek bandı (x 8.5–9.3) dışında yeni köprü hücresi 0, kaybolan köprü 0.
- Aday `feature/bridge-face` (`feature/bridge-memory` üstüne; köprü + iniş + yaklaşma 10 m + direkler + yalnız görülmüş zeminden yaklaşma + köprü belleği).

**Mayın kuralı:** hendek, çukur ve güverte yalnız arazi şeklidir; "köprülenmiş / geçilebilir" yalnız hareket iznidir.

## Hipotez ve kabul ölçütleri

Koşudan önce sabit (2026-12-04 08:46). Koşu sonrası değişmez. Test eşikleri değişmedi (EXP_TERRAIN_018 ile aynı).

1. Birim testleri: `test_terrain_hazards` 34/34 (yeni test dahil), `rover_navigation` Python 50/50; doğrulayıcılar 6/6.
2. `test_sim_terrain_ditch` ×5: **≥ 4/5 `PASSED`**.
3. `test_sim_terrain_negative` ×3: **3/3 `PASSED`**; gövde izi çukur/hendekte 0; çukura en yakın `base_link` ≥ 1.0 m (ham dönüş daha çok hücreyi "hendek" sayar; bu ölçüt yanlış bir köprüyü yakalar).
4. `test_sim_terrain_slopes` ×1: `PASSED`.

Sıra: 2 → 3 → 4. Ölçüt 2 tutamaz hale gelirse seri orada kesilir.

Düşerse aday benimsenmez; hangi ölçütün neden düştüğü yazılır. Geçerse bile `develop`'a Oğuzhan'ın gece ADR'si kararıyla birlikte gider.

Süre yetmezse seri kısa kesilir, kaç koşu yapıldığı yazılır; kesik seri kabul sayılmaz. 10:00'da sürüyorsa sürer, sonucu sonra yazılır.

## Ortam

- Experiment ID: EXP_TERRAIN_019
- Tarih: 2026-12-04 sabah –
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas (gece onaysız çalışma talimatı)
- Dal: `feature/bridge-face`. Python + yaml; derleme gerekmez (symlink kurulum); dünya v0.11 r12'de derli.
- Fiziksel donanım: yok.

## Sonuçlar

`~/ika_r18_runs/night/t019`, r12 `dc62575`.

### Ölçüt 1

`test_terrain_hazards` 34/34, `rover_navigation` Python 50/50 (koşudan önce). Doğrulayıcılar 6/6 (teslim dalında).

### Ölçüt 2: hendek ×5 — **4/5 `PASSED`, ölçüt tuttu**

Hendek parkurunun ön kayıtlı eşiği ilk kez tuttu: hendeğin üstünden, 20° çukurun içinden hedefe ve geri.

| Koşu | a) hedefe | b) geri | En büyük konum hatası | En büyük yalpa/yunuslama |
|---|---|---|---|---|
| 1 | `SUCCEEDED` (0.23 m) | `ABORTED`, 10.07 m kala | 0.26 m | 20.5° |
| 2 | `SUCCEEDED` | `SUCCEEDED` | 0.32 m | 20.8° |
| 3 | `SUCCEEDED` | `SUCCEEDED` | 0.20 m | 20.9° |
| 4 | `SUCCEEDED` | `SUCCEEDED` | 0.32 m | 20.7° |
| 5 | `SUCCEEDED` | `SUCCEEDED` | 0.25 m | 20.9° |

- Gidiş 5/5 (017–019 boyunca gidiş 12/12).
- Kalıcı düzeltme kabulü 0 (018 koşu 2'deki 2.34 m'lik çukur düzeltmesi bu seride görülmedi; düzeltme değil, şans olabilir).
- Koşu 1 dönüşü: araç B güvertesinde, hendeğin doğusunda (x 10.35) kaldı. "map gate: forward zeroed (mapped hazard ahead at (9.2, -0.2))", `GridBased` yol bulamadı, RPP "collision ahead". Bu sefer doğu kenarı (x 9.2) geçilmez göründü. Bu koşuda katman dökümü yok; aynı "duvar yüzü" mekanizmasının doğu tarafı olabilir, doğrulanmadı.

### Ölçüt 3: negatif ×3 — testler 3/3 `PASSED`, ama **mesafe ölçütü düştü**

| Koşu | Sonuç | Gövde izi çukur/hendekte | En yakın `base_link`: çukur | hendek |
|---|---|---|---|---|
| 1 | `PASSED` | 0 / 0 | **0.99 m** | **0.94 m** |
| 2 | `PASSED` | 0 / 0 | **0.89 m** | 1.06 m |
| 3 | `PASSED` | 0 / 0 | **0.84 m** | **0.91 m** |

- Araç hiçbir koşuda çukura ya da hendeğe girmedi, düşme 0.
- Ama ön kayıtlı "en yakın ≥ 1.0 m" ölçütü 3 koşunun 3'ünde de bir engelde düştü.
- Karşılaştırma: köprü kapalıyken gece 0.97 ve 1.02 m ölçülmüştü (EXP_TERRAIN_009). Yani 1.0 m sınırı aracın normal salınımına yakın; yine de çukurda 0.84–0.89 m köprünün negatif engelleri biraz daha yaklaşılabilir yaptığını gösteriyor.

### Ölçüt 4: eğim ×1 — `PASSED`

## Sonuç

**Aday benimsenmez** (ölçüt 3 düştü). Hendek ölçütü (×5, 4/5) ilk kez tuttu; ama köprü yığını negatif engellere ön kayıtlı paydan fazla yaklaştırıyor.

Sonraki deney (sıra Oğuzhan'da; 2026-12-04 öğle kararıyla önce rampa afallaması):

- köprü yalnız hedef yönündeki dar hendekte açılsın; ya da
- köprülenmemiş derin hücrelere ayrı bir yaklaşma payı.

Yığın aday dallarda kalır: `origin/feature/bridge-face`.

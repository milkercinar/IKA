# EXP_TERRAIN_017 — "Yaklaşıp bak" yalnız görülmüş zeminde: yedek planlayıcı bilinmeyeni ulaşılabilir saymasın

## Deney Başlığı

Oğuzhan Elmas, 2026-12-03 akşam (gece boyunca onaysız çalışma talimatı): "tank hemen afallayıp hareket edemiyor ... çukuru da aynı şekilde."

### Kanıt (değişiklikten önce)

Tanı koşusu `~/ika_r18_runs/night/t016diag` (EXP_TERRAIN_015 adayı `90be7b9`; katman dökümü + `/plan`, maliyet haritaları kaydı):

1. Araç hendeği geçer (x 9.5, harita). Hendek köprülü kalır (89).
2. 53. saniyede plan değişir: ucu (19.08, **2.00**), 282 adım.
   - Hedef (19.08, 0) şeridin içinde. (19.08, 2.00) kuzey duvarının (y 1.5–1.8) **dışında**.
   - `GridBased` çukur gölgesi yüzünden yol bulamayınca `GridBasedApproach` (tolerans 10 m, `allow_unknown: true`) hedefe en yakın "ulaşılabilir" hücreyi bilinmeyen alandan dolaşarak buldu: araç başlangıçta arkasını hiç görmedi (kubbe LiDAR), batı duvarı haritada yok; yol geri, duvarın içinden, şeridin dışından.
3. Araç bu yola dönmek için hendeğin hemen ötesinde yerinde döner (yön 0 → 1.2 → 2.7 rad).
4. Arka ucu hendeğin üstünde olduğundan dönüş süpürmesi hendek kenarına değer. Hücreler 30–100'e çıkar; harita kapısı "turn zeroed ... (9.0, 0.5)", sonra "reverse zeroed". Kilitlenme.

Aynı takılma: 013-2, 014-2, 015-1, 016-1/2 (x 146.5–146.7). 015-2'de araç bu tuzağa düşmeden çukura indi ve hedefe ulaştı.

## Değişiklik (tek değişken)

- `nav2_simulation.yaml` `GridBasedApproach.allow_unknown`: true → **false**.
- Etkisi: yedek planlayıcı hedefe en yakın hücreyi yalnız gözlenmiş zeminde arar. Araç gördüğü zeminde en çok yaklaşır, bakar; her turda önce tam hedef denenir.
- `GridBased` (tam hedef) bilinmeyenden planlamaya devam eder.
- Taban: EXP_TERRAIN_015 adayı (`90be7b9`: köprü 0.6 + iniş 0.4, yaklaşma 10 m, dünya v0.11 direkler).

**Mayın kuralı:** gözlenmiş zemin "güvenli" değildir; yalnız hareket izni verilen yerdir.

## Hipotez ve kabul ölçütleri

Koşudan önce sabit (2026-12-04 08:01). Koşu sonrası değişmez. Test eşikleri değişmedi.

1. Doğrulayıcılar 6/6.
2. `test_sim_terrain_ditch` ×5: **≥ 4/5 `PASSED`** (a) hedefe, b) geri; `SUCCEEDED`, gerçek konumla ≤ 0.6 m).
3. `test_sim_terrain_negative` ×3: **3/3 `PASSED`**; gövde izi çukur/hendekte 0; çukura en yakın `base_link` ≥ 1.0 m.
4. `test_sim_terrain_slopes` ×1: `PASSED` ((e)/(f) yaklaşma hedefleri bu planlayıcıyı kullanır).
5. Bilgi amaçlı: hendek koşularında plan ucunun şerit dışına çıkıp çıkmadığı (günlükte), en büyük konum hatası.

Sıra: 2 → 3 → 4. Ölçüt 2 tutamaz hale gelirse seri orada kesilir.

Düşerse aday benimsenmez; hangi ölçütün neden düştüğü yazılır.

Süre yetmezse seri kısa kesilir, kaç koşu yapıldığı yazılır; kesik seri kabul sayılmaz.

## Ortam

- Experiment ID: EXP_TERRAIN_017
- Tarih: 2026-12-04 sabah –
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas (gece onaysız çalışma talimatı)
- Dal: `feature/approach-known` (`feature/ditch-posts` üstüne). Yalnız yaml; dünya v0.11 r12'de derli.
- Fiziksel donanım: yok.

## Sonuçlar

`~/ika_r18_runs/night/t017` (seri) ve `t017diag` (tanı, sayılmaz), r12 `95fce4d`.

### Ölçüt 2: hendek ×5 — **2 koşuda 0/2, seri kesildi** (08:11)

| Koşu | a) hedefe | b) geri | En büyük konum hatası | Not |
|---|---|---|---|---|
| 1 | **`SUCCEEDED`, 0.22 m** | `ABORTED`, hendekte (x 146.26) | 0.18 m | Dönüşte harita kapısı "forward zeroed (mapped hazard ahead at (9.2, −0.6))" |
| 2 | **`SUCCEEDED`, 0.10 m** | `ABORTED`, hendekte (x 146.63) | 0.29 m | Aynı: "(8.7, −0.0)", "(8.6, −0.2)" |
| tanı | **`SUCCEEDED`, 0.07 m** | **`SUCCEEDED`, 0.31 m** | 0.45 m | sayılmaz |

- **Gidiş çözüldü:** üç koşunun üçünde araç hendeği geçti, çukura inip çıktı, hedefe ulaştı. Plan ucu artık şerit dışına çıkmıyor; şerit dışı dolaşma yok.
- **Dönüş düştü:** hendeğe B tarafından gelince hendek geçilmez. Tanı dökümü (EXP_TERRAIN_018'in kanıtı):
  - araç çukur dibindeyken köprü kalkıyor (köprü şartı aracın kendi seviyesine bağlı);
  - araç hendeğin üstündeyken uçlar örtülü, köprü yine yok.
- Ölçüt 3–4 koşulmadı. Aday tek başına **benimsenmedi**; EXP_TERRAIN_018'in tabanı.

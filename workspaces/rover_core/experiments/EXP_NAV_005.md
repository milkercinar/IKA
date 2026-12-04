# EXP_NAV_005 — Gölge hafızası: rampanın tepesinde "dönüp geri inme" döngüsü bitsin

## Deney Başlığı

Oğuzhan Elmas, 2026-12-04: "rampadan geçmesini istediğimde durdu arkasını döndü ve işlemi iptal etti."

### Kanıt (değişiklikten önce)

EXP_NAV_004 (`~/ika_r18_runs/night/t004a`, `t004b`, `develop` davranışı):

- 25° şeridin üstünden karşıya hedef: araç 905 s boyunca hedefe ulaşmadı. Katman dökümüne göre **6 kez tepeye çıktı, 5 kez geri döndü**.
  - `GridBased` her döngüde yol bulamadı (817 kez), `GridBasedApproach` her seferinde yeni yol verdi.
  - Kurtarma (`Spin`/`BackUp`) yok. Araç "afallamıyor", planlayıcı iki yol arasında gidip geliyor.
  - Karışıklık: hedef bir kayanın (`boulder_6`) üstüne düşmüştü. Test düzeltildi (`ceaa54b`); düzeltilmiş hedefle taban koşusu `t004c`.
- 15° aynı test: **geçti**, 1 çıkış, 0 geri dönüş, 99 s.

Mekanizma (`layers_0030`, `0045`, `0151`, `0260`):

- Gölge kuralı yalnız aracın seviyesinde ya da altındaki zeminin kenarında çalışıyor (`low_edge`). Bu, rampa eteğinden bakınca platformun "yukarıda, örtülü" sayılması için konmuştu (EXP_TERRAIN_003).
- **Platformun üstündeyken:** iniş rampası LiDAR'dan görünmüyor. 25°'de iniş ancak kenara ~1.3 m'den yakınken görünür; araç kenardan 3 m uzakta. Platform kenarının ötesi aracın seviyesinde olduğu için gölge, yani geçilmez (x 9.5'te şerit boyunca 100). Planlayıcı şeridin yanından dolaşmaya karar veriyor, araç geri dönüp iniyor.
- **Eteğe inince:** platform aracın üstünde kalıyor, aynı hücreler artık gölge değil, "bilinmiyor". Rampanın üstünden geçen yol yeniden açılıyor, araç yeniden çıkıyor.
- Haritanın cevabı aracın yüksekliğine göre değişiyor. Hendekteki köprünün düştüğü EXP_TERRAIN_017 bulgusuyla aynı türden.

## Değişiklik (tek değişken)

- `terrain_hazards.keep_shadows`: gölge, hücre dönüş verene ya da üstünden sürülene kadar gölge kalır.
- `map_projection` ayarı `shadow_memory` (varsayılan kapalı); aday `map_projection.yaml`'da `true`.
- Birim testi: üstten görülen düşüş etekten de gölge kalır; dönüş gelince ya da sürülünce bırakılır.
- Dal `feature/shadow-memory` (`feature/ramp-over` üstüne = `origin/develop` + test).
- Beklenen: araç tepede bir kez dönüp şeridin yanından dolaşır ya da gerekçe koduyla biter; bir daha tırmanmaz. **Rampanın üstünden karşıya geçmeyi bu değişiklik sağlamaz.** O, kenara yaklaşıp bakmayı gerektirir; ayrı deney.

**Mayın kuralı:** gölge yalnız "görülmedi, düşüş olabilir" demektir. Görülen yer de güvenli/temiz/mayınsız sayılmaz.

## Hipotez ve kabul ölçütleri

Koşudan önce sabit (2026-12-04 13:13). Koşu sonrası değişmez.

Ölçüm: katman dökümünden "tırmanış" (`base_z` > 0.8) ve "geri dönüş" (sonra `base_z` < 0.35, araç platformun uzak ucunun batısındayken). Betik: `climbs.py`, deney klasöründe.

1. Birim testleri: `test_terrain_hazards` 33/33, `rover_navigation` Python 49/49; doğrulayıcılar 6/6.
2. `test_sim_ramp_over` 25° ×3, katman dökümüyle:
   - her koşuda **geri dönüş ≤ 1**;
   - **≥ 2/3** a) `SUCCEEDED` ≤ 0.6 m (rampanın üstünden ya da yanından).
3. Gerileme:
   - `test_sim_ramp_over` 15° ×1: `PASSED`;
   - `test_sim_terrain_slopes` ×1: `PASSED`;
   - `test_sim_terrain_mountain` ×2: 2/2 `PASSED`;
   - `test_sim_terrain_negative` ×1: `PASSED`, gövde izi çukur/hendekte 0; en yakın mesafe bilgi amaçlı.

Sıra 2 → 3. Ölçüt 2 tutamaz hale gelirse seri kesilir. Düşerse aday benimsenmez. Geçerse `develop`'a Oğuzhan'ın onayıyla gider; bir güvenlik zinciri değişikliği (daha çok hücre geçilmez kalır).

Taban (karşılaştırma, sayılmaz): `t004c`, düzeltilmiş hedefle `develop` davranışı ×1.

## Ortam

- Experiment ID: EXP_NAV_005
- Tarih: 2026-12-04 öğleden sonra –
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Dal: `feature/shadow-memory`. Python + yaml; derleme gerekmez.
- Fiziksel donanım: yok.

## Sonuçlar

Klasörler: `~/ika_r18_runs/night/t005a1`–`t005a3` (25°), `t005b` (15°), `t005` (gerileme); r12 `4630356`. Taban `t004c`: 5 tırmanış, 4 geri dönüş, 905 s'de hedefe 9.38 m kala.

### Ölçüt 1

`test_terrain_hazards` 33/33, `rover_navigation` 49/49 (koşudan önce).

### Ölçüt 2: 25° ×3 — **3/3 `PASSED`, her koşuda 1 geri dönüş: tuttu**

| Koşu | Sonuç | Süre | Hedefe | Tırmanış / geri dönüş | En büyük konum hatası |
|---|---|---|---|---|---|
| 1 | `SUCCEEDED` | 156 s | 0.17 m | 1 / 1 | 0.24 m |
| 2 | `SUCCEEDED` | 141 s | 0.07 m | 1 / 1 | 0.42 m |
| 3 | `SUCCEEDED` | 145 s | 0.07 m | 1 / 1 | 0.31 m |

Araç tepede bir kez dönüyor, şeridin kuzey yanından düz zeminden dolaşıp hedefe gidiyor (koşu 1 izi: tepe (6.6, 0.0, z 1.00) → (3.2, 2.3) → (9.5, 3.8) → (13.2, −1.6)). Rampanın üstünden karşıya geçmiyor (beklenen).

### Ölçüt 3: gerileme

- 15° ×1: `PASSED`, 99 s, rampanın üstünden.
- Eğim ×1: `PASSED` (657 s).
- Dağ ×2: **2/2 `PASSED`** (298 s, 291 s).
- Negatif ×1: `PASSED`; gövde izi çukur/hendekte 0, düşme 0; en yakın `base_link` çukura 1.07 m, hendeğe 1.08 m.
  - Yan bulgu: `c_below_cliff` (uçurumun altındaki hedef) **599 s'de `SUCCEEDED`**. Bakılan önceki 5 koşuda hiç başarılı olmamıştı: 4'ünde 905 s duvar süresi doldu, hedefe ~24 m kala (status 5); 1'inde 45 s'de `ABORTED` (EXP_TERRAIN_019 negatif 1–3, köprü kapalı EXP_TERRAIN_009). Aynı gidip gelme orada da varmış.

## Sonuç

**Bütün ölçütler tuttu.** Gölge hafızası rampa tepesindeki gidip gelmeyi bitirdi: 25°'de araç bir kez dönüp yandan dolaşarak hedefe vardı (3/3, ~150 s; tabanda 905 s'de 5–6 tırmanış). Gerileme yok; uçurum altı görevi ilk kez başarılı.

Bu bir güvenlik zinciri değişikliği (bir kez görülen olası düşüş, görülene kadar geçilmez kalır). `develop`'a Oğuzhan'ın onayıyla gider; o zamana kadar `origin/feature/shadow-memory`'de.

Açık kalan: rampanın **üstünden** karşıya geçmek. Bunun için kenara yaklaşıp bakmak gerekiyor; ayrı deney.

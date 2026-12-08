# EXP_NAV_011: Dar geçit, aday P12 (P8 + basamağın yalnız üst yanı + aynı geometride harita)

## Deney Başlığı

Oğuzhan Elmas, 2026-12-05: "iki cismin arasından geçemiyor. Bunun geliştirilmesi lazım", "Dar geçit düzeltmelerine devam et".

Önceki deneyler:

- **EXP_NAV_009:** P8 benimsenmedi.
- **EXP_NAV_010 (tanı):** başarı haritadaki açıklığa bağlı. Gerçekte 1.5 m olan açıklık:
  - haritada 1.20 m ise koşu düşüyor;
  - 1.30–1.40 m ise geçiyor.
- **Kayıp nedenleri:**
  - `step_hazard` basamağın alçak yanını (duvar dibi) da ölümcül işaretliyor;
  - hücre kuantalaması.

Aday **P12** (`feature/nav-gaps-p12` `4786ce7`):

- P8 (P3 traversability inceltmesi 0.1 m, global 0.1 m, Smac 2D);
- `step_upper_side_only: true` (`terrain_hazards.step_hazard`: yalnız yüksek yan; uçurum/çukur kenarı yine işaretli);
- `/mapping/map`, `/mapping/traversability` ile aynı 0.1 m geometride yayımlanıyor; açılan alt hücreler iki ızgarada da serbest.

Pilotlar (2026-12-05 18:05–18:46, sayılmaz):

| Aday | w150 | o150 | w130 | w120 | Haritada açıklık (w150) | Not |
|---|---|---|---|---|---|---|
| P11 = P9 + yalnız üst basamak (0.2 m harita) | 0/3 | 0/1 | 0/1 | 0/1 | 1.20 m | kuantalama |
| P12 (`15d7d14`) | **3/3** | 0/1 | 0/1 | 0/1 | 1.30 m | o150/w130 dönüşte harita 1.30→1.10 daraldı |

Diğer pilot bulguları:

- `test_sim_mapping`: P12 `4786ce7` ile 6/6 `PASSED` (EXP_NAV_009'daki ızgara geometrisi düşüşü giderildi).
- `test_sim_terrain_ditch`: P11, P12 **ve `develop` `53d1527`** aynı noktada düşüyor (x ≈ 144.9, güverte). Hendek köprüsü `develop`'ta kapalı.
  - Bu test `develop` için bir taban değil. EXP_NAV_009'un gerileme listesine taban koşusu olmadan girmişti.

**Güvenlik zinciri notu:** P12 araç kapısının okuduğu haritayı değiştiriyor (P3 + basamak kuralı). Sonuç ne olursa olsun Oğuzhan'ın onayı / ADR olmadan `develop`'a girmez.

Yalnız simülasyon. Geçit genişlikleri yer tutucudur; araç kabiliyeti iddiası değildir.

## Hipotez (koşudan önce sabitlendi, 2026-12-05 ~18:50; sonra değişmez)

Aday: **P12** (`feature/nav-gaps-p12` `4786ce7`).

1. **Geçiş:** `test_sim_terrain_gaps` w150 ×4, w180 ×2, o150 ×3 (toplam 9).
   - Bir koşu, iki yönde de `SUCCEEDED` ve hedefe ≤ 0.6 m ise geçer.
   - Ölçüt: **≥ 8/9** ve **bütün koşularda duvar teması 0**.
2. **Gerileme (P12 ×1).** EXP_NAV_009 listesi, `test_sim_terrain_ditch` hariç (`develop` tabanı düşüyor, yukarıda). 10 test:
   - slopes, mountain, mapping, survey_lidar, survey, navigation, nav_escape, plain, rough, grass.
   - P12'de düşen her test için aynı zincirin sonunda `develop` ×1 koşulur.
   - **Bir düşüş, yalnız `develop` aynı testi geçiyorsa gerileme sayılır.** Ölçüt: sayılan gerileme 0.
3. **Negatif engel.** P12 ×2 ve `develop` ×1 (aynı zincir):
   - P12'nin iki koşusu da `PASSED`;
   - gövde izi çukur/hendekte 0;
   - her tehlikede en yakın mesafe ≥ `develop` değeri − 0.10 m.
4. **Yerel denetimler:** `rover_navigation` birim testleri ve 6 doğrulayıcı.

**Yalnız yazılanlar (eşik yok):**

- w130 ×2, w120 ×1;
- `test_sim_terrain_ditch` ×1;
- her geçit koşusunda haritadaki açıklık (ızgara kaydı açık).

**Karar kuralı:**

- 1–4 geçerse P12 "simülasyonda doğrulandı" olur ve Oğuzhan'a onaya sunulur.
- Biri düşerse benimsenmez; sonuç kaydedilir.

## Ortam

- Experiment ID: EXP_NAV_011
- Tarih: 2026-12-05
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Dal: `feature/nav-gaps-p12`. Ön kayıt bu dosyanın ilk commit'i; aday kod `4786ce7`.
- Koşu: yerel Humble, `IKA-wt-r12` derlemesi, `run_sim_repeats.sh`. Zincir `~/ika_r18_runs/night/chain66.sh`, çıktı `~/ika_r18_runs/nav011/`.
- Fiziksel donanım: yok.

## Sonuç

**Karar: P12 benimsenmedi.** Ölçüt 2 (`test_sim_mapping` gerilemesi) ve ölçüt 3 (çukura en yakın mesafe) düştü. Zincir `chain66`, 2026-12-05 18:47–20:40, aday derlemesi `280a7e9` (kod `4786ce7` ile aynı).

| Ölçüt | Sonuç | Durum |
|---|---|---|
| 1. Geçiş ≥ 8/9, duvar teması 0 | **8/9**: w150 4/4, w180 2/2, o150 2/3. Duvar teması 0; gövde–duvar en küçük boşluk 0.20 m | GEÇTİ |
| 2. Sayılan gerileme 0 | 9/10 geçti. `test_sim_mapping` P12'de düştü, `develop` `53d1527` aynı zincirde geçti, yani **1 sayılan gerileme** | DÜŞTÜ |
| 3. Negatif engel | P12 ×2 `PASSED`, gövde izi 0/0. Çukur 0.98 / 0.95 m, hendek 0.87 / 1.06 m. `develop`: çukur 1.25, hendek 0.98, yani eşik çukur 1.15, hendek 0.88 | DÜŞTÜ (çukur iki koşuda, hendek 1. koşuda) |
| 4. Yerel denetimler | `rover_navigation` 61/61; 6/6 doğrulayıcı | GEÇTİ |

### Ayrıntılar

**Geçit koşuları:**

- Düşen sayılan koşu: o150 #1. Gidişte durum 6 (ABORTED), (147.75, 286.20) noktasında, geçidin önünde kaldı. Dönüş başarılı.
- Haritada açıklık (traversability, x 148.85–149.2, koşu sonu kaydı; gidiş / dönüş):

| Koşu | Gerçek | Haritada |
|---|---|---|
| w150 #1–4 | 1.50 m | 1.30/1.20, 1.20/1.20, 1.30/1.30, 1.30/1.30 |
| w180 #1–2 | 1.80 m | 1.60/1.60, 1.60/1.60 |
| o150 #1–3 | 1.50 m | 1.30/1.30, 1.40/1.20, 1.30/1.30 |
| w130 #1–2 (bilgi) | 1.30 m | 1.10/1.10, 1.20/1.10; koşular 0/2 |
| w120 #1 (bilgi) | 1.20 m | 0.90/1.00; koşu 0/1 |

- Bilgi: `test_sim_terrain_ditch` P12 ile düştü. `develop` da düşüyor (ön kayıt), sayılmaz.

**Gerileme:** slopes, mountain, survey_lidar, survey, navigation, nav_escape, plain, rough, grass `PASSED`.

- `test_sim_mapping` test_6: "obstacle cells must be lethal in traversability".
- P12 pilotunda (`chain65`) aynı test 6/6 geçmişti.
- Tek döngü içinde `fine_occ == 100` iken `fine_trav` < 100 olamaz; açılan alt hücreler iki ızgarada da serbest.
- **Olası neden (hipotez, doğrulanmadı):** test iki ızgaranın en son mesajlarını karşılaştırıyor. `/mapping/map` bir döngü önde olabilir. P12'de mesajlar 4 kat büyük (600×600), bu yüzden iki mesaj arasındaki pencere daha geniş.
- Aday düzeltme: `feature/nav-gaps-p13` `c5e76f5`.
  - İki ızgara aynı damgayla yayımlanır.
  - Test aynı damgalı çifti bekler.
  - Test, düşüşte ölümcül olmayan hücre sayısını yazar.

**Negatif engel:**

- `develop` çukur mesafesi üç zincirde 1.11 (`chain51b`), 1.06 (`chain60`), 1.25 (`chain66`). P12 0.95–0.98, P8 (EXP_NAV_009) 1.00 / 0.97.
- 0.1 m ızgara ile çukur kenarına yaklaşık 0.1 m daha yakın geçiliyor. Bu tek bir `develop` koşusunun oynaklığı değil.
- Gövde izi yine 0; ancak güvenlik payı azalıyor. Bu durum Oğuzhan'ın onayı gerektiren güvenlik zarfı sorusudur.
- Ön kayıt zayıflığı: `develop` tek koşuyla taban alındı, oysa tabanın kendisi 0.19 m oynuyor. Sonraki ön kayıtta `develop` ≥ 2 koşu ve en küçük değer kullanılmalı.

**`negcheck.py` notu:** sabit 1.0 m eşikle "violation" yazar. Ön kayıttaki kural `develop` − 0.10 m; değerlendirme bu kurala göre yapıldı.

### Sonraki

1. **P13** = P12 + damga eşleme. Yeni ön kayıtla ölçülecek. `develop` tabanı ≥ 2 koşu.
2. Çukur payı ve harita inceltmesi, 1.5 m'nin altındaki güvenlik zarfıyla birlikte Oğuzhan'a karar olarak götürülecek.
3. Dönüşte haritanın daralması (o150 1.40 → 1.20) duvarın arka yüzünün yeniden gözlenmesinden geliyor; açık sorun.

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

(koşudan sonra)

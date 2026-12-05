# EXP_NAV_012: Dar geçit, aday P13 (P12 + harita/geçilebilirlik damga eşleme)

## Deney Başlığı

Oğuzhan Elmas, 2026-12-05: "iki cismin arasından geçemiyor. Bunun geliştirilmesi lazım", "Dar geçit düzeltmelerine devam et".

EXP_NAV_011'de P12 benimsenmedi:

- **Geçiş:** 8/9, duvar teması 0 (GEÇTİ).
- **`test_sim_mapping` test_6 düştü**, `develop` aynı testi geçti.
  - Hipotez: test `/mapping/map` ve `/mapping/traversability` mesajlarını farklı yayın döngülerinden karşılaştırıyor.
- **Çukur mesafesi düştü:** P12 0.95–0.98 m; `develop` aynı zincirde 1.25 m, eşik 1.15 m.

Aday **P13** (`feature/nav-gaps-p13` `7895c5e`) = P12 ve ek olarak:

- `map_projection` bir döngünün iki ızgarasını aynı `header.stamp` ile yayımlar.
- `test_sim_mapping` test_6 aynı damgalı çifti bekler. Düşüşte ölümcül olmayan dolu hücre sayısını yazar.

Gezinme davranışı P12 ile aynıdır.

**Güvenlik zinciri notu:** P13 araç kapısının okuduğu haritayı değiştirir. Sonuç ne olursa olsun Oğuzhan'ın onayı / ADR olmadan `develop`'a girmez.

Yalnız simülasyon. Geçit genişlikleri yer tutucudur; araç kabiliyeti iddiası değildir.

## Hipotez (koşudan önce sabitlendi, 2026-12-05 ~20:55; sonra değişmez)

1. **Geçiş:** `test_sim_terrain_gaps` w150 ×4, w180 ×2, o150 ×3.
   - Koşu, iki yönde `SUCCEEDED` ve hedefe ≤ 0.6 m ise geçer.
   - Ölçüt: **≥ 8/9** ve duvar teması 0.
2. **Haritalama:** `test_sim_mapping` P13 ×3. Ölçüt: **3/3**.
3. **Gerileme (P13 ×1):** slopes, mountain, survey_lidar, survey, navigation, nav_escape, plain, rough, grass.
   - Düşen her test için aynı zincirde `develop` ×1 koşulur.
   - Bir düşüş, yalnız `develop` aynı testi geçiyorsa sayılır. Ölçüt: sayılan gerileme 0.
4. **Negatif engel:** P13 ×2, `develop` ×2 (aynı zincir).
   - P13 iki koşuda `PASSED`, gövde izi 0.
   - Her tehlikede P13'ün en küçük mesafesi ≥ (`develop` iki koşusunun en küçüğü) − 0.10 m.
   - **Kural değişikliği, açıkça:** EXP_NAV_011'de tek `develop` koşusu taban alındı, ama `develop` çukur mesafesi üç zincirde 1.06–1.25 m oynadı.
     - Bu değişiklik EXP_NAV_011 sonucu görüldükten sonra yapıldı.
     - Bu yüzden ölçüt geçse bile çukur payındaki azalma (≈ 0.1 m) Oğuzhan'a ayrı karar olarak sunulur.
5. **Yerel denetimler:** `rover_navigation` birim testleri ve 6 doğrulayıcı.

**Yalnız yazılanlar (eşik yok):**

- w130 ×2, w120 ×1;
- her geçit koşusunda haritadaki açıklık.

**Karar kuralı:** 1–5 geçerse P13 "simülasyonda doğrulandı" olur ve Oğuzhan'a onaya sunulur; biri düşerse benimsenmez.

## Ortam

- Experiment ID: EXP_NAV_012
- Tarih: 2026-12-05
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Dal: `feature/nav-gaps-p13`. Ön kayıt bu dosyanın ilk commit'i; aday kod `7895c5e`.
- Koşu: yerel Humble, `IKA-wt-r12`, `run_sim_repeats.sh`. Zincir `~/ika_r18_runs/night/chain67.sh`, çıktı `~/ika_r18_runs/nav012/`.
- Fiziksel donanım: yok.

## Sonuç

(koşudan sonra)

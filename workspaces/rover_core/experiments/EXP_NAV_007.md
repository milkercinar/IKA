# EXP_NAV_007 — Afallama: kurtarma hareketlerinin çarpışma denetimi aracın güvenlik zincirine (gerçekçi senaryo)

## Deney Başlığı

Oğuzhan Elmas, 2026-12-05 sabah: "1-evet" (EXP_NAV_003 adayının denenmesi).

Kanıt: EXP_RELEASE_005 deneme 3'teki iki düşüş de EXP_NAV_003 kilitlenmesi.

- Tarama, tam kabul koşusu: araç (4.78, −5.92)'de engel dibinde kaldı. RPP her döngüde "collision ahead" dedi, kurtarmalar düştü, 14 / 21 hedef `failed`.
- Eğim koşu 7: 25° şeridin iniş ayağında kaldı. Dönme ve geri gitme "Collision Ahead" ile düştü, görev 49 s'de iptal oldu.
- İkisinde de araç oraya sürerek gelmişti, yani arkası sürülmüş zemindi. EXP_NAV_003 adayının yapay senaryoda (aracın doğduğu yer, arkası hiç görülmemiş) düşme nedeni burada yok.

## Değişiklik (tek değişken)

`nav2_simulation.yaml` `behavior_server.simulate_ahead_time`: 2.0 → **0.0** (EXP_NAV_003 adayı `9efe7b5`, aynı satır).

- Nav2'nin `Spin` / `BackUp` davranışları kendi çarpışma benzetimini yapmaz.
- Her kurtarma hareketini aracın güvenlik zinciri denetler:
  - harita kapısı: dönüş ve geri süpürmesi, görülmemiş zemine geri gitme yasağı;
  - ön durdurma bölgesi;
  - devrilme bekçisi.
- Kontrolcü (RPP), planlayıcı ve maliyet haritaları değişmez. Yalnız simülasyon profili.

## Hipotez ve kabul ölçütleri (koşudan önce sabit, 2026-12-05 ~11:20; sonra değişmez)

Aday: `feature/nav-unlock` (`origin/develop` `7756e3f` + bu satır). Yerli Humble.

1. Yerel CI doğrulayıcıları 6/6.
2. `test_sim_survey` ×3: **3/3** (EXP_RELEASE_005 ölçüt 2).
3. `test_sim_terrain_slopes` ×10: **≥ 9/10**.
4. `test_sim_terrain_negative` ×3: **3/3**; her koşuda gövde izi çukur/hendekte 0, düşme yok. Kurtarma artık geri gidebildiği için çukur kenarında asıl güvenlik denetimi budur.
5. `test_sim_terrain_mountain` ×3: **3/3**.

Bilgi (eşiksiz):

- "Collision Ahead - Exiting" sayısı (beklenen 0), `backup completed` / `spin completed`, harita kapısı satırları;
- çukur ve hendeğe en yakın `base_link` mesafesi (EXP_NAV_006 pay ölçüsü).

Sınır: tabandaki kilitlenme seyrek (eğim ~1/10, tarama ~1/3). Bu seri her şeyden önce zarar olmadığını gösterir. Kilitlenme olursa günlükte kurtarmanın aracı çıkarıp çıkaramadığı yazılır.

Hepsi tutarsa `develop`'a girer (Oğuzhan "1-evet"). Biri düşerse girmez.

## Ortam

- Experiment ID: EXP_NAV_007
- Tarih: 2026-12-05
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Dal: `feature/nav-unlock`
- Fiziksel donanım: yok. Simülasyondur; güvenlik ya da temizlik iddiası değildir. Hiçbir zemin "güvenli" sayılmaz.

## Sonuç

@@R@@

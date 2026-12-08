# EXP_NAV_018 — Teşhis: başlangıçta afallama (planlayıcı doğuş noktasında yol bulamıyor)

## Deney Başlığı

EXP_RELEASE_006 (`sim-v0.5` adayı) eğim koşusu 7, ilk adımda (15° tepe) hiç hareket etmedi; araç doğuş noktasında (15, 0) kaldı.

**Günlükte görülenler:**
- NavFn 14 kez "Failed to create a plan from potential when a legal potential was found. This shouldn't happen." verdi. GridBased de GridBasedApproach de yol bulamadı.
- `BackUp` "unobserved ground behind" ile kesildi.

**Geçmiş:** `sim-v0.4`'ten beri 683 koşunun 146'sında bu satır en az bir kez görülüyor ve çoğunda bir sonraki planlamada düzeliyor. Bu koşuda ise doğuşta kalıcıydı.

**Hipotez (doğrulanmadı):** aracın merkez hücresi genel haritada ölümcül ya da iç teğet maliyetteydi. NavFn başlangıç hücresi engelde iken yol çıkaramıyor; arkası görülmediği için geri de gidilemiyor. EXP_NAV_017'nin geri çekilmesi burada yardım etmez, çünkü doğuşta sürülmüş iz yoktur.

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-06.
- Dayanak: "sabaha kadar otonomiyi ... en iyi duruma getir", "tamam durmadan çalış. ben yokum onayımı bekleme".
- Mod: `SIMULATION_ONLY`.

## Ön kayıt (2026-12-06 20:15, koşudan önce sabit)

- **Yalnız teşhis; aday yok, karar ölçütü yok.**
- `develop` `e563adf` (EXP_RELEASE_006 adayı) ile `test_sim_terrain_slopes` ×10 koşulur. Aynı anda `ros2 bag record` kaydı alınır: `/plan`, `/global_costmap/costmap`, `/local_costmap/costmap`, `/mapping/traversability`, `/localization/pose` (EXP_NAV_015 ile aynı konular).
- Kayıt yükü zamanlamayı değiştirebilir; bu yüzden bu koşular hiçbir sürüm ya da aday ölçütüne sayılmaz.

**Çıkarılacaklar:**
1. Başlangıçta afallama yeniden çıkarsa, o andaki genel haritada aracın merkez hücresinin ve izinin maliyeti; ölümcül hücrenin kaynağı (geçilebilirlik, engel katmanı ya da şişirme).
2. Çıkmazsa her koşunun ilk planına kadar geçen süre ve doğuşta merkez hücre maliyetinin dağılımı.

Sonuca göre ayrı bir aday deneyi önceden kaydedilir.

## Ortam

- Zincir `~/ika_r18_runs/night/chain95.sh`, EXP_NAV_017'den sonra. Çıktı `~/ika_r18_runs/nav018/` (kayıt `bag/`).

## Sapma (veriden önce, 2026-12-07 22:20)

- 12-07 sabahki `chain95` koşusu (07:25) bir koşudan sonra durdu (gece yarıda kaldı).
  - Verisi `~/ika_r18_runs/nav018/interrupted_0725/` altında; sayılmaz.
  - O tek koşu doğuşta afallamadı; 30° yaklaşma ölçütüyle (4.87 m > 4.5 m) düştü.
- Yeni zincir `~/ika_r18_runs/nav018/chain14.sh`:
  - aynı commit (`e563adf`), aynı ×10 ve aynı kayıt konuları;
  - `IKA-wt-r12` yerine `IKA-wt-surv` worktree'sinde, EXP_LOC_003 regresyonundan sonra.
- Ön kayıt değişmedi.

## Sonuç (2026-12-08 01:45): doğuşta afallama yeniden çıkmadı (0/10); merkez hücre hipotezi desteklenmedi

`develop` `e563adf`, `~/ika_r18_runs/nav018/slopes` (00:13–01:30), kayıt `nav018/bag` (627 MB). Çözümleme betiği `nav018/analyse_spawn.py`: günlük zamanları, kayıttaki ilk `/plan`, `/localization/pose` ve `/global_costmap/costmap`.

- **Eğim ×10:** 10/10 geçti. Ön kayıt gereği bu koşular hiçbir sürüm ya da aday ölçütüne sayılmaz.
- **Doğuşta afallama:** 0/10. Çıkarım 1 yapılamadı; çıkarım 2 aşağıda.
- **Doğuşta merkez hücre maliyeti:** 10/10 koşuda 0; aracın çevresindeki 7×7 hücrenin en büyüğü de 0. Hipotez (merkez hücre ölümcül ya da iç teğet) bu seride desteklenmedi.
- **NavFn "legal potential ... shouldn't happen":**
  - 10 koşunun 9'unda ilk hedefin ilk 0.7–1.6 s'sinde 6–12 satır.
  - O anda hedef hücresi (10.23, −12.00) genel haritada bilinmiyor (−1); araç henüz rampanın tepesini görmedi.
  - Koşu 10'da hiç yok.
- **İlk plan:** hatalı koşularda hedeften 4.6–5.6 s sonra; sonraki planlamada kendiliğinden düzeliyor.
- **Diğer:** tepe kilidi yok; `rejected` 0 ve harita kapısı dönüş sıfırlaması 0 (EXP_LOC_004 ile karşılaştırma için).

| Koşu | NavFn satırı | Hata süresi | İlk plan | Merkez / 7×7 en büyük | Hedef hücresi |
|---|---|---|---|---|---|
| 1 | 8 | 1.56 s | 5.61 s | 0 / 0 | −1 |
| 2 | 8 | 1.15 s | 5.30 s | 0 / 0 | −1 |
| 3 | 6 | 0.69 s | 4.64 s | 0 / 0 | −1 |
| 4 | 8 | 1.35 s | 5.30 s | 0 / 0 | −1 |
| 5 | 8 | 1.08 s | 5.13 s | 0 / 0 | −1 |
| 6 | 8 | 1.46 s | 5.41 s | 0 / 0 | −1 |
| 7 | 10 | 1.33 s | 5.48 s | 0 / 0 | −1 |
| 8 | 8 | 1.28 s | 5.23 s | 0 / 0 | −1 |
| 9 | 12 | 1.22 s | 5.17 s | 0 / 0 | −1 |
| 10 | 0 | – | hemen (önceki koşunun planı olabilir) | 0 / 0 | −1 |

**Yorum (doğrulanmadı):**
- Doğuştaki NavFn satırları, hedef bilinmeyen bölgedeyken ilk harita güncellemelerinden önceki geçici durumdur ve normalde birkaç saniyede düzelir.
- EXP_RELEASE_006 koşu 7'deki kalıcı afallamanın sebebi bu seriyle gösterilemedi. Kayıt yükü zamanlamayı değiştirmiş olabilir.
- Sıklık bu seride 0/10. Satırın kendisi `sim-v0.4`'ten beri 683 koşunun 146'sında görüldü (ön kayıt); kaçında kalıcı afallamaya dönüştüğü sayılmadı.
- **Aday deneyi açılmıyor.** Yeniden görülürse aynı kayıt konularıyla o koşu çözümlenir.

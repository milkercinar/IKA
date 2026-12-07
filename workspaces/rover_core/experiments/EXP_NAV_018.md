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

## Sonuç

(koşu sonrası)

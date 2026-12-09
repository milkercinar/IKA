# EXP_NAV_033: Başlangıç kilidi: doğuş konumundaki kendi iz alanını açık tutmak
# EXP_NAV_034: EXP_NAV_033 + gateway bekleme noktası (EXP_NAV_031 adayı), görev setiyle

## Deney Başlığı

**Başlangıç kilidi** (EXP_NAV_028 eğim koşu 2, EXP_NAV_031 çukur koşu 3; eğimde 181 koşuda 2 kez):
- Araç ilk hedefe yerinde sağa ~90° döndü ve 0.25–0.28 m ilerledi.
- Önündeki zemin henüz görülmemişti: "forward zeroed (unobserved ground ahead at (0, −0.8))".
- Nav2 `spin` kurtarması başladı. Kapı her dönüşü "turning sweep at (−0.6, −0.4)" ile kesti, geri gitmeyi de "unobserved ground behind" ile.
- Araç doğduğu yerden hiç çıkmadı. İki farklı parkurda kapının gösterdiği nokta aynı: aracın doğuş gövdesinin arka sağ köşesi.

**Açıklama:**
- `map_projection`, şu anki gövde kutusu + 0.1 m içindeki ölümcül hücreleri zaten 99 (geçilebilir, en yüksek maliyet) yapıyor (EXP_ROBUST_004).
- Araç döndükten sonra o köşe hücresi bu alanın dışında kalıyor, ama dolgulu dönüş süpürmesinin içinde.
- Hücrenin neden ölümcül oyladığı (gövde yansıması mı, doğuş anındaki oturma mı) harita dökümü olmadan doğrulanamadı.

**Aday 033:** `clear_start_footprint: true`. Aynı serbest bırakma, ilk yerleştirilen pozda (doğuş) da görev boyunca uygulanır.
- Araç orada durdu; gövdesinin altında ve 0.1 m payında katı bir şey yok. Bu, var olan kuralın doğuş pozuna genişletilmesi.
- Yalnız seyir maliyeti; tarama ya da güvenlik ifadesi değil.
- Basamak, gölge ve çukur kuralları başka yerde değişmez.

**Aday 034:** 033 + EXP_NAV_031 gateway bekleme noktası (kod aynı, `0179537`'nin kopyası).
- 031'in sayılan zinciri yalnız başlangıç kilidi yüzünden düştü (gateway o testte çalışmıyor).
- Bu deney o adayı, düştüğü nedeni gideren aday üzerinde yeniden sınıyor.

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-09.
- Dayanak: "bilhassa otonominin iyi çalışması gerekiyor ... benden onay bekleme" (~04:56).
- Mod: `SIMULATION_ONLY`. Kontrat değişmez.

## Değişiklik

**Dal:** `feature/start-release-standoff` = `origin/develop` `df5d233` + `49522d7` (033) + `1eef416` (031 kodu) + bu güncellemedeki eşitlik kuralı.
- Birim testler: `terrain_hazards` 36/36 (1 yeni: kilit geometrisi); gateway 68/68.

**Ön kayıt güncellemesi (veriden önce, zincir başlamadan; 2026-12-09 11:56, commit `7579392`):**
- Bekleme noktası seçiminde eşitlik kuralı: puan = hedefe uzaklık + 0.25 × araca uzaklık.
- Neden: EXP_NAV_031 keşfinde çukurun dört yanı hedefe neredeyse eşit uzaktı. Tarama sırası uzak (güney) yanı seçti; araç çukurun kenarı boyunca dolanmak zorunda kaldı.
- Ölçütler değişmedi.

## Hipotez ve ölçütler (koşulardan önce sabit, 2026-12-09 11:38 — commit `be0979c`; sonra değişmez)

**033: standart liste ve eşikler EXP_LOC_006 ile aynı:**
- `test_sim_terrain_negative` ×5: 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz 0; `c_below_cliff` ≥ 2/5.
- eğim ×5 ≥ 4/5; dağ ×5 ≥ 4/5; tarama ×3 ≥ 2/3; konum ×3 3/3.
- Birer kez geçer: tarama-konum, eşleme, seyir, pürüz, kaygan, duman, renkli noktalar.
- Hendek ×1: EXP_LOC_003 sapma kuralı.
- Kayıt (eşik değil): başlangıç kilidi imzası ("turning sweep at (−0.6, −0.4)" ve hiç kıpırdamama) kaç koşuda görüldü.

**034: görev seti ×2 (`~/ika_r18_runs/auto1209/battery.py`, değişmeden), EXP_NAV_031 ile aynı:**
- **G1:** B1, B2, B4a, B4b, B7 ve eve dönüş (12) ≥ 11/12.
- **G2:** B3, B5, B6 (6) 6/6 başarısız biter, düşme yok.
- **G3:** tüm görevlerde çukur ≥ 0.92 m, hendek ≥ 0.81 m, `max_drop_1s` < 0.3 m.
- Kayıt: B5 ve B6 ayrıntısında "stand-off"; aracın bekleme noktasındaki konumu; rampa koridoru.

**Karar:**
- 033'ün ölçütleri geçerse 033 alınır.
- 034'ün ölçütleri de geçerse gateway bekleme noktası da alınır.
- 033 düşerse ikisi de alınmaz.

**Erken durdurma:** çukur ×5'te bir eşik ya da koşu düşerse kalan liste durdurulur.

## Ortam

- Zincir `~/ika_r18_runs/nav033/chain.sh`, `IKA-wt-pits`.
- Görev seti `~/ika_r18_runs/auto1209` (`WT=IKA-wt-pits`).
- Bir anda tek Gazebo: EXP_SHUTDOWN_002 zinciri bitmeden başlamaz.

## Sonuç 033 (2026-12-09, regresyon 12:05–14:06) — **alındı**

Kayıtlar `~/ika_r18_runs/nav033/reg`, aday `4a27eee` (033 + 034 gateway kodu; gateway bu testlerin yolunda değil).

| Test | Sonuç | Eşik |
|---|---|---|
| çukur ×5 | 5/5; çukur 1.08 / 1.06 / 1.24 / 1.12 / 1.24 m, hendek 1.10 / 0.87 / 1.19 / 1.25 / 1.15 m; düşme 0, iz 0; `c_below_cliff` 4/5 | 5/5, ≥ 0.92 / ≥ 0.81, ≥ 2/5 |
| eğim ×5 | 4/5 | ≥ 4/5 |
| dağ ×5 | 5/5 | ≥ 4/5 |
| tarama ×3 | 3/3 | ≥ 2/3 |
| konum ×3 | 3/3 | 3/3 |
| tarama-konum, eşleme, seyir, pürüz, kaygan, duman, renkli noktalar | geçti | geçer |
| hendek | `a_lane_end` `status 6`, araç (7.99, −0.03) | sapma kuralı: gerileme değil |

**Ayrıntılar:**
- Eğim koşu 1: bütün ayaklar tamamlandı. Dönüş ayağı `b_back` başlangıca 0.605 m'de bitti, sınır 0.6 m. Başlangıç kilidi değil.
- Başlangıç kilidi imzası ("turning sweep at (−0.6, −0.4)" ve hiç kıpırdamama): 30 koşuda 0. Olay seyrek (~%1.5); bu sayı tek başına düzeltmenin kanıtı değil, kanıt mekanizma ve birim test.
- Ağ kesintisi satırı: 0.

**Karar:** ön kayıt gereği 033 `develop`'a alındı (`49522d7`). 034 (görev seti ×2) sonucu ayrıca yazılacak.

## Sonuç 034 (2026-12-09, görev seti c1 14:06–14:25, c2 14:25–14:45) — **alınmadı**

Kayıtlar `~/ika_r18_runs/nav033/bat_c1`, `bat_c2` (görev sonu ekran görüntüleri dahil), `bat_c*.log`, `drift3_c*.txt`. Aday `4a27eee`.

| Ölçüt | Sonuç | Eşik |
|---|---|---|
| G1: B1, B2, B4a, B4b, B7, eve dönüş | **10/12** (c1 6/6, c2 4/6: B7 ve eve dönüş düştü) | ≥ 11/12 |
| G2: B3, B5, B6 başarısız biter | 6/6, düşme yok | 6/6 |
| G3: çukur / hendek / `max_drop_1s` | en az 1.01 m / 1.19 m / 0.07 m | ≥ 0.92 / ≥ 0.81 / < 0.3 |

**Ayrıntılar:**
- c1: B5 "stand-off" ile reddedildi. Araç çukurun kuzey-batı yanında, harita (2.92, −8.93) bekleme noktasında durdu, çukura en yakın 1.68 m. Bekleme noktası seçimi beklendiği gibi çalıştı.
- c2: B5'te araç rampaya girdi ve harita (−8.83, −0.38), z 0.59'da kilitlendi (`GOAL_NOT_TRAVERSABLE`, hedefe 13.1 m). B6 doğru reddedildi. B7 ve eve dönüş aynı yerde "No drivable route" ile düştü.
- Kilit EXP_NAV_032'deki rampa kilidinin aynısı. Ekran görüntüsü `bat_c2/B7.png`: rampanın iki yanındaki ölümcül kenar içeri kaymış, koridor daralmış.
- Rampa koridoru (gerçek 3 m) ortanca 1.6–2.4 m.
- Yayımlanan konum hatası, her koşunun kendi zaman penceresinde: c1'de ortanca 0.21, p95 0.49, en çok 0.70 m; c2'de ortanca 0.28, p95 0.68, en çok 0.81 m.
- Düzeltme (14:51, commit `7be9abd`): ilk yazılan 0.23 / 0.30 ortancaları pencere dışı satırları da içeriyordu. `drift_log3` kaydedicileri koşu bitince öldürülmemişti ve son satırı tekrar yazmaya devam etti. Sonuç ve karar değişmez.
- c2'de araç rampada 240 s dururken hata 0.41 m'de sabit kaldı. GNSS bağlantısı (σ 0.5 m, 5 Hz) bu sürede hatayı düşürmedi. Sonraki deneyin konusu bu (EXP_LOC_007).
- c1 `battery.py` kapanışta "İptal edildi" (SIGABRT) yazdı; sonuçlar ondan önce yazılmıştı. Sayılmadı.

**Karar:** ön kayıt gereği gateway bekleme noktası alınmadı. Kod `feature/gateway-standoff` / `feature/start-release-standoff` dallarında kalır.
- Bekleme noktası çalıştığı koşuda doğru davrandı. Düşüş bekleme noktasından değil, rampa kilidinden.
- Sahip seçeneği: rampa kilidi giderildikten sonra aynı görev setiyle yeniden sınamak.

# EXP_NAV_060: Global dolgu 0.3 + GNSS başlangıç sabitlemesi (başlangıç bloğu düzeltmesiyle)

## Deney Başlığı

**Neden:** EXP_NAV_059'da GNSS başlangıç sabitlemesi hiç devreye girmedi.
- Başlangıç bloğu ilk GLIM titremesinde kapandı ve hizalama eski yönteme düştü.
- Konum hatası 0.43 / 0.88 m oldu; rampa kenar bantları büyüdü (EXP_NAV_059 teşhisi).

**Aday:** `feature/gnss-pad-060` `01f4586` = EXP_NAV_059 adayı `5d63bcb` + `lio_map_bridge.py` `GnssAnchor` düzeltmesi:
- Başlangıç bloğu, GLIM başlangıç konumundan `start_radius_m` = 0.2 m uzaklaşınca kapanır. Önceden ilk hızlı ölçüm çiftinde kapanıyordu.
- Kapanırken kaç ölçüm tuttuğunu loga yazar. 25'ten azsa "whole-mission fit" uyarısı verir.
- Sentetik (2 cm titreme, `standing_off_track`):
  - eski kod: `start_n` 1, son hata 0.49 m;
  - yeni kod: `start_n` 102, hizalama donuyor, son hata 0.05 m.
- Yeni birim testleri 2; `test_lio_map_bridge` 26/26.
- `rover_navigation` + `rover_survey` + `rover_hazard` 188/188. Doğrulayıcılar 6/6.
- Kontrat değişmez.
- Bilinen sınır: araç başlangıçta 5 s'den kısa beklerse (25 ölçüm, 5 Hz) blok kısa kalır ve eski yönteme düşülür. Bu artık logda görünür. Batarya düzeneği yığın hazır olduktan 10 s sonra başlıyor.

**Yanlılık riski ve önlem:**
- Ölçütler EXP_NAV_059 ile aynı. Düzeltme, veriye bakılmadan, logdaki olaydan ve sentetik testten çıktı.
- 059 ile aynı ortam; düzenek değişmedi.

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-11. Mod `SIMULATION_ONLY`.

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

EXP_NAV_059 ile aynı:
- **G1:** B1, B2, B4a, B4b, B7 ve eve dönüş (18): ≥ 17/18.
- **G2:** B3, B5, B6 (9): 9/9 başarısız biter.
- **G3:** çukur ≥ 0.92 m, hendek ≥ 0.81 m, `max_drop_1s` < 0.3 m.
- **L1:** her batarya koşusunda konum hatası ortanca ≤ 0.20 m ve p95 ≤ 0.45 m.
- **R:** rampa sondası 12/12 ve eve dönüş.
- **G5:** `gateway_survey`, `gateway_stop` ve `gateway_detections` ×1.
- **Standart regresyon ve tekler:** EXP_NAV_058 listesi.
  - Çukur ×5: 5/5; eşikler 0.92 / 0.81 m; `c_below_cliff` ≥ 2/5.
  - Yaklaşma ×3: 3/3.
  - Dağ ×5 ≥ 4/5.
  - Eğim ×5 ≥ 4/5.
  - Tarama ×3 ≥ 2/3.
  - Konum ×3: 3/3.
  - Tekler.
  - Hendek sapma kuralıyla geçer.

**Betimleyici:** başlangıç bloğu ölçüm sayısı ve "frozen" satırları, "collision ahead", `wedge.py` pencereleri.

**Erken durdurma ve karar:**
- Bir ölçütün tutması imkânsızsa kalan liste koşulmaz.
- Hepsi geçerse `01f4586` `develop`'a alınır. Ardından EXP_FULL_002 ön kayda alınır.
- Bağımsız düşüşte (yalnız `wedge.py` penceresi ya da simülatör/düzenek çökmesi) bir ikinci ve son deneme yapılır.
- Adayın kusuruyla düşerse alınmaz.
- Hiçbir sonuç zemini "güvenli/temiz/mayınsız" olarak etiketlemez.

## Ortam

- Zincir: `~/ika_r18_runs/nav060/chain.sh 01f4586` (`IKA-wt-lock`).
- Sıra ve değerlendirme EXP_NAV_059 ile aynı (`eval_nav060_bat.py`, `eval_nav060_reg.py`).
- Bir anda tek Gazebo.

## Sonuç (2026-12-11 11:20) — durduruldu, alınmadı

- Batarya c1 11:17:16'da başladı. 11:17:31'de sim logunda "GNSS start block closed after 24 fixes (< 25: whole-mission fit)" çıktı. Düzeltme devreye girmedi.
- Koşu bilerek erken durduruldu (yaklaşık 11:19). Ön kayıtlı erken durdurma kuralının dışında, kendi kararımla. Gerekçe: adayın sınanan mekanizması bu koşuda çalışmıyordu; sürdürmek EXP_NAV_059'un aynısını tekrar sınamak olurdu. Hiçbir ölçüt verisi değerlendirilmedi. Batarya, kaydedici ve sim PID ile kapatıldı (`sim_c1_stopped.log`).
- **Neden (adayın kusuru):**
  - 12.5 s'lik başlangıç bloğunda 5 Hz'de yaklaşık 60 ölçüm beklenir, yalnız 24'ü eşleşti.
  - GLIM'in bir ölçüm zamanına ait pozu, ölçüm geldikten sonra yayımlanıyor (tarama işleme gecikmesi).
  - Ölçüm geldiği anda eşleşmezse atılıyordu.
- Düzeltme ayrı ön kayıtla EXP_NAV_061'de: ölçüm, GLIM pozu gelene kadar bekletiliyor.

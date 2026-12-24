# ADR taslağı — GNSS/RTK kalitesi yer istasyonunda ve WGS84 konumun açılma kapısı (TESLIM H5)

Status: Proposed (taslak, 2026-12-23). Kabul edilmedi; `DECISIONS.md`'ye girmedi.
- Takvim sahip kararıdır (Oğuzhan, 2026-12-23): Ocak'ta, 31 Aralık yazılım kabulünden sonra, ADR ile.
- O güne kadar sözleşme değişmez; yer istasyonunun "RTK: bilinmiyor" gösterimi doğrudur.
- Kabul için Oğuzhan (Rover Core) ve Zeynep (Ground Station) birlikte karar verir (`DECISION_AUTHORITY.md`, "RTK kalitesi").

## Context

- **MQTT tarafı:** `telemetry/pose` 1.0.0'da fix kalitesi alanı yok.
  - WGS84 yükü şemada var (`coordinate_system: wgs84`, `latitude_deg`, `longitude_deg`), ama kapalı: "GNSS/RTK yolu ve kalite politikası kabul edilene kadar" (`ROVER_COMMUNICATION_INTERFACE_V1.md`, Gateway pose policy).
  - Yer istasyonu mutlak konumu yalnız `rtk_fixed` ile açıyor. Bugün WGS84 hedefi `409 WGS84_DISABLED` alıyor; ekranda "RTK: bilinmiyor".
- **ROS tarafı:** tek GNSS konusu `/sensors/gnss/fix` (`sensor_msgs/msg/NavSatFix`, `gnss_link`; tüketici `lio_map_bridge`).
  - `NavSatStatus` yalnız `NO_FIX / FIX / SBAS_FIX / GBAS_FIX` taşır. **RTK float ile fixed'i ayırmaz.** `GBAS_FIX`'i "RTK" diye okumak sürücüye göre değişir; güvenilmez.
- **Donanım:** GNSS adayı Holybro UM982 (çift anten) + ayrı RTK düzeltme kaynağı (kendi baz istasyonu, ADR 2026-12-04). Envanterde değil, ölçülmedi.
- **Simülasyon:** Gazebo GNSS'inde RTK kavramı yok. Kural: sahte `FIX` üretilmez.

## Decision (öneri)

1. **MQTT, telemetri (ek, geriye uyumlu tasarım):** `telemetry/pose` `data`'ya isteğe bağlı `gnss` nesnesi; şema 1.0.0 → 1.1.0.
   - `fix`: `unknown | no_fix | single | dgps | rtk_float | rtk_fixed | simulated` (zorunlu, nesne varsa).
   - `age_s`: son GNSS çözümünün yaşı (isteğe bağlı).
   - `satellites`, `hdop`: isteğe bağlı, kaynak veriyorsa.
   - Hem `local_map` hem `wgs84` yükünde aynı nesne. Alan yoksa anlamı "bilinmiyor"dur (bugünkü davranış).
   - **Dikkat:** şemada `additionalProperties: false` var. Eski şemayla doğrulayan tüketici yeni alanı reddeder. Sıra: önce yer istasyonu ve Fake Rover 1.1.0'ı kabul eder, sonra Gateway alanı yayınlar (MQTT 1.2.0'daki `mapping_cloud` sırasıyla aynı).
2. **`simulated`:** Gazebo'da Gateway `fix: simulated` gönderir. Yer istasyonu bunu "simülasyon (RTK değil)" diye gösterir. `rtk_fixed` sayılmaz, mutlak konumu açmaz.
   - Simde WGS84 yolunu sınamak için açık bir test parametresi önerilir (yalnız `ROVER_MODE=gazebo`, varsayılan kapalı). Yükte `simulated` görünür.
3. **ROS tarafı (iki seçenek; sürücü seçilince karar):**
   - **A (önerilen):** `/sensors/gnss/fix` aynı kalır. Kalite, sürücünün ham çıktısından (NMEA GGA kalite: 4 fixed, 5 float) yeni bir konuyla gelir. Konu adı ve mesaj türü sözleşmeye ADR ile eklenir (ROS 1.6.0 → 1.7.0). Özel mesaj yerine standart tür tercih edilir.
   - **B:** `NavSatStatus` + kovaryans eşiğiyle tahmin. Önerilmez: float/fixed ayrımı güvenilmez.
4. **WGS84 açılma kapısı (Gateway):** WGS84 yükü yalnız şu üçü birlikteyken yayınlanır:
   - `fix == rtk_fixed`;
   - `age_s` ≤ eşik (sahada ölçülerek belirlenir);
   - georeference (harita ↔ WGS84 hizası) kabul edilmiş.
   - Aksi halde yalnız `local_map` gider ve iki konum hiçbir zaman sessizce karıştırılmaz (mevcut kural).
5. **Sözleşme etkisi:** MQTT 1.2.0 → 1.3.0 ve `telemetry_pose` 1.0.0 → 1.1.0 (ek). ROS etkisi seçenek A'ya bağlı (1.7.0). Örnekler, sahte araç ve sözleşme testleri aynı teslimde.
6. **Anlam:** RTK kalitesi konum doğruluğudur. Zeminin güvenli/temiz olduğu anlamına gelmez; mayın farkında tarama dili değişmez.

## Consequences

- Sahada operatör konumun mutlak mı (RTK fixed), yaklaşık mı, simülasyon mu olduğunu ekranda görür. WGS84 hedefler ancak RTK fixed iken açılır.
- Gerçek değerler UM982 ve baz istasyonu gelip ölçülmeden verilmez (yaş eşiği, uydu sayısı, HDOP).
- Zeynep'in işi: şema 1.1.0 tüketicisi, Fake Rover senaryoları (`rtk_float`, `rtk_fixed`, `no_fix`, `simulated`), ekran metinleri.

## Açık sorular (kabulden önce)

- UM982 için ROS sürücüsü hangisi, kaliteyi hangi biçimde veriyor? Seçenek A'nın konu adı buna göre yazılır, uydurulmaz.
- Baz istasyonu bağlantısı (NTRIP mi, telsiz mi) ve düzeltme yaşının gösterimi.
- `heading_deg` çift antenden mi gelir? O zaman heading kalitesi de ayrı alan mı olur?

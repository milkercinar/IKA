# TURAN Ground — Teslim paketi (W14)

deadlines.pdf Ground W14: "UI/backend şeması, metrikler, açık hatalar ve kullanım kılavuzunu teslim et."
Sahibi: Zeynep Çakır. Durum tarihi: 2026-12-17 (31 Aralık yazılım dondurmasından önceki son güncelleme). Bu sayfa teslimin giriş noktasıdır.

| Teslim | Dosya |
|---|---|
| Kullanım kılavuzu | [KULLANIM_KILAVUZU.md](KULLANIM_KILAVUZU.md) |
| Demo paketi ve kaynak etiketleri | [DEMO_PAKETI.md](DEMO_PAKETI.md) |
| HTTP şeması (OpenAPI 3) | [backend/openapi.json](backend/openapi.json) |
| UI sözleşmesi (dondurulmuş) | [UI_CONTRACT_FREEZE.md](UI_CONTRACT_FREEZE.md), `backend/tests/test_ui_contract.py` |
| Rota ve gövde ayrıntısı | [backend/README.md](backend/README.md), ekran: [frontend/README.md](frontend/README.md) |
| Gateway (Fake / Gazebo / fiziksel) | [gateways/README.md](gateways/README.md) |
| Deney kayıtları | `workspaces/ground_station/experiments/EXP_GCS_004…009.md` + `raw/` |
| Bu sürümde neler var | aşağıda 1b |

## 1. Mimari (kısa)

```text
Tarayıcı (React + Vite) --HTTP /api, WebSocket /ws--> Backend (FastAPI, tek RoverTransport)
    --MQTT (registry 1.2.0, şemalar 1.0.0)--> Fake Rover | Gazebo rover_gateway | fiziksel rover_gateway
Kamera: MediaMTX WHEP (WebRTC) -> tarayıcı; video MQTT'ye girmez.
```

- Sağlayıcı değişimi yalnız ayardır: `GS_GATEWAY=<ad>` -> `ground_station/gateways/<ad>.env`. Kod, rota ve ekran aynı kalır (EXP_GCS_003 backend yarısı, EXP_GCS_007).
- Backend ROS/DDS kullanmaz. MQTT sözleşmesi ve şemalar Ground Station'ın değil, yalnız okunur (`compatibility/mqtt_contract.yaml`, `interfaces/schemas/`).

## 1b. W14'ten sonra eklenenler (Aralık 2026)

Hepsi UI sözleşmesine yalnız ekleme ya da yalnız ekran değişikliğidir; MQTT 1.2.0 ve şemalar değişmedi (ayrıntı `UI_CONTRACT_FREEZE.md` "Additive changes").

| Görev | PR | Ne |
|---|---|---|
| GS-LIVE-MAP-001 | #64 | Canlı 3B harita (MQTT 1.2.0 `mapping_cloud`) |
| GS-FAILURE-REASONS-001 | #65 | Başarısızlık sebepleri Türkçe; `backpack` "Sırt çantası" |
| GS-MEASURE-3D-001 | #66 | 3B haritada mesafe ve alan ölçme (yalnız ekran) |
| GS-REPORT-EXPORT-001 | #67 | Görev raporu PDF/CSV |
| GS-MISSION-DB-001 | #71 | Görevler, rapor verisi ve olaylar SQLite'ta (H3 kapandı) |
| GS-SMALL-FIXES-001 | #72 | `GS_NO_ANSWER_S` (H2), dışarıya açma koruması `GS_HTTP_REMOTE` (H4) |
| GS-SURVEY-HISTORY-001 | #73 | Rota revizyonları ve şüpheli nokta geçmişi silinmeden; raporda iki bölüm |
| GS-FAKE-SCENARIOS-002 | #74 | Fake Rover'da 8 senaryonun hepsi (gürültülü/çift mesaj, bozuk dedektör, konum kaybı eklendi); sağlık kodları Türkçe |
| GS-AREA-3D-001 | #75 | Tarama alanını 3B haritada çizme |
| GS-TURAN-DAY-001 | #76 | TURAN uyanınca Gazebo tekrarları tek komut (`tools/turan_day.py`), EXP_GCS_009 |
| GS-DOG-LABEL-001 | #77 | Tespit panelinde `dog` = "Köpek" (2026-12-24 kaldırıldı: AI sınıfı plandan çıktı, GS-DOG-LABEL-REMOVE-001) |
| GS-HANDOFF-UPDATE-001 | bu PR | Bu sayfa, demo paketi, kılavuz ve teslim klasörü güncel |

## 2. UI/backend şeması

**HTTP:** 19 rota, `backend/openapi.json` içinde (parametreler, istek gövdeleri, hata gövdeleri). Dosya koddan üretilir ve `tests/test_handoff.py` kodla aynı olduğunu, her rotanın `UI_CONTRACT_FREEZE.md`'de yazdığını denetler. Yeniden üretmek: `ground_station/backend` klasöründe `uv run --locked python -m gs_backend.schema_export`. Çalışan backend aynı şemayı `http://127.0.0.1:8000/docs` adresinde gösterir.

**WebSocket `/ws`** (OpenAPI'de yok, burada ve `test_ui_contract.py`'de sabit):

| Mesaj | Alanlar | Ne zaman |
|---|---|---|
| `snapshot` | `snapshot` (= `GET /api/rover`), `events` (son 200 olay) | Bağlanınca ve her yeniden bağlanışta ilk mesaj |
| `rover_message` | `topic` (konu anahtarı, ör. `telemetry_status`), `message` (şemadan geçmiş tam rover mesajı) | Her kabul edilen rover mesajında |
| `command_sent` | `topic` (ör. `command_navigate`), `message` (yayınlanan komut zarfı) | Backend bir komut yayınlayınca |
| `broker` | `connected` (true / false) | Broker bağlantısı değişince |
| `event` | `event` (aşağıdaki olay nesnesi) | Her yeni olayda |

**Olay nesnesi** (`GET /api/events`, `/ws event`, `backend/logs/events.jsonl`):
`id`, `time` (ISO 8601 UTC), `kind`, `category` (`link` / `command` / `mission` / `data` / `system`), `level` (`info` / `warn` / `error`), `text` (Türkçe), isteğe bağlı `mission_id`, ve W14'te eklenen `source` (`fake` / `gazebo` / `physical` / `unknown`). `source` eklemesi geriye uyumludur (eski satırlarda yoktur); UI sözleşmesindeki sabit alanlar değişmedi.

**Hata kodları** (gövde `{"detail": {"error": KOD, ...}}`): `SCHEMA_INVALID`, `POLYGON_INVALID`, `BROKER_DISCONNECTED` (503, komut bekletilmez), `GNSS_FIX_LOW`, `WGS84_DISABLED`, `PHYSICAL_MOTION_BLOCKED` (409), `DRAFT_NOT_FOUND`, `DRAFT_NOT_READY`, `DRAFT_ALREADY_DECIDED`, `DRAFT_EXPIRED`, `CLOUD_FILE_NOT_FOUND`, `BAG_FILE_NOT_FOUND`.

**Ayar anahtarları:** depo kökü `.env` (`ROVER_ID`, `MQTT_*`, `GS_*`, `VIDEO_TRANSPORT`) ve Gateway dosyaları (yalnız `ROVER_ID`, `MQTT_HOST/PORT/USERNAME/PASSWORD/TLS/CA_FILE/TLS_INSECURE`, `VIDEO_TRANSPORT`, `GS_VIDEO_URL`).

## 3. Metrikler

Hepsi kayıtlı eşiklerle, eşikler koşudan önce sabitlendi. Kaynak sütunu [DEMO_PAKETI.md](DEMO_PAKETI.md) sözlüğündedir.

| Deney | Kaynak | Ne ölçüldü | Sonuç |
|---|---|---|---|
| EXP_GCS_001 | GAZEBO | Backend'den alan taraması (tarayıcısız) | PASSED 6/6; tarama 625–640 s, anomali hatası 0.13–0.16 m, reddedilen 0 |
| EXP_GCS_002 | GAZEBO | Backend'den git / eve dön | PASSED 3/3 |
| EXP_GCS_003 | FAKE + GAZEBO | Aynı backend iki sağlayıcıda | Backend kodu değişmeden iki sağlayıcı; Gazebo PASSED, Fake Bulgu 1 -> EXP_GCS_004 |
| EXP_GCS_004 | FAKE | Fake eşitlik düzeltmesi, EXP_GCS_003 ölçütleri | PASSED 3/3 |
| EXP_GCS_005 | FAKE, tek bilgisayar | Rover -> ekran gecikmesi, komut yanıtı, süreklilik | PASSED; rover -> WS p95 10.1 ms (A) / 9.6 ms (B nodelay), durdur -> cancelled p95 10.0 / 11.2 ms, 673 mesajda kayıp 0 |
| EXP_GCS_006 | FAKE, tek bilgisayar | Uçtan uca demo, kullanıcı hataları, rover/broker kesintisi, video | PASSED 46/46 |
| EXP_GCS_007 | FAKE (fiziksel uç provası) | Gateway adres ayarı, TLS + şifre, hareket kilidi, UI sözleşmesi | PASSED 24/24 |
| EXP_GCS_009 | FAKE, tek bilgisayar (bulut) | Komut -> ilk yanıt süresi, `GS_NO_ANSWER_S` önerisi (H2) | Fake: en yavaş 0,014 sn -> öneri 10 (varsayılan). Gazebo: TURAN uyanınca `turan_day.py` |
| EXP_GCS_008 | FAKE, tek bilgisayar | Bağlantı kopması operatör görünürlüğü, ekran kaydı | PASSED 12/12; rover/broker/backend kesintisi, dönüşü, unutulan görev (H1) ve backend yeniden açılınca görevin veritabanından gelmesi (H3, S7b) ekranda görüldü |

Fiziksel rover ile ölçüm yoktur (W11–W13).

## 4. Açık hatalar ve sınırlar

Numara sabittir; kapanan satır silinmez, "kapandı" yazılır.

| No | Konu | Etki | Durum / sahibi |
|---|---|---|---|
| H1 | Rover yeniden başlayıp görevi unutursa (Fake Rover süreci kapandı ve açıldı) Ground Station o görevi "sürüyor" göstermeye devam eder; rover kartı aynı anda "Beklemede" der. EXP_GCS_008 S3'te görüldü | Operatör çelişkili iki bilgi görür | KAPANDI (GS-H1-ORPHANED-001): rover 5 sn `idle` bildirip görevden söz etmezse görev "sonuç gelmedi" olur, aktif sayılmaz, olay kaydında uyarı; EXP_GCS_008 S3b. Fiziksel roverın yeniden başlama davranışı Rover Core ile netleşmeli |
| H2 | Komuta 10 sn'de yanıt gelmezse "yanıt yok" uyarısı; Gazebo'nun görev yanıtı 10 sn'yi aşarsa erken görünebilir | Yanlış alarm (geç yanıt notu siler) | KAPANDI (GS-SMALL-FIXES-001): süre `GS_NO_ANSWER_S` ile ayarlanır (3–120 sn, varsayılan 10). Gazebo'nun gerçek yanıt süresi TURAN uyanınca ölçülüp değer seçilecek: ölçüm aracı hazır (`tools/answer_time.py`, EXP_GCS_009; tek komut `tools/turan_day.py`) |
| H3 | Görev geçmişi yalnız bellekte; backend yeniden açılınca görev listesi boşalır (olay kaydı dosyada kalır) | Uzun sahada geçmiş kaybı | KAPANDI (GS-MISSION-DB-001): görevler, rapor verisi ve olaylar SQLite dosyasında (`backend/logs/missions.sqlite3`, `GS_DB`); backend yeniden açılınca liste ve eski görevlerin raporu yerinde, EXP_GCS_008 S7b |
| H4 | HTTP/WS'de kimlik doğrulama ve rol yok; backend varsayılan olarak yalnız 127.0.0.1'i dinler | Başka bilgisayardan erişim açılırsa herkes komut gönderebilir | AÇIK, rol/yetki TBD. Koruma eklendi (GS-SMALL-FIXES-001): `GS_HTTP_HOST` bu bilgisayar dışında bir adres olursa backend açılmaz; bilerek açmak için kabukta `GS_HTTP_REMOTE=allowed` |
| H5 | MQTT sözleşmesinde RTK fix alanı yok; mutlak (WGS84) konum hep kapalı, WGS84 hedefi 409 | Sahada yalnız local_map | AÇIK, Rover Core / ADR. Hazırlık: GS-RTK-PREP-001 (MQTT 1.3.0 önerisi `gnss` + `navigation_georeference`; GS ve Fake Rover hazır, `--rtk`), Oğuzhan onayı bekleniyor |
| H6 | Canlı 3B harita aktarımı yok; 3B bulut örnek dosya, yeri sahneyle örtüşmeyebilir | 3B sekmesi canlı değil | KAPANDI (GS-LIVE-MAP-001, PR #64, ADR 2026-12-03): MQTT 1.2.0 `mapping/cloud`, ekranda canlı harita; Gazebo'da canlı deneme TURAN uyanınca |
| H7 | Gazebo kamerası yok (RTSP yayıncısı ve VIDEO_TRANSPORT ADR'ı) | Gazebo demosunda kamera paneli boş | AÇIK, Rover Core (Oğuzhan) |
| H8 | TURAN'da (GPU yok) model + Nav2 birlikte kararsız; tarama modelsiz koşuldu | Gazebo'da canlı tespit + tarama birlikte gösterilemiyor | AÇIK, donanım |
| H9 | Gecikme ve kesinti ölçümleri tek bilgisayarda; Tailscale/saha ağı ölçülmedi | Gerçek ağ gecikmesi bilinmiyor | AÇIK, W11–W13 |
| H10 | Fiziksel Gateway değerleri (adres, TLS/şifre, ROVER_ID, video) yok | Fiziksel bağlantı denenemez | AÇIK, Rover Core (HANDOFF 2026-12-02) |
| H11 | EXP_GCS_005/006/008'in Gazebo tekrarı yapılmadı | Gazebo için yalnız EXP_GCS_001–003 kanıtı | AÇIK, Gazebo açık bir makinede (TURAN ya da Oğuzhan'ın bilgisayarı) tek komut: `tools/turan_day.py` (EXP_GCS_007 denetimi, 009, 005, 006 demo + errors; Fake Rover ile 6/6 denendi, 2026-12-22). EXP_GCS_005 canlı 3B haritayı (`mapping_cloud`, yalnız HTTP) artık kayıp saymaz (GS-ANY-COMPUTER-001). EXP_GCS_008 Gazebo'da bilerek tekrarlanmaz: rover sürecini öldürmeyi gerektirir, TURAN'da hiçbir şey durdurulmaz |

Bilinen ama hata olmayan davranışlar: aynı rover için iki backend aynı anda açılırsa ikisi aynı MQTT istemci kimliğini kullanır ve birbirini broker'dan düşürür (tek Ground Station varsayımı; EXP_GCS_009 bulgusu); ekrandaki Durdur fiziksel E-stop değildir; fiziksel uçta hareket komutları güvenlik kabulüne kadar bilerek reddedilir; "güvenli" sözcüğü bilerek hiç kullanılmaz.

## 5. Testler

| Paket | Komut (klasörü) | Durum |
|---|---|---|
| Backend | `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 uv run --locked pytest -q` (`ground_station/backend`) | 2026-12-17: 266 passed (bulut); Mac sayıları her PR'da |
| Fake Rover | `uv run --locked pytest -q` (`ros2_ws/src/rover_mock/standalone`) | 2026-12-17: 50 passed (bulut ve Mac, #74) |
| Ekran | `npx vitest run` ve `npm run build` (`ground_station/frontend`) | 2026-12-17: 149 passed + build (bulut) |
| Demo araçları | `gs_e2e_check.py`, `gcs_latency.py`, `gateway_check.py`, `gs_screen_record.py`, `answer_time.py`, `turan_day.py` (`ground_station/tools`) | EXP kayıtlarında |

## 6. Sonraki sahip için

- Önce [KULLANIM_KILAVUZU.md](KULLANIM_KILAVUZU.md) 3. bölümle Fake Rover'da her şeyi aç, sonra Ayarlar sekmesindeki "Veri kaynakları"na bak.
- Değişiklik kuralı: UI sözleşmesi yalnız hata düzeltmesi ya da kabul edilmiş ADR ile değişir; değişiklik aynı PR'da `UI_CONTRACT_FREEZE.md`'ye yazılır ve `openapi.json` yeniden üretilir.
- Her görevde `workspaces/ground_station/ACTIVE_TASK.md`, `STATUS.md`, `WORKLOG.md` ve `people/zeynep_cakir/AI_WORKLOG.md` güncellenir (depo kuralı).

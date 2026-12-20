# TURAN Ground — Demo paketi ve kaynak etiketleri (W14)

deadlines.pdf Ground W14: "Son demo paketinde Fake/Gazebo/Physical kaynaklarını açık etiketle."
Bu sayfa Ground Station'ın bütün demo kanıtlarını **kaynağıyla** listeler. Bir kanıt yalnız yazdığı kaynak için geçerlidir: Fake Rover'da geçen bir kontrol Gazebo ya da fiziksel rover için kanıt değildir.

## Kaynak sözlüğü

| Etiket | Kaynak | Ne kanıtlar | Ne kanıtlamaz |
|---|---|---|---|
| **FAKE** | Fake Rover (`ros2_ws/src/rover_mock/standalone`), tek bilgisayar, L0 | Ground Station'ın sözleşmeye uyan her mesajı doğru işlediğini, hata ve kesinti davranışını | Fizik, Nav2, gerçek sensör, gerçek ağ |
| **GAZEBO** | Gazebo + Nav2 + `rover_gateway` (TURAN), aynı MQTT sözleşmesi | Sağlayıcı değişince Ground Station kodunun değişmediğini, simüle sensörlerle uçtan uca akışı | Gerçek araç, gerçek RTK, saha ağı |
| **FİZİKSEL** | Fiziksel rover, `runtime_mode: real` | Gerçek araç davranışı | — |
| **ÖRNEK** | Kayıtlı örnek dosya (AI paketi, bag) yeniden oynatma | Ekranın o veri biçimini gösterebildiğini | Canlı akış |

## Etiketler nerede yazar

- **Ekran:** üst çubukta `KAYNAK: FAKE / GAZEBO / FİZİKSEL / KAYNAK ?`; rover kartında, kamera panelinde (`KAMERA …` ve `TESPİT …`), 3B haritada (canlı haritada rover etiketi, örnek dosyada `ÖRNEK`) ayrı etiket; Ayarlar sekmesinde "Veri kaynakları" listesi. Kural `ground_station/frontend/src/sources.ts`: roverın kendi `runtime_mode`'u kazanır, rover duyulmadan Gateway dosyasının adı, ikisi de yoksa "bilinmiyor" (tahmin yok).
- **Olay kaydı:** backend her olaya `source` alanı yazar (`fake` / `gazebo` / `physical` / `unknown`); ekranın "İndir" CSV'sinde ikinci sütun `source`, ekranın kendi bağlantı olayları `ekran`.
- **Ekran kaydı:** `gs_screen_record.py` her adıma alt yazı ve köşeye "EXP_GCS_008 · Fake Rover · tarih" damgası koyar.
- **Deney kayıtları:** her `EXP_GCS_*.md` "Digital-twin fidelity" / host satırında kaynağı yazar.

## Kanıt listesi

| No | Kanıt | Kaynak | Tarih | Sonuç | Nerede |
|---|---|---|---|---|---|
| 1 | Fake Rover sözleşme ve senaryo testleri (navigate, stop, return_home, survey senaryoları) | FAKE | 2026-10-18 → 2026-12-02 | Testler geçiyor | `ros2_ws/src/rover_mock/standalone/tests` |
| 2 | Gazebo'dan Mac ekranına salt okunur köprü (W04 ilk kanıt) | GAZEBO | 2026-11-07 | Çalıştı | `workspaces/ground_station/STATUS.md` (GS-SIM-BRIDGE-001) |
| 3 | Gazebo sürüş kaydı `demo_drive_20261108` (101 s, 14 topic) CSV/Excel | GAZEBO (kayıt) | 2026-11-11 | Çevrildi | `ground_station/tools/bag_to_csv.py`, Kayıtlar paneli |
| 4 | EXP_GCS_001 backend'den Gazebo taraması | GAZEBO | 2026-11-24 | PASSED 6/6 | `workspaces/rover_core/experiments/EXP_GCS_001.md` |
| 5 | EXP_GCS_002 backend'den git / eve dön | GAZEBO | 2026-11-24 | PASSED 3/3 | `workspaces/rover_core/experiments/EXP_GCS_002.md` |
| 6 | EXP_GCS_003 aynı backend, iki sağlayıcı | FAKE + GAZEBO | 2026-11-24 | Gazebo PASSED; Fake Bulgu 1 (EXP_GCS_004'te kapandı) | `workspaces/rover_core/experiments/EXP_GCS_003.md` |
| 7 | G03 provası (alan, tarama, şüpheli nokta, olay kaydı, 3B, broker kesintisi) | FAKE | 2026-11-26 | Çalıştı | `workspaces/ground_station/STATUS.md` (GS-G03-REHEARSAL-001) |
| 8 | G03 Gazebo taraması: GS'den çizilen alan, completed %100, 8/10 m², 1 şüpheli küme | GAZEBO | 2026-11-30 | Çalıştı (model kapalı) | `workspaces/ground_station/WORKLOG.md` (GS-G03-GAZEBO-001) |
| 9 | Canlı model tespitleri GS ekranında (RF-DETR, İnsan %94, İşaret nesnesi %92) | GAZEBO | 2026-11-30 | Doğrulandı | `workspaces/ground_station/WORKLOG.md` (GS-LIVE-DETECTIONS-001) |
| 10 | Renkli 3B bulut | ÖRNEK | 2026-11-25 | Gösteriliyor | AI örnek paketi, `GET /api/cloud` (`simulated`) |
| 10b | Canlı 3B harita (MQTT 1.2.0 `mapping_cloud`) | FAKE | 2026-12-04 | Gösteriliyor (Gazebo: TURAN uyanınca) | `GET /api/map/live`, `gs_e2e_check.py demo` D13, GS-LIVE-MAP-001 |
| 11 | Tespit yeniden oynatma (`rover-mock-detections`) | FAKE (AI örnek kaydı) | 2026-11-25 | Gösteriliyor | `ros2_ws/src/rover_mock/standalone` |
| 12 | EXP_GCS_004 Fake eşitlik düzeltmesi | FAKE | 2026-12-01 | PASSED 3/3 | `workspaces/ground_station/experiments/EXP_GCS_004.md` |
| 13 | EXP_GCS_005 gecikme ve süreklilik | FAKE (tek bilgisayar) | 2026-12-01 | PASSED (p95 9.6–10.1 ms) | `workspaces/ground_station/experiments/EXP_GCS_005.md` |
| 14 | Canlı ön kamera (MediaMTX + WebRTC, sahte kamera) | FAKE | 2026-12-01 | Çalıştı | `ground_station/video/README.md` |
| 15 | EXP_GCS_006 uçtan uca demo, kullanıcı hataları, kesintiler, video | FAKE | 2026-12-02 | PASSED 46/46 | `workspaces/ground_station/experiments/EXP_GCS_006.md` |
| 16 | EXP_GCS_007 Gateway adres ayarı, TLS + şifre, hareket kilidi | FAKE (fiziksel uç provası) | 2026-12-02 | PASSED 24/24 | `workspaces/ground_station/experiments/EXP_GCS_007.md` |
| 17 | EXP_GCS_008 bağlantı kopması ekran kaydı (rover, broker, backend) | FAKE | 2026-12-17 | PASSED 12/12 (S7b: görev veritabanından geri geldi) | `workspaces/ground_station/experiments/EXP_GCS_008.md` + video (aşağıda) |
| 18 | Görevler veritabanında: backend yeniden açılınca liste ve rapor aynı (CSV yalnız "Rapor zamanı" farklı) | FAKE | 2026-12-17 | Çalıştı | `EXP_GCS_008.md` (S7b), GS-MISSION-DB-001 |
| 19 | Tarama geçmişi: 2 rota revizyonu, 18 nokta değişikliği saklandı, yeniden açılışta aynı | FAKE | 2026-12-17 | Çalıştı | `workspaces/ground_station/WORKLOG.md` (GS-SURVEY-HISTORY-001) |
| 20 | Fake Rover'ın yeni 3 senaryosu backend ile canlı (22 kopya mesaj atıldı; "kısmen bitti", 18,8 m² düşük kaliteli; konum kaybı sonrası yeniden plan) | FAKE | 2026-12-17 | Çalıştı | `ros2_ws/src/rover_mock/standalone/README.md`, GS-FAKE-SCENARIOS-002 |
| 21 | 3B haritada alan çizip tarama gönderme (4 köşe, 31,7 m²) | FAKE | 2026-12-17 | Çalıştı | GS-AREA-3D-001 |
| 22 | EXP_GCS_009 komut yanıt süresi | FAKE (bulut) | 2026-12-17 | En yavaş 0,014 sn, öneri 10 | `workspaces/ground_station/experiments/EXP_GCS_009.md` |
| — | Fiziksel rover ile herhangi bir Ground Station kanıtı | FİZİKSEL | — | **Yok** (W11–W13, güvenlik kabulü sonrası) | — |

Gazebo tarafında hâlâ açık olanlar: Gazebo kamerası (Rover Core'da RTSP yayıncısı + VIDEO_TRANSPORT ADR'ı), EXP_GCS_005/006/009'un Gazebo tekrarı (TURAN uyanınca tek komut: `uv run --project ground_station/backend python ground_station/tools/turan_day.py`; EXP_GCS_008 Gazebo'da tekrarlanmaz, TURAN'da hiçbir süreç durdurulmaz).

## Ekran kaydı (W13 ikinci satır)

Komut (depo kökünden, kendi broker/backend/ekranını boş portlarda açar, seninkilere dokunmaz):

    uv run --project ground_station/backend --locked --with playwright==1.65.3 python ground_station/tools/gs_screen_record.py --out-dir ~/Desktop/TURAN_Ground_teslim/kayit

Çıktı: `kayit.mp4`, her adımın PNG'si (`S0_hazirlik.png` … `S8_kayit.png`), `results.jsonl`, `olay_kaydi.csv`. Video ve resimler git'e girmez (boyut); teslim klasöründe ve proje dosyalarında saklanır. Sonuç tablosu ve kontrol eşikleri `EXP_GCS_008.md` içindedir.

## Teslim klasörü

`~/Desktop/TURAN_Ground_teslim/` (B betiği oluşturur): `kayit/` (yukarıdaki çıktı), `KULLANIM_KILAVUZU.md`, `TESLIM.md`, `DEMO_PAKETI.md`, `openapi.json`, `experiments/` (EXP_GCS_004–009 ve ham sonuçlar). Bu klasör ekiple paylaşılan demo paketidir; içindeki her dosyanın kaynağı bu sayfadadır.

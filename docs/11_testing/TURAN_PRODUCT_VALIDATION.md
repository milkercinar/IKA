# TURAN Ürün Yönü — Simülasyon Doğrulama Matrisi

Durum: 2026-11-04 gereksinim doğrulama planı; bu testler çalıştırılmış değildir. Bugünkü L1 R1-R5 sim kanıtı [SIM_MANUAL_CHECKLIST.md](SIM_MANUAL_CHECKLIST.md) ve Rover Core kayıtlarındadır. Deney kaydı [TEST_AND_EXPERIMENT_STANDARD.md](TEST_AND_EXPERIMENT_STANDARD.md) biçimindedir; fiziksel state [CURRENT_HARDWARE_STATE.md](../03_hardware/CURRENT_HARDWARE_STATE.md) ile ayrılır.

| Alan | Sim/masaüstü deney hedefi | Gerekli kanıt / başarı ölçütü | Bugünkü durum |
| --- | --- | --- | --- |
| Airy 96 aday geometri | Öne yatay yarımküre, kısa mast, ön modül alternatifleri, ön zemin/arka kör alan için ışın/FoV karşılaştırması | Airy datasheet revizyonu, CAD ve Gazebo sensör parametresi, görünür/kör hacim haritası; modül başına rapor | Generic 16 kanallı LiDAR var; Airy davranış modeli yok |
| Temel sürüş ve harita | Tek LiDAR, EKF, SLAM/3B map, 2D/2.5D Nav2, negatif engel ve geri hareket | `EXP_SLAM`, `EXP_NAV`: map/pose hata ve belirsizlik, yol tamamlama, müdahale, çarpışma, tazelik | R1-R5 L1 var; R6-R8 bekliyor |
| Kamera/renk | Tek ön kamera core minimum; çoklu FoV/stitch/panorama ayrı deney | `EXP_FUSION`: zaman/TF/reprojection, görünür nokta oranı, compute yükü, eksik açı maskesi | Ön görüntü sim var; renkli 3B ve panorama yok |
| GNSS/RTK | Çift onboard anten heading adayı, ayrı RTCM kaynağı, FIX/FLOAT/loss ve georeference | Heading/fix durumu ayrı; local_map/WGS84 karışmıyor, stale ve uncertainty doğru | Sim GNSS var; UM982/RTK/heading yok |
| Modül kimlik/profil | Modül yok/takılı/kilit açık/health kötü/veri kopuk/çıkarıldı; farklı footprint | Modül yokken zemin görevi disabled; geçersiz profil hız/footprint aktif etmiyor; baseline Nav2 güvenliği sürüyor | Modül protokolü, fiziksel arayüz ve otomatik profil yok |
| Zemin araştırması | Sentetik tek mantıksal başlık, tekrarlı şüpheli bulgu, keep-out/replan/no route | `EXP_SURVEY`, `EXP_GROUND`: coverage ve hata; yalnız `suspected_hazard`; no-indication asla safe | Sentetik detector ve Fake survey dilimi var; tam Gazebo survey yok |
| TURAN Ground | Local polygon, statüler, kamera hedef görünümü, gecikmeli 3B chunk, offline harita | `EXP_GCS`: komut teslimi, reconnect, stale göstergesi, parça resume/checksum ve kontrol önceliği | Temel 2B frontend/backend var; panorama/RTK/3B transfer/modül UI yok |
| Alan ağı | İnternetsiz özel IP link, paket kaybı, video ve 3B yük altında kontrol | P95 kontrol gecikmesi, telemetri sürekliliği ve kopuşta vehicle safe-state eşikleri deney öncesi tanımlı | Radyo seçimi/ölçümü yok; Tailscale geliştirme yolu ayrı |

Her deney world/seed/config/commit/mode/fidelity/BOM-CAD revizyonu ve eksik varsayımları tutar. `SIMULATION_ONLY` öğrenci yazılım kabul kapsamını anlatır; kısmi fiziksel platformun varlığını silmez. Gazebo modeli Airy/UM982/fiziksel modül diye adlandırılmadan önce datasheet-temelli parametreler ayrı bir revizyonda uygulanıp test edilir. Hedef süre, hız, algılama başarısı ve gerçek mayın temizliği sonucu bu plandan türetilmez.

Sonraki kod görevleri ancak ayrı sahipli task/ADR ile açılır: (1) Airy aday FoV sim fixture; (2) modül state/kimlik/profil contract tasarımı; (3) UI görev komutlarının tel sözleşmesi; (4) çoklu kamera/panorama ve 3B chunk transport prototipi. Mevcut R6, R7/R8 ve survey kabul sırası korunur; yeni ürün gereksinimleri bitti gibi işaretlenmez.

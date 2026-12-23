# ADR taslağı — Ön kamera videosu yer istasyonuna: `VIDEO_TRANSPORT=webrtc`, araç tarafında MediaMTX (W08)

Status: Proposed (taslak, 2026-12-23). Kabul edilmedi; `DECISIONS.md`'ye girmedi.
- Takvim sahip kararıdır (Oğuzhan, 2026-12-23): önce bu ADR, sonra yayıncı; Ocak'ın ilk haftası, 28 Aralık sunumundan sonra.
- Kabul için Oğuzhan (Rover Core) ve Zeynep (Ground Station) onayı gerekir.
- ROS 1.6.0, MQTT 1.2.0 ve payload 1.0.0 değişmez.

## Context

- **Yer istasyonu tarafı hazır** (GS-LIVE-CAMERA-001, W08, 2026-12-01).
  - Tarayıcı videoyu MediaMTX'ten WebRTC (WHEP) ile çeker. Arka uç tek bayt video taşımaz, yalnız adresi verir (`ground_station/backend/src/gs_backend/video.py`).
  - `ground_station/video/mediamtx.yml`: RTSP girişi `:8554`, WebRTC çıkışı `:8889`, yol `front` (`source: publisher`).
  - Mac'te sahte kamerayla doğrulandı.
- **Araç tarafı eksik:** Gazebo kamerasını bu yola basan yayıncı yok (`ground_station/TESLIM.md` H7, Rover Core). Bütün ortam şablonlarında `VIDEO_TRANSPORT=TBD`; `gazebo.env.example` "no video" diyor.
- **Mevcut kurallar:**
  - Video MQTT'ye girmez, WebRTC/RTSP ile gider (`SYSTEM_ARCHITECTURE.md`, `ROVER_COMMUNICATION_INTERFACE_V1.md`).
  - Tailscale yalnız özel API/Gateway/SSH erişimi içindir; ham DDS uzak bağlantı değildir.
- **Kaynak:** ön kamera konusu `/sensors/camera/front/image_raw` (`sensor_msgs/msg/Image`, `compatibility/topic_contract.yaml`).
  - Simde 1280×720, 15 Hz (`config/simulation/sensor_models.yaml`; yalnız simülasyon, fiziksel kamera değil). Ham rgb8 yaklaşık 41 MB/s.
- **Fiziksel durum:** fiziksel kamera ve saha ağı envanterde yok (`CURRENT_HARDWARE_STATE.md`). Jetson Orin NX var, ama kodlayıcı ölçülmedi.

## Decision (öneri)

1. **Taşıma:** `VIDEO_TRANSPORT=webrtc`. Yol: kamera konusu → araç tarafı yayıncı (H.264) → RTSP → MediaMTX → WebRTC (WHEP) → tarayıcı.
2. **MediaMTX araç tarafında çalışır:** sim makinesinde (Gazebo ile aynı bilgisayar), fiziksel araçta Jetson'da.
   - Video ağı bir kez, WebRTC ile geçer: UDP, kayıpta takılmaz, gecikmeye göre bit hızı ayarlanır.
   - Yer istasyonu yalnız adresi bilir: `GS_VIDEO_URL=http://<araç adresi>:8889/front/whep`.
   - Sağlayıcı değişimi yine yalnız ayardır (`ground_station/gateways/<ad>.env`).
   - **Seçenek B (önerilmez):** MediaMTX yer istasyonunda, araç RTSP'yi ağ üzerinden basar. TCP'de kayıpta görüntü takılır. Yayıncının yer istasyonunun adresini bilmesi gerekir, bu da yön kuralına ters düşer.
3. **Yayıncı (Rover Core, yeni düğüm; ad uygulamada belirlenir):**
   - `/sensors/camera/front/image_raw`'a abone olur, kareleri GStreamer'a verir ve H.264 ile `rtsp://127.0.0.1:8554/front`'a basar.
   - Kodlayıcı: simde yazılım (`x264enc`, `tune=zerolatency`). Jetson'da donanım kodlayıcı adaydır, ölçümle seçilir.
   - Başlangıç değerleri **yer tutucudur**, ölçülünce değişir: 1280×720 → 960×540 ölçek, 15 fps, 1,5 Mbit/s, anahtar kare 1 s.
   - Kamera konusu gelmezse yayın durur; MediaMTX yolu "yayıncı yok" olur ve panel bunu söyler. Siyah kare uydurulmaz.
   - Yalnız `use_sim_time` ve parametreler. Kendi QoS'u `sensor_stream` (sözleşmedeki kamera QoS'u).
4. **Sözleşme etkisi:**
   - ROS, MQTT ve payload değişmez.
   - Değişen yalnız ortam ayarıdır: `gazebo.env.example`'da `VIDEO_TRANSPORT=webrtc` ve `GS_VIDEO_URL` örneği. Diğer şablonlar `TBD` kalır (fiziksel: kamera gelince).
5. **Anlam ve güvenlik:**
   - Video yalnız operatöre yardımdır. Sürüş, durdurma ve tehlike kararları videoya dayanmaz.
   - Gecikme garanti edilmez; ekranda görüntünün yaşı gösterilir (Zeynep'in kararı).
   - Görüntüde bir şey görünmemesi "güvenli / temiz" anlamına gelmez.
6. **Doğrulama (kabul ölçütleri, ön kayıtla):**
   - Simde yayıncı açıkken MediaMTX `front` yolu 10 dakika boyunca yayında kalır; `ffprobe` ile 15 ± 2 fps.
   - Yer istasyonu `gateway_check.py` video adımı geçer; tarayıcıda panel görüntü gösterir. Zeynep doğrular.
   - Gösterim yükünde (Nav2 + renklendirme) RViz ve Nav2 döngü kaçırması belirgin artmaz; ölçüt, ön kayıtta yazılır.
   - Uçtan uca gecikme ölçülür ve raporlanır (yerel ve Tailscale); eşik konmaz, bilgi amaçlıdır.

## Consequences

- Gazebo demosunda kamera paneli dolar (TESLIM H7 kapanır).
- Sim makinesine MediaMTX kurulumu gerekir. Bu dizüstünde yok; Ubuntu için GitHub sürümü, Zeynep'in `gs_start.py` ipucuyla aynı. GStreamer'ın `rtspclientsink` eklentisi de yok (`gstreamer1.0-rtsp`).
- Jetson'da kodlayıcı ve bant genişliği ölçülmeden fiziksel değerler verilmez (H10 ile birlikte, elektrik onayından sonra).
- Çoklu kamera ve 360° görünüm (R17 yarım küre kameraları) bu ADR'nin dışında. Aynı düzenle ek yollar (`left`, `right`) sonra eklenebilir.

## Açık sorular (kabulden önce)

- Zeynep: WHEP adresi ve görüntü yaşı gösterimi için ek alan gerekir mi? Yoksa MediaMTX bilgisi yeterli mi?
- Tailscale üzerinden WebRTC (UDP) doğrudan bağlantı kuruyor mu, yoksa aktarma sunucusu (DERP) üzerinden mi gidiyor? Ölçülecek.
- TURAN'da (ekran kartı yok) yazılım kodlayıcının işlemci payı ölçülecek.

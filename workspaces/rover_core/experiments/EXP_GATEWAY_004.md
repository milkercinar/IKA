# EXP_GATEWAY_004 — R11: ön kamera tespitleri Gazebo + Gateway + broker ile MQTT'ye

## Deney Başlığı

MVP R11 (ADR 2026-11-24 "R11/R15 Algılama", iş bölümü). İlker'in çeviri fonksiyonu (`rover_gateway/detections.py`, PR #36) Gateway'e bağlandı:

- abonelik;
- `camera_info` görüntü boyutu;
- dedektörün salt-okunur sürüm parametreleri;
- en çok 5/s hız sınırı;
- `detections` açma/kapama argümanı.

Bu makinede onnxruntime ve model yok. Dedektörün yerini test içindeki yedek düğüm tutar (`perception_detector` adlı, sürüm parametreleri ve 10 Hz sentetik tespit). Görüntü boyutu gerçek simülasyon kamerasından gelir. `R11_REAL_DETECTOR=1` ile aynı test gerçek dedektörle koşar (İlker'in makinesi).

## Hipotez

Eşikler `rover_bringup/test/test_sim_gateway_detections.py`'de koşudan önce sabitlendi (2026-11-24):

1. `perception/detections` ilk tespitten sonra ≤ 30 s içinde gelir. Her mesaj şemaya uygun ve retained değildir. Görüntü boyutu `camera_info` ile, sürüm etiketleri dedektör parametreleriyle aynıdır (sabit kodlanmış değil).
2. Koşu boyunca en çok 5.5 Hz (Gateway sınırı 5/s + zamanlama payı).
3. Başka çerçevedeki tespit hiçbir şey göndermez.
4. 3 tekrar.

Yöntem düzeltmeleri (sayılmayan denemeler; ölçütler değişmedi):

- e2e 1–3: test düğümü `camera_info` alamadı. Testteki abone varsayılan "reliable" QoS kullanıyordu; köprü sözleşme gereği "best effort" (`sensor_stream`) yayınlıyor. Gateway'in kendisi doğru profili kullanıyor. Test aboneliği `qos_profile_sensor_data` yapıldı.
- e2e 4–6: 2/3 geçti. e2e 4'te madde 3 kaldı (301 ≠ 300). Bu sayım penceresi hatasıydı: son geçerli liste Gateway'in 0.19 s hız sınırında bekliyordu ve sayaç sıfırlandıktan sonra geldi. Yanlış çerçeve listesi gönderilmedi. Sayaç artık son geçerli yayından 1 s sonra sıfırlanıyor. e2e 4–6'nın diğer değerleri: 300 mesaj, 60 s'de tam 5.00 Hz, ilk mesaj 0.1–0.2 s, geçersiz 0, retained 0, görüntü 1280 × 720, etiketler dedektör parametrelerinden.

## Ortam

Gazebo

- Experiment ID: EXP_GATEWAY_004
- Tarih/saat: 2026-11-24
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas; çeviri fonksiyonu Mustafa İlker Çınar (PR #36)
- Git commit / branch: `feature/r11-gateway-detections` (`origin/develop` `e348d06` + PR #36)
- Container image / config: `ika-r8` (eski sim imajı, onnxruntime yok); broker `eclipse-mosquitto:2.0.18`
- MQTT sözleşmesi 1.1.0, payload 1.0.0 (değişmedi)

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1

## Sonuç

PASSED (e2e 7–9, 3/3; ölçütler değişmedi).

| Koşu | Mesaj | İlk mesaj | Hız | Geçersiz / retained | Görüntü | Etiketler | Yanlış çerçeve |
|---|---|---|---|---|---|---|---|
| e2e 7 | 300 | 0.1 s | 5.00 Hz / 59.8 s | 0 / 0 | 1280 × 720 (`camera_info`) | dedektör parametreleri | 0 mesaj |
| e2e 8 | 300 | 0.2 s | 5.00 Hz | 0 / 0 | aynı | aynı | 0 |
| e2e 9 | 300 | 0.1 s | 5.00 Hz | 0 / 0 | aynı | aynı | 0 |

Birim: `rover_gateway` 53 test (43 eski + İlker'in 5 çeviri testi + 5 bağlantı testi) 3/3. Kapsam: eksik bilgiyle gönderim yok, hız sınırı ve en yeni liste, yanlış çerçeve, boş liste, dedektör yeniden başlayınca etiketlerin yeniden okunması, kapatma.

Açık: gerçek dedektörle (onnxruntime + model) koşu İlker'in makinesinde: `R11_REAL_DETECTOR=1`. Yer istasyonu arayüzü Zeynep'te.

- Simülasyondur. Tespit başarımı iddiası değildir; yedek dedektörle yalnız bağlantı sınanır.

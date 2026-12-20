# EXP_NET_002 — Gazebo iletimini yerel arayüzde tutmak (`IGN_IP=127.0.0.1`)

Ön kayıt: 2026-12-15 17:46 (veriden önce). Yapan: Oğuzhan Elmas; insan sahibi: Oğuzhan Elmas. `SIMULATION_ONLY`. Aday: `fix/sim-ign-loopback` `71da829`.

## Bulgu (veri öncesi tanı)

- EXP_RELEASE_008 `negative` koşu 5'te konum hatası 1,00 m'ye çıktı, araç çukur alanına 36 iz örneğiyle girdi (düşme yok).
- Sebep altyapı: kablolu bağlantı `eno1` 10:46'da koptu, DHCP 10:54:56'da geri geldi (`journalctl` NetworkManager). Bu arada Gazebo'nun iletimi (ign-transport, gz → ROS köprüsü dahil) 9301 kez "Network is unreachable" yazdı; simüle LiDAR ROS'a ulaşmadı. GLIM 114,7 s sustu, köprü GNSS'e bağlandı (hata 1,0 m). GLIM 10:54:57'de, ağdan 1 s sonra döndü. Koşu 4'te de aynı olay (183 s sessizlik, hata 0,10 m).
- `~/ika_r18_runs` içinde "Network is unreachable" geçen günlük yalnız 4; `negative` parkurunda GLIM sessizliği görülen 3 koşunun üçü de bunlar.
- DDS zaten `ROS_LOCALHOST_ONLY=1` ile yerel; Gazebo iletimi değildi. Ağsız deneme (Gazebo sunucusu olmadan, ayrı bölüm): `IGN_IP=127.0.0.1` ile `ign topic` yayın/dinleme çalıştı.

## Değişiklik

`scripts/run_sim_acceptance.sh`: `IGN_IP` ve `GZ_IP` verilmemişse `127.0.0.1`. Yalnız test koşucusu; ROS düğümleri, contract, parametreler değişmez. Gerçek araçta Gazebo yok.

## Ölçüt (koşudan önce sabit)

- Koşular (`~/ika_r18_runs/net002/run.sh`, kuyruk `v06/chain9.sh`, diagw'den sonra): `smoke`, `sensors`, `detections`, `navigation`, `colorized_points` ×1; `mapping` ×2; `terrain_negative` ×2.
- **Benimseme:** hepsi `PASSED`. Bir koşu düşerse aday alınmaz; ikinci deneme yalnız bağımsız altyapı hatası için, bir kez.
- Bilgi: günlüklerde "Network is unreachable" sayısı (ağ olayı olmazsa 0 beklenir; olay çıkmazsa bu deney ağ kopmasına dayanıklılığı göstermez, yalnız değişikliğin zararsızlığını gösterir).
- Bu tanıya göre EXP_RELEASE_008 `negative` koşu 5 bağımsız altyapı hatasıdır (sonucu değiştirmez; v0.6 `slopes` yüzünden zaten alınmadı).

## Sonuç (2026-12-16 09:09) — ALINDI

- Koşu 08:46–09:09, aday `71da829` (`~/ika_r18_runs/net002/run.log`).
- `smoke`, `sensors`, `detections`, `navigation`, `colorized_points` 1/1; `mapping` 2/2; `terrain_negative` 2/2. **9/9 `PASSED`.**
- "Network is unreachable": 0 satır. Koşu sırasında ağ olayı olmadı. Bu yüzden deney ağ kopmasına dayanıklılığı göstermez, yalnız değişikliğin zararsızlığını gösterir (ön kayıtta yazıldığı gibi).
- Karar: benimseme ölçütü geçti. `develop` birleştirmesi `22828f1`.
- Etki: bundan sonra kuyruktaki sim koşuları (SURV012, LOC_010, NAT_027) kendi aday commit'lerini koşar. Bu düzeltme o commit'lerde yok; yalnız `develop` üstüne taşınan ya da sonradan dallanan adaylar ondan yararlanır.

# EXP_GATEWAY_002 — R12: tarama sırasında MQTT broker kesintisi (Gazebo + Gateway + broker)

## Deney Başlığı

MVP R12 hata senaryosu "MQTT reconnect". EXP_GATEWAY_001 düzeneğiyle (EXP_HAZARD_001 poligonu, inert_01 çevresi) tarama sürerken ve şüpheli bir belirti broker'a ulaşmışken broker 20 s durdurulur. Sonra **kalıcılıksız** yeniden başlatılır, yani retained mesajlar kaybolmuş olarak geri gelir (gerçek bir broker yeniden başlatması gibi). Ölçülen, Ground Station'ın operatör müdahalesi olmadan ne gördüğüdür.

Revizyon nedeni (koşudan önce, kod incelemesi ve EXP_GATEWAY_001):

1. Ground Station backend'i retained mesajı `stale_after_seconds`'tan (görev konuları için 30 s) eskiyse reddeder. Gateway ise tarama rotasını yalnız rota değişince, bitmiş görevin durumunu ise hiç yeniden göndermiyordu.
2. Bağlantı geri gelince Gateway görev durumunu, tarama durumunu, rotayı ve anomali listesini kendiliğinden yeniden göndermiyordu (yalnız etkin görevin durumunu 2 s'de bir gönderiyordu).
3. paho'nun yeniden bağlanma beklemesi 120 s'ye kadar ikiye katlanıyordu.
4. Anomali konusu sözleşme gereği retained değil. Tarama ortasında bağlanan bir arayüz, liste değişene kadar belirtileri görmüyordu.

## Hipotez

Eşikler `rover_bringup/test/test_sim_gateway_reconnect.py`'de koşudan önce sabitlendi (2026-11-23):

1. Her istemcinin aldığı her mesaj şemaya uyar (geçersiz 0).
2. `accepted` bütün istemcilerde tam bir kez (komut yeniden bağlanmada tekrar çalışmaz); son durum `completed`. Tarama sonu `completed`, ya da yalnız madde 7 gerekçesiyle `partial`.
3. Broker geri geldikten sonra hemen bağlanan istemci, Gateway'den şunları alır:
   - `mission/status` (`running`), `mission/survey_status` ve `navigation/survey_route`: ≤ 10 s içinde;
   - `perception/ground_anomalies`: ≤ 20 s içinde, kesinti öncesi kimliklerin hepsiyle.
4. 10 s sonra bağlanan istemci üç görev konusunu retained alır. Her birinin yaşı ≤ 30 s (backend kuralı).
5. Görev bittikten 40 s sonra bağlanan istemci üç görev konusunu retained ve yaşı ≤ 30 s alır, `mission/status` `completed`. Anomali retained gelmez.
6. Kapanış denetimi (test_sim_hazard ile aynı dar istisnalar). 3 tekrar.

## Ortam

Gazebo

- Experiment ID: EXP_GATEWAY_002
- Tarih/saat: 2026-11-23
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch: `feature/r12-gateway-reconnect`
- Container image / config: `ika-r8` (`ika-dev-sim`, ağ `none`). Broker `eclipse-mosquitto:2.0.18`, `--network container:ika-r8` ile yalnız sim konteynerinin ağ alanında, kimlik doğrulamasız, kalıcılıksız. Kesinti düzeneği host'ta: test istek dosyası yazınca `docker stop -t 1`, 20 s bekleme, `docker start`.
- World/environment: `ika_survey_field` + `terrain_v0.2_wooded_rocky_clearing`, headless, izole partition
- MQTT sözleşmesi 1.1.0, payload 1.0.0 (değişmedi)

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1

## Sonuç

PASSED (3/3, 2026-11-23, `feature/r12-gateway-reconnect`; eşikler değişmedi). Düzeltmesiz Gateway ile karşılaştırma koşusu geçmedi (hatanın gerçek olduğunu gösterir).

| Koşu | Gateway | Kesinti | Geri gelişten sonra ilk mesaj (durum / tarama / rota / anomali) | 10 s sonra bağlanan: retained yaşları ≤ 30 s | Bitişten 40 s sonra retained yaşları | Geçersiz | Sonuç |
|---|---|---|---|---|---|---|---|
| r12o1 | R12 | 20.7 s | 2.3 / 2.3 / 2.3 / 2.3 s | evet | 7.6 / 7.6 / 10.6 s | 0 / 4 110 | `completed` (madde 7 `partial`), OK |
| r12o2 | R12 | 21.1 s | 1.9 / 1.9 / 1.9 / 1.9 s | evet | 9.0 / 9.0 / 11.0 s | 0 / 4 999 | `completed` (madde 7 `partial`), OK |
| r12o3 | R12 | 20.6 s | 2.4 / 2.4 / 2.4 / 2.4 s | evet | 8.1 / 8.1 / 8.1 s | 0 / 4 426 | `completed` (madde 7 `partial`), OK |
| r12base | `origin/develop` `3dfa9f4` (R12 öncesi) | 20.8 s | 12.2 / 13.0 / **gelmedi** / 11.2 s | — | — | — | FAILED (madde 3: rota geri gelmedi, durum > 10 s) |

- Her koşuda `accepted` tek; görev operatör müdahalesi olmadan `completed` bitti; anomali hatası 0.15–0.16 m; keep-out içinde gövde 0.00 m². Kapanış temiz.
- Karşılaştırma: R12 öncesi Gateway, paho'nun ikiye katlanan beklemesi yüzünden broker geri geldikten 11–13 s sonra bağlandı. Retained rota hiç geri gelmedi; liste değiştiği için anomali 11.2 s'de geldi.
- Mesaj sayıları bütün istemcilerin toplamıdır (her istemci aynı yayını ayrıca alır).
- Son kodla (durdurma düzeltmesi sonrası) regresyon r12o4: PASSED. Kesinti 20.8 s; geri gelişten 2.1 s sonra dört konu da geldi. Bitişten 40 s sonra retained yaşları 7.2 / 7.2 / 4.2 s; anomali hatası 0.12 m; geçersiz 0 / 4 000. Aynı kodla EXP_GATEWAY_001 r12g1: PASSED (geçersiz 0 / 2 270, anomali mesajları 44, en küçük aralık 1.00 s, hata 0.11 m).


- Simülasyondur; dedektör performansı, güvenlik veya temizlik iddiası değildir. Gerçek ağ kopmaları (Wi-Fi/LTE, NAT, TLS) bu deneyin kapsamı dışındadır.

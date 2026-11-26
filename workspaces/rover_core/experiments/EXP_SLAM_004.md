# EXP_SLAM_004 — Harita çerçevesinin açılış yönü: GLIM `LOOSE` ve `NAIVE` başlangıç kestirimi

## Deney Başlığı

EXP_SURVEY_006 ek analizi açık bir soru bırakmıştı: harita çerçevesi açılışta dünyaya göre 0.0015–0.029 rad dönük kuruluyordu, kaynağı ölçülmemişti. Aynı dönüklük 2026-11-24'te `test_sim_colorized_points` (EXP_COLOR_001) kutu ölçütünü bir koşuda düşürdü: kutu üstünde 0.867, sınır 0.90.

Soru: dönüklük aracın engebeli zemine oturmasından mı, GLIM'in açılış kestiriminden mi geliyor? `NAIVE` kipi onu gideriyor mu?

## Hipotez

Teşhis (eşiksiz, kaydedilmemiş ölçüm varyantı: `test_sim_colorized_points` + `map → base_link` TF ile gerçek açı farkı ve kutu ölçütünün bulutu döndürerek yeniden hesabı).

Kabul (ölçüt `NAIVE` koşularından önce sabitlendi, 2026-11-24): `initialization_mode: NAIVE` ile, duran araçta harita yön hatası her koşuda ≤ 0.005 rad.

Kalıcı koruma: `test_sim_colorized_points` duruştaki hatayı ölçer, `MAX_MAP_YAW_ERR_RAD = 0.005` ile denetler. Eşik tam kabul koşusundan önce sabitlendi.

## Ortam

Gazebo

- Experiment ID: EXP_SLAM_004
- Tarih/saat: 2026-11-24
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch: `feature/r15-drop-pythonpath` (`origin/develop` `dd38386` üstüne)
- Container image / config: `ika-r8` (`ika-dev-sim`), GLIM 1.2.2 CPU, `config/glim/config_odometry_cpu.json` (`initialization_window_size` 3.0 s)
- World/environment: `ika_survey_field` + `terrain_v0.2_wooded_rocky_clearing`, headless, izole partition

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1

## Sonuç

PASSED (`NAIVE` 6/6). Kaynak GLIM'in `LOOSE` açılış kestirimi; araç dönmüyor.

| Kip | Koşu | Duruşta yön hatası (rad) | Kutu üstünde (duruş) |
|---|---|---|---|
| `LOOSE` | 7 | −0.0108, +0.0272, −0.0084, −0.0074, −0.0318, −0.0314, −0.0081 | −0.032 ve −0.031'de 0.724 / 0.725; diğerleri 1.000 |
| `NAIVE` | 6 | hepsi ≤ 0.0001 | 6/6 1.000 (dönüşte ≥ 0.996) |

- Aracın gerçek açısı ilk buluttan duruş sonuna kadar 0.0000 rad. Yani araç oturmuyor ve dönmüyor. Hata tahminin içinde: duruş boyunca sabit (min = max), koşudan koşuya değişiyor. Konum hatası ≤ 0.002 m.
- `LOOSE`'ta düşen koşuda bulut +0.05 rad döndürülünce kutu üstü 1.000. Kutunun dışındaki noktalar kutu kenarından 0.15–0.23 m kaymıştı (y 1.27–1.35). Renklendirici doğru; kayma harita çerçevesinde.
- Açıklama: `LOOSE` kısa (3 s) duruş penceresinde LiDAR ve IMU'yu gevşek hizalayarak başlangıç durumunu kestiriyor; duran araçta yön gözlenemediği için rastgele bir değer kalıyor. `NAIVE` yalnız ortalama ivmeyi yerçekimiyle hizalıyor ve yönü başlangıç yönü bırakıyor.
- Dönüş sırasında ölçülen ±0.011 rad, TF ile gerçek açının alınış zamanı farkından (0.3 rad/s dönüş). İki kipte de var; tahmin hatası değil.
- Etki: harita çerçevesinde verilen bütün konumlar (tarama poligonu, belirti ve bölge konumları, `/localization/pose`) gerçek dünyaya göre başlangıca uzaklık × bu açı kadar kayıyordu. Poligonun 6 m'lik köşesinde 0.19 m'ye kadar. Önceki gerçek-hedef hataları (ör. EXP_HAZARD_001, EXP_GATEWAY_001 anomali hatası 0.13–0.17 m, EXP_SURVEY_006 0.188 m) bu payı da içerebilir; EXP_SURVEY_006 için açı × uzaklık hesabı ölçülenle örtüşmüştü.
- Sınır: `NAIVE` ilk 3 s araç dururken doğrudur. Hareket halinde açılış yanlış yerçekimi kestirebilir. Gerçek araçta açılış prosedürü "araç durur" olmalı (fiziksel doğrulama yok). Harita yönü gerçek kuzey değil, aracın başlangıç yönüdür; coğrafi yön T4 (GNSS heading) işidir.
- Regresyon: `scripts/run_sim_acceptance.sh all` aynı kodla (`1eee0b7`, EXP_RELEASE_002): 17/18, tek düşüş `test_sim_mapping` kapanışında `ros_gz` köprüsü çökmesi (ölçütler geçti; yinelemede 3/3, konum 0.007–0.014 m, yön ≤ 0.0005 rad). Kabul koşusunda duruşta yön hatası ≤ 0.0001 rad. LiDAR dönüşü sonrası poz hatası 0.020 m (önce 0.188 m’ye kadar).

- Simülasyondur. Güvenlik veya temizlik iddiası değildir.

# EXP_RELEASE_006 — `sim-v0.5` adayı kontrol listesi: sağlamlık ×10, tam kabul ×1

## Deney Başlığı

`sim-v0.4`'ten (`4a3c667`) bu yana `develop`'a giren kod, sürüm listesinin tamamıyla sınanıyor. Ölçütler ve sıra EXP_RELEASE_005 deneme 4 ile aynı.

**`sim-v0.4`'ten bu yana giren kod:**
- `bab396d`: harita ve geçilebilirlik ızgaralarının aynı yayım döngüsünden eşlenmesi (P13, Oğuzhan onayı 2026-12-06). Gezinmeyi etkileyen tek değişiklik.
- `1f9586e`: `hemisphere_tf` düğümü (ROS 1.6.0, ADR 2026-12-06). Yalnız fiziksel sürücü yolunda kullanılır; sim başlatmalarına eklenmedi.
- `00ddf53`, `732defe`: canlı renklendirici günlüğü ve kare tamponu. Yalnız `/sim/r17/*` ve ayrı betikler.
- Sözleşme: ROS 1.6.0 (sol/sağ kamera konuları ve çerçeveleri). Sim konuları değişmedi.

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-06.
- Dayanak: "durmadan devam et, benden onay bekleme. her şeyi en iyi hale getirmeye çalış." (2026-12-06 öğleden sonra).
- Terfi (`main` + `sim-v0.5` etiketi) R18.7 gereği Oğuzhan'ın kararıdır.
  - Ek (2026-12-06 18:40, ölçütleri değiştirmez): Oğuzhan koşu başladıktan sonra "benden onay beklemeden devam et" yazdı. Bu, 2026-11-25 iznini ("liste geçince Oğuzhan Elmas terfi edebilir") de kapsıyor.
  - Buna göre liste **bütün** ölçütleri geçerse Oğuzhan Elmas `main`'i hızlı ileri alır ve `sim-v0.5` etiketini koyar; sonucu sade dille bildirir.
  - Bir ölçüt bile düşerse terfi yok.
- Mod: `SIMULATION_ONLY`. Taranmış ya da belirti görülmemiş zemin hiçbir yerde "güvenli / temiz / mayınsız" diye adlandırılmaz.

## Ön kayıt (2026-12-06 18:36, koşudan önce sabit; sonra değişmez)

- Aday: `develop` HEAD, yani bu kayıt commit'i (betik commit karmasını `~/ika_r18_runs/v05/run.log`'a yazar). Üstüne yalnız kayıt commit'leri eklenebilir.
- Eşikler test dosyalarında.

**Sürüm ölçütleri:**

1. ×10 parkurlar, her biri **≥ 9/10 `PASSED`**:
   - `test_sim_terrain_slopes`, `test_sim_terrain_mountain`, `test_sim_terrain_negative`;
   - `test_sim_terrain_rough`, `test_sim_terrain_slippery`, `test_sim_terrain_plain`;
   - `test_sim_mapping`, `test_sim_survey_lidar`.
2. `test_sim_survey` toplam 3 koşu (biri tam kabulde), **3/3**.
3. Tam kabul ×1, 20 satırın her biri `PASSED`: smoke 9, survey 7, gateway 3 ve `test_sim_gateway_reconnect` (broker kesinti düzeneği). Ayrıca `test_sim_ground_station_backend` `PASSED`.
4. **Altyapı kuralı:** Test adımına gelmeden açılışta düşen koşu en fazla 2 kez yeniden koşulur ("failed to create domain", sim açılmadı; günlükten gösterilir). Yeniden koşu ve sebebi kayda yazılır. ×10 parkurlarda yeniden koşu yok; düşen sayılır.
5. **Bilgi (eşik değil):**
   - `test_sim_terrain_grass` ×1;
   - negatif parkurda en yakın `base_link` mesafeleri (çukur, hendek);
   - "Collision Ahead - Exiting" sayısı;
   - düşen koşuların sebebi.

**Sıra** (EXP_RELEASE_005 deneme 4 ile aynı; tek Gazebo; koşu sırasında derleme/eşitleme yok):
1. eğim, dağ, pürüz, kaygan, düzlük, eşleme ×10;
2. tam kabul ×1;
3. çukur ×10, LiDAR kaybı ×10, tarama ×2, ot ×1;
4. GS backend ×1.

**Ortam:**
- Ubuntu 22.04.5, yerli ROS 2 Humble, Gazebo Fortress, GLIM 1.2.2, Nav2; `IKA_SIM_NATIVE=1`, `scripts/native_env.sh oguzhan`.
- Broker `eclipse-mosquitto:2.0.18`, kimlik doğrulamasız, 127.0.0.1:1883.
- Fiziksel donanım yok.
- Betik `~/ika_r18_runs/v05/run.sh`, `IKA-wt-r12` çalışma ağacında tam derleme.
- Başlamadan önce ros2 daemon sıfırlanır (EXP_COLOR_015 altyapı dersi).

## Sonuçlar (2026-12-07 02:45, Oğuzhan Elmas)

**Karar: GEÇMEDİ — terfi yok.** `main` ve `sim-v0.4` etiketi olduğu gibi kaldı; `sim-v0.5` etiketi konmadı. Ölçüt 2 düştü (tarama 2/3).

- Aday: `e563adf` (derleme 18:36:52). Koşu 18:36 → 02:45. Yeniden koşu yok; altyapı kuralı hiç kullanılmadı.

| Ölçüt | Sonuç | |
|---|---|---|
| 1. ×10 parkurlar | eğim 9/10, dağ 10/10, çukur 10/10, pürüz 10/10, kaygan 10/10, düzlük 10/10, eşleme 10/10, LiDAR kaybı 10/10 | GEÇTİ |
| 2. `test_sim_survey` 3/3 | tam kabul 1/1, seri 1/2 → **2/3** | **DÜŞTÜ** |
| 3. tam kabul 20/20 + GS backend | 20/20 `PASSED`, `test_sim_ground_station_backend` `PASSED` | GEÇTİ |
| 4. altyapı kuralı | yeniden koşu gerekmedi | — |

**Düşen koşular:**

- **Tarama, seri koşu 2** (`v05/s3/test_sim_survey/2.log`): `test_6_box_small_completed` "`reverse_refused` unexpectedly found".
  - Kutu alanında delik turunun 2. yoklamasında tarama yöneticisi 1.95 m geri çıkmayı reddetti: "ground behind is neither validly scanned nor the body's own track" (satır 1857).
  - Ayrıntı satırı: probes `hole_not_reached 4, hole_partial 2, hole_reverse_refused 1, hole_succeeded 5`; "body on unscanned ground 0.28 m2".
  - Ret güvenlik yönünde (görülmemiş zemine geri gidilmedi); ama test bunu kabul etmiyor.
  - Geçmiş: aynı hata `nav009/r_p8` koşusunda bir kez görüldü. `sim-v0.4`'ten beri ikinci kez; seyrek ama tekrar eden bir kusur.
  - Bu sürümdeki tek gezinme değişikliği P13 (ızgara eşleme). Nedenle ilişkisi gösterilmedi.
- **Eğim koşusu 7:** doğuşta afallama; araç (15, 0)'dan hiç kalkmadı. NavFn 14 kez "Failed to create a plan from potential when a legal potential was found", `BackUp` "unobserved ground behind" ile kesildi. Teşhis EXP_NAV_018'de (kayıtlı harita ile).

**Bilgi (eşik değil):**
- Çukur parkuru ×10: düşme 0, iz örneği 0. En yakın `base_link`: çukura 0.96–1.34 m, hendeğe 0.83–1.13 m (eşik 0.92 / 0.81).
- "Collision Ahead - Exiting":
  - eğim ×10'da toplam 9 (koşu başı 0–3);
  - çukur ×10'da 19;
  - tam kabulde 0.
- Dağda kuzey kilidi (14.3, 3.1): 0/10.
- Ot ×1 `PASSED`; ölümcül pay ot 0.065 (1904 hücre).

**Sonraki adım:**
- Tarama yöneticisinin geri çıkma reddi ayrı bir aday deneyiyle ele alınacak. Aday adı: geri çıkışta aracın kendi izinin kapsamı, ya da reddedilen yoklamanın kısmi sayılması.
- EXP_NAV_017'nin sürülmüş iz kayıtçısı ile aynı fikir; ama tarama yöneticisi ayrı bir düğüm olduğu için ayrı deneydir.
- `sim-v0.5` için liste yeniden koşulacak. Ölçütler aynı kalır.

**Retin ilk okuması (Oğuzhan Elmas, 02:55; doğrulanmadı):**
- Yoklama poligonun dışından (x 4.75) başlayıp kutu poligonunun kuzey kenarı boyunca (y −1.5) ilerledi. RPP 8.16 m'de "collision ahead" ile durdu ("Controller patience exceeded").
- Izgara dolgusu 3 m olduğu için ızgara dışına taşma değil.
- Ret, geri süpürülen hücrelerin bir kısmının ne taranmış ne de gövde izi olmasından geliyor. Olası neden: çarpışma önünde dururken başın yoklama çizgisinden sapması. Hizalama yalnız 0.02–0.35 rad arasında deneniyor.
- `SURVEY_DEBUG_DIR` dökümü olmadan kesinleşmez. Aday deneyinden önce bu döküm açık bir teşhis serisi gerekir.

**Masa başı denemesi (03:20, simsiz; `rover_survey.coverage` ile):**
- Aynı kutu geometrisinde, yalnız gövde izi (hiç tarama yok) ile araç x 4.75 → 8.16 düz sürdü.
- Baş çizgiden 0–8° saparsa 0.1 m geri adım izinli. 10° (+7 cm kayma), 15°, 20° ve 30°'de reddediliyor.
- Engelleyen hep tek hücre, arka sağ köşe (gövde çerçevesi u ≈ −0.7, v ≈ −0.35 m, poligon içinde).
- Hizalama dönüşü 0.35 rad (20°) ile sınırlı ve dönüş süpürmesi de aynı kurala tabi.
- Hipotez: RPP "collision ahead" ile dururken baş 10° üstü saptı. Bu, iki olayın ortak düzenine uyuyor ama doğrulanmadı.

**Teşhis değişikliği (`feature/survey-backout-diag`, yalnız günlük; davranış değişmez):**
- Ret satırı artık şunları yazıyor: konum, başın yoklama çizgisinden sapması (derece), 0.1 m adımda engelleyen hücre sayısı ve sebebi (taranmamış/iz dışı, belirti, yasak bölge) ve ilk engelleyen hücrenin gövde çerçevesindeki yeri.
- `EvidenceGrid.reverse_refusal()` yalnız metin üretir; `reverse_allowed` aynı.
- Birim testi `test_reverse_refusal_names_the_blocking_cell`. `test_coverage.py` 69/69.
- Kural 3 (geri gitme yalnız taranmış zemin ya da kendi iz) **gevşetilmedi**.
- Olası düzeltme (aday deneyi gerekir): düz geri çıkış reddedilince geri çıkışı kendi sürülmüş izi boyunca yapmak (EXP_NAV_017 fikri). Yeni zemine girmez.

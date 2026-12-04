# EXP_NAV_006 — Duvarlı rampa: tek yol rampanın üstünden

## Deney Başlığı

Oğuzhan Elmas, 2026-12-04: "rampadan geçmesini istediğimde durdu arkasını döndü ve işlemi iptal etti"; gölge hafızası onayı ile birlikte sonraki adım "evet" (rampanın üstünden geçiş).

### Kanıt (değişiklikten önce)

- EXP_NAV_004: 25° rampanın karşısındaki hedefte gidip gelme. EXP_NAV_005 (gölge hafızası, `develop` `c37bf8c`) bunu bitirdi; araç tepede bir kez dönüp **şeridin yanından dolaşıyor**.
- Eğim parkurunun şeritleri açık yanlı. Rampanın üstünden geçme yeteneği hiç sınanmadı. 25°'de iniş platform kenarına ~1.3 m'den yakın olmadan görünmüyor.

## Değişiklik

Dünya v0.12: yalnız yeni bir parkur eklendi, `walled_ramp` (x 140, y 185):

- 25° çıkış, 1.0 m yüksekliğinde 3 m platform, 25° iniş;
- şerit 3 m geniş, iki yanı ve iki ucu 2.0 m duvarla kapalı;
- başlangıç cebi rampanın 4.5 m batısında, hedef cebi iniş eteğinin 5 m doğusunda; hedef etekten 2.5 m;
- tek yol rampanın üstünden.

Birim testi: v0.10'un bütün modelleri bayt bayt aynı, yalnız 7 yeni model (o an 14/14; ölçüt 1'deki "15/15" v0.13 testiyle sağlandı, aşağıda). (v0.11 = duvar direkleri, yalnız `feature/ditch-posts` aday dalında.)

Yeni test `test_sim_ramp_walled.py` (lane_course): a) başlangıç → hedef, b) geri; `SUCCEEDED`, gerçek konumla ≤ 0.6 m.

Not: hedef platformun uzak kenarına ~4.6 m. Bu, 5 m'lik "en yakın ulaşılabilir nokta" yedeğinin içinde kalıyor. Hedef daha uzak olsaydı yedek kenarı seçemeyebilirdi; ayrıca denenmeli.

**Mayın kuralı:** rampa yalnız arazi şeklidir; "geçilebilir" yalnız hareket iznidir.

## Hipotez ve kabul ölçütleri

Koşudan önce sabit (2026-12-04 14:36).

1. `rover_simulation` dünya testleri 15/15.
2. **Taban** (`develop` davranışı + dünya v0.12) ×2, keşif, sayılmaz. Kaydedilecekler:
   - a) ve b) sonucu;
   - araç platformun uzak kenarına kaç metre yaklaştı, inişi gördü mü (katman dökümü);
   - gerekçe kodu ya da gidip gelme.
3. Taban geçerse (2/2) rampa geçişi bugünkü `develop`'ta çalışıyor demektir; aday gerekmez, test ×5 kabul serisine geçer (ölçüt o deneyde yazılır).
4. Taban düşerse sebebe göre tek değişkenli aday; ölçütleri o aday için koşudan önce bu dosyaya eklenir.

## Ortam

- Experiment ID: EXP_NAV_006
- Tarih: 2026-12-04 öğleden sonra –
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Dal: `feature/ramp-walled` (`origin/develop` `c37bf8c` üstüne). Dünya derleme sırasında üretilir: koşudan önce `colcon build --packages-select rover_simulation rover_bringup` (Gazebo kapalıyken).
- Fiziksel donanım: yok.

## Sonuçlar

### Taban v0.12 ×2 (keşif, `r12` `4789cdd`, 2026-12-04 14:10–14:42) — parkur geçersiz

| Koşu | Sonuç | Nerede bitti | En büyük konum hatası (harita, gerçeğe göre) |
|---|---|---|---|
| 1 | a) düştü | başlangıç cebinin yakınında; "map gate: forward zeroed (mapped hazard ahead)" | 1.75 m; `base_z` −0.38'e kaydı |
| 2 | a) `ABORTED` (durum 6), 87 s | rampanın üstünde (z 0.80), hedefe 8.36 m | 2.79 m |

- İki koşuda da `lio_map_bridge` art arda map → odom düzeltmesi reddetti (0.89–1.54 m).
- Sebep rampa değil, **konum**: düz duvarlı 3 m koridorda GLIM kayıyor. Hendek koridorundaki (EXP_TERRAIN_014 koşu 1, 7.2 m) ile aynı tür bozulma.
- Rampa sorusu hiç sorulamadı. Bu yüzden iki koşu da sayılmaz.

### Sapma: dünya v0.13 (koşudan önce yazıldı, 2026-12-04 ~15:00)

- Tek değişiklik dünyada: duvarlı rampa şeridinin yan duvarlarının üstüne, **şeridin dışında**, tohumlu direkler.
  - Tarif hendek şeridinin v0.11 direkleriyle aynı (EXP_TERRAIN_015): 0.25 m kesit, aralık 0.8–2.0 m, yükseklik 0.3–0.9 m, tohum 20261205.
- Birim testi: v0.12'nin bütün modelleri bayt bayt aynı, yalnız `walled_ramp_post_*` eklendi, hiçbiri şeritte değil. Dünya testleri **15/15**.
- Davranış kodu değişmedi (`develop` `c37bf8c`). Ölçütler 2–4 aynen geçerli: taban v0.13 ×2 (keşif). Yine konumdan düşerse parkur yeniden ele alınır, rampa adayına geçilmez.

@@R@@

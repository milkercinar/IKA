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

Birim testi: v0.10'un bütün modelleri bayt bayt aynı, yalnız 7 yeni model. (v0.11 = duvar direkleri, yalnız `feature/ditch-posts` aday dalında.)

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

@@R@@

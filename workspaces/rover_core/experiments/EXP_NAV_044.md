# EXP_NAV_044: `develop` `f080550` uzun sınama (kuyruk oranları ölçümü)

## Deney Başlığı

**Neden:**
- Hendek ucu düzeltmesi `develop`'a girdi (`f080550`, EXP_NAV_043).
- Sahibin sözü (2026-12-09 ~19:23): "en son gerçekten emin olursan, şu ana kadar yaptığımız şeyleri baştan sona sına ve geliştirmeye çalış".
- Kalan bilinen kuyruklar: başlangıç kilidi (~%5–10), koşu ortası sıkışma (çukur kenarı, 30° etek ~%11), seyrek konum kuyruğu. Bunların yeni `develop`'taki sıklığı bilinmiyor.
- Bu deney bir adayı almaz ya da reddetmez. Yalnız ölçer; sahip kararları (kilit, sıkışma kaçışı) için sayı verir.

**Yanlılık riski ve önlem:**
- Koşu sayıları ve sınıflama kuralları koşulardan önce sabit. Sonuç ne olursa olsun bütün koşular yazılır; erken durdurma yok.
- Düşen her koşu katman kayıtlarıyla sınıflanır. Sınıflanamayan koşu "bilinmiyor" yazılır, bir sınıfa zorlanmaz.

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-10. Mod `SIMULATION_ONLY`. Kontrat değişmez.

## Değişiklik

Yok. `develop` `f080550` olduğu gibi (`IKA-wt-trench`, dal `adopt/climb-drains` = `f080550`).

## Ölçüm planı (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

**Koşular** (sırayla, bir anda tek Gazebo, çukur/yaklaşma/eğimde katman kaydı):
- `test_sim_terrain_negative` ×10;
- `test_sim_terrain_hazard_approach` ×5;
- `test_sim_terrain_slopes` ×10;
- `test_sim_terrain_mountain` ×5;
- `test_sim_localization` ×5; `test_sim_survey_lidar` ×3;
- birer kez: survey_localization, mapping, navigation, rough, slippery, ditch, smoke, colorized_points.

**Kayda geçenler:** her koşunun sonucu; çukur/hendek en yakın mesafe, düşme, iz; `c_below_cliff` durumu; düşen koşunun sınıfı.

**Düşüş sınıfları:**
- *başlangıç kilidi:* araç başlangıçtan 1.5 m içinde, ilk hedefe hiç ilerlemeden durdu;
- *koşu ortası sıkışma:* araç durduktan sonra önünde ~1 m içinde ölümcül hücre çıktı, geri/dönüş reddedildi;
- *hendek/çukur eşiği:* mesafe eşiği (çukur 0.92, hendek 0.81) altında;
- *konum:* konum hatası ölçütü;
- *bilinmiyor.*

**Beklenti (önceden yazılı, karar bağlamaz):**
- Hendek < 0.81 m: 15 koşuda 0.
- Standart regresyon eşikleri (ilk 5 çukur, ilk 5 eğim, 5 dağ, ilk 3 konum, 3 tarama, tekler, yaklaşma ilk 3) tutar.

**Karar:** yok. Sonuç sahip özetine ve bir sonraki adayın seçimine girdi olur.

## Ortam

Zincir `~/ika_r18_runs/nav044/chain.sh f080550`, `IKA-wt-trench`. Değerlendirme `eval_nav044.py`.

## Sonuç (2026-12-10, 04:35–08:03)

Kayıtlar `~/ika_r18_runs/nav044` (`eval.txt`, `reg*`, katman kayıtları `layers/`). Taban `develop` `f080550`.

| Test | Sonuç | Not |
|---|---|---|
| çukur ×10 | 10/10 | çukur 1.17–1.38 m, hendek 1.22–1.39 m, düşme 0, iz 0; `c_below_cliff` 9/10 |
| yaklaşma ×5 | 5/5 | çukur 1.16–1.27 m, hendek 1.31–1.49 m |
| eğim ×10 | **7/10** | 3 düşüş, hepsi koşu ortası sıkışma (aşağıda) |
| dağ ×5 | 4/5 | koşu 4: inişte yamaçta sıkışma |
| konum ×5 | 5/5 | |
| tarama ×3 | 3/3 | |
| tekler | geçti | hendek sapma kuralıyla: `a_lane_end` status 6, yerel (7.92, 0.00) |

**Düşüş sınıfları (ön kayıttaki tanımlarla):**
- *Koşu ortası sıkışma* (4):
  - eğim 1: 15° platform üstünde `b_back` status 6. Dönüş süpürmesini kesen hücre (10.8, −11.6) `obstacle`; yeni iniş kuralının girdisinden bağımsız. Daha önce 228 koşunun 3'ünde görülmüştü.
  - eğim 4: 30° etek, `d_30deg_teleop` etek hedefi status 6. Nav2 `Spin`/`BackUp` "Collision Ahead", kapı dönüşü kesti.
  - eğim 6: 30° hedefte vazgeçiş hedefe 4.78 m'de (eşik 4.5 m); etekte dönüşler kapıdan kesildi.
  - dağ 4: `b_back` status 6, yamaçta "Collision Ahead" ve dönüş süpürmesi kapalı.
- *Başlangıç kilidi:* 0. Kilit düzeltmesi bu tabanda yoktu (`7a0cc2d` sonradan alındı); 46 koşunun başlangıcında görülmedi.
- *Hendek/çukur eşiği:* 0. Hendek < 0.81 m: 15 koşuda 0 (beklenti tuttu).
- *Konum:* 0. *Bilinmiyor:* 0.

**Beklenti:**
- Hendek beklentisi tuttu.
- Standart regresyon beklentisi tutmadı: ilk 5 eğimde 2 düşüş (4/5 eşiği düşerdi).

**Yorum:**
- Hendek ucu düzeltmesinden sonra `develop`'un kalan ana kuyruğu koşu ortası sıkışma. Eğimde ~%30, dağda 1/5.
- Bu deneyin verisi EXP_NAV_045 (kaçış) ve EXP_NAV_046 (yay süpürmesi) seçimini destekliyor.

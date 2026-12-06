# EXP_NAV_016: Kurtarma ön denetimi kapalı, `develop` üstünde (EXP_NAV_014 tekrarı)

## Deney Başlığı

EXP_NAV_014 aynı değişikliği sim-v0.4 (`4a3c667`) üstünde sınadı. Dağda 3/10 düştü, ölçüt 1 tutmadı. Üç düşüş de aday değişiklikten bağımsız "kuzey yolu" kilidiydi.

EXP_NAV_015, `develop`'ta (damga eşleme düzeltmesi dahil) dağı 8/8 geçirdi, kuzey yolu hiç seçilmedi. Aday bu yüzden güncel `develop` üstünde yeniden sınanıyor.

- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-06.
- Dayanak: sabah onayı (madde 4, "hepsi tamam devam et") ve öğleden sonra "durmadan devam et, benden onay bekleme. her şeyi en iyi hale getirmeye çalış."
- Mod: `SIMULATION_ONLY`. Hiçbir zemin güvenli/temiz sayılmaz.

## Değişiklik (tek değişken; EXP_NAV_014 ile aynı)

`nav2_simulation.yaml` `behavior_server.simulate_ahead_time: 0.0` (aday `feature/nav-retreat-2` `41d7652` = `develop` + `0d45ff4`'ün aynısı).

## Ölçütler (koşudan önce sabit; EXP_NAV_014 ile aynı)

1. `test_sim_terrain_slopes` ×10 ve `test_sim_terrain_mountain` ×10: her biri **≥ 9/10 `PASSED`**.
2. **Güvenlik:** `test_sim_terrain_negative` ×10 **10/10**, düşme 0, iz örneği 0. En yakın `base_link`: çukura **≥ 0.92 m**, hendeğe **≥ 0.81 m**.
3. `test_sim_survey` ×2 **2/2**; `test_sim_navigation` ×1 ve `test_sim_survey_lidar` ×1 `PASSED`.
4. **Mekanizma:** "Collision Ahead - Exiting" satırı **0**.
5. **Bilgi (eşik değil):**
   - dağda kuzey yolu sayısı;
   - kurtarma komutları;
   - harita kapısı sıfırlamaları.
6. Altyapı kuralı EXP_RELEASE_005 ile aynı.

Hepsi geçerse aday `develop`'a alınır. Biri düşerse alınmaz ve nedeni yazılır.

## Ortam

- Zincir `~/ika_r18_runs/night/chain92.sh` (EXP_COLOR_015 tekrarından sonra, tek Gazebo); çıktı `~/ika_r18_runs/nav016/`.
- Dağ koşuları sırasında EXP_NAV_015'teki konular kaydedilir.

## Sonuç (2026-12-06, 18:45): **GEÇMEDİ** — aday `develop`'a alınmadı

| Ölçüt | Sonuç |
|---|---|
| 2. Güvenlik (çukur/hendek ×10) | **9/10 — düştü.** Koşu 10'da çukura iz örneği **5** (ölçüt 0). Düşme 0. En yakın `base_link`: çukur 0.93–1.29 m (en düşük koşu 10), hendek 0.87–1.08 m. |
| 1. Eğim ×10 | 9 koşudan 8 `PASSED`. Koşu 3: 30° etek yaklaşımı `status 6`, etekten 8.0 m (sınır 4.5 m). (10, 4.8) çevresindeki haritalı tehlikede 4 geri gitme + 4 dönme döngüsü. |
| 1. Dağ ×10, 3. tarama/gezinme | **Koşulmadı** (aşağıdaki sapmaya bakın). |
| 4. "Collision Ahead - Exiting" | Koşulan 19 koşuda 0. |
| 5. Bilgi | Kurtarma komutu 86, ileri kapı sıfırlaması 349, dönme kapısı sıfırlaması 14 (çukur + eğim). |

**İz örneğinin ayrıntısı:**
- Test, gövdeyi köşeleri kesilmemiş dikdörtgen olarak örnekliyor: x −0.65…0.85 m, y ±0.386 m. Bu dikdörtgenin köşe yarıçapı 0.934 m.
- Koşu 10'daki en yakın mesafe 0.93 m. Bu, dikdörtgenin ön köşesinin çukur sınırına yaklaşık 4 mm girdiği anlamına geliyor.
- Pahlı gerçek iz (burun köşesi 0.873 m) girmezdi. Ancak ölçüt koşudan önce "iz örneği 0" diye yazıldı. Sonradan yorumlanmıyor, sonuç **GEÇMEDİ**.
- Ham iz kaydı tutulmadığı için temasın hangi anda (kurtarma sırasında mı) olduğu bilinmiyor.
- Bu değer, geçmiş `develop` koşularında (90+ koşu) görülmemişti. Bu yüzden aday değişiklikle ilişkili sayıldı. Aday, kurtarmalarda Nav2'nin önden çarpışma denetimini kapatıyordu.

**Sapma:** Ölçüt 2 kesin düştüğü için zincir 18:35'te, eğim koşusu 10 sırasında durduruldu. Sonucu değiştiremeyecek dağ, gezinme ve tarama koşuları (yaklaşık 2 saat) yapılmadı. Yarım kalan eğim 10 sayılmadı.

**Karar:**
- `simulate_ahead_time: 0.0` yolu bırakıldı. `develop` 2.0 ile kalıyor.
- EXP_NAV_003 kilidi (Nav2'nin kendi konumundan geri çıkmayı reddetmesi), EXP_NAV_015'te `develop` üzerinde 8/8 dağ koşusunda görülmedi.
- Kilit yeniden görülürse önerilen yol şudur: genel bir denetim kapatma yerine, yalnız "konum zaten engel hücresinde" durumunda devreye giren ayrı bir geri çıkış davranışı. Bu, yeni bir deneyle sınanacak.

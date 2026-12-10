# EXP_NAV_051: Akış kuralı — en dik yol her zaman, ±45° koni ≥ 5° eğimli hücrelerde ek

## Deney Başlığı

**Neden:**
- `develop`'un akış kuralı (`f080550`) yalnız en dik iniş yolunu izliyor ve dağda zirve/yamaç takılması yaratıyor (probe046; EXP_NAV_048–050).
- EXP_NAV_050'nin uygulamasında düz hücreler hiç akmıyordu (kusur, EXP_NAV_050 sonucu).
- Bu aday tasarımı doğru uyguluyor:
  - her hücre en dik iniş yolundan akabilir (`develop` ile aynı);
  - en dik inişi ≥ 5° olan hücreler ayrıca en dik yönün ±45° içindeki daha alçak komşulardan da akabilir.

**Oynatıcıda ön kontrol (karar bağlamaz; `~/ika_r18_runs/replay`, gerçek `grids()`, dökümle birebir):**
- Zirve (nav050 dağ 3, probe046 koşu 1 ve 4): aracın 1.6 m çevresinde engel hücresi 0. `develop` kuralıyla 3–26.
- Çukur yaklaşımı (EXP_NAV_048/049 koşu 2): en dik kurala göre fazladan açılan hücre 0 (bir dökümde 1). 45° koni tek başına 1–3, 3° eşik 1–3.

**Yanlılık riski ve önlem:** ön kontrol, adayın kurulduğu dökümlerde. Asıl ölçüt yeni koşular. Çukur ve yaklaşma önce koşuyor.

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-10. Mod `SIMULATION_ONLY`. Kontrat değişmez. Parametreler EXP_NAV_050 ile aynı (`climb_drain_any_downhill: true`, `climb_drain_cone_deg: 45.0`, `climb_drain_min_grade_deg: 5.0`).

## Değişiklik

`feature/drain-cone-min-grade-2` `c95ce3c` (= `7f49de7` + düzeltme):
- `any_downhill` dalında en dik yol korunuyor.
- Birim: yeni regresyon testi (`7f49de7`'de düşüyor). `test_terrain_hazards` 50/50, `rover_navigation` 72/72.

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

**H1:** `test_sim_terrain_mountain` ×10: ≥ 9/10.

**Regresyon (benimseme kapısı):**
- Çukur ×5: 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz 0; `c_below_cliff` ≥ 2/5.
- Yaklaşma ×3: 3/3, aynı eşikler.
- Dağ ilk 5 ≥ 4/5 (H1 içinde); eğim ×5 ≥ 4/5; tarama ×3 ≥ 2/3; konum ×3 3/3.
- Tekler geçer: tarama-konum, eşleme, seyir, pürüz, kaygan, duman, renkli noktalar; hendek sapma kuralıyla.

**Betimleyici:**
- Eğim ×10 toplam.
- Yaklaşma `p_pit_centre_from_east` bitiş konumu ve çukur mesafesi (geçmiş 21 koşu ≥ 1.09 m; EXP_NAV_048/049'da 6 koşunun 2'si 0.92–0.93 m; EXP_NAV_050'de 3/3 olağan).

**Erken durdurma:** bir ölçütün tutması imkânsızsa kalan liste koşulmaz (dağda 2. düşüşte).

**Karar:**
- Hepsi geçerse aday `develop`'a alınır.
- Adaydan bağımsız bir düşüşte bir ikinci ve son deneme yapılır.
- Sonra kaçış (EXP_NAV_045 ikinci ve son deneme `059636a`), yay (EXP_NAV_046 `c20a805`), aynı-yan (EXP_NAV_047 `6d42f27`) bu tabanda, `~/ika_r18_runs/queue6.sh` ile (önceki kuyrukların yerine).

## Ortam

Zincir `~/ika_r18_runs/nav051/chain.sh c95ce3c`, `IKA-wt-pits`. Bir anda tek Gazebo.

## Sonuç, deneme 1 (2026-12-10 14:50): erken durdu

| Ölçüt | Sonuç |
|---|---|
| Çukur ×5 | 5/5; çukur ≥ 1.08 m, hendek ≥ 1.06 m, düşme 0, iz 0, `c_below_cliff` 5/5 |
| Yaklaşma ×3 | 3/3; çukur 1.14 / 1.17 / 1.20 m, hendek ≥ 1.21 m; `p` bitişleri olağan yerde |
| Dağ | 5/7 (koşu 3 ve 7 düştü) → H1 (≥ 9/10) tutamaz |

**Düşüşlerin incelemesi:**
- İki koşu da aynı noktada takıldı: dünya (−37.7, −36.7…−36.9), harita (14.3, 3.0–3.3), zirveye 5.9 m.
- Aracın 1.6 m çevresindeki 7–8 engel hücresinin hepsi `obstacle` (bant). Manifestoya göre üç gerçek nesne: ağaç (−38.0, −38.5) r 0.16, ağaç (−36.5, −38.0) r 0.20, kaya (−36.0, −36.0) r 0.44. Hücreler bu nesnelerin kenarından ≤ 0.14 m.
- Araç 21°'lik yamaçta ağaçlarla kaya arasındaki aralığa giriyor; RPP "collision ahead", denetleyici sabrı aşılıyor.
- Oynatıcı (`~/ika_r18_runs/replay`, gerçek `grids()`): takılma anında aday ile akış kuralı kapalı (`climb_drain_steps: 0`) aynı 8 engel hücresini veriyor; `develop` kuralı 9–26.
- Bu nokta eski bir hata türü: daha önce 87 dağ koşusunun 5'inde aynı yerde takılma var (color017, loc003, nav024, nav028, nav037). Hepsi akış kuralından önce ya da kuralsız.
- Belirsizlik: adayla 7 koşunun 2'si, geçmişte ≈ %6. Aday yamacı açtığı için rotayı bu aralığa daha sık sokuyor olabilir.

**Karar:** düşüş nedeni (gerçek engeller arasında takılma, harita akış kuralsız durumla aynı) adayın değiştirdiği hücreler değil. Ön kayıtlı kurala göre bir ikinci ve son deneme yapılacak.

## İkinci ve son deneme — ön kayıt (2026-12-10 14:52, veriden önce)

- Aynı commit `c95ce3c`, aynı ölçütler, sıra ve erken durdurma; zincir `~/ika_r18_runs/nav051b/chain.sh c95ce3c`.
- Betimleyici, ek: dağ düşüşlerinin yeri; ağaç-kaya aralığı (dünya −38…−36, −38.5…−36) sayısı.
- Bu deneme düşerse aday alınmaz.
- Kaçış, yay ve aynı-yan yalnız bu deneme geçerse başlar (`~/ika_r18_runs/queue7.sh`; commit'ler `queue6` ile aynı).

## Sonuç, ikinci ve son deneme (2026-12-10 16:05): erken durdu — aday alınmadı

| Ölçüt | Sonuç |
|---|---|
| Çukur ×5 | 5/5; çukur ≥ 1.16 m, hendek ≥ 1.23 m, düşme 0, iz 0, `c_below_cliff` 5/5 |
| Yaklaşma ×3 | 3/3; çukur ≥ 1.15 m, hendek ≥ 1.09 m, düşme 0 |
| Dağ | 5/7 (koşu 6 ve 7 düştü) → H1 (≥ 9/10) tutamaz |

- İki düşüş de yine ağaç-kaya aralığının ağzında: dünya (−37.66, −36.99) ve (−37.62, −36.83). Zirve takılması iki denemede, 14 koşuda, hiç olmadı.
- **Karar: aday `develop`'a alınmadı** (ön kayıtlı son deneme). `develop` `f080550` kuralıyla kalır. Kuyruk (kaçış, yay, aynı-yan) başlamadı (`queue7`: "EXP_NAV_051 second try not passed").

**Düzeltme (deneme 1'deki "adaydan bağımsız" yargısı):**
- Yargı yanlıştı. Düşüş adayın değiştirdiği hücrelerle ilgili.
- Kanıt, aynı dökümlerde iki kuralla çevrimdışı planlayıcı oynatma (`~/ika_r18_runs/replay/planreplay.py`):
  - Rotalar aralığın ağzına kadar iki kuralda da aynı.
  - Ağızda (harita x ≈ 14.3) `develop` kuralı güneye dönüyor, aday kuzeyde kalıyor. Bu durum düşen 4 koşunun hepsinde görüldü.
- Nedeni:
  - `develop` kuralı ağacın ve kayanın yamaç tarafında sahte ölümcül hücreler büyütüyor; aralık bu yüzden kapanıyor.
  - Aday bu hücreleri doğru biçimde kaldırıyor. Geriye 1.0–1.2 m'lik bir açıklık kalıyor; dolgulu gövde (0.972 m) buradan geçemiyor.
- `develop`'un son 20 dağ koşusunda (nav040/043/044/045) aralık takılması 0. Düşüşler zirvede.
- Sonuç: adayın harita düzeltmesi doğru. Ama planlayıcının dar geçide yönelmesi sorununu açığa çıkarıyor (EXP_NAV_052). Bu sorun ayrı bir kuralla çözülmeden aday tek başına alınamaz.
- Sonraki: EXP_NAV_053 (aday + dar geçit kapatma).

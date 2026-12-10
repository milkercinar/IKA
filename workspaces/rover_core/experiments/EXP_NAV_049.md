# EXP_NAV_049: Akış kuralı — en dik yönün ±45° içinde herhangi bir aşağı komşu

## Deney Başlığı

**Neden:**
- Akış kuralı (`f080550`) yalnız en dik iniş yolunu izliyor. Dağda iki şekilde takılma yaratıyor (probe046):
  - yamaçta en dik komşu sınıflanmamış bir hücre (bant onaylanmamış);
  - zirvede en dik iniş yolu yamaçtaki bir engel kümesinden (16.1–16.5, 4.3–4.7) geçiyor, o yüzden yukarısındaki bütün yamaç engel oluyor.
- EXP_NAV_048 (herhangi bir aşağı komşu) bunları açtı, ama çukur kenarını yana doğru akıttı (yaklaşma 0.92 m; EXP_NAV_048 sonucu).
- Bu aday, inişe yalnız en dik yönün ±45° içindeki komşulardan (en dik komşu ve iki yanı) izin veriyor.

**Dökümlerde ön kontrol (karar bağlamaz):**
- Dağ, yalnız-`obstacle_map` engel hücreleri: zirve 15/18, 17/25, 23/32 ve yamaç 4/4, 5/5 açılıyor (EXP_NAV_048: 16, 23, 24, 4, 5).
- Çukur kenarı: EXP_NAV_048'in açtığı 13 / 7 / 13 hücreden 1 / 0 / 0'ı açık kalıyor (açık olan çukurun 0.5 m doğusunda).

**Yanlılık riski ve önlem:** ön kontrol aynı dökümlerde yapıldı. Asıl ölçüt yeni koşular. Çukur ve yaklaşma önce koşuyor, eşikler aynı. Yaklaşma çukur mesafesi betimleyici olarak geçmiş 21 koşuyla (≥ 1.09 m) karşılaştırılır.

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-10. Mod `SIMULATION_ONLY`. Kontrat değişmez; yeni parametreler `climb_drain_any_downhill`, `climb_drain_cone_deg` (varsayılanlar eski davranış).

## Değişiklik

`feature/drain-any-downhill-2` `24c044b` (= `bba837f` + koni):
- `drains_to_ground(..., any_downhill, cone_deg)`. Yapılandırma: `climb_drain_any_downhill: true`, `climb_drain_cone_deg: 45.0`.
- Birim: `test_terrain_hazards` 48/48. Kapsanan durumlar:
  - çukur kenarı yana akmıyor;
  - yamaç engelin yanından çaprazla akıyor;
  - hendek ucu, adım ve uzunluk sınırları aynı.

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

**H1:** `test_sim_terrain_mountain` ×10: ≥ 9/10.

**Regresyon (benimseme kapısı):**
- Çukur ×5: 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz 0; `c_below_cliff` ≥ 2/5.
- Yaklaşma ×3: 3/3, aynı eşikler.
- Dağ ilk 5 ≥ 4/5 (H1 içinde); eğim ×5 ≥ 4/5; tarama ×3 ≥ 2/3; konum ×3 3/3.
- Tekler geçer: tarama-konum, eşleme, seyir, pürüz, kaygan, duman, renkli noktalar; hendek sapma kuralıyla.

**Betimleyici:** eğim ×10 toplam; yaklaşma çukur mesafesi geçmiş 21 koşuyla karşılaştırılır.

**Erken durdurma:** bir ölçütün tutması imkânsızsa kalan liste koşulmaz (dağda 2. düşüşte).

**Karar:**
- Hepsi geçerse aday `develop`'a alınır.
- Sonra kaçış (EXP_NAV_045 ikinci ve son deneme), yay (EXP_NAV_046), aynı-yan (EXP_NAV_047) bu tabanda.

## Ortam

Zincir `~/ika_r18_runs/nav049/chain.sh 24c044b`, `IKA-wt-pits`. Bir anda tek Gazebo.

## Sonuç, deneme 1 (2026-12-10 12:27): erken durdu

| Ölçüt | Sonuç |
|---|---|
| Çukur ×5 | 5/5; çukur ≥ 1.13 m, hendek ≥ 1.19 m, düşme 0, iz 0, `c_below_cliff` 5/5 |
| Yaklaşma ×3 | koşu 1 geçti; **koşu 2 düştü** (`s_south_of_pit` `status 6`), çukur 0.93 m, hendek 1.15 m |

**Koşu 2'nin incelemesi** (döküm `layers_0110`, aracın çukura en yakın anı):
- `p_pit_centre_from_east` çukurun güneyinde (dünya (−26.20, 0.00)) bitti, kenardan 0.93 m. Önceki 21 koşuda bu hedef (−26.4…−27.6, −0.1…−0.4) arasında bitiyordu (≥ 1.09 m).
- Aracın önündeki kenar hücreleri (harita x 2.3–3.3, y −4.9) `/mapping/map`'te düz zemin (`seen_map`), akış kuralının dışında. Aday bu dökümde yalnız çukurun batısında (x 1.5) 3 hücre açmış.
- `s_south_of_pit`: dönüş taraması (1.8–1.9, −4.8) hücresinde sıfırlandı. Bu hücre çukurun batı kenarında, iki kuralda da engel. Nav2 `backup` iki kez tamamlandı, araç çıkamadı. Bu, bilinen görev ortası sıkışma.
- **EXP_NAV_048 düzeltmesi:** o kayıtta 0.92 m'yi adayın açtığı doğu kenar hücrelerine bağlamıştım. Aracın durduğu yer (harita x ≈ 2.5) orada da düz zemindi; açılan hücreler 1 m doğudaydı. O neden kanıtlanmış sayılmamalı. Koni yine de kenarı yana akıtmayı kapatıyor ve EXP_NAV_048'e göre dar bir değişiklik.

**Karar:** doğrudan düşüş nedeni (sıkışma hücresi ve durma yerindeki kenar) adayın değiştirmediği hücreler. Ön kayıttaki kurala göre bir ikinci ve son deneme yapılacak.
- Belirsizlik açıkça not ediliyor: adaylı 6 yaklaşmanın 2'si (EXP_NAV_048 koşu 2, bu koşu) 0.92–0.93 m'de durdu; öncesinde 21 koşunun hiçbiri 1.09 m'nin altına inmedi.

## İkinci ve son deneme — ön kayıt (2026-12-10 12:28, veriden önce)

- Aynı commit `24c044b`, aynı ölçütler, sıra ve erken durdurma. Zincir `~/ika_r18_runs/nav049b/chain.sh 24c044b`.
- Betimleyici, ek: `p_pit_centre_from_east` bitiş çukur mesafesi ve konumu, her yaklaşma koşusu için.
- Bu deneme düşerse aday alınmaz.
- Kaçış, yay ve aynı-yan adayları yalnız bu deneme geçerse başlar. `~/ika_r18_runs/queue4.sh`, EXP_NAV_045/046/047 eklerinde adı geçen `queue3.sh`'nin yerine geçer; commit'ler aynı.

## İkinci deneme geri çekildi (2026-12-10 12:31)

İkinci deneme (`nav049b`) hiçbir sonuç üretmeden (ilk çukur koşusu sürerken) Oğuzhan Elmas tarafından durduruldu.
- Neden: deneme 1 koşu 2'nin dökümlerinde, aday çukurun batı duvarının yanındaki düz plato hücrelerini (x 1.5, y −4.9…−5.3) açmış. Bu hücrelerin "iniş yönü" 0.01 m'lik gürültü.
- Araç `p` hedefinde çukurun güney kenarı boyunca bu hücrelere yöneldi; dönüş taraması (1.6–1.9, −4.8)'de sıfırlandı ve araç sıkıştı.
- Yani deneme 1'deki düşüşün adaydan bağımsız olduğu varsayımı zayıfladı.
- Daha dar aday EXP_NAV_050 (koni yalnız ≥ 5° eğimli hücrelerde) bunu dökümlerde kapatıyor.
- Aday alınmadı.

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

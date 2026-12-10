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

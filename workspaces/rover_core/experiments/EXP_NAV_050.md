# EXP_NAV_050: Akış kuralı — ±45° koni yalnız ≥ 5° eğimli hücrelerde

## Deney Başlığı

**Neden:**
- Akış kuralı (`f080550`) yalnız en dik iniş yolunu izliyor; dağda takılma yaratıyor (probe046; EXP_NAV_048/049).
- EXP_NAV_049'un ±45° konisi dağı açtı. Ama düz zeminde iniş yönü gürültü: çukurun batı duvarı yanındaki düz plato hücreleri (pencere minimumu yüzünden engel bandında) açıldı. Araç çukur kenarı boyunca onlara yöneldi ve sıkıştı (EXP_NAV_049 deneme 1 koşu 2).
- Bu aday koniyi yalnız en dik inişi ≥ 5° olan hücrelere uyguluyor. Dağdaki takılma hücreleri 8–16°, plato gürültüsü ≈ 3°.

**Dökümlerde ön kontrol (karar bağlamaz):**
- probe046 dağ açılımları koniyle aynı: 23, 17, 15, 4, 5.
- EXP_NAV_048/049 yaklaşma dökümlerinde rampadan sonra çukur çevresi açılımları 1–9'dan 0'a iniyor. Başta 1–2 eğimli hücre (≥ 5°) kalıyor.

**Yanlılık riski ve önlem:** ön kontrol, adayın kurulduğu dökümlerde yapıldı. Asıl ölçüt yeni koşular. Çukur ve yaklaşma önce koşuyor, eşikler aynı.

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-10. Mod `SIMULATION_ONLY`. Kontrat değişmez. Parametreler `climb_drain_any_downhill: true`, `climb_drain_cone_deg: 45.0`, `climb_drain_min_grade_deg: 5.0` (kodda varsayılanlar eski davranış).

## Değişiklik

`feature/drain-cone-min-grade` `7f49de7` (= `24c044b` + en az eğim):
- `drains_to_ground(..., min_grade_deg, cell_m)`.
- Birim: `test_terrain_hazards` 49/49, `rover_navigation` 71/71 (commit mesajındaki "69/69" yanlış yazıldı; doğru sayı 71).

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

**H1:** `test_sim_terrain_mountain` ×10: ≥ 9/10.

**Regresyon (benimseme kapısı):**
- Çukur ×5: 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz 0; `c_below_cliff` ≥ 2/5.
- Yaklaşma ×3: 3/3, aynı eşikler.
- Dağ ilk 5 ≥ 4/5 (H1 içinde); eğim ×5 ≥ 4/5; tarama ×3 ≥ 2/3; konum ×3 3/3.
- Tekler geçer: tarama-konum, eşleme, seyir, pürüz, kaygan, duman, renkli noktalar; hendek sapma kuralıyla.

**Betimleyici:**
- Eğim ×10 toplam.
- Her yaklaşma koşusu için `p_pit_centre_from_east` bitiş konumu ve çukur mesafesi; geçmiş 21 koşu ≥ 1.09 m, adaylı (048/049) 6 koşunun 2'si 0.92–0.93 m.

**Erken durdurma:** bir ölçütün tutması imkânsızsa kalan liste koşulmaz (dağda 2. düşüşte).

**Karar:**
- Hepsi geçerse aday `develop`'a alınır.
- Adaydan bağımsız bir düşüşte bir ikinci ve son deneme yapılır.
- Sonra kaçış (EXP_NAV_045 ikinci ve son deneme `5491f1d`), yay (EXP_NAV_046 `4cf2148`), aynı-yan (EXP_NAV_047 `a9d0aae`) bu tabanda, `~/ika_r18_runs/queue5.sh` ile (`queue3/4.sh`'nin yerine).

## Ortam

Zincir `~/ika_r18_runs/nav050/chain.sh 7f49de7`, `IKA-wt-lock`. Bir anda tek Gazebo.

## Sonuç (2026-12-10 13:37): durduruldu, alınmadı (uygulama kusuru)

| Ölçüt | Sonuç |
|---|---|
| Çukur ×5 | 5/5; çukur ≥ 1.03 m, hendek ≥ 1.26 m, düşme 0, iz 0, `c_below_cliff` 3/5 |
| Yaklaşma ×3 | 3/3; çukur 1.14 / 1.16 / 1.23 m, hendek ≥ 1.13 m |
| Dağ | 5/6 (koşu 3 zirvede düştü), sonra durduruldu |

- Yaklaşmada `p_pit_centre_from_east` bitişleri olağan yerde: (−26.48, −0.43), (−26.47, −0.22), (−26.71, −0.47).
- **Kusur (dağ koşu 3 incelemesi):**
  - Çevrimdışı oynatıcı `~/ika_r18_runs/replay/replay.py`, gerçek `map_projection.grids()`'i dökümdeki durumla çalıştırıyor; dökümle 0 hücre farkı var.
  - Bu oynatıcı gösterdi ki `climb_drain_min_grade_deg` altındaki düz hücreler en dik iniş yolunu da kaybediyor, yani hiç akamıyor (develop'tan sıkı; kayıttaki "düz hücreler en dik kuralda kalır" tasarımına aykırı).
  - Zirvenin 4–5°'lik düzlük hücreleri bu yüzden engel oldu (aracın 1.6 m çevresinde 4–6 hücre).
- Düzeltilmiş aday EXP_NAV_051 (`c95ce3c`). Oynatıcıda zirve engel hücreleri 0; çukur çevresinde en dik kurala göre fazladan açılan hücre 0 (bir dökümde 1).

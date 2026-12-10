# EXP_NAV_048: Akış kuralı — en dik iniş yerine herhangi bir aşağı komşu

## Deney Başlığı

**Neden:**
- Akış kuralı (`f080550`, EXP_NAV_042/043) gelince dağ testi geriledi.
  - Kuraldan önce `develop` 15/15 ve EXP_NAV_040 5/5 geçiyordu.
  - Kuraldan sonra EXP_NAV_043 + 044'te 9/10, EXP_LOC_009 + 045'te 5/10.
- Teşhis probe046 (`~/ika_r18_runs/probe046`, `e0ba0c4`, dağ, katman dökümlü), koşu 1:
  - Araç zirveye 7 m kala yamaçta (harita ~(14–15, 2–6)) takıldı.
  - Engel hücresi (15.1, 5.9): düzgün 16° yamaç, `obstacle_map`, `climbable` değil. Çevresindeki 7×7 hücrenin neredeyse hepsi tırmanılabilir.
  - Nedeni: en dik aşağı komşusu gözlenmiş ama bant dönüşü henüz onaylanmamış bir hücre. Bu hücre `/mapping/map`'te ne zemin ne engel, yani hiçbir zaman tırmanılabilir değil. Kural yalnız en dik inişi izlediği için hücre "yere akmıyor" sayıldı.
  - Aday kuralla aynı dökümde iki takılma hücresi de akıyor. Dökümdeki 1459 ve 1556 tırmanılabilir hücrenin hiçbiri kaybolmuyor.

**Yanlılık riski ve önlem:**
- Gevşeme, hendek kuralının amacına dokunabilir. Bu yüzden önce çukur ×5 ve tehlike yaklaşımı ×3 koşuyor, eşikler aynı.
- Birim testinde hendek ucunun uzak duvarı yeni kuralla da akmıyor (bütün aşağı komşuları hendeğe çıkıyor).

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-10. Mod `SIMULATION_ONLY`. Kontrat değişmez; yalnız yeni parametre `climb_drain_any_downhill` (varsayılan kapalı, yapılandırmada açık).

## Değişiklik

`feature/drain-any-downhill` `bba837f` (= `develop` `9729f1c` + aday):
- `terrain_hazards.drains_to_ground(..., any_downhill)`: bir eğim hücresi, kesin daha alçak ve düşüşü ≤ `max_step` olan herhangi bir 8-komşusu akıyorsa akar.
- `max_steps` (60), tek adımda düşüş sınırı ve çanak kuralı aynı.
- Birim: `test_terrain_hazards` 46/46 (yeni 2 test).

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

**H1:** `test_sim_terrain_mountain` ×10: ≥ 9/10 geçer (kuraldan önceki düzey).

**Regresyon (benimseme kapısı):**
- `test_sim_terrain_negative` ×5: 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz 0; `c_below_cliff` ≥ 2/5.
- `test_sim_terrain_hazard_approach` ×3: 3/3, aynı eşikler.
- Dağ ilk 5 ≥ 4/5 (H1'in içinde); eğim ×5 ≥ 4/5 (ilk 5 koşu); tarama ×3 ≥ 2/3; konum ×3 3/3.
- Birer kez geçer: tarama-konum, eşleme, seyir, pürüz, kaygan, duman, renkli noktalar.
- Hendek ×1: sapma kuralı (`a_lane_end` `status 6`, araç (7.8–8.1, 0) yakınında).

**Betimleyici (karar bağlamaz):** eğim 5 koşu daha (toplam ×10); dağ koşularında zirve dönüş taraması uyarıları sayılır.

**Erken durdurma:** bir ölçütün tutması imkânsızsa kalan liste koşulmaz (dağda 2. düşüşte).

**Karar:**
- H1 ve regresyon geçerse aday `develop`'a alınır.
- Sonra EXP_NAV_045'in kaçış adayı (ikinci ve son deneme), kapı yay süpürmesi ve aynı-yan eğim penceresi bu tabanda yeniden ön kayıtla denenir.

## Ortam

Zincir `~/ika_r18_runs/nav048/chain.sh bba837f`, `IKA-wt-lock`. probe046 bittikten sonra başlar. Bir anda tek Gazebo.

## Teşhis eki (2026-12-10 10:44, ön kayıttan sonra; eşikler değişmedi)

probe046 bitti: dağ 3/5 (koşu 1 yamaçta, koşu 4 zirve dönüşünde düştü).
- Koşu 4: zirvede (19.9, 1.8) dönüş taraması (19.2–19.4, 2.2–2.4) sürekli sıfırlandı. Kaçış 3 kez "arkada ölümcül/bilinmeyen" diye reddetti.
- Takılma süresince araç çevresindeki (1.6 m) yalnız-`obstacle_map` engel hücreleri: 18–32. Hepsi 8–16° eğim.
- En dik iniş kuralıyla bunların 0–1'i akıyor; aday kuralla 16/18 – 24/32 (yaklaşık hesap: döküm `climbable` + bu hücreler eğim sayıldı).
- Kalan 2 hücre (19.5–19.7, 3.5) dönüş taramasının dışında.
- Sonuç: zirve takılması da yamaç takılmasıyla aynı mekanizma. Kilit v2 ve kaçış adayı bu hatadan bağımsız.

## Sonuç (2026-12-10 11:37): durduruldu, alınmadı

Zincir dağ koşu 1'den sonra Oğuzhan Elmas tarafından durduruldu. Neden: adayın çukur kenarını aşındırdığı katman dökümüyle kanıtlandı. Ön kayıtlı eşik kâğıt üstünde tuttu, ama aday kusurlu.

| Ölçüt | Sonuç |
|---|---|
| Çukur ×5 | 5/5; çukur ≥ 1.03 m, hendek ≥ 1.05 m, düşme 0, iz 0, `c_below_cliff` 4/5 |
| Yaklaşma ×3 | 3/3; çukur 1.16 / **0.92** / 1.13 m, hendek ≥ 1.18 m |
| Dağ | 1/1 (koşu 1 geçti), sonra durduruldu |

**Kusur (yaklaşma koşu 2):**
- Araç çukura güneyden yaklaştı ve kenarın 0.92 m yakınında durdu. Önceki 21 yaklaşma koşusunda en az 1.09 m idi.
- Dökümde çukur kenarındaki düz plato hücreleri (harita y −4.9, x 3.5–4.5) tırmanılabilir sayılmış.
- Çukur duvarı sığ açıdan görüldüğü için kademeli iniyor (−0.28, −0.46, −0.63 m; adımlar ≤ 0.2 m). En dik iniş duvara çıktığından eski kural bu kenar sırasını engel tutuyordu.
- Aday, kenarı yanındaki plato komşusu üzerinden (0.01 m gürültü farkı) "akıttı".

**Sonraki aday EXP_NAV_049:** iniş yalnız en dik yönün ±45° içindeki komşulardan. Aynı dökümlerde kenar açıklıkları 7–13'ten 0–1'e iniyor; dağ hücreleri yine açılıyor.

## Düzeltme (2026-12-10 12:30)

Yukarıdaki "kusur" bağlantısı kanıtlanmış değil. Aracın en yakın durduğu yer (harita x ≈ 2.5) düz zemindi (`seen_map`, akış kuralının dışında); aday tarafından açılan kenar hücreleri (x 3.5–4.5) 1 m doğudaydı. Ayrıntı EXP_NAV_049 "Sonuç, deneme 1". Durdurma kararı değişmiyor: EXP_NAV_049 daha dar bir değişiklik ve kenarın yana akmasını dökümlerde kapatıyor.

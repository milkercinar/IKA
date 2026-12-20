# EXP_NAV_054: Kaydırılmış engel kümeleri arasındaki dar geçidi kapatma (en yakın çift doğrusu)

## Deney Başlığı

**Neden:**
- EXP_NAV_053 (`develop` `416b229`) dağda 9/10 geçti. Kalan tek düşüş (koşu 10) yine ağaç-kaya aralığının ağzında: dünya (−37.69, −36.88).
- Bu koşuda iki küme birbirine göre kaymış duruyor; aralarında bir satır, sütun ya da 45° çapraz yok. `narrow_passages` satır, sütun ve çaprazları taradığı için bu açıklığı görmüyor.
- Geçmişteki 5 aralık takılmasının hepsinde (EXP_NAV_051 ×2, ikinci deneme ×2, EXP_NAV_053 ×1) araç ağza 52. dökümde varıyor.

**Aday mekanizma** (`th.narrow_pair_segments`):
- İki dikili engel kümesi alınır: `obstacle` bandı, ölümcül, 8-bağlı, her biri ≥ 4 hücre.
- Bu iki kümenin en yakın hücreleri arasındaki serbest açıklık ≤ 1.3 m ise (hücre merkezleri ≤ 1.5 m), iki hücreyi birleştiren 4-bağlı doğru parçası ölümcül yapılır.
- Bir duvar, planlayıcının açıklıktan geçmesini engellemeye yeter.
- EXP_NAV_053'teki istisnalar aynen geçerli:
  - yalnız gözlenmiş hücreler kapanır;
  - `driven` hücreler açık kalır;
  - rampa kenarı, gölge ve çukur payı sınır sayılmaz;
  - gövde altı serbest bırakma kuralı sonra uygulanır.
- Satır/sütun kuralı değişmez: `narrow_passage_max_width_m` 1.2. Yeni parametre `narrow_passage_pair_max_width_m` 1.3; varsayılanı 0, yani kapalı.

**Neden 1.3 m:**
- 1.2 m'de bu kural açıklığı ancak araç ağzın içindeyken kapatıyor (dökümler 55–57). Arka taraftaki engel yamacın arkasında kalıyor ve geç görünüyor.
- 1.3 m'de aynı 5 koşunun hepsinde açıklık, araç ağza varmadan kapanıyor: dökümler 43–47, araç x 10.7–12.0.

**Çevrimdışı ön kontrol (karar bağlamaz):**
- Ölçü: kapanan hücrelerin, aracın sonraki 10 dökümde üstünden geçtiği hücrelerle kesişimi.
  - EXP_NAV_053'ün 28 koşusu: 0.
  - Bütün kayıtlı 183 döküm dizini: 180'inde 0.
    - Eski bir `develop` eğim koşusunda (`nav044`) 1 hücre.
    - Kaçış sahnesinin 2 koşusu: bloğun yüzü, gövdenin altı; serbest bırakma kuralı bu hücreleri açıyor.
- Eski geçit dünyası haritalarında (`nav010`–`nav018p`, 1.3–1.8 m geçitler, 0.1 ve 0.2 m ızgara) iz hiçbir kapanan hücreden geçmiyor.
- Hesap süresi bir döküm için ≤ 31 ms.
- Planlayıcı oynatması (`planreplay.py`) karışık:
  - Eski aday `c95ce3c`'nin 4 düşen koşusunun 3'ünde rota aralıktan güneye dönüyor.
  - EXP_NAV_053 koşu 10'un dökümlerinde oynatıcı zaten güneyi seçiyor, ama gerçek araç kuzeye gitti. Oynatıcı yaklaşık bir model.
- Eşikler bu dökümlerde seçildi. Asıl ölçüt yeni koşular.

**Güvenlik zinciri:**
- Yalnız sıkılaştırıyor: hiçbir hücre açılmıyor.
- "Dar Geçit Kapatma" ADR'sine ek yazıldı (`DECISIONS.md`): sahibin 17:09 onayı ve "benden onay bekleme" talimatı kapsamında.
- `develop`'a yalnız bu deney geçerse girer.
- Kontrat değişmez.

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-10. Mod `SIMULATION_ONLY`.

## Değişiklik

`feature/narrow-gap-pairs` `497670f` (`develop` `3eeb478` üstüne):
- `terrain_hazards.narrow_pair_segments` ve `_segment_cells`.
- `map_projection` parametresi `narrow_passage_pair_max_width_m` (yaml'da 1.3).
- Birim: `rover_navigation` 78/78 (3 yeni test).

Koşu sırasında `develop` queue8 adaylarıyla değişirse aday yeni `develop`'a taşınır. Bu, aşağıda "taban değişikliği" olarak yazılır; ölçütler değişmez.

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

**H1:** `test_sim_terrain_mountain` ×15 için iki koşul birlikte:
- ≥ 14/15;
- aralık ağzında (dünya (−37.7, −36.85) ± 0.5 m) takılma 0.

**Regresyon (benimseme kapısı):**
- Çukur ×5:
  - 5/5;
  - çukur ≥ 0.92 m, hendek ≥ 0.81 m;
  - düşme 0, iz 0;
  - `c_below_cliff` ≥ 2/5.
- Yaklaşma ×3: 3/3, aynı eşikler.
- Dağ: ilk 5 ≥ 4/5 (H1 içinde).
- Eğim ×5 ≥ 4/5.
- Tarama ×3 ≥ 2/3.
- Konum ×3: 3/3.
- Tekler geçer:
  - tarama-konum, eşleme, seyir;
  - pürüz, kaygan, duman;
  - renkli noktalar, tarama, tehlike.
- Hendek, sapma kuralıyla.

**Erken durdurma:**
- dağda 2. düşüşte;
- dağda ilk aralık ağzı takılmasında;
- çukur, yaklaşma ya da eğimde ölçüt imkânsızlaşınca.

**Karar:**
- Hepsi geçerse `develop`'a alınır.
- Adaydan bağımsız bir düşüşte bir ikinci ve son deneme yapılır.
- Düşerse alınmaz.

## Ortam

- Zincir `~/ika_r18_runs/nav054/chain.sh <commit>` (`IKA-wt-lock`), değerlendirme `eval_nav054.py`.
- queue8 (EXP_NAV_045 ikinci deneme, EXP_NAV_046, EXP_NAV_047) bittikten sonra koşar. Bir anda tek Gazebo.
- EXP_FULL_001 bu deneyden sonra, son `develop` ucunda koşar.

## Sonuç (2026-12-11 02:36, `nav054` `497670f`): geçti — `develop`'a alındı (`891e96a`)

Sıra notu: deney queue8 yerine `queue11` ile, EXP_NAV_045/046/047/055'ten sonra koştu. Hiçbiri alınmadığı için taban `develop` ile kod olarak aynıydı.

| Ölçüt | Sonuç |
|---|---|
| H1 dağ ×15 | **15/15**, aralık ağzı takılması 0 |
| Çukur ×5 | 5/5; çukur ≥ 1.25 m, hendek ≥ 1.19 m, düşme 0, iz 0, `c_below_cliff` 5/5 |
| Yaklaşma ×3 | 3/3; çukur ≥ 1.15 m, hendek ≥ 1.25 m |
| Eğim ×5 | 4/5 |
| Tarama ×3, konum ×3 | 3/3, 3/3 |
| Tekler | tarama-konum, eşleme, seyir, pürüz, kaygan, duman, renkli noktalar, tarama, tehlike: geçti |
| Hendek | sapma kuralıyla geçti (`a_lane_end` 6, yerel (7.92, 0.00)) |

**Eğim 3'ün düşüşü:**
- `e_30deg_top` yaklaşması 5.09 m'de bitti; sınır ≤ 4.5 m.
- Dökümlerde yeni kuralın kapattığı en yakın hücre, araç durduğu sırada ≥ 10.8 m uzakta. Düşüş kuraldan bağımsız; 30° rampa yaklaşmasının değişkenliği.

**Karar:**
- Ön kayıtlı ölçütler tuttu. `feature/narrow-gap-pairs` `develop`'a birleştirildi: `891e96a`.
- `rover_navigation` 78/78, doğrulayıcılar 6/6.

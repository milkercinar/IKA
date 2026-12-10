# EXP_NAV_053: Akış konisi + dolgulu gövdenin geçemeyeceği dar geçitleri kapatma

## Deney Başlığı

**Neden:**
- EXP_NAV_051'in akış kuralı adayı (`c95ce3c`) zirve takılmasını gideriyor: 14 dağ koşusunda 0.
- Ama aday, ağaç-kaya aralığında 4 takılma açığa çıkardı. Kanıt EXP_NAV_051 düzeltmesi ve EXP_NAV_052'de.
  - Planlayıcı (NavFn) aracı iç yarıçaplı bir daire sayıyor.
  - 1.30 m'lik aralık haritada 1.0–1.2 m görünüyor. Dolgulu gövde 0.972 m, araç 20° yan eğimde.
  - RPP aralığın ağzında her denemede "collision ahead" veriyor.
  - `develop` bu aralığa yalnız sahte ölümcül hücreler sayesinde girmiyordu.
- Bu deney akış adayını yeniden denemiyor. Yeni bir mekanizma ekliyor: aralığı tesadüfen değil, açık bir kuralla kapatmak.

**Aday mekanizma** (`th.narrow_passages`):
- Satır, sütun veya çaprazlarda, iki ucu da dikili engel kümesi olan serbest hücre koşuları kapatılır (ölümcül yapılır).
  - Dikili engel: `obstacle` bandı ve hâlâ ölümcül.
  - Küme: 8-bağlı, ≥ 4 hücre.
  - Koşu genişliği ≤ 1.2 m: yatay ve dikeyde 6 hücre, çaprazda 4 hücre.
- Yalnız gözlenmiş zemin kapatılır. Gövdenin daha önce üstünde durduğu (`driven`) zemin açık kalır.
- Rampa kenarları, gölgeler ve çukur payları sınır sayılmaz.

**Çevrimdışı ön kontrol (karar bağlamaz):**
- Kayıtlı 154 koşu dizininde şu ölçüldü: her dökümde kapatılan hücrelerin, aracın sonraki 10 dökümde üstünden geçtiği hücrelerle kesişimi.
  - Çukur, yaklaşma ve dağ: 0.
  - Eğim: 1 koşuda 1 hücre.
  - Kaçış başlangıcı: bloğun yüzü, burnun altı. Gövde altı serbest bırakma kuralı bu hücreleri zaten açıyor.
- Eski geçit koşularının son haritalarında (1.2–1.8 m geçitler, 0.1 ve 0.2 m ızgara) izin kapanan hücreye düştüğü yer: bir 1.5 m bacağında 3 nokta, gerisinde 0.
- Düşen 4 dağ koşusunun dökümlerinde planlanan rota, aralığın ağzında güneye dönüyor. Bu, `develop`'un davranışıyla aynı.

**Kural geliştirme yanlılığı:** eşikler (1.2 m, ≥ 4 hücre, yalnız `obstacle` sınırı) bu dökümlerde seçildi. Asıl ölçüt yeni koşular.

**Güvenlik zinciri:**
- Kural, araç kapısının da okuduğu haritayı sıkılaştırıyor (yeni ölümcül hücre ekliyor).
- Sonuç ne olursa olsun Oğuzhan'ın onayı ve bir ADR olmadan `develop`'a girmez.
- Kontrat değişmez: aynı konu, aynı 0–100 değerleri.

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-10. Mod `SIMULATION_ONLY`.

## Değişiklik

`feature/narrow-gap-close` `ada74c1` (= `c95ce3c` + aday):
- `terrain_hazards.narrow_passages`.
- `map_projection` parametreleri: `narrow_passage_max_width_m` 1.2 ve `narrow_passage_min_cluster_cells` 4. Varsayılan 0 = kapalı.
- Birim: `rover_navigation` 75/75 (3 yeni test).

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

**H1:** `test_sim_terrain_mountain` ×10: ≥ 9/10.

**Regresyon (benimseme kapısı):**
- Çukur ×5: 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz 0; `c_below_cliff` ≥ 2/5.
- Yaklaşma ×3: 3/3, aynı eşikler.
- Dağ ilk 5 ≥ 4/5 (H1 içinde); eğim ×5 ≥ 4/5; tarama ×3 ≥ 2/3; konum ×3 3/3.
- Tekler geçer: tarama-konum, eşleme, seyir, pürüz, kaygan, duman, renkli noktalar.
- Bu deneyde ek tekler: `test_sim_survey` ve `test_sim_hazard` (kutu, direk ve keep-out düzenleri dar geçit kuralından etkilenebilir).
- Hendek, sapma kuralıyla.

**Betimleyici:**
- Eğim ×10 toplam.
- Dağ düşüşlerinin yeri (aralık ağzı ya da başka).

**Erken durdurma:** bir ölçütün tutması imkânsızsa kalan liste koşulmaz (dağda 2. düşüşte).

**Karar:**
- Hepsi geçerse aday "simülasyonda doğrulandı" sayılır.
- Oğuzhan'a onay ve ADR için sunulur; ancak onaydan sonra `develop`'a girer.
- Adaydan bağımsız bir düşüşte bir ikinci ve son deneme yapılır.
- Düşerse alınmaz.

## Ortam

Zincir `~/ika_r18_runs/nav053/chain.sh ada74c1`, `IKA-wt-lock`, değerlendirme `eval_nav053.py`. Bir anda tek Gazebo.

## Sahip onayı (2026-12-10 ~17:09, koşular sürerken; ölçütler değişmedi)

- Oğuzhan: "onaylıyorum dar geçit kuralını, devam et. benden onay bekleme". ADR "Dar Geçit Kapatma" Accepted.
- Karar kuralı aynen geçerli: aday `develop`'a yalnız H1 ve regresyon geçerse girer. Onay artık ayrıca beklenmez.

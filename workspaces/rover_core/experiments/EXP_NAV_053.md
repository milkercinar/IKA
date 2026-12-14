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

## Sonuç (2026-12-10 19:33): geçti — `develop`'a alındı (`416b229`)

| Ölçüt | Sonuç |
|---|---|
| H1 dağ ×10 | **9/10** |
| Çukur ×5 | 5/5; çukur ≥ 1.18 m, hendek ≥ 1.22 m, düşme 0, iz 0, `c_below_cliff` 5/5 |
| Yaklaşma ×3 | 3/3; çukur ≥ 1.13 m, hendek ≥ 1.20 m |
| Eğim ×5 | 4/5 |
| Tarama ×3, konum ×3 | 3/3, 3/3 |
| Tekler | tarama-konum, eşleme, seyir, pürüz, kaygan, duman, renkli noktalar, tarama, tehlike: geçti |
| Hendek | sapma kuralıyla geçti (`a_lane_end` 6, yerel (7.94, 0.00)) |

**Betimleyici:**
- Dağ 10:
  - Ağaç-kaya aralığının ağzında takıldı: dünya (−37.69, −36.88).
  - Bu koşuda ağaç ve kaya hücreleri satır, sütun ya da 45° çapraz çizgisi üzerinde karşılıklı değil; çapraz kaymışlar. Aralarındaki gerçek uzaklık ≈ 1.21 m. Çizgi kuralı bu çifti görmüyor.
  - Çevrimdışı ölçüm (`~/ika_r18_runs/replay/euclidcheck.py`): iki küme arası Öklid kuralı 1.3 m'de bu aralığı araç x ≈ 12'deyken kapatırdı. Ama çukur testlerinde 1–3 hücrelik ara sıra çakışmalar veriyor. Aday yapılmadı, ayrı inceleme.
- Eğim 3 düştü: `d_30deg_teleop` etek hedefi `status 6`, 30° rampa dibindeki engel duvarında harita kapısı. O bölgede kuralın kapattığı hücre yok. Aynı tür takılma `develop`'ta da var (EXP_NAV_044).
- Zirve takılması 10 koşuda 0. Akış kuralı adayının toplamı 24 koşuda 0.

**Karar:** ön kayıtlı ölçütler tuttu; ADR "Dar Geçit Kapatma" sahip tarafından kabul edilmişti (~17:09). `feature/narrow-gap-close` (`c95ce3c` + `ada74c1`) `develop`'a birleştirildi: `416b229`.

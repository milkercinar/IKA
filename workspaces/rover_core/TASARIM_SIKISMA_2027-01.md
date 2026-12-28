# Tasarım notu — "tek kaçış, sonra yerinde kalma" sıkışması (sunum sonrası, Ocak 2027)

Durum: not (2026-12-23, Oğuzhan Elmas). Deney değil, karar değil. Uygulama 28 Aralık sunumundan sonra, ön kayıtlı bir EXP_NAV deneyiyle ve tam sürüm listesiyle sınanır.

## Görülen durumlar

| Nerede | Ne oldu |
|---|---|
| EXP_RELEASE_013 `slopes` 8 | 15° tepesinde dönüş "turning sweep" ile kesildi; bir kaçış; sonra "not repeated" |
| EXP_RELEASE_013 R, P4 | Rampa altı: dönüş kesildi, RPP "collision ahead"; bir kaçış; G5/P5/G6/P6 aynı noktadan düştü |
| Sunum provası r5 (kısa tur) | Çukur reddinden sonra (çukura 1,1 m) B7'ye dönüş, çukur dudağı yüzünden kesildi; bir kaçış; ev de düştü |

- Sıklık: rampa geçişlerinde yaklaşık 50'de 1; kısa turda 25'te 1 (r5).
- Boş haritayla aynı noktadan başlayan 8 sonda denemesinde hiç görülmedi (`~/ika_r18_runs/stuck_probe`). Durum, yaklaşırken biriken haritaya bağlı.
- Üç durumda da hedefe giden bir yol vardı (GridBased plan üretiyordu). Rover onu yürütemiyordu: araç kapısı dönüşü sıfırlıyor, RPP "collision ahead" diyordu.

## Neden tekrar yok

- `repeat_without_progress` (DECISIONS 2026-12-20 "İleri Kaçış", ek 2026-12-21): 120 s içinde araç 0,10 m / 15°'den az kıpırdadıysa kaçış tekrarlanmaz.
- Gerekçe EXP_NAV_077 hendek 2 ve 3: hedefin ötesine yol yoktu, her kurtarma turu aracı 0,3 m daha geri çekti (7,95 → 7,37 m) ve hendek zarfı düştü.
- Kaçış adımı yalnız 0,30 m (`navigate_to_pose.xml`). Bir adım, çukur dudağını ya da yanlış hücreyi dönüş süpürmesinin dışına çıkarmaya yetmeyebiliyor.

## Ayırt edici işaret

- "Kapı engelledi" tek başına ayırmaz: EXP_NAV_077 hendek koşularında da "forward zeroed (mapped hazard ahead)" 2–15 kez, bir koşuda "turn zeroed" 1 kez var.
- **Anlamlı fark planlayıcıda:**
  - sıkışmada `GridBased` hedefe tam yol buluyor, rover yürütemiyor;
  - hendekte yol yok, `GridBasedApproach` en yakın noktaya plan yapıyor ve rover oraya varıyor.

## Seçenekler

1. **Yalnız tam yol varken ilerlemesiz tekrar (önerilen ilk aday).**
   - Kaçış, son kaçıştan beri ilerleme yoksa yalnız şu durumda tekrarlanır: son plan `GridBased`'den gelmiş (hedefe tam yol var).
   - Üst sınır: art arda en çok 3 ilerlemesiz kaçış (toplam 0,9 m). Her kaçışta "yalnız yeni kaplanan hücreler" denetimi ve aracın geri kapısı aynen geçerli.
   - Uygulama: BT'de hangi planlayıcının başardığı bilinmiyor (Humble `ComputePathToPose` çıktısında yok). Küçük bir BT düğümü ya da `Fallback` içinde blackboard bayrağı gerekir. Kaçış eklentisi bayrağı okur.
   - Hendek davranışı değişmez: orada son plan yaklaşma planıdır.
2. **Dönüş açılana kadar geri kaçış.**
   - Geri kaçış 0,3 m yerine "dönüş süpürmesi haritada boşalana kadar, en çok 0,9 m" gider.
   - Kapının süpürme denetimi `rover_vehicle`'de; aynı geometrinin kaçış eklentisinde de hesaplanması gerekir (iki yerde aynı kural → tek kaynak gerekir).
3. **Hiçbir şey yapmamak, işletmeyle karşılamak** (bugünkü sunum yolu): 120 s bekleyip yeniden göndermek. Kodsuz, ama operatöre yük; ölçülmedi.

## Sınama planı (ön kayıt taslağı)

- Kanıt: EXP_RELEASE_013'teki iki düşüş türü (`slopes` ×10 ve R ×12), kısa tur ×25.
- Gerilememesi gerekenler: hendek zarfı 3/3 (7,2 ≤ x−137 ≤ 8,1, |y−44| ≤ 0,45), `hazard_approach` ≥ 4/5, `ramp_over` 2/2, batarya G1 ≥ 17/18, G2 9/9.
- Tam sürüm listesi (EXP_RELEASE_013 ile aynı) geçmeden `main`'e girmez.
- Güvenlik zinciri değişikliği olduğu için DECISIONS ek kaydı gerekir.

## Aday kod ve ilk keşif (2026-12-23 15:01)

- Seçenek 1 dalda: `feature/escape-repeat-fullpath-081` `02ef4b5` (`develop`'ta değil). İlk kaçıştan sonra ilerlemesiz en çok 2 tekrar (`repeat_without_progress_max: 2`, toplam 3 kaçış, 0,9 m); varsayılan 0 = EXP_NAV_078 davranışı. Birim test 20/20.
- Duman (keşif, kanıt değil): `behavior_server` `escape_backup_fullpath`/`escape_forward_fullpath` eklentilerini yükledi, `bt_navigator` ağacı yükleyip etkinleşti, hata yok.
- Sıkışma sondası başlangıcı (dünya (−26.72, −0.11), yön 1.70, B7'ye) **başlangıç kapanı** içeriyor: araç z=1,8'den düşüp boş haritayla başlıyor; "turn zeroed" + geri kaçış "unobserved ground behind" + ileri kaçış "mapped hazard ahead"; iki kaçış da süre aşımıyla hareketsiz biter, hiçbiri kaydedilmez (`remember` yalnız ≥ hareket), Nav2 78,7 s'de vazgeçer.
  - Eski ağaç (`sim-v0.6`, `IKA-wt-lock`): 14 denemede 1 (alo2). Aday: 12 denemede 2 (fp2, fq1). Üçünde de imza aynı (78,7–79,2 s, bitiş (−26.86, −0.04)) ve adayın tekrar kuralı tetiklenmedi ("full path" satırı 0). **Gerileme kanıtı yok; kapan `sim-v0.6`'da da var.**
- Sonuç: seçenek 1, **iki yönün de kapı tarafından kapalı olduğu** durumu çözmez (tekrar hakkı hareketsiz kaçışa bir şey katmaz). Bu tür, haritanın dolmasını beklemek (Wait) ya da seçenek 2 benzeri bir "görülmemiş arka zemin" ele alışı ister. EXP_NAV_081 ön kaydında bu başlangıç ayrı bir keşif satırı olarak raporlanmalı, kanıt kümesine karıştırılmamalı.


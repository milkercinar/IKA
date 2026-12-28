# Decisions - Architecture Decision Log

## 2026-12-28 — Paletli Araç Ürün Adı: TURAN BARS (marka/ürün adı)

Status: Accepted (Oğuzhan Elmas, 2026-12-28; kaydeden ekip).

- **Karar:** paletli aracın ürün adı **TURAN BARS**. "TURAN İKA" adı bırakıldı.
- **Neden:** TURAN Robotics altında birden fazla ürün olacak; "İKA" (insansız kara aracı) bir ürün adı olarak fazla genel ve hamdı.
- **Değişmeyen:** TURAN Robotics marka, TURAN Ground yer istasyonu. Repo adı `IKA`; paket, topic, frame, `ROVER_ID` ve MQTT adları (`ika_*`, `/ika/...` vb.) kod ve sözleşme kimliğidir, bu kararla değişmez. Bunların değişmesi ADR ister.
- **Uygulama:** güncel tanıtım ve yön belgeleri (README, AI_INSTRUCTIONS.md, AGENTS.md, AI_CONTEXT.md, TURAN_PRODUCT_ARCHITECTURE.md, SYSTEM_ARCHITECTURE.md, modül ve araştırma belgeleri) "TURAN BARS" olarak güncellendi. Eski tarihli kayıtlardaki (DECISIONS, WORKLOG, AI_WORKLOG, eski görev kayıtları) "TURAN İKA" geçmiş kayıt olarak kalır.

## 2026-12-20 — İleri Kaçış: Geri Kaçış Reddedilince `EscapeDriveOnHeading` (simülasyon, kurtarma davranışı)

Status: Accepted (ekip, 2026-12-20; dayanak: sahibin 2026-12-17 06:46 onayı ("bir ölçüt bile düşerse, düzelene kadar devam et, düzelince de alabilirsin ben onay verdim sana") ve 2026-12-20 "tamam yarın sabah 11e kadar durmadan çalış, benden onay ve haber bekleme" sözü). Kod `develop`'a yalnız EXP_NAV_077 ön kayıtlı ölçütlerinin hepsi geçerse girer. Sahibe ilk dönüşünde bildirilecek. Geri almak için operatör ağaçlarındaki `Fallback`'ten `DriveOnHeading` satırını silmek yeter; o zaman eski tek geri kaçışa dönülür.

**Sade özet (Oğuzhan için):**
- **Sorun:** EXP_NAV_076 eğim koşusu 9'da araç iki platform arasındaki 3 m'lik koridorda koridora dik kaldı, kuyruğu bir duvarın dibindeydi.
  - Dönüşü kapı kesti. Geri kaçış (EscapeBackUp) arkada duvarı gördü.
  - Önde ~0.9 m boşluk olduğu halde araç hiç ileri denemedi. Altı deneme 29 s'de bitti, hedef düştü.
- **Çözüm:** kaçış sırası geldiğinde araç önce yine geri dener. Geri reddedilirse aynı denetimle 0.3 m, 0.05 m/s ileri gider.
  - Denetim: hareketin yeni kapladığı hücrelerde ölümcül ya da bilinmeyen hücre varsa reddedilir.
- **Ne değişmez:**
  - `rover_vehicle` ileri harita kapısı, ön durma bölgesi ve Collision Monitor;
  - tarama ağacı (yalnız `navigate_to_pose` ve `navigate_through_poses`);
  - eşikler, contract.
- **Risk:** çukur ya da hendek kenarında burnu kenara dönük bir araç ileri kaçışı deneyebilir. Oradaki hücreler ölümcül ya da bilinmeyen olduğu için kaçışın kendi denetimi reddeder. `rover_vehicle` kapısı da ileriyi keser. B aşaması (`negative`, `ditch`, `hazard_approach`) bunu ölçer.

Context: EXP_NAV_076 (düşüş, koşu 9), EXP_NAV_077 (aday ve ön kayıt), 2026-12-10 Sıkışmadan Kaçış.

**Ek (2026-12-21, ekip, aynı yetkiyle; EXP_NAV_078'e bağlı):** kaçış, araç son kaçıştan beri ilerlemediyse tekrarlanmaz.
- Kural: 120 s içinde, 0.10 m'den az yer değiştirme ve 15°'den az dönüş. Kural geri ve ileri kaçış için ortak.
- Neden: EXP_NAV_077 hendek 2 ve 3. Hedefin ötesine hiç yol yoktu; her kurtarma turu aracı 0.3 m daha geri çekti (7.95 → 7.37 m). Hendek zarfı düştü.
- Kapı: EXP_NAV_078 bütün ölçütleri geçmeli. Geri alma: `escape_back_up.cpp`'deki `repeat_without_progress` denetimini kaldırmak.

**İkinci ek (2026-12-21, ekip, aynı yetkiyle; EXP_NAV_079'a bağlı):** EXP_NAV_078 M'de düştü (`slopes` 8/10). Bunun üzerine iki değişiklik:
- **Tekrarsız kaçış görevi düşürmez:** ilerlemesiz tekrar reddi artık hareketsiz `SUCCEEDED` döner, `FAILED` değil. `FAILED` kurtarma dalı bütün RecoveryNode'u bitiriyordu (koşu 2, 2026-12-03 "asla pes etme" kararıyla çelişir). Kalan turlar koşar, yalnız tekrar hareket yapılmaz.
- **Sıyrılan yan hücre kaçışı kesmez:** yeni kaplanan ölümcül ya da bilinmeyen hücre yalnız merkezi o pozdaki ayak izi çokgeninin içindeyse engeldir.
  - Neden: eğik yan kenarın pikselleri milimetrelik harekette kayıyor. Gövdenin 2–3 cm yanındaki tek hücre geri ve ileri kaçışı birlikte kesiyordu (koşu 3).
  - Etkisi: gövde engelleyici bir hücreye en çok yarım hücre (2.5 cm) daha yaklaşır; 0.10 m'lik güvenlik payının içinde kalır.
  - `rover_vehicle` harita kapıları ve Collision Monitor değişmez.
- Kapı: EXP_NAV_079 bütün ölçütleri geçmeli. Geri alma: `escape_check.hpp`'deki `inside_convex` denetimini ve `skip_` dalını kaldırmak.

**Üçüncü ek (2026-12-22, ekip; dayanak: sahibin 2026-12-22 "durmadan devam et. bir daha da benden haber bekleme" sözü ve 2026-12-17 onayı; EXP_NAV_080'e bağlı):** kaçış, yer açan yöne yapılır.
- **Kural:** geri kaçış başlarken araç ileri 0.3 m'nin boş olup olmadığına bakar (aynı yeni-kaplama denetimi).
  - İleri boşsa ve ileri gitmek ayak izini en yakın ölümcül hücreden (1.5 m içinde), geri gitmekten en az 0.05 m daha uzak bırakıyorsa, geri kaçış reddedilir.
  - O zaman ağaçtaki Fallback ileri kaçışı koşturur.
  - Bilinmeyen hücreler bu karşılaştırmada engel sayılmaz, ama ileri yolun içinde bilinmeyen hücre varsa ileri seçilmez.
- **Neden:** EXP_RELEASE_012 `slopes` koşu 1. Koridorda 30° platformunun kenarı aracın arka yanındaydı. Her geri kaçış kuyruğu kenara yaklaştırdı (dünya (23.12, 15.73) → (23.85, 14.84)), dönüş kapısı açılmadı, ayak hedefi düştü.
- **Ne değişmez:** çukur ya da hendek kenarına bakan araç yine geri gider (ileri yol kenarı kapsar ya da açıklığı azaltır). `rover_vehicle` kapıları, Collision Monitor, ağaçlar, parametreler ve contract da değişmez.
- **Risk:** `rover_vehicle`'ın ileri kapısı haritadaki bilinmeyen zemini engel sayar. Yerel haritada boş görünen ileri yol orada kesilirse ileri kaçış 10 s'de `FAILED` döner, eskiden geri kaçış koşardı. B aşaması (`negative`, `ditch`, `hazard_approach`) ve batarya bunu ölçer.
- **Kapı:** EXP_NAV_080 bütün ölçütleri geçmeli.
- **Geri alma:** `escape_back_up.cpp`'deki `forwardOpensSpace` dalını kaldırmak.

## 2026-12-18 — Rampa Kenarı Bandı Zemindir (simülasyon, `/mapping/traversability` engel sınıflaması)

Status: Accepted (ekip, 2026-12-18, sahibin "bir ölçüt bile düşerse, düzelene kadar devam et, düzelince de alabilirsin ben onay verdim sana" (2026-12-17 06:46) ve 2026-12-13 harita kararları yetkisiyle). Kod `develop`'a yalnız EXP_NAV_073 ön kayıtlı ölçütleri geçerse girer. **Kapı geçildi:** EXP_NAV_073/074 düştü; aynı kural EXP_NAV_075 adayında bütün ölçütleri geçti ve 2026-12-20 13:57'de `develop`'a girdi (`a41d161`). Sahibe ilk dönüşünde bildirilecek; geri alınmasını isterse `edge_band_clear: false` ile eski davranışa döner.

**Sade özet (Oğuzhan için):**
- **Sorun:**
  - Plato erişim rampası 3 m genişliğinde. Ama haritada iki kenarından ~0.6–1.0 m içeriye kadar "engel" görünüyor, çünkü rampanın yanındaki alçak zemin yerel zemin tahminini aşağı çekiyor.
  - Rampanın ortasında ~1.2 m kalıyor. Aracın güvenlik paylı genişliği 0.97 m; biraz yana kayınca denetleyici "çarpışma" diyor, araç kapısı dönüşü kesiyor ve araç rampada kalıyor.
  - EXP_RELEASE_010 batarya c1 ve rampa sondası bu yüzden düştü. EXP_NAV_071 kapanmayı çözmüştü, bu türü çözmüyordu.
- **Çözüm:** rampa yüzeyinin devamı olan bu sahte bant hücreleri geçilebilirlik haritasında zemin sayılır. Bir hücre şu dört koşulun hepsi tutarsa zemin olur:
  1. içinde ayakta duran bir şey yok;
  2. 0.8 m içinde dikey bir kenar (komşusundan 0.5 m'den fazla yüksek hücre) var, ama kendisi o kenar değil;
  3. yanındaki eğimli (≥ 5°) serbest zeminin 5 cm + eğim payı içinde devamı;
  4. bu kontrol serbest taraftan kenara doğru 4 adımda ilerler.
- **Ne değişmez:**
  - kenarın kendisi (jant hücresi), basamaklar, gölgeler, çukur payları ve ayakta duran her engel ölümcül kalır;
  - `/mapping/map` (R6) değişmez;
  - contract, eşikler, `rover_vehicle` kapıları, Collision Monitor.
- **Kanıt (çevrimdışı, `diagbat` dökümleri):**
  - rampa en dar serbest genişlik 1.2–1.4 → 2.0 m;
  - nat021 taş yakalama aynı (0.15–0.20 m: 88/236 → 88/236; 0.20–0.25 m: 61/88 → 60/88).
  - Asıl ölçüt EXP_NAV_073.
- **Risk:** doğal arazide vadi ağzı ve kaya dibi kenarlarında da bant hücresi temizlenir (döküm başına 30–80). Taş yakalama ölçülüp aynı bulundu. Araç kenara 0.2 m'lik jant şeridi kadar yaklaşabilir; çukur payı (`negative_hazard_margin_m` 0.2) ve basamak kuralı yerinde.

Context: EXP_RELEASE_010 (düşüş), `diagbat` (tanı), EXP_NAV_071/072 (dar geçit kenar bandı), EXP_NAV_073 (aday ve ön kayıt), 2026-12-10 Dar Geçit Kapatma.

Karar:
1. `terrain_hazards.edge_band_cells`; `map_projection` eğim hesabından sonra, geçilebilirlik atanmadan önce uygular. Temizlenen hücreler `ground_seen` olur, `obstacle` ve `obstacle_map & ~climbable` kapsamından çıkar.
2. `map_projection.yaml`: `edge_band_clear: true`, `edge_band_drop_m: 0.5`, `edge_band_radius_m: 0.8`, `edge_band_min_slope_deg: 5.0`, `edge_band_level_m: 0.05`, `edge_band_passes: 4`. Kod varsayılanı kapalı.

Sonuçlar:
- Gerçek araçta ölçülmedi. Gerçek LiDAR'ın kenar dönüşleri farklıysa eşikler yeniden ayarlanmalı.

**Ek (2026-12-20, ekip, aynı yetkiyle; EXP_NAV_076'ya bağlı):**
- **Sorun:** EXP_RELEASE_011'de `test_sim_mapping` 0/10 düştü. Temizlik, bir kenarın yakınındaki kaya ve kutu yüzlerini de açtı (bir hücrede 0.3–0.5 m düşüş). `/mapping/map`'te dolu görünen 9–26 hücre ölümcül olmaktan çıktı.
- **Değişiklik:**
  1. Bant hücresi yalnız her gözlenen komşusuyla en çok 0.2 m (`max_step_m`) farklıysa temizlenir (`edge_band_max_step_m: 0.2`).
  2. Temizlenen bant `/mapping/map`'te de zemin sayılır, tırmanılabilir eğimler gibi (R16'dan beri `occupancy[climbable] = 0`). Bu, yukarıdaki "`/mapping/map` değişmez" maddesini değiştirir. Amaç her dolu hücrenin ölümcül kalması; contract ve şema değişmez.
- Geri alma: `edge_band_clear: false` (ikisini birden kapatır).

## 2026-12-17 — Tarama Geri Çıkışı Eki: İzden Geri Çıkış ve Durunca Biten Sondaj (simülasyon, tarama ağacı davranışı)

Status: Accepted (ekip, 2026-12-17 00:04, sahibin "benden haber de bekleme, onayımı da bekleme" talimatıyla; EXP_SURVEY_014 ön kaydındaki karar kuralına göre). Sahibe ilk dönüşünde bildirilecek; geri alınmasını isterse `develop`'tan çıkarılır. `develop` `9039646`.

**Sade özet (Oğuzhan için):**
- **Sorun:** tarama düşüşlerinin yarıdan fazlası (12'de 7) `reverse_refused` idi. Araç bir sondajın ortasında engele dayanınca araç kapısı ileri hareketi kesiyor, ama denetleyici gövdeyi döndürmeye devam ediyordu. Yerinde dönüş Nav2'ye "ilerleme" sayıldığı için bu 15 s sürebiliyordu. Gövde burnu etrafında dönüp kendi taranmış şeridinin yanına çıkınca güvenli geri çıkış kalmıyordu.
- **Çözüm (iki parça):**
  1. **İzden geri çıkış:** düz geri çıkış yetmezse araç, sondajda kendi geçtiği izi tersine izler (`RetreatPath`, geri giden RPP). Ön denetim, izleyicinin gerçekten nereden geçeceğini modelleyip yalnız taranmış ya da kendi izi olan hücrelere izin verir.
  2. **Durunca biten sondaj:** sondaj 1.5 s içinde çizgisi boyunca 5 cm'den az ilerlerse biter. Gövde dönmeye fırsat bulmadan geri çıkış başlar. Değerler yer tutucu.
- **Kanıt:**
  - SURV014: tarama 6/6, `reverse_refused` 0; lidar 3/3; altı tekil test geçti; çukur yaklaşımı 2/3; geri çıkışta taranmamış hücreye giriş 0.
  - "Dedektör menzili dışı" alanlar SURV012 ile aynı aralıkta.
  - Önceki denemeler: SURV012 (yalnız iz) 5/6; SURV013 (yön sınırı) 2/4.
- **Bununla birlikte `develop`'a giren:** 2026-12-15 ekindeki tarama ağacı `EscapeBackUp`'ı (sahip onaylı). EXP_SURVEY_010'da 5/6 kalmıştı; SURV012–014 adaylarının içinde taşındı ve SURV014 ile girdi.
- **Ne değişmez:**
  - tarama kuralı 3 (geri hareket yalnız taranmış zemine ya da kendi izine);
  - `rover_vehicle` kapıları, Collision Monitor, eşikler;
  - ROS contract: yeni konu, çerçeve ya da şema yok. `RetreatPath`, Nav2 içi bir denetleyici adı.

Karar:
1. `rover_survey`: düz geri çıkış planı tam uzunluğu sağlamazsa sondajın kaydedilen izi `RetreatPath` ile tersine izlenir (`EvidenceGrid.retrace_allowed`, `coverage.reverse_pursuit`). İz yolu en az 0.2 m daha uzağa gitmiyorsa kullanılmaz.
2. `rover_survey`: düz sondaj `coverage.LineStall(1.5 s, 0.05 m)` ile durunca biter (`stalled`) ve geri çıkışa geçer. Yasak bölgeden kaçış sürüşleri bu kurala bağlı değildir.
3. `rover_navigation/config/nav2_simulation.yaml`: `RetreatPath` denetleyicisi (yalnız `rover_survey` kullanır).

Sonuçlar:
- Gerçek araçta ölçülmedi. Gerçek paletin dönme davranışı farklıysa 1.5 s / 0.05 m yeniden ayarlanmalı.
- Araç kapısı ileri hareketi kısa süre kesip bırakırsa sondaj erken biter; SURV014'te kapsama kaybı görülmedi.

## 2026-12-15 — Sıkışmadan Kaçış Eki: Tarama Ağacında da `EscapeBackUp` (simülasyon, kurtarma davranışı)

Status: Accepted (Oğuzhan Elmas, 2026-12-15 ~06:38: "hepsi tamam, bir de ilkerin bir sorusu var onu halledelim. ondan sonra işimize devam edelim." — bekleyen üç kararın yanıtı; bu ek 2. maddeydi). Taslak: ekip. Benimseme yine EXP_SURVEY_010 ölçütleriyle: geçerse `develop`'a girer.

**Sade özet (Oğuzhan için):**
- **Sorun:** tarama görevinde (`r13-box-small`) araç bir sondajın sonunda kutunun dibinde kalabiliyor. Tarama ağacı hâlâ Nav2'nin düz geri gitmesini kullanıyor. Bu hareket, gövde durduğu yerde "geçilmez" bir hücreye değiyorsa hiç başlamıyor ("Collision Ahead"). Araç kalıyor ve tarama `partial` bitiyor.
- **Kanıt:** bu kip üç düşüşte var: EXP_SURVEY_009 S koşu 2, `diag020` koşu 3 ve `v04c/s2`. Bu koşularda düz geri gitme 2, 16 ve 57 kez hemen düştü. Geçen 28 koşuda toplam 3 kez görüldü.
- **Çözüm:** operatör ağaçlarında 12-10'dan beri kullanılan `EscapeBackUp` tarama ağacında da kullanılır, önünde yerel harita temizliği olur (operatör ağacıyla aynı sıra). Mesafe 0,30 m ve hız 0,05 m/s değişmez.
- **Ne değişmez:**
  - `rover_vehicle`'ın geri harita kapısı;
  - Collision Monitor;
  - tarama kuralı 3 (planlı geri çıkışlar yalnız taranmış zemine ya da kendi izine; `rover_survey` denetimi);
  - `Spin` yok (tarama ağacında yine yok).
- **Onaylarsan:** EXP_SURVEY_010 geçerse aday `develop`'a girer. Geçmezse ya da onaylamazsan tarama ağacı bugünkü gibi kalır.

Context:
- ADR 2026-12-10 "Sıkışmadan Kaçış" Karar 2: "tarama ağacı (`rover_survey`) değişmez." Bu ek yalnız o maddeyi değiştirir.
- Tarama ağacının kurtarma turundaki `BackUp` zaten tarama kuralı 3'ü denetlemiyor; o hareketi bugün de yalnız araç kapısı ve Collision Monitor sınırlıyor. `EscapeBackUp` bu sınırları değiştirmez. Tek fark, durduğu yerdeki ölümcül hücreleri engel saymamasıdır.

Karar (önerilen):
1. `rover_survey/behavior_trees/survey_navigate_to_pose.xml`: kurtarma turundaki `BackUp`, `server_name="escape_backup"` ile ve önünde `ClearEntireCostmap` (`local_costmap/clear_entirely_local_costmap`) olarak çalışır.
2. Birim testi: tarama ağacındaki her `BackUp` kaçış eylemine gider; `escape_backup` eklentisi yüklüdür.
3. Benimseme ön kayıtlı deneyle (EXP_SURVEY_010) ve sahip onayıyla.

Sonuçlar:
- Gerçek araçta ölçülmedi. Kaçışın kapısı, gerçek LiDAR'ın kör bölgesinde de aynı kalır.

## 2026-12-10 — Dar Geçit Kapatma: Dolgulu Gövdenin Geçemeyeceği Açıklıklar Ölümcül (simülasyon, güvenlik zinciri sıkılaştırması)

Status: Accepted (Oğuzhan Elmas, 2026-12-10 ~17:09: "onaylıyorum dar geçit kuralını, devam et. benden onay bekleme"). Taslak ve uygulama: ekip. ROS 1.6.0 / MQTT 1.2.0 / payload 1.0.0 değişmez; `/mapping/traversability` anlamı aynı (0–100, 100 = geçilmez). Kod `develop`'a yalnız EXP_NAV_053 geçerse girer.

**Sade özet (Oğuzhan için):**
- **Sorun:**
  - Dağ yamacında bir ağaçla bir kaya arasında 1.30 m'lik bir aralık var. Haritada bu aralık 1.0–1.2 m görünüyor; aracın güvenlik paylı genişliği 0.97 m.
  - Planlayıcı aracı bir daire sayıp buradan yol çiziyor. Denetleyici ise aracın gerçek ayak izine bakıyor ve "çarpışma" diyerek duruyor. Görev iptal oluyor.
  - Bugünkü `develop` bu aralığa yalnız haritadaki bir yan etki (sahte engel hücreleri) yüzünden girmiyordu. Dağ takılmasını düzelten akış kuralı adayı bu yan etkiyi kaldırınca sorun açığa çıktı (EXP_NAV_051/052).
- **Çözüm:** iki dikili engel (ağaç, kaya, kutu, duvar) arasında, aracın zaten geçemeyeceği kadar dar (≤ 1.2 m) geçitler haritada geçilmez işaretlenir. Planlayıcı da araç kapısı da bu kapanışı görür, böylece rota baştan çevresinden dolanır.
- **Ne değişmez:**
  - Rampa kenarları, çukur payları ve gölgeler geçit sınırı sayılmaz.
  - Aracın daha önce üstünde durduğu zemin kapanmaz.
  - 1.8 m'lik güvenilir geçit zarfı aynı kalır.
- **Risk:** 1.5 m'lik bir geçit haritada 1.2 m görünürse kapanabilir. Bu geçitler zaten "en iyi çaba" sınıfındaydı (EXP_NAV_013, sahip kararı 2026-12-06).

Context: EXP_NAV_052 (tanı), EXP_NAV_053 (aday ve ön kayıt), EXP_NAV_013 (geçit zarfı).

Karar:
1. `map_projection.yaml` `narrow_passage_max_width_m: 1.2`, `narrow_passage_min_cluster_cells: 4`.
2. `terrain_hazards.narrow_passages`: satır, sütun ve çaprazlarda, iki ucu ≥ 4 hücrelik `obstacle` kümesi olan, ≤ 1.2 m'lik gözlenmiş serbest koşular 100 olur; `driven` hücreler hariç.
3. Kod varsayılanı 0 (kapalı).

Sonuçlar:
- Yalnız sıkılaştırma: hiçbir hücre açılmaz.
- Gerçek araçta ölçülmedi; değerler simülasyon yer tutucusu.
- Kanıt: `workspaces/rover_core/experiments/EXP_NAV_053.md`.

**Ek (2026-12-10, zaman bu ekin commit'inden; EXP_NAV_054 adayı):**
- Aynı kural kaydırılmış iki küme arasında da uygulanır. İki kümenin en yakın hücrelerini birleştiren 4-bağlı doğru parçası, serbest açıklık ≤ 1.3 m ise kapanır (`narrow_passage_pair_max_width_m`).
- Sınırlar ve istisnalar aynıdır: `obstacle` kümeleri ≥ 4 hücre; yalnız gözlenmiş ve `driven` olmayan hücreler.
- Yine yalnız sıkılaştırma.
- Gerekçe: EXP_NAV_053 dağ koşusu 10'daki takılma; satır, sütun ve çapraz taraması bu açıklığı görmüyor.
- Bu ek, sahibin 17:09 onayı ve "benden onay bekleme" talimatı kapsamında yazıldı. Sahip isterse geri alınır (parametre 0).
- `develop`'a yalnız EXP_NAV_054 geçerse girer.

## 2026-12-10 — Eğim Penceresi Basamağın Kendi Yanında (rampa seçeneği c; simülasyon, güvenlik zinciri)

Status: Accepted (Oğuzhan Elmas, 2026-12-10 ~06:25: "onay veriyorum hepsine, senin önerilerinle devam edelim"). Onaylanan seçenek: EXP_NAV_035 "Sahip seçenekleri" (c), "0.92 m çukur kuralına karşı ölçülmeli". Taslak ve uygulama: ekip. ROS 1.6.0 / MQTT 1.2.0 / payload 1.0.0 değişmez; `/mapping/traversability` anlamı aynı.

**Sade özet (Oğuzhan için):**
- **Sorun:** haritada eğim, 1 m'lik pencerede zeminin ortalamasından hesaplanıyor. Rampanın yanındaki 1 m aşağıdaki zemin de pencereye giriyor ve rampanın dış ~0.4 m'si "çok dik" görünüyor. Bu yüzden rampa dar kalıyor.
- **Çözüm:**
  - Pencere yalnız hücrenin kendi tarafındaki komşuları alır: yükseklik farkı en fazla 0.2 m basamak + 40° eğim kadar olanlar.
  - Eğim farkı da basamağın üstünden alınmaz; o yönde tek taraflı fark kullanılır.
- **Risk:** hücre başına ~61°'den dik düşüşler (dik kenar, çukur duvarı) artık eğimden "çok dik" olmaz. Bu kenarları yalnız basamak, gölge ve negatif pay kuralları işaretler. Bu yüzden benimseme, çukur 0.92 m ve hendek 0.81 m kurallarına ve uçurum testlerine bağlı.

Karar:
1. `config/map_projection.yaml` `slope_same_side: true`.
2. `terrain_hazards.same_side_mean` (pencere) ve `same_side_gradient` (eğim farkı). Kapalıyken eski hesap aynen kalır.
3. Benimseme ön kayıtlı deneyle (EXP_NAV_047), yay süpürmesi ve kaçış adaylarının üstünde.

Sonuçlar:
- Basamak, gölge, negatif pay, tırmanılabilirlik ve iniş kuralları değişmez.
- Gerçek araçta ölçülmedi.
- Kanıt ve sonuç: `workspaces/rover_core/experiments/EXP_NAV_047.md`.

## 2026-12-10 — Kapı Yay Süpürmesi: İleri Giderken Dönüş Yayı Boyunca Denetlenir (rampa seçeneği b; simülasyon, güvenlik zinciri)

Status: Accepted (Oğuzhan Elmas, 2026-12-10 ~06:25: "onay veriyorum hepsine, senin önerilerinle devam edelim"). Onaylanan seçenek: EXP_NAV_035 "Sahip seçenekleri" (b). Taslak ve uygulama: ekip. ROS 1.6.0 / MQTT 1.2.0 / payload 1.0.0 değişmez.

**Sade özet (Oğuzhan için):**
- **Sorun:** `rover_vehicle`'ın harita kapısı her dönüş komutunu yerinde dönüş gibi denetliyor. Rampanın kenarlarındaki geçilmez şerit ortada 1.6–2.4 m serbest bant bırakıyor; aracın dolgulu dönüş çemberi 1.95 m. Bu yüzden rampada araç ilerlerken verilen küçük direksiyon düzeltmeleri bile kesiliyor, araç rampa tepesinde kilitleniyor.
- **Çözüm:** araç ileri giderken gelen dönüş komutu, aracın gerçekten izleyeceği yay boyunca denetlenir. Yay temizse (dolgulu ayak izi geçilmez hücreye, çıplak ayak izi geçilmez ya da bilinmeyen hücreye yeni girmiyor) direksiyon serbest. Değilse bugünkü denetim aynen uygulanır.
- **Ne değişmez:**
  - yerinde dönüş denetimi;
  - geri gitme denetimi;
  - ön tarama kapısı;
  - eğim koruması;
  - Collision Monitor;
  - harita kuralları.

Context: EXP_NAV_035 (rampa kilidinin kaynağı: harita kuralları, konum kayması değil), EXP_NAV_038 (görev düzeyi ara hedefler yetmedi).

Karar:
1. `config/simulation/vehicle_model.yaml` `interlocks.map_gate.arc_turns: true`.
2. `rover_vehicle_node.py` `arc_points` ve `arc_clear`: denetim süresi max(`horizon_s`, `min_forward_check_m` / v). Yay boyunca dolgulu ayak izinin (`turn_check_padding_m`) yeni kapladığı noktalarda geçilmez (100) hücre olmamalı; çıplak ayak izinin yeni kapladığı noktalarda geçilmez ya da bilinmeyen (−1) hücre olmamalı.
3. Benimseme ön kayıtlı deneyle (EXP_NAV_046).

Sonuçlar:
- Yalnız ek bir izin: yay temiz değilse davranış bugünküyle aynı.
- Gerçek araçta ölçülmedi; palet kayması yayı bozabilir (fiziksel doğrulama ayrı).
- Kanıt ve sonuç: `workspaces/rover_core/experiments/EXP_NAV_046.md`.

## 2026-12-10 — Sıkışmadan Kaçış: `EscapeBackUp` (Nav2 geri gitmesi, yalnız yeni kaplanan hücreler; simülasyon, güvenlik zinciri)

Status: Accepted (Oğuzhan Elmas, 2026-12-10 ~06:25: "onay veriyorum hepsine, senin önerilerinle devam edelim. durmadan çalış ve testler yapark düzeltmeler yap"). Onaylanan öneri (aynı sabah, ~06:22): sıkışma için seçenek (a), "kendi kaçış hareketimizi yazmak (yeni arayüz, ADR gerekir)". Taslak ve uygulama: ekip. ROS 1.6.0 / MQTT 1.2.0 / payload 1.0.0 değişmez; yeni konu yok.

**Sade özet (Oğuzhan için):**
- **Sorun:** araç durunca haritada burnunun dibinde yeni "geçilmez" hücreler çıkabiliyor (çukur kenarı, 30° etek, platform kenarı). Nav2'nin geri gitme hareketi önce aracın durduğu yeri denetliyor. Burun zaten o hücrelere değdiği için geri gitme hiç başlamıyor; araç kalıyor.
- **Çözüm:** kendi "geri çık" davranışımız (`EscapeBackUp`). Aynı Nav2 eylem türü, aynı komut yolu (`/cmd_vel_nav` → mux → Collision Monitor → `/cmd_vel` → `rover_vehicle`). Tek fark: hareketi yalnız gövdenin **yeni** kaplayacağı alandaki geçilmez ya da bilinmeyen hücre durdurur. Aracın zaten üstünde durduğu hücreler, düz geriye çekilirken daha kötü olamaz.
- **Ne değişmez:**
  - `rover_vehicle`'ın geri harita kapısı (`/mapping/traversability`, bilinmeyen arka zemin geri gitmeyi keser);
  - Collision Monitor;
  - dönüş denetimi (`Spin` ve araç kapısının dönüş süpürmesi);
  - harita kuralları.

Context:
- EXP_NAV_040 / EXP_NAV_044 katman kayıtları, teşhis bataryası (`~/ika_r18_runs/diagwedge`):
  - çukur kenarı: `slope_limited_ground` kenar zeminini çukur duvarına çekiyor, kenar hücreleri araç durduktan sonra engel oluyor;
  - 30° etek: düz hücreler eğim yumuşatması ve gecikme payıyla "çok dik" kalıyor (EXP_NAV_044 eğim koşu 4);
  - 15° platform üstü: kenar hücreleri araç durduktan sonra engel (EXP_NAV_044 eğim koşu 1).
- Nav2 Humble 1.1.20 `DriveOnHeading::isCollisionFree` ilk döngüde mevcut pozu denetliyor; dolgulu ayak izi ölümcül hücreye değince "Collision Ahead" ile hemen düşüyor. `map_projection`'ın `release_own_footprint`'i gövde + 0.1 m'yi 99'a çekiyor ama 0.2 m harita hücreleri ile 0.05 m yerel harita arasında dolgulu kenar ölümcülde kalıyor.
- `rover_vehicle` harita kapısı zaten "ayak izinin yeni kaplayacağı alan" kuralıyla çalışıyor (ADR 2026-11-11 R8 harita kapısı); geri gitmeyi o durdurmuyordu.

Karar:
1. `rover_navigation` içinde `behavior_server` eklentisi `rover_navigation/EscapeBackUp` (`nav2_msgs/action/BackUp`, eylem adı `escape_backup`, Nav2 iç adı; kontrat konu listesinde değil). Nav2 `BackUp` gibi sürer (hız, ivme, süre sınırı); denetim `rover_navigation/escape_check.hpp`:
   - kaçışın başladığı pozdaki ayak izinin kapladığı yerel harita hücreleri serbest sayılır (geometri; o an ölümcül olan hücrelerin listesi değil);
   - ileriye benzetilen her pozda (ilk adımdan başlayarak, `simulate_ahead_time` boyunca) ayak izinin yeni kapladığı hücrelerden biri ölümcül (254) ya da bilinmeyen (255) ise hareket durur ve davranış düşer;
   - ayak izi yerel haritanın dışına taşarsa düşer.
2. Operatör ağaçlarında (`navigate_to_pose.xml`, `navigate_through_poses.xml`) kurtarma turundaki `BackUp` bu eyleme gider (`server_name="escape_backup"`). Mesafe 0.30 m, hız 0.05 m/s değişmez. Nav2 `backup` eklentisi yüklü kalır; tarama ağacı (`rover_survey`) değişmez.
3. Benimseme ön kayıtlı deneyle (EXP_NAV_045): standart regresyon, çukur/hendek eşikleri (0.92 / 0.81 m), düşme 0.

Sonuçlar:
- Dönüş (`Spin`) bu ADR'de değişmez; araç geri çıktıktan sonra dönüş süpürmesi yine kapıdan geçmek zorunda.
- Gerçek araçta ölçülmedi; yerel harita, ayak izi ve hızlar simülasyon değerleridir.
- Kanıt ve sonuç: `workspaces/rover_core/experiments/EXP_NAV_045.md`.

## 2026-12-06 — ROS 1.6.0: İki Yarım Küre Kamerası (`left`, `right`) Konuları ve Çerçeveleri

Status: Accepted (Oğuzhan Elmas, 2026-12-06 12:30: "tamam beni bekleme ve devam et. onay veriyorum sana"). Taslak: ekip, aynı sabah (karar listesi madde 6). ROS 1.5.0 → **1.6.0**; MQTT 1.2.0 / payload 1.0.0 değişmez.

Uygulama (aynı gün): `topic_contract.yaml`, `frames.yaml`, `versions.yaml`, `ROS2_INTERFACE_CONTRACT.md`, `ROVER_COMMUNICATION_INTERFACE_V1.md`, `TF_FRAME_CONVENTION.md`, `validate_ros_contract.py`. Kalibrasyon statik TF yayıncısı `rover_colorization/scripts/hemisphere_tf.py` (aynı gün); gerçek kamera sürücüsü henüz yok (R17 donanım adımı).

**Sade özet (Oğuzhan için):**

- **Ne:** gerçek tanktaki iki balıkgözü kameranın ROS'taki adlarını sabitlemek.
  - Sol kameranın görüntüsü `/sensors/camera/left/image_raw`, mercek bilgisi `/sensors/camera/left/camera_info`. Sağ kamera aynı biçimde.
  - Mevcut ön kamera adlarıyla aynı kalıp.
- **Neden:** yazılım (renklendirme, yer istasyonu görünümü) bu adları bekleyecek. Kameralar gelince herkes aynı adı kullanmalı.
- **Ne değişmez:**
  - mevcut ön kamera konuları;
  - renkli çıktı `/perception/lidar/colorized_points`;
  - MQTT;
  - güvenlik zinciri.
- **Onaylarsan:** sözleşme dosyaları 1.6.0'a geçer, simdeki `/sim/r17/cam/*` bu adlara köprülenir. Yer istasyonu tarafı (Zeynep) ayrı bir MQTT kararı ister; bu ADR onu kapsamaz.

Context:

- ADR 2026-12-04 "R17 Çoklu Kamera" (Accepted) kalıbı kabul etti:
  - `/sensors/camera/<kamera_id>/{image_raw,camera_info}`;
  - `<kamera_id>_optical_frame`;
  - dönüşüm kalibrasyon dosyasından;
  - `ika_hemisphere_calibration_v0`.
- `<kamera_id>` adları düzen ve ürün seçimine bırakılmıştı. Şimdi seçildi (2026-12-06):
  - 2 × Waveshare IMX219-200;
  - düzen C2q: LiDAR plakasında sol ve sağ, ±45° yaw, soket LiDAR'a doğru (`R17_CAMERA_BRINGUP.md` §0.1).
- `compatibility/frames.yaml` bugün `camera_left_link` ve `camera_right_link`'i "yasak (henüz yok)" listesinde tutuyor.

Önerilen:

1. **`<kamera_id>`:** `left`, `right`. Konular (`sensor_msgs/msg/Image`, `sensor_msgs/msg/CameraInfo`, QoS `sensor_stream`):
   - `/sensors/camera/left/image_raw`, `/sensors/camera/left/camera_info`;
   - `/sensors/camera/right/image_raw`, `/sensors/camera/right/camera_info`.
2. **Çerçeveler:**
   - `camera_left_link` → `camera_left_optical_frame`, `camera_right_link` → `camera_right_optical_frame` (optik: z ileri, x sağ, y aşağı).
   - İkisi `frames.yaml` yasak listesinden çıkar.
   - Yerleri URDF'ten değil kalibrasyon dosyasından (`T_lidar_cam`) gelir. Statik TF'yi `rover_colorization`'daki kalibrasyon yayıncısı verir. Sahip Rover Core.
3. **Mercek modeli:**
   - `CameraInfo.distortion_model = "equidistant"` (Kannala-Brandt, 4 katsayı; ROS `image_pipeline` adı);
   - katsayılar platform kalibrasyon dosyasından.
   - Mercek eşit katı açı çıksa da aynı model katsayılarla karşılanır (EXP_COLOR_012 C).
4. **Zaman damgası:** görüntü damgası sensör pozlama zamanı. Sürücü bunu vermiyorsa alım zamanı kullanılır ve bu kalibrasyon dosyasına yazılır.
5. **Açık kalanlar (uydurulmaz, donanımla ölçülür):** çözünürlük ve kare hızı (sim 3264 × 2464, ~21 fps varsayımı), gerçek montaj ölçüleri, Jetson sürücüsü (Argus ya da GStreamer).
6. **Simülasyon:** `/sim/r17/cam/<ad>/image` simde kalır (küp yüz görüntüleri, ADR 2026-10-28 `/sim/*` kuralı). Sim ile gerçek eşitliği, renklendiricinin iki girişi okumasıyla sağlanır.

Consequences (kabul edilirse):

- `compatibility/topic_contract.yaml` ve `frames.yaml` 1.6.0; `versions.yaml` notu; `ROS2_INTERFACE_CONTRACT.md`; `validate_ros_contract` güncellemesi.
- Gerçek kamera düğümü (R17 donanım adımı) bu adlarla yayınlar.
- Yer istasyonu görünümü için MQTT konusu ayrı ADR (Zeynep ile).

## 2026-12-04 — R17 Çoklu Kamera: Konu, Çerçeve ve Kalibrasyon Dosyası

Status: Accepted (Oğuzhan Elmas, 2026-12-05 sabah: "4-tamam"; önerilen seçenekler 1A, 2, 3, 4).

Uygulama iki adımda:
- **Şimdi:** R17 simülasyonu, kalibrasyon aracı ve renklendirici `develop`'a girer. Yalnız `/sim/r17/cam/*` kullanılır, `camera_rig` verilmezse kapalıdır. Sözleşme değişmez.
- **Sonra:** ROS sözleşmesi 1.6.0 (gerçek kamera konuları ve kalibrasyon şeması), kamera düzeni (A/C) ve ürün seçilince. `<kamera_id>` adları düzene bağlı olduğundan önceden uydurulmaz.

Önceki not: Bu öneri **sözleşmeyi değiştirmez**: ROS 1.5.0 / MQTT 1.2.0 / payload 1.0.0 aynı kalır. Simülasyon şimdilik yalnız simülasyona özel `/sim/r17/cam/<ad>/image` konularını kullanır (ADR 2026-10-28 `/sim/*` kuralı). Yalnız `camera_rig` verilirse açılır; varsayılan URDF bire bir aynı kalır.

Context:
- ADR 2026-11-28 çoklu kamera konularını ve kalibrasyon dosyası biçimini uygulama sırasında ayrı bir ADR'ye bıraktı.
- R17 simülasyonu, kalibrasyon aracı ve renklendirici artık çalışıyor (`rover_colorization`). Gerçek tank için kalıcı adlar gerekecek.

Önerilen (seçenekler):
1. Konular (A, önerilen): mevcut ön kamerayla aynı kalıp. `/sensors/camera/<kamera_id>/image_raw` ve `/sensors/camera/<kamera_id>/camera_info`; `<kamera_id>` kalibrasyon dosyasındaki adlarla aynı.
   B: tek bir birleşik konu. Önerilmez: kameralar farklı çözünürlük ve zamanlamada olabilir.
2. Çerçeveler: `<kamera_id>_optical_frame` (z ileri, x sağ, y aşağı). LiDAR'a göre dönüşüm URDF'ten değil, **kalibrasyon dosyasından** gelir. Montaj değişince yeniden derleme gerekmez.
3. Kalibrasyon dosyası:
   - yol: `config/calibration/<platform>/hemisphere_cameras.yaml`;
   - şema: `ika_hemisphere_calibration_v0` (kamera başına mercek modeli `pinhole | equidistant`, fx fy cx cy, genişlik ve yükseklik, `T_lidar_cam`; `meta.T_base_lidar`);
   - sim ve gerçek platform ayrı dosyalarda tutulur; dosya sürümlüdür ve kim/ne zaman bilgisi taşır.
4. Renkli çıktı: mevcut `/perception/lidar/colorized_points` (R15) anlamı değişmez. Yarım küre renkli harita kayıt sonrası üretilir; aktarım T5/R17.5'te ayrı karar.

Consequences (kabul edilirse):
- ROS sözleşmesi 1.6.0: yeni kamera konuları ve şema dosyası, `validate_ros_contract` güncellemesi.
- Simülasyondaki `/sim/r17/cam/*` sözleşme adlarına taşınır; kod değişmez, yalnız köprü ve dosya değişir.

## 2026-12-04 — Gölge Hafızası: Rampa Tepesinde Gidip Gelme Biter (simülasyon, güvenlik zinciri)

Status: Accepted (Oğuzhan Elmas, 2026-12-04 öğleden sonra: "1- evet"). ROS 1.5.0 / MQTT 1.2.0 / payload 1.0.0 değişmez; `/mapping/traversability` anlamı aynı.

Kanıt: EXP_NAV_004 (yeniden üretim), EXP_NAV_005 (aday, bütün ölçütler tuttu).

Context:
- Oğuzhan: "rampadan geçmesini istediğimde durdu arkasını döndü ve işlemi iptal etti."
- 25° rampanın karşısındaki hedefte araç 5–6 kez tepeye çıkıp geri döndü, 905 s'de hedefe varamadı.
- Gölge (görülmemiş olası düşüş) kuralı aracın seviyesine bağlıydı: tepede iniş tarafı geçilmez, etekte "örtülü/bilinmiyor". Planlayıcı iki yol arasında gidip geliyordu.

Decision:
- `map_projection.yaml` `shadow_memory: true`. Gölge, hücre dönüş verene ya da üstünden sürülene kadar gölge kalır (`terrain_hazards.keep_shadows`).
- Sonuç (EXP_NAV_005): 25° 3/3, her koşuda tek geri dönüş, 141–156 s. 15°, eğim, dağ ×2, negatif geçti. Uçurum altı görevi ilk kez başarılı.
- `test_sim_ramp_over` (keşif testi) depoda; `colcon test`'e kayıtlı değil, adıyla koşulur.

Consequences:
- Araç 25° rampanın üstünden değil yanından dolaşıyor; yol yoksa gerekçe koduyla biter. Rampanın üstünden geçiş (kenara yaklaşıp bakma) sonraki deney.
- Risk: bir kez yanlış görülen gölge de görülene kadar tutulur; dar geçitlerde yol kapatabilir (dağ ve eğimde görülmedi).
- Mayın kuralı değişmez: gölge yalnız "görülmedi, düşüş olabilir" demektir.

## 2026-12-04 — Algı Yönü, RTK Baz İstasyonu ve Renklendirme Arayüzü

Status: Accepted (Oğuzhan Elmas, 2026-12-04 öğle). Uygulanmadı. ROS 1.5.0 / MQTT 1.2.0 / payload 1.0.0 değişmez; yeni konular ve kalibrasyon dosyası biçimi uygulama sırasında ayrı ADR ile gelir.

Kanıt ve ayrıntı: [PERCEPTION_DIRECTION_2026-12.md](docs/13_roadmap/PERCEPTION_DIRECTION_2026-12.md).

Context:
- Simde yalnız geometriyle (3B LiDAR + SLAM + Nav2) ot/taş ve zemin türü ayrılamıyor; ~11 cm çim engel sayılıyor.
- Afallama ve kilitlenme gibi sorunlar ise karar mantığında; kamera bunları çözmez.

Decision:
1. **Görüntü işleme yönü:** ot/zemin türü için kamera tabanlı algı İlker ve Baran'ın alanında geliştirilir. SAM ailesi (etiketleme ve/veya hafif sürüm), açık veri setleri, hafif YOLO/sınıflandırıcılar **seçenektir, kesin seçim değildir**. Oğuzhan LiDAR renklendirmesinden sonra bu işe yardım eder. AI motor komutu vermez, "güvenli" demez; çıktıyı haritaya Rover Core bağlar.
2. **RTK:** araçta UM982, kendi **UM982 baz istasyonumuz** düzeltme verir. R18 GNSS birleştirme ADR'si RTK'ya göre uyarlanır.
3. **Renklendirme (R17) şartları:** önce kamera sayısı ve yerleşimi konuşulur, ürünler birlikte seçilir, aynı yerleşim sim tankına konur. Kalibrasyon arayüzü hem LiDAR–kamera eşleştirmesini yapar hem de bütün kameraları tek bir 360° benzeri sanal kamera gibi gösterir; gerçek tankta da aynı arayüz kullanılır.
4. **Sıra:** Rover Core'un açık işleri → kamera yerleşimi/seçimi → sim kameraları → renklendirici + arayüz → RTK → görüntü işlemeye yardım.

Consequences:
- 2026-11-28 ADR'sindeki "renklendirme canlı değil" hükmü renkli harita için sürer. Seyir için canlı görüntü işleme gerekirse (en azından ön kamera) ayrı karar olur.
- Kamera ve baz istasyonu envanter değildir; seçim ve satın alma ayrı kayıt.
- Mayın kuralı değişmez: model "ot" ya da "toprak" dese de zemin güvenli/temiz/mayınsız sayılmaz.

## 2026-12-04 — Gece: Tek "Aşılabilir Yükseklik" Ayarı, Dik Alan Köşeleri; 30° ve Hendek Köprüsü Benimsenmedi; "Afallama" Bulgusu (simülasyon)

Status: Accepted (Oğuzhan Elmas, 2026-12-04 sabah: "1-tamam"). Kapsam: madde 1–2 `develop`'ta kalır; madde 3–5'in "benimsenmedi / aday" hükümleri de kabul edildi; hendek yığını (EXP_TERRAIN_013–019) yine aday dallarda, ayrı kararla. Gece: ekip uyguladı, Oğuzhan'ın 2026-12-03 akşamki onaysız çalışma talimatıyla: "Benden onay isteme ... tank hemen afallayıp hareket edemiyor. Rampaları çıkabildiği kadar çıkarmaya çalış, çukuru da aynı şekilde ... 10 cm falan üzerinden geçebilsin ya da bir ayarı olsun". Oğuzhan sabah kabul eder, değiştirir ya da geri alır. `sim-v0.4` ve `main` bu karara bağlı değil.

Kanıt (sonuçlar deney dosyalarında): EXP_VEG_002, EXP_TERRAIN_007, EXP_TERRAIN_010, EXP_TERRAIN_008, EXP_TERRAIN_009, EXP_TERRAIN_011, EXP_TERRAIN_012, EXP_TERRAIN_013–019, EXP_NAV_003, EXP_SHUTDOWN_001. ROS 1.5.0 / MQTT 1.2.0 / payload 1.0.0 değişmez. `/mapping/traversability` anlamı aynı (0–99 maliyet, 100 geçilmez, −1 bilinmiyor).

Context:
- Simdeki L1 paleti 30°'yi tırmanıyor, 35°'yi tırmanamıyor (EXP_TERRAIN_001). Harita (27°) ve devrilme bekçisi (28°) 30°'yi kapatıyor.
- Negatif engellerin hepsi kaçınılıyor; 1.3 m'lik paletin aştığı 0.3 m'lik hendek de.
- Otun aşılabilir yüksekliği iki ayrı dosyada iki ayrı sayıydı.
- "Afallama": aracın şişirilmiş izi bir geçilmez hücreye değince Nav2'nin bütün hareketleri bulunduğu yerde düşüyor.

Decision:
1. **Aşılabilir yükseklik tek ayar (benimsendi, `develop`'ta):** `map_projection.yaml` `obstacle_min_height_m` (bugün 0.15 m).
   - Harita engel bandı, Nav2 tarama katmanı ve ön durdurma bölgesi bundan türer.
   - ~10 cm sık ot geçiliyor (EXP_VEG_002 5/5).
   - Daha uzun ot için ayarı yükseltmek sert taşları da açar; o yol V1 + güvenlik zinciri kararı ya da R17. Karar Oğuzhan'da.
2. **Dik alan köşeleri (benimsendi, `develop`'ta, EXP_TERRAIN_010 10/10 + 5/5):** 3×3 çoğunluk süzgecinin sildiği gerçek dik alan köşe ve kenarları geri konur.
3. **Simde 30° tırmanış: benimsenmedi.** Sınır 27° ve tek 28° durdurmada kaldı (EXP_TERRAIN_008).
   - Tırmanış 5/5 çalıştı.
   - Ama araç 30° rampada dönerken 28° yalpa durdurmasında kilitlendi (2/5).
   - Ön kayıtlı negatif denetimden de temiz çıkmadı (çukura 0.97 m < 1.0 m).
   - Yeniden deneme yolu EXP_TERRAIN_008 sonucunda.
4. **Dar hendek köprüsü: kod var, varsayılan kapalı** (`bridge_max_gap_m: 0.0`).
   - EXP_TERRAIN_009'da gövde 2 m'lik çukurun kenarını aştı (2/4); köprü kapalıyken aşmadı.
   - Mekanizma: çukurun içindeki tek bir dönüş "karşı uç" sayıldı.
   - Düzeltme `bridge_landing_m: 0.4`: uç dışa doğru aynı yükseklikte sürmeli. EXP_TERRAIN_013 (duvarlı hendek ×5): 2 koşuda 0/2, seri kesildi.
     - Hendek geçildi.
     - Araç 20° çukurun başında kaldı. İniş, LiDAR kenara ~1.6 m'den yakın olmadan görünmüyor (gölge, geçilmez); hedef 5 m'lik yaklaşma karesinin dışında.
   - Ardıl zincir (her biri tek değişken, önceki adayın üstüne; hepsi aday dallarda, `develop`'ta değil):
     - EXP_TERRAIN_014, yaklaşma toleransı 10 m (`feature/approach-look`): araç bir kez çukura inip baktı; ama duvarlı düz koridorda GLIM 7.19 m kaydı. 0/2.
     - EXP_TERRAIN_015, duvar üstüne seyrek direkler (dünya v0.11, `feature/ditch-posts`): kayma azaldı, gidiş bir kez geçti. 0/2.
     - EXP_TERRAIN_016, tarama ileriye ±60° + sonsuz ışınla temizleme (`feature/scan-clear`): 0/2 ve başlangıçta gerileme. **Reddedildi.**
     - EXP_TERRAIN_017, yaklaşma yalnız görülmüş zeminden (`allow_unknown: false`, `feature/approach-known`): bilinmeyen alandan dolaşma bitti, **gidiş 3/3**; dönüşte köprü çukurun içinde ve hendeğin üstündeyken düşüyor.
     - EXP_TERRAIN_018, köprü belleği (`bridge_memory`, `feature/bridge-memory`): **ilk tam gidiş-dönüş 2/4**, gidiş 4/4. Düşen iki koşu: çukurda GLIM'in 2.34 m'lik düzeltmesi; dönüşte A güvertesinin kenar hücresi (8.7, −0.8) geçilmez göründü. Seri kuralıyla kesildi.
     - EXP_TERRAIN_019, hendek hücresi ham en düşük dönüşle de sınanır (`bridge_gap_raw`, `feature/bridge-face`): dönüşte duvar yüzü hücresi köprüye girdi. **Hendek ×5: 4/5, ön kayıtlı eşik ilk kez tuttu.** Ama negatif ×3'te en yakın mesafe 0.84–0.99 m (kural ≥ 1.0 m): **benimsenmedi**.
   - Köprü yığını (013 + 014 + 015 + 017 + 018 + 019) bugün varsayılan değil. Sonraki adım: köprünün negatif engellere yaklaşmasını sınırlamak, sonra dağ gerilemesi ve çukurda GLIM dejenerasyonu.
5. **"Afallama" düzeltmesi: aday, varsayılan değil** (EXP_NAV_003, `origin/feature/nav-escape2`).
   - Nav2 davranış sunucusu `simulate_ahead_time: 0.0`. Kurtarma hareketlerinin çarpışma denetimi aracın güvenlik zincirine bırakılır:
     - harita kapısı yalnız hareketin bugünkü izin dışına süpürdüğü hücrelere bakar;
     - ön durdurma bölgesi;
     - devrilme bekçisi.
   - Bu bir güvenlik zinciri kararıdır. Gerileme serisi (negatif parkurda geri gitme, eğim, dağ) koşulmadan `develop`'a girmez.
   - Gece sonucu: aday tek başına yetmedi (0/5). Nav2 katmanı açıldı, ama aracın harita kapısı da dönüşü (süpürmede engel) ve geri gitmeyi (görülmemiş zemin) kesti. Sonraki adım EXP_NAV_003 sonucunda: sürerek yaklaşma senaryosu ve geldiği yoldan geri çekilen kurtarma.

Consequences:
- Ot için tek ayar ve dik alan köşeleri simde benimsendi. 30° ve hendek köprüsü bugünkü davranışı değiştirmedi.
- Açık risk 1: simdeki gövde altı açıklığı 0.10 m, aşılabilir yükseklik 0.15 m. Paletler arasındaki 0.10–0.15 m'lik sert taş gövdeye sürtebilir (gece öncesi de böyleydi). Gerçek değerler CAD/ölçümle seçilmeli.
- Açık risk 2: "afallama" bugün de var. Engelin dibinde kalan araç Nav2 kurtarmalarıyla çıkamıyor (EXP_NAV_003 taban koşusu, dağ koşusu 7).
- Mayın kuralı değişmez: hendek, çukur ve ot yalnız arazi şeklidir. "Geçilebilir" bir hareket iznidir; güvenli, temiz ya da mayınsız beyanı değildir.

## 2026-12-03 — Eğim 25°, Yakın Alan Zemin Ayırma, Hedefe Israr ve Navigasyon Başarısızlık Nedenleri (simülasyon)

Status: Accepted (Oğuzhan Elmas, 2026-12-03):
- "normalde tankın çıkabileceği bir eğim seviyesi 25";
- "bu kadar çabuk pes edemez";
- ADR'ler için "evet ikisini de yapalım";
- güvenlik zinciri değişikliği için seçimi: "Eğimi tanıyan yakın alan".

Kanıt: EXP_TERRAIN_005, EXP_NAV_002 (sonuç aşağıda). ROS 1.5.0 / MQTT 1.1.0 / payload 1.0.0 değişmez. `/mapping/traversability` anlamı aynı. `mission_status.error_code` zaten serbest metin, şema değişmez.

Context:
- Demo: 25° rampadaki hedef 18° sınırında geçilmezdi. Nav2 hemen vazgeçti, araç yerinde kaldı, yer istasyonu yalnız `NAV2_ABORTED` gösterdi.
- Sim paleti 30°'ye kadar tırmanıyor (EXP_TERRAIN_001); 18°, dağın yan yamacında dönüşteki kaymadan gelmişti (EXP_TERRAIN_004).
- EXP_TERRAIN_005 deneme 1: haritayı açmak yetmedi. Yakın alan 2B dilimi (zeminden 0.15–1.0 m) 25° rampa yüzünü duvar gördü:
  - ön durdurma bölgesi ileri hareketi kesti;
  - RPP çarpışma denetimi kontrolcüyü durdurdu.
- Kaynak taraması: [ROUGH_TERRAIN_GOAL_PERSISTENCE.md](docs/15_research/ROUGH_TERRAIN_GOAL_PERSISTENCE.md).

Decision:
1. **Eğim (`map_projection`):**
   - geçilmez eğim 27° = 25° tırmanma (sahibin tasarım değeri, tankta ölçülmedi) + 2° tahmin payı;
   - `flank_slope_deg` 18: 18–27° geçilebilir ama en yüksek maliyet (99), çevresinde dik eğim halesi. Planlayıcı bu zemini yalnız daha yumuşak yol yoksa kullanır;
   - 18°'nin altındaki maliyet aynı;
   - devrilme bekçisi aynı (20° yavaşla, 28° dur).
2. **Yakın alan zemin ayırma (güvenlik zinciri girdisi, `lidar_self_filter`):**
   - 2B dilimden önce, araçtan dışa yürüyerek, geçilmez eğimden yumuşak yükselen zemin ve rampa yüzü ayıklanır (ray ground filter);
   - her halkanın zemini dönüşlerinin 10. yüzdeliği (1 cm LiDAR gürültüsüne dayanıklı); zeminden 0.10 m'den yüksekte duran her şey dilimde kalır (düz zeminde dilimin alt sınırı 0.15 m, yani düz zeminde değişiklik yok);
   - eğim sınırı `map_projection.yaml`'dan okunur;
   - düz zeminde dilim aynıdır; 3B harita ham bulutu kullanır.
3. **Hedefe ısrar (`navigate_to_pose.xml`; yer istasyonu, eve dönüş ve RViz hedefleri):**
   - `GridBased` yol bulamazsa `GridBasedApproach` (NavFn 5 m) hedefe en yakın ulaşılabilir noktaya planlar;
   - araç oraya gidip yeniden bakar; her saniye önce asıl hedef denenir;
   - `GoalReached` (0.4 m): yaklaşmak başarı değildir. 6 denemeden sonra `ABORTED`;
   - tarama ağacı değişmez.
4. **Başarısızlık nedeni (`rover_gateway`):** Nav2 vazgeçince hedefteki `/mapping/traversability` değeri ve aracın mesafesi okunur. Kodlar:
   - `GOAL_NOT_TRAVERSABLE`
   - `GOAL_OUTSIDE_MAP`
   - `GOAL_NOT_REACHED`
   - `NAV2_ABORTED` (harita yokken)

   `detail` mesafeyi de verir. Türkçe etiketler Zeynep'te (handoff 2026-12-03).
5. Hepsi seyir maliyeti ve hareket iznidir. Tarama, güvenlik ya da "mayınsız" beyanı değildir.

Consequences:
- Gerçek tankın tırmanma ve yan eğim sınırı mekanik veriyle değişir; yön bilgili maliyet (Hybrid-A*) ve bekçide ayrı roll sınırı aday iştir.
- Yumuşak yüzlü (≤ 27°) yuvarlak bir taş yakın alan diliminden düşebilir. Onu 3B harita (düzlemsel değil, geçilmez) ve harita kapısı tutar.
- Sonuç (2026-12-03 14:22, `b882d6b`): seri 10/10 `PASSED`.
  - 25° platform üç koşuda da tırmanıldı (hedefe 0.03–0.24 m).
  - 30° platformda araç tırmanmadı; 103–125 s içinde en yakın ulaşılabilir zemine (hedefe 3.72–3.90 m) gidip `ABORTED` ile bitti.
  - Dağ 3/3; düz seyir, çukur/hendek (giriş 0, düşme 0), engelli tarama ve pürüzlü zemin gerilemedi.
  - Ayrıntı: EXP_TERRAIN_005 deneme 3, EXP_NAV_002 deneme 2.

## 2026-12-03 — Canlı 3B Harita Yer İstasyonunda: MQTT `mapping/cloud` (öneri: sözleşme 1.2.0)

Status: Accepted (Oğuzhan Elmas, 2026-12-03, ADR önerisi için: "evet ikisini de yapalım"). Araç tarafı uygulandı. Sözleşme yükseltmesi (MQTT 1.1.0 → 1.2.0) Zeynep'in tüketici ve sahte araç işiyle birlikte yapılır; o güne kadar `compatibility/mqtt_contract.yaml` 1.1.0 kalır ve ağ geçidinin yayıncısı kapalıdır. ROS 1.5.0 ve payload 1.0.0 değişmez.

Context:
- Yer istasyonunun "3B Harita" paneli canlı değil. Simden kaydedilmiş sabit bir dosyayı gösteriyor (`colorized_map.ply`, `GET /api/cloud/{name}`); panelde "canlı aktarım TBD" yazıyor.
- Canlı 3B harita bugün yalnız RViz'de. Oğuzhan demoda: "ground stationdaki lidar bulutu doğru değil".
- ADR 2026-11-28 madde 3: renkli harita canlı gönderilmez, kayıttan sonra parça parça yüklenir (T5). Bu karar renksiz canlı geometriyi kapsamaz.

Decision:
1. Yeni konu `mapping_cloud`. Önerilen tanım:
   - yol `rover/{rover_id}/mapping/cloud`, qos 0, retain yok;
   - şema [mapping_cloud.schema.json](interfaces/schemas/mapping_cloud.schema.json), örnek [mapping_cloud.json](interfaces/examples/mapping_cloud.json).
2. İçerik: `/mapping/points` voksel merkezleri, `map` çerçevesinde.
   - Seyreltme: `map_cloud_voxel_m` (0.2 m) küpte bir nokta, en çok `map_cloud_max_points` (40 000) nokta. Kırpılırsa `truncated` doğru olur.
   - Paketleme: en küçük köşeden (`origin`) işaretsiz 16 bit santimetre, little-endian, x y z, base64.
   - Gönderim: her `map_cloud_period_s`'de (5 s) bir; yeni harita gelmediyse gönderilmez.
   - Yalnız geometri, renk yok (ADR 2026-11-28 geçerli).
3. Bant genişliği:
   - 40 000 nokta ≈ 240 kB ham, ≈ 320 kB base64, 5 s'de bir ≈ 64 kB/s.
   - Telsiz ağı yok ve ölçülmedi. Değerler sim yer tutucusudur; gerçek bağlantı gelince parametreyle düşürülür.
4. Anlam: seyrek seyir haritası. Tarama, temizlik ya da güvenlik ürünü değildir; boş görünen yer "boş/güvenli" sayılmaz.
5. Araç tarafı (Rover Core, uygulandı): `rover_gateway/map_cloud.py` ve `telemetry_node.py`.
   - Yayıncı yalnız yüklenen sözleşmede `mapping_cloud` varsa açılır.
   - Testler: `test_map_cloud.py`, `test_gateway_map_cloud.py`.
6. Yer istasyonu ve sahte araç (Zeynep):
   - arka uç konuyu dinler; büyük yükü olay akışına koymadan son haritayı tutar ve 3B panele verir;
   - panel kayıtlı örnekten canlı haritaya geçer;
   - sahte araç eşdeğerlik için örnek bir bulut yayınlar;
   - "12 konu" testleri 13'e çıkar.
   - Sözleşme 1.2.0 bu işle aynı teslimde.

Consequences:
- Canlı harita yer istasyonunda RViz'siz görülür. Renkli harita yolu (R17.5, T5) ayrı kalır.
- Sözleşme yükseltmesi Zeynep'in işine bağlı. Handoff: `workspaces/_shared/HANDOFF.md` 2026-12-03.

## 2026-12-02 — Geliştirme Platformu: Sim Kapsayıcısına Ekran Kartı, Ubuntu 22.04'te Doğrudan Humble, Tank Bilgisayarı Jetson Orin NX 16 GB

Status: Accepted (Oğuzhan Elmas, 2026-12-02: "A ve B ile devam edelim"; "Tanktaki bilgisayar Jetson Orin NX 16GB"; "ubuntuyu siler yeni 22.04 modelini kurarım"). 2026-10-02 "Linux Host Ubuntu 24.04.4 LTS, Humble Runtime Jammy Container" kararını Oğuzhan'ın makinesi için değiştirir; diğer ekip üyelerinin kapsayıcı yolu geçerli kalır. ROS 1.5.0 / MQTT 1.1.0 / payload 1.0.0 değişmez.

Context:
- "Sistemi çalıştırdığımızda bilgisayarı çok yoruyor." EXP_PERF_001: başsız sim kapsayıcısı ekran kartsızdı, Gazebo LiDAR ve kamerayı işlemcide yazılımla çiziyordu. Ekran kartıyla aynı test düz dünyada 2.9 kat hızlı ve 4 kat az işlemci işiyle, engebeli dünyada 1.4 kat hızlı ve %20–40 az işlemci işiyle bitti. Kapsayıcının kendi yükü ölçülemedi.
- Tank bilgisayarı Jetson Orin NX 16 GB (JetPack 6 = Ubuntu 22.04, Humble doğrudan). Geliştirme makinesi Ubuntu 24.04'te; Humble ikili paketleri yalnız 22.04 için.
- Jazzy'ye taşıma (Nav2, Gazebo Harmonic, palet fiziği, GLIM) tank tarafıyla ayrışacağı için reddedildi.

Decision:
1. **A:** Bütün sim kapsayıcıları, başsızlar dahil, ekran kartıyla çalışır (`--gpus all`, `NVIDIA_DRIVER_CAPABILITIES=all`); sayılı koşular ekran kartlı kapsayıcıda. Belgeler: `docker/docker-compose.override.example.yml`, `docs/04_software/DEVELOPMENT_ENVIRONMENT.md`.
2. **B:** Oğuzhan'ın makinesi Ubuntu 22.04.5'e geçer, ROS tarafı doğrudan çalışır: `scripts/setup_native_humble.sh` (Dockerfile.sim ile aynı yığın; palet fiziği eklentisi ve GLIM sabitlenir), `scripts/native_env.sh`, `IKA_SIM_NATIVE=1` tekrar koşucusu, [NATIVE_HUMBLE.md](docs/04_software/NATIVE_HUMBLE.md). Docker yalnız yapay zekâ çıkarımı, yer istasyonu ve geçici broker için.
3. Paket sürüm referansı `compatibility/native_humble_versions.yaml` (imajdan); sapma deney kaydına yazılır.
4. Tank bilgisayarı: Jetson Orin NX 16 GB, Oğuzhan'ın seçimi; envanterde alınmış/doğrulanmış değil, JetPack sürümü kurulumda kaydedilir.

Consequences:
- Doğrudan kurulumdan sonraki ilk sayılı sonuçlar kapsayıcı sonuçlarıyla karşılaştırılmadan önce duman ×1 ve dağ/pürüz/eşleme ×3 ile doğrulanır (NATIVE_HUMBLE.md §4).
- Ubuntu 22.04 bu dizüstünde (HP Victus 15-fa2, RTX 5060, Realtek RTL8852BE-VT) yeni çekirdek ya da ayrı Wi-Fi sürücüsü ve NVIDIA "open" sürücü isteyebilir; kurulumdan önce canlı USB ile denenir.
- `compatibility/versions.yaml` ana makine kaydı kurulum doğrulandıktan sonra güncellenir.
- Simde kalan yük ROS yığınının kendisi (Gazebo fiziği, GLIM, ~10 Python düğümü); ayrı iyileştirme işi, sim/gerçek parametre profilleriyle birlikte.

## 2026-12-01 — ROS 1.5.0: Nav2 Taban Çerçevesi `base_footprint`, GNSS ile GLIM Kayma Sınırı (simülasyon önce)

Status: Accepted (Oğuzhan Elmas, 2026-12-01: `base_footprint` için "Evet, ADR yaz"; GNSS için "GNSS ADR'sini şimdi hazırla", R18 içinde uygulanır). ROS sözleşmesi 1.4.0 → **1.5.0**. MQTT 1.1.0 ve payload 1.0.0 değişmez.

Context:
- Dağ (EXP_ROBUST_002): `sim-v0.3`'te 10/10, R18 A koşularında 7/10. Araç zirve hedefinin 0.3–0.5 m yakınında dakikalarca yerinde döndü; GLIM belleği dakikada ~1 GB büyüdü ve çekirdek GLIM'i öldürdü.
  - Nav2'nin planları ve hedefleri `map`'te z = 0'da. RPP bunları eğik `base_link`'e çevirip yatay uzaklığı orada ölçüyor; kayıtta bu uzaklık gerçek yatay uzaklıktan 0.15–0.60 m kısa çıktı (yükseklik × eğim; zirvede 3.36 m × sin 2.5°).
  - RPP "toleranstayım" deyip hedef yönüne döndü, hedef denetleyicisi (`odom`'da, doğru uzaklık) xy'yi kabul etmedi.
  - Eğimli her parkuru etkileyen gizli bir hata; `sim-v0.3`'ün zirve hatası hep sınırdaydı (0.24–0.30 m).
- Pürüz şeridi (EXP_ROBUST_003): harita düzeltmesinden sonra 7/10. Kalan bütün düşüşler konum: seyrek açık alanda GLIM hareket yönünde 0.6–1.5 m geride kalıyor, durunca toparlıyor (gecikme değil, adım gürültüsü 0.2 m'de rms 0.1 m). LiDAR + IMU + palet odometrisi bu alanda yetmiyor.

Decision:
1. **`base_footprint`** (REP-120): `base_link`'in yer noktası (`base_link_height_above_ground_m` kadar yerçekimi yönünde aşağı), yuvarlanma ve yunuslama atılmış; x aracın yönünde, z yukarı.
   - Sahibi `base_footprint_publisher` (`rover_localization`); yerel EKF ile aynı başlatmada, bütün modlarda; yönelimi `/localization/odometry`'den alır. `base_link -> base_footprint` tek kenarıdır; `odom`/`base_link` sahipliği değişmez.
   - Nav2 `robot_base_frame` (yerel ve genel maliyet haritası, BT, davranışlar): `base_footprint`. Ayak izi aynı yatay çokgen.
   - URDF'te yok; algılayıcı çerçeveleri değişmez.
2. **GNSS kayma sınırı** (`lio_map_bridge.GnssAnchor`):
   - `mapping` ve `slam_localization` modlarında `lio_map_bridge` `/sensors/gnss/fix`'i tüketir; `map -> odom`'un tek sahibi olarak kalır. `outdoor_gnss_global` modu (ayrı küresel süzgeç) değişmez, kullanılmaz.
   - Anten konumu (kaldıraç kolu `base_link -> gnss_link`) yerel doğu/kuzey metreye çevrilir. Antenler 10 m'lik bir yayılıma ulaşınca doğu/kuzey → `map` katı hizalaması (2B Kabsch; dönüş bütün çiftlerden, öteleme GLIM'in durduğu çiftlerden) kurulur ve 5 s'de bir yenilenir.
   - Sonra 2B rastgele yürüyüşlü Kalman süzgeci `GNSS − GLIM` ötelemesini izler; ki-kare kapısı (99.9 %) tek tük sapmaları atar, 25 ardışık red süzgeci yeniden açar. Öteleme yalnız yayınlanan `map -> odom` ve `/localization/pose`'a eklenir (en çok 0.2 m/s); sağlık kapısı GLIM'in kendi düzeltmesinde çalışmaya devam eder.
   - Fix yoksa ya da geometri yetmiyorsa öteleme sıfır: davranış 1.4.0 ile aynı. Hiçbir WGS84 coğrafi konum iddiası yok.
   - Anahtar `IKA_GLIM_GNSS` (varsayılan açık); sim gürültü yer tutucusu σ 0.5 m, 5 Hz (`sensor_models.yaml`).
3. Sözleşme: `compatibility/frames.yaml` (`navigation_frames`, `base_link_to_base_footprint` sahipliği, `gnss_role`), `topic_contract.yaml` (`gnss_fix.consumers`, sürüm 1.5.0), `versions.yaml`, `TF_FRAME_CONVENTION.md`, `validate_ros_contract.py`.

Consequences:
- Deney dalında (`exp/r18-level-base-frame`, yalnız kanıt): dağ 2/2 (zirve 0.24–0.25 m, ~3 dk; GLIM ≤ 0.5 GB), eğim 1/1, ot 1/1.
- Çevrimdışı (`bag_rough2`, gerçek konumdan sentetik GNSS σ 0.5 m, 3 tohum): harita konum hatası rms 0.40 → 0.26 m, p95 0.76 → 0.44–0.49 m, şerit sonunda 0.07–0.13 m.
- Sınırlar:
  - Sim GNSS gürültüsü beyaz; gerçekte çok yollu yansıma ve atmosfer ilintilidir, ortalamayla daha az azalır. RTK FIX / tek nokta ayrımı ve kalite eşikleri fiziksel alıcıyla (UM982 adayı) ayrıca ölçülür.
  - Gökyüzü kapalıyken (ağaç altı) GNSS yok: GLIM'in kendi sınırları geçerli.
  - Ödünleşim (keşif, sim GNSS σ 0.5 m): GLIM'in iyi olduğu nesne zengin arazide (dağ) GNSS harita hatasına ~0.15 m ekledi (zirve 0.02–0.05 → 0.17–0.19 m); seyrek alanda 0.6–1.5 m'lik kaymayı 0.03–0.4 m'ye indirdi. Gözlenebilirliğe bağlı öteleme hızı denendi, çakılda GLIM kayarken gözlenebilirlik yüksek kaldığı için geri alındı. RTK sınıfı alıcıda bu bedel cm düzeyine iner.
  - `base_footprint` yüksekliği sim değeri; fiziksel ölçü CAD/ölçümle.
- Fake/Gazebo/Physical: `base_footprint_publisher` her modda EKF ile çalışır; GNSS bağlanınca fiziksel modda da aynı kod çalışır, bağlanmazsa etkisizdir.
- Diğer ekipler: `/localization/pose`, `map`, MQTT değişmez; yeni çerçeve yalnız Nav2'nin iç kullanımı.
- `base_footprint_publisher` bir ROS süreci daha ekler: tarama testlerinin grafiği 34 DDS katılımcısına çıktı ve 32'lik sınırda `survey_manager` açılamadı. Ortak `compatibility/cyclonedds.xml` `MaxAutoParticipantIndex` 32 → 64.

## 2026-11-30 — Öncelik: R18 Sağlamlık ve Gerçekçi Zemin, R17 Renkli LiDAR'dan Önce (planlama)

Status: Accepted (Oğuzhan Elmas, 2026-11-30: "bence hata payı çok. ayriyetten şunu öngörmemiz lazım. gerçek testlerde yer de dümdüz olmayabilir. çakıllı, otlu, ya da başka şekilde. ... renkli lidardan önce bu gelsin"). Sözleşmeler değişmez (ROS 1.4.0, MQTT 1.1.0, payload 1.0.0).

Context:
- `sim-v0.3` 3 tekrarla geçti, ama koşular arası oynama büyük (dağ dönüşü geliştirme koşularında 0.15–1.96 m).
- Bulunan kök nedenler (GLIM ilk yönü, nesnesiz düzlükte kaçış) başka yerde de çıkabilir.
- Sim zemini ideal: pürüzsüz düzlem, düzgün ağ, belirgin nesneler.

Decision:
1. Yeni MVP R18 ([ROBUSTNESS_AND_REALISTIC_GROUND.md](docs/11_testing/ROBUSTNESS_AND_REALISTIC_GROUND.md)):
   - her parkur ≥10 koşu ve hata dağılımı;
   - Z1–Z6 zemin parkurları (pürüz, çakıl, ot, kaygan, karışık, nesnesiz düzlük);
   - GLIM dejenerasyon bekçisi, örtü/zemin ayrımı, sensör gerçekçiliği.
2. R18, R17'den önce gelir; R17 R18'e bağlanır. `Current MVP` R18.
3. Ölçüm kuralları: yalnız `ika-r8`; her koşu öncesi konteyner yeniden başlatılır; eşikler koşudan önce; tek değişken; GLIM ayarları kayıt + tekrar oynatmayla.

Consequences:
- R17 (yarım küre renklendirme) takvimi kayar; İlker'e bilgi (HANDOFF 2026-11-30).
- Zemin değerleri sim yer tutucusu; Gazebo ot ve çakıl fiziğini tam taklit etmez, sınır her deneyde yazılır.
- Ot ve çakıl belirti gizleyebilir; "belirti yok" asla "temiz" değildir.

## 2026-11-29 — R16 Dağ: Arazi Göreli GLIM Girişi, Başlangıca Sabit `map`, Karma Poz Kaynağı (simülasyon)

Status: Accepted (2026-11-30, `sim-v0.3` kontrol listesi geçti: EXP_RELEASE_004; aday `4586fa2`; simülasyon; ekip, Oğuzhan'ın "hiç durmadan testler yapıp düzeltmeler yap" ve "v0.3 de dağ da olsun ... bana sormadan çıkar" yetkisiyle; eğim sınırı için Oğuzhan "ileride farklılık olursa değiştiririz eğim ayarını"). ROS 1.4.0 / MQTT 1.1.0 / payload 1.0.0 değişmez: yeni konu, çerçeve ya da şema yok; `/glim_ros/*` GLIM'in iç ad alanıdır (ADR 2026-11-04).

Context: Dağ parkurunda (EXP_TERRAIN_004) araç zirveye ve geri dönemiyordu. Ölçülen nedenler:
1. GLIM'in gövde düzlemi kırpması tümsek doruğun bütün görünen zeminini atıyordu; GLIM doruğa yakın ~1 m sapıyordu.
2. GLIM'in ilk pozu, araç yerinde dururken ±1.6–1.8° rastgele yönle başlıyor. Köprü `map`'i GLIM dünyasına eşitlediği için bütün harita bu kadar dönüktü: 20 m ötedeki hedef gerçekte ~0.6 m yanlış yerdeydi (kayıt + tekrar oynatma ile bulundu).
3. İnişte GLIM'in global pozu yanlış döngü düzeltmeleriyle 0.6–1 m kayarken odometrisi 0.02–0.1 m'de kaldı. Odometri tek başına LiDAR kesintisinden sonra yeniden konumlanmıyor (5 → 145 m).
4. Başlangıç noktası nesne serpme alanının kenarına 8 m uzaktaydı, batısı boştu. Dönüşte araç batıya bakarken GLIM düz zeminde 1.5–14 m kaçıyordu.
5. Palet 16°'de temiz tırmanıyor, 18–19°'de dönerken kayıyor.

Decision:
1. GLIM girişi `glim_ground:=thin` (`glim_ground_thinning.py`, `terrain_hazards.thin_ground`): her 0.5 m sütunun en alçak noktasından 0.225 m'lik bant zemin sayılır ve 0.25 m'de bir noktaya seyreltilir; üstü olduğu gibi kalır. `crop` (eski kırpma) ve `fall` (yalnız düşen zemini tutan deney) seçenek olarak kalır.
2. `lio_map_bridge`:
   - `anchor_map_to_start` (açık): ilk GLIM pozundaki yön ve konum farkı bir kez alınır, bütün GLIM pozlarına uygulanır; `map` başlangıç pozu ve yönündedir, yerçekimi hizası değişmez;
   - `glim_pose_source: hybrid` (seyreltme modunda varsayılan, `OdomAnchor`): poz = oturmuş global pozdan alınan sabit hizalama × GLIM odometrisi. Hizalama başlangıçta, GLIM 2 s'den uzun sustuktan sonra ve odometri global pozdan 20 güncelleme boyunca 2 m'den uzak kalınca yeniden alınır; oturana kadar global poz kullanılır;
   - güncelleme başına hız sınırı (0.02 m + 0.25 × EKF yolu, 0.02 rad); GLIM sessizliğinden sonra yeniden kilitlenme (hız sınırı yok; tutarlılık ve yol orantılılığı şart);
   - yükseklik takibi (τ 2 s) GLIM yüksekliğinin değişimini izler, 0.1 m üstü sıçramaları ve sessizlik boyunca olan değişimi bir ofsete yutar, yalnız kabul edilen düzeltmeyle güncellenir.
3. `map_projection`: geçilmez eğim yer tutucusu 18° (`sim-v0.2`'de 20°); dik hücre çevresinde 0.8 m maliyet halesi (0.9).
4. Dünya `rough_terrain_v0.5`: dağ eteği, yamaç ve kubbe üstü nesneleri (v0.3–v0.4) ve serpme alanının batısına ayrı tohumlu bir şerit (x −90…−60; 27 ağaç, 15 kaya). Var olan nesnelerin yeri değişmedi.
5. Gece denenen global maliyet haritası ve kurtarma ayarları (şişirme 1.5, tarama katmanı yok, tolerans 1.0, geri çekilme 1.0 m) geri alındı: düz alan taramasını ve eğim başlangıcını bozdular.

Consequences:
- Dağ 3/3 (zirve 0.24–0.31 m, dönüş 0.15–0.23 m, `ika-r8`). LiDAR kesintisinden kurtulma korunur (`test_sim_survey_lidar`).
- Bütün sim harita çerçevesi artık başlangıç yönünde; önceki testlerde rastgele ~1.7° dönüktü.
- Ekranlı `ika-gui-test` konteyneri GLIM'in yalnız IMU ile kaymasını büyütüyor; LiDAR kesintisi ve kabul ölçümleri `ika-r8`'de sayılır.
- Açık risk: özniteliksiz düz sahnede GLIM kaçışı gerçek arazide de olabilir. Dünya şeridi simdeki boşluğu kapatır, riski değil. Bir dejenerasyon bekçisi (ör. dikey yüzey bilgisinden yatay gözlenebilirlik) ayrı iş.
- Değerler simülasyon yer tutucusudur; gerçek palet, zemin ve LiDAR ölçülmedi.

## 2026-11-28 — Yarım Küre RGB Renklendirme: Kapsam, Uygulamadan Kalibrasyon, Kayıt Sonrası, Rover Core (planlama)

Status: Accepted (Oğuzhan Elmas, 2026-11-28; kapsam ve sahiplik kararı). Uygulanmadı. ROS 1.4.0 / MQTT 1.1.0 / payload 1.0.0 bu kararla değişmez; çoklu kamera konuları ve kalibrasyon dosyası biçimi uygulama (R17.1) sırasında ayrı ADR ile açılır.

Context: Bugün tek ön kamera ile renkli bulut var (R15, `/perception/lidar/colorized_points`). TURAN hedefi çoklu RGB/panoramaydı ama uygulama ve sahiplik belirsizdi. Simülasyondaki tank ile gerçek tank farklı olacak; kamera kalibrasyonu koda gömülemez.

Decision:
1. Kapsama: LiDAR'ın yarım küresi (Airy adayı 360° × 90°). Çoklu kamera, kameralar LiDAR'a yakın aynı direkte. Sayı, açı ve lensler sim yer tutucusu; gerçek seçim mekanik/elektrik ekibinin.
2. Kalibrasyon ayrı bir araçtan yapılır (Ground Station'ın parçası değil), platform başına sürümlü bir dosyaya yazılır; renklendirme bu dosyayı çalışırken okur. Yalnız montaj değişince yeniden kalibre edilir.
3. Renklendirme canlı değil, kayıt sonrası: her nokta en uygun kameradan, görünürlük ve renk tutarlılığı düzeltmesiyle. Yer istasyonuna canlı renkli bulut gönderilmez; harita parça parça yüklenir (T5).
4. Sahiplik Rover Core (R17). İlker renkli 3B harita üzerinde görüntü tanıma yapar. Panorama/3B görüntüleme UI'ı Zeynep'te.
5. Simülasyonda baştan sona denenir: bilinen gerçek kalibrasyonla boz-düzelt testi ve nesne renkleriyle renk doğruluğu ölçümü.

Consequences:
- MVP planında R17 açıldı. Önceki "çoklu RGB İlker/Baran" sahipliği değişti.
- Literatür ve hazır araç taraması: [HEMISPHERE_RGB_COLORIZATION.md](docs/15_research/HEMISPHERE_RGB_COLORIZATION.md).
- Kamera ve montaj seçimi mekanik girdi bekler; fiziksel doğrulama H hattında.

## 2026-11-26 — R16 GLIM Sağlık Kapısı: Süren Düzeltme Fiziksel Olarak Mümkün Olmalı (simülasyon)

Status: Accepted (simülasyon; ekip, Oğuzhan'ın "hiç durmadan testler yapıp düzeltmeler yap" yetkisiyle). ROS 1.4.0 / MQTT 1.1.0 / payload 1.0.0 değişmez. Kanıt: EXP_TERRAIN_004 hm7–hm8; teslim doğrulaması aşağıda.

Context: `lio_map_bridge` 0.5 m'den büyük bir `map → odom` sıçramasını reddeder; 20 güncelleme süren düzeltmeyi kabul eder. `sim-v0.2`'de buna "adaylar birbirini tutmalı" koşulu eklendi. Dağda GLIM, araç yalnız yerinde dönüp kayarken birbirini tutan adımlarla 0.6 → 11.8 m saptı ve bu koşul onu kabul etti.

Decision:
- Süren bir düzeltme ayrıca **fiziksel olarak mümkün** olmalı: değişim ≤ `plausible_correction_base_m` (0.5) + `plausible_correction_per_m` (0.5) × reddetme süresince EKF'nin gittiği yol (`plausible`, birim testi).
- Palet kayması ve odometri kayması gidilen yolla büyür; GLIM bozulması gerektirmez. Uzun sürüş sonrası gelen gerçek bir döngü kapanışı (20 m sonra 1.2 m) yine kabul edilir.
- Ek: dünya `rough_terrain_v0.4`: dağ eteğine 20 ağaç, kubbe üstüne 4 ağaç + 2 kaya (konum için dikey özellik; birim testi).
- Ek: `test_sim_mapping` recall adayları ≥ 0.20 m nesneler (EXP_SLAM_001 eki; eşik 0.8 aynı).

Consequences:
- GLIM bozulunca araç EKF ve son iyi düzeltmeyle sürer; konum yavaş kayar, sıçramaz. Tarama kanıtı "localization not current" kuralıyla korunur.
- Gece denenen diğer dağ ayarları (18° sınır, global şişirme, tolerans 1 m, global tarama katmanının kaldırılması, 1 m geri çekilme, IMU gürültüsü) teslim edilmedi. Düz alanda davranışı değiştirdiler ama dağı geçirmediler (EXP_TERRAIN_004). `feature/r16-slopes-wip`'te `sim-v0.3` işi olarak duruyorlar.
## 2026-11-25 — Simülasyon Sürümleri: `sim-v0.1` Düz Alan (`c78ba95`), `sim-v0.2` Engebeli Arazi

Status: Accepted (Oğuzhan Elmas, 2026-11-25: "dünkü düz alanlarda giden sürüm v0.1 olsun, bugün bitireceğimiz engebeli alanlarda hareket edebilen sürüm v0.2 olsun"). Sözleşmeler değişmez (ROS 1.4.0, MQTT 1.1.0, payload 1.0.0, `survey-policy-v0.1`).

Context: `sim-v0.1` adayı `c78ba95` ikinci tam kabul koşusunda 18/18 geçti (EXP_RELEASE_002). Ondan sonra `develop`'a R16 zorlu arazi işi geldi: negatif engeller ve eğimler. Bu iş konum ve harita zincirini değiştirdi. İlker W09 için sabit bir aday istiyor.

Decision:
1. **`sim-v0.1` = `c78ba95`** (2026-11-24): düz alanda tarama, gezinme, arıza tepkileri, düşük batarya, Gateway/MQTT; R16 içermez.
2. **`sim-v0.2`** = çukur/hendek/uçurum (EXP_TERRAIN_002) ve 20°'ye kadar eğim (EXP_TERRAIN_003) + `sim-v0.1` kapsamı. Aday, tam kabulü (düz alan suiti + `terrain` paketi) ve sayılan koşuları geçen `develop` commit'idir. Kontrol listesi: [SIM_V0_2_RELEASE_CHECKLIST.md](docs/11_testing/SIM_V0_2_RELEASE_CHECKLIST.md).
2b. **`sim-v0.3`** = `sim-v0.2` + dağ parkuru (EXP_TERRAIN_004). Oğuzhan, 2026-11-25: "v0.2 çukur eğim olsun. v0.3 de dağ da olsun ... eğer olduğuna inandığın zaman v0.2 yi de v0.3ü de bana sormadan çıkar".
3. v0.2 ve v0.3'ü, kontrol listeleri geçince ekip Oğuzhan'a sormadan terfi eder (Oğuzhan, 2026-11-25). Genel kural: terfi (`main`'e fast-forward ve sürüm etiketi) Oğuzhan'ın kararıdır ([GIT_WORKFLOW.md](docs/04_software/GIT_WORKFLOW.md)). `sim-v0.1`'i Oğuzhan 2026-11-25'te kendisi terfi etti (`main` → `c78ba95`, etiket `sim-v0.1`). Aynı gün ekibe, sürümün kontrol listesi geçtikten sonra bu adımları onun adına yapma yetkisi verdi ("bu adımları sen de yapabilirsin ben sana güveniyorum").

Consequences:
- `main` önce `c78ba95`'e (v0.1), sonra v0.2 adayına ilerler; ikisi de `develop` geçmişindedir, fast-forward bozulmaz.
- `sim-v0.1` kontrol listesinin elle Ground Station gösterimi (madde 5) yapılmadı; v0.1 bu açık sınırla işaretlenir.
- Hiçbir sürüm fiziksel yetenek, güvenlik ya da temizlik iddiası değildir.

## 2026-11-25 — R16 Eğimler: Eğimle Sınırlı Zemin, Tırmanılabilir Eğim, Yükseklik Düzeltmeleri (simülasyon)

Status: Accepted (simülasyon; ekip yazdı; **Oğuzhan Elmas onayladı, 2026-11-25**: "uygun, ileride farklılık olursa değiştiririz eğim ayarını"; eğim sınırları yer tutucudur ve araç verisiyle değişebilir). ROS 1.4.0 / MQTT 1.1.0 / payload 1.0.0 değişmez. `/mapping/map` ve `/mapping/traversability` anlamı aynı. Bir önceki R16 kararındaki "z EKF'den, ilk değerinde sabit" maddesi geçerli kalır; harita tutarlılığı madde 4'le eklenir. Kanıt: EXP_TERRAIN_003 r1–r12 ve sayılan koşular, test_sim_mapping A/B koşuları.

Context: Eğim parkurunda (P1) araç önce 15° rampaya çıkamadı, sonra çıktı ama dönemedi ve inemedi. Katman, voksel ve ham bulut dökümleri dört neden gösterdi:
1. R6 engel bandı düz pencere minimumundan ölçülüyordu; ≥ 15° rampa ve yamaç "engel" oldu.
2. Palet rampada kayıyor. EKF dikey hızı palet hızından aldığı için 1 m'lik tırmanışı 1.22 m saydı. `map → odom` z sabit tutulduğundan hata düzelmedi. Platformdan görülen rampa 0.22 m yukarı yerleşip "engel" oldu.
3. GLIM'in z'si zayıf: zemin bandı eşleştirmeye girmiyor. Dönüşte 15 cm oynuyor; eğimde 13 cm sapma ölçüldü.
4. Haritayı kendi referansı yapan bir düzeltme yanlılığı zincirliyor. Gürültüde en düşük dönüş yüzeyin ~4 cm altında; %75'lik dilim düz alanda her koşuda +2 cm yukarı kaydı.

Decision:
1. **Eğimle sınırlı zemin** (yalnız `/mapping/traversability`): bir hücrenin zemini, penceredeki komşuların zemini artı `ground_max_slope_deg` (40°) eğimle mesafe. Rampa ve yamaç kendi zeminidir; eğim maliyeti (`slope_cost_scale` 0.5) ve basamak kuralıyla yargılanır. Geçilmez eğim sınırı (20°, yer tutucu) değişmez. `/mapping/map` R6 tanımında kalır.
2. **Tırmanılabilir eğim:** bir `/mapping/map` engeli, iki haritada da yalnız şu koşullarda serbest olur:
   - yüzey düzgün;
   - ayak izi ölçeğinde düzlemsel (`climb_plane_window` 5 hücre, artık ≤ `climb_max_residual_m` 0.1 m);
   - hücrede duran bir şey yok (kendi en düşük dönüşünün engel bandı üstünde onaylı dönüş yok);
   - görülmüş zemine bağlı.
   Kayalar ve kutular engel kalır.
3. **`lio_map_bridge` `level_correction` z'si sabit kalır** (önceki kararla aynı). GLIM yüksekliğini izleme seçeneği (`level_z_time_constant_s` > 0) var ama kapalı. Denendi: 5 s'lik izleyici eğimde yardım etti. Ancak LiDAR kesintisinden sonra GLIM yüksekliği ~0.3 m sıçradı ve bu sıçrama kalıcı harita engeline dönüştü (EXP_SURVEY_006 gerilemesi, 2026-11-25). Haritanın tutarlılığını madde 4 sağlar.
4. **`map_projection` zemin teması yükseklik düzeltmesi:** her tarama z'de kaydırılır. Gövde altında haritalanmış zemin, palet temas düzlemine oturur:
   - zemin, hücre başına yakın yer dönüşlerinin ortalaması (`ground_band_m` 0.12);
   - ayak izi örneklerinin medyanı alınır;
   - kazanç tarama başına 0.3; 0.25 m'den büyük sıçrama yok sayılır.
   Konum hatası olduğu gibi kalır; düzeltme yalnız haritanın kendi içinde tutarlı olmasını sağlar. Düz alanda kayma ±6 mm, eğimde platformda −0.22 m (kaymayı karşılıyor).
5. **Nav2 tarama engel katmanı** `obstacle_max_range` 1.0 m (iki maliyet haritası). Gövdeye göre yatay tarama, rampayı uzaktan "engel" işaretliyordu. Uzak engeller 3B haritadan gelir.
6. **`rover_vehicle` harita kapısı** engelleyen ilk örneğin `map` konumunu nedene ekler (`... at (x, y)`). Yalnız tanı metnidir, sözleşme değildir.
7. **Eğim bekçisi** (`tilt_guard`, yer tutucu 20°/28°, yavaşlatma 0.5, IMU zaman aşımı 0.5 s).

Consequences:
- R6 harita kuralları ve konum zinciri yine değişti. Düz alan tam kabulü yeniden koşulur.
- Zemin teması düzeltmesi, gövdenin daha önce önden görülmüş zemine bastığını varsayar. Başlangıçta ve hiç görülmemiş zeminde düzeltme yoktur (0). Uzun yolda haritanın mutlak yüksekliği yavaş kayabilir; 2.5B harita için önemli olan yerel tutarlılıktır.
- 30° teleop denemesinde (d) ileri harita kapısı aracı rampa dibinde durduruyor. Bu yüzden eğim bekçisi bu testte devreye girmiyor; birim testleri var, simde ayrı bir kanca testi açık.
- Gerçek araçta palet kayması ve IMU kalitesi yükseklik zincirini belirler (H hattı). Değerlerin hepsi simülasyon yer tutucusudur.

## 2026-11-24 — R16 Zorlu Arazide Konum ve Harita Düzeltmeleri (simülasyon)

Status: Accepted (simülasyon; ekip yazdı; **Oğuzhan Elmas onayladı, 2026-11-25**; 2026-11-25 "R16 Eğimler" kararı harita yüksekliği tutarlılığını ekler). ROS 1.4.0 / MQTT 1.1.0 / payload 1.0.0 değişmez. `/mapping/traversability` anlamı aynı (0–99 maliyet, 100 geçilmez, −1 bilinmiyor); 100 artık negatif engelleri de kapsar. Kanıt: EXP_TERRAIN_002 r1–r15.

Context: Zorlu arazi dünyasının düzlüğünde (1.5 m, çukur, hendek, uçurum) Nav2 hiç ilerleyemedi. Katman ve poz dökümleri altı ayrı neden gösterdi. Çoğu düz alanda da vardı ama görünmüyordu.

Decision:
1. **`lio_map_bridge` `level_correction` (varsayılan açık):** `map → odom` yalnız xy ve yaw. Roll, pitch ve z EKF'den gelir (EKF mutlak IMU roll/pitch'i ve paletin hızını IMU açısıyla birleştirir). GLIM dönerken düzlükte 2–3° eğim (p95) ve 15 cm yükseklik saptırıyordu; düzeltmeden sonra 0.00° ve 0.0 cm.
2. **GLIM kırpması:** zemin bandının altındaki her nokta da eşleştirmeden çıkar. Uçurumun altındaki alçak zemin büyük bir düzlem olarak yön kestirimini bastırıyordu (EXP_SLAM_003 ile aynı etki); konum hatası 1.2 → 3.9 m'den ≤ 0.14 m'ye indi.
3. **`map_projection`:**
   - Zemin oylanır: taramaların en az %10'unun döndüğü en alçak voksel, sapma yoksa gerçek en düşük dönüş (`voted_lowest`).
   - Ağaç örtüsü geri düşüşü yalnız aracın 0.5 m üstündeki yüzeyler için.
   - LiDAR halkaları arasındaki tek hücrelik boşluklar doldurulur.
   - Basamak/düşüş kenarı yalnız ≤ 6 m'deki dönüşlerden.
   - Yakın görüş gölgesi (1–4 m, ±60°, 3 tarama) ve aracın bastığı zemin.
   - Tanı için katman dökümü `MAP_PROJECTION_DEBUG_DIR` (varsayılanda kapalı).
4. **`rover_vehicle` ileri harita kapısı** (`min_forward_check_m` 0.5): durma bölgesinde geçilmez ya da görülmemiş hücre varsa ileri hız sıfır.
5. **Dünya kuralları:** konum kestirimi için dikey özellik (ağaç, kaya) bulunmalı; çarpışma yüzeyleri (mesh) köşe normalleri içermeli; düzlük gibi yapılar birleşim çizgisi az, büyük kutulardan kurulmalı.

Consequences:
- R6 haritası ve konum zinciri değişti. Bu yüzden düz alan tam kabul koşusu yeniden yapılır. `sim-v0.1` adayı (`c78ba95`) bu değişikliklerden önceki kod olarak kalır.
- Eğimli arazide z EKF'den gelir. Uzun yokuşlarda tahmini yükseklik, eğim hatasıyla orantılı yavaş kayar (ölçülmedi; R16 eğim parkuru ölçecek).
- Gerçek araçta IMU kalitesi roll/pitch/z için belirleyici olur (H hattı).

## 2026-11-24 — R16 Zorlu Arazi Kapsamı: Dağlık/Taşlık Eğim, Merdiven, Negatif Engeller (simülasyon önce)

Status: Accepted (Oğuzhan Elmas, 2026-11-24: "Gerçek arazide bir eğime girip çıkması isteniyor, dağlık taşlık bir arazi. Merdiven isteyen yarışmalar da var ve tankımız çıkabilecek. Şimdi önce bizim dökümanlarımızı buna göre bir güncelle. Sonra adım adım bunu yapıcaz ... Benden onay istemene gerek yok."). ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 bu kararla değişmez.

Context:
- Gerçek kullanım ve yarışma: dağlık, taşlık, eğimli arazi; bazı yarışmalar merdiven ister. Sahip: tank merdiven çıkabilecek (tasarım gereksinimi; ölçülmüş yetenek değil).
- Ölçülen boşluklar (2026-11-24): Gazebo fizik zemini düz (kabartı yalnız görsel); planlayıcı bilinmeyenden geçebiliyor; ileri harekette görülmemiş zemin kapısı yok; uçurum ötesi "bilinmiyor" kalıyor; devrilme bekçisi yok; eğim/basamak değerleri yer tutucu ve merdiveni duvar sayıyor.

Decision:
1. Yeni MVP **R16 "Zorlu arazi: eğim, merdiven, negatif engeller (sim)"**. Gereksinimler RT-1…RT-10 [ROUGH_TERRAIN_AUTONOMY.md](docs/05_autonomy/ROUGH_TERRAIN_AUTONOMY.md)'de, test dünyası [ROUGH_TERRAIN_TEST_WORLD.md](docs/08_simulation_gazebo/ROUGH_TERRAIN_TEST_WORLD.md)'de.
2. Sıra: önce fizik denemesi (EXP_TERRAIN_001: paletli araç gerçek eğim, basamak, merdiven, yükseklik haritası/mesh DART'ta), sonra test dünyası, sonra harita (negatif engel, adım, yön bilgili eğim), `rover_vehicle` ileri harita kapısı ve devrilme bekçisi, Nav2 politikası, merdiven kipi, eğimde tarama. Her dilim kendi deneyi ve 3 tekrar kabulüyle.
3. Mevcut düz `ika_survey_field` regresyon dünyası olarak kalır. Zorlu arazi ayrı dünyadır.
4. Araç sınırları (eğim, yan eğim, devrilme, basamak, merdiven, durma mesafesi, kütle merkezi) mekanik veri gelene kadar **etiketli simülasyon yer tutucusudur**. Gerçek değer gibi sunulmaz. Mekanik ekibe handoff.
5. Negatif engel kuralı: görülmemiş hücrenin tamamı engel yapılmaz; gözlenen aşağı kenara komşu görülmemiş bant ve aşağı adım geçilmez olur; ileri hareket durma bölgesinde görülmemiş/geçilmez zeminde durur.
6. Sahip, R16 dilimleri için ayrıca onay istenmemesini söyledi; plan değişiklikleri günlüğe yazılır. R hattında tek `IN_PROGRESS` kuralı (R13) korunur. R16 dilimleri R12 dilimleri gibi `TODO` durumunda ilerler, kabulü tamamlanınca durum değişir.

Consequences:
- Dünya, harita ve araç kapıları değişeceği için her dilimden sonra düz alan regresyonu (`run_sim_acceptance.sh`) koşulur.
- Simülasyon kanıtı palet-zemin, gevşek toprak ve gerçek durma mesafesini doğrulamaz; fiziksel kapı (H2/H3) kapalı kalır.
- `sim-v0.1` (R12) düz zemin sınırı açıkça yazılarak ayrı karar olarak kalır; zorlu arazi bir sonraki sürümün ana işidir.
- Fake Rover yalnız dış sözleşmeyi taklit eder; arazi fiziği taklit etmesi beklenmez.

## 2026-11-24 — R6/R12 GLIM Açılışı `NAIVE`: Harita Yönü Aracın Başlangıç Yönü (simülasyon)

Status: Accepted (simülasyon; ekip yazdı; **Oğuzhan Elmas onayladı, 2026-11-25**: "3 sn beklemesi olur" — fiziksel açılış talimatı ilk 3 s hareketsiz kalmayı içerir). ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 değişmez; `map` tanımı (`lio_map_bridge`: GLIM dünyası, başlangıç `base_link`'e kaydırılmış) aynı kalır.

Context:
- EXP_SURVEY_006 ek analizi harita çerçevesinin açılışta dünyaya göre 0.0015–0.029 rad dönük kurulduğunu bulmuştu; kaynak açıktı. 2026-11-24'te aynı dönüklük `test_sim_colorized_points` kutu ölçütünü bir koşuda düşürdü.
- EXP_SLAM_004: duran araçta (gerçek açı 0.0000 rad) GLIM `initialization_mode: LOOSE` 7 açılışta −0.032 ile +0.027 rad yön hatası verdi. Hata duruş boyunca sabit, açılıştan açılışa değişken. `NAIVE` 6/6 açılışta ≤ 0.0001 rad.

Decision:
1. `config/glim/config_odometry_cpu.json` `initialization_mode: NAIVE`. GLIM yerçekimini ilk `initialization_window_size` (3 s) boyunca ortalama ivmeden kestirir, yönü başlangıç yönü bırakır.
2. Açılış koşulu: araç ilk 3 s durur. Simülasyonda her açılış böyledir. Fiziksel açılış prosedürü (H hattı) bu koşulu içermelidir; fiziksel doğrulama yoktur.
3. Koruma: `test_sim_colorized_points` duruştaki harita yön hatasını ≤ 0.005 rad ile denetler.

Consequences:
- Harita çerçevesindeki konumlar (poligon, belirti, bölge, `/localization/pose`) artık başlangıç yönüne bağlı; açılış başına rastgele 0.03 rad'a kadar dönüklük (6 m'de ~0.19 m) kalktı.
- Araç hareket halindeyken açılan GLIM yanlış yerçekimi kestirebilir (`LOOSE` bunu tolere ederdi). Hareket halinde yeniden başlatma şimdilik kapsam dışı; gerekirse ayrı karar.
- Harita yönü coğrafi kuzey değildir; coğrafi yön T4'tür.

## 2026-11-24 — R11/R15 Algılama: Model Dağıtımı, Sim İmajında onnxruntime, `detections` Argümanı, R11 İş Bölümü

Status: Accepted (Oğuzhan Elmas, 2026-11-24: "tamam, önerdiğin gibi yapalım"; İlker'in `workspaces/ai_perception/HANDOFF.md` 2026-11-25 ve 2026-11-04 kayıtlarındaki karar soruları). ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 değişmez.

Context:
- `/perception/detections` ve `/perception/lidar/colorized_points` `rover_perception`'da hazır. `rover_bringup` yalnız renklendiriciyi açabiliyordu (`colorized_points:=true`, R15); tespit düğümünü açmıyordu.
- Tespit düğümü torch kullanmaz, yalnız onnxruntime (CPU sağlayıcı) kullanır. onnxruntime yalnız `Dockerfile.ai`'da vardı. Sim imajında cv_bridge ve vision_msgs zaten var (renklendirici orada koşuyor).
- ONNX dosyaları Git'te değil (ince ayarlı model 113 MB > GitHub 100 MB). İlker `ai/tools/fetch_models.sh` yazdı (kart sha256'sıyla doğrular, `--from KLASÖR` ya da GitHub ön sürümü).
- Tespitlerin MQTT `perception/detections` 1.0.0'a çevrilmesi Gateway'in (Rover Core) işi. Şema `source.model_version`/`dataset_version` ister; ROS mesajı bunları taşımaz.

Decision:
1. Model dağıtımı: ONNX dosyaları yalnız bunları taşıyan bir GitHub **pre-release** `ai-models-v1` ile dağıtılır.
   - Etiket, eşleşen model kartlarını içeren bir `develop` commit'indedir.
   - Başlıkta yazılım sürümü olmadığı yazar.
   - `main`'i taşımaz ve terfi sayılmaz (`GIT_WORKFLOW.md`'ye eklendi).
   - Yüklemeyi model sahibi (İlker) yapar.
   - `--from KLASÖR` yolu yedek olarak kalır.
2. Algılama simülasyonda sim imajında koşar: `Dockerfile.sim`'e `onnxruntime==1.23.2` (CPU, `Dockerfile.ai` ile aynı sabit) ve `numpy<2` eklenir; torch eklenmez. Ayrı `ai` servisi eğitim/değerlendirme için kalır. Fake/Gazebo/Physical eşitliği dış sözleşme içindir; Jetson çıkarım imajı ayrı karardır (H3).
3. Başlatma: `sim.launch.py detections:=true|false` (varsayılan false) ve `detections_model:=finetuned|zeroshot`.
   - Düğüm yalnız onnxruntime içe aktarılabiliyorsa ve kartın ONNX dosyası `$IKA_DATA_ROOT` altında varsa başlar.
   - Değilse simülasyon yine açılır ve açılış günlüğü nedenini ve `fetch_models.sh` yolunu yazar.
   - Model tablosu `rover_perception`'ın `detections.launch.py`'sinden okunur (kopyalanmaz).
   - sha256 uyuşmazlığında düğüm kendini durdurur (mevcut).
4. R11 iş bölümü (Gateway sahipliği Rover Core'da):
   - İlker, `vision_msgs/Detection2DArray` → `perception/detections` verisi için saf bir çeviri fonksiyonunu ve birim testlerini kendi dalında `rover_gateway`'e PR olarak yazar. Referans `ai/samples/ground_station_v0.1/detections.jsonl` (131 örnek); Oğuzhan inceler.
   - Gateway'e bağlama (abonelik, hız sınırı, etkinlik kuralları) ve Gazebo uçtan uca testi Rover Core'dadır.
   - `source.model_version`/`dataset_version`/`model_sha256`, `/perception_detector`'ın salt-okunur parametrelerinden okunur (İlker'in 2026-11-04 önerisi; sözleşme değişmez). Gateway bu değerleri sabit kodlamaz.
5. Kapsam dışı: tespitlere 3B konum/mesafe (İlker I10) ayrı ADR ister; R11 temel eşlemesinden sonra.

Consequences:
- Sim imajı yeniden derlenmelidir (son katman). Eski imajda `detections:=true` açık bir "onnxruntime yok" mesajıyla atlanır.
- Simülasyon CPU'su tespitle paylaşılır; `detections:=true` açıkken RTF ve tespit hızı R11 kabulünde ölçülür.
- onnxruntime sürümü iki imajda aynı tutulur; birinde değişirse diğeri de aynı görevde değişir.
- Ön sürüm sayfası "release" gibi göründüğü için adlandırma ve açıklama kuralı (madde 1) zorunludur.

## 2026-11-24 — R12 Düşük Batarya Politikası: Uyarıda Yeni Tarama Reddi, Kritikte Kendi İzinden Dönüş (simülasyon)

Status: Accepted (Oğuzhan Elmas, 2026-11-24: "C, ama A daki uyarı da olsun"; ayrıntılı tasarıma "tamamdır hadi devam et"). Önce seçenekler olarak "Proposed" yazıldı; karar aşağıda. ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 değişmez. `survey-policy-v0.1` sürümü aynı kalır; yalnız `battery` simülasyon yer tutucuları eklenir.

Context:
- MVP R12 kapsamı "low battery (sim)" ister. Bugün `rover_vehicle` simde `config/simulation/vehicle_model.yaml` `battery.percentage` sabitini (100) yayınlar; boşalma modeli yok. Gateway ve Fake Rover %20 altında yalnız `LOW_BATTERY` bayrağı ve `health: warning` gönderir; hiçbir görev eylemi yok. Fake Rover sürüşte bataryayı azaltır, Gazebo azaltmaz (eşitlik açığı).
- Gerçek paket/BMS kimliği, kapasite ve eşikler TBD (Nisa'nın elektrik kabulü). Simde seçilecek her eşik yalnız yer tutucudur.
- Sözleşmede hazır olan: `command/return_home` şemasının `reason` listesinde `low_battery` zaten var (`operator_request`, `mission_complete`, `low_battery`, `safety_request`); Gateway'in eve dönüşü Nav2 ile `home_xy`'ye gider (EXP_GCS_002). Operatörün düşük bataryada eve dön demesi bugün de mümkündür; açık olan aracın kendi tepkisidir.
- Mayın farkındalığı: aracın kendiliğinden eve dönmesi, rota taranmamış zeminden geçerse yeni risk açar. R14'te tarama zaten "kendi izinden geri çekilme" ile yalnız gidilmiş zeminde geri gider.

Options:
- A. Yalnız bildirim (bugünkü davranış): bayrak ve uyarı; operatör karar verir. En az kod; ama batarya biterken tarama sürer.
- B. Uyarı + yeni görev reddi: uyarı eşiğinin altında yeni `survey_area`/`navigate` reddedilir (`failed`, gerekçe "battery low"); süren görev devam eder. Kritik eşikte araç yerinde durur, tarama gerekçeli `partial` biter.
- C. B + kritik eşikte kendi izinden geri çekilme: tarama `partial` biter, araç yalnız gidilmiş izden başlangıca döner; iz bulunamazsa yerinde durur. Daha fazla kod ve test; ama operatör aracı alana yürümeden geri alır.

Önerilen (seçenekler yazılırken): B. Sahip C'yi ve A'nın uyarısını seçti.

Decision (C + A'nın uyarısı):
- Eşikler `rover_survey/config/survey_simulation.yaml` `battery` bölümünde, yalnız simülasyon yer tutucusu: `warning_pct` 20 (Gateway `LOW_BATTERY` bayrağıyla aynı), `critical_pct` 10. Kaynak `/vehicle/battery` (`percentage`; bilinmiyor ya da paket yoksa eylem yok).
- Uyarı (A): Gateway bayrağı ve `health: warning` sürer. Süren tarama devam eder, tarama düğümü bir kez günlüğe yazar. Yeni tarama reddedilir: tarama düğümü `failed` / `BATTERY_LOW` ile bitirir, ayrıntıda "new survey refused". Git ve eve dön serbesttir.
- Kritik (C):
  - Süren hedef iptal edilir, dedektör beklemesi de kesilir.
  - Araç bu taramada kaydedilen kendi yolunu (0.25 m aralıklı iz) tersten, Nav2 path follower (`FollowPath`, genel hedef denetleyicisi) ile taramanın başladığı noktaya izler. Gövdenin hiç olmadığı zemine girmez; iz yoksa yerinde bekler.
  - Tarama `partial` / `PARTIAL_UNSCANNED_OR_UNREACHABLE` biter; ayrıntıda "battery critical", geri dönüşün uzunluğu, sonucu ve başlangıca kalan mesafe.
  - Araç eve kendiliğinden gitmez; o operatörün `return_home` (`reason: low_battery`) kararıdır.
- Test kancası: `rover_vehicle` `battery_percentage` çalışma zamanı parametresi (0–100 denetimli). Boşalma modeli yok; gerçek değerler uydurulmaz.
- Gateway: tarama düğümünün kendi koduyla biten taramada `error_code` o kod olur (ör. `BATTERY_LOW`); önceden hep `SURVEY_FAILED` idi.
- Aynı görevde bulunan kusur da düzeltildi (EXP_SURVEY_008 b1): okumalar yalnız tarama koşarken kanıt sayılır. Reddedilen tarama 0.08 m² kaydediyordu; biten taramanın ızgarası sonraki sürüşlerde büyüyordu (sonuç ve harita arşiviyle çelişki).

Consequences:
- R12 madde 1'in "low battery" parçası EXP_SURVEY_008 ile kapanır.
- Hiçbir gerekçe metni zemini "güvenli / temiz" saymaz; yarım kalan alan `partial` ve bilinmeyen olarak raporlanır.
- Fake Rover eşitliği Zeynep'e devredildi (Fake Rover bataryayı azaltıyor ama tepki vermiyor).
- Gerçek paket/BMS ile eşikler ve tüketim Nisa'nın elektrik kabulüyle yeniden belirlenir.

## 2026-11-23 — R12 Sensör Kaybı: Simülasyon LiDAR Arıza Kapısı ve Dedektör Sessizliği Bekçisi (simülasyon)

Status: Accepted (Oğuzhan Elmas: "Ben gelene kadar durma ... test sonuçlarına göre projeyi revize edip en iyi duruma getir ... Benim onayımı almana gerek yok"; MVP R12 "sensor/detector loss"). ROS 1.4.0, MQTT 1.1.0 ve payload 1.0.0 değişmez. `survey-policy-v0.1` sürümü aynı kalır; yalnız `detector_watch.silence_s` simülasyon yer tutucusu eklenir. Varsayılan kanonik simülasyonun LiDAR yolu değişmez.

Context:
- LiDAR kesilince bütün tüketiciler aynı anda etkilenir: GLIM, harita projeksiyonu, seviye tarama ve Nav2, `rover_vehicle` tazelik kilidi. Bunu simde gerçekçi biçimde üretecek bir kanca yoktu; köprü LiDAR'ı doğrudan sözleşme konusuna yayınlıyordu.
- Kod incelemesi: tarama düğümünün dedektör bekçisi (EXP_SURVEY_004) yalnız son `fail_streak` örneğin geçersiz olmasına bakıyordu. Okuma hiç gelmezse (sürücü/kablo arızası) geçersiz örnek de gelmez, bekçi tetiklenmez. Araç kanıtsız zeminde sürmeye devam ederdi; eski geçerli okumalar da "toparlandı" sayılabilirdi.

Decision:
- `rover_simulation/sim_sensor_fault_gate.py`: yalnız `lidar_fault_gate:=true` (varsayılan false) ile başlar. Köprü LiDAR'ı o zaman özel `/sim/sensors/lidar/points_raw` adına yayınlar. Kapı serileştirilmiş baytları değiştirmeden `/sensors/lidar/points`'e (sözleşme `sensor_stream` QoS) aktarır. Çalışma zamanı parametresi `suspend` açıkken aktarmaz. `/sim/*` simülasyona özel ad alanıdır; fiziksel sürücüde karşılığı yoktur.
- `rover_survey`: bir taramada `detector_watch.silence_s` (1.0 s sim) boyunca okuma gelmezse dedektör "başarısız" sayılır, mevcut bekleme kuralı uygulanır. Sessizlik başlayınca önceki geçerli okumalar silinir; toparlanma `recover_streak` yeni geçerli okuma ister. Ayrıntı ve günlük "no detector readings (detector silent)" der.
- Sentetik dedektöre test kancası `force_silent` eklenir (okuma yok, durum `ERROR`).
- LiDAR kaybında tarama gerekçesi "map pose not current (localization lost)" olarak kalır. Kök neden (LiDAR) Gateway `telemetry/status` `LIDAR_STALE` bayrağında görünür; tarama düğümü LiDAR'a bağlanmaz.

Consequences:
- Testler: `rover_simulation/test/test_sim_sensor_fault_gate.py`, `test_synthetic_detector.py` (sessizlik), `rover_survey/test/test_detector_watch.py`; Gazebo `test_sim_survey_lidar.py` (EXP_SURVEY_006) ve `test_sim_survey_detector_silence.py` (EXP_SURVEY_007); regresyon EXP_SURVEY_001/003/004/005, EXP_HAZARD_001.
- Fake Rover (Zeynep) bu bekçiyi kullanmaz; eşitlik notu handoff'ta.
- Açık: fiziksel dedektör hızı ve sessizlik eşiği (TBD); kamera kaybı (tarama kamerayı kullanmıyor, yalnız R15 renkli bulut etkilenir); tarama dışı navigasyonda sensör kaybı tepkisi `rover_vehicle` kilidiyle sınırlı.

## 2026-11-23 — R12 Lokalizasyon Kaybı: Kanıt Geçerliliği Son Kabul Edilen GLIM Düzeltmesine Bağlı (simülasyon)

Status: Accepted (Oğuzhan Elmas: "Ben gelene kadar durma ... test sonuçlarına göre projeyi revize edip en iyi duruma getir ... Benim onayımı almana gerek yok"; MVP R12 "localization loss"). ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 ve `survey-policy-v0.1` (değerler, sürüm) değişmez; `map → odom` sahipliği ve yayın biçimi değişmez.

Context:
- `lio_map_bridge` son kabul edilen düzeltmeyi `map → odom` olarak 20 Hz'de güncel damgayla yayınlar. GLIM sussa da TF taze görünür ve EKF `odom → base_link` sürekliliği korunur (R6 tasarımı).
- `rover_survey` örneğin harita konumunu "map → odom `map_odom_max_age_s`'tan eskiyse geçersiz" diye denetliyordu. Politika yorumu bu değerin "GLIM taramayı işledikten sonraki map → odom" yaşı olduğunu söylüyor. Yeniden damgalama yüzünden denetim hiç tetiklenemiyordu (kod incelemesi). Sonuç: GLIM kaybında araç kayan odometriyle "geçerli" kanıt toplamaya devam ederdi.
- Kanonik belge konum belirsizliği olan alanı `degraded_scan` sayar.
- Ön ölçüm: normal sürüşte örnek ile son düzeltme arası fark en çok 0.20 s sim.

Decision:
- `rover_survey` `/localization/pose`'u (yalnız kabul edilen düzeltmede, GLIM damgasıyla yayınlanır) dinler. Örnek damgası son düzeltmeden `map_odom_max_age_s`'tan daha yeniyse örnek geçersizdir: neden `localization not current`, ızgaraya yazılmaz. Mevcut bekleme kuralı (son `fail_streak` örnek geçersizse yerinde dur, `recover_streak` geçerli örnekle sür, `wait_s` sonunda gerekçeli `partial`) aynen uygulanır. Ayrıntı "map pose not current (localization lost)" der.
- `lio_map_bridge`'e test kancası `suspend_corrections` eklenir (varsayılan false, çalışma zamanı parametresi; GLIM pozlarını bırakır). `map → odom` yayını ve reddetme mantığı değişmez.
- Nav2 tutulan `map → odom` ile çalışmayı sürdürür. Aracı tarama düğümünün beklemesi durdurur (yalnız tarama sırasında). Tarama dışı Nav2 görevleri için lokalizasyon kaybı tepkisi ayrı iştir (açık).

Consequences:
- Testler: `rover_survey/test/test_coverage.py` (yeni geçersizlik nedeni); Gazebo `rover_bringup/test/test_sim_survey_localization.py` (EXP_SURVEY_005: pencere içinde bekleme + `completed`; sürekli kayıpta gerekçeli `partial`); regresyon EXP_SURVEY_001/003/004, EXP_HAZARD_001.
- Gateway zaten `/localization/pose` 3 s eskiyse `telemetry/status`'a `LOCALIZATION_STALE` yazar; değişmedi.
- Açık: tarama dışı navigasyonda lokalizasyon kaybı tepkisi; GLIM'in sıçrama/bozulma biçimleri (reddetme kapısı ayrı ölçülmeli); gerçek eşik fiziksel GLIM ölçümüyle belirlenecek (TBD).

## 2026-11-23 — R12 Gateway: Retained Görev Durumunun Tazeliği ve Broker Yeniden Bağlanması (simülasyon)

Status: Accepted (Oğuzhan Elmas: "Ben gelene kadar durma, testler yap projeyi ilerlet ... Benim onayımı almana gerek yok"; MVP R12 kapsamı "MQTT reconnect"). MQTT 1.1.0, payload 1.0.0 değişmez (konular, retain bayrakları ve `stale_after_seconds` aynı; yalnız üreticinin gönderme sıklığı).

Context:
- Sözleşme tüketici kuralı `reject_stale_retained_state`: Ground Station backend'i (`gs_backend/state.py`) `stale_after_seconds`'tan eski retained mesajı reddeder (görev konuları 30 s). ROS Gateway `navigation/survey_route`'u yalnız rota değişince, bitmiş görevin `mission/status` ve `mission/survey_status`'unu hiç yeniden göndermiyordu. Sonradan bağlanan arayüz rotayı ve sonucu "bayat" diye atabiliyordu. Fake Rover rotayı zaten 10 s'de bir gönderiyor (`ROUTE_PERIOD_S`).
- Kalıcılıksız bir broker yeniden başlayınca retained mesajlar kaybolur. Gateway bağlantı dönünce yalnız `telemetry/status`'u hemen, etkin görevin durumunu 2 s'de bir yeniden gönderiyordu; tarama durumu, rota ve anomali listesi ancak değişince geliyordu.
- paho yeniden bağlanma beklemesini 120 s'ye kadar ikiye katlar: uzun bir kesintiden sonra Gateway, broker geri geldikten sonra dakikalarca uzak kalabilir.
- `perception/ground_anomalies` sözleşmede retained değildir; tarama ortasında bağlanan bir arayüz liste değişene kadar belirtileri görmüyordu.

Decision:
- Gateway **son görevin** retained durumunu (`mission/status`, `mission/survey_status`, `navigation/survey_route`) `retained_refresh_s` (varsayılan 10 s) içinde yeniden gönderir. Görev bitmiş olsa da bu sürer, yeni bir görev başlayana kadar. Parametre, bu konuların en kısa `stale_after_seconds` değerinden küçük olmalıdır; değilse düğüm başlamaz. Reddedilen bir komutun durumu bir kez gider; retained konu en geç bir yenileme süresinde güncel göreve döner.
- MQTT bağlantısı (yeniden) kurulunca bu üç konu ve etkin taramanın güncel anomali listesi hemen yeniden gönderilir.
- Etkin tarama sırasında anomali listesi değişmese de her yenileme süresinde yeniden gönderilir. Saniyede en çok bir mesaj kuralı açık bir zaman denetimiyle korunur. Liste yalnız etkin tarama sırasında gönderilir ve retained değildir.
- paho yeniden bağlanma beklemesi en çok 5 s (`reconnect_delay_set(1, 5)`).

Consequences:
- Testler: `rover_gateway/test/test_commands.py` (tazelik, reddedilen komut, yeni görev, yeniden bağlanma, anomali yinelemesi, parametre sınırı; 39 test 3 tekrar). Gazebo: `rover_bringup/test/test_sim_gateway_reconnect.py` (EXP_GATEWAY_002, tarama ortasında 20 s broker kesintisi, host'ta kesinti düzeneği gerekir).
- Trafik: görev başına 10 s'de bir 2–3 retained mesaj, tarama sırasında 10 s'de bir anomali listesi. Ham veri yok.
- Fake Rover eşitliği: Fake Rover rotayı 10 s'de bir yeniliyor. Bitmiş görevin tazelenmesi ve anomali listesinin yinelenmesi yok; Zeynep'e bilgi verildi (`_shared/HANDOFF.md`).
- Açık: gerçek broker kalıcılığı, kimlik doğrulama/TLS (dağıtım ayarı, TBD); gerçek ağ kopmaları (Wi-Fi/LTE) ölçülmedi.

## 2026-11-23 — R15 Renkli Bulut Kanonik Simülasyon Açılışında (simülasyon)

Status: Accepted (Oğuzhan Elmas: "Ben gelene kadar durma, testler yap projeyi ilerlet ... Benim onayımı almana gerek yok"; MVP R15; İlker'in 2026-11-25 handoff'undaki (b) sorusunun yalnız renklendirici kısmı). ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 değişmez; `rover_perception` kodu ve ayarı değişmedi.

Context:
- `/perception/lidar/colorized_points` (ROS 1.3.0'dan beri sözleşmede) kanonik simde yayınlanmıyordu: `rover_bringup` `rover_perception`'ı başlatmıyordu (İlker'in handoff'u).
- Renklendirici ONNX gerektirmez; tespit düğümü gerektirir ve `onnxruntime` yalnız `Dockerfile.ai`'da (konteyner ve model dağıtımı Oğuzhan'ın ayrı kararı).
- EXP_COLOR_001 deneme 1: belgelenmiş `colcon build --symlink-install` ile renklendirici `rover_perception` modülünü bulamadı (betik sembolik bağı `src/.../scripts`'e çözülür; modül betiğin kurulu dizininde).

Decision:
- `sim.launch.py colorized_points:=true` (varsayılan `false`, ~150 ms/tarama CPU) `rover_perception/launch/colorized_points.launch.py`'yi `use_sim_time` ile dahil eder.
- Dahil etme kapsamlı bir `GroupAction` içindedir ve yalnız onun için `PYTHONPATH`'in başına `<rover_perception kurulumu>/lib/rover_perception` eklenir; diğer düğümlerin ortamı değişmez. Paket içe aktarmayı kendisi düzeltince bu satır kaldırılır.
- Tespit düğümü bu argümana dahil değildir.

Consequences:
- Test: `rover_bringup/test/test_sim_colorized_points.py` (EXP_COLOR_001 3/3: tek yayıncı, BEST_EFFORT, `map`, alanlar, damga eşleşmesi 1.000, görüş alanı, `obstacle_box_large` geometrisi ve rengi durma ve dönüşte).
- Handoff İlker: kalıcı içe aktarma düzeltmesi (`_shared/HANDOFF.md`).
- Açık: tespit düğümünün açılışı ve model dağıtımı (Oğuzhan kararı (a)/(c)); Zeynep'in 3B katman tüketimi (R15 madde 3).

## 2026-11-23 — R9 Gateway Tarama Köprüsü: Zemin Anomalileri MQTT'de (simülasyon)

Status: Accepted (Oğuzhan Elmas: "Ben gelene kadar durma, testler yap projeyi ilerlet ... Benim onayımı almana gerek yok"; MVP R9 kapsamı). ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 değişmez; `perception/ground_anomalies` konusu ve şeması sözleşmede zaten vardı.

Context:
- R9 kapsamı: survey durumu, aday rota ve zemin anomalilerinin Ground Station'a sözleşmeyle aktarılması. Durum ve rota R13 dilim 1'de köprülenmişti; anomaliler yalnız ROS'ta kalıyordu.
- Şema `mission_id` zorunlu tutar; sözleşme konuyu retained değil (`retain: false`) tanımlar. Ham dedektör paketleri MQTT'ye gitmez.

Decision:
- `rover_gateway` `/perception/ground_anomalies`'i yalnız etkin bir tarama görevi sırasında, o görevin kimliğiyle `perception/ground_anomalies`'e çevirir; her mesaj tam güncel listedir, yalnız değiştiğinde ve en çok saniyede bir gönderilir (en yeni liste kazanır), üretici tarafında şemayla denetlenir. Gözlemi olmayan ya da dedektör kimliği olmayan kayıtlar atlanır; sınıf her zaman `suspected_hazard`.
- Görev dışındaki anomaliler gönderilmez (kimliksiz mesaj şemayı bozar); görev bitince akış durur.

Consequences:
- Testler: `rover_gateway/test/test_commands.py` (dönüşüm, sahte SurveyArea sunucusuyla köprü, komut örnekleri ve zorunlu negatif vakalar); Gazebo + Gateway + broker `rover_bringup/test/test_sim_gateway_survey.py` (EXP_GATEWAY_001 3/3: geçersiz 0, tek `accepted`, `completed`, anomali hatası 0.13–0.17 m, ≥ 0.97 s aralık, sonradan bağlanana anomali gitmez). Test broker gerektirir (`MQTT_HOST/PORT`); broker yoksa açık bir "no MQTT broker" hatasıyla düşer (sessizce atlanmaz).
- Açık (R12): broker yeniden başlarsa retained durum kaybolur ve Gateway bağlantı dönünce son durumu kendiliğinden yeniden göndermez; gerçek broker kimlik/TLS ayarı.

## 2026-11-23 — R14 Bölge Tepkisi: Büyüme Toleransı, Şişirilmiş Keep-out Maskesi, Kendi İzinden Geri Çekilme (simülasyon)

Status: Accepted (Oğuzhan Elmas: "Ben gelene kadar durma, testler yap ... test sonuçlarına göre projeyi revize edip en iyi duruma getir"; EXP_SURVEY_003 R14 regresyonu). ROS 1.4.0, MQTT 1.1.0, payload 1.0.0, `survey-policy-v0.1` ve `hazard-policy-v0.1` bölge kuralları değişmez; yalnız Nav2'ye giden özel maske (`/rover_hazard/keepout_mask`) ve taramanın iç tepkisi değişir.

Context:
- EXP_SURVEY_003 R14 regresyonu deneme 1: bölge her yeni gözlemde birkaç cm büyüdü, her güncelleme hedefi iptal etti; büyük kutu `partial` %21 (7 `hazard_replan`).
- Deneme 2: Nav2 Humble'da filtreler katmanlardan sonra uygulanır (`layered_costmap`), KeepoutFilter çıktısı şişirilmez; planlayıcı gövde merkezini bölge kenarına sürdü, keep-out içinde gövde 0.44 m².
- Deneme 3: bölge, aracın arkasında yalnız taranmamış yaklaşma zemini varken çıktı ("hold"); sonda sonrası geri çekilme "taranmış zemin yok" diye 1.95 → 1.05 / 0.05 m kısaldı ve araç dönemeyeceği noktada sıkıştı. Gövdenin kendi geldiği iz, yeni bir zemine çıkmadan geri dönülebilecek tek yoldu.
- Araştırma: olay tetiklemeli yeniden planlamada histerezis/bekleme (arXiv 2610.09302); Nav2 KeepoutFilter belgesi (docs.nav2.org, maske değerleri). Kendi izinden geri dönüş bu projenin kanonik madde 3 yorumudur; dış kaynakla doğrulanmadı.

Decision:
- **Yeniden planlama toleransı** (`keepout.replan_growth_m` 0.10 m): bölge listesi değişince her zaman kaydedilir ve ölçülür; izlenen hedef yalnız yeni bir bölge ya da son yeniden planlamadaki çokgenlerin dışına > 0.10 m büyüme varsa iptal edilir.
- **Maske şişirmesi** (`rover_hazard`, `mask.footprint_padding_m` = Nav2 global `footprint_padding` 0.10, `mask.ring_min_value` 50): bölgeye uzaklığı ≤ iç yarıçap (0.386 + 0.10) olan hücreler 100 (ölümcül), çevrel yarıçapa (0.873 + 0.10) kadar 99 → 50 doğrusal, başka yer -1. Ölçüler `sandbox_dimensions.yaml` ayak izinden; dolgu eşitliği birim testle bağlı. Tarama bu şişirilmiş bandı arazi engeli saymaz (bölgeleri kendisi ayak izi + payla planlar).
- **Bölgeden çıkış** (`coverage.zone_escape`): en kısa düz hareket; geri yalnız geçerli taranmış zemine ya da gövdenin bu görevdeki kendi izine, ileri yalnız dedektör geçerli örnek verirken (dedektör önde tarar) ve arazi engeline pay bırakarak; iki yönde de ayak izi + pay hiçbir adımda başlangıçtakinden fazla bölgeye değmez; eşitlikte geri. Hiçbiri yoksa Nav2'ye bırakılır ("held").
- **Kendi izinden geri çekilme** (`EvidenceGrid.body_track`, `reverse_allowed`): geri gitmede yeni kaplanan hücre ya geçerli taranmış ya da gövdenin bu görevde zaten üstünde olduğu hücre olmalı; belirti ya da bölge hücresi asla. Kanonik madde 3'ün simülasyon yorumu (sahip incelemesi açık, madde 3'e not düşüldü): iz, aracın zaten bulunduğu zemindir; taranmış sayılmaz. Kalan risk: lokalizasyon hatasıyla izden sapma ve ilk geçişte tepki vermeyen düzenekler. Sonda öncesi `scanned_behind` kontrolü değişmez (yalnız taranmış).
- **Sonda sırası** (`coverage.order_probes`): boşluk turu sonda kümesi değişmez; sıra, tahmini geçiş süresine (mesafe / 0.3 m/s + dönüş / 0.6 rad/s, sim Nav2 ayarlarından) göre en yakın-önce ve 2-opt ile kurulur. Kapsam sıraya bağlı değildir (dönüş kontrolleri tur öncesi taranmış zemine ve sondanın kendi izine bakar).
- **Şerit yeniden denemesi**: bölge, şerit hiç sürülmeden çıktıysa şerit en yeni haritayla bir kez yeniden kurulur; `lane_blocked` olunca tanı dökümü yazılır.
- **Kanonik madde 7 uygulaması** (`coverage.plan_probes(terrain_fn=...)`, `EvidenceGrid.zone_blocked`): hiçbir sondanın ulaşamadığı boşluk hücresi bir kez de bölgeler yok sayılarak (yalnız arazi) denenir; o zaman ulaşılabiliyorsa "yalnız şüpheli bölgeden geçerek ulaşılabilir" sayılır: girilmez, erişilemez alanda raporlanır (`only through keep-out` m²) ve tarama gerekçesiyle `partial` biter. Arazi yüzünden hiçbir ayak izi-temiz pozun ulaşamadığı zemin önceki gibi "beyond detector reach"tir ve tek başına `partial` yapmaz (dilim 2b). Önceden bölge de arazi gibi sayılıyordu ve bölge arkasındaki zemin `completed` içinde kalıyordu: madde 7 ile çelişki. Her turda yeniden değerlendirilir. Sınıflandırma; aracın hareketi değişmez. `test_sim_survey` engelli alan ölçütü koşudan önce revize edildi: `completed`, ya da tek nedeni bu zemin olan `partial` (route-unreachable 0, bölge var, gerekçe ayrıntıda).
- **Kabul r14k (3 tekrar) sonrası revizyon** (kabul geçmedi; nedenler EXP_SURVEY_003 R14 bölümünde):
  - *Geri çıkıştan önce hatta dönüş* (`coverage.back_out_plan`, `EvidenceGrid.spin_allowed`): kapalı döngü sonda hattından birkaç derece sapık biterse (hassas denetleyici yön toleransı 0.3 rad), düz geri çıkış taranmış şeritten çıkıyor ve kısaltılıyordu. r14k1'de 10° sapma, büyük kutunun 1 m yanında 1.94 → 0.94 m kısaltma getirdi. Araç orada dönemedi (dolgulu dönüş yarıçapı ≈ 1.0 m kutu kenarına değdi; RPP "collision ahead"), ardından 6 sonda başarısız oldu ve `partial` %97.1. Şimdi geri çıkış kısalacaksa ve sapma ≤ 0.35 rad ise önce yerinde dönülerek sonda hattına hizalanır. Koşul: dönüşün süpürdüğü yeni hücreler geri çıkış kuralını sağlamalı (taranmış ya da kendi iz; belirti/bölge asla; kanonik madde 3: pivot yalnız süpürdüğü zemin geçerli taranmışsa). Ayrıca geri çıkış en az 0.2 m uzamalı. Sonra kalan geri çıkış yeniden hesaplanır. Çevrimdışı r14k1 tekrarı: 0.84 → 1.94 m.
  - *Bölge payından çıkarken yaklaşma zemini* (`reverse_allowed(approach_ground=True)`, yalnız `escape_zones`): poligon dışındaki zeminde (ızgara dolgusunun dışı dahil) geri gidilebilir. Bu, R13 dilim 2d yorumundaki yaklaşma/geçiş zeminidir; araç Nav2 geçişinde zaten oradan geçer. Bölge ya da belirti hücresi asla; ayak izi + pay hiçbir adımda bölgeye daha fazla değmez (önceki gibi). r14k1'de bölge, poligon dışındaki bir sonda yaklaşma pozunda dönerken dedektörün önünde çıktı. Arkada yalnız taranmamış yaklaşma zemini vardı (ızgara kenarı); araç "held" kaldı, Nav2 kurtarmaları onu 90 s sonra kör geri çekti ve keep-out içinde gövde 0.36 m² oldu. Çevrimdışı tekrar: geri 0.9–1.0 m. Sahip incelemesi açık (kanonik madde 3 notu).
  - *Kesilen boşluk turu yenilenir*: bölge güncellemesiyle kesilen tur, `holes.max_rounds` sayımına girmez (`rounds + 1`, en çok `keepout.extra_hole_rounds` fazla). Önceki kod yalnız son turda ekliyordu, yapılandırma yorumuyla çelişiyordu. r14k1'de iki kesinti, 14 sonda için tek tur bıraktı.
  - Bölge-engelli alan 2 ondalıkla yazılır: tek hücre (0.04 m²) "0.0" görünüyordu ve r14k2'de test yanlış dala girdi.
  - `test_sim_hazard` madde 7'yi izler (`test_sim_survey` ile aynı kural). ADR revizyonu bu testi atlamıştı; r14k'de 3/3 0.1 m² bölge-engelli ile `partial` bitti. Diğer eşikler değişmedi.
- **Kabul r14m (3 tekrar) sonrası revizyon** (kabul geçmedi: r14m3 küçük kutu %95.2, r14m3 hazard 5 dakika takılma; EXP_SURVEY_003, EXP_HAZARD_001 deneme 6):
  - *Sonda planlanan çizgide sürülür* (`coverage.onto_line`, `run_probe(line, ...)`): sonda önceden Nav2 hedefinin bittiği pozdan aracın kendi yönünde sürülüyor ve bu çizgiyle denetleniyordu. Engel kenarı boyunca sıfır payla planlanmış bir sonda (planlayıcı en derin ucu seçer), 0.1 m yanal ya da 3° sapmayla her turda 3.50 → 2.20 m kısaldı; aynı 7 hücre üç turda da bilinmeyen kaldı. Şimdi aracın çizgiye izdüşümünden başlayan yol planlanan çizgi üzerindedir. Ön denetim de o çizgiyle yapılır; uç ve geri çıkış hedefi değişmez. 0.25 m'den fazla yanal sapmada eski davranış (bulunduğu yerden) uyarıyla sürer. Fiziksel gövde payı denetleyici izleme hatası kadar azalır (Nav2 dolgusu 0.1 m ile sınırlı; politika payı 0.25 + adım 0.1).
  - *Dönüş noktası denetimi* (`drive_to(guard_turn=True)`, `watch` → `map_replan`): şerit başı/sonu ve sonda yaklaşma hedeflerinin dönüş diski (`turn_radius_for`, planlamadakiyle aynı) sürüş sırasında saniyede bir yeni haritayla denetlenir. Diske engel ya da bölge girerse hedef bırakılır. Denetim diski planlayıcıların diskinden bir örnekleme adımı (0.1 m) küçüktür (1.22 m; Nav2'nin gerektirdiği 0.996 + 0.1 m'nin üstünde): planlanmış her poz ondan geçer (birim testi), böylece disk gönderilmeden önce de dolu ise hedef hiç gönderilmeden `map_replan` olur. İlk sürüm diski yalnız gönderimde boşsa denetliyordu; r14n1'de kutu şerit başı ile şerit sonu hedefleri arasında haritaya girdi ve denetim hiç devreye girmedi (zincir durduruldu). r14m3 hazard'da şerit 1 ucu kutu haritaya girmeden planlanmıştı (köşeye 1.17 m < 1.32 m disk). Sürüşte denetlenmediği için RPP 5 dakika "collision ahead" verdi.
  - *Şerit sürdürme* (`coverage.resume_on_lane`, `resume_lane`): şerit sonu `map_replan` olursa şerit yeni haritayla yeniden bölünür ve aracın üstünde bulunduğu parça seçilir. Uç ilerideyse oraya, gerideyse araç az önce dedektörün taradığı izinden düz geri gider (`reverse_allowed`, kanonik madde 3). Kalan parçalar sürülür; şerit başına en çok 3 kez. Şerit başına giderken `map_replan`: şerit sürülmemişse bir kez yeniden bölünür. Sonda yaklaşmasında `map_replan`: hücreler erişilemez sayılmaz, son turdaysa bir tur eklenir.
  - *Boşluk turunda dedektör beklemesi*: tur başında dedektör kullanılabilir görünmezse (az ya da geçersiz okuma) önce hedeflerdeki gibi beklenir (`detector_wait`); yalnız düzelmezse tur durur ve tarama gerekçeli `partial` biter. r14p1'de bütün şerit parçaları engelliydi, tur başladığında tamponda 5'ten az okuma vardı ve sütun taraması 5 s'de durdu.
  - *Tek harita anlık görüntüsü* (`planning_maps`, `terrain_snapshot`): madde 7'nin bölgeli/bölgesiz sonda karşılaştırması aynı maliyet haritası kopyasıyla yapılır (harita başka iş parçacığında gelir). Global maliyet haritası büyüyünce görülmüş engel hücreleri yeni ızgaraya taşınır (`coverage.regrid_mask`; önce sıfırlanıyordu). r14m sütun alanındaki 0.04 m² bölge-engelli gerçekti: inert_04 yanında bölge doğmuştu, çevrimdışı bölgesiz planda o hücrelere sonda açılıyor.

Consequences:
- Birim: `rover_survey` 71 (büyüme ölçümü, ileri kaçış, geriye derinleşmeme, iz üzerinden geri, belirti/bölge hücresine asla, sonda sırası, madde 7 duvar boşluğundaki bölge, hatta dönüş, dönüş süpürmesi, yaklaşma zemininden çıkış, şerit sürdürme, sonda çizgisi, maliyet haritası taşıma, planlanan her dönüş pozunun denetim diskinden geçmesi), `rover_hazard` 10 (yarıçaplar + dolgu eşitliği, maske halkası).
- Keep-out içinde gövde ölçüsü engelli taramalarda da kabul ölçütüdür (`test_sim_survey.py`).
- Kendi izinden geri gitme, tarama dışı yaklaşma zemininde (poligon dışı) de geçerlidir; bu zemin doğrulanmamıştır ama araç zaten oradan geçmiştir. Fiziksel sahada iz doğruluğu (lokalizasyon hatası) TBD; sim yalnız.
- Gazebo kabulü (`c42f082`, r14q1–3, eşikler kabul 1 ile aynı): **9/9 geçti**. EXP_SURVEY_003 engelli alanlar 3/3 (büyük kutu 1775–1997 s, bir tekrar madde 7 `partial`; sütun ve küçük kutu `completed`; keep-out içinde gövde 0.00, route-unreachable 0, geçerli / ulaşılabilir ≥ 0.991), EXP_HAZARD_001 deneme 7 3/3 (610–643 s, taranmamışta gövde ≤ 0.20 m²), EXP_SURVEY_004 3/3. Ayrıntı EXP_SURVEY_003 R14 regresyonu, EXP_HAZARD_001 ve EXP_SURVEY_004 kayıtlarında.
- Ayrıntı metninde yeni hedef sonucu `map_replan` görünür (`goals: map_replan N`, `probes: hole_map_replan N`). MQTT/UI tarafında bu metin yalnız serbest metindir; sözleşme değişmez (Zeynep'e not).
- Sahip incelemesi açık: sürdürülen şeridin yeni ucu poligon içindeyse araç o uçta taranmamış hücrelerin üstünde dönebilir (r14p1: 1 hücre). Büyük kutu alanında 2–4. şeritler 1.32 m dönüş diskine sığmadığı için iş çoğunlukla sondalarla yapılır (ortalama 1868 s, sınır 2400 s); dönüş payı küçültülmez (EXP_SURVEY_005 geri çekildi).

## 2026-11-22 — R13 Görev Başına Harita Arşivi (kaydet / geri yükle, simülasyon)

Status: Accepted (Oğuzhan Elmas: "ne yapman gerekiyorsa sırasıyla yap ... bitirene kadar çalış"; R13 kapsamı, R6'dan taşınan madde). ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 değişmez; geri yükleme özel ad alanında (`/rover_map_archive`, R7 `/lidar_self_filter` emsali).

Context:
- R13 kapsamı: haritayı (`/mapping/points` + 2D/2.5D ızgaralar) görev başına sürüm/zaman/frame bilgisiyle kaydetme ve geri yükleme (ADR "R6 Harita Denetimi" bunu R13'e taşıdı). Tarama kanıtı ve tehlike bölgeleri görev bitince kayboluyordu.
- GLIM kendi dökümünü yazıyor ama görev, politika ve kanıt bağlamı yok; yeni oturumun `map` frame'i öncekiyle hizalı değil (başlangıç pozuna bağlı).

Decision:
- `rover_survey.map_archive` (ROS'suz): biçim `ika-mission-map-v1`; dizin `<map_archive_dir>/<görev>/<UTC zamanı>/`; katmanlar `map`, `traversability`, `survey_state` (sıkıştırılmış npz, int8), `points` (float32 xyz), `hazard_zones` (yaml); `manifest.yaml`: görev, sonuç (faz, tamamlanma kodu, ayrıntı), kayıt zamanı, frame `map` ve "arşivlenen oturumun frame'i" notu, anlam ("kayıt politikası altında haritalanan ve gözlenen; temizlik belgesi değil"), katman başına konu, tip, frame, zaman damgası, çözünürlük/köken, `survey_state` için `policy_version`, SHA-256; eksik katmanlar listelenir, uydurulmaz. Yükleme her sağlamayı ve şekli doğrular, bozuk/eksik arşivi reddeder.
- `mission_map_recorder` (`survey.launch.py`, varsayılan `~/.ros/ika_mission_maps`, depo dışı): `/mission/survey_status` bitiş fazında (`completed`, `partial`, `failed`, `cancelled`) son ızgaraların gelmesi için 2 s bekler, görev başına bir kez kaydeder.
- `mission_map_player`: arşivi doğrulayıp `/rover_map_archive/{map,traversability,survey_state,hazard_zones,points}`'e latched yayınlar (inceleme, RViz). Canlı `/mapping` konularına hiç yayınlamaz; yeni oturumu arşive göre yeniden konumlama yapılmaz (ayrı iş, frame sürekliliği ADR'si gerekir).

Consequences:
- Testler: `test_map_archive.py` (gidiş-dönüş, eksik katman kaydı, bozulmuş/eksik dosya ve biçim reddi, aynı saniyede üzerine yazmama), `test_mission_map_node.py` (ROS grafiğinde bitmemiş görev kaydedilmez, bitende bir kez kaydedilir, oynatıcı özel ad alanında aynı veriyi verir); Gazebo: `test_sim_hazard.py` arşivin oluştuğunu, katmanların tam olduğunu ve kanıt ızgarasının son yayınla aynı olduğunu denetler.
- Disk: görev başına birkaç MB'a kadar (nokta sayısına bağlı); temizlik operatöre aittir.
- Açık: arşivlenen haritaya yeniden konumlanma, Ground Station'a arşiv aktarımı (R10/T5).
- Gazebo doğrulaması (2026-11-23, `R9-GATEWAY-044`): EXP_HAZARD_001 R9 regresyonu 3/3; her taramada arşiv oluştu, beş katman tam, sağlamalar geçti, kanıt ızgarası son yayınla aynı, 93 876–102 834 nokta.


## 2026-11-22 — R13/R14: Taranmamış Zeminde Geçiş Maliyeti ve Şerit Ucu Geri Dönüşü (simülasyon)

Status: Accepted (Oğuzhan Elmas: "ne yapman gerekiyorsa sırasıyla yap ... bitirene kadar çalış"; R13 kabul 3, EXP_HAZARD_001 deneme 2). ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 ve `survey-policy-v0.1` kanıt kuralları değişmez; yeni Nav2 girdileri özel ad alanında (`/rover_survey`, R14 `/rover_hazard` emsali).

Context:
- EXP_HAZARD_001 deneme 2: R14 ölçütlerinin hepsi geçti ama gövde 0.56 m² geçerli kanıtsız zemine girdi; 11 hücre tek geçişte. Alanın yanındaki kutu, dilim 2d'nin uzatılan şerit ucunu engelledi, dilim 2a kuralı şeridi ters çevirdi ve araç uzak başlangıca taranmamış banttan gitti.
- Asıl neden dilim 2c'den beri açık: Nav2 global planlayıcısı hangi zeminin taranmış olduğunu bilmiyor; şerit başlangıçlarına ve yoklama yaklaşmalarına en kısa yoldan gidiyor. R14'te geri çekilme ve yeniden planlama geçişleri artırıyor.
- Ölçüm (Humble `nav2_costmap_2d` 1.1.20, Gazebo'suz): KeepoutFilter maske değerini doğrusal maliyete çevirir (30/60 → 29/59, 100 → ölümcül); -1 hücreyi değiştirmez; 0 bilinmeyen hücreyi boş yapar.

Decision:
- `coverage.choose_lane`: uzatılmış uç engele denk gelirse yalnız o uç normal (poligon içi) ucuna döner; hiçbir varyant tek parça değilse dilim 2a parçalaması normal şeride uygulanır.
- **Geçiş maliyeti**: `survey_manager`, global maliyet haritasındaki ikinci KeepoutFilter (`transit_filter`) için `/rover_survey/transit_cost_mask` + `/rover_survey/costmap_filter_info` yayınlar. Poligon içinde henüz geçerli kanıtı olmayan ulaşılabilir hücreler `transit.unscanned_cost` (60 ≈ maliyet 152; NavFn taranmış ya da poligon dışı yolu ~3.4 kat uzunluğa kadar tercih eder), geri kalan -1. Yasak değildir (< 100).
- Yalnız şerit başlangıcına ve boşluk turu yaklaşmasına giderken açık. Şerit sürülürken kapalıdır: Nav2 şerit parçasını da planlar ve maliyet şerit çizgisini taranmış banda bükerdi. Tarama bitince temizlenir. Değişen maske hedeften önce `transit.settle_s` (1 s sim) bekler.
- Yerel maliyet haritası değişmez (geri çekilme ve RPP çarpışma denetimi).
- Tehlike maskesi bölge dışında 0 yerine -1: bölge çevresindeki gözlenmemiş zemin planlayıcıya artık boş görünmez.

Consequences:
- `rover_survey` birim testleri (`choose_lane`, maske değer kümesi, iki filtre yalnız globalde), `rover_hazard` maske testi.
- EXP_HAZARD_001: gövde geçerli kanıtsız zeminde 0.56 → 0.24 m² (deneme 3, aynı geometri). Regresyon ve süre etkisi EXP_SURVEY_003/004'te.
- Her şerit başında maskeyi açıp kapatmak, şerit başına ~2 s sim bekleme ekler.
- Açık: geçiş maliyeti gövdenin poligon içindeki girişini azaltır ama sıfırlamaz (planlayıcı hâlâ kısa yolu seçebilir; şerit sonu varışları); fiziksel sahada maske çözünürlüğü ve değer ayarı TBD.

## 2026-11-22 — R14 Dilim 1: Şüpheli Tehlike Bölgesi → Keep-out → Onaysız Yeniden Planlama (simülasyon)

Status: Accepted (Oğuzhan Elmas: "sabaha kadar çalış ... en iyi hale getir", "nasıl en iyi sonuçlara varıp en doğru düzeltmeleri ve geliştirmeleri alacaksak öyle ilerleyelim"; MVP R14). ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 ve `survey-policy-v0.1` değişmez: `/perception/ground_anomalies` ve `/mapping/hazard_zones` 1.4.0'da kayıtlı; yeni Nav2 girdileri özel ad alanında (R7 `/lidar_self_filter` emsali).

Context:
- Kanonik madde 5 (AREA_SURVEY_AND_HAZARD_ROUTING): belirti → gözlem biriktir → sınırlı `suspected_hazard` bölgesi → etrafından yeniden planla, olay başına operatör onayı yok. R13 sonunda tarama belirtiyi ızgarada `suspected_hazard` olarak işaretliyor ama aracın hareketi bundan etkilenmiyordu; `/mapping/hazard_zones`'un üreticisi yoktu.
- AI anomali düğümü (Baran, B4) henüz yok; çevrimdışı temel çizgi PR #19 / EXP_GROUND_001'de.

Decision:
- **Geçici anomali üreticisi** (`rover_survey.anomaly`, survey parametresi `anomaly_baseline`, simde açık): geçerli ve eşik üstü dedektör örnekleri map'te kümelenir (Baran'ın parametreleri: ε 0.45 m, N_min 4, sinyal² ağırlıklı merkez, U = max(2σ, 0.2 m)); güven < 1, `evidence_source: rover_core_deterministic_baseline_until_ai_b4`. Tek okuma anomali yapmaz. B4 gelince kapatılır.
- **`rover_hazard` paketi** (`hazard_zone_manager`, `hazard-policy-v0.1`): her anomali → daire (belirsizlik + 0.30 m pay), 16 köşeli çevreleyen çokgen olarak `/mapping/hazard_zones`'a (`SUSPECTED_HAZARD`, latched). Bölgeler yalnız büyür (yeni tahminleri kapsayan en küçük daire); küçültme/kaldırma yetkili süreçtir. Nav2 KeepoutFilter girdileri `/rover_hazard/keepout_mask` + `/rover_hazard/costmap_filter_info` (özel ad alanı, yalnız Nav2 tüketir).
- **KeepoutFilter yalnız global maliyet haritasında**: bölgeler planlama kısıtıdır, global planlar etrafından geçer. Yerel harita (behavior_server `backup` ve RPP çarpışma denetimi) bilerek bölgesiz: bölge, dedektörü (ön modül x 0.75) hedefin üstündeyken doğduğu için ön modül bölgenin içindeyken araç geri çekilebilmelidir.
- **Tarama**: bölge listesi değişince izlenen Nav2 hedefi iptal edilir (`hazard_replan`, faz kısa süre `replanning`), ayak izi + pay bölgeye değiyorsa araç yalnız geçerli taranmış zeminde en çok 2 m geri çekilir; şerit kalanı bırakılır, sonraki şeritler ve boşluk turu yoklamaları bölgeyi ölümcül sayar; boşluk turu yarıda kalırsa en çok `keepout.extra_hole_rounds` (2) ek tur. Bölgenin poligon içindeki tamamı, kanıtı ne olursa olsun, `keepout` (ulaşılamaz) raporlanır; ulaşılabilir/geçerli tarananı şişirmez. `detail`: `hazard keep-out X m2, suspected clusters N`, `body in keep-out after reaction Y m2`, `hazard replans: ...`.
- **Ölçüm**: bölge hücresi `keepout.reaction_s` (20 s sim; iptal + geri çekilme) eskidikten sonra gövdenin girdiği hücreler `body_keepout`'a yazılır (R14 kabul ölçüsü).

Consequences:
- Testler: `rover_survey` 54 birim (bölge ortada çıkınca planlama, keep-out alanı, tepki süresi, yalnız-global filtreler, şerit ucu geri dönüşü, geçiş maskesi), `rover_hazard` 4 çekirdek + 3 ROS grafiği + 1 launch argümanı testi; Gazebo `rover_bringup/test/test_sim_hazard.py` (EXP_HAZARD_001).
- Gazebo: EXP_HAZARD_001 deneme 4 **3/3 PASSED** (anomali hatası 0.11–0.12 m, bölge hedefi içerir, hedefte global maliyet ölümcül, tepkiden sonra ayak izi hedefte 0 örnek, keep-out içinde gövde 0.00 m², geçerli kanıtsız zeminde 0.24 m², `completed`, taranmış / ulaşılabilir 1.000). Öncesinde üç deneme: launch argümanı çakışması, şerit ucu + geçiş (ADR "R13/R14 Geçiş Maliyeti"), şüpheli hücreleri saymayan ölçüm tanımı.
- Anomali üreticisi ve `rover_hazard` artık her navigasyonlu simde çalışır: transit sırasında bir hedefin üstünden geçilirse bölge oluşur (doğru davranış), regresyon testleri bunu kapsar.
- Açık: B4 düğümüyle değişim (handoff Baran), fiziksel dedektör montajı (PR #19 x 0.48 m ↔ sim 0.75 m), bölgeye yakın bantta "erim dışı" alanın küçültülmesi, Ground Station'da bölge çizimi (Zeynep).

## 2026-11-22 — R13 Dilim 2d: Şerit Ucu Dönüşleri Poligon Dışında, Erim Dışı Her Turda Yeniden (simülasyon)

Status: Accepted (Oğuzhan Elmas: "sabaha kadar çalış ... en iyi hale getir", "en doğru düzeltmeleri ve geliştirmeleri alacaksak öyle ilerleyelim"; R13 kabul 3). ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 ve `survey-policy-v0.1` kanıt kuralları değişmez.

Context:
- R13 kabul 3: yerinde dönüş, doğrulanmamış zemini süpürmemeli. Dilim 2c boşluk turu dönüşlerini taranmış zemine aldı; şerit uçlarındaki dönüşler hâlâ poligon içinde, sonraki şeridin henüz taranmamış bandında yapılıyordu.
- Dilim 2c engelli regresyonu: "dedektör erimi dışı" işareti turlar arasında kalıcıydı. 1. turda yaklaşma dairesi henüz taranmadığı için ulaşılamaz görünen hücreler sonraki turlarda yeniden denenmedi (küçük kutuda 3.4–3.5 m², dilim 2b'de 2.0–2.4 m²). Ölçütler geçti ama kapsama gereksiz düştü.

Decision:
- `coverage.plan_lanes(..., turn_clearance_m)`: her şeridin iki ucu, `base_link` çevresindeki dönüş dairesi (`body.turn_radius_m` + 0.1 m) tamamen poligon dışında kalana kadar şerit boyunca dışarı uzatılır; şerit sayısı ve aralığı değişmez. Dedektör önde olduğu için uzatılan uç kendi önünü tarar.
- Boşluk turunun her turunda `inaccessible` sıfırlanır ve erim dışı sınıflaması yeniden yapılır: önceki turun yoklamalarının taradığı zemin bir hücreyi artık ulaşılabilir yapabilir.

Consequences:
- `rover_survey` birim testi `test_lane_end_turns_stay_outside_the_polygon`; simülasyon yardımcısı da turu yeniden değerlendirir.
- `rover_survey` 44 birim testi. EXP_SURVEY_004 (dilim 2d kodu) 3/3 PASSED (arızada ≤ 0.37 m, `completed` 12.00 / 12.00). EXP_SURVEY_003 3/3 PASSED: 12/12 tarama `completed`, geçerli / ulaşılabilir ≥ 0.988; küçük kutu erim dışı 3.4–3.5 (2c) → 1.5–2.5 m²; gövde geçerli kanıtsız zeminde en çok 0.12 m², girişlerin hepsi Nav2 geçişlerinde. Gövde geçerli kanıtsız zemine girişlerinin kalan kaynağı şerit ucu dönüşü değil: Nav2 geçişleri (yaklaşma pozlarına eğrisel varış) ve dedektör tutmadaki durma mesafesi.
- Uç dönüşü poligon kanıtını bozmaz ama riski ortadan kaldırmaz, sınırın dışına taşır: dönüş dairesinin yanları dedektörün geçmediği, taramanın doğrulamadığı zemindir. Sınır dışı zeminin durumu operatörün sorumluluğundadır ve hiçbir çıktı onu taranmış saymaz. Bu, kanonik madde 3'ün simülasyon yorumudur ve sahip incelemesi açıktır (seçenekler: kabul; sınır dışında da önceden taranmış dönüş bandı istemek; uçta dönmek yerine taranmış şeritte geri gelmek, yaklaşık iki kat süre).
- Poligon dışına taşan şerit uçları poligon çevresinde serbest zemin ister. Uzatılan uç engelle kesişirse dilim 2a parçalama kuralı ucu içeri kırpar ve o uçtaki dönüş yine poligon içine düşebilir (açık). Sahada sınırın dışında gövde + dönüş payı kadar geçilebilir zemin gerekir; operatör poligonu çizerken bunu bilmelidir.
- Açık: Nav2 geçişlerinde gövdenin taranmamış zemine girmesi (planlayıcı maliyet katmanı), iç parça uçlarında dönüş, süre verimliliği, harita kaydet/geri yükle.

## 2026-11-22 — R13 Dilim 2c: Bozulmuş Kanıt Yeniden Taranır, Dedektör Geçersizken Araç Tutulur, Dönüşler Taranmış Zeminde (simülasyon)

Status: Accepted (Oğuzhan Elmas: "sabaha kadar çalış ... en iyi hale getir"; R13 açık maddeleri: bozulmuş senaryo, kabul 3). ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 ve `survey-policy-v0.1` kanıt kuralları değişmez.

Context:
- Dilim 2b'de `degraded_scan` hücreleri boşluk turunda yeniden ziyaret edilmiyor ve tamamlanma yalnız bilinmeyen payına bakıyordu: dedektör bir süre bozuk kalsa geniş bozulmuş alanla `completed` mümkündü. Kanonik madde 8: bozulma yeni geçerli kapsam üretmez.
- Dedektör geçersizken araç sürmeye devam ediyordu (EXP_SURVEY_004 ilk koşu: gövde 1.08 m², tamamen bozuk durumda 4.00 m² geçerli kanıtsız zemine girdi). Mayın farkındalıklı tarama için gövde, dedektörün doğrulayamadığı zemine ilerlememeli.
- Boşluk turu yaklaşma ve başlangıç pozlarında yerinde dönüşler taranmamış hücreleri süpürebiliyordu (R13 kabul 3, kanonik madde 3).

Decision:
- `EvidenceGrid.pending()` = bilinmeyen ∪ bozulmuş; boşluk turu bu hücrelere döner; tamamlanma (bilinmeyen + bozulmuş) / ulaşılabilir ≤ `max_unknown_fraction` ister; erişilemez sınıflaması da bekleyen hücrelere uygulanır.
- `detector_watch` (politika): son `fail_streak` (5) okuma geçersizse izlenen Nav2 hedefi iptal edilir, araç yerinde tutulur; `recover_streak` (3) geçerli okumada aynı hedef yeniden gönderilir (en çok 3 kez), `wait_s` (60 s sim) içinde düzelmezse tarama "survey stopped" gerekçesiyle `partial` biter. Boşluk turu, son okumaların çoğu geçersizse başlamaz.
- Boşluk turu yoklamaları: yaklaşma pozu ve (yoklamanın kendi izi sayılarak) başlangıç pozundaki dönüş dairesi (`body.turn_radius_m`) içinde geçerli kanıtı olmayan poligon hücresi olmamalı (`EvidenceGrid.turn_over_scanned`).
- Sentetik dedektöre çalışırken ayarlanabilir `force_degraded` test kancası (yalnız test; varsayılan kapalı).
- Tanı: gövde geçerli kanıtsız hücreye girdiğinde poz ve o anki manevra günlüğe yazılır.

Consequences:
- `rover_survey` 43 birim testi (bozulmuş yeniden ziyaret, dönüş kuralı), `rover_simulation` kanca testi; `rover_bringup/test/test_sim_survey_faults.py` (EXP_SURVEY_004) 3/3 PASSED: arızada araç ≤ 0.40 m (durma mesafesi), sonra `completed`; gövde geçerli kanıtsız zeminde 1.08 → 0.08 m², tamamen bozukta 4.00 → 0.00 m². Engelli regresyon 3/3 PASSED.
- Bilinen kusur: erim dışı işareti turlar arasında kalıcı (dilim 2d'de her tur yeniden hesaplanır).
- Dedektör sık bozulan bir sahada tarama duraklar ya da `partial` biter: hız yerine kanıt bütünlüğü tercih edilir.
- Açık: Nav2 geçişlerinde (şeritler arası, yaklaşmalar) gövdenin taranmamış zemine girmesi için planlayıcı maliyet katmanı (R14 keep-out altyapısıyla birlikte); fiziksel dedektör sağlık sinyalleri ve eşikleri.

## 2026-11-22 — R13 Dilim 2b: Ulaşılabilir Her Hücre — Tamamlanma Tanımı, Boşluk Kapatma Turu, Taranmış İzde Geri Çekilme (simülasyon)

Status: Accepted (Oğuzhan Elmas: "partialden daha fazla olsun istiyorum", "tamam napmamız gerekiyorsa yap"; araştırma `docs/15_research/BEST_PRACTICE_REVIEW_2026-11.md` öneri 1-4). ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 ve `survey-policy-v0.1` kanıt kuralları değişmez (`completion_code` ve `unreachable_area_m2` mevcut alanlar; ayrıntı `detail` metninde).

Context:
- Dilim 2a'da engelli alan kilitlenmeden bitiyordu ama `partial` (%42.6): kod `completed` için erişilemez alan = 0 istiyordu, oysa [AREA_SURVEY_AND_HAZARD_ROUTING](docs/05_autonomy/AREA_SURVEY_AND_HAZARD_ROUTING.md) "completed = planner exhausted all reachable cells" der; engelin kapladığı zemin hiçbir zaman taranamaz. Uçlarda tam dönüş payı ve Nav2'nin 0.3 m genel hedef toleransı engel çevresinde geniş bant bırakıyordu; şerit sonrası boşluklara dönülmüyordu.

Decision:
- Tamamlanma: erişilemez hücrelerin üç nedeni ayrı raporlanır: `obstacle` (ölümcül traversability), `inaccessible` (politikanın ayak izi + payıyla dedektörü hücrenin üzerine getiren hiçbir poz yok), `route-unreachable` (son turda denendi, gidilemedi). `completed` = ulaşılabilir alanda bilinmeyen ≤ `max_unknown_fraction` ve route-unreachable = 0; obstacle/inaccessible tek başına `partial` yapmaz (kanonik tanım). Rota yokluğu (kanonik madde 7) `partial` kalır.
- Boşluk kapatma turu (BA* tarzı geri dönüş, `coverage.plan_probes`): şeritlerden sonra kanıt ızgarasındaki ulaşılabilir bilinmeyen hücreler için 16 yaklaşma yönünde, uç noktası boşluğa olabildiğince derin, yaklaşma ve başlangıç pozları yerinde dönebilir, düz iz boyunca ayak izi + pay ölümcüle değmeyen "yoklama" seçilir (en çok hücreyi kapsayan, sonra en yakın). En küçük yoklamalar, kapsadıkları hücreler `max_unknown_fraction`'ın yarısını aşmadıkça atlanır (bilinmeyen olarak raporlanır). En çok `holes.max_rounds` (3) tur; 0.2 m'den kısa yoklama (hassas toleransın iki katı) sürülmez.
- Yoklama manevrası: Nav2 → yaklaşma pozu (dönebilir) → yavaşlayan `spin` ile hizalama → Nav2 kontrolcüsüyle kapalı döngü düz yol (`FollowPath`, hassas denetleyici; açık döngü `drive_on_heading` paletlerde 3.5 m'de 0.09 rad kaydı) ile düz giriş (gövdenin arkası + dedektör ofseti kadar; dedektör, gövdenin birazdan geri çekileceği zemini tarar) + yoklama (yürütmeden hemen önce en yeni haritayla yeniden denetlenir, gerekirse kısaltılır) → `backup` ile yalnız yoklama kadar geri. Geri gitmeden hemen önce yeni süpürülecek hücrelerin hepsinin geçerli belirtisiz örnek taşıdığı ve belirti içermediği dolgulu hareket katmanında denetlenir (kanonik madde 3); değilse taranmış zeminde kalan en uzun mesafe kadar geri gidilir (`back_out_shortened`), o da yoksa hiç (`reverse_refused`). Şerit parçalarının engele bakan ucu da aynı manevrayla (son dönebilir pozdan yoklama) taranır.
- Nav2: `controller_server` iki hedef denetleyici (`general_goal_checker` 0.3 m / 0.3 rad, `precise_goal_checker` 0.1 m / 0.3 rad). Humble boş `goal_checker_id`'yi birden çok denetleyicide reddettiği için varsayılan ağaçların kopyaları (`rover_navigation/behavior_trees`) genel denetleyiciyi adıyla seçer (başka değişiklik yok). Tarama hedefleri kendi ağacını gönderir (`rover_survey/behavior_trees/survey_navigate_to_pose.xml`): hassas denetleyici, Spin'siz kurtarma (temizle, bekle, kısa geri).
- Engel kaynağı: planlama ve sınıflama için ölümcül = `/mapping/traversability` ≥ 100 ∪ görev boyunca Nav2 global maliyet haritasında ölümcül görülmüş hücreler (traversability + LiDAR engel katmanı; küçük yuvarlak kaya 2.5D'de eksik görünür, LiDAR katmanı araç uzaklaşınca onu ışın izlemeyle siler; dünya durağan varsayılır). Çevrili iç bölgeler ve ≤ 1.5 m çaplı derli toplu kümelerin dışbükey zarfı engel sayılır (2.5D'de düz kutu üstü).
- Nav2 (paletli ölçümler, EXP_SURVEY_003): `PoseProgressChecker` (yerinde dönüş de ilerleme); RPP `max_angular_accel` 1.5 → 3.2 (ölçülen hızdan rampalama ölü bölgede kilitleniyordu; simüle paletlerin yerinde dönüş eşiği ~0.08–0.1 rad/s) ve `min_approach_linear_velocity` / `regulated_linear_scaling_min_speed` 0.05 / 0.15 → 0.2 (ölçülen simüle palet haritası: ≥ 0.1 rad/s dönüşle 0.1 m/s altındaki ileri hız aracı hiç hareket ettirmiyor; Collision Monitor yavaşlatması komutu yarıya indirdiği için en yavaş düzenlenmiş hız 0.2); yoklama `FollowPath` ve tüm survey hedefleri süre/takılma izlemesinde; Nav2 maliyet haritalarında `footprint_padding` 0.1 m (planlayıcı `rover_vehicle` ön kapı genişliğiyle planlar; dar geçitte kapılar kilitliyordu); `rover_vehicle` yerinde dönüş ölü bölge telafisi (`drive.min_turn_rps` 0.12 rad/s; ön kapı ileriyi kesince kalan küçük dönüş simüle paletleri döndürmüyordu; harita kapısı telafi edilmiş dönüşü denetler; fiziksel değer tezgâhta ölçülür); hassas denetleyicide yön toleransı 0.3 rad, düz yoklamadan önce yavaşlayan `spin` ile hizalama.
- `lanes.goal_tolerance_margin_m` 0.1 (hassas denetleyiciye eşit; birim testi denetler), `lanes.probe_max_m` 2.0, `holes.*`; `completion.unreachable_radius_m` kaldırıldı (şerit hedefi başarısızlığı artık alanı erişilemez yapmaz, boşluk turu dener). Kanıt ızgarası 3 m dolgulu (mesaj boyutu büyür; poligon dışı hücreler `unknown` gönderilir).

Consequences:
- Birim simülasyonunda (kusursuz yürütme): kutu + kaya alanı `completed`, ulaşılabilir alanın tamamı taranmış; 20 × 15 m / 12 kaya `completed` (bilinmeyen %0.8). `rover_survey` 40 birim testi.
- Gazebo kabulü EXP_SURVEY_003 (üç engel düzeni × 3 tekrar; 11 deneme, her biri bir kusur buldu, eşik revizyonları gerekçeli). Daha çok manevra = daha uzun görev (4 × 4 m engelli alan ~25–30 dk duvar, headless RTF ~0.35).
- Açık: pivot dönüşlerinin taranmamış zemini süpürmesinin ölçümü (R13 kabul 3); MPPI/RPP (EXP_NAV_002); bozulmuş dedektör senaryosu; harita kaydet/geri yükle.

## 2026-11-21 — R13 Dilim 2a: Engel Farkındalıklı Şeritler ve Şerit Hedefi Süre/Takılma Sınırı (simülasyon)

Status: Accepted (Oğuzhan Elmas: "tamam şimdi tanka devam edelim. sırada ne varsa yapmaya başla"; 2026-11-12'de önerilen kilitlenme planının 1-2. adımları). ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 değişmez. Politika sürümü `survey-policy-v0.1` değişmez: kanıt kuralları aynı; yeni anahtarlar yalnız şerit planlama ve hedef izlemedir (Ground Station `DEFAULT_SURVEY_POLICY` aynı kalır).

Context:
- Dilim 1'de engelli poligonda (x 4..8, y 0..4, `obstacle_box_large` (6, 2)) canlı GUI taraması %68.8'de ~25 dk kaldı: şerit hedefleri kutunun içinden/yanından geçiyordu; RPP "collision ahead", ilerleme denetleyicisi, spin ve harita kapısı dönüş blokları arasında Nav2 kurtarma döngüsü bitmiyordu ve `survey_manager` hedefi süresiz bekliyordu.

Decision:
- Şerit bölme (`coverage.lane_segments`): her şerit, sürülmeden hemen önce güncel `/mapping/traversability` ile bölünür. Dedektör izi boyunca bir konum, o yönde Nav2 ayak izi (`sandbox_dimensions.yaml` `navigation_footprint_xy_m`) + `lanes.obstacle_clearance_m` (0.25 m; ön kenar 0.85 + 0.25 > 1.00 m ön dur bölgesi) + bir örnekleme adımı ölümcül hücreye değmiyorsa sürülebilir. Şerit başından ilk engele kadar planlanan yön; şerit sonundan son engele kadar **ters yön** (uzak uçtan engele doğru), böylece gövdenin önündeki dedektör engelin iki yanına ulaşır; iki engel arası önce planlanan yön, kalanı ters. Her parçanın iki ucu da yerinde dönüşe izin vermeli: ayak izi dönüş yarıçapı (0.873 m) + pay + `lanes.goal_tolerance_margin_m` (0.3 m = Nav2 `xy_goal_tolerance`; birim testi eşitliği denetler) + bir adım içinde ölümcül hücre olmamalı; parça içeri kısaltılır. `lanes.min_segment_m` (0.3 m) altı parça sürülmez, bilinmeyen kalır. Bilinmeyen (-1) hücre ölümcül sayılmaz (global planlayıcı gibi). Bölme değişirse rota yeniden yayınlanır (Gateway revizyonu artar).
- Hedef izleme (`navigation`, simülasyon saati): şerit hedefi `goal_timeout_base_s` + `goal_timeout_per_m_s` × düz mesafe içinde bitmezse (`timeout`) ya da düz veya Nav2 yol mesafesi `stuck_window_s` (45 s) boyunca `stuck_progress_m` (0.3 m) kısalmazsa (`stuck`) Nav2 hedefi iptal edilir, hedef çevresi erişilemez işaretlenir ve tarama sürer; sonuç `partial`. Hedef sonuç sayımları (`succeeded`, `failed`, `stuck`, `timeout`, `lethal`, `lane_blocked`) detay metnindedir.
- `dimensions_file` artık zorunlu (ayak izi); launch zaten veriyordu.

Consequences:
- EXP_SURVEY_002: koşu 1 (dönüş kuralı yokken) tarama bitti ama 2 takılma + 6 başarısız hedef, %47.7 (eşik 0.80 → FAIL): parça ucu kutu ile kaya arasında sıkıştı; hedef toleransı içinde ön modül kutunun ölümcül hücresine girdi. Koşu 2 (dönüş kuralı + tolerans payı): 270 s (1144 s yerine), 12/12 hedef başarılı, `partial`, geçerli/ulaşılabilir 0.426, ölümcülden ≥ 1.8 m hücrelerin 9/9'u tarandı; dilim 1 alanı `completed`. Eşik koşu 2'den önce gerekçesiyle revize edildi (deney kaydında).
- Bedel: engel çevresinde ayak izi + dönüş payı bandı (uçta 1.52 m) bilinmeyen kalır; engel yoğun alanda kapsama düşük ve sonuç dürüstçe `partial`. Tarama artık bir hedefte sınırsız beklemez; en kötü süre hedef sayısı × zaman aşımıyla sınırlı.
- `rover_survey/test/test_coverage.py` 32 test (8 yeni); `test_sim_survey.py` test 4.
- Açık: engel çevresi kapsamasını geri almak (aday: engele bakan uçtan Nav2 BackUp ile sürülmüş şerit boyunca geri çekilme; MPPI/RPP EXP_NAV_002; paletliye uygun kurtarma BT'si); R13 kabul 3 (şerit uçlarında pivot süpürmesi); bozulmuş senaryo ölçümü; görev başına harita kaydet/geri yükle.

## 2026-11-11 — R13 Dilim 1: SurveyArea Orkestratörü, Kanıt Izgarası ve Gateway Tarama Köprüsü (simülasyon)

Status: Accepted (Oğuzhan Elmas: "ne yapmamız gerekiyorsa devam edelim"; Current MVP R13). ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 değişmez: `SurveyArea`, `SurveyGrid`, `SurveyStatus`, `/mapping/survey_state`, `/mission/survey_status`, `/navigation/survey_route` ve MQTT `command/survey_area`, `mission/survey_status`, `navigation/survey_route` 1.4.0 / 1.1.0'da tanımlı. Eylem sunucusunun adı `survey_area`: sözleşme yalnız tipi kaydeder (Nav2'de de `NavigateToPose` → `navigate_to_pose`); ad aynı kuralla tipten türetildi, yeni bir ad uydurulmadı.

Context:
- Arayüzün "Alan tarama" komutu Gazebo'da `SURVEY_NOT_AVAILABLE` alıyordu; ROS tarafında SurveyArea yoktu. R8 Nav2 zinciri ve R3 sentetik dedektörü hazırdı.

Decision:
- Yeni `rover_survey` paketi, `survey_manager`: poligon doğrulama (basit, sonlu, `map`, alan sınırları; WGS84/global tarama kapalı), en uzun kenara paralel boustrophedon şeritleri (politika aralığını aşmayan en az şerit, eşit dağıtılmış; dedektör ofseti kadar geri kaydırılmış base_link hedefleri), Nav2 NavigateToPose ile sıralı yürütme (normal güvenli komut zinciri ve `rover_vehicle` kapıları).
- Kanıt: bir dedektör örneği swath diskini yalnız sağlık OK, kalite, okuma yaşı, dedektörün harita pozu, hız ve dedektör yüksekliği (palet temas düzlemine göre, okumada yükseklik alanı olmadığından pozdan) politikayı geçerse `scanned_no_indication` yapar; geçmeyen örnek yalnız bilinmeyen hücreyi `degraded_scan` yapar, taranmışı hiç düşürmez; eşik üstü geçerli örnek `suspected_hazard` (keep-out R14). Okumalar TF yetişene kadar kuyrukta bekler ve kendi anlarındaki pozla işlenir.
- Erişilemez yalnız ölümcül traversability ya da Nav2'nin gerçekten başaramadığı şerit hedefi çevresidir; Nav2 etkin değilse ya da hedefi reddederse tarama `NAV2_UNAVAILABLE` / `NAV2_REJECTED` ile durur (alan erişilemez sayılmaz). Sonuç `completed` (bütün ulaşılabilir hücreler politika altında ziyaret edildi; bilinmeyen ≤ %2) ya da `partial`; ikisi de "güvenlik sertifikası değildir" der.
- Politika `survey-policy-v0.1` (swath 1.0 m, bindirme 0.1, hücre 0.2 m, eşik 0.5 ve geçerlilik sınırları), hepsi sim yer tutucusu; sürüm her ızgarada ve MQTT durumunda.
- Gateway: `command/survey_area` → SurveyArea (politika sürümü uyuşmazsa `SURVEY_POLICY_MISMATCH`, poligon reddi `SURVEY_REJECTED`), `/mission/survey_status` → `mission/survey_status` (2 s'de bir, faz → durum), `/navigation/survey_route` → `navigation/survey_route` (aday rota sınıfı), "Durdur" taramayı da iptal eder, yeni görev eskisinin hedefini iptal eder.

Consequences:
- `rover_survey/test/test_coverage.py` 24 test; `rover_gateway/test/test_commands.py` +3 (sahte SurveyArea sunucusu). `rover_bringup/test/test_sim_survey.py` (EXP_SURVEY_001): 4 × 3 m alan `completed`, 12.00/12.00 m² geçerli, 749 geçerli örnek. Canlı GUI + `gs-backend`: aynı alan `partial` (%2.7 kalıntı), durum `autonomous`, backend reddi 0.
- Açık (R13 dilim 2): şerit uçlarında yerinde dönüşün taranmamış zemini süpürmemesi (kabul 3), görev başına harita kaydet/geri yükle. R14: keep-out ve yeniden planlama.

## 2026-11-11 — R8 Harita Kapısı: Geri Gitme ve Dönüş Hatırlanan 3B Haritaya Göre (simülasyon)

Status: Accepted (Oğuzhan Elmas: "arkasında döneceği zaman haritaladığı bulutta kendi konumunu ve yönelmeye çalışacağı alanı kontrol etmeli"). ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 değişmez: `/mapping/traversability` 1.4.0'da Nav2 maliyet girdisi olarak zaten tanımlı; yeni tüketiciler `rover_vehicle` ve lokal maliyet haritası; `/vehicle/status`'a tanı anahtarları.

Context:
- Öne yatık Airy aday LiDAR montaj düzleminin arkasını anlık görmez. Ön kapı (R8 ek) yalnız önü korur; geri gitme ve yerinde dönüşte aracın gireceği alan anlık taramada yoktur, ama araç oraya gelirken onu görmüş ve 3B haritaya (`/mapping/points` → `/mapping/traversability`) yazmıştır.
- Nav2 global planlayıcı zaten bu haritayla planlıyordu; lokal maliyet haritası (kontrolcü ve spin/backup çarpışma kontrolü) ve teleop dahil son kapı hatırlanan haritaya bakmıyordu.

Decision:
- `rover_vehicle` harita kapısı (son kapı, her komut kaynağı için): geri komutunda ayak izinin yeni kaplayacağı alan (|v| × 1.5 s, en az 0.3 m), yerinde dönüşte süpüreceği alan (|ω| × 1.5 s, en az 0.35 rad, komut yönünde) TF `map -> base_link` pozunda `/mapping/traversability`'de okunur. 100 (engel/dik eğim) o hareketi keser. Gözlenmemiş (-1) hücre **geri gitmeyi** keser (kör alan serbest değildir), **dönüşü kesmez**: arkasını hiç görmemiş araç (ör. açılış) dönüp bakabilmelidir; dönüşte süpürülen alan ayak izinin dönüş çemberi içindedir ve ön kapı önü korur. Izgara 3 s'den eskiyse ya da poz yoksa geri gitme kapalıdır. Diğer hareketler serbest kalır (ileri, ters yöne dönüş). Değerler `vehicle_model.yaml` `interlocks.map_gate`'te (sim yer tutucusu).
- Nav2 lokal maliyet haritasına aynı ızgara üç değerli `StaticLayer` olarak eklendi: kontrolcü ve spin/backup çarpışma kontrolü arkadaki/yandaki haritalı engelleri görür; pürüzlülük maliyeti yalnız global planlamada kalır.
- Gateway: `REVERSE_BLOCKED`, `TURN_BLOCKED` uyarıları.

Consequences:
- `test_rover_vehicle.py` (+7): arkada haritalı engel geriyi keser (ileri/dönüş serbest), uzaktaki engel kesmez, gözlenmemiş zemin geriyi keser dönüşü kesmez, süpürmedeki engel yalnız o yöndeki dönüşü keser, harita/poz yoksa ya da bayatsa geri kapalı, harita pozu kullanılır, süpürülen alan bugünkü ayak izini dışlar. `test_freshness_interlock` `test_3` (gerçek Collision Monitor): arkada haritalı engel varken Collision Monitor −0.20 m/s geçirir, aktüatör 0; engel kalkınca geri serbest. `test_sim_navigation`: backup hedefte hâlâ çalışır (arka, gelinen yol olarak gözlenmiş).
- Açılışta aracın arkası hiç gözlenmediği için ilk geri gitme kapalıdır (beklenen; önce dönüp bakmalı). Haritada olmayan (sonradan gelen, hareketli) bir arka engel görülmez; bu bir sınırdır, arka sensör/kamera ayrı ADR'dir.
- Harita doğruluğu kapının doğruluğudur (EXP_SLAM_003: yakın menzilde kesinlik ~0.95); fiziksel değerler TBD, fiziksel hareket kapısı değişmez.

## 2026-11-11 — Gateway Komut Dilimi (R9'dan öne çekildi): navigate/stop/return_home → Nav2

Status: Accepted (Oğuzhan Elmas: "önceki gateway köprüsünü de yap"; 13 Kasım sunumunda arayüzden hedef verilebilsin). MQTT 1.1.0, payload 1.0.0, ROS 1.4.0 değişmez: komut ve `mission/status` topic'leri ile şemaları 1.1.0'da zaten tanımlı; Fake Rover aynılarını kullanıyor.

Context:
- Telemetri dilimi (2026-11-08) yalnız rover → arayüz yönündeydi; arayüzün "Hedefe git / Durdur / Eve dön" komutları MQTT'ye gidiyor ama simülasyon tarafında dinleyen yoktu ("gönderildi"de kalıyordu).
- R8 ile Nav2 zinciri kabul edildi; Gateway'in yapması gereken yalnız NavigateToPose göndermek ve sonucu bildirmek.

Decision:
- `rover_gateway` aynı düğüm ve aynı MQTT oturumunda (rover başına tek Gateway kuralı) `command/navigate|stop|return_home|survey_area`'ya qos 1 abone olur. Kurallar Fake Rover ile aynı: retained komut çalıştırılmaz, şema doğrulanır, `rover_id` eşleşmeli, aynı `message_id` en fazla bir kez çalışır; paho iş parçacığı yalnız ayrıştırır, yürütme ROS iş parçacığındadır.
- `navigate` (yalnız `local_map`/`map`) → `navigate_to_pose` hedefi; `wgs84` → `failed WGS84_NOT_SUPPORTED` (kabul edilmiş georeferans yok; sessizce dönüştürülmez). Yeni hedef çalışanı `cancelled PREEMPTED_BY_NEW_MISSION` yapar.
- `stop` → NavigateToPose'un bütün hedefleri iptal edilir (sıfır kimlikli CancelGoal; RViz'den verilenler dahil); aktif görev `cancelled`. Gateway hiçbir zaman hız komutu yayınlamaz; durma Nav2 iptali ve zincir üzerinden olur.
- `return_home` → yalnız açıkça ayarlanmış ev (`home_xy` parametresi, `local_map` metre); ayarlı değilse `failed HOME_NOT_CONFIGURED`. Simülasyonda harita orijini spawn pozudur, gösterimde `home_xy:=0,0`.
- `survey_area` → `failed SURVEY_NOT_AVAILABLE` (MVP R13'e kadar).
- `mission/status` (retained): `created → accepted → running → completed|failed|cancelled`; ilerleme Nav2 `distance_remaining`'inden (görülen en büyük kalan mesafeye göre); Nav2 yoksa `NAV2_UNAVAILABLE`, reddederse `NAV2_REJECTED`, sonlandırırsa `NAV2_ABORTED`. Aktif görev sırasında `telemetry/status` `operating_state` = `autonomous`.

Consequences:
- `rover_gateway/test/test_commands.py`: alım kuralları + gerçek Gateway düğümü sahte NavigateToPose sunucusuna karşı (tamamlama, durdurma/iptal, önalım, Nav2 sonlandırması, desteklenmeyen komutlar, ev ayarı, Nav2 yok); 10 ardışık koşu kararlı.
- Canlı GUI sim + mosquitto 2.0.18 + `gs-backend` API (arayüzün kullandığı yol): (10, 3.5) hedefi 41 s'de `completed` (ilerleme %0 → %100), dönüşte durdurma 1 s içinde `cancelled` ve araç durdu, ikinci eve dönüş (0.22, 0.11)'de `completed`, alan tarama `failed SURVEY_NOT_AVAILABLE`; görev sırasında `autonomous`; backend reddi 0.
- Bag tekrar oynatmada (Nav2 yok) komutlar `failed NAV2_UNAVAILABLE` alır; telemetri değişmez.
- R9'un kalanı (SurveyArea, survey_status/route/anomaly köprüsü, R14 keep-out) planda kalır.

## 2026-11-11 — R8 ek: Yöne Duyarlı Ön Engel Kapısı (`rover_vehicle`) ve Collision Monitor Yavaşlatma Bölgesi (simülasyon)

Status: Accepted (Oğuzhan Elmas: tank kutunun önünde kilitlendi, "burada düzeltmen gerekenleri de düzelt"). R8 ADR'sindeki Collision Monitor `stop` bölgesinin yerini alır. ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 değişmez; komut zinciri topolojisi aynı; `/vehicle/status`'a yalnız tanı anahtarları eklendi.

Context:
- GUI simde operatör teleop ile aracı kutuya sürdü; Collision Monitor `stop` bölgesi doğru biçimde durdurdu ama bölgede nokta kaldıkça geri gitme ve dönüşü de sıfırladı: araç ne kendisi ne operatör tarafından kurtarılabildi (yalnız zinciri atlayan doğrudan `/cmd_vel` ile).
- İzole ölçüm (Humble Nav2 1.1.20, gerçek `collision_monitor`, sentetik tarama): `stop` bölgesinde duvar varken ileri 0, geri ve dönüş hiç çıkmıyor; `approach` bölgesi (time_before_collision 1 ve 3 s) duvar bölgenin içindeyken bile ileri 0.3 m/s'yi değiştirmeden geçiriyor (tetiklenmiyor); `slowdown` bütün komutları oranla küçültüyor, hiçbirini kilitlemiyor.

Decision:
- Sert durdurma `rover_vehicle`'dedir (zaten tarama tazeliği kilidinin ve son kapının sahibi): `/sensors/lidar/scan`'de en az `interlocks.front_stop_min_points` (3) dönüş `sandbox_dimensions.yaml` `front_stop_zone_xy_m` (önde 1.00 m, |y| ≤ 0.486; öz-filtre kutusunun 0.10 m ötesi) içindeyse **yalnız ileri** hız sıfırlanır; geri gitme ve yerinde dönüş serbesttir. Bölge ayak izinin çevrel yarıçapının (0.873 m) dışında başladığı için yerinde dönüş bölgedeki bir noktaya süpürmez. Tarama `base_link` değilse ileri hareket kapalıdır (fail-closed). Durdurma anında, devam R7 rampasıyla.
- Collision Monitor `SandboxSlowdown` (önde 1.50 m, oran 0.5) yalnız yavaşlatır; `stop` bölgesi yasaktır (CI). Gateway `front_obstacle_blocked`'u `OBSTACLE_AHEAD` uyarısı olarak bildirir.

Consequences:
- `test_rover_vehicle.py` (+5): ileri kesilir/geri ve dönüş geçer, ileri kavis dönüşe iner, bölge dışı/temizlenince devam, yanlış frame ileriyi keser, durum anahtarları, `dimensions_file` zorunlu. `test_freshness_interlock.py` `test_2`: gerçek Collision Monitor ile duvar önünde Collision Monitor ileriyi 0.20 → 0.10 m/s yavaşlatır, aktüatör 0; geri −0.10 m/s geçer.
- Canlı GUI sim: kutuya teleop ile 0.3 m/s sürüş → ön modül ucu kutu yüzünden 0.17 m'de durdu (15 nokta, durum WARN), ardından 0.26 m geri ve yerinde dönüş çalıştı; Nav2 hedefleri aynı oturumda tamamlandı.
- Sınırlar: LiDAR montaj düzleminin arkası kör; geri gitme ve dönüş aynı gün "R8 Harita Kapısı" ADR'siyle hatırlanan haritaya göre denetlenir. Kapı sayısal değerleri sim yer tutucusudur; fiziksel kapı değişmez.

## 2026-11-11 — R8 Nav2 Proje Parametreleri, Collision Monitor Bölgesi ve `/navigation/status` (simülasyon)

Status: Accepted (Oğuzhan Elmas, Rover Core sahibi: "tamam devam edelim", MVP R8). Collision Monitor `stop` bölgesi aynı gün "R8 ek" ADR'siyle yöne duyarlı `rover_vehicle` ön kapısı + yavaşlatma bölgesine çevrildi. ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 değişmez: kullanılan bütün topic'ler (`/cmd_vel_*`, `/navigation/status`, `/mapping/traversability`, `/sensors/lidar/scan`, `/localization/odometry`) 1.4.0'da zaten tanımlı; komut zinciri topolojisi ve `safe_navigation.launch.py`'nin zorunlu `params_file`'ı aynen kalır.

Context:
- R0'dan beri kanonik güvenli Nav2 launch'ı vardı ama proje Nav2 parametre dosyası yoktu; yalnız yayıncı grafiği test edilmişti, hedefe gidiş/kurtarma/teleop değil.
- R7 tarama öz-filtresi aracın gövde + ön modül kutusundaki (x -0.70..0.90, |y| ≤ 0.436) bütün dönüşleri siler. Collision Monitor `SandboxStop` bölgesi gövde zarfıydı (±0.65 × ±0.386), yani tamamen bu kutunun içindeydi: Collision Monitor taramada asla nokta göremez, hiç tetiklenemezdi (R8'de bulundu; R7 ADR'si "ayak izi bu kutuyu kapsamalı" diye not etmişti).
- İlk canlı denemede 0.25 m'lik ön bölge hedefin yakınındaki bir kayayı yakaladı; Humble `stop` bölgesi yöne bakmadan bütün hareketi durdurduğu için dönüş, backup ve teleop da engellendi ve araç kilitlendi.

Decision:
- `rover_navigation/config/nav2_simulation.yaml` (SIMULATION-ONLY): Regulated Pure Pursuit (yolun yönüne yerinde döner, kendi başına geri gitmez), NavFn A*; global maliyet haritası `map`'te `/mapping/traversability` (üçlü değil, pürüzlü zemin daha pahalı; gözlenmemiş hücreden plan geçebilir ve görülünce yeniden planlanır, gözlenmemiş hiçbir yerde "serbest" diye raporlanmaz) + tarama engel katmanı; lokal maliyet haritası `odom`'da tarama; `inf_is_valid: false` (montaj düzleminin arkası kör, sonsuz ışın temizlemez); davranışlar spin/backup/drive_on_heading/wait (`assisted_teleop` yok: teleop yalnız `/cmd_vel_teleop`'a girer); smoother sınırları 0.5 m/s, 0.8 rad/s (`vehicle_model.yaml` sınırlarının içinde, teleop dahil her kaynağı sınırlar). Bütün değerler sim yer tutucusudur.
- `sandbox_dimensions.yaml` `sandbox_v0.6`: `navigation_footprint_xy_m` = ölçülmüş gövde + ön modül (x 0.85 = dedektör orijini + 0.1, öz-filtreyle aynı ön kenar; yarı genişlik 0.20 = sim işareti); `collision_monitor_polygon_xy_m` → `collision_monitor_stop_polygon_xy_m` = öz-filtre kutusunun hemen dışı (önde 1.00, arkada -0.75, yanlarda ±0.486). Bölge ince son çare bandıdır; mesafeyi Nav2 sağlar. CI ikisinin kopyalarını (`nav2_simulation.yaml` iki maliyet haritası, `safe_control_simulation.yaml`) denetler; `test_description` bölgenin öz-filtre kutusunu aştığını denetler.
- `scripts/navigation_status_relay.py`: `navigate_to_pose` eylem durumunu sözleşmedeki `/navigation/status`'a (`state_reliable`) aktarır; komut göndermez. `safe_navigation.launch.py`'ye eklendi.
- `sim.launch.py navigation:=true` (varsayılan false) zinciri proje parametreleriyle açar; açıkken operatör teleop'u `/cmd_vel_teleop`'a remap edilir. Varsayılan kapalı kalır: mevcut Nav2'siz sim testleri `/cmd_vel`'i doğrudan sürer.

Consequences:
- `rover_bringup/test/test_sim_navigation.py` (EXP_NAV_001): yayıncılar tam; (10, 3.5) hedefi SUCCEEDED, kutuya en az 1.18 m (eşik 0.873 m), hata 0.37 m; spin 1.59 rad, backup 0.29 m; teleop mux önceliği, `/cmd_vel` ≤ 0.80 rad/s, bırakınca Nav2 devam; hiçbir anda direkt `/cmd_vel` yayıncısı yok. R7 tazelik testi değişmeden geçer (aynı suit).
- Bilinen Humble sınırı: bölgede nokta varken araç ne dönerek ne geri giderek kurtulabilir; operatör de teleop ile kurtaramaz. Fiziksel işletmede bu durum ayrı bir kurtarma prosedürü ister; yöne duyarlı bölge (yeni Collision Monitor) ayrı ADR'dir.
- RViz'e "2D Goal Pose", plan, ayak izi ve durdurma bölgesi eklendi; elle kontrol listesi R8 maddeleri (20-23).
- Fiziksel değerler TBD; fiziksel hareket kapısı değişmez.

## 2026-11-08 — Gateway Telemetri Dilimi (R9'dan öne çekildi) ve Simülasyon Kayıt/Tekrar Oynatma Gösterimi

Status: Accepted (Oğuzhan Elmas, Rover Core/Gateway sahibi: "tamam başla"; 13 Kasım sunumu için Emir Çetin Memiş'in rosbag→UI isteği). MQTT 1.1.0, payload 1.0.0 ve ROS 1.4.0 değişmez; yalnız mevcut sözleşmenin Gazebo/fiziksel tarafı ilk kez uygulanır.

Context:
- Sunumda Ground Station UI'ın simülasyon verisini göstermesi istendi (canlı veya rosbag ile). UI yalnız backend üzerinden MQTT dinler; ROS'tan MQTT'ye köprü (`rover_gateway`) boş iskeletti (R9, plan sırası R8 → R13 → R14 → R9). Bag dosyası tek başına UI'a giremez; seri 433 MHz telemetri radyosu IP/MQTT mimarisine uymadığı için kullanılmadı (saha ağı internetsiz özel IP link olarak tanımlı).

Decision:
- `rover_gateway` `telemetry_gateway`: `/localization/pose` + `/localization/odometry` → `telemetry/pose` (`local_map`, 2 Hz, Fake Rover ile aynı), `/vehicle/status` → `telemetry/status` (değişince hemen, yoksa 2 s), `/vehicle/battery` → `telemetry/battery` (10 s). Her yük yayından önce `interfaces/schemas` ile doğrulanır; kurulu kopyalar `share/rover_gateway/contract` altındadır (Humble imajının jsonschema 3.2'sinde draft-7 doğrulayıcı; şemaların kullandığı anahtar sözcükler aynıdır).
- Durum eşlemesi (dış anlam, Zeynep'e handoff): otonomi yürütücüsü olmadığından hareket `manual`, komut bekçisi durdurmuş `idle`, R7 LiDAR kilidi `stopped` + `LIDAR_STALE`, adaptör ERROR `fault` + `VEHICLE_ERROR`, araç durumu 5 s gelmezse `fault` + `VEHICLE_STATUS_STALE`; konum 3 s gelmezse konum yayınlanmaz ve `LOCALIZATION_STALE` (`warning`); batarya < %20 `LOW_BATTERY`. Kodlar Gateway tanımlı dizelerdir (şema serbest dize; kayıt defteri yok).
- Tazelik duvar saatidir; canlı sim ve `ros2 bag play` aynı davranır, duran bir kayıt bayat görünür. Yapılandırma ortam değişkenlerinden (`ROVER_ID`, `ROVER_MODE` gazebo|real, `MQTT_*`); sır kaynakta yoktur. Rover başına tek Gateway (aynı istemci kimliği).
- Komut köprüsü (navigate/stop/return_home/survey) bu dilimde yoktur ve `command/*` dinlenmez; R9'un geri kalanı ve Nav2 (R8) sırası korunur.
- `rover_bringup/scripts/record_demo_bag.sh`: Gateway girdileri + harita ürünleri + tarama + TF + `/clock`; ham LiDAR bulutu ve kamera hariç (~0.2 MB/s). Tekrar oynatma `docker/Dockerfile.ros` imajında yalnız `rover_gateway` derlenerek yapılır; kullanım `docs/07_ground_station/SIM_TELEMETRY_DEMO.md`.

Consequences:
- Ground Station backend/UI kod değişikliği olmadan Fake Rover yerine sim/bag verisini gösterir (doğrulandı: canlı headless sim ve bag → mosquitto 2.0.18 → `gs-backend` v0.1 → UI; backend reddi 0).
- 2D/3B harita MQTT'de yoktur; sunumda RViz'de gösterilir (3B aktarım T5).
- Headless yazılımsal render ~0.3× gerçek zamanda araç durumu seyrek gelir; gösterim kaydı GPU'lu GUI simülasyonla alınmalıdır.
- Broker kimlik doğrulaması/TLS hâlâ TBD; iki bilgisayarlı canlı gösterim yalnız ayrı, internete kapalı ağda yapılır.


## 2026-11-07 — R7 `rover_vehicle` Komut/LiDAR Tazelik Kilidi, Tarama Öz-Filtresi ve Gazebo Kapanışı (simülasyon)

Status: Accepted (Oğuzhan Elmas, Rover Core sahibi: "tamam devam edelim ozaman", MVP R7). Kilit duruşu `rover_vehicle` logunda `actuator zeroed: scan not fresh` WARN olarak (komut duruşu INFO) tarama ve komut yaşıyla görünür. ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 değişmez: `/sensors/lidar/scan`'in `rover_vehicle` tazelik amacı 1.4.0'da zaten tanımlıydı; `/vehicle/status`'a yalnız tanı anahtarları, taramanın önüne özel `/lidar_self_filter` öz-filtresi eklendi.

Context:
- ADR 2026-10-09: Humble Collision Monitor bayat kaynağı yok sayar ve isteneni geçirir (fail-open). `rover_vehicle` yalnız `/cmd_vel` bekçisine sahipti; LiDAR kesilince aktüatör sürmeye devam edebilirdi.
- Tarama yalnız gelmeyerek değil, eski damgayla da bayat olabilir (Humble fail-open senaryosu eski damgalı taramadır); geliş zamanına bakan bir kilit bunu kaçırır.

Decision:
- `rover_vehicle` `/sensors/lidar/scan`'e (`sensor_stream`) abone olur ve tazeliği **başlık damgasından** ölçer: en yeni damga `interlocks.scan_timeout_s`'ten (sim 0.3 s = 10 Hz'de üç kaçırılan tarama) eskiyse, aynı süreden fazla gelecekteyse (saat uyumsuzluğu) veya hiç tarama gelmediyse özel aktüatör komutu sıfırdır. Komut bekçisi (`watchdog.command_timeout_s` 0.5 s) aynen kalır; ikisi bağımsızdır, durma anında ve rampasızdır.
- Durdurmadan sonra devam rampalıdır: çıkış hızı yalnız `limits.max_*_accel` × periyot adımlarıyla büyür; hız düşürme ve durma asla sınırlanmaz. Böylece kilit kalkınca araç zıplamaz.
- `/vehicle/status` LiDAR kilidinde WARN "no fresh /sensors/lidar/scan: actuator command zeroed" (komut uyarısından önceliklidir); anahtarlar `scan_timeout_s`, `scan_age_s`, `lidar_interlock_stopped`.
- Tarama öz-filtresi: tam suit R7 sırasında `test_sim_mapping` öz-dönüş kontrolünü düşürdü; aynı hata `develop` `a47c507`'de de tekrarlandı (R7'den bağımsız). Kök neden: öne yatık LiDAR (x 0.68) önündeki dedektör işaretini (0.18 × 0.40 × 0.02 m, x 0.75; ön modül yer tutucusu) görüyor; üst yüzü tarama bandının alt sınırında (`base_link` z 0.03), 1.5 cm LiDAR gürültüsü noktaları banda sokuyor → aracın ~0.7-0.85 m önünde kalıcı sahte engel (R8'de Collision Monitor'ü durdururdu). Gerçek ön modül de aynı biçimde görüş alanında olacağından işaret gizlenmedi; C++ bileşeni `rover_navigation::LidarSelfFilter` (`src/lidar_self_filter.cpp`) `/sensors/lidar/points`'ten aracın kendi gövde + ön modül kutusunu (`scan_projection.launch.py` `sandbox_dimensions.yaml`'dan hesaplar, `map_projection` ile aynı formül) atar ve özel `/lidar_self_filter/points`'e yayınlar. Filtre ve `pointcloud_to_laserscan` tek `lidar_scan_container`'da bileşen olarak, süreç içi (sıfır kopya) çalışır; DDS üzerinden yalnız ham bulut geçer, yani R6'daki ile aynı yol. Başlık/damga korunur, yani filtre durursa tarama bayatlar ve kilit durdurur. Özel ad alanı `/glim_ros` gibi `namespace_policy.private_namespaces`'e eklendi; public wire değişmedi, ROS 1.4.0 kalır.
- Gazebo kapanış sızıntısı: öz-filtreden sonraki tam suitte lokalizasyon testi 2.0 m yerine 1.95 m yol aldı ve mapping testi 420 s'de zaman aşımına uğradı; tek başına koşunca 2.75 m ve geçiş. Süreç örneklemesi mapping testi sırasında **beş** `ign gazebo` sunucusunun aynı anda çalıştığını (~%1700 CPU, yük 45) gösterdi: upstream `ros_gz_sim/gz_sim.launch.py` Gazebo'yu `shell=True` ile başlatır, launch'ın SIGINT/SIGTERM'ü yalnız `/bin/sh`'a gider ve sunucu her testten sonra yetim kalır (`develop` `a47c507`'de job control'lü SIGINT ile yeniden üretildi; R2'den beri var, önceki suitler şansla geçiyordu). Aç kalan zincirde tarama bayatlayınca R7 kilidi aracı doğru biçimde durduruyordu. `rover_simulation/launch/world.launch.py` artık aynı `ruby ign gazebo ... --force-version 6` komutunu ve eklenti yolunu `shell=False` ile kendisi başlatır (GUI kipinde `ign` SIGINT/TERM'ü sunucu ve GUI çocuklarına iletir); Gazebo SIGINT'ten < 1 s sonra temiz çıkar. `test_sim_smoke.py`'ye test partition'ında Gazebo süreci kalmadığını denetleyen kapanış testi eklendi (eski launch'la düştüğü, yenisiyle geçtiği doğrulandı).
- Değerler `config/simulation/vehicle_model.yaml` (`sim_vehicle_v0.2`) içinde simülasyon yer tutucusudur. `hardware_interfaces.yaml`'daki fiziksel değerler TBD kalır; fiziksel hareket kapısı (sürücü kimliği, E-stop, Nisa'nın elektrik kabulü, tezgah ölçümü) değişmez.

Consequences:
- `rover_bringup/test/test_freshness_interlock.py` (Gazebo'suz, gerçek Humble Collision Monitor): eski damgalı taramada Collision Monitor 0.2 m/s geçirirken aktüatör 0; taze taramayla monoton rampalı devam; tarama kesilince 0.19-0.26 s'de, komut kesilince 0.45-0.46 s'de durma (beş koşu). Son tam suit: 103 test, 0 hata, 2 atlanan (İlker'in Git dışı model gerektiren testleri); mapping testinde 1472 komutlu örnekte 0 kilit duruşu (yeni eşik ≤ %1). `demonstrate_humble_stale_scan_fail_open.sh` senaryosu artık `rover_vehicle` çıkışında durmuş gözlenir.
- Canlı Gazebo (GUI, ağaçlık açıklık): sürüşte tarama yaşı ortanca 40 ms, en fazla 64 ms, sim tarama aralığı en fazla 128 ms, 150 örnekte 0 yanlış durma; `pointcloud_to_laserscan` öldürülünce 0.22 s'de aktüatör 0, araç hızı 0, durum WARN; yeniden başlatınca 0.58 s'de rampalı devam.
- Tarama hattındaki her kesinti (LiDAR sürücüsü, `pointcloud_to_laserscan`, TF) aracı durdurur; bu bilinçli fail-closed davranıştır. Gerçek zaman oranı düşük sim veya ağır yükte tarama yaşı eşiğe yaklaşırsa ölçülüp değer ADR ile değiştirilir; sessizce gevşetilmez.
- Öz-filtre neden bileşen (ölçüldü, headless, gerçek zaman oranı ~0.33, kare sürüş, 150 bulut): ayrı Python düğümü taramaya +100 ms (rclpy `uint8[]` setter'ının bayt bayt doğrulaması; düzeltince +30 ms) ekledi ve yük altında bulut kaybetti → 0.3-0.4 s tarama boşlukları, mapping testinde 1475 komutlu örnekte 16-54 sıfır çıkış (her biri `actuator zeroed: scan not fresh`), rota koşudan koşuya değişti ve duyarlılık 0.786'ya düştü. Ayrı C++ süreci gecikmeyi düzeltti ama ek 2.7 MB DDS atlamasında yine 4/150 tarama kaybetti. Bileşen + süreç içi: tarama 150/150, en büyük boşluk 0.1 s; tarama yaşı ortanca 60 ms, en fazla 96 ms (eşik 0.3 s); canlı sürüşte 95 örnekte 0 sıfır; konteyner öldürülünce 0.50 s (duvar) içinde durma, yeniden başlatınca 1.28 s'de rampalı devam. Kutunun içindeki gerçek nesneler (ön tamponun 0.25 m önüne kadar, mast yüksekliğine kadar) taramada görünmez; R8 Collision Monitor ayak izi bu kutuyu kapsamalıdır. Gerçek modül/gövde kutusu Mekanik CAD/as-built ile güncellenir.
- Rampa R4 sürüş/dönüş testlerini değiştirmez (1 s altında hedef hıza ulaşır); Nav2 hız profiliyle etkileşimi R8'de ölçülür.


## 2026-11-07 — R6 Harita Denetimi: Canlı 3B Harita, Tarama-Sayısı Kanıtı ve 20 m Menzil

Status: Accepted (Oğuzhan Elmas: "lidar bulutu anlık gösteriyordu ama gördüğü şeyleri haritalamıyordu, sonra bir anda daha önce gördüğü yerler geliyordu ... bana pek sağlam gelmedi, adam akıllı kontrol edelim"). ROS 1.4.0 içinde: `/mapping/points` topic/tip/frame/QoS aynı, yalnız üretici `lio_map_bridge` → `map_projection`.

Context (ölçülmüş denetim, GUI sim, ağaçlık açıklık):
- `/mapping/points` 40 s'lik, görülmemiş alana 5 m sürüş içeren denemede hiç güncellenmedi: GLIM global haritayı yalnız alt harita tamamlandığında ve ≤ 10 s'de bir yayınlar; köprü yalnız bunu aktarıyordu.
- `/mapping/map` ~1.1 s'de bir düzenli büyüyordu; `map -> odom` en büyük adımı 0.5-0.8 cm / ≤ 0.3°; dönüşte tarama-TF zamanlaması doğru (ofset 0'da ağaç gövdesi yüzeyine ortanca 2.4 cm, ±50 ms'de > 40 cm); `map -> base_link` roll/pitch hatası ≤ 0.1°.
- Yanlış dolu hücreler geçiciydi (yeniden bakıldığında o hücrelerde bant dönüşü yoktu) ama nokta sayan birikim hiç unutmadığı için kalıcı oluyordu. Mesafeye göre kesinlik 0-10 m 1.00, 10-15 m 0.99, 15-20 m 0.94, 20-30 m 0.67: menzil kenarında zemin görünmüyor ve taç altı "zemin" sanılıyordu.
- Yan bulgu: inert hedef işaretlerinin dördü de (0, 0)'daydı; `ros_gz_sim create` SDF içindeki model pozunu kendi varsayılan orijiniyle eziyordu (R3'ten beri; dedektör doğru konumları kullanıyordu, yalnız görsel işaret hatalıydı).

Decision:
- `/mapping/points` artık `map_projection`'ın canlı voksel haritasıdır (0.2 m × 0.1 m, ≥ 2 taramada dönen vokseller, zemin dahil, ~1 Hz). GLIM'in döngü kapatmalı global haritası özel `/glim_ros/map`'te kalır (R13 harita kaydı için aday).
- Kanıt nokta değil tarama sayılır: hücre, bandı ≥ 3 taramada ve hücreyi gözleyen taramaların ≥ %30'unda dönerse doludur; geçici hatalar sonraki gözlemlerle oylanıp silinir.
- Menzil 25 → 20 m; yerel zemin 1 m, gerekirse 5 m ve 11 m pencerelere düşer (taç altı ve menzil kenarı).
- İnert işaretler `create -x/-y/-z` ile yerleştirilir.
- Kapanış yarışı: tam suitte bir kez `map_projection`, tekrar avında `sim_imu_adapter` SIGINT sonrası `RuntimeError: Unable to convert call argument to Python object` ile (exit 1) öldü (Humble `rclpy` `take_message`, bağlam yıkılırken). Rover Core Python düğümleri (`map_projection`, `lio_map_bridge`, `sim_imu_adapter`, `synthetic_ground_detector`, `rover_vehicle_node`, `localization_error_monitor`) bu `RuntimeError`'ı yalnız `rclpy.ok()` false iken yutar; çalışırken yine yükseltir. Düzeltme öncesi 2-4 koşuda bir görülen hata, sonrasında 6/6 koşuda yok. `map` frame'i oluşmadan gelen taramalar sessizce atlanır; görülmemiş hücrelerin `inf - inf` uyarıları bastırıldı.
- `test_sim_mapping.py`: `/mapping/points` yayıncısı `map_projection` ve 3 sim-saniyede ≥ 2 güncelleme (canlılık); başlangıçtan 15 m içinde kesinlik ≥ 0.95; 10 m içinde gözlenen gerçek nesnelerin ≥ %80'i haritada.

Consequences:
- Denetim sonrası stres sürüşü: genel kesinlik 0.976 (0-10 m 1.00, 10-15 m 0.996, 15-20 m 0.959, 20-30 m 0.907), 10 m içi duyarlılık 0.89 (kaçanlar engel bandının altında kalan küçük kayalar). Uzak (15-20 m) duyarlılık ~0.7'dir; araç yaklaştıkça artar.
- Canlı voksel harita da döngü kapatma düzeltmelerini geçmişe uygulamaz; GLIM sapması bu sahnede santim düzeyindedir. Gerçek arazide uzun görevlerde kayma ölçülmeli.
- Havada eğik levha olan sim rampası 2D'de kısmen dolu/kısmen boş görünür; rampa davranışı R8'de ayrıca ölçülür.


## 2026-11-07 — R6 2D/2.5D Harita Projeksiyonu ve LiDAR-Kamera Montaj Düzeltmesi

Status: Accepted (Oğuzhan Elmas, Rover Core sahibi: "tamam devam edelim"; görüntüdeki hatayı "buna bir bak ve düzelt"). ROS contract 1.4.0 içinde kalır: yalnız 1.4.0 ADR'sinde "sonraki dilim" diye bırakılan `/mapping/map` ve `/mapping/traversability` üreticisi adlandırıldı; topic/tip/frame/QoS değişmedi.

Context:
- GLIM'in kayıt girdisinden zemin bandı çıkarıldığı için GLIM haritasında zemin yoktur; 2.5D geçilebilirlik zemin ister.
- Oğuzhan'ın RViz görüntüsünde aracın önünde dikey bir nokta levhası vardı. Ölçüm: her taramada ~5.300 nokta (bulutun ~%10'u) sensörden 0.10-0.30 m'de, yani LiDAR aracın kendi gövde üstünü ve kamerasını görüyordu. Öne yatık yarımkürenin görüşü sensörden geçen dikey düzlemde başlar; montaj varsayımı (x 0.55) gövde ön kenarının (0.65) 10 cm gerisindeydi. Bu öz-dönüşler 2D taramada aracın ~0.6 m önünde kalıcı engel üretiyor, R8'de Collision Monitor'ü sürekli durdururdu. Önündeki yoğun kırmızı alan ise doğru yükseklikte düz zemindir (bu sensör pozunda halkaların çoğu ilk birkaç metreye düşer).

Decision:
- `rover_navigation/scripts/map_projection.py` (`launch/lio_mapping.launch.py` içinde, `config/map_projection.yaml`) ham `/sensors/lidar/points`'i GLIM-düzeltmeli `map -> base_link` TF ile `map`'e yerleştirir; aracın kendi gövde kutusu (`sandbox_dimensions.yaml`'dan) atılır. 0.2 m hücre, 60 × 60 m ızgara; hücre başına en düşük dönüş ve 0.1 m dikey bant sayaçları. Yerel zemin 1 m penceredeki en düşük dönüştür; bu, 5 m penceredekinden 1.2 m'den fazla yüksekse (taç altı) geniş pencere kullanılır. `/mapping/map`: zeminin 0.15-1.2 m üstünde ≥ 3 dönüş = 100; hücrenin kendi en düşük dönüşü zeminse 0; aksi -1 (taç altı dahil, asla "boş" değil). `/mapping/traversability`: 1 m yumuşatılmış zemin eğimi / 20° + tekrarlı 0.10-0.15 m pürüz × 0.3, eğim ≥ sınır ve engeller 100, -1 bilinmiyor. Eşikler araç kabiliyeti ölçülmediği için sim yer tutucusudur. GLIM döngü kapatma düzeltmeleri önceden doldurulmuş hücrelere geri uygulanmaz. Callback'lerde beklenmez.
- LiDAR montaj varsayımı gövde ön kenarının hemen önüne alındı (`lidar_link` x 0.68, `sandbox_v0.5`); ön kamera aynı rijit mastta LiDAR'ın üstüne/arkasına (0.64, 0, 0.54) alındı ki ne LiDAR'ın görüş düzleminin önünde kalsın ne de LiDAR gövdesi kameranın düşey görüşüne (±29.4°; LiDAR üstü 47.7° aşağıda) girsin. Toplam yükseklik yer tutucusu 0.70 m. Kesin konum Mekanik CAD'e bağlıdır; gerçek montajda da sensör düzleminin önünde gövde/kamera kalmamalı ya da öz-filtre gerekir.
- Hesaplama kanıtı (GUI sim, 16 çekirdekli geliştirme hostu, sürüş sırasında `ps`): GLIM ~%177 CPU / ~300 MB, `map_projection` ~%51 / ~98 MB, `lio_map_bridge` ~%30 / ~52 MB, `pointcloud_to_laserscan` ~%6; Gazebo sunucu+GUI ~%330. Jetson ölçümü yoktur.

Consequences:
- `test_sim_mapping.py` 2D ızgaraların sözleşmesini, test-only dünya geometrisine göre doluluk kesinliğini (≥ 0.85, 0.5 m), büyük kutunun görülmesini, başlangıç alanının boş ve düşük maliyetli olmasını ve taramada araç zarfı içinde dönüş olmamasını (öz-dönüş regresyonu) eşikli denetler.
- Harita kaydetme/sürümleme R6'dan sonraki survey işine (R13) taşındı; GLIM kapanışta kendi dökümünü çalışma dizinine yazar.
- `map_projection` Python/numpy'dır; Jetson'da yük ölçülmeli, gerekirse C++'a taşınır.


## 2026-11-07 — Alan sahiplerine günlük karar ve develop teslim yetkisi

Status: Accepted by Oğuzhan Elmas ("benim onayımı kaldır ki daha rahat devam edebilsinler").

Karar: [DECISION_AUTHORITY.md](docs/01_team/DECISION_AUTHORITY.md) ekip yetki matrisi yürürlüktedir. Zeynep/İlker/Baran/Nisa/Ahmet ve Oğuzhan kendi alanındaki rutin geliştirme, test, yerel ortam ve `develop` teslimi için kaptan izni beklemez. Paylaşılan wire/TF/safety arayüzü için ilgili alan sahipleri ADR + uyumluluk kanıtı üretir; kaptanın kişisel imzası genel şart değildir. `main` release, fiziksel enerjilendirme/hareket, satın alma ve dış saha kapıları kendi ayrı yetki ve kanıtıyla korunur. Bu ADR ROS 1.4.0, MQTT 1.1.0 veya payload 1.0.0'ı değiştirmez.


## 2026-11-04 — R6 LiDAR-Inertial Haritalama (GLIM) ve ROS Contract 1.4.0

Status: Accepted by Oğuzhan Elmas (C yolu: "en yakını c seçeneği ile yap"; contract değişikliği: "gerekiyorsa yap"; "şimdi ne yapman gerekiyorsa onu yap")

Context:
- R6 core 3B haritayı ve `map -> odom` sahibini belirlemeliydi. `EXP_SLAM_003` GLIM'in Airy 96 aday montajıyla LiDAR-IMU dönüşümünün doğru çalıştığını, ağaçlık-kayalık açıklıkta ve zemin bandı kırpılmış seyrek sahnede santim düzeyinde izlediğini gösterdi; aynı rotada palet+IMU EKF 0.32 m kaydı.
- GLIM her zaman kendi `map -> odom -> base` TF'ini yayınlar; kapatma seçeneği yoktur. 1.3.0 contract'ı `map -> odom`u SLAM Toolbox'a, `/sensors/lidar/scan`'i `lidar_link`'e veriyordu; öne yatık LiDAR'da `lidar_link` düzlemi dikeydir.
- Canlı entegrasyonda iki tuzak bulundu: (1) callback içinde bekleyen TF sorgusu tek iş parçacıklı rclpy düğümünde `/tf` işlemeyi aç bırakıp tamponu ~1.7 s geride tuttu; (2) include edilen launch'lar aynı `params_file` argümanını paylaştığı için tarama düğümü EKF yapılandırmasını aldı.

Decision:
- ROS contract **1.4.0**. `map -> odom` mapping/slam_localization modlarında yalnız `lio_map_bridge`'indir: T_map_base (GLIM pozu, `map` = GLIM dünya frame'inin `base_link` başlangıcına kaydırılmış hali) × ters(EKF `odom -> base_link`). Lokal EKF `odom -> base_link` sahibi olarak kalır (palet + IMU; GLIM bozulursa sürekli). Gelecek GNSS-global modunda `lio_map_bridge` TF'i kapatılır.
- GLIM 1.2.2 (CPU) `rover_navigation/launch/lio_mapping.launch.py` ile `glim_*` frame adları ve `/tf`, `/tf_static` → `/glim_ros/tf*` remap'iyle çalışır. `/glim_ros` (`/sim` gibi) özel uygulama alanıdır; yalnız `lio_map_bridge` tüketir. Çalışma zamanı GLIM config'i `config/glim/` + launch'ta `sandbox_dimensions.yaml`'dan türetilen LiDAR-IMU dönüşümü ve zemin bandı kırpması (`ground_band_m` 0.225, `EXP_SLAM_003`) + `lidar_timing` (`frame` Gazebo, `per_point` zaman damgalı sürücü). Alt harita başına anahtar kare 15 → 5 (yavaş paletli araç; sim ayarı).
- `lio_map_bridge` ayrıca `/localization/pose` (frame `map`, GLIM kovaryansı) ve `/mapping/points` (GLIM global haritası `map`'te, GLIM güncelledikçe ≤ 10 s'de bir) üretir. Ani `map -> odom` sıçramalarını (0.5 m / 0.17 rad) reddeder, 20 ardışık tutarlı güncellemeden sonra kabul eder (döngü kapatma). Callback'lerde beklemez; GLIM pozu TF'ten ileride kalırsa zamanlayıcıda yeniden dener.
- `/sensors/lidar/scan` `pointcloud_to_laserscan` ile `base_link`'te seviye dilimdir (zeminden 0.15-1.0 m, 0.4°), Collision Monitor ve R7 tazelik kilidi içindir, SLAM girdisi değildir; gözlenmeyen yönler +inf'tir. `/mapping/map` artık 3B harita projeksiyonudur (üretici sonraki R6 dilimi); SLAM Toolbox canonical değildir.
- MQTT 1.1.0 ve payload 1.0.0 değişmez; Gateway ve Ground Station etkilenmez.

Consequences:
- `compatibility/{topic_contract,frames,versions}.yaml`, Interface v1, TF kuralları, ROS2 arayüz belgesi, sistem mimarisi ve paket README'leri güncellendi; validatör yeni sahipliği, özel alanı ve tarama frame'ini kontrol eder. `test_sim_mapping.py` tek `map -> odom` yayıncısını, `/localization/pose` ve tarama sözleşmesini, kare rotada eşikli GLIM doğruluğunu ve `/mapping/points`'i doğrular.
- `/mapping/points` best-effort ve seyrek yayınlandığı için geç bağlanan tüketici ilk haritayı bekler; 3B aktarım T5'te ele alınır. GLIM CPU modunda çalışır; Jetson CUDA sürümü ve saha performansı ölçülmedi. Tamamen açık düz alanda LiDAR odometrisi zayıflar; sağlık kapısı ve EKF bunu sınırlar, ölçümü açıktır.
- R6 kalan işi: `/mapping/map` ve `/mapping/traversability` projeksiyonları, harita kaydetme/sürümleme ve tam `EXP_SLAM_001`.


## 2026-11-04 — R6 Sim Arazisi ve Yatık LiDAR'da Zemin Bandı Bulgusu

Status: Accepted by Oğuzhan Elmas ("şimdi sonraki adıma geç": önerilen gerçekçi arazi adımı)

Context:
- `EXP_SLAM_003`: kusursuz düz sim zemininde GLIM yerinde dönüşü bastırdı. Gerçek toprak dokusu olmayan zemin sim'e özgü bir yapaylıktı; ancak deneyler ana nedenin öne yatık yarımküre montajında zemin noktalarının sensöre sabit deseni olduğunu gösterdi (zemin bandı çıkarılınca 0.031 m / 0.95°, EKF 0.341 m).

Decision:
- `ika_survey_field` dünyasına derleme sırasında sabit tohumla üretilen, yalnız görsel mikro-rölyef (`rover_simulation/config/terrain_relief.yaml`, `terrain_relief_v0.1`: -3/+6 cm dalgalanma ve toprak topakları, 34 × 34 m) ve test rotaları/hedefler/engeller/rampa koridoru dışında 12 kısmen gömülü çarpışmalı kaya eklendi. Fizik zemini düz düzlem olarak kalır; böylece R1-R5 araç dinamiği ve testleri etkilenmez. Mesh repoya konmaz; `generate_terrain_relief.py` CMake ile üretir ve `share/rover_simulation/models` altına kurar; `world.launch.py` `IGN_GAZEBO_RESOURCE_PATH`'e ekler. İnert hedef işaretleri ve alan çizgileri rölyefin üstüne (z 0.065 m) alındı.
- Ek (2026-11-04, Oğuzhan: "ağaçlık kayalık toprak bir alan"): dünya `terrain_v0.2_wooded_rocky_clearing`'e yükseltildi. `config/terrain.yaml` + `generate_terrain.py` hem 50 × 50 m görsel rölyefi hem de çarpışmalı 162 ağaç (alanda 12, 16-26 m orman halkasında 150), 90 çalı ve 140 kaya (köşeli/yuvarlak) içeren tek statik modeli sabit tohumla üretir. Başlangıç bölgesi (5 m), inert hedefler ve onlara giden koridorlar, rampa yaklaşımı ve elle konmuş engeller boş tutulur; test bunu doğrular. Elle konmuş 12 kaya kaldırıldı. Bu ortamda GLIM zemin kırpmasız da 4 mm / 0° bitirdi (`EXP_SLAM_003` eki).
- R6 GLIM entegrasyonu için yön: yatık montajda zemin bandı (`imu` frame'inde araçla birlikte eğilen, zeminden ~0.22 m'ye kadar) LiDAR odometri eşleştirmesine girmez; zemin noktaları harita/geçilebilirlik için ayrı tutulur. Kesin değer ve sağlık kapısı R6 haritalama ADR'sinde.

Consequences:
- Rölyef ve kaya konumları gerçek bir test alanının ölçümü değildir (`not_site_survey`). Görsel rölyef nedeniyle paletler en fazla 6 cm görsel olarak zemine gömülü görünebilir.
- Görüşte zemin dışında yapı olmayan tamamen açık alanda LiDAR odometrisi IMU'ya kalır; lokal EKF (palet + IMU) `odom -> base_link` sahibi olarak korunmalı ve GLIM bir sağlık kapısından geçmelidir. Bu, Airy'nin öne yatık montaj kararı için de fiziksel test edilmesi gereken bir risktir (Ahmet/Oğuzhan, TURAN sensör tasarımı kanıt kapısı 2/4).
- ROS 1.3.0 / MQTT 1.1.0 / payload 1.0.0 değişmedi.


## 2026-11-04 — R6 Gerçek Tanka Hizalama: Ölçülmüş Dış Zarf, Airy 96 Aday LiDAR ve GLIM İmajı

Status: Accepted by Oğuzhan Elmas ("sistemi gerçek tankımıza en yakın şekilde simülasyonda inşa edelim ... C seçeneği"; GLIM PPA kurulumuna "izin veriyorum"; ölçüleri bizzat bildirdi). Bu ADR R6'nın ilk dilimidir; haritalama TF sahipliği ve `/sensors/lidar/scan` frame değişikliği ayrı R6 haritalama ADR'sinde (ROS contract 1.4.0 adayı) karara bağlanır.

Context:
- Oğuzhan, sonradan değiştirmek zorunda kalmamak için simülasyonun gerçek tanka en yakın kurulmasını ve R6 için LiDAR-inertial (C) yolunu seçti.
- Tankın dış zarfı Oğuzhan tarafından bildirildi: önden arkaya 1300 mm, palet dışından palet dışına 772 mm, tankın üstünden paletin altına 486 mm. Ölçüm yöntemi/belirsizliği kayıtlı değil; CAD/as-built değildir.
- TURAN tasarımı RoboSense Airy 96'yı öne yatay (kubbe ekseni +X) aday olarak koyar. Üretici kılavuzu: 96 kanal, 360° × 0-90°, 0,4°/0,947° çözünürlük, 10 Hz, 0,1 m kör bölge, 60 m (%10'da 30 m), 1,5 cm (1σ), dahili IMU, PTP/gPTP, `rslidar_sdk` ([kılavuz](https://robosense-robotics.github.io/product-manual/en/Airy/), 2026-11-04 erişim, revizyon gösterilmiyor).
- LIO adayları karşılaştırıldı (2026-11-04, GitHub/doküman kanıtı): GLIM (MIT; sensörden bağımsız; döngü kapatma ve `glim_ext` GNSS modülü; Ubuntu 22.04 ve Jetson Orin/JetPack 6.1'de test; koide3 PPA'da Humble için AMD64/ARM64 CPU ve CUDA ikilileri) ile FAST-LIO ROS2 dalı (GPL-2.0; yalnız Livox/Velodyne/Ouster ön işleme; döngü kapatma yok). KISS-ICP, FAST-LIO, LIO-SAM Humble apt'te yok. GLIM her zaman kendi `map -> odom -> base` TF'ini yayınlar; özel frame adları ve özel TF topic'i ile yalıtılması gerekir.

Decision:
- `config/simulation/sandbox_dimensions.yaml` (`sandbox_v0.4`) üç ölçümü `as_is_measurements` olarak kaydeder; zarf uzunluk/genişlik/gövde yüksekliği bunlara eşittir ve şasi tepesi ölçülen gövde tepesine denk gelir. Palet genişliği/yüksekliği, yerden yükseklik, kütleler ve bütün sensör montajları açıkça yer tutucu/varsayım kalır. Dosya `simulation_only` kalır.
- Sim LiDAR `sensor_models.yaml` (`sim_sensors_v0.3`) içinde Airy 96 aday datasheet profilidir (`candidate_datasheet_not_selected_or_calibrated`): 96 × 900 ışın, 0-90° dikey, 0,1-60 m, 1,5 cm gürültü, 10 Hz. Modellenmeyenler (nokta başı zaman, hareket bozulması, yansıtıcılığa bağlı menzil, dahili IMU) dosyada listelenir. `lidar_link` kısa üst-ön taşıyıcıda kubbe ekseni öne bakacak şekilde pitch +90° monte edilir; arka anlık kör alan bilinçli olarak simüle edilir. Konum, Ahmet'in CAD'i gelene kadar varsayımdır.
- `Dockerfile.sim` GLIM 1.2.2 CPU paketlerini (gtsam_points 1.2.2) sabit sürümle koide3 PPA'dan kurar; Jetson imajı ileride aynı sürümün CUDA paketini kullanır. Önceki imaj `ika-dev-sim:pre-r6-ffca552` olarak yerel yedektir.
- Topic, frame adı, QoS, MQTT ve payload sözleşmeleri değişmez (ROS 1.3.0 / MQTT 1.1.0 / payload 1.0.0). Değişen yalnız `robot_state_publisher`'ın sahip olduğu simülasyon montaj pozları ve sensör parametreleridir.

Consequences:
- Model boyu 1,0 → 1,30 m, eni 0,70 → 0,772 m oldu; Collision Monitor sim poligonu, dedektör ofseti (0,75 m) ve elle kontrol listesi buna göre güncellendi. R1-R5 testleri yeni modelle yeniden koşulmalıdır.
- Yatırılmış LiDAR'da `lidar_link` düzlemindeki 2D tarama dikey olur; `topic_contract.yaml`'daki `/sensors/lidar/scan` frame'i (`lidar_link`) R6 haritalama ADR'sinde yeniden ele alınacaktır. R7 tazelik kilidi ve Collision Monitor bu kararı bekler.
- Simülasyon Airy 96'nın kalibrasyonu, performansı veya fiziksel montaj uygunluğu iddiası değildir; Airy hâlâ aday, BOM'da `requirement_only`. Her geliştirici sim imajını bir kez yeniden derlemelidir.


## 2026-11-04 — TURAN Modüler Ürün Yönü ve Sözleşme Değişikliği Kapısı

Status: Oğuzhan'ın güncel **ürün/tasarım yönü kabul edildi**; yeni donanım, yazılım özelliği veya wire contract kabulü değildir.

Context:
- Önceki SDP mimarisi tek sabit görev aracını ve minimum tek ön RGB kamera sözleşmesini anlatıyordu. Oğuzhan artık TURAN Robotics markası altında modüler TURAN İKA ve TURAN Ground ürün yönünü belirledi.
- Kısmi fiziksel platform reported-present/unverified; sensörler, modül donanımı, CAN tanıma, panorama, RTK ve 3B map aktarımı uygulanmış değildir. Okul yazılım gösterimi simülasyonda doğrulanır.

Decision:
- `IKA` repo adı korunur; TURAN Robotics (Engineering the Future of Autonomy) güncel ekip markası, TURAN İKA ürün ve TURAN Ground yer istasyonudur. BÖRÜ tarihsel bağlamdır.
- Ürün üç parçadır: sabit paletli platform, sabit temel algılama/otonomi ve çıkarılabilir ön görev modülleri. Temel navigasyon modülsüz çalışır; ilk fiziksel modül hedefi zemin araştırmasıdır. Robot kol/Drone Dock ileriki ürün fikridir, mevcut SDP kabulü değildir.
- Tek ana LiDAR adayı RoboSense Airy 96'dır. Kısa rijit üst-ön taşıyıcıda yarımküresi öne bakacak yaklaşık yatay montaj hedeflenir; arka anlık kör alan ve modül örtmesi ayrıca test edilir. Önceki Fairy 48/Unitree L2 araştırması tarihsel kalır. UM982 çift onboard antenli alıcı adaydır; önde/arkada ölçülen boyuna baseline ile heading, ayrı correction kaynağı ile RTK konum birbirine karıştırılmaz.
- Çoklu RGB kamera/panorama ve daha geniş renkli 3B harita **ürün hedefi** olarak kaydedilir. Mevcut minimum tek ön RGB ROS contract'ı yürürlüktedir. Ek kamera frame/topic'leri, modül status/protokolü, heading verisi, yeni görev komutları ve 3B transfer protokolü ancak ayrı ADR + canonical ROS/MQTT/schema/example/test revizyonuyla yürürlüğe girer.
- Modül tasarımında durdurulmuş/enerjisiz değişim, mekanik kilit/health/kalibrasyon kapısı, ayrı korumalı güç, CAN veya uygun veri taşıma ve ölçülmüş Nav2 footprint/sürat profili gerekir. Bugünkü sentetik dedektör fiziksel modül varlığı kanıtı değildir.
- İlker ve Baran AI/Perception, Zeynep Ground, Nisa Electrical, Ahmet/Sümeyye Mechanical, Oğuzhan Rover Core rol haritası korunur. Pasted rol notundaki eski İlker/Baran otonomi dağılımı superseded'dır.

Consequences:
- Ürün gereksinimleri [TURAN ürün mimarisi](docs/00_overview/TURAN_PRODUCT_ARCHITECTURE.md), [sensör/GNSS](docs/03_hardware/TURAN_SENSOR_AND_GNSS_DESIGN.md), [modül standardı](docs/09_modules/module_standard.md) ve [Ground](docs/07_ground_station/TURAN_GROUND_REQUIREMENTS.md) ile takip edilir.
- Mevcut Architecture Freeze Humble/Jammy/Fortress/CycloneDDS, ROS 1.3.0, MQTT 1.1.0, payload 1.0.0 ve Fake/Gazebo/Physical parity değişmez. `CURRENT_HARDWARE_STATE.md` fiziksel gerçekliğin otoritesidir; hedefler envanter veya kabul kanıtı değildir. Güvenlik terimleri ve fiziksel E-stop kapıları gevşetilmez.


## 2026-10-28 - Local EKF Inputs and Simulated IMU Covariance

Status: Accepted for MVP R5 (Oğuzhan Elmas: "devam edebiliriz"); input selection proposed by ekip and open to Oğuzhan's review

Context:
- `compatibility/frames.yaml` gives `odom -> base_link` exclusively to the `robot_localization` local EKF, with `/localization/odometry` as its output. Wheel/sim odometry is an input only.
- Gazebo Fortress bridges `sensor_msgs/Imu` with all-zero covariance; `robot_localization` floors that to near-perfect certainty, which would make the filter overconfident. Its IMU orientation also includes an absolute world yaw that a physical IMU may not provide (IMU model and magnetometer are TBD).
- `robot_localization` 3.5.4 subscribes with sensor-data QoS, so the best-effort contract streams connect directly.

Decision:
- `rover_localization/config/local_ekf.yaml` (node `local_ekf`, `ekf_node`, 30 Hz, 3D mode because of ramps and core 3D mapping) fuses track-odometry body velocities `vx vy vz vyaw` and IMU `roll pitch` plus body rates. Integrated odometry pose and absolute IMU yaw are never fused. `odometry/filtered` is remapped to `/localization/odometry`; `publish_tf: true` and nothing else in bringup publishes `odom -> base_link`.
- The same file serves Fake/Gazebo/Physical; measurement trust comes from each input's own covariance. Process noise stays at robot_localization defaults until hardware experiments justify a change.
- The IMU bridge now goes to simulation-private `/sim/sensors/imu/raw`; `rover_simulation/sim_imu_adapter.py` republishes the contract `/sensors/imu/data` with diagonal covariance from `config/simulation/sensor_models.yaml` (revision `sim_sensors_v0.2`, adds a conservative `reported_orientation_stddev_rad`), the way a physical driver reports its own noise.
- `print_diagnostics: false`: `/diagnostics` is not a contract topic; EKF health is judged by `/localization/odometry` freshness until a diagnostics ADR exists. robot_localization's diagnostic updater still creates the `/diagnostics` publisher, so tests treat it as ROS infrastructure like `/rosout`; no project node may consume it as a contract stream.
- Acceptance thresholds for the Gazebo comparison are recorded in `EXP_SLAM_002` (`EXP_SLAM_001` stays reserved for R6 mapping).

Consequences:
- ROS contract 1.3.0, MQTT 1.1.0 and payload 1.0.0 are unchanged; no new canonical topic or frame. `/sim/sensors/imu/raw` joins the `/sim/*` simulation-private namespace.
- Track-odometry slip on turns is corrected by the IMU yaw rate; without absolute heading the EKF yaw drifts slowly by design. `map -> odom` (R6 SLAM) removes the long-term drift.
- A physical IMU driver that reports zero covariance must be fixed at the driver/adapter boundary, not by changing the EKF inputs.

## 2026-10-28 - Real Tracked-Vehicle Physics in the Simulation Image

Status: Accepted by Oğuzhan Elmas (asked to build the contact-surface DART and use real track physics; kinematic body drive is the fallback only if that fails)

Context:
- MVP R4 drives the canonical tracked rover with Gazebo Fortress `TrackedVehicle` + `TrackController`. In the stock `ika-dev-sim` image neither our rover nor the upstream `tracked_vehicle_simple.sdf` example moved: Jammy's DART 6.12.1 lacks `dart/constraint/ContactSurface.hpp`, so the ign-physics 5.4.0 dartsim plugin is compiled without `DART_HAS_CONTACT_SURFACE` and silently ignores track surface motion. Wheeled `diff_drive` worked, so general physics was fine.
- Separately, sdformat applies `<gazebo reference>` friction (`mu1`/`mu2`/`fdir1`) only to collisions whose names contain the link name; the R1 track collisions did not, so they had no friction direction.

Decision:
- `docker/Dockerfile.sim` builds upstream DART `v6.13.2` into `/opt/dart613` and rebuilds only the ign-physics dartsim plugin from the exact installed release (`ignition-physics5_5.4.0`) against it, replacing the system plugin. The build fails if the installed ign-physics version drifts, if `ContactSurface.hpp` is not detected or if the plugin has unresolved libraries.
- Upstream DART 6.13 applies surface motion with the opposite sign to the gz DART fork Fortress targets; `TrackController` receives `track_orientation` yaw π from `config/simulation/vehicle_model.yaml` so +x is forward.
- Track collisions are named `<side>_track_*` so track friction reaches SDF.
- rover_vehicle's Gazebo adapter uses the simulation-private `/sim/vehicle/cmd_vel` and `/sim/vehicle/odometry` bridge channel (the `/sim/*` namespace now covers Gazebo-only adapters as well as test ground truth; production autonomy/perception/Gateway/Ground Station code still never consumes it). Contract topics `/cmd_vel`, `/sensors/odometry/wheel`, `/vehicle/status` and `/vehicle/battery` are owned by `rover_vehicle`.
- Generic drive limits/watchdog/friction/covariance live in simulation-only `config/simulation/vehicle_model.yaml`.

Consequences:
- Every developer must rebuild the sim image/devcontainer once (about 10-15 minutes extra for the DART build). The previous image is not motion-capable for tracks.
- Fidelity stays L1: track friction/slip are placeholders, not measured terrain behaviour. A future Gazebo/DART upgrade must re-check the sign convention and may drop the custom build.
- ROS contract 1.3.0, MQTT 1.1.0 and payload 1.0.0 are unchanged.

## 2026-10-28 - Simulation Sensors, Private Ground-Truth Channel and Fortress Workarounds

Status: Accepted by Oğuzhan Elmas (MVP R3; generic simulation defaults approved with "devam et")

Context:
- MVP R3 needs simulated LiDAR, IMU, GNSS, front camera and a synthetic ground detector on the frozen ROS contract before any real sensor exists.
- The synthetic detector must know where the detector head is relative to inert virtual targets; `odom`/`map` TF does not exist until R5/R6, and `SYNTHETIC_GROUND_DETECTOR.md` requires ground truth to stay on a test-only channel.
- Gazebo Fortress 6.18 behaviours observed on 2026-10-28: ign-transport 11 honours only `IGN_PARTITION`; ign-sensors 6 applies NavSat horizontal noise to latitude/longitude in degrees; `ros_gz_bridge` publishes reliable QoS unless overridden.

Decision:
- Generic sensor parameters live in one simulation-only file, `config/simulation/sensor_models.yaml` (16-channel 360° LiDAR 10 Hz, 1280×720 90° camera 15 Hz, IMU 100 Hz, GNSS 5 Hz with metre noise, simulation-only world georeference). They are not datasheet values.
- Gazebo sensor topics are internal (`/ika/...`); the bridge exposes only exact contract names. Bridge publisher QoS is derived at launch from `topic_contract.yaml` + `qos_profiles.yaml`.
- `/sim/*` is a reserved simulation-private, test-only ROS namespace. `/sim/ground_truth/odometry` (`nav_msgs/msg/Odometry`, frame `sim_world` -> `base_link`, never bridged to `/tf`) feeds the synthetic detector adapter and evaluation/tests only. Autonomy, perception, Gateway and Ground Station code must not consume `/sim/*`; it is not part of the Fake/Gazebo/Physical outward contract and has no physical equivalent.
- Inert target scenarios (`rover_simulation/config/synthetic_ground_targets.yaml`) are labeled `simulation_only_test_ground_truth`; only the synthetic adapter and tests read them.
- Fortress workarounds: the world launch maps `GZ_PARTITION` to `IGN_PARTITION`; the Xacro converts the metre GNSS horizontal noise to degrees for Fortress.

Consequences:
- ROS contract 1.3.0, MQTT 1.1.0 and payload 1.0.0 are unchanged; no new canonical topic or frame.
- CI checks that sensor models stay simulation-only, the world georeference copy matches its source, the bridge only publishes contract or `/sim/*` names and the target scenario stays labeled.
- R5 may compare EKF output against `/sim/ground_truth/odometry` in tests; production localization never reads it.

## 2026-10-25 - Partial Physical Platform, Serviceable Power Boundary and Sensor Masts

Status: Accepted by Oğuzhan Elmas; operationally supersedes the no-hardware state in the 2026-10-09 ADR and promotes minimum front-camera colorization from optional to core.

Context:
- A tracked tank, mounted motors/drivers, battery, Jetson Orin NX 16 GB, FlySky i6 system and ESP32-class parts are reported physically present; exact identities/ratings and working acceptance are incomplete.
- LiDAR, RGB camera set, GNSS/RTK, IMU, ground detector, field network and external power-safety/charging components are absent or unconfirmed.
- The tank must be switched and charged without routinely opening the hull, and sensor/RF structures must be mechanically planned before exact devices arrive.

Decision:
- Set hardware mode to `SIMULATION_PRIMARY_PHYSICAL_PREINTEGRATION`; use `reported_present_unverified` for owner testimony without overstating verification. Fake/Gazebo remains the software integration baseline and physical motion remains blocked by safety acceptance.
- Require an external metal keyed switch in the reviewed low-current control path, a correctly rated main contactor, battery-side main fuse, coordinated/labeled branch fusing, independent physical E-stop and protected external charge port with propulsion-disable-while-charging interlock. Exact parts/ratings remain TBD under Nisa Koyak's review.
- Require Ahmet Bağcı's mechanical team to plan the external service panel, a rigid/repeatable LiDAR-camera calibration mast, two onboard GNSS/RTK antenna mast positions and a separate communication mast/feed-through. Physical provisions do not create ROS frames/topics.
- Minimum one front camera plus one 4D/3D LiDAR publishes core `/perception/lidar/colorized_points`; points outside camera FOV may remain uncolored. Additional/multi-camera coverage and semantic enrichment require later ADR. ROS contract becomes `1.3.0`; MQTT/payload contracts are unchanged.
- Sümeyye's canonical full name is Sümeyye Sultan Çetinkaya. This repository records responsibilities/intersections only; project calendar is managed externally.

Consequences:
- Oğuzhan coordinates as-is evidence, adapters, calibration and digital-twin correlation; Nisa owns electrical design/acceptance; Ahmet and Sümeyye Sultan Çetinkaya own CAD/fabrication/as-built; İlker+Baran supply camera/colorization requirements; Zeynep consumes existing status and non-MQTT 3D transport without DDS coupling.
- No procurement/receipt/verification may be inferred from target dates or this architecture. Unknown model, pinout, voltage, rating, transform and antenna role stay TBD.

## 2026-10-16 - Mine-Aware Area Survey and Core 3D Mapping

Status: Accepted by Oğuzhan Elmas; supersedes the active-scope exclusion of mine detection and the mapping portion of the 2026-10-07 "TF Ownership and Core 2D Navigation Map" decision.

Context:
- The school/Senior Design project now has an academic and field-oriented mine-aware survey objective, not a sales/commercial objective.
- The rover will survey a selected bounded area, build a 3D map, localize detector indications, avoid suspected zones and report candidate routes/coverage to Ground Station.
- No physical rover or detector is present. Detector model/count/protocol and all performance values remain TBD; the preferred starting topology is one head if evidence shows it can cover the swept path.
- A no-indication result or successful rover traversal cannot prove that ground is safe or cleared.

Decision:
- 3D mapping on `/mapping/points` is core. A 2.5D traversability projection and the existing 2D/Nav2 map remain the practical navigation products; exact 3D SLAM stack is TBD until LiDAR/compute evidence.
- Add one canonical simulation-first `ground_detector_link`, normalized detector readings, anomaly events, survey evidence grid, hazard zones, survey route/status and a long-running `SurveyArea` action. ROS contract becomes `1.2.0`.
- Add backward-compatible MQTT registry entries for `command/survey_area`, `mission/survey_status`, `perception/ground_anomalies` and `navigation/survey_route`; registry version becomes `1.1.0`, while individual unchanged/new payload shapes use schema `1.0.0`.
- Detector indications are `suspected_hazard`, never confirmed mines. No-signal valid passes are `scanned_no_indication`, never safe/cleared. Only an external competent authority may provide authority-confirmed states.
- On an indication the rover silently records the event, creates/updates an uncertainty-aware keep-out zone and replans without waiting for per-event operator approval. If no valid route exists, it marks the subarea unreachable and continues other reachable coverage; it never forces a crossing.
- Fake Rover, Gazebo and future Physical adapters expose the same logical contract. Vendor raw protocol remains private to the adapter.
- Student development/testing is limited to simulation, replay, synthetic and inert non-hazardous targets. Real suspected areas require competent authority, qualified organization, legal permission and a separately approved SOP.

Consequences:
- Active documents, role plans, package/interface skeletons, schemas/examples/tests and roadmap must treat mine-aware survey and 3D mapping as core.
- Oğuzhan owns mapping/coverage/navigation/integration; İlker+Baran own signal processing/anomaly evidence work by named task owner; Zeynep owns survey UI/Fake provider; Nisa owns electrical/EMI review; Ahmet+Sümeyye own mechanical mount/CAD after BOM gates; Tuna reviews academic/safety claims.
- Existing 2D SLAM Toolbox work remains an incremental Nav2 baseline, not the final mapping success definition.
- The current operating mode remains `SIMULATION_ONLY`; this ADR does not select or imply arrival of hardware.

## 2026-10-16 - Current Team Role Map and Electrical/Electronics Ownership

Status: Accepted; supersedes the active-role parts of the 2026-10-14 reassignment

Context:
- Muhammed Ali Taştan is no longer in the project.
- Baran Azabağaoğlu and Mustafa İlker Çınar will own AI/Perception together.
- Zeynep Çakır will own Ground Station alone.
- Nisa Koyak joined as the Electrical/Electronics owner.

Decision:
- Remove Muhammed Ali from the active person registry, runtime profiles, onboarding, validators and current plans. Historical Git/worklog records remain evidence of the superseded 2026-10-14 state and must not be used as current ownership.
- Active AI/Perception owners are İlker + Baran in `workspaces/ai_perception/`.
- Active Ground Station owner is Zeynep in `workspaces/ground_station/`.
- Nisa receives person ID `nisa_koyak`, a separate personal AI log and `workspaces/electrical_electronics/` ownership.
- Nisa's appointment closes the owner gap only. No physical hardware or exact electrical value is selected/frozen; current mode remains `SIMULATION_ONLY`.

Consequences:
- AI/Ground Station onboarding and workspace mappings return to İlker+Baran and Zeynep-only respectively.
- Electrical requirements, schematics, power/safety review and future bench acceptance now have a named owner; exact decisions still wait for accepted hardware evidence.
- ROS 1.1.1, MQTT 1.0.0, TF/topic/schema contracts and Fake/Gazebo/Physical parity do not change.

## 2026-10-14 - AI/Perception and Ground Station Team Reassignment

Status: Superseded on 2026-10-16; retained as historical record only

Context:
- Baran Azabağaoğlu will develop the Ground Station together with Zeynep Çakır.
- Muhammed Ali Taştan joined as a software developer and will work on AI/Perception together with Mustafa İlker Çınar.
- Person-specific AI history and shared technical workspace boundaries must reflect the new ownership without rewriting historical records.

Decision:
- Active AI/Perception owners are Mustafa İlker Çınar + Muhammed Ali Taştan in `workspaces/ai_perception/`.
- Active Ground Station owners are Zeynep Çakır + Baran Azabağaoğlu in `workspaces/ground_station/`.
- Muhammed Ali receives person ID `muhammed_ali_tastan`, separate profile/worklog and runtime profile `muhammed_ali` (ROS domain 45). Baran retains his personal profile/runtime identity but its role/workspace mapping becomes Ground Station.
- Each task names the actual human owner. Joint technical ownership never causes automatic duplicate personal worklog entries.
- Historical Baran AI/Perception records remain factual history; new tasks after this decision follow the new role map.

Consequences:
- AI/Ground Station onboarding, ownership docs, runtime registries, CI guards, roadmap/status and personal-memory mappings change together.
- İlker/Muhammed Ali coordinate dataset/model/ROS detection work; Zeynep/Baran build one shared Gateway-contract Ground Station rather than separate implementations.
- The frozen ROS/MQTT/TF contracts and current `SIMULATION_ONLY` hardware state do not change.

## 2026-10-09 - Simulation Rover Uses Tracked Locomotion and a CAD-Ready Description

Status: Accepted (Oğuzhan Elmas)

Context:
- İKA is a tracked rover. Earlier records allowed a skid-steer/diff-drive approximation for the first simulation.
- Gazebo Fortress provides `TrackedVehicle` and `TrackController`, which drive rigid track links by contact surface velocity.
- Ahmet Bağcı's future CAD must be placeable onto the same model without renaming links or frames.

Decision:
- The canonical simulation rover is tracked: `base_link` chassis plus rigid `left_track`/`right_track` links with stadium-shaped collision, driven in Gazebo by `TrackedVehicle`/`TrackController`. No wheeled/skid-steer approximation is used. This supersedes the skid-steer allowance in "Hardware Selection -> CAD -> Gazebo -> As-Built Digital Twin".
- The tracked model has no rotating joints; all TF from the description is static and `joint_state_publisher` is not required.
- Every simulation-only dimension, mass and sensor mount comes from `config/simulation/sandbox_dimensions.yaml`. The Xacro contains no copied dimensions.
- Visual geometry is switchable (`rover_description/config/visual_assets.yaml`: `primitive` or `cad_mesh` with per-link origin/scale); collision always stays simple primitives. Link/frame names and origins do not change when CAD meshes arrive.

Consequences:
- R2/R4 configure TrackedVehicle/TrackController; track odometry is an input and never publishes TF (EKF owns `odom -> base_link`).
- Track friction/slip are simulation parameters to be tuned later against measurements; they are not physical claims.
- A CAD hand-off replaces visual meshes and, after review, sandbox values; tests in `rover_description` verify frames, envelope and mesh switching.

## 2026-10-09 - Simulation-Only Until Oğuzhan Explicitly Records Hardware Arrival

Status: Accepted; clarifies and operationally supersedes any wording that makes hardware selection appear active/completed.

Context:
- Some documents correctly said no hardware exists but also described candidate/BOM work as the next step. An AI incorrectly summarized this as if Oğuzhan had already produced or selected all hardware.
- The team will progress in simulation until physical hardware arrives, and Oğuzhan will explicitly update the documents when that happens.

Decision:
- Current authoritative state is: no canonical exact selection, no order evidence, no received/verified project hardware, and `SIMULATION_ONLY` operating mode.
- `docs/03_hardware/CURRENT_HARDWARE_STATE.md` is the human-readable truth; `config/hardware/bom.yaml` and `compatibility/hardware_interfaces.yaml` are its machine-readable mirrors.
- Component names/counts in architecture documents are future logical requirements, not inventory. No AI may claim Oğuzhan selected/listed for purchase/ordered/received hardware from those categories.
- Until Oğuzhan explicitly confirms arrival and updates the canonical state bundle, Rover Core uses Gazebo, AI uses public/synthetic/Gazebo/replay data, Ground Station uses Fake/Gazebo Gateway, and canonical manufacturing CAD remains gated.
- Future state transitions distinguish `requirement_only`, `candidate`, `selected`, `ordered`, `received` and `verified`; only the final two mean physical presence.

Consequences:
- Immediate implementation priorities are simulation/Fake/replay tasks, not hardware inventory or physical-integration claims.
- When one or more parts arrive, only those exact parts change state; the whole rover is not automatically considered available.
- CI rejects accidental drift back to a current-hardware-present interpretation until this decision and canonical state are deliberately updated.

## 2026-10-09 - Person-Specific AI Activity Memory Is Mandatory

Status: Accepted

Context:
- Technical workspace logs show what changed in a subsystem, but shared roles such as İlker + Baran or Ahmet + Sümeyye cannot answer reliably which work was performed for which individual.
- The team uses multiple AI products and needs the same durable memory behavior regardless of AI tools or another assistant.

Decision:
- `people/registry.yaml` is the canonical identity/alias-to-person-file registry. Each named person has `people/<person_id>/PROFILE.md` and a newest-first, append-only-by-entry `AI_WORKLOG.md`.
- Every AI task reads the resolved person's profile/latest history at start and writes a detailed personal entry before completion. Technical `workspaces/<area>/WORKLOG.md` and personal history are both required and share the same task ID.
- Each entry separates the actual AI/worker from the human owner and records scope, detailed work, exact files, contract impact, tests and unrun tests, Git delivery, handoffs, risks/TBDs and next step.
- Shared roles do not cause automatic attribution to every member. Multiple logs are updated only for genuine multiple owners; unknown ownership uses `people/_unassigned/`.
- Pull requests must change at least one personal `AI_WORKLOG.md`; CI validates the registry, profiles, ordering marker and required latest-entry fields.
- Personal records become shared memory only after reaching `origin/develop`; `main` remains release-only.

Consequences:
- “İlker en son ne yaptı?” and equivalent questions resolve through the registry and read the first structured entry in that person's log, with workspace/Git evidence available by task ID.
- Adding a team member requires registry, profile, worklog, team/onboarding reference and validator updates.
- Existing technical history is preserved; it is not retroactively attributed to people without evidence.

## 2026-10-09 - develop Is the Shared AI Baseline; main Is Release-Only

Status: Accepted

Context:
- Multiple people and AI chats work from separate local checkouts/sessions. Local commits and remote feature branches are not automatically loaded by another session.
- The team needs one current integration baseline without turning `main` into a partially working assembly branch.

Decision:
- Every new task starts from synchronized `origin/develop` and runs on a role/task feature branch.
- After relevant tests and workspace records pass, the feature is reviewed/merged into `develop` and `origin/develop` is pushed. Only then is the result considered shared with the whole team and future AI chats.
- New clean sessions run `scripts/sync_develop.sh` before reading/implementing. The script refuses dirty worktrees and uses fast-forward-only pull.
- `main` receives only an explicitly authorized promotion from `develop` after release-scope integration/acceptance. Direct feature work, partial integrations and force-pushes to `main` are prohibited.
- GitHub branch protection is required operationally for `main` and recommended for `develop`; the external setting must be verified separately.

Consequences:
- `develop` may advance ahead of `main` while integration work continues.
- Each worklog records the `origin/develop` integration commit; local-only work is marked `LOCAL_ONLY_NOT_SHARED`.
- “Working main” means the claims for that release are backed by recorded tests. It does not imply physical rover readiness while hardware/digital-twin acceptance remains open.

## 2026-10-09 - Global ROS Topics and Humble Stale-Sensor Safety Boundary

Status: Accepted

Context:
- Canonical topic names are absolute (`/cmd_vel`, `/mapping/map`, `/sensors/...`), while `safe_navigation.launch.py` exposed a `namespace` argument. Non-empty namespaces could silently produce a split graph because absolute remaps remain global.
- The official Humble `nav2_collision_monitor` source rejects stale observations by ignoring the source; the processing path then starts from `DO_NOTHING` with the requested velocity. Therefore `source_timeout` alone is not a fail-safe stop.
- Humble's bundled CycloneDDS defaults `Discovery/MaxAutoParticipantIndex` to 9; the canonical multi-process Nav2 graph plus its acceptance checker needs more participant slots on one host.

Decision:
- ROS contract patch version is `1.1.1`; MQTT payload schema remains `1.0.0` because no external payload changed.
- Canonical ROS topics remain global absolute names. `safe_navigation.launch.py` has no ROS namespace argument. Developer isolation uses registered `ROS_DOMAIN_ID` and `GZ_PARTITION` tuples.
- Shared `compatibility/cyclonedds.xml` keeps automatic participant selection and explicitly sets `MaxAutoParticipantIndex=32`. This is runtime capacity, not a new ROS topic namespace or public-network policy.
- Collision Monitor remains the only final `/cmd_vel` publisher and obstacle filter, but receives no safety credit for stale-sensor stopping on Humble.
- `rover_vehicle` must independently prevent nonzero private actuation when final command or canonical `/sensors/lidar/scan` freshness is invalid.
- Physical motion remains blocked until command/LiDAR interlocks, selected-hardware limits and the physical E-stop pass controlled acceptance. Exact timeout values remain TBD and may not be guessed.

Consequences:
- Graph/publisher tests must also require node namespace `/` and must be described as topology tests, not motion/safety tests.
- Fake/Gazebo/Physical public topics remain unchanged; the new requirement is below the existing `rover_vehicle` adapter boundary.
- Full control acceptance adds stale-LiDAR and stale-command tests after the canonical digital twin and vehicle gate exist.
- Contract validation rejects a CycloneDDS participant range too small for the canonical graph. DDS still remains inside the rover/development LAN.
- Evidence: official Humble [Source::sourceValid implementation](https://api.nav2.org/nav2-humble/html/source_8cpp_source.html) and [CollisionMonitor processing path](https://api.nav2.org/nav2-humble/html/collision__monitor__node_8cpp_source.html).
- DDS setting reference: Eclipse Cyclone DDS [configuration schema](https://github.com/eclipse-cyclonedds/cyclonedds/blob/master/etc/cyclonedds.xsd).

## 2026-10-07 - Humble Nav2 Command Authority and ROS Contract 1.1

Status: Accepted

Context:
- Humble's upstream `nav2_bringup/navigation_launch.py` remaps the controller to `/cmd_vel_nav`, but recovery behaviors can publish directly to `/cmd_vel`; its default Velocity Smoother also outputs `/cmd_vel`.
- This violates the accepted rule that Collision Monitor is the single final `/cmd_vel` publisher, even though normal controller driving appears correct.

Decision:
- ROS command contract is `1.1.0`; MQTT payload schema remains independently versioned at `1.0.0` because no wire payload changed.
- Both Nav2 `controller_server` and `behavior_server` publish autonomous candidates only on `/cmd_vel_nav`.
- The canonical path is `/cmd_vel_nav|/cmd_vel_teleop -> twist_mux -> /cmd_vel_selected -> Velocity Smoother -> /cmd_vel_smoothed -> Collision Monitor -> /cmd_vel`.
- `rover_navigation/launch/safe_navigation.launch.py` is the canonical Humble launch; upstream navigation launch is not directly included.
- Runtime acceptance requires exactly one final `/cmd_vel` publisher named `collision_monitor`.
- Current Collision Monitor geometry/timing is explicitly simulation-only; physical values require accepted CAD/as-built and controlled safety review.

Consequences:
- Recovery actions cannot bypass mux, smoothing or collision monitoring.
- Smoke and control-chain acceptance are separate tests; passing spawn/clock/TF/sensors does not prove velocity authority.
- Physical E-stop and vehicle watchdog remain separate layers and are not certified by this software test.

## 2026-10-07 - No Physical Hardware Baseline and Mechanical Leadership

Status: Accepted

Context:
- Önceki inventory belgesi şasi, motor, battery, Jetson ve LiDAR'ı yanlış biçimde available gösteriyordu.
- Kullanıcı fiziksel proje donanımının henüz bulunmadığını ve electrical/electronics owner'ın daha sonra atanacağını bildirdi.
- Ahmet Bağcı mechanical bölüm lideri olarak atanmış; Sümeyye onun ekibinde çalışacaktır.

Decision:
- 2026-10-07 baseline'ında seçilmiş, satın alınmış veya elde bulunan fiziksel rover hardware yoktur.
- Candidate, selected, ordered, received and verified states ayrı tutulur; yalnız exact model ve fiziksel receipt doğrulaması “available” olabilir.
- Ahmet Bağcı Mechanical Lead ve canonical CAD/fabrication/as-built owner'dır. Sümeyye ve kurulacak mechanical team Ahmet altında çalışır.
- Mechanical için `workspaces/mechanical/` aktif teknik çalışma alanıdır.
- Electrical/electronics owner TBD'dir; power and safety selections bu owner review olmadan safety-frozen olamaz.

Consequences:
- Hardware facts `config/hardware/bom.yaml` ve hardware docs ile izlenir; AI model/değer/ownership uydurmaz.
- Eski standalone-Sümeyye/no-mechanical-workspace kararı bu rol için superseded olmuştur.
- Physical integration ve field test, actual hardware ve electrical safety ownership oluşana kadar blocked/TBD kalır.

## 2026-10-07 - Hardware Selection -> CAD -> Gazebo -> As-Built Digital Twin

Status: Accepted

Context:
- Rover, seçilecek gerçek component envelopes/constraints etrafında tasarlanmalıdır.
- CAD görünümü sensör, motor, network veya güç davranışını kendi başına simüle etmez.
- Mekanik üretim ile software/simulation çalışmasının kontrollü paralel ilerlemesi isteniyor.

Decision:
- Süreç H0 requirements -> H1 candidates -> H2 cross-review -> H3 exact BOM freeze -> H4 Ahmet'e CAD handoff -> H5 receipt verification kapılarıyla yürür.
- Ahmet'in native CAD'i mechanical source of truth; Oğuzhan'ın `rover_description` Xacro/URDF ve `rover_simulation` plugin/adapter'ları simulation source of truth'tür.
- Hardware freeze sonrasında Mechanical fabrication ve Rover Core digital-twin work paralel ilerler; revisioned handoff'larda birleşir.
- Her selected component geometry + behavior representation taşır. Interface parity zorunlu; physical fidelity datasheet/CAD/measurement evidence ile level bazında ifade edilir.
- Generic skid-steer/diff-drive sandbox allowed but explicitly simulation-only; fabrication veya real-fidelity claim için canonical değildir.

Consequences:
- BOM, CAD, Xacro, simulation and as-built revisions experiment records içinde izlenir.
- Component substitution silent yapılamaz; mechanical, electrical, software, calibration, cost and lead-time impact review gerekir.
- Real hardware geldiğinde measurements modeli correlate eder; simulation safety certification değildir.

## 2026-10-07 - TF Ownership and Core 2D Navigation Map

Status: Accepted; mapping portion (2D-only core, optional `/mapping/points`) superseded by 2026-10-16 "Mine-Aware Area Survey and Core 3D Mapping". TF ownership rules remain in force.

Context:
- `map -> odom` için SLAM ve GNSS-global filters aynı anda publisher olabilir; TF edge başına tek publisher gerekir.
- Nav2 core success path için stable 2D occupancy map gerekir; 4D/3D LiDAR raw point cloud korunmalıdır.

Decision:
- `mapping` and `slam_localization` modes: SLAM Toolbox alone publishes `map -> odom`.
- All integrated modes: local `robot_localization` EKF alone publishes `odom -> base_link`; wheel/sim odometry is input-only for TF.
- Future `outdoor_gnss_global` mode: global filter may publish `map -> odom` only with SLAM Toolbox TF disabled.
- Core mapping is 2D SLAM Toolbox `/mapping/map`; raw `/sensors/lidar/points` remains canonical and `/sensors/lidar/scan` is derived/native core SLAM input. `/mapping/points` is optional 3D output.

Consequences:
- Launch/smoke tests check exactly one publisher for each TF edge.
- Exact point-cloud projection parameters remain TBD until LiDAR/mount selection.
- GNSS can be recorded/telemetried in SLAM mode without becoming a competing TF owner.

## 2026-10-07 - Manual/Autonomous Command and Safety Chain

Status: Accepted

Context:
- Field bring-up requires manual drive, while direct competing `/cmd_vel` publishers are unsafe.
- Final software velocity must pass selection, limits and collision checking before vehicle adaptation.

Decision:
- Nav2 publishes `/cmd_vel_nav`; authorized local teleop publishes `/cmd_vel_teleop`.
- `twist_mux` alone selects to `/cmd_vel_selected`; Nav2 Velocity Smoother outputs `/cmd_vel_smoothed`; Nav2 Collision Monitor alone outputs final `/cmd_vel`.
- `rover_vehicle` consumes final `/cmd_vel`, enforces watchdog/selected-hardware limits and calls a private motor/MCU adapter.
- Physical E-stop is a separate non-ROS power-safety path.

Consequences:
- Nav2, teleop, agent and Ground Station cannot bypass the chain.
- Motor-driver output type/protocol remains TBD until exact hardware selection; no invented shared message is added.
- Collision Monitor is additional software protection, not safety certification or physical E-stop replacement.

## 2026-10-07 - Gateway v1 Language and Pose Policy

Status: Accepted

Context:
- Gateway language and local-versus-WGS84 publish behavior were ambiguous.
- Gateway transports bounded mission/state/detection data, not raw point clouds or video.

Decision:
- Gateway v1 baseline is Python 3.10 `rclpy` + `paho-mqtt` + JSON Schema validation in an `ament_python` package.
- Continuous pose is `local_map`/`map` whenever localization is active.
- WGS84 support remains schema-reserved but disabled until GNSS/RTK hardware, fix-quality and georeference policy are accepted. It never silently replaces or mixes with local coordinates.

Consequences:
- Ground Station can implement local maps now without waiting for GNSS hardware.
- A later language rewrite must pass parity/contract tests and keeps the wire schema unchanged.

## 2026-10-02 - Linux Host Ubuntu 24.04.4 LTS, Humble Runtime Jammy Container

Status: Accepted

Context:
- Ekip Linux geliştirme makinelerinde Ubuntu 24.04.4 LTS kullanacak.
- ROS 2 Humble resmi proje runtime standardı Ubuntu 22.04 Jammy container ile korunmalı.

Decision:
- Linux host standardı Ubuntu 24.04.4 LTS amd64 olacaktır.
- Docker, VS Code, Git, X11 ve isteğe bağlı NVIDIA GPU erişimi hostta çalışır.
- ROS 2 Humble, Gazebo Fortress ve CycloneDDS Ubuntu 22.04 Jammy container içinde build/test edilir.
- Hostta kurulu Jazzy veya başka bir ROS sürümü proje doğrulaması yerine geçmez ve build ortamına karıştırılmaz.

Consequences:
- Her test kaydı host ile container/runtime sürümlerini ayrı yazar.
- X11/GPU/device ayarları ortak Compose dosyasına değil yerel override dosyasına yazılır.

## 2026-10-02 - Architecture Freeze v0.1 ve Current SDP Scope

Status: Partially superseded by the accepted 2026-10-16 mine-aware survey decision

Context:
- Paralel geliştirmede sürüm, isim ve scope ayrışmasını önlemek gerekiyor.

Decision:
- ROS 2 Humble, Ubuntu 22.04 Jammy container, Gazebo Fortress, CycloneDDS, colcon, Python 3.10 ve C++17 frozen platformdur.
- Fiziksel paletli rover primary target; simülasyon contingency ve geliştirme yöntemidir.
- Current sensor seti tek 4D/3D LiDAR, IMU, GNSS/RTK, encoder odometry ve front RGB camera'dır.
- Çoklu/360 camera aktif mimariden çıkarılmıştır. RGB–LiDAR colorization yalnızca optional end-of-project advanced extension'dır.
- Drone Dock/autonomous drone future vision'dır. Beach cleaner ve robot arm current SDP scope değildir. Bu kararın `mine detector current SDP scope değildir` kısmı 2026-10-16 tarihli accepted kararla supersede edilmiştir: vendor-independent mine-aware bounded survey ve 3B mapping artık core'dur; exact detector donanımı hâlâ TBD/mevcut değildir ve sistem mayın temizleme/sertifikalı güvenli alan iddiası üretmez.

Consequences:
- Değişiklikler ADR gerektirir; canonical docs/config/examples birlikte güncellenir.
- Tarihsel karar korunur; güncel kapsam yorumunda dosyanın en üstündeki 2026-10-16 kararı önceliklidir.

## 2026-10-02 - Gateway Remote Boundary ve macOS Stratejisi

Status: Accepted

Context:
- Zeynep macOS kullanıyor; raw DDS'i uzak ağda taşımak güvenilir/güvenli ana sınır değildir.

Decision:
- Ground Station rover'a Gateway üzerinden MQTT + API/WebSocket ile bağlanır; video WebRTC/RTSP'dir.
- Tailscale özel API/Gateway/SSH erişimi sağlar; raw ROS 2/DDS primary transport değildir.
- Zeynep native macOS'ta UI/backend/Fake Rover geliştirir; full ROS/Gazebo gerektiğinde Remote SSH ile Ubuntu container kullanır.

Consequences:
- Fake/Gazebo/Real outward contract aynı kalır; macOS'ta Gazebo GUI zorunlu değildir.

## 2026-10-02 - Canonical Interface v1

Status: Accepted

Context:
- Önceki topic adları draft ve birbiriyle çelişkiliydi.

Decision:
- `docs/10_interfaces_protocols/ROVER_COMMUNICATION_INTERFACE_V1.md` tek doğru kaynaktır.
- REP-103 ve `map -> odom -> base_link` kullanılır.
- Topic/frame/MQTT isimleri ADR olmadan değişmez; standard ROS messages tercih edilir, Nav2 action kullanılır.
- `/cmd_vel` = `geometry_msgs/msg/Twist`, `/navigation/status` = `action_msgs/msg/GoalStatusArray`, `/vehicle/status` = `diagnostic_msgs/msg/DiagnosticArray` olarak v1 içinde sabittir.
- MQTT QoS/retain/schema eşlemesi `compatibility/mqtt_contract.yaml`; JSON payload authority `interfaces/schemas/` olacaktır.
- Runtime identity için tek environment değişkeni `ROVER_ID` ve tek profil kaynağı `compatibility/runtime_profiles.yaml` olacaktır.

Consequences:
- Eski `/ai/*`, `/vehicle/cmd_vel`, `/sensors/imu` ve generic camera adları kullanılmaz.
- Fake/Gazebo/Physical provider değişimi consumer schema veya UI business logic değişikliği gerektiremez.



Bu dosya kısa karar kayıtları içindir. Yeni karar eklerken en üste ekleyin.

Format:

```text
## YYYY-MM-DD - Karar Başlığı

Status: Proposed | Accepted | Superseded | TBD

Context:
- ...

Decision:
- ...

Consequences:
- ...
```

## 2026-09-28 - Workspaces Teknik Bölümlere Göre Ayrılacak

Status: Superseded in role assignment by 2026-10-16 team reassignment and in part by 2026-10-07 mechanical workspace decision; software-area structure remains accepted.

Context:
- Kişi başına klasör yaklaşımı, aynı teknik bölümde birlikte çalışan İlker ve Baran için gereksiz ayrım oluşturuyordu.
- Çalışma yapısının organizasyon şemasından çok sistem mimarisini yansıtması isteniyor.

Decision:
- Aktif çalışma klasörleri `rover_core`, `ai_perception`, `ground_station`, `mechanical` ve `electrical_electronics` olacak.
- Historical assignment at decision time: Oğuzhan `rover_core`, İlker + Baran `ai_perception`, Zeynep `ground_station`. The same software ownership is active again as of 2026-10-16; Nisa additionally owns `electrical_electronics`.
- `_shared` ve `_unassigned` koordinasyon alanları korunacak.
- Bu kaydın ilk halinde Sümeyye ve Tuna Çakar Hoca için ayrı workspace öngörülmemişti. 2026-10-07 kararıyla Ahmet Bağcı liderliğindeki mekanik alan için `workspaces/mechanical/` açılmış ve Sümeyye bu ekibe bağlanmıştır; advisor ayrı implementation workspace kullanmaz.
- Gazebo/ROS2 runtime profilleri eşzamanlı oturum izolasyonu için gerektiğinde kişi bazında kalabilir.

Consequences:
- Teknik alanın durumu tek yerde izlenecek.
- Current shared technical logs: İlker + Baran use AI/Perception; Zeynep uses Ground Station; Nisa uses Electrical/Electronics. Every task still names the real human owner and personal AI logs remain separate.
- Önceki kişi bazlı workspace kararı bu kararla değiştirilmiştir; mekanik alanla ilgili kısmı 2026-10-07 kararı tarafından ayrıca değiştirilmiştir.

## 2026-09-28 - Kişi Bazlı Çalışma Alanları ve Zorunlu AI Günlüğü

Status: Superseded by "Workspaces Teknik Bölümlere Göre Ayrılacak"

Context:
- Birden fazla kişi ve AI aracı aynı proje klasöründe çalışacak.
- Ortak durum dosyaları eşzamanlı düzenlemede çakışabilir ve önceki oturumların bağlamı kaybolabilir.

Decision:
- Her kişi `workspaces/<kisi>/` altında ayrı çalışma, durum, aktif görev, günlük ve devir kayıtlarına sahip olacak.
- AI araçları işe başlamadan önce aktif görev kaydı açacak; anlamlı kontrol noktalarında kaydı güncelleyecek; görev sonunda durum, iş günlüğü ve devir dosyalarını tamamlayacak.
- Ortak dosyalar düzenlenmeden önce bütün kişi alanlarındaki aktif görevler kontrol edilecek.

Consequences:
- Başka bir AI veya ekip üyesi projeyi yeniden okuduğunda kimin hangi seviyede olduğunu görebilecek.
- Çoğu ilerleme kaydı kişi klasöründe kalacağı için ortak dosya çakışmaları azalacak.
- Kayıt güncellemesi görev kabul kriterinin parçası olacak.

## 2026-09-28 - Paralel Gazebo Geliştirme Profilleri

Status: Accepted

Context:
- Aynı ağda veya aynı makinede birden fazla ROS2/Gazebo oturumu birbirini keşfedebilir.
- Aynı entity, rover kimliği veya MQTT topic'i kullanılırsa test verileri karışabilir.

Decision:
- Normal geliştirmede her kişi ayrı `ROS_DOMAIN_ID`, Gazebo partition ve geliştirme rover kimliği kullanacak.
- Ortak entegrasyon profili yalnızca koordineli test sırasında kullanılacak.
- Ayrılan aktif proje içi domain numaraları 41-44, ortak entegrasyon domain'i 49 olacaktır. Yeni profile ihtiyaç olursa yeni değer karar ile eklenir.

Consequences:
- Kişisel simülasyon oturumları varsayılan olarak birbirinden izole olur.
- Ortak entegrasyon testi bilinçli olarak aynı profile geçmeyi gerektirir.
- Architecture Freeze v0.1 ile Gazebo Fortress kesinleşmiştir; aktif partition mekanizması `GZ_PARTITION`dır. Gazebo Classic current architecture değildir.

## 2026-09-28 - ROS2 İç Dil, MQTT/API Dış Dil

Status: Accepted

Context:
- Rover tarafında düşük gecikmeli robotik entegrasyon, sensörler, navigation ve control için ROS2 gerekiyor.
- Yer istasyonu, uzaktan haberleşme ve görev komutları için ağ dostu bir sınır katmanı gerekiyor.

Decision:
- Rover iç mimarisinde ROS2 kullanılacak.
- Rover dış dünya haberleşmesinde MQTT/API yaklaşımı kullanılacak.
- Gateway katmanı MQTT komutlarını ROS2 aksiyon/topic/service yapılarına çevirecek.

Consequences:
- Ground Station doğrudan ROS2 karmaşıklığına bağlanmayacak.
- Simülasyon ve gerçek rover aynı komut/telemetri sözleşmesini paylaşabilecek.

## 2026-09-28 - Gazebo Ortak Test Ortamı

Status: Accepted

Context:
- Gerçek donanım gelmeden Ground Station, AI ve otonomi geliştirmesi yapılmalı.
- Ekip üyelerinin ortak test ortamına ihtiyacı var.

Decision:
- Gazebo ortak simülasyon ve test ortamı olarak kullanılacak.
- Geliştirme sırası fake data -> Gazebo -> recorded/bench test -> gerçek rover olacak.

Consequences:
- Interface contract erken sabitlenmeli.
- Gerçek donanım gelince simülasyonda çalışan akışların korunması hedeflenmeli.

## 2026-09-28 - Drone Dock İkinci Dönem Modülü

Status: Accepted

Context:
- Drone Dock yüksek karmaşıklık içeriyor: kara-hava koordinasyonu, hassas iniş, şarj, ayrı enerji sistemi.
- İlk dönemde ana rover platformunun olgunlaşması daha kritik.

Decision:
- Drone Dock ikinci dönem projesi olarak konumlandırıldı.

Consequences:
- İlk dönem ana rover, otonomi, AI, Ground Station ve interface mimarisine odaklanacak.
- Modüler bağlantı standardı ilk dönemden düşünülmeli.

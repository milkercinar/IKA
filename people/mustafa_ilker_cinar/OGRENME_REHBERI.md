# İlker için Öğrenme Rehberi — TURAN İKA, AI/Algılama Hattı

Bu rehber bir ders kitabı gibi düzenlendi. **10 ders** ve **3 ek** var. Her ders aynı düzende ilerler: önce o derste ne öğreneceğini söyler, sonra konuyu anlatır, en sonda bir **"Akılda kalsın"** özeti ve kendini sınaman için birkaç **soru** verir. Soruları cevaplayabiliyorsan bir sonraki derse geçebilirsin.

Önerilen okuma sırası:
1. Ders 1–3: büyük resim (proje, ekip, parçalar).
2. Ders 7: Gazebo'da kendin dene.
3. Diğer dersler sırayla.

Bilmediğin kelimeler için Ek B'deki sözlüğe bak.

Bu rehber bir öğretim belgesidir. Teknik bilginin asıl kaynağı şu dosyalardır; bir çelişki görürsen onlar geçerlidir:
- `PROJECT_STATUS.md`
- `docs/03_hardware/CURRENT_HARDWARE_STATE.md`
- `compatibility/*.yaml`
- deney kayıtları: `ai/experiments/*`

*Son güncelleme: 2026-11-25.*

---

## İçindekiler

- [Ders 1 — Proje ne, biz ne için varız?](#ders-1--proje-ne-biz-ne-için-varız)
- [Ders 2 — Ekip ve sistemin büyük resmi](#ders-2--ekip-ve-sistemin-büyük-resmi)
- [Ders 3 — Parçalar: elimizde ne var, ne gelecek?](#ders-3--parçalar-elimizde-ne-var-ne-gelecek)
- [Ders 4 — Çalıştığımız araçlar: Docker, ROS 2, Gazebo, Git](#ders-4--çalıştığımız-araçlar-docker-ros-2-gazebo-git)
- [Ders 5 — Yapay zekâ kavramları](#ders-5--yapay-zekâ-kavramları)
- [Ders 6 — Baştan bugüne neler yaptık?](#ders-6--baştan-bugüne-neler-yaptık)
- [Ders 7 — Gazebo'da kendin dene](#ders-7--gazeboda-kendin-dene)
- [Ders 8 — Neden böyle çalışıyoruz? (kurallar)](#ders-8--neden-böyle-çalışıyoruz-kurallar)
- [Ders 9 — Takvim, sıradaki işler, açık konular](#ders-9--takvim-sıradaki-işler-açık-konular)
- [Ders 10 — Hocaya sunum: AI tarafı](#ders-10--hocaya-sunum-ai-tarafı)
- [Ek A — Dosya haritası](#ek-a--dosya-haritası)
- [Ek B — Sözlük](#ek-b--sözlük)
- [Ek C — Kendi kendine öğrenme yol haritası](#ek-c--kendi-kendine-öğrenme-yol-haritası)

---

## Ders 1 — Proje ne, biz ne için varız?

**Bu derste:** projenin amacını, neden "güvenli" kelimesini kullanmadığımızı ve senin görsel algılama işinin sistemde ne işe yaradığını öğreneceksin.

### 1.1 Projenin amacı

**TURAN İKA**, paletli (tank gibi zincirli) bir **İnsansız Kara Aracı**dır. Ekip adı **TURAN Robotics**, yer istasyonu yazılımının adı **TURAN Ground**. Repo adı tarihsel nedenle `IKA` olarak kaldı; eski marka adı BÖRÜ'ydü.

Proje bir okul bitirme projesidir (Senior Design). Hedef senaryo şöyle:

1. Operatör, yer istasyonundaki haritada sınırlı bir alan çizer.
2. Rover o alana **kendi kendine** (otonom) gider ve alanı şerit şerit tarar.
3. Tararken:
   - alanın **3B haritasını** çıkarır;
   - zemin dedektöründen gelen **şüpheli belirtileri** haritada işaretler;
   - şüpheli yerlerden **kaçınan** bir rota önerir;
   - ön kamerayla **insan, araç ve işaret nesnesi** algılar ve renkli bir 3B görüntü üretir.

### 1.2 En önemli dil kuralı: "güvenli" demiyoruz

Projede mayına duyarlı tarama var. Ama bu bir mayın temizleme aracı **değildir**. Rover kendi ölçümüyle yalnızca şu durumları üretebilir:

| Durum | Anlamı |
| --- | --- |
| `unknown` | Henüz taranmadı |
| `scanned_no_indication` | Tarandı, belirti çıkmadı. **Bu "güvenli" demek DEĞİLDİR.** |
| `suspected_hazard` | Şüpheli bölge |
| `degraded_scan` | Ölçüm güvenilmez: sensör, konum ya da zaman sorunu var |

"Temiz" ya da "güvenli" kararını yalnızca yetkili dış kurumlar verebilir. Gerçek mayın veya patlayıcıyla test **yasaktır**; testler zararsız, yapay hedeflerle yapılır.

### 1.3 Senin işin neden var? Rover insanı takip etmez!

Sık karıştırılan bir nokta var: **İKA insanı takip etmez.** Rover bir insanın peşinden gitmez.

Mimari belge İKA'nın görevlerinden birini **"AI destekli durumsal farkındalık"** olarak tanımlar. Senin işin tam olarak bu. Bir benzetmeyle düşün:

> Operatör uzakta, yer istasyonunun başında oturuyor; rover'ın önünü kendi gözüyle göremiyor. Rover'ın kamerası onun **uzaktaki gözü** oluyor. Kamera "5 m önde bir insan var" dediğinde bu bilgi operatörün ekranına gider ve **kararı operatör verir.**

Algılamamız dört sınıf tanır:

| Sınıf | Görevi | Neden |
| --- | --- | --- |
| `person` | durumsal farkındalık | Tehlikeli bölgede bir insan olması operatörün mutlaka bilmesi gereken bir şey |
| `car`, `truck` | durumsal farkındalık | Alanda araç varsa operatör bilmeli |
| `backpack` | **zararsız işaret nesnesi** | Gerçek mayınla test yasak. "İlgi çeken nesne" yerine sıradan bir sırt çantası kullanıyoruz; sistemin bir nesneyi bulup gösterebildiğini bununla kanıtlıyoruz |

**Rover bir insan görünce ne yapar? Hiçbir şey. Bu bilinçli bir tasarım.**
- **AI motoru sürmez.** Hareket yalnızca güvenlik zincirinden geçer: Nav2 → hız yumuşatıcı → Collision Monitor → `/cmd_vel`. Bizim programlarımız yalnızca **bilgi yayınlar**.
- **Çarpışmamak LiDAR'ın işidir**, kameranın değil. Kamera hata yapabilir: sim testte insanların eski modelle (eşik 0.5) %22'si, yeni modelle (eşik 0.40) %14'ü kaçırılıyor. Güvenlik böyle bir sisteme emanet edilmez.

**Renklendirme (I6) neden var?** LiDAR haritası yalnızca şekillerden oluşur; gri noktalarda neyin ağaç, neyin kaya olduğu zor anlaşılır. Noktalara kameradan renk verince operatörün kolayca tanıyabileceği bir 3B görüntü elde edilir. Bu çıktı okulun kabul kriterlerinde zorunludur ("core").

### 1.4 İki doğrulama hattı

- **Yazılım:** simülasyonda doğrulanır. **Son tarih: 31 Aralık 2026.**
- **Fiziksel araç:** parçalar gelir ve güvenlik kabulleri geçilirse Ocak 2027'de ayrı bir hat olarak yürür. **31 Ocak 2027**, koşullu.

> **Akılda kalsın:** Rover alan tarar ve 3B harita çıkarır. Senin kameran operatörün "gözü"dür: bilgi verir, aracı sürmez. "Belirti yok" asla "güvenli" demek değildir.

**Kendini sına:**
1. Rover kamerada insan görünce neden durmaz ya da yön değiştirmez?
2. Sırt çantası neden bir sınıf olarak seçildi?
3. `scanned_no_indication` ne demek, ne demek değil?

---

## Ders 2 — Ekip ve sistemin büyük resmi

**Bu derste:** kimin ne yaptığını, sistemin parçalarının birbirine nasıl bağlandığını ve "sözleşme"nin neden önemli olduğunu öğreneceksin.

### 2.1 Ekip

| Kişi | Rol | Ne yapıyor |
| --- | --- | --- |
| **Oğuzhan Elmas** | Kaptan, Rover Core | Robot modeli, Gazebo simülasyonu, sürüş, konumlama, 3B haritalama (GLIM), Nav2, alan tarama, Gateway |
| **Mustafa İlker Çınar (sen)** | AI/Algılama — **görsel hat** | Kamera ile nesne tespiti, dataset'ler, modeller, renkli 3B bulut |
| **Baran Azabağaoğlu** | AI/Algılama — **zemin anomalisi hattı** | Dedektör okumalarından şüpheli bölge çıkarma |
| **Zeynep Çakır** | Yer istasyonu (TURAN Ground) | Operatör arayüzü: harita, görev, 3B görünüm, kayıtlar |
| **Nisa Koyak** | Elektrik-Elektronik | Batarya, anahtar, sigorta, acil stop, şarj, kablolama |
| **Ahmet Bağcı** | Mekanik lider | CAD, sensör direkleri, montaj |
| **Sümeyye Sultan Çetinkaya** | Mekanik ekip | Ahmet ile birlikte |
| **Tuna Çakar** | Danışman | |

AI işi 21 Ekim'de ikiye bölündü: **görsel hat sende, zemin hattı Baran'da.** Birbirinizin PR'larını incelersiniz.

### 2.2 Sistem üç parçadan oluşur

1. **Ana paletli platform:** gövde, paletler, motorlar, batarya, Jetson bilgisayar, güvenlik.
2. **Temel algılama ve otonomi:** LiDAR, IMU, GNSS, kamera ve bunları kullanan yazılım. **Senin işin burada.**
3. **Çıkarılabilir görev modülü:** ilk hedef zemin dedektörü. Modül sökülse de araç gezebilmeli.

### 2.3 Veri akışı

Sensörlerden ekrana bilginin yolu:

```text
LiDAR, IMU, GNSS, palet ──► Konumlama + 3B harita ──► Nav2 (rota) ──► güvenli kontrol ──► motorlar

Ön kamera ──► [SEN] nesne tespiti ──────────────► /perception/detections
LiDAR + kamera ──► [SEN] renklendirme ──────────► /perception/lidar/colorized_points
Zemin dedektörü ──► [Baran] şüpheli bölge ──────► haritada "girme" alanı
                                  │
                     Gateway (Oğuzhan): ROS ↔ yer istasyonu köprüsü
                                  │
                     TURAN Ground (Zeynep): operatörün ekranı
```

### 2.4 "Sözleşme" (contract) nedir?

Ekipte herkes farklı bir parça yazıyor. Parçaların birbirine takılabilmesi için **kanal adları, mesaj tipleri, koordinat çerçeveleri ve iletim ayarları** önceden sabitlendi. Bunlar `compatibility/` klasöründe duruyor; şu anki ROS sözleşmesi **1.4.0**.

Bir benzetme: Sözleşme, bir binadaki elektrik prizlerinin standardı gibidir. Herkes aynı fişi kullanırsa her cihaz her prize takılır.

Bu yüzden bizim programlarımız kanal adlarını kodun içine **yazmaz**, çalışırken bu dosyadan **okur**.

Senin kanalların:

| Kanal (topic) | Yön | Açıklama |
| --- | --- | --- |
| `/sensors/camera/front/image_raw` | girdi | Ön kamera görüntüsü |
| `/sensors/camera/front/camera_info` | girdi | Kameranın iç ayarları |
| `/sensors/lidar/points` | girdi | LiDAR nokta bulutu |
| `/perception/detections` | **çıktı** | Tespit kutuları (insan, araç, çanta) |
| `/perception/lidar/colorized_points` | **çıktı** | Renkli LiDAR noktaları, `map` çerçevesinde |

### 2.5 Üç ortam, tek sözleşme

| Ortam | Ne demek | Ne değişir |
| --- | --- | --- |
| **Fake** | Tamamen sahte, basit bir simülatör (Zeynep arayüz geliştirirken kullanır) | Her şey taklit |
| **Gazebo** | Fizik simülasyonu: sensörler sanal ama gerçekçi | Sensör kaynağı |
| **Physical** | Gerçek araç | Sürücüler |

Üçünde de üst katmandaki kanallar **aynı** kalır. Bu sayede bizim programlarımız simde nasıl çalışıyorsa gerçek araçta da **kod değişmeden** çalışmalıdır.

> **Akılda kalsın:** Sen görsel hattın sahibisin; çıktıların iki kanal. Sözleşme herkesin parçasının birbirine takılmasını sağlar; adları uydurmayız.

**Kendini sına:**
1. Senin iki çıktı kanalın hangileri?
2. Kanal adları neden kodda yazılı değil?
3. Fake, Gazebo ve Physical arasında ne aynı kalır?

---

## Ders 3 — Parçalar: elimizde ne var, ne gelecek?

**Bu derste:** fiziksel parçaları, ne işe yaradıklarını ve "elde var" ile "plan" arasındaki farkı öğreneceksin.

### 3.1 Önce durum kelimeleri

Bir parçanın planda olması **elde olduğu anlamına gelmez**. Projede şu kelimeler kesin anlamlarla kullanılır:

| Durum | Anlamı |
| --- | --- |
| `requirement_only` | "İleride lazım olacak"; ürün henüz seçilmedi |
| `candidate` | İncelenen aday ürün |
| `selected` / `ordered` | Seçildi / sipariş edildi, ama henüz elde değil |
| `reported_present_unverified` | Oğuzhan "elimizde var" dedi, ama kanıtı henüz kaydedilmedi |
| `received` / `verified` | Teslim alındı / fiziksel olarak doğrulandı |

### 3.2 Bugün elde olduğu bildirilenler (`reported_present_unverified`)

| Parça | Ne işe yarar | Seninle ilgisi |
| --- | --- | --- |
| Paletli tank/şasi | Aracın gövdesi; paletler engebeli arazide iyi tutunur | Kamera ve LiDAR üstündeki direğe takılacak |
| Motorlar ve sürücüler | Paletleri döndürür | Yok; biz motor sürmeyiz |
| Batarya | Enerji kaynağı | Jetson buradan beslenir |
| **NVIDIA Jetson Orin NX 16 GB** | Aracın beyni: küçük, ekran kartlı bir bilgisayar | **Modellerimiz sonunda burada çalışacak.** Henüz doğrulanmadığı için Jetson ölçümü (I7) beklemede |
| FlySky i6 kumanda | Elle uzaktan kumanda | Yok |
| ESP32 kartları | Küçük denetleyiciler; rolleri belli değil | Yok |

### 3.3 Henüz olmayan, planlanan parçalar

| Parça | Durum | Ne işe yarar | Seninle ilgisi |
| --- | --- | --- | --- |
| **3B LiDAR** (RoboSense Airy 96 adayı) | aday | Lazerle çevrenin 3B nokta bulutunu çıkarır; haritanın ana sensörü. Öne yatırılmış takılması planlanıyor | **Renklendirmenin girdisi** |
| **Ön RGB kamera** | gereksinim | Renkli görüntü | **Ana sensörün.** Simde 1280×720, 90° görüş açısı, 15 Hz |
| IMU | gereksinim | Dönme ve ivme ölçer | Dolaylı |
| GNSS/RTK (Holybro UM982 adayı) | aday | Uydu konumu; RTK ile santimetre doğruluk | Dolaylı |
| Zemin dedektörü | gereksinim | Toprak altındaki belirtiler | Baran'ın hattı |
| Saha ağı | gereksinim | Rover ile yer istasyonu arasındaki kablosuz bağlantı | Tespitlerin taşıyıcısı |
| Güç güvenlik zinciri (anahtar, sigorta, E-stop) | gereksinim (Nisa) | Güvenli enerji, acil durdurma | Fiziksel hareketin ön koşulu |
| Sensör direkleri | gereksinim (Ahmet) | Sensörleri sağlam ve hep aynı konumda tutar | **Kritik:** kamera ile LiDAR aynı sağlam direkte olmalı; yoksa renkler kayar (Ders 6, I6) |

### 3.4 Senin bilgisayarın

- **Laptop:** Ubuntu 24.04, Intel i7-11800H işlemci, NVIDIA RTX 3050 Ti (4 GB) ekran kartı.
- **Hibrit grafik:** Ekranı Intel çizer, ağır 3B işleri NVIDIA yapar. Gazebo'nun NVIDIA'yı kullanması için özel ayar gerekir (Ders 7).
- **Veri klasörü:** `~/ika_data`. Görüntüler, modeller ve deney çıktıları burada durur; **Git'e girmez.**

> **Akılda kalsın:** Tank, motorlar, batarya ve Jetson "elde" denilen ama doğrulanmamış parçalar. LiDAR, kamera ve GNSS henüz yok; simülasyonda modelleniyor. Bir tarih ya da plan, parçanın geldiği anlamına gelmez.

**Kendini sına:**
1. Jetson neden önemli ve neden henüz onunla ölçüm yapmıyoruz?
2. Kamera ile LiDAR neden aynı sağlam direkte olmalı?
3. `candidate` ile `received` arasındaki fark ne?

---

## Ders 4 — Çalıştığımız araçlar: Docker, ROS 2, Gazebo, Git

**Bu derste:** her gün kullandığımız dört aracın ne olduğunu ve neden kullandığımızı öğreneceksin.

### 4.1 Docker: "taşınabilir bilgisayar kutusu"

**Benzetme:** Docker imajı, içine işletim sistemi ve gerekli programlar kurulmuş, mühürlü bir kutudur. Bu kutuyu hangi bilgisayarda açarsan aç içi aynıdır.

- **İmaj (image):** Kalıp. Bizde iki tane var:
  - `ika-dev-ai`: senin AI ortamın (PyTorch, ONNX, ROS 2);
  - `ika-dev-sim`: Gazebo simülasyonu, RViz ve Nav2.
- **Konteyner (container):** Kalıptan açılmış, çalışan bir kopya. Kapanınca içindeki değişiklikler silinir. Ama proje klasörün ve `~/ika_data` dışarıdan bağlı olduğu için onlar kalır.
- **Neden kullanıyoruz?** Laptopun Ubuntu 24.04, ama ekip **Ubuntu 22.04 + ROS 2 Humble + Gazebo Fortress** üzerinde sabitlendi. Docker herkese aynı ortamı verir.
- **`.env` dosyası:** Senin kimliğin. `ROS_DOMAIN_ID=42`, `GZ_PARTITION=ika_ilker`. Böylece aynı ağdaki ekip arkadaşlarının simülasyonlarına karışmazsın.

### 4.2 ROS 2: robotun "sinir sistemi"

ROS 2, robot programlarının birbiriyle konuşmasını sağlayan bir çatıdır.

| Kavram | Anlamı | Örnek |
| --- | --- | --- |
| **Node** | Tek bir iş yapan program | `perception_detector` (senin tespit programın) |
| **Topic** | Programların mesaj gönderdiği adlandırılmış kanal; radyo frekansı gibi düşün | `/perception/detections` |
| **Mesaj tipi** | Kanaldaki verinin şekli | `sensor_msgs/Image` |
| **QoS** | İletim ayarı: kayıp olabilir mi, kaç mesaj saklanır? | Kamera "best effort" (hızlı, kayıp olabilir); tespitler "reliable" (kayıpsız) |
| **TF / frame** | Koordinat sistemleri ve aralarındaki dönüşümler | `map → odom → base_link → camera...` |
| **Parametre** | Programın ayarı | `score_threshold` |
| **Launch** | Birden çok programı tek komutla başlatır | `detections.launch.py` |
| **colcon** | ROS paketlerini derler ve test eder | `colcon build`, `colcon test` |

**TF'i bir benzetmeyle anla:** "Kamera robotun neresinde? Robot haritanın neresinde?" TF bu soruları cevaplayan bir adres defteridir. Renklendirmede bir LiDAR noktasını kameranın görüntüsüne taşırken bu adres defterini kullanırız.

**Simülasyon saati:** Gazebo kendi saatini yayınlar. Programlar `use_sim_time:=true` ile bu saati kullanmazsa zamanlar birbirini tutmaz.

### 4.3 Gazebo ve RViz

- **Gazebo:** Sanal bir dünya ve fizik motoru. Oğuzhan'ın kurduğu dünyada ağaçlık bir açıklık, kutular, duvar ve rampa var. Rover'ın paletleri, LiDAR'ı, kamerası ve dedektörü burada sanal olarak çalışır.
- **RViz:** Simülatör değil, **görüntüleyici**. ROS verisini (nokta bulutları, robot modeli, kamera) 3B olarak gösterir.
- **Önemli:** Gazebo modeli gerçek araçla birebir değildir. Simde ölçtüğümüz her şey **simülasyon kanıtıdır**.

### 4.4 Git ve GitHub: ekip çalışmasının kaydı

**Benzetme:** Git, projenin "kaydet" düğmesi ve zaman makinesidir. GitHub ise bu kayıtların ekipçe paylaşıldığı yerdir.

| Kavram | Anlamı |
| --- | --- |
| **Commit** | Bir değişiklik paketinin kaydı. Kısa bir kimliği vardır (ör. `930d6e1`). |
| **Branch** | Paralel bir çalışma dalı. Senin işlerin `feature/ai-...` dallarında yapılır. |
| `develop` | Ekibin ortak dalı; her iş buraya birleşir. |
| `main` | Yalnızca sürüm dalı; kimse doğrudan yazmaz. |
| **PR (Pull Request)** | "Dalımı `develop`'a almak istiyorum" başvurusu. Otomatik kontroller (CI) çalışır, sonra merge edilir. |
| **Merge commit** | Birleştirme yöntemimiz. "Squash" kullanmıyoruz, çünkü commit kimliklerini değiştirir ve kanıtları siler. |
| **Conflict (çakışma)** | İki kişi aynı satırı değiştirmiş; elle çözülür. |
| **Stacked PR** | Başka bir PR'ın üzerine kurulu PR; önce alttaki merge edilir. |

**Git grafiğini okumak:** En yeni iş üstte, en eski altta. `*` bir commit, çizgiler dallar. Yana ayrılan çizgi yeni bir dal, birleşen çizgiler bir merge'dür. Başkalarının işini görmek için önce `git fetch`, sonra grafikte "All branches" seçeneği.

> **Akılda kalsın:** Docker herkese aynı ortamı verir. ROS 2 programları kanallarla konuşur. Gazebo sanal dünya, RViz görüntüleyicidir. Git/GitHub işin kaydı ve paylaşımıdır; her iş dalda yapılır, PR ile `develop`'a girer.

**Kendini sına:**
1. İmaj ile konteyner arasındaki fark ne?
2. Bir node ile topic arasındaki ilişkiyi kendi cümlelerinle anlat.
3. PR'ı neden "Create a merge commit" ile birleştiriyoruz?

---

## Ders 5 — Yapay zekâ kavramları

**Bu derste:** modelimizi değerlendirirken kullandığımız kavramları öğreneceksin. Ders 6'daki sonuçları anlamak için bunlar gerekli.

### 5.1 Nesne tespiti

Model bir görüntüye bakar ve her nesne için şunları verir:
- bir **kutu**;
- bir **sınıf** (örneğin `person`);
- bir **skor** (0–1 arası; modelin ne kadar emin olduğu).

### 5.2 Veri bölünmeleri

| Bölüm | Ne için | Benzetme |
| --- | --- | --- |
| **train** | Model bununla öğrenir | Ders kitabı |
| **val** | Ayar seçmek için (hangi eşik, hangi eğitim turu) | Deneme sınavı |
| **test** | Yalnızca son ölçüm için | Final sınavı: sorulara önceden bakılmaz |

### 5.3 Ölçütler

- **IoU:** Tahmin edilen kutu ile doğru kutunun ne kadar örtüştüğü. 0.5 ve üstü "isabet" sayılır.
- **Precision:** Bulduklarımızın ne kadarı doğru? Yanlış alarm azsa yüksektir.
- **Recall:** Gerçekte olanların ne kadarını bulduk? Kaçırma azsa yüksektir.
- **F1:** Precision ile recall'un dengesi.
- **AP:** Modelin genel başarısını özetleyen tek sayı. 1'e ne kadar yakınsa o kadar iyi.
- **Eşik (threshold):** Skoru bu değerin altındaki tespitler atılır.
  - Eşiği yükseltirsen yanlış alarm azalır ama kaçırma artar.
  - Eşiği düşürürsen tersi olur.

**Örnek:** Görüntüde 10 insan var. Model 8 kutu çiziyor; bunların 6'sı doğru insan, 2'si yanlış.
- Precision = 6/8 = **0,75**
- Recall = 6/10 = **0,60**

### 5.4 Zero-shot, fine-tune ve overfitting

- **Zero-shot:** Hazır modeli eğitmeden kullanmak.
- **Fine-tune:** Hazır modeli kendi verimizle biraz daha eğitmek.
- **Overfitting (ezberleme):** Model eğitim verisini ezberler, yeni veride kötüleşir. Belirtisi: eğitim iyileşirken val sonucunun kötüleşmesi.

### 5.5 Simülasyondan gerçeğe (sim-to-real)

Simde iyi çalışan bir model gerçek kamerada aynı başarıyı göstermeyebilir: ışık, bulanıklık, toz ve gerçek insanlar farklıdır. Simülasyon sonuçlarımız **yalnızca simülasyon kanıtıdır**. Gerçek başarıyı ölçmek için gerçek görüntüler gerekecek (KVKK ve onay süreciyle).

### 5.6 ONNX ve hız

- **ONNX:** Modelin taşınabilir dosya biçimi.
- **onnxruntime:** ONNX dosyasını çalıştıran program. Laptopta işlemciyle (CPU) çalışıyor.
- **TensorRT:** Jetson'da modeli çok hızlandıran NVIDIA aracı. İleride kullanılacak.

### 5.7 Ön-kayıt (pre-registration)

Deneyin başarı kriterini **sonuçları görmeden önce** yazıp kaydetmek. Böylece "sonuca bakıp kriter uydurma" yapılmadığı kanıtlanır. Önemli deneylerimizde bunu yaptık.

### 5.8 Renklendirme kavramları

- **İç kalibrasyon (intrinsics):** Kameranın odak uzaklığı ve merkezi gibi kendi optik ayarları.
- **Dış kalibrasyon (extrinsics):** Kamera ile LiDAR arasındaki konum ve açı farkı.
- **İzdüşüm (projection):** 3B bir noktanın görüntüde hangi piksele düştüğünü hesaplamak.
- **Örtülme (occlusion):** Önde bir nesne varsa arkadaki nokta görünmez; renk almamalı.

> **Akılda kalsın:** Precision "doğru buldum mu", recall "hepsini buldum mu" sorusudur. Ayar val'de seçilir, test'e bakılmaz. Simülasyon sonucu gerçek dünya sonucu değildir.

**Kendini sına:**
1. 20 çantadan 18'ini bulan ama 2 de yanlış alarm veren modelin precision ve recall'u kaç?
2. Eşiği neden test setine bakarak seçmiyoruz?
3. Ezberlemenin belirtisi ne?

---

## Ders 6 — Baştan bugüne neler yaptık?

**Bu derste:** senin rolünü ve hattının hikâyesini baştan sona öğreneceksin. Ayrıntılar `MVP_PLAN.md` ve `AI_WORKLOG.md` dosyalarında.

### 6.1 Önce rolleri ayıralım: sen ne yaptın, Mustafa İlker Çınar ne yaptı?

Bu işlerde **sen hattın sahibisin** (owner), **Mustafa İlker Çınar (yapay zekâ kodlama asistanı) işi yapan**. Kayıtlarda bu ikisi hep ayrı yazılır. Kodun, deneylerin ve kayıt metinlerinin çoğunu Mustafa İlker Çınar yazdı; **yön, kararlar, onay ve teslim senin.**

**Kendi elinle yaptıkların:**
- Laptopa Docker'ı, NVIDIA Container Toolkit'i ve NVIDIA sürücüsünü kurdun; pip sabitleme satırını yazdın (9 Ekim).
- PR'ların hepsini sen açıp merge ettin: #1, #3, #4, #5, #6, #7, #12, #14, #15, #16, #17, #18, #20.
- Baran'ın PR #11'ine "Request changes" incelemesini sen gönderdin.
- Gazebo demosunu kendi bilgisayarında çalıştırıyorsun.

**Verdiğin kararlar:**

| Tarih | Karar |
| --- | --- |
| 21 Eki | AI işini Baran ile eşit ikiye böl; görsel hat sende |
| 21 Eki | Sınıflar: insan, araba, kamyon, sırt çantası (işaret nesnesi); lisansı sorunlu görüntüler hariç |
| 21 Eki | Ultralytics YOLO (AGPL lisansı) kullanma |
| 22 Eki | Eğitimi başlattın |
| 4 Kas | Plan revizyonu: renklendirme I6 olarak eklendi |
| 4 Kas | `dataset_v0.2`: aynı 4 sınıf, yaklaşık 1500 görüntü |
| 5 Kas | Sıra: önce fine-tune, sonra renklendirme |
| 7 Kas | Yeni modeli robot programına al (I9) |
| 7 Kas | Renkli bulutta yalnızca renkli noktalar olsun |

### 6.2 Hikâye: adım adım

**Adım 1 — Ortam (I0, 9 Ekim)**
- **Neden:** Model çalıştırmak için GPU'lu ve sürümleri sabit bir ortam gerekiyordu.
- **Ne yaptık:** `ika-dev-ai` imajını sabitledik ve laptop GPU'sunun konteynerden kullanılabildiğini doğruladık.

**Adım 2 — Planlama (21 Ekim)**
- AI işi ikiye bölündü ve senin kişisel planın (`MVP_PLAN.md`) açıldı.

**Adım 3 — İlk veri seti: `dataset_v0.1` (I1, 21 Ekim)**
- COCO 2017'den 4 sınıf seçildi: 8000 eğitim, 1000 doğrulama, 1994 test görüntüsü.
- Yalnızca lisansı uygun görüntüler alındı. Görüntüler Git'e konmadı, yalnızca tanım ve kontrol dosyaları konuldu.
- **Ders:** Veri seti merge edildikten sonra değiştirilemez; değişiklik yeni sürüm demektir.

**Adım 4 — Model seçimi (I2, 22–26 Ekim)**
- Üç model aynı testte karşılaştırıldı:
  - Faster R-CNN: AP 0.273
  - YOLOX-S: 0.363
  - **RF-DETR-Nano: 0.404** (seçildi; Apache lisanslı)
- İlk fine-tune denemesi modeli **kötüleştirdi** (0.391): ezberleme. Bu sonuç olumsuz olsa da kaydedildi.

**Adım 5 — ONNX (I3, 4 Kasım)**
- Model robotta hızlı çalışacak biçime (ONNX) çevrildi. Doğruluk birebir aynı kaldı (0.4044).
- Hız: GPU'da 17 ms, CPU'da 77–90 ms.

**Adım 6 — Robot programı (I4, 4 Kasım)**
- `perception_detector` adlı ROS programı yazıldı. Kamerayı dinler, modeli çalıştırır, tespitleri yayınlar.
- Kanal adlarını sözleşmeden okur; model ve veri sürümünü bildirir.

**Adım 7 — Gazebo'da canlı test ve yeni veri (I5, 4 Kasım)**
- Program Gazebo kamerasıyla canlı çalıştı.
- **"En yeni kare" kuralı** eklendi: kamera modelden hızlı olduğu için eski kareler atlanıyor. Görüntü gecikmesi 410 ms'den **137 ms'ye** düştü.
- **`dataset_v0.2`:** Gazebo'da rover kamerasının gözünden 1500 görüntü üretildi. Kutuları Gazebo kendisi verdi, yani elle etiketleme yapılmadı. Test seti eğitimde **hiç görülmemiş** 3B modellerden oluşuyor.
- **Sorun bulundu:** Hazır model simülasyonda sırt çantasını neredeyse göremiyordu (recall %18).

**Adım 8 — Fine-tune (I8, 7 Kasım)**
- Başarı kriterleri **eğitimden önce** yazılıp GitHub'a gönderildi.
- Model, Gazebo görüntüleri ve bir fotoğraf alt kümesiyle eğitildi (27 dakika).
- Sonuçlar:

| | Eski | Yeni |
| --- | --- | --- |
| Sim genel AP | 0.61 | **0.68** |
| Sırt çantası AP | 0.39 | **0.71** |
| Sırt çantası bulma (recall) | %18 | **%90** |
| Fotoğraf AP (unutma kontrolü) | 0.40 | 0.39 (izin verilen sınır içinde) |

- Bedeli: simde araçları birbirine biraz daha çok karıştırıyor.

**Adım 9 — Yeni modeli programa almak (I9, 7 Kasım)**
- **Model kartı:** Her modelin bilgileri tek bir YAML dosyasında. Model değiştirmek kod değiştirmek değil, kart değiştirmek.
- **Yakalanan tuzak:** Yeni modelin çıktı sırası belirsizdi. İki ihtimal ölçüldü: doğru sıra AP 0.68, yanlış sıra 0.06. Yanlış olanla insanlar "araba" diye etiketlenecekti.
- **Canlı test:** Yeni model 436 karenin 436'sında insan ve çantayı buldu; eski model çantayı hiç bulamadı.

**Adım 10 — Renklendirme (I6, 7 Kasım; PR #21)**
- LiDAR noktalarına kameradan renk veren `perception_colorizer` programı yazıldı:
  - örtülen noktalar renk almıyor;
  - rover hareket ederken renkler kaymıyor;
  - kare çok eskiyse ya da kalibrasyon yoksa o tarama yayınlanmıyor ("yanlış renk vermektense renk verme").
- Ölçüm: kırmızı test kutusunun noktalarının **%99,3'ü** doğru renklendi.
- Kalibrasyona yapay hata eklenince:

| Eklenen hata | Doğru renklenen | En kötü kayma |
| --- | --- | --- |
| 1° ya da 5 cm | %97 | 14 piksel |
| 2° ya da 10 cm | %94,5 | 25 piksel |

- **Çıkarım:** Gerçek araçta kalibrasyon 1° ve 5 cm'nin altında olmalı. Bu, mekanik ekip için bir gereksinim.

**Adım 11 — Baran'a destek (B1)**
- Baran'ın zemin veri setinde 4 hata bulundu ve düzeltmeleri (PR #13) ona gönderildi; Baran kabul etti.
- Ancak Baran PR #11'i, istediğimiz iki şey yapılmadan merge etti (Ders 9).

**Adım 12 — Öğrenme ve demo (PR #22)**
- Bu rehber, tek komutluk Gazebo demosu ve sunum görselleri hazırlandı.

**Adım 13 — Nesnenin 3B konumu (I10, 25 Kasım; PR #27, `EXP_FUSION_002`)**
- Tespit kutusunun içine düşen LiDAR noktalarından nesnenin konumu ve mesafesi hesaplandı. Örnek: "insan, 6,6 m önde".
- Ölçüm: 283 tespitin 283'ünde LiDAR noktası vardı. Yatay hata yaklaşık **15 cm**; bu hata sabit, çünkü LiDAR nesnenin ön yüzünü görüyor.
- Henüz yayınlanmıyor. Yayınlamak için sözleşmeye yeni alan eklemek, yani ADR gerekiyor; öneri Oğuzhan ve Zeynep'te.

**Adım 14 — Zeynep'e örnek paket (I11; PR #28)**
- Şemaya uygun 131 tespit mesajı ve renkli 3B bulut dosyaları (PLY) hazırlandı. Zeynep ekranını Gazebo açmadan geliştirebiliyor.

**Adım 15 — Köpek denemesi (PR #29)**
- Simde bir oyuncak köpek modeli 228 karenin 228'inde **"insan"** olarak tespit edildi.
- **Ders:** Model yalnızca 4 sınıf biliyor. Bilmediği dik duran bir şeyi en yakın sınıfa benzetebilir.
- Tankın hareketini etkilemez, çünkü engelden kaçma LiDAR'a bağlı. Ama operatör ekranında yanlış "insan" görünür. Çözümü I12 (hayvan sınıfları), isteğe bağlı.

**Adım 16 — Modeli herkesle paylaşmak (I13; PR #30)**
- Model dosyası 113 MB, GitHub'ın 100 MB sınırına sığmıyor.
- `fetch_models.sh` dosyayı indirir ya da klasörden kopyalar. Parmak izi (sha256) tutmazsa kurmaz.
- GitHub Release'e yükleme Oğuzhan'ın onayını bekliyor.

**Adım 17 — Hareket halinde ölçüm (I14; PR #31, `EXP_FUSION_003`)**
- O güne kadar bütün ölçümler tank dururkendi. Tank 0,27 ve 0,54 m/s hızla düz giderken ölçtük. Sonuçlar:
  - tespit **%100**;
  - konum hatası yaklaşık **16 cm**;
  - renklendirme **%99,4–99,6**.
- Yani dururkenki sonuçlarla aynı. Önceden yazılan 21 hedefin 20'si geçti.
- Kalan hedef bir tasarım hatasıydı: kırmızı kutu, tankın dönmediği tarafta kaldığı için dönüşte hiç görünmedi.

**Adım 18 — Dönüş ve yanlış alarmlar (I15; `EXP_FUSION_004`)**
- Kutu dönüş yönüne konup ölçüm tekrarlandı. Dönüşte renklendirme **%99,5**, en hızlı dönüşte de (0,93 rad/s) geçti.
- **Yanlış alarm** ölçüsü ilk kez eklendi. Önceden yazılan eşleştirme kuralına göre 18 alarm sayıldı, yani hedef kaldı.
- Alarmlar tek tek incelendi. **18'i de kadrajın kenarında yarım görünen gerçek insan veya çanta.** Olmayan bir şeyin tespit edildiği hiçbir durum yok (560 tarama).
- **Ders:** Ölçüm kuralı da hatalı olabilir. Sonradan kuralı değiştirip "geçti" yazmıyoruz; hatayı açıkça yazıyoruz.
- Ayrıca testlerdeki "ara sıra kalan hata" bulundu ve düzeltildi:
  - **Neden:** Önceki testte kapatılan program, ROS'un ağ haritasında birkaç an daha görünüyordu.
  - **Sonuç:** Sıfırdan 12 derlemede de 33/33 test geçti.

> **Akılda kalsın:** Hikâye şu: veri → model seçimi → robotta çalışır hale getirme → simde test → sorun bulma (çanta görünmüyor) → kendi verimizle düzeltme → renkli 3B bulut → 3B konum → hareket halinde de ölçme. Her adım ölçüldü ve kaydedildi.

**Kendini sına:**
1. Model neden ilk fine-tune'da kötüleşti, ikincide iyileşti?
2. "En yeni kare" kuralı hangi sorunu çözdü?
3. Model kartı neden faydalı?

---

## Ders 7 — Gazebo'da kendin dene

**Bu derste:** yaptığımız her şeyi kendi ekranında görmeyi ve Gazebo'yu kullanmayı öğreneceksin. Bu adımlar 25 Kasım'da güncel `develop` üzerinde denendi; 7.5, 7.6 ve 7.7 bölümleri 27 Kasım'da eklendi ve denendi.

### 7.1 Hazırlık

- **Docker ayarı:** `docker/docker-compose.override.yml` dosyası senin bilgisayarına özel ve hazır. NVIDIA ve ekran ayarlarını içeriyor; Git'e girmez.
- **Modeller:** `~/ika_data` altında hazır. Başka bir bilgisayarda önce `bash ai/tools/fetch_models.sh` çalıştır.
- **Güncel kod:** `git checkout develop && git pull`.

### 7.2 Başlat ve kapat

VS Code'da **Terminal → New Terminal** aç. Proje klasöründe (`~/Desktop/IKA`):

```bash
bash ai/tools/demo_perception.sh start            # her şeyi başlat (1-2 dakika)
bash ai/tools/demo_perception.sh start zeroshot   # aynısı, ama ESKİ modelle (karşılaştırma için)
bash ai/tools/demo_perception.sh drive            # rover'ı klavyeyle sür (ayrı bir terminalde)
bash ai/tools/demo_perception.sh stop             # her şeyi kapat
```

`start` açıldığında üç pencere gelir; `Alt+Tab` ile aralarında geçiş yapabilirsin:

| Pencere | Ne görürsün |
| --- | --- |
| **Gazebo** | Ağaçlık alan, rover ve test için eklenen insan, sırt çantası ve kırmızı kutu. Bu nesneler dünya dosyasına yazılmaz, yalnızca o çalışmada vardır. |
| **IKA detections** | Kamera görüntüsü: insanın çevresinde kırmızı, çantanın çevresinde mor kutu |
| **RViz** | Robot ve önündeki renkli noktalar |

### 7.3 Gazebo ve RViz'i kullanmak

**Gazebo:**
- **Tekerlek:** yakınlaş ve uzaklaş.
- **Sol tıkla sürükle:** sahneyi kaydır.
- **Tekerleğe basılı tutup sürükle:** sahneyi döndür.
- **⏸ / ▶ (sol alt):** simülasyonu durdur / devam ettir.
- **Nesne taşımak:**
  1. Üst çubuktan **Translate** aracını seç (`T`).
  2. Nesneye tıkla.
  3. Çıkan oklardan birini sürükle.
  4. `Esc` ile seçimi bırak.
- **Nesneyi döndürmek:** **Rotate** aracı (`R`).
- **Nesneye odaklanmak:** sağdaki **Entity Tree** listesinde nesneye sağ tıkla → **Move to**.

**RViz:**
- **Sol tık sürükle:** döndür. **Tekerlek:** yakınlaş.
- Soldaki **Displays** listesinde katmanları onay kutularıyla aç/kapa. `LiDAR` katmanını açarsan tam taramayı gri renkte görürsün.

### 7.4 Beş test: her biri bir işini gösterir

| # | Neyi test ediyorsun | Ne yap | Ne görmelisin |
| --- | --- | --- | --- |
| 1 | Tespit (I4) | IKA detections penceresine bak | `person 0.9x` ve `backpack 0.9x` kutuları |
| 2 | Güncel bilgi (I5) | Gazebo'da insanı `T` ile uzaklaştır | Kutu insanla birlikte hareket eder; çok uzakta kaybolur |
| 3 | Fine-tune (I8, I9) ⭐ | `stop`, sonra `start zeroshot` | Eski model **çantayı görmez**. `stop` ve `start` ile yeni modele dön |
| 4 | Renklendirme (I6) | RViz'de `LiDAR` katmanını aç; Gazebo'da kırmızı kutuyu taşı | Gri tüm tarama, renkli yalnızca kameranın gördüğü kısım; kırmızı noktalar kutuyla birlikte gider |
| 5 | Hareket halinde | Ayrı terminalde `drive`; `j`/`l` dön, `i` ileri, `k` dur (tuşu basılı tut) | Kutular ve renkli bölge rover'la birlikte değişir |

**Not:** Oğuzhan'ın araç katmanında artık önde engel varsa aracı durduran bir kapı var. Kırmızı kutuya doğru sürerken rover durursa bu normaldir.

### 7.5 Tespitleri yer istasyonu ekranında görmek (R11 + Zeynep'in ekranı)

Demo açıkken (`start`), **yeni bir terminalde**:

```bash
bash ai/tools/demo_ground_station.sh start   # MQTT sunucusu + Gateway + Zeynep'in backend'i ve ekranı (ilk sefer 1-2 dk)
```

Komutun en sonda yazdığı adresi (örneğin `http://172.18.0.2:5173`) tarayıcında aç.

| Ne yap | Ne görmelisin |
| --- | --- |
| Sağdaki **KAMERA TESPİTLERİ** paneline bak | "İnsan, doğrulandı, %9x" ve "İşaret nesnesi, doğrulandı, %9x"; kutular, `simulated` etiketi ve en altta model sürümü |
| Üst çubuğa bak | Backend ve Broker yeşil, "reddedilen: 0" |
| Gazebo'da insanı `T` ile kameranın dışına taşı | Panelde insan kaybolur; hiçbir şey kalmazsa "Şu an tespit yok" yazar |
| **3B bulut** sekmesi | Örnek paketteki renkli harita. Canlı 3B aktarım henüz yok (TBD) |

Kapatmak için `bash ai/tools/demo_ground_station.sh stop`. Demonun `stop` komutu da bunları kapatır. Node.js ya da Python bilgisayarına kurulmaz; hepsi Docker içinde çalışır.

### 7.6 Bilinen zayıflığı kendi gözünle görmek: köpek

```bash
docker exec ika-demo-sim bash -lc 'source /opt/ros/humble/setup.bash && bash /workspace/IKA/ai/tools/spawn_test_dog.sh'
```

- Köpek (oyuncak modeli, ~0,7 m) rover'ın 3,5 m önüne konur.
- **Önemli:** Köpeği "insan" sanma durumu **sahneye bağlı**.
  - 25 Kasım denemesinde sahnede **yalnızca köpek** vardı ve 228 karenin hepsinde `person` dendi.
  - 27 Kasım'da köpek test insanının önüne konduğunda ise köpek için hiçbir tespit çıkmadı; yalnızca insan ve çanta görüldü.
- Zayıflığı görmek için Gazebo'da test insanını ve çantayı uzaklaştır (`T` ile taşı), ya da demoyu nesneler eklenmeden aç.
- Kaldırmak için Gazebo'da **Entity Tree**'de `test_dog`'a sağ tıkla → **Delete**.

### 7.7 Kontrol listesi: hangi işin nasıl test edilir?

| İş | Test | Bölüm |
| --- | --- | --- |
| Tespit (I4, I9) | Tespit penceresinde kutular | 7.4 Test 1 |
| En yeni kare (I5) | İnsanı taşı, kutu gecikmeden takip etsin | 7.4 Test 2 |
| Fine-tune (I8) | `start zeroshot`: eski model çantayı görmez | 7.4 Test 3 |
| Renklendirme (I6) | RViz'de kırmızı kutunun noktaları kırmızı | 7.4 Test 4 |
| Hareket halinde (I14, I15) | `drive` ile sür ve dön | 7.4 Test 5 |
| Yer istasyonuna gidiş (I16, R11, W08) | Tarayıcıda Kamera tespitleri paneli | 7.5 |
| Bilinen zayıflık | Köpek tek başınayken `person` | 7.6 |
| Otomatik testler (isteğe bağlı) | `bash ai/tools/run_detection_path_check.sh` (W08 ölçümü), `colcon test` | Ek A |

### 7.8 Sorun giderme

| Belirti | Çözüm |
| --- | --- |
| Pencere açılmıyor | `xhost +si:localuser:$(id -un)` çalıştır (küçük harf `si`), sonra `stop` ve `start` |
| Gazebo çok yavaş, logda `libGL error ... iris` | NVIDIA sürücüsü güncellendiyse bilgisayarı yeniden başlat |
| `already in use` hatası | Önce `stop` |
| Tespit penceresi boş | 30 saniye bekle; olmazsa `stop` ve `start` |
| RViz'de renkli nokta yok | 10–20 saniye bekle; harita kendini başlatıyor |
| `executable ... not found` ya da `No module named rover_perception` | `git pull` ile `develop`ı güncelle; 26 Kasım'dan beri `--symlink-install` de çalışıyor |
| Yer istasyonu adresi açılmıyor | 1–2 dakika bekle. Olmazsa: `docker exec ika-demo-gs-frontend tail /tmp/vite.log` ve `docker exec ika-demo-gs-backend tail /tmp/gs.log` |
| Panelde tespit yok ama Gazebo'da insan var | Gateway sürüm bilgisini 5 saniyede bir yeniler; 10 saniye bekle |

> **Akılda kalsın:** `start` → izle → `start zeroshot` ile karşılaştır → `drive` ile sür → `stop`. En güçlü kanıt Test 3: eski model çantayı görmüyor, yeni model görüyor.

**Kendini sına:**
1. Gazebo'da bir nesneyi nasıl taşırsın?
2. Eski modelle yeni modeli nasıl karşılaştırırsın?
3. RViz'de gri ve renkli noktalar neyi gösterir?

---

## Ders 8 — Neden böyle çalışıyoruz? (kurallar)

**Bu derste:** ekibin çalışma kurallarını ve her birinin nedenini öğreneceksin.

| Kural | Neden |
| --- | --- |
| Her iş ayrı bir dalda yapılır ve PR ile `develop`'a girer; `main`'e dokunulmaz | Kimse kimsenin işini bozmaz; `main` yalnızca sürüm içindir |
| PR'lar "Create a merge commit" ile birleştirilir | Squash commit kimliklerini değiştirir: üst üste kurulu PR'larda çakışma çıkarır ve kanıtları siler |
| Her iş bitince kayıtlar güncellenir: `ACTIVE_TASK`, `STATUS`, `WORKLOG`, `HANDOFF` ve senin `AI_WORKLOG`'un | Ekip ne yapıldığını, neyin denenmediğini ve riskleri bilsin |
| Kanal adı ya da donanım değeri uydurulmaz; bilinmeyen değer `TBD` yazılır | Uydurma bir değer gerçek araçta tehlikeli olabilir |
| Her sonuç bir deney kaydına bağlanır (`ai/experiments/EXP_*`) | Başkası aynı komutla aynı sonucu alabilmeli |
| Kriter önceden yazılır; eşik val'de seçilir | Sonuçlarla kendimizi kandırmamak için |
| Laptop sonucu Jetson sonucu değildir; sim sonucu gerçek sonuç değildir | Abartılı iddia yanlış karara yol açar |
| Plan değişikliği yalnızca **senin onayınla** yapılır | Planın sahibi sensin |

> **Akılda kalsın:** Kuralların hepsinin amacı aynı: ekip birbirini bozmasın, her iddia kanıtlansın, kimse kendini kandırmasın.

**Kendini sına:**
1. Bilmediğimiz bir donanım değeri için ne yazıyoruz?
2. Kayıt dosyaları neden her iş sonunda güncelleniyor?

---

## Ders 9 — Takvim, sıradaki işler, açık konular

**Bu derste:** takvimde nerede olduğumuzu ve bizi neyin beklediğini öğreneceksin.

### 9.1 Takvim (`deadlines.pdf`, AI sayfası)

| Hafta | Tarih | AI hedefi | Durum |
| --- | --- | --- | --- |
| W01–W03 | 26 Eki–15 Kas | Veri seti, model, tespit yayını | ✅ |
| W04 | 16–22 Kas | Renklendirme prototipi | ✅ |
| **W05** | **23–29 Kas (şu an)** | Renkli bulut ile tespitin tutarlılığı | ✅ I10; ayrıca hareket halinde ölçüm (I14, I15) |
| W06 | 30 Kas–6 Ara | Gelen donanımı parametrelemek | Donanım gelirse |
| W07 | 7–13 Ara | Renkli bulutu yer istasyonunda göstermek (Zeynep ile) | Örnek paket hazır (I11); canlı gösterim Zeynep + Oğuzhan R15 |
| W08 | 14–20 Ara | AI çıktılarının uçtan uca yolu (Gateway, Oğuzhan) | ⏳ |
| W09 | 21–27 Ara | Metrikleri sürüm adayıyla teslim etmek | ⏳ |
| W10 | 28 Ara–3 Oca | **31 Aralık:** model, veri seti, demo ve raporu dondurmak | ⏳ |
| W11–W14 | Ocak | Jetson, gerçek kalibrasyon, saha provası | Donanıma bağlı |

Ortak kontrol noktaları:
- G05 (13 Ara): renkli 3B + sentetik tehlike + arayüz.
- G07 (27 Ara): sürüm adayı.
- G08 (31 Ara): dönem sonu.

Oğuzhan'ın durumu: R6 (harita), R7 (bayat veride durdurma kilidi) ve R8 (Nav2 komut zinciri) bitti; şu an R13 (alan tarama) üzerinde. R15'te bizim renkli bulutumuzu, R11'de tespitlerimizi sisteme bağlayacak.

### 9.2 Sıradaki işler (önerilen)

1. **W09 raporu:** Bütün ölçümleri (EXP_AI, EXP_FUSION) tek bir rapor ve sunum tablosunda toplamak.
2. **C2:** Zeynep'in sınıf listesi onayı.
3. **W07–W08:** Zeynep ve Oğuzhan ile yer istasyonunda gösterim. W08'in uçtan uca ölçümü Oğuzhan'ın R11'ine bağlı.
4. **İsteğe bağlı:** I12 hayvan sınıfları; kenardaki yarım nesneleri de doğru sayan yeni bir yanlış alarm ölçüsü.
5. **Ocak:** Jetson + TensorRT hız ölçümü, gerçek kalibrasyon, gerçek kamera görüntüleriyle yeniden eğitim.

### 9.3 Açık konular

| Konu | Kimden cevap bekleniyor |
| --- | --- |
| Renkli bulutta "yalnız renkli noktalar" kararı kabul mü? | Zeynep, Oğuzhan |
| Tespitlerin model sürüm bilgisinin Gateway'e aktarılması | Oğuzhan |
| Ekip dokümanındaki `--symlink-install` ve `xhost +SI:` komutları çalışmıyor | Oğuzhan |
| `background_mineralized_pocket` metrikte nasıl sayılacak? (PR #11 bu karar yazılmadan merge edildi) | Baran |
| PR #19 (Baran'ın filtreleme işi): review gönderildi, düzeltme bekleniyor | Baran |
| Model dosyası için GitHub Release onayı; algılamanın ana başlatma komutuna eklenmesi; R11 iş bölümü | Oğuzhan |
| Tespitlere 3B konum eklensin mi (ADR) | Oğuzhan, Zeynep |

**Riskler:**
- (Çözüldü, 25 Kasım) Testlerdeki ara sıra hata: önceki testin programı ROS ağ haritasında bir an daha görünüyordu.
- Model bilmediği dik nesneleri (ör. köpek) "insan" sanabiliyor.
- Simde hareket bulanıklığı yok; gerçek kamerada hareket halindeki başarı daha düşük olabilir.
- Laptopta hız: tespit yaklaşık 125–130 ms, renklendirme yaklaşık 150 ms.
- Gerçek kamerada başarı henüz bilinmiyor.

> **Akılda kalsın:** Şu an W05'teyiz. Yazılım için 31 Aralık'a kadar bu hafta dahil 6 hafta var. W05'in işi bitti. Sırada W09 raporu ve ekip entegrasyonu var.

**Kendini sına:**
1. Yazılım son tarihi ne ve hangi haftaya denk geliyor?
2. W05'in AI hedefi ne?

---

## Ders 10 — Hocaya sunum: AI tarafı

**Bu derste:** AI kısmını hocaya nasıl anlatacağını öğreneceksin. Akış 8–10 dakika için hazırlandı; süre kısaysa ⭐ işaretli slaytları anlat.

### 10.1 Ana mesaj

> "Rover'ın ön kamerasıyla insan, araç ve işaret nesnesini tespit eden ve LiDAR haritasını kamerayla renklendiren algılama sistemini kurduk. Her adımı ölçtük, simülasyonda canlı çalıştırdık ve sınırlarını açıkça kaydettik."

Hocanın aklında üç şey kalsın:
1. **Ne yapıyor:** operatöre bilgi ve renkli 3B harita sağlıyor.
2. **Nasıl doğruladık:** her iddia bir deney kaydına bağlı.
3. **Dürüst sınır:** sonuçlar simülasyonda ve laptopta alındı.

### 10.2 Slayt akışı

| # | Başlık | Göster | Söyle |
| --- | --- | --- | --- |
| ⭐1 | Görevimiz | Ders 2'deki veri akışı | "Görsel hattı ben yürütüyorum; çıktılarım iki kanal. Algılama aracı sürmez, operatöre bilgi verir." |
| ⭐2 | Neden bu sınıflar? | Ders 1'deki sınıf tablosu | "İnsan ve araç durumsal farkındalık için. Çanta zararsız işaret nesnesi; gerçek mayınla test yasak." |
| 3 | Veri | `sunum_gorselleri/2_dataset_v02_gazebo_modelleri.jpg` | "COCO'dan 4 sınıf; ayrıca Gazebo'da rover gözünden ürettiğimiz 1500 görüntü. Etiketleri Gazebo verdi." |
| 4 | Model seçimi | Üç modelin AP değeri | "RF-DETR-N hem en doğru hem Apache lisanslı. İlk fine-tune kötüleştirdi; bunu da kaydettik." |
| ⭐5 | Sorunu bulduk ve çözdük | `sunum_gorselleri/4_sonuc_grafigi.png` | "Model simde çantayı %18 buluyordu; kendi verimizle eğittik, %90'a çıktı. Kriterleri eğitimden önce yazdık." |
| ⭐6 | Robotta çalışır hale getirme | `sunum_gorselleri/1_eski_vs_yeni_model_gazebo.jpg` | "ONNX'e çevirdik, doğruluk aynı. Model kartıyla model değiştirmek kolay. Gecikmeyi 410'dan 137 ms'ye indirdik." |
| ⭐7 | Renkli 3B bulut | `sunum_gorselleri/3_renkli_lidar_bulutu.jpg` | "%99,3 doğru renk. 1°/5 cm kalibrasyon hatası doğruluğu %97'ye düşürüyor; bu mekanik ekip için bir gereksinim." |
| 8 | Çalışma disiplini | Deney klasörleri | "Her iş PR ile, testlerle ve deney kaydıyla." |
| ⭐8b | Hareket halinde de çalışıyor mu? | `EXP_FUSION_003/004` tabloları | "Tank en yüksek hızda giderken ve dönerken de insanı her karede buldu, konumu ~16 cm hatayla verdi, renkler %99 doğru. Kriterleri ölçmeden önce yazdık. Bir hedef kendi ölçüm kuralımızın hatası yüzünden kaldı; bunu da yazdık." |
| 8c | Bilinen zayıflık | `sunum_gorselleri/5_oyuncak_kopek_person_yanilgisi.jpg` | "Model 4 sınıf biliyor; köpeği insan sandı. Araç güvenliğini etkilemez (LiDAR), ama ekranda yanlış bilgi olur; çözümü hayvan sınıfları." |
| ⭐9 | Sınırlar ve sıradakiler | Ders 9 takvimi | "Simülasyon ve laptop sonuçları; gerçek kamera ve Jetson henüz yok. Sırada yer istasyonu entegrasyonu ve gerçek kamerayla yeniden eğitim." |

### 10.3 Canlı demo

1. Sunumdan bir gün önce `start` ile dene ve **ekran kaydı** al (yedek video). Ubuntu'da `Print Screen` tuşu açılan araçta video kaydı seçeneği sunar.
2. Sunumda sırası:
   - IKA detections penceresini göster;
   - Gazebo'da insanı sürükle;
   - RViz'de renkli noktaları göster;
   - `drive` ile rover'ı döndür.
3. Bir şey ters giderse hemen yedek videoya ya da görsellere geç.

### 10.4 Olası sorular

| Soru | Cevap |
| --- | --- |
| Rover insanı görünce ne yapıyor? | Hiçbir şey, bilinçli olarak. Bilgiyi operatöre gönderiyor. Çarpışma önleme LiDAR ve Nav2'nin işi. |
| Neden mayın sınıfı yok? | Gerçek mayınla test yasak. Zemin hattı (Baran) yalnızca "şüpheli bölge" der, "güvenli" demez. Görselde zararsız işaret nesnesi kullanıyoruz. |
| Gerçek dünyada da çalışacak mı? | Bilmiyoruz ve bunu açıkça kaydettik. Gerçek kamera geldiğinde ölçeceğiz. |
| Neden YOLO kullanmadınız? | Ultralytics YOLO sürümleri AGPL lisanslı. YOLOX-S'i (Apache) denedik; RF-DETR-N daha iyi çıktı. |
| Eşik nasıl seçildi? | Test setine bakılmadan, val setinde precision–recall dengesine göre. |
| Köpeği ya da başka hayvanı ne yapıyor? | Simde oyuncak köpeği "insan" sandı; ağaç, kaya ve kutuya hiçbir şey demiyor. Hayvan sınıfı eklemek planda (I12). Engelden kaçmayı LiDAR yaptığı için tank yine durur ya da kaçar. |
| Tank hareket ederken de çalışıyor mu? | Simde evet: 0,54 m/s düz giderken ve 0,93 rad/s dönerken tespit %100, renklendirme %99. Gerçek kamerada bulanıklık olacağı için tekrar ölçülecek. |
| Hız yeterli mi? | Laptop CPU'sunda saniyede yaklaşık 7–8 kare. Hedef Jetson'da TensorRT; henüz ölçülmedi. |
| Senin payın ne? | Görsel hattın sahibiyim: yönü ve kararları verdim, ortamı kurdum, PR'ları teslim ettim, Baran'ın işini inceledim, sonuçları Gazebo'da kendim test ettim. Kod, deney ve kayıtların yazımında **Mustafa İlker Çınar (AI kodlama asistanı)** kullandım; kimin ne yaptığı kayıtlı. |

### 10.5 Söylememen gerekenler

- "Rover mayın buluyor" ya da "alan güvenli". Doğrusu: "şüpheli bölge işaretliyor".
- "Jetson'da çalışıyor". Doğrusu: "laptopta ölçtük".
- "Gerçekte %90 buluyor". Doğrusu: "simülasyon testinde %90".
- Gazebo dünyasını kendi işin gibi anlatmak. Dünya, robot modeli ve sensörler Oğuzhan'ın işi.
- AI asistanı kullanımını gizlemek. **Okulun yapay zekâ kullanım kuralını önceden kontrol et.**

> **Akılda kalsın:** Hikâyeyi şöyle anlat: sorun (çanta görünmüyor) → çözüm (kendi verimiz) → kanıt (ölçüm ve canlı demo) → dürüst sınır.

---

## Ek A — Dosya haritası

```text
IKA/
├── compatibility/                 # SÖZLEŞME: kanal adları, frame'ler, QoS
├── docs/                          # mimari, donanım, simülasyon belgeleri
├── docker/                        # Docker dosyaları
├── deadlines.pdf                  # haftalık takvim
├── people/mustafa_ilker_cinar/
│   ├── MVP_PLAN.md                # senin planın
│   ├── AI_WORKLOG.md              # her oturumun ayrıntılı kaydı
│   ├── OGRENME_REHBERI.md         # bu dosya
│   └── sunum_gorselleri/          # sunum görselleri
├── workspaces/ai_perception/      # ekip kayıtları (ACTIVE_TASK, STATUS, WORKLOG, HANDOFF)
├── ai/
│   ├── datasets/                  # veri seti tanımları ve araçları
│   ├── eval/, train/              # değerlendirme ve eğitim
│   ├── models/                    # model kartları
│   ├── experiments/               # deney kayıtları (EXP_AI_001…009, EXP_FUSION_001)
│   └── tools/                     # demo_perception.sh, detection_viewer.py, spawn_test_objects.sh
└── ros2_ws/src/rover_perception/  # SENİN PAKETİN: tespit ve renklendirme programları
~/ika_data/                        # Git dışı: görüntüler, modeller, deney çıktıları
```

---

## Ek B — Sözlük

| Terim | Anlamı |
| --- | --- |
| **AP** | Tespit modelinin genel başarı ölçüsü (0–1) |
| **Branch / commit / PR** | Çalışma dalı / kayıtlı değişiklik / birleştirme başvurusu |
| **colcon** | ROS paketlerini derleyen ve test eden araç |
| **COCO** | Büyük, herkese açık nesne tespiti veri seti |
| **Docker imajı / konteyner** | Mühürlü ortam kalıbı / onun çalışan kopyası |
| **E-stop** | Acil durdurma düğmesi |
| **Extrinsics / intrinsics** | Sensörler arası konum ve açı farkı / kameranın iç ayarları |
| **Fine-tune / zero-shot** | Kendi verimizle ek eğitim / eğitmeden kullanım |
| **Frame / TF** | Koordinat sistemi / sistemler arası dönüşüm |
| **Gateway** | ROS ile yer istasyonu arasındaki köprü |
| **GATED** | Planda "kapısı açılmadan başlanamaz" durumu (Jetson) |
| **GLIM** | Simde kullanılan 3B haritalama yazılımı |
| **HANDOFF** | Başka birine iş ya da soru devri kaydı |
| **IoU** | İki kutunun örtüşme oranı |
| **Jetson Orin NX** | Araçtaki küçük, ekran kartlı bilgisayar |
| **LiDAR** | Lazerle 3B nokta bulutu üreten sensör |
| **Model kartı** | Modelin sürümü, parmak izi, sınıf sırası ve eşiği (`ai/models/*.yaml`) |
| **MVP** | Planındaki adım (I0…I9) |
| **Nav2** | ROS'un rota planlama ve takip sistemi |
| **Node / topic** | ROS programı / mesaj kanalı |
| **ONNX / TensorRT** | Taşınabilir model biçimi / Jetson'da hızlandırma aracı |
| **Overfitting** | Ezberleme |
| **Precision / recall / F1** | Doğruluk / bulma oranı / ikisinin dengesi |
| **QoS** | Mesaj iletim ayarları |
| **RViz** | 3B görüntüleme aracı |
| **sha256** | Dosyanın parmak izi |
| **Sim-to-real** | Simülasyondan gerçeğe geçişteki fark |
| **suspected_hazard / scanned_no_indication** | Şüpheli bölge / belirti yok (güvenli değil!) |
| **TBD** | Henüz belirlenmedi; uydurulmaz |
| **train / val / test** | Eğitim / ayar seçme / final ölçüm verisi |

---

## Ek C — Kendi kendine öğrenme yol haritası

Her adıma 1–3 saat ayır:

1. **Linux terminali:** `cd`, `ls`, `cat`, `grep`, dosya izinleri. Ders 7'deki komutları anlayarak çalıştır.
2. **Docker:** imaj ve konteyner, `docker ps`, `docker exec -it`.
3. **ROS 2 Humble resmi öğreticileri:** "Beginner: CLI tools" ve "Beginner: Client libraries". Sonra `ros2_ws/src/rover_perception/scripts/detection_node.py` dosyasını satır satır oku.
4. **TF:** `ros2 run tf2_ros tf2_echo map lidar_link` ile dene; RViz'de TF katmanını aç.
5. **Tespit ölçütleri:** Ders 5'teki örneği farklı sayılarla elle hesapla; `ai/experiments/EXP_AI_006/README.md` dosyasını oku.
6. **Kamera geometrisi:** pinhole kamera modeli; `rover_perception/colorize.py` içindeki `project()` fonksiyonu.
7. **Git:** Küçük bir dalda bir yazım hatasını düzeltip PR açmayı dene.
8. **Proje belgeleri:** `docs/00_overview/MINE_AWARE_AREA_SURVEY.md`, `docs/02_system_architecture/SYSTEM_ARCHITECTURE.md`.

Her yeni çalışmaya başlamadan önce `AI_WORKLOG.md` dosyasındaki en üst kaydı oku; nerede kaldığını hızla hatırlarsın.

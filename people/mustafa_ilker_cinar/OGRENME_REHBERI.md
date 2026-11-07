# İlker'in Öğrenme Rehberi — TURAN İKA projesinde AI/Algılama hattı

Bu dosya Mustafa İlker Çınar için yazıldı. Projenin ne olduğunu, kimin ne yaptığını, hangi parçaların olduğunu ve olacağını, kullandığımız ortamları, senin hattında (AI/Algılama) baştan bugüne neler yaptığımızı, bunları Gazebo'da kendi gözünle nasıl göreceğini ve bundan sonra ne yapacağımızı anlatır.

Okuma önerisi: Önce 1–3. bölümleri bir kez baştan sona oku (büyük resim). Sonra 6. bölümdeki adımlarla Gazebo'yu kendi ekranında aç. Ardından 7. bölümü (yaptıklarımız) deney kayıtlarına bakarak yavaş yavaş oku. Bilmediğin bir kelime çıkarsa en sondaki **Sözlük**'e bak.

Bu belge bir öğretim belgesidir; teknik "doğruluk kaynağı" değildir. Bir bilgi burada başka, kanonik dosyada başka yazıyorsa kanonik dosya geçerlidir. Kanonik dosyalar: `PROJECT_STATUS.md`, `docs/03_hardware/CURRENT_HARDWARE_STATE.md`, `compatibility/*.yaml`, deney kayıtları `ai/experiments/*`.

Son güncelleme: 2026-11-07 (I6 tamamlandığı gün; "algılama neden var", hocaya sunum hazırlığı ve 7.0 "Senin rolün ve kararların" eklendi).

---

## İçindekiler

1. [Proje ne?](#1-proje-ne)
2. [Ekip: kim ne yapıyor?](#2-ekip-kim-ne-yapıyor)
3. [Sistem nasıl çalışıyor? (büyük resim)](#3-sistem-nasıl-çalışıyor-büyük-resim)
4. [Parçalar: elimizde ne var, ne gelecek, ne işe yarıyor?](#4-parçalar-elimizde-ne-var-ne-gelecek-ne-işe-yarıyor)
5. [Ortamlar ve araçlar: Linux, Docker, ROS 2, Gazebo, Git](#5-ortamlar-ve-araçlar)
6. [Gazebo'da kendi gözünle görmek (adım adım)](#6-gazeboda-kendi-gözünle-görmek)
7. [Senin hattında baştan bugüne neler yaptık](#7-senin-hattında-baştan-bugüne-neler-yaptık)
8. [AI kavramları: anlamadan geçme](#8-ai-kavramları)
9. [Dosya haritası: ne nerede?](#9-dosya-haritası)
10. [Çalışma kuralları: neden böyle çalışıyoruz?](#10-çalışma-kuralları)
11. [Takvim: neredeyiz, ne yapacağız?](#11-takvim-neredeyiz-ne-yapacağız)
12. [Açık işler, riskler, bekleyen cevaplar](#12-açık-işler-riskler-bekleyen-cevaplar)
13. [Hocaya sunum: AI tarafı (ne anlatmalısın?)](#13-hocaya-sunum-ai-tarafı)
14. [Öğrenme yol haritası](#14-öğrenme-yol-haritası)
15. [Sözlük](#15-sözlük)

---

## 1. Proje ne?

**TURAN İKA**, paletli (tank gibi zincirli) bir **İnsansız Kara Aracı**dır. Ekip adı **TURAN Robotics**, yer istasyonu yazılımının adı **TURAN Ground**. Repo adı tarihsel olarak `IKA` kalıyor; eski marka adı BÖRÜ'ydü.

Okulun Senior Design (bitirme) projesidir. Akademik hedef şudur: Operatör, yer istasyonundaki haritada sınırlı bir alan seçer. Rover o alana **kendi kendine (otonom)** gider ve alanı tarar. Tararken şunları yapar:

- alanın **3B haritasını** çıkarır;
- zemin dedektöründen gelen **şüpheli belirtileri** haritada işaretler;
- şüpheli yerlerden **kaçınan** bir rota önerir;
- ön kameradan **insan, araç ve işaret nesnesi** gibi şeyleri algılar ve renkli bir 3B görüntü üretir.

### Çok önemli bir dil kuralı: "güvenli" demiyoruz

Projede mayına duyarlı tarama (*mine-aware survey*) var. Ama bu bir mayın temizleme aracı değil. Rover'ın kendi ölçümü yalnızca şu durumları üretebilir:

- `unknown`: henüz taranmadı.
- `scanned_no_indication`: tarandı, belirti alınmadı. **Bu "güvenli" ya da "temiz" demek DEĞİLDİR.**
- `suspected_hazard`: şüpheli bölge.
- `degraded_scan`: ölçüm güvenilmez; sensör, konum ya da zaman sorunu var.

"Temiz/güvenli" kararını yalnızca yetkili dış kurumlar verebilir. Biz kodda, raporda ve konuşmada da bu dili koruyoruz (`docs/00_overview/MINE_AWARE_AREA_SURVEY.md`). Gerçek patlayıcı veya mayınla test **yasak**. Testler sentetik (yapay) ve zararsız hedeflerle yapılır. Bu yüzden görsel sınıflarımızdaki "işaret nesnesi" sıradan bir **sırt çantası** (`backpack`).

### Görsel algılama (senin işin) neden var? Rover bununla ne yapmaz?

Sık karıştırılan bir nokta: **İKA insanı takip etmez**; rover bir insanın peşinden gitmez. Mimari belgesi İKA'yı tehlikeli alan keşfi, 3B haritalama, mayına duyarlı tarama ve **"AI destekli durumsal farkındalık"** (*AI-assisted situational awareness*) aracı olarak tanımlar (`docs/02_system_architecture/SYSTEM_ARCHITECTURE.md`). Görsel algılama bu son kısımdır.

**Senaryo:**
- Rover, operatörden uzakta bir alanı tek başına tarıyor.
- Operatör TURAN Ground'un başında; rover'ın önünü gözüyle göremiyor.
- Ön kamera "5 m önde bir **insan** var", "ileride bir **araç** var" ya da "zeminde bir **işaret nesnesi** var" diye tespit ediyor.
- Bu bilgi `/perception/detections` → Gateway → yer istasyonu yoluyla **operatörün ekranına** gider.
- Operatör kararını **kendisi** verir. Tespit, operatörün uzaktaki gözü gibidir.

| Sınıf | Rolü (`classes.yaml`) | Neden |
| --- | --- | --- |
| `person` | durumsal farkındalık | Tehlikeli alanda insan olması operatörün mutlaka bilmesi gereken bilgi |
| `car`, `truck` | durumsal farkındalık | Alanda araç varsa operatör bilmeli |
| `backpack` | **zararsız işaret nesnesi** | Gerçek mayın ya da patlayıcıyla test yasak. Sıradan bir nesneyi "ilgi çeken nesne" yerine kullanıp sistemin belirli bir nesneyi bulup gösterebildiğini kanıtlıyoruz. |

**Rover bir insan görünce ne yapar? Hiçbir şey; bu bilinçli bir tasarım.**
- **AI motoru sürmez.** Hareket yalnızca Nav2 → Collision Monitor → `/cmd_vel` güvenlik zincirinden geçer. Bizim node'larımız yalnızca **bilgi yayınlar**.
- **Çarpışmamak LiDAR'ın işi**, kameranın değil. Kamera tespiti hata yapabilir: sim testte insanların eski modelle (eşik 0.5) %22'si, yeni modelle (eşik 0.40) %14'ü kaçırılıyor (EXP_AI_007, EXP_AI_009). Güvenlik buna emanet edilmez.
- "İnsan görünce yavaşla/dur" gibi bir davranış bugün sözleşmede yok. Eklenirse Oğuzhan'ın güvenlik zinciri ve resmi bir karar (ADR) gerekir.

**Renklendirme (I6) neden var?** LiDAR haritası yalnızca şekillerden oluşur; gri noktalarda neyin ağaç, neyin kaya olduğu zor anlaşılır. Kameradan renk verince operatörün tanıyabileceği bir 3B görüntü olur. TURAN Ground'daki **renkli 3B harita** ekranı bunun içindir ve bu çıktı okul kabulünde "core", yani zorunlu.

**Testlerimiz neyi kontrol ediyor?** Hepsi, operatöre giden bilginin **doğru ve güncel** olup olmadığını:
- kutu doğru nesnede mi;
- nesne yer değiştirince kutu da gidiyor mu (eski bilgi yanıltır);
- işaret nesnesi gerçekten bulunuyor mu;
- renkler doğru yerde mi.

### İki doğrulama hattı

- **Yazılım (okul gösterimi):** Simülasyonda (`SIMULATION_ONLY`) doğrulanır. Hedef tarih **31 Aralık 2026**.
- **Fiziksel araç:** Parçalar gelip güvenlik kabulleri geçilirse Ocak 2027'de ayrı bir hat olarak yürür. Hedef tarih **31 Ocak 2027**. Garanti değil, koşullu.

---

## 2. Ekip: kim ne yapıyor?

Kaynak: `people/registry.yaml`.

| Kişi | Rol | Ne yapıyor (kısaca) |
| --- | --- | --- |
| **Oğuzhan Elmas** | Kaptan, Rover Core | Robot modeli, Gazebo simülasyonu, sensör köprüleri, sürüş, konumlama (EKF), 3B haritalama (GLIM), Nav2 ve güvenlik zinciri, Gateway. Fiziksel parçaların durumu konusunda karar yetkisi onda. |
| **Mustafa İlker Çınar (sen)** | AI/Algılama, **görsel hat (Hat I)** | Kamera ile nesne tespiti, dataset'ler, modeller, ROS algılama node'u, RGB–LiDAR renklendirme. |
| **Baran Azabağaoğlu** | AI/Algılama, **zemin anomalisi hattı (Hat B)** | Zemin dedektörü okumalarından şüpheli bölge çıkarma: dataset (B1), filtre/kümeleme (B3), `/perception/ground_anomalies` node'u (B4). |
| **Zeynep Çakır** | Ground Station (TURAN Ground) | Operatör arayüzü: harita, görev seçimi, 3B görünüm, video. Bizim tespitlerimizi ve renkli bulutu ekranda gösterecek kişi. |
| **Nisa Koyak** | Elektrik-Elektronik | Batarya, anahtar, kontaktör, sigorta, acil stop (E-stop), şarj kilidi, kablolama, EMI. |
| **Ahmet Bağcı** | Mekanik lider | CAD, sensör direkleri (LiDAR-kamera, GNSS, haberleşme), servis paneli, montaj. |
| **Sümeyye Sultan Çetinkaya** | Mekanik ekip | Ahmet ile birlikte mekanik tasarım. |
| **Tuna Çakar** | Danışman | |

İş bölümü (2026-10-21 kararı): AI/Algılama alanı ikiye bölündü. **Görsel hat sende, zemin anomalisi hattı Baran'da.** Birbirinizin PR'larını incelersiniz. Ortak dosyalara ilk dokunan, değişikliği kayıtta sahiplenir.

---

## 3. Sistem nasıl çalışıyor? (büyük resim)

### 3.1 Üç sistem

Kaynak: `docs/00_overview/TURAN_PRODUCT_ARCHITECTURE.md`.

1. **Ana paletli platform** (sabit): şasi, paletler, motorlar, batarya, Jetson bilgisayar, güç ve koruma, düşük seviye kontrol, fiziksel güvenlik.
2. **Temel algılama ve otonomi** (sabit): tek 3B LiDAR, IMU, odometri, GNSS/RTK ve ön RGB kamera. Yazılım tarafı: SLAM, 3B harita, navigasyon ve güvenli kontrol. **Senin işin bu sistemin "ön kamera algılaması" ve "renkli 3B bulut" kısımları.**
3. **Çıkarılabilir görev modülü** (göreve göre): ilk hedef zemin araştırma modülü, yani zemin dedektörü. Modül sökülse de temel navigasyon çalışmalı.

### 3.2 Veri akışı

Kaynak: `docs/02_system_architecture/SYSTEM_ARCHITECTURE.md`.

```text
LiDAR, IMU, GNSS, palet odometrisi
      │
      ▼
 Konumlama (EKF) + 3B haritalama (GLIM) ──► 2D/2.5D harita ──► Nav2 (rota) ──► güvenli kontrol ──► motorlar
      │
Ön RGB kamera ──► [SEN] nesne tespiti ──► /perception/detections
      │
      └─ LiDAR + kamera ──► [SEN] renklendirme ──► /perception/lidar/colorized_points
                                                                     │
Zemin dedektörü ──► [Baran] anomali kümeleme ──► şüpheli bölgeler ──► Nav2 "girme" alanı
                                                                     │
                                      Rover Gateway (ROS ↔ MQTT/API köprüsü, Oğuzhan)
                                                                     │
                                                 TURAN Ground (yer istasyonu, Zeynep)
```

Önemli kurallar:

- **Motor komutu tek kapıdan gider.** Tek yol şu zincirdir: Nav2 → mux → hız yumuşatıcı → Collision Monitor → `/cmd_vel`. AI, LLM ya da yer istasyonu motoru **doğrudan** sürmez. Senin node'ların da yalnızca **algılama yayınlar**, aracı asla sürmez.
- **Video MQTT'den gitmez.** MQTT küçük durum ve olay mesajları içindir. Video ve 3B bulut ayrı kanallardan gider; bu kanalların ne olacağı henüz TBD.

### 3.3 "Sözleşme" (contract) nedir, neden bu kadar önemli?

Ekipte herkes farklı parçayı yazıyor. Parçaların birbirine takılabilmesi için **topic adları, mesaj tipleri, koordinat çerçeveleri (frame) ve QoS ayarları** önceden sabitlendi. Bu dosyalar `compatibility/` klasöründe: `topic_contract.yaml`, `frames.yaml`, `qos_profiles.yaml`. Şu an ROS sözleşmesi **1.4.0**, MQTT kaydı 1.1.0, payload 1.0.0.

Bir isim değişecekse ADR (resmi mimari karar kaydı) gerekir. Bu yüzden biz node'larda topic adlarını **koda yazmadık**, çalışırken bu dosyalardan **okuyoruz**.

Senin topic'lerin:

| Topic | Tip | Yön | Kim yazar | Kim okur |
| --- | --- | --- | --- | --- |
| `/sensors/camera/front/image_raw` | `sensor_msgs/Image` | girdi | kamera (simde Gazebo) | senin tespit ve renklendirme node'ların |
| `/sensors/camera/front/camera_info` | `sensor_msgs/CameraInfo` | girdi | kamera | renklendirme |
| `/sensors/lidar/points` | `sensor_msgs/PointCloud2` | girdi | LiDAR | renklendirme, haritalama |
| `/perception/detections` | `vision_msgs/Detection2DArray` | **çıktı** | **senin** `perception_detector` | Gateway → yer istasyonu |
| `/perception/lidar/colorized_points` | `sensor_msgs/PointCloud2`, frame `map` | **çıktı** | **senin** `perception_colorizer` | yer istasyonu 3B görünüm |

### 3.4 Üç ortam, tek sözleşme (Fake / Gazebo / Physical)

| Ortam | Ne değişir | Ne aynı kalır |
| --- | --- | --- |
| **Fake** (`rover_mock`) | Her şey sahte bir simülatör; Zeynep bununla arayüz geliştirir | Gateway mesajları |
| **Gazebo** | Sensörler fizik simülasyonundan gelir | ROS topic, frame ve Gateway |
| **Physical** (gerçek araç) | Gerçek sürücüler | Üst katmandaki her şey |

Bu sayede bizim node'larımız simde nasıl çalışıyorsa gerçek araçta da **kod değişmeden** çalışmalı. Yalnızca kamera ve LiDAR sürücüsü değişir.

---

## 4. Parçalar: elimizde ne var, ne gelecek, ne işe yarıyor?

Kaynak: `docs/03_hardware/CURRENT_HARDWARE_STATE.md`, `inventory.md`, `TURAN_SENSOR_AND_GNSS_DESIGN.md`.

### 4.1 Durum kelimeleri (bunları karıştırmamak çok önemli)

| Durum | Anlamı |
| --- | --- |
| `requirement_only` | "İleride lazım olacak" kategorisi. Ürün seçilmedi. |
| `candidate` | İncelenen aday ürün. Seçilmedi, alınmadı. |
| `selected` | Ekip kesin modelde anlaştı; henüz elde değil. |
| `ordered` | Sipariş kanıtı var; henüz elde değil. |
| `reported_present_unverified` | Oğuzhan "elimizde var" dedi; model/etiket/durum kanıtı henüz kaydedilmedi. |
| `received` | Teslim alındı. |
| `verified` | Etiket, model ve durumu fiziksel olarak doğrulandı. |

Kural: Bir plan, tarih veya fotoğraf "parça geldi" demek değildir. Bir AI veya kişi bunu uyduramaz. Biz de kayıtlarda hep bu ayrımı koruduk; örneğin "Jetson var ama doğrulanmadı, laptop sonucu Jetson sonucu değildir".

### 4.2 Bugün elde olduğu bildirilen parçalar (`reported_present_unverified`)

| Parça | Ne işe yarar | Senin işinle ilgisi |
| --- | --- | --- |
| **Paletli tank/şasi** | Aracın gövdesi ve hareket sistemi. Paletler engebeli arazide tekerlekten iyi tutunur. | Kamera ve LiDAR bunun üstündeki direğe takılacak. |
| **Motorlar ve motor sürücüleri** | Paletleri döndürür. Sürücü, bilgisayardan gelen hız komutunu motor akımına çevirir. | Doğrudan yok. Biz motor sürmeyiz. |
| **Batarya** | Tüm sisteme enerji. Kimyası, voltajı ve BMS'i (pil yönetim devresi) henüz doğrulanmadı. | Jetson'ın gücü buradan gelir. |
| **NVIDIA Jetson Orin NX 16 GB** | Aracın "beyni": küçük, düşük güçlü, GPU'lu bilgisayar. ROS 2 ve AI modelleri burada koşacak. | **Çok önemli:** Modellerimiz sonunda burada çalışacak. Carrier kartı, JetPack sürümü, soğutma ve güç modu doğrulanmadığı için **I7 (Jetson ölçümü) kapılı (GATED)**. |
| **FlySky i6 kumanda + alıcı** | Elle uzaktan kumanda (RC). Test ve acil durumda insan kontrolü için. | Yok. |
| **ESP32 sınıfı kartlar** | Küçük mikrodenetleyiciler. Düşük seviye işler için olabilir; rolleri henüz belli değil. | Yok. |

### 4.3 Henüz olmayan, gelecek ya da planlanan parçalar

| Parça | Durum | Ne işe yarar | Senin işinle ilgisi |
| --- | --- | --- | --- |
| **3B LiDAR**: RoboSense **Airy 96** adayı | candidate | Lazer ışınlarıyla etrafın 3B nokta bulutunu çıkarır (96 kanal, yarım küre görüş, 10 Hz). Haritalama ve engel algılamanın ana sensörü. Öne doğru yaklaşık 90° yatırılmış montaj planlanıyor: kubbe öne bakıyor, arkası anlık kör. | **Renklendirmenin girdisi.** Simdeki LiDAR da bu adayın datasheet profiliyle modellenmiş. |
| **Ön RGB kamera** (ileride çoklu kamera/panorama) | requirement | Renkli görüntü. Nesne tespiti ve renklendirme için. Ürün, lens ve FoV TBD. | **Senin ana sensörün.** Simde 1280×720, 90° görüş açısı, 15 Hz. Bu değerler simülasyona ait, gerçek kamera değil. |
| **IMU** | requirement | İvme ve dönme ölçer. Aracın yönelimini ve hareketini verir; konumlamaya girer. | Dolaylı: TF zinciri. |
| **Palet enkoderleri / odometri** | requirement | Paletin ne kadar döndüğünü ölçer, kaba bir yol tahmini verir. | Dolaylı. |
| **GNSS/RTK**: Holybro **UM982** adayı, çift anten | candidate | Uydu konumu. RTK düzeltmesiyle santimetre sınıfı doğruluk; iki antenle yön (heading). Ayrıca bir RTK düzeltme kaynağı gerekir. | Dolaylı. |
| **Zemin dedektörü** (kafa + kontrolcü) | requirement | Toprağın altındaki metal veya anomali benzeri belirtileri ölçer. | **Baran'ın hattı.** Simde sentetik dedektör var. |
| **Saha ağı ekipmanı** (Mesh, Wi-Fi vb.) | requirement | Rover ile yer istasyonu arasındaki kablosuz bağlantı. | Dolaylı: tespitler bu ağdan gidecek. |
| **Anahtar, kontaktör, sigorta, E-stop** | requirement (Nisa) | Güvenli enerji verme ve kesme, acil durdurma. | Yok, ama hiçbir fiziksel hareket bunlarsız yapılmaz. |
| **Dış şarj portu ve kilit** | requirement | Şarj sırasında sürüşü engelleyen kilit. | Yok. |
| **Direkler (mast)**: LiDAR-kamera, iki GNSS, haberleşme | requirement (Ahmet) | Sensörleri rijit ve tekrarlanabilir biçimde taşır. | **Renklendirme için kritik:** LiDAR ile kamera aynı rijit direkte olmalı; yoksa kalibrasyon bozulur. EXP_FUSION_001'e göre hata 1°/5 cm'yi geçerse renkler belirgin kayıyor. |

Not: Kullanıcı notlarında geçen PilCo 24 V batarya, Crucial P2 SSD, STM32, MT6701, FlySky FS-i6S/FS-iA10B ve ALFA Wi-Fi gibi model adları **ipucu**dur, envanter kanıtı değildir.

### 4.4 Senin bilgisayarın (geliştirme makinesi)

- **Laptop:** Ubuntu 24.04.4 (host), Intel i7-11800H (16 mantıksal çekirdek), **NVIDIA RTX 3050 Ti Laptop 4 GB** (sürücü 595.99.02).
- **Hibrit grafik:** Ekranı Intel çiziyor, NVIDIA ayrı bir kart. Gazebo ve RViz'in NVIDIA'da çizilmesi için "PRIME offload" ayarları gerekiyor (bkz. 6. bölüm).
- **Veri klasörü:** `~/ika_data`. Dataset'ler, ağırlıklar, ONNX modelleri ve deney çıktıları burada. **Git'e girmez.** Konteynerlerin içinde `/data/ika` olarak görünür.

---

## 5. Ortamlar ve araçlar

### 5.1 Linux ve terminal

Neredeyse her şeyi terminalden yapıyoruz. Temel komutlar:

- `cd` (klasöre geç), `ls` (listele), `cat` (dosyayı göster), `nano` ya da VS Code (düzenle);
- `nvidia-smi`: GPU durumu;
- `docker ps`: çalışan konteynerler.

### 5.2 Docker: "her yerde aynı çalışan kutu"

**Image (imaj):** İçinde işletim sistemi ve kurulu programlar olan hazır bir kalıp. **Container (konteyner):** O kalıptan açılmış çalışan bir kopya. Konteyner kapanınca içinde yaptığın değişiklikler kaybolur. Ama repo klasörü (`/workspace/IKA`) ve `~/ika_data` dışarıdan bağlandığı (mount) için onlar kalıcıdır.

Neden Docker kullanıyoruz? Laptopun Ubuntu 24.04, ama ekip **Ubuntu 22.04 (Jammy) + ROS 2 Humble + Gazebo Fortress** sürümlerinde sabitlendi. Docker bu sabit ortamı herkesin bilgisayarında aynı şekilde kurar.

| İmaj | Ne için | İçinde |
| --- | --- | --- |
| `ika-dev-ai` | **Senin ana ortamın:** model, değerlendirme, algılama node'ları | ROS 2 Humble, Python 3.10, PyTorch 2.14.1 (CUDA), onnxruntime 1.23.2 (CPU), OpenCV 4.5.4, cv_bridge, vision_msgs |
| `ika-dev-sim` | Gazebo simülasyonu, RViz, Nav2, GLIM | Gazebo Fortress 6.18 (DART 6.13 ile palet fiziği), ros_gz köprüsü, Nav2, GLIM 1.2.2 |

**Compose:** Konteynerleri ayarlarıyla birlikte tek komutla açar. Dosyaları:

- `docker/docker-compose.yml`: ortak, Git'te.
- `docker/docker-compose.override.yml`: **senin bilgisayarına özel**, Git'te değil. Ekran (DISPLAY), GPU ve PRIME ayarları burada.

Örnek kullanım:

```bash
docker compose --env-file .env -f docker/docker-compose.yml -f docker/docker-compose.override.yml --profile ai run --rm ai bash
```

**`.env` profili:** Her kişinin kendi kimliği var; böylece aynı ağda birbirinizin simülasyonuna karışmazsınız. Seninki:

- `ROS_DOMAIN_ID=42`: ROS mesajlarının "kanal numarası";
- `GZ_PARTITION=ika_ilker`: Gazebo'nun kanalı;
- `ROVER_ID=ika-dev-ilker`;
- `ROVER_MODE`: `fake`, `gazebo` ya da `real`.

**Ek deney ortamları:** Bazı deneyler için ekip imajını değiştirmeden ayrı Python paketleri kurduk. Bunlar `~/ika_data/pyenv/exp_ai_002/003/004` altında duruyor ve `PYTHONUSERBASE` ile seçiliyor. Örneğin RF-DETR eğitimi `exp_ai_003`, ONNX dönüşümü `exp_ai_004` ortamında yapıldı. Sürümler `ai/eval/requirements-exp-ai-00X.lock.txt` dosyalarında kilitli.

### 5.3 ROS 2: robot yazılımının "sinir sistemi"

ROS 2, robot programlarının birbiriyle konuşmasını sağlayan bir çatı. Bizdeki sürüm **Humble**.

- **Node (düğüm):** Tek bir iş yapan program. Örnek: `perception_detector`.
- **Topic (konu):** Node'ların mesaj yayınladığı adlandırılmış kanal. Örnek: `/perception/detections`. Bir node yayınlar (*publish*), diğerleri dinler (*subscribe*).
- **Mesaj tipi:** Kanaldaki verinin şekli. Örnek: `sensor_msgs/Image`.
- **QoS (hizmet kalitesi):** Mesaj kaybolabilir mi, kaç tanesi saklanır? Projede iki ana profil var:
  - `sensor_stream` (best effort, son 5 mesaj): kayıp olabilir ama hızlı; kamera ve LiDAR için.
  - `state_reliable` (reliable, son 10 mesaj): kayıpsız; tespitler için.
- **TF ve frame (koordinat çerçevesi):** Her sensörün kendi koordinat sistemi var. TF, "LiDAR'ın konumu robota göre nerede, robot haritada nerede" sorularını cevaplayan dönüşüm ağacı. Zincir:

  ```text
  map → odom → base_link → { lidar_link, camera_front_link → camera_front_optical_frame, imu_link, ... }
  ```

  - `map`: haritanın sabit çerçevesi. Simde GLIM yayınlıyor.
  - `odom`: kısa vadede düzgün, uzun vadede kayabilen çerçeve.
  - `base_link`: robotun gövdesi.
  - `camera_front_optical_frame`: kameranın "z ileri, x sağ, y aşağı" bakan çerçevesi.

  Kural: her TF kenarının **tek** yayıncısı olur.
- **Parametre:** Node'un ayarı. Örnek: `score_threshold`. Bizdeki `model_version` gibi bazıları salt okunur.
- **Launch dosyası:** Birden fazla node'u ayarlarıyla birlikte tek komutla başlatır. Örnek: `ros2 launch rover_perception detections.launch.py`.
- **colcon:** ROS paketlerini derleyen ve kuran araç. `colcon build` kurar, `colcon test` testleri çalıştırır.
- **Simülasyon saati:** Gazebo kendi saatini `/clock` topic'inden yayınlar. Node'lar `use_sim_time:=true` ile bu saati kullanır. Kullanmazsa zaman damgaları uyuşmaz.
- **CycloneDDS:** ROS 2'nin alttaki haberleşme katmanı.

Sık kullandığın komutlar:

```bash
ros2 topic list                                 # hangi topic'ler var
ros2 topic info -v /perception/detections       # kim yayınlıyor, QoS ne
ros2 topic hz /sensors/camera/front/image_raw   # saniyede kaç mesaj
ros2 topic echo --once /perception/detections   # bir mesajı göster
ros2 param get /perception_detector model_version
ros2 run tf2_ros tf2_echo map lidar_link        # iki frame arası dönüşüm
```

### 5.4 Gazebo: sanal dünya

**Gazebo Fortress** fizik simülatörü. Oğuzhan'ın kurduğu dünyada şunlar var: **ika_survey_field**, 30×30 m bir alan, kutular, duvar, sütun, rampa, ağaçlık-kayalık bir toprak açıklık ve çevresinde orman halkası.

Gazebo'nun içinde neler simüle ediliyor:

- **Rover:** palet fiziği gerçekten çalışıyor.
- **Sensörler:** LiDAR (Airy 96 aday profili, öne yatık), kamera (1280×720, 90°, 15 Hz), IMU, GNSS.
- **Sentetik zemin dedektörü:** dünyada zararsız hedef işaretçileri var.

`ros_gz_bridge`, Gazebo'nun iç mesajlarını sözleşmedeki ROS topic adlarına çevirir.

**RViz:** ROS verisini 3B olarak görme aracı. Simülatör değil, görüntüleyici. Nokta bulutlarını, robot modelini, TF'i ve kamera görüntüsünü gösterir.

**Headless:** Görsel arayüz olmadan çalıştırma. Testlerde bunu kullanıyoruz.

Önemli: Gazebo modeli **fiziksel araçla birebir değildir**. Simde ölçtüğümüz her şey "simülasyon kanıtı"dır, gerçek dünya kanıtı değildir.

### 5.5 Git ve GitHub

- **Repo:** `oguzhanelmas0/IKA` (GitHub). Yerel kopyan: `~/Desktop/IKA`.
- **Branch'ler:**
  - `main`: yalnızca sürüm (release). Oraya doğrudan yazılmaz.
  - `develop`: ekibin entegrasyon dalı. Her şey buraya PR ile girer.
  - `feature/ai-...`: senin iş dalların. Her görev kendi dalında.
- **Commit:** Kaydedilmiş bir değişiklik paketi. Kısa bir kimliği (hash) var, örneğin `930d6e1`.
- **PR (Pull Request):** "Bu dalımı develop'a almak istiyorum" başvurusu. Akışı:
  1. CI (otomatik kontroller, `validate`) çalışır.
  2. Gerekirse bir ekip arkadaşı inceler (review).
  3. **"Create a merge commit"** ile birleştirilir. "Squash" kullanmıyoruz; nedeni 10. bölümde.
- **Merge conflict (çakışma):** İki kişi aynı dosyanın aynı satırını değiştirdiyse GitHub hangisini seçeceğini bilemez. Elle çözülür. Bizde genelde `STATUS.md` ve `WORKLOG.md` gibi kayıt dosyalarında oldu; çözümü "iki kaydı da tutmak".
- **Stacked PR (üst üste PR):** Bir PR başka bir PR'ın üzerine kurulduysa önce alttaki merge edilir. Örneğin #14, #12'nin; #20, #18'in üzerineydi.
- **gh:** GitHub'ın komut satırı aracı. Örnek: `gh pr view 21`.

---

## 6. Gazebo'da kendi gözünle görmek

Bu bölümdeki her adım 2026-11-07'de senin laptopunda denendi ve çalıştı. Ekran görüntüsünde Gazebo, RViz'de renkli noktalar ve tespit penceresinde insan + sırt çantası kutuları görünüyordu.

### 6.1 Bir kerelik hazırlık

1. **Ekran izni.** Konteynerlerin senin ekranına pencere açmasına izin ver. Bunu her bilgisayar açılışında bir kez yap:

   ```bash
   xhost +si:localuser:$(id -un)
   ```

2. **Yerel ayar dosyası.** `docker/docker-compose.override.yml` hazır, 2026-11-07'de güncellendi. Ne içerdiği:
   - `sim` için: ekran (`DISPLAY`, `/tmp/.X11-unix`), GPU (`gpus: all`) ve hibrit grafik için PRIME değişkenleri (`__NV_PRIME_RENDER_OFFLOAD=1`, `__GLX_VENDOR_LIBRARY_NAME=nvidia`, `NVIDIA_DRIVER_CAPABILITIES=all`).
   - `ai` için: ekran ve GPU.

   Bu ayarlar olmazsa Gazebo yazılımla çizer ve çok yavaşlar (logda `libGL error ... iris` görürsün).

3. **Modeller ve veriler** `~/ika_data` altında olmalı. Senin makinende hepsi var:
   - `experiments/EXP_AI_009/onnx/rfdetr-nano.onnx`: fine-tune model;
   - `experiments/EXP_AI_004/onnx/rfdetr-nano.onnx`: eski model;
   - `fuel_cache/`: Gazebo'nun indirdiği insan, araç ve çanta modelleri.

### 6.2 En kolay yol: tek komut

Repo kökünde (`~/Desktop/IKA`):

```bash
bash ai/tools/demo_perception.sh start
```

Sırasıyla şunlar olur:
1. ROS çalışma alanı derlenir.
2. Gazebo görsel arayüzle açılır ve rover sahneye konur.
3. Rover'ın önüne test için bir insan (5 m), bir sırt çantası (3,5 m) ve kırmızı bir kutu (4 m, sol) eklenir. Bunlar dünya dosyasına yazılmaz, yalnızca bu çalışma süresince sahnede durur.
4. RViz açılır.
5. Algılama node'u, renklendirme node'u ve **"IKA detections"** penceresi açılır.

Yaklaşık 1–2 dakika sürer. Kapatmak için:

```bash
bash ai/tools/demo_perception.sh stop
```

Eski (zero-shot) modelle karşılaştırmak için `bash ai/tools/demo_perception.sh start zeroshot` kullan. Bu modelle 2026-11-07'de aynı sahnede 60 mesajın hepsinde yalnızca `person` bulundu, sırt çantası hiç bulunmadı.

### 6.3 Ne görmelisin?

| Pencere | Ne görürsün | Ne anlama geliyor |
| --- | --- | --- |
| **Gazebo** | Ağaçlık açıklık, rover, eklenen insan, çanta ve kırmızı kutu | Sanal dünya çalışıyor |
| **IKA detections** | Kamera görüntüsü; insanın etrafında kırmızı `person 0.9x`, çantanın etrafında mor `backpack 0.9x` kutusu | `/perception/detections` çalışıyor. Model: EXP_AI_008/009 fine-tune |
| **RViz** | Robot modeli, sağ altta kamera görüntüsü, robotun önünde **renkli noktalar**: zemin bej, ağaçlar yeşil, kutu kırmızı, insan ve çanta kendi renklerinde | `/perception/lidar/colorized_points` çalışıyor |

RViz'de soldaki listeden `LiDAR /sensors/lidar/points` kutusunu işaretlersen tam LiDAR taramasını da görürsün. Renkli noktaların yalnızca kameranın baktığı yerde olduğunu fark edeceksin. Bu, verdiğin "yalnız renkli noktalar" kararının görünür hali.

### 6.4 Rover'ı sür

Yeni bir terminalde:

```bash
bash ai/tools/demo_perception.sh drive
```

Tuşlar:
- `i`: ileri; `,`: geri;
- `j` / `l`: yerinde dön;
- `k`: dur;
- `q` / `z`: hızı artır / azalt.

Tuşu **basılı tut**: 0,5 saniye komut gelmezse rover kendini durdurur (`rover_vehicle` güvenlik bekçisi). Dönerken tespit kutularının ve renkli noktaların değiştiğini izle.

Dikkat: Nav2 ve çarpışma önleyici henüz yok (Oğuzhan'ın R7/R8 işleri). Rover her şeye çarpabilir. Bu beklenen bir durum.

### 6.5 Elle, adım adım (ne olduğunu anlamak için)

Komut başına ne yaptığını görmek istersen tek komutlu script'in yaptığını elle de yapabilirsin. Her biri ayrı terminalde, repo kökünde:

```bash
# Terminal 1 — ROS çalışma alanını derle ve Gazebo'yu (GUI) aç
docker compose --env-file .env -f docker/docker-compose.yml -f docker/docker-compose.override.yml \
  --profile sim run --rm --name ika-demo-sim -e ROVER_MODE=gazebo \
  -e IGN_FUEL_CACHE_PATH=/data/ika/fuel_cache -v ~/ika_data:/data/ika sim bash
# konteynerin içinde:
source /opt/ros/humble/setup.bash
cd /workspace/IKA/ros2_ws && colcon build && source install/setup.bash
ros2 launch rover_bringup sim.launch.py

# Terminal 2 — test nesneleri + RViz (aynı sim konteynerine gir)
docker exec -it ika-demo-sim bash
source /opt/ros/humble/setup.bash && source /workspace/IKA/ros2_ws/install/setup.bash
bash /workspace/IKA/ai/tools/spawn_test_objects.sh
rviz2 -d /workspace/IKA/ros2_ws/src/rover_perception/rviz/perception_demo.rviz

# Terminal 3 — AI konteyneri: algılama + renklendirme
docker compose --env-file .env -f docker/docker-compose.yml -f docker/docker-compose.override.yml \
  --profile ai run --rm --name ika-demo-ai -e ROVER_MODE=gazebo -e IKA_DATA_ROOT=/data/ika \
  -v ~/ika_data:/data/ika ai bash
# konteynerin içinde:
source /opt/ros/humble/setup.bash
W=$(mktemp -d); cd $W
colcon build --base-paths /workspace/IKA/ros2_ws/src --packages-select rover_perception
source install/setup.bash
ros2 launch rover_perception detections.launch.py use_sim_time:=true &
ros2 launch rover_perception colorized_points.launch.py use_sim_time:=true &
python3 /workspace/IKA/ai/tools/detection_viewer.py --sim-time

# Terminal 4 — kontrol komutları (AI konteynerine gir)
docker exec -it ika-demo-ai bash
source /opt/ros/humble/setup.bash
ros2 topic hz /perception/detections
ros2 topic echo --once /perception/detections
ros2 param get /perception_detector model_version     # rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2
```

Eski modelle karşılaştırmak için algılama node'unu şöyle başlat:

```bash
ros2 launch rover_perception detections.launch.py use_sim_time:=true model:=zeroshot
```

Eski model sırt çantasını görmez. EXP_AI_009'da 208 karede 0 kez buldu.

### 6.6 Gazebo ve RViz'i kullanmayı öğren

**Gazebo penceresi (Ignition/Fortress arayüzü)**

| Ne yapmak istiyorsun | Nasıl |
| --- | --- |
| Sahnede dolaşmak | **Sol tık + sürükle:** kaydır. **Tekerlek:** yakınlaş/uzaklaş. **Tekerleğe basılı tutup sürükle** (ya da Shift + sol tık sürükle): etrafında döndür. |
| Bir nesneye odaklanmak | Sağdaki **Entity Tree** listesinde nesneye (ör. `test_person`) sağ tıkla → **Move to**. |
| Simülasyonu durdurmak/devam ettirmek | Sol alttaki **▶ / ⏸** düğmesi. Durdurunca sensörler de durur, saat ilerlemez. |
| Bir nesneyi taşımak | Üst araç çubuğunda **Translate** (kısayol `T`) ya da **Rotate** (`R`) aracını seç, nesneye tıkla, çıkan oklardan sürükle. `Esc` ile seçimi bırak. Böylece insanı farklı mesafelere koyup tespitin nasıl değiştiğini görebilirsin. |
| Nesnenin bilgilerini görmek | Nesneyi seç → sağda **Component Inspector**: konum, açı. |
| Yeni model eklemek | Sağ üstteki **⋮** menüsünden **Resource Spawner** eklentisini aç. Fuel'den model seç (internet gerekir) ya da `spawn_test_objects.sh`'i örnek al. |
| Kamera ne görüyor? | Gazebo'da değil RViz'de (sağ alttaki "Front camera") ya da "IKA detections" penceresinde bak. |

Gazebo'daki değişiklikler (taşıdığın, eklediğin nesneler) yalnızca o çalışma için geçerlidir. Dünya dosyasını değiştirmez; kapatıp açınca her şey eski haline döner. Kanonik dünya Oğuzhan'ındır, onu biz değiştirmiyoruz.

**RViz penceresi**

| Ne yapmak istiyorsun | Nasıl |
| --- | --- |
| Döndürmek / kaydırmak / yakınlaşmak | **Sol tık sürükle:** döndür. **Orta tık (tekerlek) sürükle:** kaydır. **Tekerlek:** yakınlaş. |
| Bir katmanı açıp kapamak | Soldaki **Displays** listesindeki onay kutuları. Örnek: `Colorized ...` (renkli noktalar), `LiDAR ...` (tam tarama), `3D map ...` (GLIM'in biriktirdiği harita), `Front camera`. |
| Yeni bir şey göstermek | **Add** → **By topic** → listeden topic seç (ör. `/perception/lidar/colorized_points` → PointCloud2). Renkli bulut için **Color Transformer: RGB8** seç. |
| "Fixed Frame" ne? | Her şeyin hangi koordinat çerçevesinde çizileceği. Biz `map` kullanıyoruz. Hata verirse birkaç saniye bekle (GLIM `map`'i başlatırken). |
| Görünümü kaydetmek | **File → Save Config As**. Ekip dosyasını (`perception_demo.rviz`) değiştirmek istersen PR ile. |

**Kendi küçük testlerini yap.** Her birinde neyi gözleyeceğin yazılı:

1. İnsanı 3, 10 ve 20 m'ye taşı. Tespit skoru nasıl değişiyor? Hangi mesafede kayboluyor?
2. Sırt çantasını insanın arkasına yarı saklanacak şekilde koy. Örtülünce bulunuyor mu?
3. Rover'ı teleop ile kırmızı kutunun etrafında döndür. RViz'de kutunun kırmızı noktaları kutunun üzerinde mi kalıyor, kayıyor mu? Kalmalı; bu, renklendirmedeki hareket telafisinin çalıştığını gösterir.
4. `bash ai/tools/demo_perception.sh start zeroshot` ile eski modeli başlatıp aynı sahneye bak. Sırt çantası bulunuyor mu?
5. Terminalde `ros2 topic echo --once /perception/detections` ile ekranda gördüğün kutunun mesajdaki halini incele: `class_id`, `score`, `bbox`.

Bu gözlemler "deney" sayılmaz, alıştırmadır. Bir şeyi ölçüp iddia etmek istersen `EXP_*` kaydı açarız.

### 6.7 Sorun giderme

| Belirti | Sebep / çözüm |
| --- | --- |
| `cannot open display` / pencere açılmıyor | `xhost +si:localuser:$(id -un)` çalıştır; `echo $DISPLAY` boş olmamalı. |
| Gazebo çok yavaş, logda `libGL error ... iris` | PRIME ayarları override'da yok ya da NVIDIA sürücüsü güncellendikten sonra bilgisayar yeniden başlatılmamış. `nvidia-smi` çıktısında `ign gazebo gui` görünmeli. |
| `executable 'rover_vehicle_node.py' not found` | `colcon build --symlink-install` kullanılmış. Oğuzhan'ın iki script'i Git'te çalıştırma izni olmadan kayıtlı, bu yöntemle çalışmıyor (ona HANDOFF açıldı). **Düz `colcon build`** kullan. Bozuk kurulum kaldıysa `ros2_ws/build`, `ros2_ws/install` ve `ros2_ws/log` klasörlerini silip yeniden derle. |
| Tespit penceresi açılıyor ama boş | Simülasyon saati: node'lar `use_sim_time:=true` ile mi açıldı? `ros2 topic hz /sensors/camera/front/image_raw` mesaj geliyor mu? |
| RViz'de renkli nokta yok | `map` çerçevesi birkaç saniye sonra oluşur (GLIM). Renklendirme logunda `tf_unavailable` ya da `no_image_within_offset` sayaçlarına bak. Kamera ile LiDAR senkronsuz olduğu için taramaların yaklaşık dörtte biri bilerek atlanır. |
| `docker: ... is already in use` | Önceki çalıştırma açık kalmış: `bash ai/tools/demo_perception.sh stop`. |

---

## 7. Senin hattında baştan bugüne neler yaptık

Biçim: **Neden → Ne yaptık → Sonuç → Ne öğrendik.** Planın kendisi `people/mustafa_ilker_cinar/MVP_PLAN.md` dosyasında. Ayrıntılı günlük `people/mustafa_ilker_cinar/AI_WORKLOG.md`; en yeni kayıt en üstte. Günlükte 2026-11-07 itibarıyla 21 kayıt var; aşağıdaki bölümler hepsini kapsar.

### 7.0 Senin rolün: ne yaptın, hangi kararları verdin?

Bu işlerde **sen hattın sahibisin** (owner), **Mustafa İlker Çınar (AI asistanı) işi yapan**. Kayıtlarda bu ikisi hep ayrı yazılır. Kod, deney ve kayıt metinlerinin çoğunu Mustafa İlker Çınar yazdı; **yön, karar, onay ve teslim senin**. Sunumda "ben yaptım" derken bunu doğru anlatmak için kaynak: `AI_WORKLOG.md`'deki "İşi yapan" satırları ve GitHub.

**Kendi elinle yaptıkların:**
- **Ortam kurulumu (I0, 2026-10-09):** Laptopa Docker'ı, NVIDIA Container Toolkit'i ve NVIDIA sürücüsü 595'i kurdun; pip sabitleme satırını yazdın. Mustafa İlker Çınar hataları teşhis etti, kayıtları yazdı ve doğruladı.
- **Bütün PR'ları sen açtın ve merge ettin.** GitHub'a göre #1, #3, #4, #5, #6, #7, #12, #14, #15, #16, #17, #18 ve #20'yi sen merge ettin. #21 ve #22 seni bekliyor.
- **Baran'ın PR #11'ine inceleme gönderdin** (2026-11-04, "Request changes"). Metni Mustafa İlker Çınar hazırladı, GitHub'a sen gönderdin.
- **Gazebo demosunu kendi bilgisayarında çalıştırıp test ediyorsun** (6. bölüm).

**Verdiğin kararlar (tarih sırasıyla):**

| Tarih | Karar | Sonucu |
| --- | --- | --- |
| 2026-10-21 | AI işini Baran ile **eşit ikiye böl**; görsel hat sende | Hat I / Hat B (AI-PLAN-001) |
| 2026-10-21 | Zemin hattı için çevrimdışı test-fixture üreteci yaklaşımını kabul et | Baran'ın B2 kuralı |
| 2026-10-21 | Sınıflara **zararsız işaret nesnesi** ekle; kişisel MVP planı aç | `backpack`, `MVP_PLAN.md` |
| 2026-10-21 | Sınıflar `person/car/truck/backpack`; NoDerivs lisanslı görüntüleri dışarıda bırak; test = COCO val2017 | `dataset_v0.1` |
| 2026-10-21 | I2 planı: torchvision referansı → YOLOX-S/RF-DETR-N → fine-tune; **Ultralytics (AGPL) yok** | EXP_AI_001–003 |
| 2026-10-22 | Eğitimi başlattın | RF-DETR-N, EXP_AI_003 |
| 2026-11-04 | MVP plan revizyonunu onayladın ("onaylıyorum"): renklendirme I6 olarak eklendi, Jetson I7 oldu | AI-PLAN-002 |
| 2026-11-04 | "Mimari boşluk için önerini uygula": sürüm bilgisi salt okunur parametre olsun | I4 node parametreleri |
| 2026-11-04 | Baran'ın PR'ındaki hataları "sen düzeltebilir misin" | PR #13 |
| 2026-11-04 | `dataset_v0.2`: **aynı 4 sınıf**, **train/val/test yaklaşık 1500 kare** | EXP_AI_007 |
| 2026-11-05 | Önerilen sırayı onayladın: önce fine-tune, sonra renklendirme | I8 |
| 2026-11-07 | Fine-tune modelini node'a al (I9), PR #18 çakışmasını çöz | I9 |
| 2026-11-07 | Renkli bulutta **yalnız renkli noktalar** (`x,y,z,rgb`); gerekçeyi sorup onayladın | I6, HANDOFF |
| 2026-11-07 | Öğrenme rehberi, Gazebo demosu ve sunum hazırlığı istedin | AI-LEARN-001 |

### Planlama ve koordinasyon işleri

- **AI-PLAN-001 (2026-10-21, PR #3 `b6c93e6`):** Proje 2026-10-16'da mayına duyarlı taramayı kapsama alınca AI işi ikiye bölündü. Senin kişisel MVP planın (`MVP_PLAN.md`) açıldı. Baran'ın onayı HANDOFF ile istendi; Baran kabul edip B1'e başladı.
- **AI-PLAN-002 (2026-11-04, PR #12 içinde):** Plan, ekibin teslim sırasına uyduruldu: RGB–LiDAR renklendirme I6 olarak eklendi, Jetson ölçümü I7'ye kaydı ve "Jetson doğrulanana kadar başlanmaz" kapısı kondu. Aynı oturumda Baran'ın PR #11'i incelendi ve inceleme metni hazırlandı.

### I0 — Laptop AI ortamı (Ekim 2026, PR #1 `7a9beeb`)

- **Neden:** Model eğitmek ve test etmek için GPU'lu, sürümleri sabit bir ortam gerekiyordu.
- **Ne yaptık:** `docker/Dockerfile.ai` (`ika-dev-ai` imajı) sabitlendi: `numpy<2`, torch 2.14.1+cu130, onnx ve onnxruntime 1.23.2. Laptop GPU'sunun konteynerden kullanılabildiği doğrulandı.
- **Öğrendik:** Sürüm sabitlemek tekrar üretilebilirlik için şart. Taban imajın (`ros:humble-ros-base-jammy`) Docker Hub'da sessizce değiştiğini gördük; Oğuzhan'a digest ile sabitleme önerildi.

### I1 — Görsel dataset `dataset_v0.1` (2026-10-21, PR #4 `3357ad8`)

- **Neden:** Model değerlendirmek ve eğitmek için etiketli, lisansı belli, sabit bir veri seti lazımdı.
- **Ne yaptık:** COCO 2017'den 4 sınıf seçtik: `person`, `car`, `truck` ve `backpack` (backpack = zararsız işaret nesnesi; mayın veya patlayıcı sınıfı **yok**). Yalnızca kullanımına izin verilen lisanslı görüntüleri aldık. Bölünme: train 8000, val 1000, test 1994. Görüntüler Git'e konmadı, yalnızca tanım, provenance (kaynak kaydı), checksum ve validator Git'te.
- **Öğrendik:** Dataset merge edildikten sonra **değiştirilemez**; değişiklik yeni sürüm (v0.2) demektir. Test ve train farklı kaynaklardan gelmeli (sızıntı olmasın).

### I2 — İlk modeller ve fine-tune denemesi (2026-10-22/26, PR #5/#6/#7)

- **EXP_AI_001:** torchvision Faster R-CNN MobileNetV3, eğitimsiz (zero-shot). AP 0.273 (referans noktası).
- **EXP_AI_002:** YOLOX-S AP 0.363, **RF-DETR-Nano AP 0.404**. RF-DETR-N seçildi: Apache-2.0 lisanslı, Ultralytics/AGPL lisansından kaçındık.
- **EXP_AI_003:** RF-DETR-N'yi v0.1 ile 10 epoch eğittik (fine-tune). Sonuç **daha kötü** çıktı (0.391). Val skoru 1. epoch'ta zirve yaptı, sonra düştü; bu aşırı öğrenme (overfitting). Sebep: COCO ön-eğitimi bu görüntüleri zaten görmüştü.
- **Öğrendik:** Negatif sonuç da sonuçtur, kaydedilir. "Eğittik, daha iyi oldu" varsayılmaz, ölçülür.

### I3 — ONNX'e çevirme ve eşdeğerlik (2026-11-04, PR #12 `3160473`)

- **Neden:** Robotta (Jetson) PyTorch yerine hızlı ve taşınabilir bir model biçimi gerekiyor: **ONNX**.
- **Ne yaptık:** RF-DETR-N'yi ONNX'e çevirdik ve PyTorch'a bağımlı olmayan ön/son işleme kodunu yazdık. İki biçimi karşılaştırdık:
  - AP aynı (0.4044);
  - güvenli tespitlerin hepsi eşleşti: 1037/1037, en düşük IoU 0.9997.
- **Hız:** PyTorch GPU'da 17 ms; ONNX CPU'da 77–90 ms. ONNX GPU için TensorRT Jetson'da yapılacak.
- **Öğrendik:** Ham çıktılardaki farklar düşük skorlu arka plan sorgularında kalıyorsa sorun değil. Güvenli tespitlere bakmak gerekiyor. EXP_AI_004'te kabul kriterini sonuçlardan *sonra* yazmıştık; bunu kayıtta dürüstçe belirttik ve sonraki deneylerde kriterleri **önceden** yazdık.

### I4 — `/perception/detections` ROS 2 node'u (2026-11-04, PR #14 `329fd6a`)

- **Ne yaptık:** `rover_perception` paketinde `perception_detector` node'unu yazdık:
  - kamera görüntüsünü alır, ONNX modelini çalıştırır, `vision_msgs/Detection2DArray` yayınlar;
  - topic, frame ve QoS adlarını **sözleşme dosyalarından** okur;
  - Gateway için salt okunur `model_version`, `dataset_version` ve `model_sha256` parametrelerini sunar.
- **Bulgu:** Torch'un getirdiği yeni `setuptools`, Python tabanlı ROS paketlerinin build'ini bozuyor. Etrafından dolaştık ve Baran ile Oğuzhan'a HANDOFF açtık.

### I5 — Gazebo canlı test + `dataset_v0.2` (2026-11-04, PR #15 `92dfec5`, #16 `b956634`, #17 `e37a442`)

- **EXP_AI_005 (canlı):** Node Gazebo kamerasıyla çalıştı. **"En yeni kare" politikası** ekledik: kamera 15 Hz ama model CPU'da daha yavaş; eski kareleri işlemek yerine hep en yenisini işliyoruz. Görüntü yaşı 410 ms'den 137 ms'ye düştü. Ayrıca Ctrl+C'de çökme hatasını düzelttik; bu hata I4'ten beri vardı.
- **EXP_AI_006:** Eşik (0.5) değerinde precision 0.93, recall 0.59 (deadline W02 maddesi).
- **dataset_v0.2:** Gazebo'da **rover kamerasının bakış açısından** 1500 görüntü ürettik. Kutuları Gazebo kendisi verdi, yani elle etiketleme yok. Test seti **eğitimde hiç görülmemiş** modellerden oluşuyor. İki hatayı yakaladık:
  - "Hatchback blue" eğitimdeki modelin aynısıydı (sızıntı), çıkardık;
  - ilk render'da hiç kamyon yoktu (yerleşim hatası), düzelttik.
- **EXP_AI_007:** Simde AP 0.61. Ama **sırt çantası neredeyse hiç bulunmuyordu** (recall 0.05–0.18).

### I8 — `dataset_v0.2` ile fine-tune (2026-11-07, PR #18 `320c102`)

- **Ne yaptık:** Kabul kriterlerini **eğitimden önce** commit edip GitHub'a gönderdik (`a9bc0b8`). Bu, sonuçlara bakıp kriter uydurmadığımızın kanıtı. Eğitim: v0.2 train (1000) ve v0.1'den 2000 fotoğraf (fotoğraf alanını unutmasın diye). 27 dakika sürdü.
- **Sonuç:** Üç kriter de geçti:
  - sim AP 0.607 → 0.681;
  - sırt çantası AP 0.392 → 0.712;
  - fotoğraf AP 0.404 → 0.391 (en çok −0.02'ye izin vardı).

  0.5 eşiğinde sırt çantası recall'u **0.18 → 0.90**. Bedeli: simde araçlar daha sık karışıyor (truck precision 0.97 → 0.67).

### I9 — Yeni modeli node'a almak (2026-11-07, PR #20 `930d6e1`)

- **Model kartı:** `ai/models/*.yaml` dosyaları. Her modelin sha256'sı, sürüm etiketleri, çıktı indeksi → sınıf eşlemesi ve ölçülmüş eşiği tek dosyada. Node her şeyi buradan okuyor; model değiştirmek kod değiştirmek değil.
- **Tuzak:** Yeni modelin 5 çıktısının sırası belirsizdi. İki ihtimali tüm test setinde ölçtük: doğru eşleme AP 0.68, yanlışı 0.06. Yanlış olanla canlıya çıksaydık insanlar "araba" diye etiketlenecekti.
- **Eşik:** val'de 0.40 seçildi.
- **Canlı:** Gazebo'da yeni model 436/436 karede insan ve çantayı buldu; eski model çantayı hiç bulamadı. `model:=zeroshot` ile tek komutla eski modele dönülebiliyor.

### I6 — Ön kamera RGB–LiDAR renklendirme (2026-11-07, PR #21, merge bekliyor)

- **Ne yaptık:** `perception_colorizer` node'unu yazdık. LiDAR noktalarını kameraya izdüşürüp renk veriyor:
  - önde bir nesne varsa arkasındaki noktalar onun rengini almıyor (örtülme testi);
  - rover hareket ederken bile renkler kaymasın diye tarama ve kare zamanlarını `map` üzerinden ayrı ayrı hesaba katıyor;
  - çıktıda **yalnızca renkli noktalar** (`x,y,z,rgb`) var; bu senin kararın, Zeynep ve Oğuzhan'a HANDOFF ile bildirildi;
  - kare çok eskiyse, kamera bilgisi ya da TF yoksa tarama yayınlanmıyor ve sebebi sayılıyor.
- **EXP_FUSION_001:** Rover'ın önüne kırmızı bir test kutusu koyduk:
  - hatasız durumda kutu noktalarının %99,3'ü kırmızı, ortalama hata 0,01 piksel;
  - 1° ya da 5 cm kalibrasyon hatasında %97 ve en fazla 14 piksel;
  - 2° ya da 10 cm hatada %94,5 ve 25 piksel.

  Bu, gerçek araçta kamera–LiDAR kalibrasyonunun 1° ve 5 cm'nin altında olması gerektiğini gösteriyor.

### Baran'ın hattına katkı (B1)

PR #11'i (zemin anomalisi dataset'i) inceledik. Sorunları düzelten PR #13'ü Baran'ın branch'ine açtık; Baran kabul etti. Düzeltilenler:
- config dosyası okunmuyordu;
- dedektör montaj ofseti yanlıştı;
- arıza davranışı Oğuzhan'ın simülasyonuyla uyuşmuyordu;
- dataset yeniden üretilince birebir aynı çıkmıyordu.

PR #11 `develop`'a girdi (`90ec6a8`). **Ancak** Baran PR'ı, senin "Request changes" incelemen açıkken ve istenen iki şey yapılmadan merge etti:
- `background_mineralized_pocket`'in metrikte hedef mi, yanlış alarm kaynağı mı olduğu yazılmadı;
- PR açıklamasındaki "TBD" doldurulmadı.

Dataset artık değiştirilemez olduğu için bu kararın Baran'ın sonraki işinde (B3 metrikleri) ya da yeni bir dataset sürümünde yazılması gerekiyor. 12. bölümde açık iş olarak duruyor.

### Öğrenme ve demo (AI-LEARN-001, 2026-11-07, PR #22)

Bu rehber, `ai/tools/demo_perception.sh` (start / start zeroshot / drive / stop), tespit penceresi, test nesnesi ekleme script'i, RViz görünümü ve `sunum_gorselleri/` bu görevde hazırlandı. Yan bulgular: ekip dokümanındaki `--symlink-install` ve `xhost +SI:` komutları çalışmıyordu; Oğuzhan'a HANDOFF açıldı.

---

## 8. AI kavramları

### Nesne tespiti (object detection)

Model bir görüntüye bakar ve her nesne için şunları verir:
- bir **kutu** (bounding box: x, y, genişlik, yükseklik);
- bir **sınıf** (person, car…);
- bir **skor** (0–1 arası güven).

### Dataset ve bölünmeler

- **train:** Model bununla öğrenir.
- **val:** Ayar seçimi için (hangi epoch, hangi eşik).
- **test:** Yalnızca son ölçüm için. Test setine bakarak karar verilmez, yoksa sonuç olduğundan iyi görünür. Biz eşikleri hep **val**'de seçtik.

### Ölçütler

- **IoU:** Tahmin edilen kutu ile gerçek kutunun örtüşme oranı. 0.5 ve üstü "isabet" sayılır.
- **Precision:** Bulduklarımızın ne kadarı doğru? Yanlış alarm azsa yüksek çıkar.
- **Recall:** Gerçekte olanların ne kadarını bulduk? Kaçırma azsa yüksek çıkar.
- **F1:** Precision ile recall'un dengesi.
- **AP / mAP:** Bütün eşikler boyunca precision–recall eğrisinin özeti (COCO standardı). "Modelin genel başarısı" için tek sayı.
- **Eşik (score threshold):** Skoru bunun altındaki tespitler atılır. Yükseltirsen precision artar, recall düşer. Bizim ilk modelde 0.5, fine-tune modelde 0.40.

### Zero-shot ve fine-tune

- **Zero-shot:** Model hazır haliyle kullanılır (COCO'da eğitilmiş).
- **Fine-tune:** Hazır model kendi verimizle biraz daha eğitilir.

İkisinin sonucu da garanti değil, ölçmek gerekiyor. I2'de fine-tune kötüleşti, I8'de iyileşti.

### Overfitting (aşırı öğrenme)

Model eğitim verisini ezberler, yeni veride kötüleşir. Belirtisi: eğitim kaybı düşerken val skorunun düşmesi.

### Sim-to-real (simülasyondan gerçeğe)

Simde iyi çalışan model gerçek kamerada aynı başarıyı göstermeyebilir. Sebepler: ışık, bulanıklık, toz, gerçek insanlar. v0.2 sonuçları **yalnızca simülasyon** kanıtıdır. Gerçek başarıyı ölçmek için ekibin çektiği gerçek görüntüler gerekecek (KVKK ve onay süreciyle).

### ONNX, onnxruntime, TensorRT

- **ONNX:** Modelin taşınabilir dosya biçimi.
- **onnxruntime:** ONNX'i çalıştıran motor. Bizim imajda CPU sürümü var.
- **TensorRT:** NVIDIA'nın, Jetson'da modeli çok hızlandıran aracı (I7).

### Ön-kayıt (pre-registration)

Deneyin kabul kriterini sonuçları görmeden yazıp commit etmek. Böylece "sonuca göre kriter uydurma" yapılmadığı kanıtlanır. EXP_AI_008 ve 009'da bunu yaptık.

### RGB–LiDAR renklendirme

- **Intrinsics:** Kameranın iç ayarları (odak uzaklığı, merkez, bozulma).
- **Extrinsics:** Kamera ile LiDAR arasındaki konum ve açı farkı.
- **İzdüşüm (projection):** 3B noktayı görüntüdeki piksele çevirmek.
- **Örtülme (occlusion):** Önde bir şey varsa arkadaki nokta görünmez, renk almamalı.
- **Zaman senkronu:** Kare ile taramanın aynı ana ait olması gerekir.

---

## 9. Dosya haritası

```text
IKA/
├── AGENTS.md, AI_INSTRUCTIONS.md, AI_CONTEXT.md   # AI ve çalışma kuralları (her oturumda okunur)
├── PROJECT_STATUS.md                     # projenin genel durumu
├── deadlines.pdf                         # haftalık takvim (W01–W14, G01–G12)
├── compatibility/                        # SÖZLEŞME: topic, frame, QoS, sürümler, profiller
├── docs/                                 # mimari, donanım, simülasyon, güvenlik dokümanları
├── docker/                               # Dockerfile.ai, Dockerfile.sim, compose dosyaları
├── people/mustafa_ilker_cinar/
│   ├── PROFILE.md                        # senin profilin
│   ├── MVP_PLAN.md                       # senin planın (I0–I9, C2)
│   ├── AI_WORKLOG.md                     # her oturumun ayrıntılı kaydı
│   ├── OGRENME_REHBERI.md                # bu dosya
│   └── sunum_gorselleri/                 # hocaya sunum için görseller (13. bölüm)
├── workspaces/ai_perception/             # ACTIVE_TASK, STATUS, WORKLOG, HANDOFF (ekip kayıtları)
├── ai/
│   ├── datasets/dataset_v0.1, dataset_v0.2   # dataset tanımları (görüntüler ~/ika_data'da)
│   ├── datasets/tools/                   # dataset üretme/doğrulama, Gazebo render, RF-DETR düzeni
│   ├── eval/                             # değerlendirme script'leri (AP, eşik, renklendirme)
│   ├── train/train_rfdetr.py             # eğitim
│   ├── models/*.yaml                     # model kartları
│   ├── experiments/EXP_AI_001…009, EXP_FUSION_001   # her deneyin kaydı ve metrikleri
│   └── tools/                            # demo_perception.sh, detection_viewer.py, spawn_test_objects.sh
└── ros2_ws/src/
    ├── rover_perception/                 # SENİN PAKETİN: algılama + renklendirme node'ları
    ├── rover_simulation, rover_description, rover_bringup   # Oğuzhan: dünya, robot, launch
    ├── rover_navigation, rover_localization, rover_vehicle  # Oğuzhan: harita, konum, sürüş
    ├── rover_gateway, rover_mock                            # Gateway ve Fake Rover
    └── rover_interfaces                                     # özel mesaj tipleri
~/ika_data/                               # Git DIŞI: görüntüler, modeller, deney çıktıları
```

---

## 10. Çalışma kuralları

| Kural | Neden |
| --- | --- |
| Her görev ayrı `feature/ai-...` dalında, `develop`'a PR ile girer. `main`'e dokunulmaz. | Herkesin işi birbirini bozmadan birleşir; `main` yalnızca sürüm içindir. |
| Merge yöntemi **"Create a merge commit"** | Squash, commit kimliklerini değiştirir. Bu hem üst üste PR'larda çakışma çıkarır hem de "kriterler `a9bc0b8`'de önceden yazıldı" gibi kanıtları geçmişten siler. |
| Her görev bitince kayıtlar güncellenir: `ACTIVE_TASK`, `STATUS`, `WORKLOG`, gerekirse `HANDOFF`, ayrıca **senin** `AI_WORKLOG.md`'n. İşi yapan (Mustafa İlker Çınar) ile sahibi (sen) ayrı yazılır. | Ekip ve sonraki oturumlar ne yapıldığını, neyin denenmediğini ve riskleri bilsin. |
| Topic, frame ve şema adı uydurulmaz; donanım değeri uydurulmaz (bilinmeyen = `TBD`). | Sözleşme bozulursa parçalar birleşmez. Uydurulmuş bir değer gerçek araçta tehlikeli olabilir. |
| Deney kayıtları `ai/experiments/EXP_*`: ortam, commit, komut, sonuç, **sınırlamalar** | Tekrar üretilebilirlik. Biri aynı sonucu aynı komutla alabilmeli. |
| Kabul kriterleri mümkünse **önceden** yazılır; eşik val'de seçilir, test'e bakılmaz. | Sonuçlarla kendimizi kandırmamak için. |
| Laptop sonucu Jetson sonucu değildir; sim sonucu gerçek dünya sonucu değildir. | Abartılı iddia, ileride yanlış karara yol açar. |
| "scanned_no_indication" ≠ güvenli | Hayati bir dil kuralı (1. bölüm). |
| Plan değişikliği yalnızca **senin onayınla** yapılır ve plana yazılır. | Planın sahibi sensin. |

---

## 11. Takvim: neredeyiz, ne yapacağız?

Kaynak: `deadlines.pdf`. AI sayfası:

| Hafta | Tarih | AI hedefi | Durum |
| --- | --- | --- | --- |
| W01 | 26 Eki–1 Kas | `dataset_v0.1` + lisanslar | ✅ |
| W02 | 2–8 Kas | Model eğit/değerlendir (precision, recall, mAP, FPS) | ✅ (EXP_AI_001–006) |
| W03 | 9–15 Kas | Tespit yayını Fake/Gazebo'da | ✅ erken (I4, I5) |
| W04 | 16–22 Kas | RGB + LiDAR renklendirme prototipi | ✅ **erken** (I6, PR #21) |
| W05 | 23–29 Kas | Renkli bulut ve görsel tespiti aynı 3B sahnede tutarlılık açısından ölçmek | ⏳ sıradaki |
| W06 | | Gelen donanımı yalnızca teslim kanıtıyla parametrelemek | donanıma bağlı |
| W07 | | Renkli 3B bulutu yer istasyonunda göstermek (Zeynep ile) | ⏳ |
| W08 | | AI çıktılarının ROS → Gateway → yer istasyonu yolunu uçtan uca ölçmek | ⏳ (Oğuzhan R9/R11) |
| W09 | | EXP_AI ve EXP_FUSION metriklerini sürüm adayıyla teslim etmek | ⏳ |
| W10 | 31 Ara'ya kadar | Model, dataset, demo ve raporu dondurmak | ⏳ |
| W11–W14 | Ocak | Jetson ölçümü, gerçek kalibrasyon, inert sahada test, as-built paket | donanım ve güvenlik kabulüne bağlı |

Ortak kapılar: **G03 (29 Kas)** ilk uçtan uca simülasyon, **G05 (13 Ara)** renkli 3B + sentetik tehlike + UI, **G07 (27 Ara)** yazılım sürüm adayı, **G08 (31 Ara)** dönem sonu.

**Neredeyiz:** AI görsel hattında takvimin yaklaşık **iki hafta önündeyiz**.

**Sıradaki öneriler** (plana eklemek senin onayına bağlı):

1. **C2:** Sınıf listesini Zeynep'e resmi olarak teslim etmek (yer istasyonu etiketleri için).
2. **W05:** Renkli bulut ile tespitlerin tutarlılığı. Tespit kutusunun içine düşen LiDAR noktalarından nesnenin 3B konumu ve mesafesi çıkarılabilir; bu, yer istasyonunda "5 m önde insan" gibi bir bilgi demek.
3. **Sürüş sırasında ölçüm:** Rover hareket ederken tespit ve renklendirme.
4. **Gerçek görüntü verisi:** Ekipten onaylı çekimlerle sim-to-real farkını ölçmek (KVKK süreci).
5. **I7 (Jetson):** Jetson doğrulanınca TensorRT ile hız ölçümü.

---

## 12. Açık işler, riskler, bekleyen cevaplar

Kaynak: `workspaces/ai_perception/HANDOFF.md`.

| Konu | Kimden cevap bekleniyor | Ne |
| --- | --- | --- |
| Renkli nokta alan düzeni | Zeynep, Oğuzhan | "Yalnız renkli noktalar, x,y,z,rgb" kabul mü? |
| Gateway sürüm bilgisi | Oğuzhan | `model_version` / `dataset_version` parametreden okunacak; değerler I9'da değişti. |
| `setuptools` imaj sorunu | Oğuzhan, Baran | Python ROS paket build'i bozuk; geçici çözüm CMake kurulumu. |
| Taban imaj digest sabitleme | Oğuzhan | Tekrar üretilebilirlik. |
| `--symlink-install` ve çalıştırma izni | Oğuzhan | İki script Git'te izinsiz kayıtlı; dokümandaki komut çalışmıyor (2026-11-07). |
| `background_mineralized_pocket` metrik rolü | Baran | PR #11 bu karar yazılmadan merge edildi; B3 metriklerinde ya da yeni sürümde açıkça yazılmalı. |

Riskler:
- **Aralıklı test hatası:** Yaklaşık 20 çalıştırmada 4 kez 1–2 test düştü ve tekrar edilemedi. Kök sebep bilinmiyor; sonuçlar artık `~/ika_data/test_runs` altına kaydediliyor.
- **Hız:** Algılama CPU'da yaklaşık 125–130 ms, renklendirme yaklaşık 148 ms. Laptopta yeterli; Jetson ölçülmedi.
- **Sim-to-real:** Gerçek kamerada başarı bilinmiyor.
- **Az model çeşitliliği:** v0.2'de araçlar az sayıda modelden oluşuyor; sınıf bazlı sonuçlar modele bağlı.

---

## 13. Hocaya sunum: AI tarafı

Bu bölüm, AI/Algılama kısmını hocaya anlatman için hazırlandı. Süreyi bilmiyoruz. Aşağıdaki akış **8–10 dakikalık** bir AI bölümü için. Daha kısa olacaksa ⭐ işaretli slaytları anlat, gerisini yedek tut.

### 13.1 Ana mesaj (tek cümle)

> "Rover'ın ön kamerasıyla insan, araç ve işaret nesnesini tespit eden ve LiDAR haritasını kamerayla renklendiren algılama sistemini kurduk. Her adımı ölçtük, simülasyonda canlı çalıştırdık ve sınırlarını açıkça kaydettik."

Hocanın aklında üç şey kalsın:
1. **Ne yapıyor:** operatöre "ne var" bilgisi ve renkli 3B harita.
2. **Nasıl doğruladık:** her iddia bir deney kaydıyla (`EXP_*`).
3. **Dürüst sınır:** sonuçlar simülasyon ve laptop üzerinde; gerçek kamera ve Jetson henüz yok.

### 13.2 Slayt planı ve ne söyleyeceğin

**⭐ Slayt 1 — Görevimiz ve yerimiz (1 dk)**
- Göster: 3.2'deki veri akışı şeması (senin kutuların vurgulu).
- Söyle: "AI/Algılama ekibinde iki hat var: ben görsel hattı, Baran zemin anomalisi hattını yürütüyor. Benim çıktılarım iki ROS topic'i: `/perception/detections` ve `/perception/lidar/colorized_points`. İkisi de Gateway üzerinden yer istasyonuna gidiyor."
- Vurgula: "Algılama motoru sürmez; operatöre bilgi verir. Güvenli sürüş LiDAR ve Nav2 zincirinin işidir."

**⭐ Slayt 2 — Neden bu sınıflar? (1 dk)**
- Göster: 1. bölümdeki sınıf tablosu.
- Söyle: "İnsan ve araç durumsal farkındalık için. Sırt çantası zararsız işaret nesnesi; gerçek mayınla test yasak olduğu için onu kullanıyoruz. Mayın veya patlayıcı sınıfı bilinçli olarak yok."

**Slayt 3 — Veri (1 dk)**
- `dataset_v0.1`: COCO 2017'den 4 sınıf; 8000 train, 1000 val, 1994 test; yalnızca lisansı uygun görüntüler; sabit sürüm ve checksum.
- `dataset_v0.2`: **Gazebo'da rover kamerasının bakış açısından ürettiğimiz** 1500 görüntü (1000/200/300). Kutuları Gazebo verdi, elle etiket yok. Test seti **eğitimde hiç görülmemiş** 3B modellerden oluşuyor.
- Göster: `sunum_gorselleri/2_dataset_v02_gazebo_modelleri.jpg`.
- Söyle: "Simülasyonu yalnızca test ortamı olarak değil, veri üretmek için de kullandık."

**Slayt 4 — Model seçimi (1 dk)**
- Üç model aynı test setinde karşılaştırıldı (AP, yüksek = iyi):
  - Faster R-CNN: 0.273
  - YOLOX-S: 0.363
  - **RF-DETR-Nano: 0.404** (seçildi)
- Söyle: "RF-DETR-N hem en doğrusu hem de Apache-2.0 lisanslı. AGPL lisanslı seçeneklerden bilinçli olarak kaçındık."
- Dürüst not: "İlk fine-tune denemesi (EXP_AI_003) modeli kötüleştirdi (0.391). Bunu negatif sonuç olarak kaydettik."

**⭐ Slayt 5 — Sorunu bulduk ve çözdük (2 dk; sunumun en güçlü kısmı)**
- Sorun: Hazır model simülasyonda sırt çantasını neredeyse hiç bulamıyordu (recall %18; EXP_AI_007).
- Çözüm: Kendi Gazebo verimizle ve bir fotoğraf alt kümesiyle fine-tune (EXP_AI_008).
- Göster: `sunum_gorselleri/4_sonuc_grafigi.png`.

| | Eski | Yeni |
| --- | --- | --- |
| Sim test genel AP | 0.61 | **0.68** |
| Sim test sırt çantası AP | 0.39 | **0.71** |
| Sırt çantası bulma (recall, eşik 0.5) | %18 | **%90** |
| Fotoğraf test AP (unutma kontrolü) | 0.40 | 0.39 (izin verilen düşüş ≤ 0.02) |

- Söyle: "Kabul kriterlerini **eğitimden önce** yazıp GitHub'a gönderdik (commit `a9bc0b8`). Sonuçlara bakıp kriter uydurmadık; üç kriter de geçti."
- Dürüst bedel: "Simde araçları birbirine biraz daha çok karıştırıyor (kamyon precision 0.97'den 0.67'ye düştü)."

**⭐ Slayt 6 — Robotta çalışır hale getirmek (1 dk)**
- PyTorch → **ONNX**: doğruluk birebir aynı (0.6803 ve 0.6808; güvenli tespitlerin hepsi eşleşti). ONNX, Jetson'da hızlı çalıştırmanın yolu.
- **Model kartı:** Model değiştirmek kod değil tek bir YAML dosyası değiştirmek; eski modele tek komutla dönülebiliyor.
- **"En yeni kare" politikası:** Kamera modelden hızlı; eski kareleri işlemek yerine en yenisini işliyoruz. Görüntü gecikmesi 410 ms'den 137 ms'ye indi.
- Göster: `sunum_gorselleri/1_eski_vs_yeni_model_gazebo.jpg` (aynı sahne: eski model çantayı görmüyor, yeni model görüyor).

**⭐ Slayt 7 — Renkli 3B bulut (1,5 dk)**
- Göster: `sunum_gorselleri/3_renkli_lidar_bulutu.jpg`.
- Söyle: "Her LiDAR noktasını kameraya izdüşürüp o pikselin rengini veriyoruz. Önde bir nesne varsa arkadaki noktalar onun rengini almıyor. Kare çok eskiyse ya da kalibrasyon yoksa o taramayı hiç yayınlamıyoruz, yani yanlış renk vermektense renk vermiyoruz."
- Ölçüm (EXP_FUSION_001): kırmızı test kutusunun noktalarının %99,3'ü doğru renklendi.
- Önemli çıkarım: "Kalibrasyona 1° ya da 5 cm hata eklediğimizde doğruluk %97'ye, 2° ya da 10 cm'de %94,5'e düşüyor. Bu, mekanik ekip için bir gereksinim: LiDAR ve kamera aynı rijit direkte olmalı ve kalibrasyon 1°/5 cm'nin altında tutulmalı."

**Slayt 8 — Mühendislik disiplini (30 sn)**
- Her iş ayrı branch'te ve PR ile; otomatik kontroller (CI); testler (`colcon test`, 29 test).
- Her iddia bir deney kaydına bağlı: `ai/experiments/EXP_AI_001…009`, `EXP_FUSION_001`.
- Topic adları ve QoS ekip sözleşmesinden okunuyor, koda yazılmıyor. Fake, Gazebo ve gerçek araç aynı arayüzü kullanıyor.

**⭐ Slayt 9 — Sınırlar ve sıradakiler (1 dk)**
- Sınırlar (hoca bunları sormadan söyle, güven kazandırır):
  - Sonuçlar simülasyon ve internet fotoğrafları üzerinde; **gerçek kamera henüz yok**.
  - Ölçümler laptopta (CPU); **Jetson henüz doğrulanmadı** (I7 kapılı).
  - v0.2'de az sayıda 3B model var; tek eğitim tohumu (seed).
- Sıradakiler (takvime göre):
  - W05: renkli bulut ile tespitlerin tutarlılığı; nesnenin 3B konumu ve mesafesi ("5 m önde insan").
  - W07–W08: yer istasyonunda gösterim (Zeynep ve Oğuzhan ile).
  - Ocak: Jetson + TensorRT hız ölçümü, gerçek kamera–LiDAR kalibrasyonu, gerçek görüntü verisi (KVKK ve onay süreciyle).
- Takvim: AI görsel hattı `deadlines.pdf`'e göre yaklaşık iki hafta önde (W04 hedefi W02'de bitti).

### 13.3 Canlı demo (isteğe bağlı, 1–2 dk)

En etkileyici kısım olabilir ama canlı demo risklidir. Önerim şöyle:
1. **Sunumdan bir gün önce** aynı bilgisayarda `bash ai/tools/demo_perception.sh start` ile dene.
2. Aynı gün **ekran kaydı** al; yedek video olsun. Ubuntu'da `Print Screen` tuşu ekran görüntüsü aracını açar; oradan video kaydı seçilebilir. Ya da OBS gibi bir program kullan.
3. Sunumda sırası:
   - "IKA detections" penceresini göster (insan + çanta kutuları);
   - Gazebo'da insanı `T` aracıyla sürükle, kutunun takip ettiğini göster;
   - RViz'de renkli noktaları göster;
   - rover'ı `bash ai/tools/demo_perception.sh drive` ile döndür.
4. Bir şey ters giderse hemen yedek videoya ya da `sunum_gorselleri/1_eski_vs_yeni_model_gazebo.jpg`'ye geç.

Demo bilgisayarı: Gazebo NVIDIA ekran kartı istiyor. Senin laptopunda çalışıyor; başka bilgisayarda denenmedi.

### 13.4 Sunum görselleri

`people/mustafa_ilker_cinar/sunum_gorselleri/` klasöründe:

| Dosya | Ne gösteriyor | Slayt |
| --- | --- | --- |
| `1_eski_vs_yeni_model_gazebo.jpg` | Aynı Gazebo sahnesi: eski model çantayı görmüyor, yeni model görüyor | 5 veya 6 |
| `2_dataset_v02_gazebo_modelleri.jpg` | `dataset_v0.2`'deki 3B modeller ve Gazebo kutuları | 3 |
| `3_renkli_lidar_bulutu.jpg` | Gri tam tarama ve kameradan renk almış noktalar (kırmızı test kutusu) | 7 |
| `4_sonuc_grafigi.png` | Eski ve yeni model doğruluğu; sırt çantası bulma %18 → %90 | 5 |

### 13.5 Hocanın sorabileceği sorular ve cevapları

| Soru | Cevap |
| --- | --- |
| Rover insanı görünce ne yapıyor? | Hiçbir şey, bilinçli olarak. Bilgiyi operatöre gönderiyor. AI motoru sürmez; çarpışma önleme LiDAR + Nav2 + Collision Monitor zincirinin işi. |
| Neden mayın sınıfı yok? | Gerçek mayın ve patlayıcıyla test yasak. Mayına duyarlı tarama Baran'ın zemin dedektörü hattında; o da yalnızca "şüpheli bölge" der, "güvenli" demez. Görsel tarafta zararsız işaret nesnesi (sırt çantası) kullanıyoruz. |
| Simülasyonda iyi, gerçekte de iyi olacak mı? | Bilmiyoruz; bunu açıkça kaydettik (sim-to-real). Gerçek kamera geldiğinde ekip çekimleriyle ölçeceğiz. |
| Neden YOLO kullanmadınız? | Ultralytics YOLO sürümleri AGPL lisanslı. Lisans riskinden kaçındık; YOLOX-S'i (Apache) denedik, RF-DETR-N daha iyi çıktı (0.404 ve 0.363). |
| Fine-tune neden ilk seferde kötüleşti, ikincide iyileşti? | İlk seferde model aynı tür internet fotoğraflarını ön-eğitimde zaten görmüştü; ek eğitim ezberletti (overfitting). İkincide modelin hiç görmediği bir alanı, yani rover kamerasından simülasyon görüntülerini verdik. |
| Eşik değeri (0.40/0.5) nasıl seçildi? | Test setine bakılmadan, val setinde precision–recall dengesine (F1) göre. Yeni modelde skorlar daha düşük çıktığı için 0.40. |
| Hız yeterli mi? | Laptop CPU'sunda tespit yaklaşık 125–130 ms (Gazebo ile aynı işlemcide), yani saniyede yaklaşık 7–8 kare. Hedef Jetson'da TensorRT ile hızlandırmak; henüz ölçülmedi. Gecikmeyi "en yeni kare" politikasıyla sınırladık. |
| Renklendirmede kalibrasyonu nasıl yapacaksınız? | Simde dönüşümler modelden geliyor, yani kalibrasyon sayılmaz. Gerçekte kamera iç kalibrasyonu ve LiDAR–kamera dış kalibrasyonu gerekecek; yöntemi ve hedefi TBD. Ölçümümüz hedefin 1°/5 cm'nin altında olması gerektiğini gösteriyor. |
| Bu sonuçlara neden güvenelim? | Her sonuç bir deney kaydında: commit, komut, girdi dosyalarının sha256'sı. Önemli deneylerde kriterler önceden yazıldı. Negatif sonuçlar da kayıtlı. |
| Takımda senin payın ne? | Görsel hattın sahibiyim: yönü ve kararları ben verdim (7.0'daki tablo), ortamı ben kurdum, PR'ları ben açıp teslim ettim, Baran'ın PR'ına inceleme gönderdim, sonuçları Gazebo'da kendim test ettim. Kod, deney ve kayıtların yazımında **Mustafa İlker Çınar (AI kodlama asistanı)** kullandım; kimin ne yaptığı her görevde `AI_WORKLOG.md`'de ayrı kayıtlı. |

### 13.6 Sunumda kaçınman gerekenler

- "Rover mayın buluyor" ya da "alan güvenli" demek. Doğrusu: "şüpheli bölge işaretliyor; belirti yok ≠ güvenli".
- "Jetson'da çalışıyor" demek. Doğrusu: "Jetson hedef; laptopta ölçtük, Jetson doğrulanınca ölçeceğiz".
- "Gerçek dünyada %90 buluyor" demek. Doğrusu: "simülasyon test setinde %90".
- Gazebo dünyasını, robot modelini ve sensörleri kendi işin gibi anlatmak. Doğrusu: "Oğuzhan'ın simülasyonunu test ortamı ve veri kaynağı olarak kullandık".
- Sayı uydurmak. Bilmediğin bir soruya "bunu ölçmedik, kayda TBD olarak yazdık" demek tamamen kabul edilebilir.
- AI asistanı kullanımını gizlemek. Okulun ve dersin yapay zeka kullanım kuralını sunumdan önce kontrol et; kayıtlarımız kimin ne yaptığını zaten açıkça gösteriyor.

## 14. Öğrenme yol haritası

Sırayla, her birine 1–3 saat ayırarak:

1. **Linux terminal temelleri:** `cd`, `ls`, `cat`, `grep`, yollar, izinler (`chmod +x`). 6. bölümdeki komutları anlayarak çalıştır.
2. **Docker:** image ve konteyner farkı, `docker ps`, `docker exec -it`, volume. `docker/docker-compose.yml` dosyasını oku.
3. **ROS 2 Humble resmi öğreticileri:** "Beginner: CLI tools" ve "Beginner: Client libraries" (node, topic, publisher/subscriber, parametre, launch). Sonra `ros2_ws/src/rover_perception/scripts/detection_node.py` dosyasını satır satır oku; artık her satırı anlayabilmelisin.
4. **TF:** `ros2 run tf2_ros tf2_echo map lidar_link` ile oyna; RViz'de TF ekranını aç. REP-103 (ROS koordinat kuralları) belgesine göz at.
5. **Nesne tespiti:** IoU, precision/recall ve AP'yi bir örnekle elle hesapla. `ai/experiments/EXP_AI_006/README.md` dosyasını oku.
6. **Kamera geometrisi:** pinhole kamera modeli, intrinsics ve extrinsics. `rover_perception/rover_perception/colorize.py` içindeki `project()` fonksiyonunu oku.
7. **Git:** branch, commit, PR, merge ve conflict. Kendi küçük bir branch'inde bir yazım hatasını düzeltip PR açmayı dene.
8. **Proje dokümanları:** `docs/00_overview/MINE_AWARE_AREA_SURVEY.md`, `docs/02_system_architecture/SYSTEM_ARCHITECTURE.md`, `docs/06_ai_perception/AI_ARCHITECTURE.md`.

Her yeni oturumda Mustafa İlker Çınar'a "kaldığımız yerden devam" demeden önce `people/mustafa_ilker_cinar/AI_WORKLOG.md` dosyasının en üstteki kaydını okumak sana büyük resmi hızla hatırlatır.

---

## 15. Sözlük

| Terim | Anlamı |
| --- | --- |
| **ADR** | Architecture Decision Record. Resmi mimari karar kaydı; sözleşme değişikliği için gerekir. |
| **AP / mAP** | Ortalama hassasiyet; tespit modelinin genel başarı ölçüsü. |
| **BOM** | Bill of Materials. Parça listesi (`config/hardware/bom.yaml`). |
| **CI** | Continuous Integration. PR açılınca GitHub'da otomatik çalışan kontroller. |
| **colcon** | ROS 2 paketlerini derleyen ve test eden araç. |
| **COCO** | Büyük, herkese açık nesne tespiti veri seti ve ölçüm standardı. |
| **Container / Image** | Çalışan Docker kutusu / onun kalıbı. |
| **CycloneDDS** | ROS 2'nin alttaki haberleşme katmanı. |
| **E-stop** | Acil durdurma düğmesi; fiziksel ve yazılımdan bağımsız. |
| **EKF** | Extended Kalman Filter. IMU ve odometriyi birleştiren konum tahmincisi. |
| **Epoch** | Eğitimde veri setinin bir kez baştan sona geçilmesi. |
| **Extrinsics / Intrinsics** | Sensörler arası konum ve açı / kameranın iç optik ayarları. |
| **Fake / Gazebo / Physical** | Üç çalışma ortamı: sahte simülatör / fizik simülatörü / gerçek araç. |
| **Fine-tune** | Hazır modeli kendi verimizle ek eğitmek. |
| **Frame** | Koordinat çerçevesi (`map`, `base_link`, `camera_front_optical_frame`…). |
| **Fuel** | Gazebo'nun çevrimiçi 3B model kütüphanesi. |
| **Gateway** | ROS ile dış dünya (MQTT/API) arasındaki köprü. |
| **GATED** | Planda "kapısı açılmadan başlanamaz" durumu (I7 Jetson). |
| **GLIM** | Simde kullanılan LiDAR + IMU tabanlı 3B haritalama ve konumlama yazılımı. |
| **GNSS / RTK** | Uydu konumlama / düzeltme ile santimetre sınıfı doğruluk. |
| **HANDOFF** | Başka birine iş veya karar devri kaydı (`workspaces/*/HANDOFF.md`). |
| **Headless** | Görsel arayüzsüz çalıştırma. |
| **IMU** | İvme ve dönme ölçer. |
| **IoU** | İki kutunun örtüşme oranı. |
| **Jetson Orin NX** | Araçtaki küçük GPU'lu bilgisayar. |
| **Launch** | Birden fazla node'u ayarlarıyla başlatan dosya. |
| **LiDAR** | Lazerle mesafe ölçüp 3B nokta bulutu üreten sensör. |
| **Merge commit / squash** | PR birleştirme yöntemleri; biz merge commit kullanıyoruz. |
| **Model kartı** | `ai/models/*.yaml`: modelin sürümü, sha256'sı, sınıf eşlemesi ve eşiği. |
| **MQTT** | Küçük mesajlar için hafif haberleşme protokolü (rover ↔ yer istasyonu). |
| **MVP** | Planındaki adım (I0…I9). Her biri test edilebilir bir parça. |
| **Nav2** | ROS 2 navigasyon (rota planlama ve takip) sistemi. |
| **Node** | Tek iş yapan ROS programı. |
| **ONNX / onnxruntime** | Taşınabilir model biçimi / onu çalıştıran motor. |
| **Overfitting** | Aşırı öğrenme; ezberleme. |
| **PointCloud2** | ROS'ta 3B nokta bulutu mesaj tipi. |
| **PR** | Pull Request. Değişikliği birleştirme başvurusu. |
| **Pre-registration** | Kabul kriterini sonuçtan önce yazıp kaydetmek. |
| **Precision / Recall / F1** | Doğruluk / bulma oranı / ikisinin dengesi. |
| **PRIME offload** | Hibrit grafikli laptopta 3B çizimi NVIDIA'ya yönlendirmek. |
| **QoS** | Mesaj teslim ayarları (best effort / reliable, kaç mesaj saklanır). |
| **REP-103** | ROS'un eksen ve birim kuralları (x ileri, y sol, z yukarı; metre, radyan). |
| **RF-DETR-Nano** | Kullandığımız nesne tespit modeli (Apache-2.0). |
| **ROS 2 Humble** | Kullandığımız robot yazılım çatısı ve sürümü. |
| **RViz** | ROS verisini 3B görüntüleme aracı. |
| **sha256** | Dosyanın parmak izi; dosya değişirse değişir. |
| **Sim-to-real** | Simülasyondan gerçeğe aktarım farkı. |
| **suspected_hazard / scanned_no_indication** | Şüpheli bölge / belirti yok (güvenli değil!). |
| **TBD** | To Be Determined. Henüz belirlenmedi; uydurulmaz. |
| **TensorRT** | NVIDIA'nın Jetson'da modeli hızlandıran aracı. |
| **TF** | ROS'ta frame'ler arası dönüşüm sistemi. |
| **Topic** | ROS'ta adlandırılmış mesaj kanalı. |
| **URDF / Xacro** | Robotun parça ve eklem tanım dosyaları. |
| **val / test / train** | Ayar seçme / son ölçüm / eğitim verisi. |
| **Zero-shot** | Modeli ek eğitim yapmadan kullanmak. |

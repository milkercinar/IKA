# Mine-Aware Area Survey — Current Core Scope

Status: **Current SDP core; simulation-first; physical detector hardware TBD.**

İKA'nın güncel akademik hedefi, operatörün Ground Station'dan seçtiği sınırlı bir alanı otonom olarak taramak, alanın 3B haritasını üretmek, zemin dedektöründen gelen tekrarlanabilir belirtileri konumlandırmak ve şüpheli bölgelerden kaçınan aday geçiş rotalarını raporlamaktır. Proje ticari bir ürün, mayın temizleme aracı veya resmi arazi serbest bırakma otoritesi değildir.

## Başarı Tanımı

Bir görev aşağıdaki zinciri Fake/Gazebo ile, ileride kontrollü fiziksel testte aynı sözleşmelerle gösterebilmelidir:

```text
UI survey polygon
  -> Gateway/MQTT survey command
  -> coverage planner + 3D mapping + 2.5D traversability
  -> normalized ground-detector readings
  -> clustered ground-anomaly events + uncertainty zones
  -> Nav2 keep-out/replanning
  -> 3D map, coverage state, anomaly markers and candidate route in Ground Station
```

Rover bir belirti aldığında sesli alarm vermek zorunda değildir. Yazılım sessiz bir olay kaydı üretir, ölçümü `map` koordinatında belirsizliğiyle birleştirir, şüpheli bölgeyi rota planlayıcısına keep-out olarak verir ve geçerli alternatif varsa operatör onayı beklemeden taramaya devam eder. Geçerli alternatif yoksa alanı zorlamaz; erişilemeyen kısmı ve nedeni raporlar.

## Zorunlu Terminoloji

Rover'ın kendi ölçümü yalnızca aşağıdaki durumları üretebilir:

- `unknown`: henüz geçerli biçimde taranmamış.
- `scanned_no_indication`: tanımlı tarama koşullarında belirti alınmamış; **güvenli, temiz veya mayından arındırılmış demek değildir**.
- `suspected_hazard`: bir veya daha fazla ölçümün şüpheli bölge oluşturduğu alan.
- `degraded_scan`: sensör sağlığı, zemin takibi, zaman senkronu veya konum belirsizliği nedeniyle sonucun geçerli sayılamadığı alan.
- `authority_confirmed_clear` / `authority_confirmed_hazard`: yalnız yetkili dış süreçten alınmış durum; öğrenci roverı bu iki durumu kendisi atayamaz.

Rover'ın bir hücrenin üzerinden geçmiş olması emniyet kanıtı değildir. Araç hasarı, yanlış negatif veya sinyal alınmaması “güvenli” sonucuna çevrilmez.

## Güncel Teknik Sınır

- 3B haritalama artık core'dur; `/mapping/points` core çıktıdır.
- Nav2 için 3B veriden türetilmiş 2.5B traversability/cost katmanı kullanılır; seçilecek 3B SLAM paketi LiDAR/compute kanıtı gelene kadar TBD'dir.
- Bir adet mantıksal `ground_detector_link` ve tek başlıklı başlangıç mimarisi esastır. Fiziksel model, taşıma protokolü, tarama genişliği/yüksekliği ve gerçek başlık sayısı TBD'dir. İleride çoklu başlık ancak ölçümlü gerekçe ve ADR ile eklenir.
- Donanım gelene kadar `rover_mock` ve Gazebo sentetik dedektörü aynı normalize edilmiş contract'ı üretir.
- Örnek 500 m² yalnız senaryodur; maksimum alan, hız, geçiş aralığı ve performans eşiği donanım/deney olmadan frozen değildir.

## Güvenlik ve İddia Sınırı

Geliştirme ve takım testleri sentetik hedef, sıradan inert eğitim nesnesi veya güvenli laboratuvar hedefleriyle yapılır. Patlayıcı, gerçek mayın veya şüpheli mühimmatla öğrenci ekibinin bağımsız testi yasaktır. Gerçek şüpheli saha ancak ilgili ulusal otorite, yetkin mayın faaliyeti kuruluşu, yasal izinler ve ayrı onaylı saha prosedürüyle ele alınabilir.

Referans yaklaşım: [IMAS 07.11 Land Release](https://www.mineactionstandards.org/standards/07-11/), [IMAS 08.20 Technical Survey](https://www.mineactionstandards.org/standards/08-20/), [IMAS 05.10 Information Management](https://www.mineactionstandards.org/standards/05-10/) ve [IMAS 03.40 Equipment Test and Evaluation](https://www.mineactionstandards.org/standards/03-40/). Bunlar projeye operasyonel akreditasyon vermez; terminoloji, kanıt ve kayıt disiplinine yön verir.

Rol ve teslim sırası için [MINE_SURVEY_ROLE_PLAN.md](../01_team/MINE_SURVEY_ROLE_PLAN.md), autonomy ayrıntısı için [AREA_SURVEY_AND_HAZARD_ROUTING.md](../05_autonomy/AREA_SURVEY_AND_HAZARD_ROUTING.md), güvenlik sınırı için [MINE_AWARE_SURVEY_SAFETY.md](../16_safety/MINE_AWARE_SURVEY_SAFETY.md) okunur.

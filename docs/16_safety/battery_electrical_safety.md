# Battery and Electrical Safety

2026-10-25 itibarıyla batarya ile monte motor/sürücüler owner-reported present/unverified'dır; kimya, gerilim, kapasite, driver modeli, kablolama ve mevcut koruma henüz kabul edilmemiştir. Elektrik/Elektronik sorumlusu Nisa Koyak'tır. Aşağıdaki maddeler fiziksel enerjilendirme/test kapılarıdır; varlık beyanı güvenli/uygun kabulü değildir.

## Prensipler

- Batarya bağlantıları ters polariteye karşı kontrol edilmelidir.
- Battery pozitifine yakın correctly rated ana sigorta ve yük bazında koordineli/labeled branch sigortalar kullanılmalıdır.
- Dış metal anahtarlı switch düşük akımlı master-control devresini yönetmelidir; traction akımı uygun rated main contactor üzerinden geçmelidir.
- E-stop fiziksel olarak motor güç hattını güvenli şekilde kesebilmelidir.
- Dış şarj portu protected, polarized/keyed ve dokunmaya karşı güvenli olmalı; charger/battery/BMS compatibility kanıtlanmalıdır.
- Şarj bağlantısı varken propulsion hardware-backed interlock ile engellenmelidir; yalnız UI/software bayrağı yeterli değildir.
- Jetson ve sensörler regüle güçle beslenmelidir.
- Açıkta iletken bağlantı bırakılmamalıdır.
- Kablo güzergahı hareketli parçalardan uzak tutulmalıdır.

## Fiziksel Çalışma Kapısı

Batarya satın alma, enerji verme, motor bench testi veya saha testi öncesinde:

1. Elektrik/elektronik sorumlusu Nisa Koyak görev/revision kaydını açmış olmalıdır.
2. Exact batarya kimyası/gerilimi/kapasitesi, BMS, service disconnect, key switch/control fuse, contactor/coil suppression, ana+branch sigortalar, E-stop, charge port/charger/interlock, DC-DC ve kablo kesitleri datasheet ile BOM'a işlenmelidir.
3. Maksimum akım, sürekli akım, inrush, termal sınırlar ve fuse coordination hesabı review edilmelidir.
4. Fiziksel E-stop'un yalnızca yazılıma bağlı kalmadan traction enerjisini güvenli duruma getirdiği bench üzerinde doğrulanmalıdır.
5. Ahmet Bağcı'nın CAD'i external service panel, accidental-actuation protection, sealing, servis erişimi, havalandırma, kablo bükülme yarıçapı, izolasyon ve batarya sabitlemesini göstermelidir.
6. Charge-plug present testinde contactor/driver propulsion enable oluşmamalı; key-off ve E-stop durumları ayrıca doğrulanmalıdır.
7. Sonuç bir test/deney kimliğiyle ve as-built farklarıyla kaydedilmelidir.
8. `rover_vehicle` command/LiDAR freshness interlock'ları bench üzerinde nonzero actuation'ı keserek doğrulanmalıdır; Humble Collision Monitor stale sensörü ignore ettiği için bu görev ona bırakılamaz.

Kesin elektrik mimarisi ve değerler TBD'dir; Nisa'nın rol sahibi olması tek başına yeterli kanıt değildir. Exact hardware/datasheet/ölçüm ve kontrollü test olmadan AI tarafından değer uydurulamaz.

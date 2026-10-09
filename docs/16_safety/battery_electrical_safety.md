# Battery and Electrical Safety

2026-10-07 itibarıyla projeye tahsis edilmiş fiziksel batarya, güç elektroniği, motor sürücü veya kablo seti yoktur; elektrik/elektronik sorumlusu da henüz atanmamıştır. Aşağıdaki maddeler seçim ve test kapılarıdır, mevcut donanımın doğrulandığı anlamına gelmez.

## Prensipler

- Batarya bağlantıları ters polariteye karşı kontrol edilmelidir.
- Güç dağıtımı sigorta ve uygun kablo kesitiyle yapılmalıdır.
- E-stop fiziksel olarak motor güç hattını güvenli şekilde kesebilmelidir.
- Jetson ve sensörler regüle güçle beslenmelidir.
- Açıkta iletken bağlantı bırakılmamalıdır.
- Kablo güzergahı hareketli parçalardan uzak tutulmalıdır.

## Fiziksel Çalışma Kapısı

Batarya satın alma, enerji verme, motor bench testi veya saha testi öncesinde:

1. Elektrik/elektronik sorumlusu atanmış olmalıdır.
2. Exact batarya kimyası/gerilimi/kapasitesi, BMS, ana sigorta, kontaktör/E-stop, DC-DC ve kablo kesitleri datasheet ile BOM'a işlenmelidir.
3. Maksimum akım, sürekli akım, inrush, termal sınırlar ve fuse coordination hesabı review edilmelidir.
4. Fiziksel E-stop'un yalnızca yazılıma bağlı kalmadan traction enerjisini güvenli duruma getirdiği bench üzerinde doğrulanmalıdır.
5. Ahmet Bağcı'nın CAD'i servis erişimi, havalandırma, kablo bükülme yarıçapı, izolasyon ve batarya sabitlemesini göstermelidir.
6. Sonuç bir test/deney kimliğiyle ve as-built farklarıyla kaydedilmelidir.
7. `rover_vehicle` command/LiDAR freshness interlock'ları bench üzerinde nonzero actuation'ı keserek doğrulanmalıdır; Humble Collision Monitor stale sensörü ignore ettiği için bu görev ona bırakılamaz.

Kesin elektrik mimarisi ve değerler TBD'dir; sorumlu ve exact hardware olmadan AI tarafından uydurulamaz.

# Modüler Görev Arayüzü Standardı — Tasarım Gereksinimi

Durum: 2026-11-04 modüler TURAN BARS ürün yönü. Mekanik/kablo/protokol/ROS/MQTT uygulaması henüz yoktur; aşağıdaki alanlar **önerilen tasarım sözlüğüdür, frozen wire schema değildir**. Bugünkü tek aktif zemin tarama arayüzü [Interface v1](../10_interfaces_protocols/ROVER_COMMUNICATION_INTERFACE_V1.md) içindeki tek mantıksal dedektör ve `SurveyArea`dır. Ana ürün mimarisi [TURAN_PRODUCT_ARCHITECTURE.md](../00_overview/TURAN_PRODUCT_ARCHITECTURE.md).

## Sabit platform ile modül sınırı

Paletli tahrik, Jetson, temel LiDAR/IMU/GNSS/odometri/ön kamera, temel Nav2 güvenlik zinciri ve Gateway **ana platformda kalır**. Ön görev bağlantısı değiştirilebilir; ilk fiziksel hedef zemin araştırma modülü, robot kol ve başka bilimsel/endüstriyel modüller ileriki ürün seçeneğidir. Modül olmadan temel keşif/haritalama ve güvenli navigasyon çalışabilmelidir. Modül gerektiren görev, modül yoksa veya geçersizse açılmaz.

## Mekanik ve elektriksel arayüz gereksinimi

Ahmet/Sümeyye: ana şaside sabit, revizyonlu ön bağlantı geometrisi; hizalama pimleri, güvenilir kilit, kilit algısı, servis/erişim, kütle/CoG/footprint, hareketli hacim, darbe/titreşim ve kablo koruması. LiDAR-kamera kısa rijit taşıyıcısı modülden bağımsızdır; her takılabilir modül için görüş engelleme ve robot kol hareket hacmi ayrı analiz edilir. Exact ölçüler/taşıma kapasitesi CAD/BOM olmadan TBD.

Nisa: modül kolu için ayrı sigorta, uygun güç ve dönüş yolu, güvenli ayırma, konektör anahtarlama/polarite, kilit ve enerji interlock'u, CAN transceiver/fiziksel katman, gerekli yüksek bant genişliği bağlantısı ve EMI. Exact voltaj/akım/pinout/konektör bu metinle seçilmez. **İlk sürüm hot-swap değildir:** araç durdurulup güvenli şekilde enerjiden ayrılır, sonra modül değiştirilir. Fiziksel E-stop ve ana kontaktör yolu ROS/Jetson/modül MCU'sundan bağımsız kalır.

## Tanıma ve veri taşıma

Gelişmiş modülde ESP32 sınıfı MCU + uygun CAN transceiver **adaydır**; basit modülde kimlik EEPROM'u da araştırılabilir. Ekipte bazı ESP32 parçalarının reported-present olması, modül MCU'sunun atanmış/bağlanmış olduğu anlamına gelmez. CAN kimlik, heartbeat, health/fault ve küçük kontrol verisi içindir. GPR/ham kamera/yoğun bulut gibi büyük veri için ayrı Ethernet/USB benzeri hat değerlendirilir. CAN bitrate, ID, mesaj biçimi, elektrik seviyesi ve güvenlik davranışı TBD; sürücü veya ROS topic adı dondurulmadı.

Önerilen tanım alanları: `module_id`, `module_type`, `hardware_revision`, `firmware_version`, `serial_number`, `capabilities`, `required_power`, `sensor_interfaces`, `module_health`, `calibration_version`, `connection_status`, `lock_status`. Bütün alanlar ilk protokol ADR'sinde sürümlenir ve negatif/yanlış kimlik/replay testleriyle doğrulanır. Kimlik tek başına güvenli kullanım kanıtı değildir.

Önceki standart taslağındaki `status`, `health`, `power_state`, `data_interface` adları kaybolmuş karar değildir; yeni modül protokolü tasarlanırken `module_health`/`connection_status` ile anlam eşlemesi ayrıca yapılır. CAN öncelikli adaydır; Ethernet yüksek bant genişliği için, UART servis/cihaz içi veya alternatif bağlantı olarak araştırılabilir. Bunların hiçbiri şimdiden fiziksel konektör seçimi değildir. Ön, arka, üst, alt ve yan montaj olasılıkları tarihsel genel modül fikirleridir; bu ürünün ilk değiştirilebilir arayüz hedefi **ön** bölgedir. Taşıma kapasitesi, titreşim dayanımı, maksimum akım, voltaj, koruma ve acil kapatma değerleri TBD kalır.

## Modül yaşam döngüsü ve Nav2 profili

```text
absent -> detected -> mechanically_locked -> electrically_healthy
-> data_and_calibration_valid -> profile_ready -> mission_enabled
              herhangi bir kayıp -> module_fault -> mission_disabled/safe_stop
```

Oğuzhan'ın Rover Core katmanı modül profiline göre yalnız **doğrulanmış** footprint, hız ve görev yeteneğini etkinleştirir. Yeni footprint/CoG/kinematik varsayımı sessizce Nav2'ye geçirilmez; geçişte araç durur, aktif görev uygun duruma alınır, costmap/footprint ve planner yeniden doğrulanır, sonra görev tekrar izinlenir. Modül yokluğu base rover güvenli sürüşünü bozmaz. Takılı modülün ayrılması, kilit/veri/health kaybı veya uygunsuz kalibrasyon ilgili görevi iptal/güvenli bekleme durumuna alır. Motor kontrol yetkisi modül MCU'suna veya LLM'e geçmez.

TURAN Ground takılı modülü, lock/health/kalibrasyon ve izinli görevleri ayrı gösterir. Zemin araştırma görevi modül yokken disabled görünür. Bu durumlar henüz mevcut MQTT şemasında yoktur; Fake/Gazebo/Physical parity, yeni ADR + canonical ROS/MQTT schema ve testlerle geliştirilecektir. Şimdiki Fake/Gazebo sentetik dedektör, **modül varlığı kanıtı değil** fixture'dır.

## İlk modül ve gelecek örnekler

İlk hedef [ground_scan.md](ground_scan.md) içindeki zemin araştırma modülüdür. Fiziksel EMI/GPR adaylarının model/protokol/performansı yoktur; mevcut tek logical detector contract korunur. Robot kol [robot_arm_sample.md](robot_arm_sample.md) içinde future concept'tir; current SDP/demo kapsamına alınmaz. Önceki aerial/beach-cleaner/cargo vb. capability notları [future_modules.md](future_modules.md) tarihsel/araştırma seçenekleridir, aktif interface değildir.

Eski capability örnekleri `aerial_scouting`, `beach_cleaning`, `ground_scan`, `sample_collection`, `thermal_observation`, `cargo_transport` olarak korunur; yalnız `ground_scan` mevcut mantıksal survey gereksinimiyle ilişkilidir, fiziksel modül protokolünde bu değerlerin hiçbiri frozen değildir.

## Kabul için eksikler

Revisioned mekanik arayüz/CAD, modül güç ve konektör şeması, CAN veya alternatif kimlik protokolü, module-state ROS/MQTT sözleşmesi, sim plug/unplug fixture'ı, geçersiz kimlik/lock/fault senaryosu, değişen footprint'in Nav2 güvenli kabulü, GCS disable/enable testi ve gerçek donanım için Nisa/Ahmet/Oğuzhan ortak bench tutanağı gerekir.

# Power Architecture

Status: OWNER_ASSIGNED / Nisa Koyak; partial physical platform reported present on 2026-10-25, exact electrical identity/values and acceptance still incomplete.

Mevcut batarya, motorlar/sürücüler, Jetson Orin NX ve RC sistemi yalnız reported-present/unverified'dır. Bu dosya hedef topolojiyi tanımlar; kesin voltaj, akım, fuse rating, wire gauge, connector/pinout veya contactor rating yazılmaz.

## Ele Alınacak Başlıklar

TURAN çıkarılabilir modül için [modül standardı](../09_modules/module_standard.md) geçerlidir: ayrı sigortalı güç kolu, durdurulmuş/enerjisiz değişim, mekanik kilit algısı ve uygun interlock; CAN/kimlik veya yüksek bant genişliği hattı güçten ayrılır. Modül MCU'su ana E-stop/kontaktör yetkisini devralmaz. Exact güç/konnektör/protokol ancak BOM ve Nisa'nın şemasıyla dondurulur.

- Ana batarya.
- Service disconnect ve ana güç dağıtım hattı.
- Jetson için regüle güç.
- Sensörler için regüle güç.
- Motor sürücüler için güç hattı.
- Modüller için power out standardı.
- Bataryaya yakın ana sigorta ve koordineli/etiketli branch sigortalar.
- Dışarıdan metal/keyed operator switch ile kumanda edilen ana kontaktör.
- E-stop.
- Tankı açmadan kullanılan korumalı dış şarj portu, charger/BMS uyumu ve charge/drive interlock.
- Ters polarite ve aşırı akım koruması.
- EMI ve kablo güzergahı.

## E-stop Prensibi

E-stop sadece yazılımsal olmamalıdır. Motor güç hattını güvenli şekilde kesebilecek fiziksel bir çözüm değerlendirilmelidir.

## Key Switch ve Kontaktör

- Key switch operator master request'tir; full traction current'ı doğrudan taşıdığı varsayılmaz.
- Ana kontaktör selected battery/motor-driver/inrush koşullarına göre continuous, make/break ve coil ratings ile seçilir.
- Coil suppression, auxiliary contact feedback, precharge/anti-spark ihtiyacı ve fail state exact donanım üzerinden incelenir.
- Key-off, E-stop ve maintenance/service disconnect ayrı fonksiyonlardır; şemada ve testlerde ayrı kabul edilir.

## Fuse/Protection Hierarchy

- Ana fuse kabul edilen yerleşimde batarya kaynağına yakın koruma sağlar.
- Traction, compute, sensors/radio ve auxiliary dalları yük/iletken/connector fault rating'e göre ayrı korunur.
- Coordination; continuous, peak, stall, inrush, ambient/thermal, wire ampacity ve interrupt rating evidence ister.
- Fuse erişimi kapsamlı gövde sökümü gerektirmemeli; live-part teması engellenir ve dallar etiketlenir.

## External Charge Architecture

- Charge port dışarıdan erişilir, polarize/keyed, kapaklı, strain-relieved ve accidental short'a karşı korunur.
- Charger; battery chemistry/series/charge current ve BMS ile exact uyumlu olmalıdır.
- Şarj sırasında propulsion electrically disabled olur; yöntem schematic ve bench test ile doğrulanır.
- Port, contactor ve BMS ilişkisi TBD'dir; bilinmeyen battery node'una varsayımla bağlanmaz.
- Ground Station/ROS charge status gösterebilir, fakat software state fiziksel interlock yerine geçmez.

## External Service Panel

Nisa electrical layout/clearance'ı; Ahmet/Sümeyye Sultan Çetinkaya panel/cutout/enclosure/retention/sealing'i owns eder. Panel minimum key switch, E-stop ve charge port erişimi sağlar. Ek indicator/service connector varsa anlamı, voltage domain'i ve protection'ı schematic revision'da gösterilir.

Kesin voltaj/current/fuse/wire/connector değerleri Nisa Koyak accepted motor, driver, battery and compute evidence'ını incelemeden ve kontrollü test planı oluşturmadan frozen olamaz. Mekanik ekip gerekli envelope/cooling/cable-route alanını `TBD` rezerv olarak tutar; AI veya mekanik ekip elektrik güvenliği değerleri uydurmaz.

Ground-detector power rail, isolation, grounding/shielding, connector/harness, motor/DC-DC/radio EMI interaction and any multi-head cross-talk remain `TBD` until exact detector evidence. Simulation can represent health/fault states but cannot certify electrical compatibility or detector performance.

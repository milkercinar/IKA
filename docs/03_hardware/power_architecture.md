# Power Architecture

Status: OWNER_ASSIGNED / Nisa Koyak; no project hardware or exact electrical values as of 2026-10-16.

Bu dosya güç dağıtımı ve elektrik güvenliği kararlarını toplamak için hazırlanmıştır. Henüz kesin voltaj, akım, sigorta veya konektör değeri yazılmamıştır.

## Ele Alınacak Başlıklar

- Ana batarya.
- Ana güç dağıtım hattı.
- Jetson için regüle güç.
- Sensörler için regüle güç.
- Motor sürücüler için güç hattı.
- Modüller için power out standardı.
- Sigorta.
- Kontaktör.
- E-stop.
- Ters polarite ve aşırı akım koruması.
- EMI ve kablo güzergahı.

## E-stop Prensibi

E-stop sadece yazılımsal olmamalıdır. Motor güç hattını güvenli şekilde kesebilecek fiziksel bir çözüm değerlendirilmelidir.

Kesin voltaj/current/fuse/wire/connector değerleri Nisa Koyak accepted motor, driver, battery and compute evidence'ını incelemeden ve kontrollü test planı oluşturmadan frozen olamaz. Mekanik ekip gerekli envelope/cooling/cable-route alanını `TBD` rezerv olarak tutar; AI veya mekanik ekip elektrik güvenliği değerleri uydurmaz.

Ground-detector power rail, isolation, grounding/shielding, connector/harness, motor/DC-DC/radio EMI interaction and any multi-head cross-talk remain `TBD` until exact detector evidence. Simulation can represent health/fault states but cannot certify electrical compatibility or detector performance.

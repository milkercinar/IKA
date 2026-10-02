# Module Standard

## Status

LEGACY/INACTIVE. Future Drone Dock work must review and establish any module interface through an ADR.

## Ana Prensip

Modüller rover açısından `capability` olarak görülmelidir. Rover, hangi modülün takılı olduğunu ve hangi yetenekleri sağladığını yazılımsal olarak anlayabilmelidir.

## Interface Katmanları

### 1. Mekanik Interface

- Bağlantı bölgesi: ön, arka, üst, alt, yan.
- Montaj noktaları.
- Taşıma kapasitesi: TBD.
- Titreşim dayanımı: TBD.
- Sök/tak yaklaşımı: TBD.

### 2. Güç Interface'i

- Besleme voltajı: TBD.
- Maksimum akım: TBD.
- Sigorta/koruma: TBD.
- Acil kapatma davranışı: TBD.

### 3. Veri Interface'i

Değerlendirilecek hatlar:

- CAN.
- Ethernet.
- UART.

Kesin seçim modül tiplerine göre yapılacaktır.

### 4. Yazılım / Kimlik Interface'i

Her modül şu bilgileri bildirmelidir:

- `module_id`
- `module_type`
- `capabilities`
- `status`
- `health`
- `power_state`
- `data_interface`

## Capability Örnekleri

- `aerial_scouting`
- `beach_cleaning`
- `ground_scan`
- `sample_collection`
- `thermal_observation`
- `cargo_transport`

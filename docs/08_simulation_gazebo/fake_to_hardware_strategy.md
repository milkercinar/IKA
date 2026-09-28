# Fake to Hardware Strategy

## Aşamalar

### 1. Fake Data

Ground Station ve backend gerçek rover olmadan geliştirilir.

### 2. Gazebo

Otonomi, AI ve Ground Station aynı simülasyon ortamına bağlanır.

### 3. Recorded / Bench Test

Kayıtlı sensör verileri veya masaüstü donanım testleri kullanılır.

### 4. Real Rover

Gerçek sensör ve motor kontrol entegrasyonu yapılır.

## Korunacak Interface'ler

- Mission command.
- Telemetry.
- AI event.
- System status.
- Video stream endpoint.


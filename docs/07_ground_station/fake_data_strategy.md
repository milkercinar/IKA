# Fake Data Strategy

## Amaç

Gerçek rover hazır olmadan Ground Station geliştirmesini başlatmak.

## Fake Data Kaynakları

- Simüle GPS/konum.
- Simüle batarya.
- Simüle hız.
- Simüle görev durumu.
- Simüle AI detection.
- Simüle system health.

## Prensip

Fake data formatı, gerçek rover'dan gelecek MQTT/JSON formatına olabildiğince yakın olmalıdır. Böylece gerçek donanıma geçişte UI ve backend yeniden yazılmaz.


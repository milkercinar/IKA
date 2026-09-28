# Gazebo AI Testing

## Amaç

AI pipeline'ın gerçek kamera gelmeden test edilebilmesi.

## Yöntem

- Gazebo sanal kamera.
- Simüle sahne ve nesneler.
- Kayıtlı görüntü replay.
- Fake detection publisher.

## Test Seviyeleri

1. Fake detection mesajları Ground Station'da görünüyor mu?
2. Sanal kamera görüntüsü modele giriyor mu?
3. Model output'u ROS2 topic'e basılıyor mu?
4. Gateway AI event'lerini MQTT'ye taşıyor mu?
5. Ground Station haritada/logda gösteriyor mu?


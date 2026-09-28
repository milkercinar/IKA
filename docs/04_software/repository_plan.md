# Repository Plan

Status: Draft

Bu klasör şu anda dokümantasyon ve AI context alanıdır. Kod tabanı oluşturulduğunda aşağıdaki yapı değerlendirilebilir.

## Mevcut Teknik Bölüm Alanları

Kod tabanı oluşmadan önce ve prototip geliştirme sırasında ekipler `workspaces/rover_core/`, `workspaces/ai_perception/` ve `workspaces/ground_station/` altında ilerler. Bu alanlar bölüm deneyi, not, geçici config, görev durumu ve teslim kayıtları içindir.

Kararlı ve ortak kullanıma hazır çıktı; ilgili interface gözden geçirildikten sonra aşağıdaki ortak ürün klasörlerine alınır. Bölüm çalışma alanları nihai ürün mimarisinin yerine geçmez; çakışmasız geliştirme ve izlenebilirlik sağlar.

## Muhtemel Repo Ayrımı

Tek repo ile başlanabilir:

```text
ika/
  ros2_ws/
  ground_station/
  simulation/
  ai/
  interfaces/
  docs/
  workspaces/
```

Alternatif olarak büyüdükçe ayrılabilir:

- `ika-rover`
- `ika-ground-station`
- `ika-simulation`
- `ika-ai`
- `ika-docs`

## Karar Kriterleri

Tek repo avantajları:

- Başlangıçta daha kolay koordinasyon.
- Interface dosyaları tek yerde kalır.
- Simülasyon ve Ground Station birlikte test edilir.

Ayrı repo avantajları:

- Ekiplerin bağımsız çalışması kolaylaşır.
- CI/CD ve dağıtım farklılaşabilir.

Kesin karar: TBD / Need decision.

## Entegrasyon Kuralı

- Yeni fikir ve deney önce sorumlu teknik bölümün alanında geliştirilebilir.
- Ortak klasöre geçecek dosyanın interface'i ve sahibi belirlenir.
- Aynı ortak dosyada tek aktif görev sahibi bulunur.
- Entegrasyon sonrası bölüm prototipinin durumu iş günlüğünde belirtilir; sessizce ikinci bir doğru kaynak bırakılmaz.
- Büyük binary CAD/model dosyaları eşzamanlı düzenlenmez; kaynak dosya sahibi ve dışa aktarılan sürüm kaydedilir.

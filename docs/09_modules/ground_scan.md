# Zemin / Tehlikeli Nesne Tarama Modülü

## Status

CURRENT CORE CONCEPT — mine-aware bounded-area survey. This file is a short module pointer; canonical scope is [MINE_AWARE_AREA_SURVEY.md](../00_overview/MINE_AWARE_AREA_SURVEY.md), interfaces are in [ROVER_COMMUNICATION_INTERFACE_V1.md](../10_interfaces_protocols/ROVER_COMMUNICATION_INTERFACE_V1.md), and safety rules are [MINE_AWARE_SURVEY_SAFETY.md](../16_safety/MINE_AWARE_SURVEY_SAFETY.md).

2026-11-04 ayrımı: `SurveyArea` ve tek mantıksal ground-detector verisi **mevcut core yazılım sözleşmesi**; takılıp çıkarılabilir **fiziksel zemin araştırma modülü ilk ürün hedefi**dir. Bugünkü sentetik Gazebo/Fake dedektör modül kimliği, kilidi veya gerçek sensör kanıtı değildir. [Modül standardı](module_standard.md) gelecekteki güç/veri/tanıma ve görev izinlerini tanımlar. Modül yok veya arızalıysa fiziksel zemin taraması açılmaz; temel platform navigasyonu modülsüz çalışır.

## Tanım

Tek mantıksal ön başlıkla başlayarak seçilmiş local-map polygon içinde zemin/anomali tarama, 3B mapping, suspected-hazard işaretleme, coverage ve kaçınma rotası üretmeyi amaçlar.

Fiziksel detector/head count/model yoktur ve TBD'dir. Bir sinyal mayın doğrulaması değildir; no-indication veya rover geçişi güvenli/temiz alan kanıtı değildir.

## Güvenlik Sınırı

Gerçek tehlikeli nesne veya mayın operasyonları yalnızca yetkili uzmanlar ve izinli test ortamlarında ele alınabilir. Proje prototipinde:

- İnert hedefler.
- Simülasyon.
- Güvenli eğitim nesneleri.
- Yetkili saha prosedürleri.

dışına çıkılmamalıdır.

## Açık Kararlar

- Sensör tipi/modeli/protokolü: TBD.
- Fiziksel başlık sayısı ve tarama genişliği: TBD; öncelik evidence-passing tek başlık.
- Montaj yüksekliği/geometrisi: TBD; simülasyonda `ground_detector_link` placeholder.
- 3D SLAM implementation: TBD; 3D output core.
- Normalized reading/anomaly/survey event formatı: ROS 1.2'de eklendi, güncel ROS 1.4.0 ve MQTT registry 1.1.0 içinde değişmeden frozen.

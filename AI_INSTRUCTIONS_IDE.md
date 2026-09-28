# AI_INSTRUCTIONS_IDE.md

AI IDE için başlangıç kılavuzu.

Proje bağlamı:

- İKA, ROS2 tabanlı modüler otonom rover platformudur.
- Gazebo ortak test ortamıdır.
- Ground Station fake data ve Gazebo ile geliştirilecek, sonra gerçek rover gateway'e bağlanacaktır.
- Modüller rover açısından `capability` olarak ele alınmalıdır.

Önce oku:

1. [AI_CONTEXT.md](AI_CONTEXT.md)
2. [AI_AGENT_GUIDE.md](AI_AGENT_GUIDE.md)
3. [PROJECT_STATUS.md](PROJECT_STATUS.md)
4. [workspaces/README.md](workspaces/README.md)
5. Görevin teknik bölümündeki durum, aktif görev ve devir kayıtları.
6. [docs/13_roadmap/roadmap.md](docs/13_roadmap/roadmap.md)

Her görev başında teknik bölüm alanında aktif görev kaydı aç ve insan görev sahibini yaz; anlamlı ilerlemeleri kaydet; görev sonunda durum, iş günlüğü ve devir dosyalarını güncelle. Ortak dosyalarda çalışmadan önce diğer aktif görevleri kontrol et.

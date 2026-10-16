# Field Test Plan

Status: BLOCKED_UNTIL_PHYSICAL_HARDWARE_AND_ELECTRICAL_OWNER

2026-10-16 itibarıyla fiziksel rover donanımı yoktur. Elektrik/Elektronik sorumlusu Nisa Koyak'tır; aşağıdaki sıra gelecekteki kabul akışıdır ve şu anda yapılmış veya çalıştırılabilir testler değildir.

## Güvenlik Önceliği

Saha testlerinde düşük hız, açık acil durdurma yöntemi ve güvenli çevre şartları sağlanmalıdır.

## Aşamalar

1. Sabit platform güç testi.
2. Motor düşük hız bench testi.
3. Manuel sürüş testi: yetkili teleop kaynağı `/cmd_vel_teleop` -> `twist_mux` -> velocity smoother -> Collision Monitor -> final `/cmd_vel` güvenlik zincirinden geçmelidir.
4. LiDAR kesinti testi: Humble Collision Monitor'a tek başına güvenilmez; `rover_vehicle` freshness interlock nonzero private actuation'ı fail-safe stop durumuna getirmelidir.
4. Sensör veri kaydı.
5. Localization testi.
6. Basit waypoint testi.
7. Obstacle avoidance testi.
8. Ground Station ile görev testi.
9. AI detection saha testi.

## Test Öncesi Kontrol

- Batarya güvenli mi?
- E-stop çalışıyor mu?
- Kablo ve konektörler sabit mi?
- Rover çevresi güvenli mi?
- Operatör ve gözlemci rolleri belli mi?
- Log kaydı açık mı?
- Kullanılan exact BOM, CAD ve as-built revizyonları kaydedildi mi?
- Elektrik/elektronik sorumlusu test planını ve enerji verme kontrol listesini onayladı mı?
- Manuel ve otonom komutların aynı final safety chain'den geçtiği doğrulandı mı?

Yazılımsal stop fiziksel E-stop'un yerine geçmez. Motor sürücünün private output/protocol adı, exact sürücü seçilene kadar TBD kalır ve public ROS contract'a eklenmez.

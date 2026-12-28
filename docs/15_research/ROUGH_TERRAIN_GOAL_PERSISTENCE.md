# Eğimli arazide hedefe ısrar: kaynak taraması ve TURAN BARS için yöntem

Durum: 2026-12-03 araştırma + uygulama (ekip, Oğuzhan Elmas'ın isteği).

İstek: "normalde tankın çıkabileceği bir eğim seviyesi 25. Ayrıca başka yol bulamaması ve olduğu yerde kalması çok garip ... Bence bununla alakalı internette yapılmış örnekler ve kütüphanelere bak önce. Sonra bu sistemi güncelle ... bu kadar çabuk pes edemez".

Uygulanan dilimler:

- EXP_TERRAIN_005: 25° tırmanma sınırı ve yan yamaç bandı.
- EXP_NAV_002: en yakın ulaşılabilir noktaya ısrar ve gerekçeli bitiş.
- ADR 2026-12-03 "Navigasyon başarısızlık nedenleri".

## 1. Sorun (2026-12-03 demo)

Yer istasyonundan verilen hedef (20.9, 2.9), `rough_terrain` dünyasının 25° rampasının üstündeydi.

- Haritada 18°'nin üstü geçilmezdi (`max_slope_deg`).
- Nav2 `GridBased` (NavFn, tolerans 0.5 m) yol bulamadı. Kurtarma turu sırasıyla haritayı temizledi, 90° döndü, bekledi, geri gitti; 6 denemeden sonra vazgeçti.
- Araç başladığı yerde kaldı, yer istasyonu yalnız `NAV2_ABORTED` gösterdi.

Dünya notu: eğim şeritleri birbirinden ayrı. Her biri 1 m yüksek, 3 m'lik bir platforma çıkıp aynı açıyla iniyor. 25° platformuna başka yoldan çıkılmıyor. Bu hedefte "etrafından dolaşma" seçeneği yoktu; asıl engel eğim sınırıydı.

## 2. Kaynaklarda ne yapılıyor

### 2.1 Eğim sınırı: yöne bağlı

- **Askeri paletli araç şartnameleri** boyuna (tırmanma) ve yan eğimi ayrı sınırlar.
  - MIL-H-62185: %60 boyuna eğim (~31°) ileri/geri, %40 yan eğimde (~22°) sürekli çalışma.
  - MIL-T-46780D: %60 tırmanma, %20 yan eğim (~11°).
  - TOP 2-2-610: eğim ve yan eğim test yöntemi [1][2][3].
- **Yalnız "en büyük eğim" sınırı yetersiz.** 2.5D yükseklik haritasında yalnız en büyük eğimle işaretleme, eğimin hareket yönüne izdüşümünü görmez. Yön bilgili denetim, pitch ve roll sınırını ayrı uygular. Roll sınırı konmayınca simde devrilme görüldü [4].
- **T-Hybrid A\*** (2.5D harita): aracın yönelimi gidiş yönüne göre hesaplanır. Yokuş yukarı ve aşağı için ayrı sınırlar kullanılır [5].
- **DGT-Map:** yöne bağlı maliyet haritası, Hybrid A\* + Nav2 MPPI. Dik ama geçilebilir yokuş bir yönde geçilir, öbür yönde geçilmez [6].
- **Nav2 Humble'da hazır yöne bağlı eğim katmanı yok.** Smac Hybrid-A\* maliyet farkındadır (`cost_penalty`), ama maliyet hücre başına tek sayıdır [7][8].
- **Hazır kütüphaneler:**
  - `elevation_mapping_cupy` (ETH; ROS 1 ağırlıklı) ve `traversability_estimation` (grid_map; eğim, pürüz ve basamak süzgeçleri) [9][10];
  - 2.5D yükseklikten eğim ve pürüz maliyeti üretip Nav2 doluluk ızgarasına koyan çalışmalar [11][12].
  - Bizim `map_projection` aynı deseni zaten uyguluyor: eğim, pürüz, basamak ve gölge → `/mapping/traversability`.

### 2.2 Planlayıcı düşünce: ısrar

- **Nav2'nin hazır ağaçları** planlayıcı düşünce yalnız haritayı temizleyip yeniden dener. Kurtarma turu temizle, dön, bekle ve geri git adımlarından oluşur; 6 denemeden sonra çağırana "başarısız" döner [13][14].
  - Belgeler "başka bir algoritma denemek" gibi bağlama özel kurtarmaların eklenebileceğini söyler [15].
  - Hazır bir "en yakın ulaşılabilir hedef" düğümü yok. Yaygın çözüm, ağaca geri dönüş dalı eklemek [13].
- **Humble NavFn:** hedef ulaşılamazsa tolerans karesi içinde potansiyeli tanımlı (yani robottan ulaşılabilir) ve hedefe en yakın hücreyi seçip oraya planlar [16]. Smac'ta karşılığı `tolerance` [7].
- **Keşif (frontier) yaklaşımları:**
  - `explore_lite` / m-explore-ros2 [17] ve `frontier_exploration_ros2` [18], bilinenle bilinmeyenin sınırına gidip haritayı büyütür.
  - Planlayıcı düşen sınırları kara listeye alır, bu da ulaşılabilir alanlardan erken vazgeçmeye yol açar [19].
  - Bizde bilinmeyen hücreler zaten planlanabilir (`allow_unknown: true`). Görülmemiş bir yoldan geçmek planda kendiliğinden var; araç gördükçe yeniden planlar.

## 3. TURAN BARS için seçilen yöntem

| Konu | Seçim | Neden |
|---|---|---|
| Tırmanma sınırı | Geçilmez eğim 27°: 25° (sahibin tasarım değeri) + 2° tahmin payı | Sahip 25°'yi istiyor. Sim paleti 30°'ye kadar tırmandı (EXP_TERRAIN_001). Harita tahmini sınırda ~1° oynuyor. |
| Yan eğim | 18–27° geçilebilir ama en yüksek maliyet (99), çevresinde hale | 2.5D ızgara yön bilmez. Yan yamaçta dönüşte kayma görüldü (EXP_TERRAIN_004, 18–19°). Bu bantla planlayıcı dik zemine yalnız başka yol yoksa girer: rampadan dümdüz çıkar, yamaç boyunca gitmez. |
| Israr | Ağaçta `GridBased` → olmazsa `GridBasedApproach` (NavFn 5 m): en yakın ulaşılabilir nokta. Ardından `GoalReached` | Hazır Nav2 parçalarıyla; yeni C++ eklentisi yok. Tarama ağacı değişmez (geniş tolerans taramayı bozmuştu, ADR 2026-11-29 madde 5). Araç olabildiğince yaklaşıp hedefe yakından bakar; her saniye önce asıl hedef denenir. |
| Dürüst bitiş | Yaklaşmak başarı değil; 6 denemeden sonra `ABORTED` ve sebep kodu | Operatör yanlış "başarılı" görmemeli. Yer istasyonu nedenini göstermeli. |
| Sebep | Ağ geçidi, Nav2 vazgeçince hedefteki `/mapping/traversability` değerine ve araç mesafesine bakar | Humble `NavigateToPose` sonucunda hata kodu yok (Iron'da geldi). Şema değişmez: `error_code` serbest metin. |

Bilerek yapılmayanlar (ileride):

- **Yöne bağlı maliyet haritası / Hybrid-A\*:** Smac Hybrid veya Lattice ile yön bilgili eğim, ancak özel bir maliyet eleştirmeni ya da katmanla olur. Araştırma düzeyinde; R18 sonrası aday.
- **Ayrı keşif düğümü:** bilinmeyen zaten planlanabilir. Asıl eksik, 60 m'lik sabit harita ızgarası; dışındaki hedef `GOAL_OUTSIDE_MAP` ile bildirilir. Kayan ızgara ayrı iş.
- **Devrilme bekçisinde ayrı roll/pitch sınırı:** bekçi bugün max(|roll|, |pitch|) ile 20°'de yavaşlatır, 28°'de durdurur. Yan eğim için ayrı ve daha sıkı roll sınırı mantıklı, ama gerçek değer araç verisi ister (yer tutucu uydurulmaz).

Hiçbir değer tankta ölçülmedi. 25° sahibin tasarım değeri, 18° ve 2° sim kanıtından gelen yer tutucular. "Geçilebilir" yalnız seyir maliyetidir: tarama, güvenlik ya da "mayınsız" beyanı değildir.

## 4. Kaynaklar

1. MIL-H-62185 (gradeability / side slope), https://mil-spec.tpub.com/MIL-H/MIL-H-62185/MIL-H-6218500008.htm
2. MIL-T-46780D, https://mil-spec.tpub.com/MIL-T/MIL-T-46780D/MIL-T-46780D00018.htm
3. TOP 2-2-610 Gradeability and Side Slope Performance (2009), https://everyspec.com/ARMY/Test-Operations-Procedure/TOP-2-2-610_03DEC2009_52546/
4. Yön bilgili pitch/roll sınırlı planlama (2.5D harita), Intelligent Service Robotics 2026, https://link.springer.com/article/10.1007/s11370-026-00696-4
5. Hybrid Map-Based Path Planning for Robot Navigation in Unstructured Environments (T-Hybrid A\*), https://arxiv.org/pdf/2303.05304
6. DGT-Map: Directional Global Traversability Mapping, https://arxiv.org/pdf/2609.30461
7. Nav2 Smac Hybrid-A\* yapılandırması, https://navigation.ros.org/configuration/packages/smac/configuring-smac-hybrid.html
8. Cost-Aware Kinematically Feasible Planning (Smac), https://arxiv.org/abs/2401.13078
9. elevation_mapping_cupy, https://github.com/swiss-mile/elevation_mapping_cupy ; Elevation Mapping for Locomotion and Navigation using GPU, https://arxiv.org/pdf/2204.12876
10. traversability_estimation (grid_map süzgeçleri), https://github.com/leggedrobotics/traversability_estimation
11. 2.5D Mapping, Pathfinding and Path Following in Uneven Terrain, https://arxiv.org/pdf/2209.07252
12. Localization and Offline Mapping of High-Voltage Substations in Rough Terrain, https://arxiv.org/pdf/2403.19875
13. Nav2 Navigate To Pose ağacı, https://docs.nav2.org/behavior_trees/trees/nav_to_pose_recovery.html
14. Nav2 ayrıntılı davranış ağacı açıklaması, https://docs.nav2.org/behavior_trees/overview/detailed_behavior_tree_walkthrough.html
15. Nav2 Navigate Through Poses ağacı, https://docs.nav2.org/behavior_trees/trees/nav_through_poses_recovery.html
16. Nav2 Humble `nav2_navfn_planner/src/navfn_planner.cpp` (`makePlan`, tolerans araması), https://github.com/ros-navigation/navigation2/blob/humble/nav2_navfn_planner/src/navfn_planner.cpp
17. explore_lite, https://index.ros.org/p/explore_lite/
18. frontier_exploration_ros2, https://discourse.openrobotics.org/t/frontier-exploration-ros2-modern-autonomous-exploration-system-for-ros-2/57222
19. Frontier exploration proje raporu (kara liste sorunu), https://pricolon.github.io/mobile-robotics-frontier-exploration/report/report.pdf

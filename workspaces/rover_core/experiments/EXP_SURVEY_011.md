# EXP_SURVEY_011 — tanı: tarama ara geçişte hücreleri "dedektör menzili dışı" sayıp bırakıyor mu (yalnız tanı)

Ön kayıt: 2026-12-15 17:43 (veriden önce). Yapan: Oğuzhan Elmas; insan sahibi: Oğuzhan Elmas. `SIMULATION_ONLY`.

## Soru

NAT_025'in (`032f531`) B aşamasında `test_sim_survey` direk ve küçük kutu senaryolarında düştü: erişilebilir alan 3,92 / 3,24 m² (önceki koşular 5,5–6,7), 1. delik geçişinde erişilemez hücre 99 / 115 (v0.6: 50 / 86). Görev sonu haritası bozuk değil (EXP_TERRAIN_NAT_025 "Ek inceleme"). İki açıklama var:

1. İkinci derece yüzey, harita oluşurken geçici sahte engel üretiyor; tarama bu anda hücreleri erişilemez sayıyor.
2. Adaydan bağımsız tarama değişkenliği (aynı küçülme `diag020` 3. koşuda aday olmadan görüldü).

## Yöntem

- `test_sim_survey` ×3 `032f531` (aday) ve ×3 `ed13e2a` (adayın tabanı, düzlem). Her koşuda `SURVEY_DEBUG_DIR` açık: her delik geçişinde tarama ızgarası, erişilemez hücreler ve ölümcül harita dökülür.
- Betik: `~/ika_r18_runs/surv011/run.sh`; kuyruk `~/ika_r18_runs/v06/chain7.sh` (`chain6` bitince, NAT_024'ten sonra).
- Ortam: `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo.

## Ölçülecekler (bilgi; benimseme kararı yok)

- Direk ve küçük kutu: erişilebilir alan, 1./2. geçiş erişilemez hücre sayısı, açık bilinmeyen hücre (testin ölçüsü).
- Erişilemez hücrelerin çevresinde (1,2 m) geçiş anındaki ölümcül hücre sayısı ve görev sonu haritasıyla farkı.
- Okuma kuralı: açıklama 1 için aday koşularında geçiş anı ölümcül hücre fazlası tabandan belirgin (≥ 2 kat) ve görev sonunda kaybolmalı. İkisi benzerse açıklama 2 kabul edilir ve tarama tarafında ayrı bir düzeltme deneyi açılır.

## Karar

Bu deney kod almaz, eşik değiştirmez. Sonuç yalnız bir sonraki aday deneyinin (zemin ya da tarama) tasarımını yönlendirir.

## Sonuç (2026-12-16 08:35)

**Koşu:** 06:05–08:32, `~/ika_r18_runs/surv011/` (günlük `run.log`, analiz `tools/analyse.py`).

| Koşu | `032f531` (ikinci derece yüzey) | `ed13e2a` (düzlem, taban) |
|---|---|---|
| 1 | düştü: küçük kutu açık bilinmeyen 0.36 m² (sınır ~0.06) | düştü: küçük kutu `partial` |
| 2 | düştü: küçük kutu 0.28 m² | düştü: büyük kutu 0.12 ≠ 0 |
| 3 | düştü: küçük kutu 0.32 m² | geçti |

**Küçük kutu:**

| | Aday | Taban |
|---|---|---|
| Erişilebilir alan | 3.20 / 3.08 / 3.24 m² | 5.24 / 6.08 / 6.08 m² |
| Açık bilinmeyen hücre | 9 / 7 / 8 | 0 / 0 / 0 |
| 1. geçiş erişilemez | 112 / 115 / 107 | 82 / 80 / 80 |
| Erişilemez hücrelerin 1.2 m çevresinde ölümcül (geçiş anı / görev sonu) | 119–132 / 123–132 | 101–109 / 101–116 |

- Direk ve büyük kutu iki sürümde benzer (direk erişilebilir alanı aday 5.9–6.3, taban 6.3–6.7 m²).

**Ön kayıtlı okuma kuralına göre:**
- Açıklama 1 desteklenmedi. Geçiş anındaki ölümcül fazlası yalnız ~1.15 kat (eşik ≥ 2 kat), görev sonunda da kaybolmuyor.
- Kural "ikisi benzerse açıklama 2" diyor. Ama veri açıklama 2'yi de çürütüyor: küçük kutu daralması adayda 3/3, tabanda 0/3. Bu adaydan bağımsız bir değişkenlik değil.
- **Okuma: üçüncü bir açıklama.** İkinci derece yüzey, küçük kutunun kuzeyinde, düz zeminde birkaç **kalıcı** tek hücrelik sahte engel üretiyor. Örnek: aday koşu 1, 2. geçiş haritası; kutunun kuzey-doğusunda (8.6, −1.6…−2.0) ve çokgen dışında (8.6–9.4, −0.4…−1.0). Kutunun arkasına giden dar kuzey geçidi bu hücrelerle kapanıyor, kutunun doğu şeridi erişilemez kalıyor. Tabanda bu hücreler yok.
- Sayıca küçük ama yeri kritik. Tarama tarafında düzeltme deneyi **açılmaz**; sorun zemin modelinde.

**Çevrimdışı ek bulgu:** yapay kutu ve direk (gürültü ve gölge dahil, 40 tohum) bu hücreleri üretmedi. Gerçek haritadaki tetikleyici ayrıntı (kutu kenarı dönüşleri, seyrek hücreler) çevrimdışı yeniden üretilemedi; `map_projection` katman dökümü bu koşularda açık değildi.

**Sonraki adım:** sahte engeli yapısı gereği eklemeyen bir birleşim. Engel bandı, düzlem (1.4 m) ile ikinci derece yüzeyden (1.8 m) **hangisi yüksekse** ondan ölçülür. Bu yüzey hiçbir yerde tabanın düzleminden aşağı inmez, yani tabanın görmediği bir sahte engel üretemez. Rampa tepesinde de ikinci derece yüzeyin kazancı korunur. Ayrı ön kayıtla sınanacak (EXP_TERRAIN_NAT_027).

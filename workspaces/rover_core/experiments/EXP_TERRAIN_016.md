# EXP_TERRAIN_016 — Hayalet engel silinsin: tarama yalnız ileri ±60°, sonsuz ışın temizler

## Deney Başlığı

Oğuzhan Elmas, 2026-12-03 akşam (gece boyunca onaysız çalışma talimatı): "tank hemen afallayıp hareket edemiyor ... çukuru da aynı şekilde."

### Kanıt (değişiklikten önce)

Hendek şeridinde aracın hendeği geçtikten hemen sonra durduğu koşular:

- EXP_TERRAIN_013 koşu 2 (x 146.74);
- EXP_TERRAIN_014 koşu 2 (x 146.70);
- EXP_TERRAIN_014 tanı koşusu (x 146.27).

Ortak nokta:

- konum doğru (en çok 0.03–0.12 m);
- harita katmanında önü serbest (tanı koşusunun katman dökümü: B güvertesi çukur gölgesine kadar 0–8 maliyet, hendek köprülü 89);
- planlayıcı ileriye yol bulamıyor; yaklaşma planlayıcısı aracı **geri** çeviriyor;
- harita kapısı "forward zeroed (mapped hazard ahead at (8.8, −0.6))": araç geriye, hendeğe dönmüş.

Mekanizma (yapılandırmadan çıkarım; bu koşularda tarama kaydı yok):

- `/sensors/lidar/scan` `base_link` düzleminde bir dilim (zemin üstü 0.15–1.0 m), gövdeyle birlikte eğilir.
- Burun ~9–10° aşağı eğilince (hendek kenarı, tepe aşımı) 0.9–1.0 m öndeki zemin dilime girer. Tanı koşusunda ön durdurma hendeğin üstünde 97 kez tetiklendi, yunuslama en çok 17°.
- Maliyet haritalarının tarama katmanı (`obstacle_max_range` 1.0) bunu engel diye işaretler.
- İşaret silinmez:
  - `inf_is_valid: false`. Tarama 360° ve LiDAR'ın kör arkası hep +inf. Sonsuz ışın silseydi arkadaki engeller silinirdi; doğrulayıcı da bunu zorunlu tutuyor.
  - Açık güvertede dilimde hiçbir şey olmadığı için öndeki ışınlar da +inf döner, işareti hiç silmez.
- Önde kalıcı bir hayalet engel bandı kalır. Planlayıcı ileriyi ulaşılamaz görür. "Afallama"nın bir biçimi.

## Değişiklik (tek değişken: tarama açısı + sonsuz ışınla silme, birlikte)

- `scan_projection.yaml` `angle_min/max`: ±180° → **±60°**.
  - Önceki hâlde 1.0 m içinde, gövde kutusunun (x 0.9) ötesinde yalnız ±26° işaretlenebiliyordu. Bu yüzden işaretlenebilen hiçbir şey kaybolmaz.
  - Kör arka bölge taramada hiç yoktur.
- `nav2_simulation.yaml` iki maliyet haritasında `obstacle_layer.scan.inf_is_valid`: false → **true**. ±60° içinde sonsuz ışın "dilimde dönüş yok" demektir ve siler.
- Doğrulayıcı `validate_ros_contract.py`: sonsuzla silmeye yalnız tarama ±90° içindeyse izin. 360° tarama yine silemez. Kural değişikliği → **Proposed ADR** gerekir; bu dal `develop`'a gitmez.
- `test_sim_mapping` test_3: kör bölge ya +inf ya taramanın dışında.
- Sözleşme (konu adı, tip, çerçeve `base_link`) değişmez.
- Taban: EXP_TERRAIN_015 adayı (`feature/ditch-posts` `90be7b9`: köprü + iniş, yaklaşma 10 m, dünya v0.11 direkler).

**Mayın kuralı:** silinen bir işaret "güvenli" demek değildir; yalnız taramanın o an engel görmediğidir.

## Hipotez ve kabul ölçütleri

Koşudan önce sabit (2026-12-04 07:43). Koşu sonrası değişmez. Test eşikleri değişmedi (test_3'ün kör bölge koşulu dışında).

1. Doğrulayıcılar 6/6 (bu dalda).
2. `test_sim_terrain_ditch` ×5: **≥ 4/5 `PASSED`**.
3. `test_sim_terrain_negative` ×3: **3/3 `PASSED`**; gövde izi çukur/hendekte 0; çukura en yakın `base_link` ≥ 1.0 m.
4. `test_sim_navigation` ×1 ve `test_sim_mapping` ×1: `PASSED` (kutudan kaçınma, kör bölge, öz-dönüş yok).
5. `test_sim_terrain_slopes` ×1: `PASSED`.
6. Bilgi amaçlı: hendek koşularında ön durdurma satırları, en büyük konum hatası, "accepting a persistent" satırları.

Sıra: 2 → 3 → 4 → 5. Ölçüt 2 tutamaz hale gelirse seri orada kesilir.

Düşerse aday benimsenmez; hangi ölçütün neden düştüğü yazılır. Geçerse bile `develop`'a ancak Oğuzhan'ın ADR onayıyla gider (doğrulayıcı kuralı değişiyor).

Süre yetmezse seri kısa kesilir, kaç koşu yapıldığı yazılır; kesik seri kabul sayılmaz.

## Ortam

- Experiment ID: EXP_TERRAIN_016
- Tarih: 2026-12-04 sabah –
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas (gece onaysız çalışma talimatı)
- Dal: `feature/scan-clear` (`feature/ditch-posts` üstüne). Yalnız yaml/test/doğrulayıcı; dünya v0.11 r12'de derli.
- Fiziksel donanım: yok.

## Sonuçlar

(koşudan sonra)

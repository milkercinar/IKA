# EXP_TERRAIN_018 — Köprü hafızası: bir kez köprülenen hendek, hâlâ boşluksa köprülü kalsın

## Deney Başlığı

Oğuzhan Elmas, 2026-12-03 akşam (gece boyunca onaysız çalışma talimatı): "çukuru da aynı şekilde ... tank hemen afallayıp hareket edemiyor."

### Kanıt (değişiklikten önce)

EXP_TERRAIN_017 adayı (`95fce4d`):

- seri `t017`: koşu 1 ve 2'de a) `SUCCEEDED` (0.22 / 0.10 m), b) dönüşte hendekte `ABORTED`;
- tanı koşusu `t017diag`: a) ve b) `SUCCEEDED`.

Dönüşte hendekte takılma; harita kapısı "forward zeroed (mapped hazard ahead at (9.2, −0.6))", "(8.7, −0.2)".

Tanı dökümü (`t017diag/layers`), hendek hücreleri (harita x 8.6–9.4):

- Araç güvertedeyken (`base_z` 0.5) hendek köprülü (89).
- Araç çukurun dibindeyken (`base_z` 0.14–0.29) köprü kalkıyor, hendek **100**. Köprü şartı "taban, aracın kendi zemininden derin" (iki kaya arası köprülenmesin diye); çukur dibinde hendek tabanı araçla aynı seviyede.
- Araç dönüşte hendeğin üstündeyken (x 9.2–9.4) köprü yine yok; yanındaki satır (y −0.6) 99–100. Gövde uçları kapatıyor, kenar ölçümleri bozuluyor.

## Değişiklik (tek değişken)

- `terrain_hazards.keep_bridges` (yeni, birim testli): bir kez köprülenen hücre, ham yüzeyi hatırlanan seviyenin `max_step_m`'den fazla altındaysa ya da hiç dönüş vermediyse köprülü kalır. Ham yüzeyi seviyeye dönen hücre zemindir; köprü sayılmaz.
- `map_projection.py`: köprüden hemen sonra uygulanır.
- `map_projection.yaml` `bridge_memory: true` (varsayılan false; kod tabanında kapalı).
- Köprü kararı (uç, iniş, derinlik şartları) değişmez; yalnız verilmiş karar unutulmaz.
- Taban: EXP_TERRAIN_017 adayı (`95fce4d`: köprü 0.6 + iniş 0.4, yaklaşma 10 m yalnız görülmüş zeminde, dünya v0.11).

**Mayın kuralı:** köprü yalnız hareket iznidir; hendek ya da çevresi hakkında "temiz/güvenli" bir beyan değildir.

## Hipotez ve kabul ölçütleri

Koşudan önce sabit (2026-12-04 08:18). Koşu sonrası değişmez. Test eşikleri değişmedi.

1. Birim testleri: `test_terrain_hazards` 33/33 (yeni test dahil), `test_lio_map_bridge` 16/16; doğrulayıcılar 6/6.
2. `test_sim_terrain_ditch` ×5: **≥ 4/5 `PASSED`**.
3. `test_sim_terrain_negative` ×3: **3/3 `PASSED`**; gövde izi çukur/hendekte 0; çukura en yakın `base_link` ≥ 1.0 m (hafıza yanlış bir köprüyü de tutabilir; bu ölçüt onu yakalar).
4. `test_sim_terrain_slopes` ×1: `PASSED`.

Sıra: 2 → 3 → 4. Ölçüt 2 tutamaz hale gelirse seri orada kesilir.

Düşerse aday benimsenmez; hangi ölçütün neden düştüğü yazılır. Geçerse bile `develop`'a Oğuzhan'ın gece ADR'si kararıyla birlikte gider (köprü ve yaklaşma değişiklikleri onunla).

Süre yetmezse seri kısa kesilir, kaç koşu yapıldığı yazılır; kesik seri kabul sayılmaz. 10:00'da sürüyorsa sürer, sonucu sonra yazılır.

## Ortam

- Experiment ID: EXP_TERRAIN_018
- Tarih: 2026-12-04 sabah –
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas (gece onaysız çalışma talimatı)
- Dal: `feature/bridge-memory` (`feature/approach-known` üstüne). Python + yaml; derleme gerekmez (symlink kurulum); dünya v0.11 r12'de derli.
- Fiziksel donanım: yok.

## Sonuçlar

(koşudan sonra)

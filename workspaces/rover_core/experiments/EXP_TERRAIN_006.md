# EXP_TERRAIN_006 — Yükseklik kaydı tutmayan taramayı haritaya yazmamak (25° iniş takılması)

## Deney Başlığı

- EXP_RELEASE_005 deneme 1: `test_sim_terrain_slopes` 8/10.
  - Koşu 7'de araç 25° platformdan doğu rampasıyla inerken "collision ahead" ile durdu; geri gitme de engellendi.
- Teşhis kayıtları (sayılmadı, `~/ika_r18_runs/descent/`):
  - **d2:**
    - `lio_map_bridge` önce 0.39 m'lik bir map → odom düzeltmesini reddetti, 1.6 s sonra 0.27 m'lik düzeltmeyi "kalıcı" diye kabul etti;
    - TF yüksekliği tek seferde ~0.27 m atladı;
    - 0.07 s sonra ilk "collision ahead" geldi.
  - **d1:** aynı olay 0.50 ve 0.60 m'lik kalıcı düzeltmelerle.
  - **Mekanizma (`map_projection`):**
    - Zemin çapalı yükseklik kaydı, 0.25 m'den büyük sapmayı (`anchor_max_jump_m`) 20 tarama boyunca aykırı sayıyor ve düzeltmiyor.
    - Bu taramalar haritaya ~0.3 m alçak yazılıyor.
    - Zemin oylaması "en az 2 tarama ve hücre taramalarının %10'u" (`min_voxel_scans`, `ground_min_share`). Bu kadar tarama oylamayı kazanıyor.
    - Katman dökümlerinde rampanın üst kenarı ve iniş yüzü 0.3–0.5 m alçak; sahte dik eğim (S) ve engel bandı (O) şeritleri geçilmez.
  - **Koşu 7:** günlükte köprü sıçraması yok. Tetikleyici kayıtlı değil, bu deneyde ayrıca kanıtlanmıyor.
  - **f1:** 25° platformdan doğu rampasıyla çapraz iniş, koşu 7'deki gibi yunuslama ~22° ve yalpa ~12–14°; 8+ döngü, takılma yok.
- Normal sürüşte çapa sapması küçük. Kayıt izi (`registration`, döküm dosyaları):
  - f1: 2927 taramada en büyük |sapma| 0.096 m;
  - d6: 3724 taramada 0.105 m (yalnız 1 tarama > 0.1);
  - e1: 812 taramada 0.097 m.

## Değişiklik (tek değişken: yükseklik kaydı tutmayan taramanın yazılması)

`map_projection` (`anchor_write_max_m: 0.1`, yeni parametre; 0 = eski davranış):

- Çapa sapması |sapma| > 0.1 m olan tarama:
  - haritaya yazılmaz (en düşük nokta, voksel oyları, zemin toplamları);
  - yeni çapalara katılmaz.
- Yükseklik ofseti eskisi gibi güncellenir:
  - ≤ 0.25 m sapmada kazanç 0.3;
  - > 0.25 m sapma 20 tarama sonra benimsenir.
  - Kayıt toparlanınca yazma kendiliğinden sürer.
- Atlanan her tarama günlüğe sayaçla yazılır: "scan not written … (N skipped so far)", 5 s'de bir.

Değişmeyenler:

- `lio_map_bridge`;
- eğim, basamak ve engel eşikleri;
- devrilme bekçisi, ileri harita kapısı, yakın alan tarama dilimi;
- sözleşmeler (ROS 1.5.0, MQTT 1.1.0, payload 1.0.0).

Yalnız seyir haritası; asla tarama ya da güvenlik beyanı değil.

## Hipotez ve kabul ölçütleri

Koşudan önce sabit (2026-12-03 18:25). Koşu sonrası değişmez.

Sayılan seri, EXP_RELEASE_005 deneme 2'nin aynı aday commit'teki koşularıdır (tek seri, iki kayıt).

1. `test_sim_terrain_slopes` ×10: **≥ 9 `PASSED`**.
   - Eşikler test dosyasında; (e) 4.5 m, Oğuzhan onayı, EXP_NAV_002 eki.
2. `test_sim_terrain_mountain` ×10: **≥ 9 `PASSED`**, eşikler değişmeden. Yükseklik kaydının en zor olduğu parkur.
3. Normal davranış değişmez: EXP_RELEASE_005 deneme 2'nin bütün ×10 koşu günlüklerinde koşu başına atlanan tarama (son sayaç değeri) **≤ 40**. 40 tarama, ~7 dakikalık bir koşunun ~%1'i.
   - Aşan koşu ayrıca incelenir; ölçüt düşmüş sayılır.

Düşerse:

- Ölçüt 1 düşerse takılmanın sebebi günlükten ve döküm dosyalarından ayrılır.
- Ölçüt 3 düşerse eşik ya da tasarım yeniden ele alınır.
- Sınır değişikliği yapılmaz.

## Ortam

- Experiment ID: EXP_TERRAIN_006
- Tarih: 2026-12-03 –
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Makine: Ubuntu 22.04.5, yerli Humble, Gazebo Fortress, GLIM 1.2.2; `IKA_SIM_NATIVE=1 scripts/run_sim_repeats.sh`, `scripts/native_env.sh oguzhan`.
- Fiziksel donanım: yok. Değerler simülasyon yer tutucusu.

## Sonuçlar

(koşudan sonra)

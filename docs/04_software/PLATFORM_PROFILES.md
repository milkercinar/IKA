# Sim / gerçek parametre profilleri — tasarım (2026-12-02)

Durum: tasarım önerisi, uygulanmadı. Oğuzhan (2026-12-02): "parametreleri sim ve real olarak inşa edeceğiz ki ileride tanka geçince bir sürü şeyi değiştirmek zorunda olmayalım." Fake/Gazebo/Physical eşdeğerliği ve sözleşmeler (ROS 1.5.0, MQTT 1.1.0) değişmez.

## 1. Bugün

- Tek başlatma `rover_bringup/sim.launch.py`: dünya, araç, sim uyarlayıcıları ve bütün çekirdek yığın birlikte. Fiziksel başlatma yok.
- Ayarlar dosya adında "simulation" taşıyor: `nav2_simulation.yaml`, `safe_control_simulation.yaml`, `survey_simulation.yaml`, `hazard_simulation.yaml`; `config/simulation/{sandbox_dimensions,sensor_models,vehicle_model}.yaml`. Bunların çoğu aslında platformdan bağımsız algoritma ayarı (planlayıcı, harita kuralları); karışık.
- Gerçek değerler bilinmiyor ve dosyalarda "placeholder" yorumu var; tank açılırken hangi değerin değişeceği bir listede değil.

## 2. Hedef yapı

```
config/platform/
├── common/                 # platformdan bağımsız: algoritma ve davranış (Nav2 planlayıcı, harita kuralları, tarama politikası...)
│   ├── nav2.yaml
│   ├── map_projection.yaml
│   ├── survey.yaml
│   └── ...
├── sim/                    # Gazebo aracı: ölçüler (sandbox), algılayıcı modelleri, sürüş sınırları, sim-yalnız düğümler
│   ├── platform.yaml       # ölçüler, algılayıcı yerleşimi, sınırlar (bugünkü config/simulation/*)
│   └── overrides/*.yaml    # yalnız simde farklı olan düğüm ayarları (ör. lidar_timing: frame, GNSS σ)
└── real/                   # Orin NX + gerçek tank: aynı anahtarlar, ölçülmemişse TBD
    ├── platform.yaml
    └── overrides/*.yaml
```

- Her düğüm iki parametre dosyası alır: `common/<düğüm>.yaml` sonra `<platform>/overrides/<düğüm>.yaml` (ROS 2'de sonraki dosya öncekini ezer).
- Başlatma ikiye ayrılır:
  - `rover_bringup/core.launch.py platform:=sim|real`: konum (EKF, `base_footprint`), haritalama (GLIM, köprü, `map_projection`), Nav2, güvenlik zinciri, tarama, tehlike, ağ geçidi. Platformdan bağımsız; yalnız parametre dosyalarını `platform`'a göre seçer.
  - `sim.launch.py` = Gazebo dünyası + araç + sim uyarlayıcıları + `core.launch.py platform:=sim`.
  - `real.launch.py` = sürücüler (LiDAR, IMU, GNSS, palet denetleyicisi, kamera; hepsi TBD) + `core.launch.py platform:=real`.
- `platform.yaml` tek kaynak: ayak izi, gövde kutusu, algılayıcı dönüşümleri, sürüş sınırları. Bugün `sandbox_dimensions.yaml`'dan türetilen değerler (öz-gövde süzgeci, `base_footprint` yüksekliği, Nav2 ayak izi) platform dosyasından okunur.

## 3. Kurallar

1. **Uydurma değer yok.** Gerçek profilde ölçülmemiş her değer `TBD` (sayı değil). Gerçek profil `TBD` içerirken hareket yasağı: `rover_vehicle` gerçek modda bir sınır `TBD` ise çıkış vermez, gerekçesini yayınlar (bugünkü fiziksel hareket kapısıyla aynı ilke).
2. **Anahtar eşitliği.** CI doğrulayıcısı (`interfaces/tests/validate_platform_profiles.py`, yeni): `sim` ve `real` aynı anahtarları taşır; bir tarafta olup ötekinde olmayan anahtar hata. `common` ile platform arasında çakışma yalnız `overrides/` üzerinden.
3. **Kaynak etiketi.** Her platform değeri bir kaynak taşır: `sim_placeholder`, `datasheet:<belge>`, `cad:<revizyon>`, `measured:<deney kaydı>`. Gerçek profilde `sim_placeholder` yasak.
4. **Sim-yalnız davranış açık.** Sim'e özgü düğümler (IMU uyarlayıcı, sentetik dedektör, LiDAR arıza kapısı) yalnız `sim.launch.py`'de; çekirdekte "sim mi" diye dallanma yok.
5. **Sözleşme aynı.** Konu, çerçeve ve şema iki platformda aynı; profil yalnız değer değiştirir.

## 4. Gerçek profilde doldurulacakların ilk listesi (bilinen değil, beklenen)

| Grup | Örnek anahtarlar | Kaynak |
|---|---|---|
| Ölçüler | gövde kutusu, ayak izi, `base_link` yüksekliği, palet açıklığı | CAD (Ahmet) / ölçüm |
| Algılayıcı yerleşimi | LiDAR, IMU, GNSS antenleri, kamera(lar) dönüşümleri | CAD + kalibrasyon |
| LiDAR | zamanlama (`per_point`), menzil, öz-gövde kutusu | Airy veri sayfası + kayıt |
| IMU | gürültü, eksen, zaman damgası | veri sayfası + bench |
| GNSS | RTK/tek nokta σ, çift anten yön | UM982 + ölçüm |
| Sürüş | hız/ivme sınırları, dönüş kazancı, bekçi süreleri | Nisa elektrik kabulü + bench |
| Güvenlik | devrilme eşikleri, ön durdurma bölgesi | ölçüm + ADR |
| Yük | Python düğüm sıklıkları (Orin NX bütçesi) | Orin ölçümü |

## 5. Dilimler

- **P1 (yapı, davranış değişmez):** `config/platform/` iskeleti; bugünkü değerler `common` + `sim`'e taşınır; `core.launch.py`; `sim.launch.py` ona dayanır. Kabul: duman takımı + dağ/pürüz ×3 aynı sonuç.
- **P2 (gerçek profil iskeleti):** `real/` aynı anahtarlarla, değerler `TBD` + kaynak; anahtar eşitliği ve kaynak etiketi doğrulayıcısı; `rover_vehicle` gerçek modda `TBD` sınır → hareket yok (birim testi).
- **P3 (yük):** Python düğüm sıklıkları ve maliyetleri profilde (EXP_PERF_001: engebeli dünyada ROS yığını ~9 çekirdek); Orin NX bütçesi ölçülene kadar sim değerleri.
- **P4 (real.launch.py):** sürücüler geldikçe; parite testi (Fake/Gazebo/Physical) aynı çekirdeği çalıştırır.

Sözleşmeye dokunmadığı için ADR gerektirmez; ama `config/simulation/` yolu değiştiği için diğer ekiplere duyuru (HANDOFF) gerekir.

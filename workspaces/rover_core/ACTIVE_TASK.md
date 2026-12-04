# Aktif Görev - Rover Core

Status: IN_PROGRESS (2026-12-02 öncelikleri: platform A/B → sim/gerçek profilleri → ot/engel ayrımı → arazi aşamaları ve R18 teslimi → R17)

- Son güncelleme: 2026-12-04 (gece/sabah)
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas. Oğuzhan'ın talimatları (2026-12-02):
  - "Yazılım dockerdan çıkarılacak ... parametreleri sim ve real olarak inşa edeceğiz";
  - "Otu engelden ayırma işi çok önemli ... bunları çözeceğiz";
  - "tamam devam et. Benden haber bekleme akşama kadar çalış".
- Görev kimliği: `PLATFORM-VEG-065` (önceki `R18-ROBUSTNESS-064`, dal `feature/robustness-r18-1-multirun` `227792c`, henüz `develop`'ta değil)
- Branch: `feature/platform-gpu-native-humble` (worktree `IKA-wt-r12`, `origin`'e gönderildi)
- Amaç:
  - A: sim kapsayıcısına ekran kartı (EXP_PERF_001).
  - B: ROS'u doğrudan Ubuntu 22.04 + Humble'da çalıştırmak (ADR 2026-12-02); Docker yalnız yapay zekâ çıkarımı ve ön yüz için.
  - Sim/gerçek parametre profilleri (tasarım).
  - Yüksek otun içinden sürüş: V1 geçirgen örtü (EXP_VEG_001).
- Mevcut kontrol noktası:
  - A bitti ve belgelendi.
  - B: makine Ubuntu 22.04.5'te, yerli Humble. EXP_PLATFORM_001 deneme 3 10/10 (2026-12-03). Yük yarıya indi (EXP_PERF_003, OpenBLAS tek iş parçacığı); `test_4` aralıklı düşüşü DDS alım tamponuyla düzeldi (EXP_NET_001).
  - Profil tasarımı `docs/04_software/PLATFORM_PROFILES.md`. P1, R13'ün tarama ayarı değişiklikleriyle çakışmasın diye bekliyor.
  - V1 `map_projection`'da bayrak arkasında (`c63ef3b`, varsayılan kapalı). Keşif 3 koşusu (bayrak açık, sayılmaz) sürüyor.
- Son doğrulama (2026-12-03 14:22): EXP_TERRAIN_005 deneme 3 + EXP_NAV_002 serisi 10/10 (eğim 3/3: 25° tırmanış, 30°'de en yakın noktaya gidip gerekçeli vazgeçiş; dağ 3/3; düz seyir, çukur, tarama, pürüz 1/1); `rover_gateway` 62/62; `test_ray_ground_filter` 4/4; yerel CI doğrulayıcıları 6/6. Önceki: EXP_PLATFORM_001 deneme 3 (duman 1/1, dağ 3/3, pürüz 3/3, eşleme 3/3); EXP_NET_001 4+4; EXP_PERF_003 12/12; yerel CI doğrulayıcıları 6/6.
- Açık:
  - **UNUTULMAYACAK — ot problemi çözülecek (Oğuzhan, 2026-12-03: "ileride ot problemini çözmemiz gerektiğini de yaz aklımızdan çıkmasın").** Bugün araç yüksek otun girişinde duruyor (güvenlik zinciri otu engel görüyor), ince sert kazık LiDAR ile ayrılmıyor. Zincir şimdilik gevşetilmez; çözüm yolu R17 renkli 3B bulut + görüntü işleme. İncelenmemiş engel politikası (`cover_uninspected_cost`) da bu işe bağlı, o zamana kadar kapalı.
  - R18 açıkları (GNSS bedeli, `sim-v0.4`).
- Karar (Oğuzhan, 2026-12-03): güvenlik zinciri ot için gevşetilmez ("şimdilik otu gevşetmeyelim, ileride belki görüntü işleme ile 3b renkli lidar içinden bir çözüm buluruz"). Ot/kazık ayrımı R17 renkli 3B bulutla yeniden ele alınacak. `develop` teslimi onaylandı.
- 2026-12-03 öğleden sonra (Oğuzhan: "tankın çıkabileceği bir eğim seviyesi 25", "bu kadar çabuk pes edemez"): eğim 27°/18° bandı, yakın alan zemin ayırma, hedefe ısrar, başarısızlık nedenleri ve canlı 3B harita yayıncısı (MQTT 1.2.0'a kadar kapalı) yapıldı. Yer istasyonu tarafı Zeynep'te (HANDOFF 2026-12-03).
- 2026-12-03 akşam: `sim-v0.4` EXP_RELEASE_005 deneme 2 sürüyor (aday `5b6217f`: eğim 9/10, dağ 9/10). İniş takılması için EXP_TERRAIN_006 (develop) ve EXP_TERRAIN_007 (dik hücre 3×3 çoğunluk; Oğuzhan onayı; `feature/steep-majority` `abc3865`, koşulacak). PR #63 yerli sınaması geçti.
- 2026-12-03/04 gece (onaysız çalışma talimatı):
  - benimsenip `develop`'a giren: ot için tek aşılabilir yükseklik ayarı (EXP_VEG_002), dik alan köşeleri (EXP_TERRAIN_010), kapanış düzeltmesi (EXP_SHUTDOWN_001);
  - benimsenmeyen: simde 30° (EXP_TERRAIN_008, 27°'de kalındı) ve dar hendek köprüsü (EXP_TERRAIN_009; kod var, kapalı);
  - "afallama" testle yeniden üretildi (EXP_NAV_003, taban 0/2);
  - kararlar ADR "2026-12-04 — Gece" (Proposed) içinde, Oğuzhan'ın onayını bekliyor.
- 2026-12-04 sabah: hendek + çukur aday zinciri EXP_TERRAIN_014–018 (aday dallarda, `develop`'ta değil): gidiş 7/7; köprü belleğiyle ilk tam gidiş-dönüş 2/4; duvar yüzü düzeltmesiyle (EXP_TERRAIN_019, `feature/bridge-face`) hendek ×5 **4/5**, eşik ilk kez tuttu. Negatif/eğim denetimi sürüyor; kalan: çukurda GLIM dejenerasyonu.
- 2026-12-04 sabah (Oğuzhan): gece ADR'si kabul ("1-tamam"). Afallama senaryosu: "rampadan geçmesini istediğimde durdu arkasını döndü ve işlemi iptal etti" (EXP_NAV_003 sonuna eklendi). EXP_TERRAIN_019 negatif koşu 1'de çukura 0.99 m, hendeğe 0.94 m: ön kayıtlı ≥ 1.0 m ölçütü düştü, aday benimsenmez.
- 2026-12-04 öğle (Oğuzhan, ADR "Algı Yönü, RTK Baz İstasyonu ve Renklendirme Arayüzü"): ot/zemin türü görüntü işlemeyle (İlker, Baran; seçenekler kesin değil); RTK kendi UM982 baz istasyonuyla; renklendirmede önce kamera sayısı/yerleşimi, sonra ürün seçimi, sim tankına aynı yerleşim, LiDAR–kamera eşleştirme + 360° sanal kamera arayüzü. Plan: `docs/13_roadmap/PERCEPTION_DIRECTION_2026-12.md`. EXP_TERRAIN_019 tamamlandı: hendek 4/5, negatif en yakın 0.84 m → benimsenmedi.
- Sonraki adım: kamera sayısı/yerleşimi konuşması (Oğuzhan ile) → rampa afallamasını yeniden üretmek → EXP_TERRAIN_019 güvenlik denetimi + dağ gerilemesi → afallama için gerçekçi senaryo (sürerek yaklaşma + konum kayması) → `sim-v0.4` kararı → profiller P1–P4 → R17.
- Çakışma kontrolü: `origin/develop` teslimden hemen önce yeniden kontrol edilir.

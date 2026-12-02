# Aktif Görev - Rover Core

Status: IN_PROGRESS (2026-12-02 öncelikleri: platform A/B → sim/gerçek profilleri → ot/engel ayrımı → arazi aşamaları ve R18 teslimi → R17)

- Son güncelleme: 2026-12-02 (gece)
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
  - B: makine Ubuntu 22.04.5'te; `setup_native_humble.sh` çıkışı 0 (iki düzeltmeyle: bellek sınırlı derleme, `set -u`), `colcon build` 12/12. EXP_PLATFORM_001 deneme 1 geçersiz (ekran kartı Xid 154, yeniden başlatma gerekli).
  - Profil tasarımı `docs/04_software/PLATFORM_PROFILES.md`. P1, R13'ün tarama ayarı değişiklikleriyle çakışmasın diye bekliyor.
  - V1 `map_projection`'da bayrak arkasında (`c63ef3b`, varsayılan kapalı). Keşif 3 koşusu (bayrak açık, sayılmaz) sürüyor.
- Son doğrulama: `test_terrain_hazards` 27/27; yerel CI doğrulayıcıları 6/6; çevrimdışı EXP_VEG_001 (ot şeridi + haritalama dünyası).
- Açık:
  - Güvenlik zinciri kararı: Nav2 tarama katmanı ve ön durdurma bölgesi otu engel görüyor.
  - İncelenmemiş engel politikası (`cover_uninspected_cost`).
  - İnce sert kazık LiDAR ile ayrılmıyor.
  - R18 açıkları (GNSS bedeli, `sim-v0.4`).
- Sonraki adım: yeniden başlatma → EXP_PLATFORM_001 (duman ×1; dağ, pürüz, eşleme ×3) → keşif 3 sonucu → Oğuzhan kararları (güvenlik zinciri, incelenmemiş engel) → 22.04 kurulumunda yerli doğrulama (duman ×1; dağ, pürüz, eşleme ×3) → profiller P1–P4 → R18 + platform teslimi → R17.
- Çakışma kontrolü: `origin/develop` teslimden hemen önce yeniden kontrol edilir.

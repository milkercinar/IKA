# EXP_NAV_072 — EXP_NAV_071 adayının taramada yeniden sınanması (düzeltilmiş S2)

## Deney Başlığı

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas. Dayanak: "bir ölçüt bile düşerse, düzelene kadar devam et" (2026-12-17 06:46).

**Neden:**
- EXP_NAV_071 (aday `995d892`) S1 3/3 geçti, ama S2 ("collision ahead" her koşuda ≤ 60) koşu 3'te 150 ile düştü. O sonuç değişmez.
- S2'nin eşiği yalnız 9 `develop` koşusundan seçilmişti. Dar geçit değişikliği olmayan 26 tarama koşusunun 3'ünde de > 60 patlama var (SURV012, SURV013, NAT_028). Tek koşu sınırı, kodu değişmemiş taramayı bile %12 olasılıkla düşürür.
- S2'nin asıl amacı EXP_NAV_069'daki sistematik bozulmayı (488 / 92, üç koşunun ikisi) yakalamaktı. Bu deney aynı kodu **taze tarama koşularıyla**, o amaca göre ayarlanmış bir ölçütle sınar.
- **Kural geliştirme yanlılığı açıkça:** bu, aynı kodun ikinci kez tarama sınavı. Bu yüzden tarama sayısı 3'ten 5'e çıkıyor ve ölçüt sıkı tutuluyor.

**Aday:** EXP_NAV_071 ile aynı, `feature/nav-narrow-edge-band` `995d892`.

## Ön kayıt (zaman bu dosyanın commit'inden; EXP_NAV_071'in E ve B verisi henüz yokken; sonra değişmez)

**S — tarama (taze koşular):**
- S1: `test_sim_survey` ×5 ≥ 4/5.
- S2: "detected collision ahead" > 60 olan koşu en çok 1/5.
  - Kodu değişmemiş oran ~%12 ile bu koşulu geçme olasılığı ~%89.
  - EXP_NAV_069 benzeri bozulma (üç koşunun ikisi) ile ~%5.
- Ayrıca koşu başına toplam ve test başına dağılım yazılır.

**E ve B:** EXP_NAV_071'in şu an koşan E (batarya ×3) ve B (gerileme) aşamaları. Aynı commit, aynı betik; eşikler EXP_NAV_071 ile aynı:
- E: G1 ≥ 17/18, G2 9/9, G3, L1;
- B: dağ ×10 ≥ 9/10, çukur ×5 5/5, yaklaşma ×3 3/3, eğim ×5 ≥ 4/5, tehlike `PASSED`, `ramp_over` 2/2.

Bu not yazılırken (22:22, commit zamanı) E'nin ilk bataryası yeni başlamıştı; E ve B'den hiçbir sonuç görülmemişti.

**Karar:**
- S, E ve B geçerse aday `develop`'a girer (doğrulayıcılar 6/6), ardından EXP_RELEASE_010.
- Biri düşerse alınmaz.
- İkinci deneme yalnız bağımsız altyapı hatası için.

**Ortam:**
- `ROS_LOCALHOST_ONLY=1`, `IGN_IP=GZ_IP=127.0.0.1`, `IKA_SIM_NATIVE=1`, tek Gazebo.
- S: `~/ika_r18_runs/nav072/run.sh 995d892`. EXP_NAV_071 bittikten sonra (`IKA-wt-lock`) koşar.

## Sonuç

**Koşu:** 2026-12-18 01:17:58 – 03:17:17, `nav072/run.sh 995d892`. Altyapı hatası yok.

**Karar: aday alındı.** `develop` `3c9e59c` (`--no-ff` birleştirme; `rover_navigation` 98/98, doğrulayıcılar 6/6).

| Ölçüt | Sonuç | Eşik | |
|---|---|---|---|
| S1 `survey` ×5 | 5/5 | ≥ 4/5 | geçti |
| S2 "collision ahead" > 60 olan koşu | 0/5 (18 / 15 / 9 / 17 / 16) | ≤ 1/5 | geçti |
| E batarya ×3 (EXP_NAV_071) | G1 18/18, G2 9/9, G3, L1 | G1 ≥ 17/18 … | geçti |
| B (EXP_NAV_071) | dağ 10/10, çukur 5/5, yaklaşma 3/3, eğim 5/5, tehlike, `ramp_over` 2/2 | aynı | geçti |

- Direk testindeki "collision ahead" 0–4, küçük kutuda 7–11: `develop` geçmişiyle aynı aralıkta.
- Sıradaki: EXP_RELEASE_010.

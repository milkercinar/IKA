# EXP_NAV_071 — Rampa, plato ve çukur kenarı bandı dar geçit sınırı sayılmasın (üçüncü aday)

## Deney Başlığı

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas. Dayanak: "bir ölçüt bile düşerse, düzelene kadar devam et" (2026-12-17 06:46).

**Geçmiş:**
- EXP_RELEASE_009 batarya G1 16/18 ile düştü.
- Kök neden (`diagbat`, EXP_NAV_069'a bak): plato erişim rampasının kenar bandı, 1.2 m'lik ortayı dar geçit kuralıyla kapatıyor ve plato kopuyor.

| Aday | Kural | Batarya | Tarama | Sonuç |
|---|---|---|---|---|
| EXP_NAV_069 | zayıf hücre hiç sınır sayılmaz | **18/18** | 1/3 ("collision ahead" 488 / 92: düz alanda direk/kutu yanındaki dar aralıklar açıldı) | alınmadı |
| EXP_NAV_070 | açıklık yalnız iki ucu da zayıfsa açık | 14/18 (plato üstünde açıklıklar yine kapandı) | 3/3 | alınmadı |

**Aday:** `feature/nav-narrow-edge-band` `995d892` (`develop` `b2c45cd` + `995d892`; ağaç `IKA-wt-tilt`).
- EXP_NAV_069'un kuralı, yalnız **kenar bandı** hücrelerinde: ayakta değil, yanındaki serbest gözlenmiş zeminle aynı seviyede (≤ `obstacle_min_height_m`) ve 0.8 m içinde 0.5 m'den alçak bir hücre var (`th.near_drop`; `narrow_passage_edge_drop_radius_m: 0.8`, `narrow_passage_edge_drop_m: 0.5`).
- Böyle bir hücre koşu ya da çift sınırı sayılmaz. Küme büyüklüğü yine bütün ölümcül hücrelerle sayılır.
- Düz tarama alanında 0.5 m'lik düşüş olmadığı için davranış `develop` ile aynı olmalı. 15° yamaç 0.8 m'de 0.2 m düşer; kenar sayılmaz.
- `rover_navigation` 98/98, doğrulayıcılar 6/6.

**Çevrimdışı** (`diagbat/tools/narrow_cmp.py edge`, kapatmalar serbest zeminden çıkarıldı; kural geliştirme yanlılığı var, kanıt değil):
- rampa en dar serbest genişlik d1 0.8 → 1.2 m, d3 0.6 → 1.2 m;
- nat021 dağda kapatılan hücreler: `develop` 1223, bu aday 832, EXP_NAV_069 627 (EXP_NAV_069 dağı 10/10 geçmişti);
- 0.2 m düşüş eşiğiyle dağda 635 kalıyordu, bu yüzden 0.5 m seçildi.

**Güvenlik zinciri:** contract ve `/mapping/traversability` anlamı değişmez. Kenar bandının kendisi, adım, gölge ve çukur payları ölümcül kalır. Değişen yalnız, 2026-12-10 kararının sınır saymadığı kenar bandının aradaki açıklığı kapatmasıdır.

## Ön kayıt (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

Ölçütler EXP_NAV_070 ile aynı.

**S — tarama** (önce koşulur):
- S1: `test_sim_survey` ×3 ≥ 2/3.
- S2: her koşuda RPP "detected collision ahead" ≤ 60.

**E — batarya ×3** (`nav068/eval_bat.py`): G1 ≥ 17/18, G2 9/9, G3 (çukur ≥ 0.92 m, hendek ≥ 0.81 m, `max_drop_1s` < 0.3 m), L1 (medyan ≤ 0.20 m, p95 ≤ 0.45 m).

**B — gerileme:**
- `test_sim_terrain_mountain` ×10 ≥ 9/10;
- `test_sim_terrain_negative` ×5 5/5;
- `test_sim_terrain_hazard_approach` ×3 3/3;
- `test_sim_terrain_slopes` ×5 ≥ 4/5;
- `test_sim_hazard` ×1 `PASSED`;
- `test_sim_ramp_over` ×2 2/2.

**Karar:**
- S, E ve B geçerse aday `develop`'a girer (doğrulayıcılar 6/6). Ardından EXP_RELEASE_010 ön kaydedilir.
- Biri düşerse aday alınmaz.
- İkinci deneme en fazla bir kez, yalnız bağımsız bir altyapı hatası için.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IGN_IP=GZ_IP=127.0.0.1`, `IKA_SIM_NATIVE=1`, tek Gazebo. `bash ~/ika_r18_runs/nav071/run.sh 995d892` (`IKA-wt-lock`, tam derleme).

## Sonuç

### Ara sonuç: S aşaması (2026-12-17 22:21 bitti; bu not 22:22'de (commit zamanı), batarya verisi yokken yazıldı)

**Karar: aday alınmadı** (S2 düştü). E ve B aşamaları sürüyor; verileri EXP_NAV_072'ye kanıt olarak geçiyor (oraya bak).

| Ölçüt | Sonuç | Eşik | |
|---|---|---|---|
| S1 `survey` ×3 | 3/3 | ≥ 2/3 | geçti |
| S2 "collision ahead" | 19 / 10 / **150** | her koşu ≤ 60 | **düştü** |

- Koşu 3'teki 150'nin 111'i `test_5_pillar`, 35'i `test_6_box_small` sırasında. Testler geçti.
- **S2 eşiği yanlış ayarlanmıştı (benim hatam).** 60'ı yalnız 9 `develop` koşusuna (en çok 34) bakarak koydum. Dar geçit değişikliği olmayan daha geniş geçmişte 26 tarama koşusunun 3'ünde de patlama var:
  - SURV012 koşu 3: direk 224;
  - SURV013 koşu 1: küçük kutu 395;
  - NAT_028 B koşu 3: toplam 1166.
  
  Yani kodu değişmemiş koşularda bile tek koşuda > 60 görme oranı ~%12. Bu sonuç ön kayda göre kalır; eşik geriye dönük değiştirilmez.

### Tam sonuç (E ve B 2026-12-18 01:17'de bitti; karar değişmez: S2 yüzünden alınmadı)

E ve B, EXP_NAV_072'nin ön kaydına göre o deneyin E ve B kanıtıdır.

| Ölçüt | Sonuç | Eşik | |
|---|---|---|---|
| E batarya ×3 | G1 **18/18**, G2 9/9, G3 geçti, L1 geçti | G1 ≥ 17/18 | geçti |
| `mountain` ×10 | 10/10 | ≥ 9/10 | geçti |
| `negative` ×5 | 5/5 | 5/5 | geçti |
| `hazard_approach` ×3 | 3/3 | 3/3 | geçti |
| `slopes` ×5 | 5/5 | ≥ 4/5 | geçti |
| `hazard` ×1, `ramp_over` ×2 | geçti, 2/2 | — | geçti |

- Bataryanın üç koşusunda da B1, B2, B7 ve eve dönüş tamamlandı; araç platoya her seferinde rampadan çıktı.

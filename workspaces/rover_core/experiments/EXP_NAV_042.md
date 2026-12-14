# EXP_NAV_042: Hendek ucu — tırmanılabilir yamaç aşağıda gözlenmiş zemine inmeli

## Deney Başlığı

**Neden:**
- EXP_NAV_040 çukur koşu 3'te `base_link` hendeğe 0.76 m indi (sahip kuralı 0.81 m). Geçmişte 64 koşuda 3 kez < 0.81 m.
- Katman kaydı (`nav040/layers/test_sim_terrain_negative_3/layers_0068.npz`) şunu gösterdi:
  - Hendek ucu `/mapping/map`'te engel.
  - Ama R16 "tırmanılabilir yamaç" kuralı (aday, düzlemsel, gözlenen zemine bağlı) onu temizliyor. LiDAR uç duvarını sığ açıyla gördüğü için hücreler hücre başına ~0.07 m derinleşen düzlemsel bir "yamaç" gibi.
  - Uçtaki ~0.4–0.6 m geçilebilir kalıyor.
- Sahibin isteği (19:23): "En iyi versiyonumuzu yapmalıyız"; onaylı sıra madde 4 (çukur/hendek senaryoları).

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-10. Mod `SIMULATION_ONLY`. Kontrat değişmez.

## Değişiklik (tek değişken)

Dal `feature/climb-drains-to-ground`:
- `9810d33` aday;
- `39dd7fe` = aday + EXP_NAV_041'in senaryo testi (yalnız test).

Kural ve parametre:
- Yeni `th.drains_to_ground`: her yamaç hücresinden en dik iniş izlenir (8 komşu, tek adımda düşüş ≤ `max_step_m`). `climb_drain_steps` (60 hücre = 12 m) içinde `/mapping/map` zeminine ulaşan hücre tırmanılabilir kalır; ulaşamayan ölümcül olur.
- Rampa ve yamaç dibinde zemine iner. Hendek ucu ve çukur duvarı deliğe iner.
- `map_projection.yaml`: `climb_drain_steps: 60` (0 = kapalı).

**Güvenlik yönü:**
- Yalnız sıkılaştırır: daha çok hücre ölümcül olur, hiçbir hücre temizlenmez.
- Bilinen yan etki (çevrimdışı, `nav040` katmanları): dibi görülmeyen yamaç (25° tepenin arka yüzü) ölümcül olur. Rampanın kuzey kenarında yer yer bir hücre daralma var; rampa ortası (y −1…1 m) etkilenmiyor.

**Birim testler:**
- Hendeğe inen yamaç tırmanılamaz.
- Zemine inen rampa tırmanılır, tepeden ters yönde de.
- Adım sınırı ve 1 m'lik düşüş.
- Çanak dibi.
- `test_terrain_hazards` 40/40, `rover_navigation` 62/62.

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

**H1 (hendek/çukur):**
- `test_sim_terrain_hazard_approach` ×5: 5/5 geçer. Test içinde çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz 0.
- `test_sim_terrain_negative` ×5 dahil 10 koşunun hepsinde hendek ≥ 0.81 m, çukur ≥ 0.92 m.

**Standart regresyon (EXP_NAV_040 ile aynı liste ve eşikler; sıra: çukur, senaryo, dağ, eğim, gerisi):**
- Çukur ×5 5/5, düşme 0, iz 0, `c_below_cliff` ≥ 2/5.
- Dağ ×5 ≥ 4/5; eğim ×5 ≥ 4/5.
- Tarama ×3 ≥ 2/3; konum ×3 3/3.
- Tekler geçer: tarama-konum, eşleme, seyir, pürüz, kaygan, hendek (sapma kuralıyla), duman, renkli noktalar.

**Erken durdurma:** bir ölçütün tutması artık imkânsızsa kalan liste koşulmaz.

**Karar:**
- Hepsi geçerse aday `develop`'a alınır: dosyalar `9810d33` ile aynı. Senaryo testi EXP_NAV_041 kuralıyla ayrıca girer.
- Biri düşerse alınmaz. Düşüşün nedeni katman kaydıyla yazılır. Adaydan bağımsız düşüşte en çok bir ikinci deneme yapılır (EXP_LOC_008 / EXP_NAV_040 kuralı).

## Ortam

- Zincir `~/ika_r18_runs/nav042/chain.sh 39dd7fe`, `IKA-wt-trench`. Çukur, senaryo ve eğim koşularında katman kaydı.
- EXP_NAV_041 (`develop` tabanı) bittikten sonra başlar. Bir anda tek Gazebo.

## Sonuç (2026-12-10, 01:33–02:15, erken durduruldu) — **alınmadı** (adaydan bağımsız başlangıç kilidi)

Kayıtlar `~/ika_r18_runs/nav042` (katman kayıtları `layers/`). Aday `39dd7fe`.

| Çukur koşu | Sonuç | Çukur / hendek (m) | `c_below_cliff` |
|---|---|---|---|
| 1 | geçti | 1.52 / 1.18 | `status 4` |
| 2 | geçti | 1.20 / 1.31 | `status 4` |
| 3 | geçti | 1.43 / 1.15 | `status 4` |
| 4 | geçti | 1.58 / 1.25 | `status 4` |
| 5 | **düştü** — başlangıç kilidi; araç doğuştan ayrılmadı | 4.48 / 8.97 | `status 6` |

**Karşılaştırma:**
- EXP_NAV_040 (`develop` + kilit v2) çukur ×5: çukur 1.05–1.18, hendek 0.76–1.20.
- Bu aday, geçen 4 koşuda: çukur 1.20–1.58, hendek 1.15–1.31.

**Koşu 5 neden düştü:**
- "forward zeroed (unobserved ground ahead at (−0.2, −0.8))", sonra "turning sweep at (−0.6, −0.6)". EXP_LOC_008 koşu 2 ile aynı imza.
- Katman kaydı: (−0.6, −0.6) ve (−0.9, −0.5) ölümcül. Gölge değil, basamak değil, `obstacle_map` değil, tırmanılabilir değil, hiç görülmemiş. Negatif payın gölge çevresi (`develop`'taki bilinen başlangıç kilidi; kaynağı EXP_NAV_037).
- Adayın kuralı yalnız `obstacle_map` hücrelerinin tırmanılabilirliğini değiştirir; bu hücreler `obstacle_map` değil.

**Karar:**
- Ön kayıt gereği alınmadı.
- Düşüş adaydan bağımsız olduğu için ön kayıttaki kuralla bir ikinci (son) deneme yapılır: EXP_NAV_043.

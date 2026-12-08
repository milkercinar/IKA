# EXP_NAV_020 — Teşhis: çukur payı seçeneği (a), `min_forward_check_m` 0.6

## Deney Başlığı

EXP_NAV_019'un (a) seçeneğinin etkisini ölçmek: harita kapısının en kısa ileri denetimi 0.5 m yerine 0.6 m.

**Neden şimdi:**
- `develop`'un çukur payı dar. Bu gece EXP_LOC_005 çukur koşusu 1'de çukur 0.87 m, hendek 0.80 m ölçüldü (eşikler 0.92 / 0.81). Aday kodu o koşuda hiç devreye girmedi.
- Sahibin eşiği gevşetilmediği sürece, çukur payı çözülmeden hiçbir aday `develop`'a giremiyor.

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-08 gecesi.
- Dayanak: "tamam sabaha kadar düzeltmelere devam et, durma benden haber bekleme".
- Mod: `SIMULATION_ONLY`.
- Kontrat değişmez.

## Ön kayıt (2026-12-08 04:05, koşulardan önce sabit)

- **Yalnız teşhis; aday değil, karar ölçütü yok, `develop`'a alınmaz.**
  - EXP_NAV_019'da (a) "güvenlik zincirine dokunur, sahip kararı" diye yazıldı; bu değişmez.
  - Bu deney yalnız sahibin kararı için veri üretir.
- **Dal:** `diag/nav020-forward-06` = `origin/develop` + tek satır `config/simulation/vehicle_model.yaml` `min_forward_check_m: 0.6`. Worktree `IKA-wt-pits`.
- **Koşular:** `test_sim_terrain_negative` ×5, `test_sim_terrain_slopes` ×5.

**Çıkarılacaklar:**
1. Çukur ve hendek en kısa `base_link` mesafesi, iz örneği ve düşme.
   - Karşılaştırma: aynı gece ve önceki `develop` eşdeğeri seriler (`color017/reg_alone`, `loc003/reg`, `loc005/reg`).
2. Eğim testinde 30° yaklaşma mesafesi (`near_e`) ve etek hedefi; 15°/25° ayakları.
   - Karşılaştırma: `develop` eşdeğeri eğim koşuları (`nav018`, `loc003/reg`, `loc004`, `loc005/reg`).
3. Harita kapısının "mapped hazard ahead" sayısı (ileri durdurma sıklığı).

**Sınır:** 5 koşu dağılımın kuyruğunu göstermez. Sonuç yalnız "pay açılıyor mu, 30°'yi bozuyor mu" sorusuna ilk veridir.

## Ortam

- Zincir `~/ika_r18_runs/nav020/chain18.sh`, EXP_LOC_005 zinciri (`chain17`) bittikten sonra. Bir anda tek Gazebo.

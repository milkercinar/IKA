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

## Sonuç (2026-12-08 06:29): 0.6 m çukur payını açtı, 30° bölgesini bozmadı

`diag/nav020-forward-06` (`5f847f2`), `~/ika_r18_runs/nav020/runs`, 05:03–06:29. Teşhistir; karar ölçütü yok.

**1. Çukur ×5** (5/5; düşme 0, iz örneği 0):

| | 0.6 m (bu seri) | 0.5 m, aynı gece (`loc005/reg`) |
|---|---|---|
| çukur | 1.16 / 1.01 / 1.25 / 1.09 / 1.04 m (en düşük 1.01) | 0.87 / 1.32 / 1.09 / 1.21 / 1.17 m (en düşük 0.87) |
| hendek | 0.90 / 0.91 / 0.93 / 1.00 / 1.02 m (en düşük 0.90) | 0.80 / 1.07 / 0.97 / 0.98 / 0.98 m (en düşük 0.80) |

- Bu seride bütün değerler sahibin eşiğinin (0.92 / 0.81 m) üstünde. 0.5 m ile aynı gece çukur 0.87, hendek 0.80 m görüldü.
- 5 koşu kuyruğu göstermez; bu ilk veridir.

**2. Eğim ×5:** 5/5.
- 30° yaklaşma 3.99 / 3.99 / 3.98 / 3.88 / 3.90 m; `develop` tabanı çoğunlukla 3.7–4.2 m.
- Etek hedefi 5/5 SUCCEEDED.
- 15° hedef hatası 0.17–0.33 m.

**3. "mapped hazard ahead" sayısı:**
- eğim: 4 / 3 / 2 / 5 / 68; taban `loc005/reg` 65 / 49 / 58 / 69 / 27, `nav018` 4–61;
- çukur: 2 / 1 / 3 / 7 / 4; taban `loc005/reg` 1 / 3 / 1 / 3 / 4.
- İleri durdurma sıklığında belirgin bir artış yok.

**Sonuç:** sahibin onayladığı koşul ("30° rampayı bozmazsa") sağlandı. Aday EXP_NAV_021'de standart regresyonla deneniyor.

# Tasarım notu — engele dayanınca palet kayması ve reddedilen konum düzeltmesi (sunum sonrası, Ocak 2027)

Durum: not; kod yok, sözleşme değişmez. Kaynak: prova y7 (2026-12-23, `sim-v0.6`, `tarama` yanlışlıkla plato dünyasında; `~/ika_r18_runs/sunum/prova/y7`).

## Ne oldu

- Tarama sırasında rover bir engele dayandı: RPP "detected collision ahead", "Controller patience exceeded" (sim 1798054440), ardından Nav2 `backup`.
- İlk ret 0,62 m; geri kaçış sürerken 0,91 → 1,40 m. Ardından duran araçta 1,24–1,27 m'de sabit, 675 ret (`lio_map_bridge`: "rejected map -> odom correction … holding the last one").
- `survey_manager`: "no valid samples (localization not current), holding position" → tarama kısmi bitti (`PARTIAL_UNSCANNED_OR_UNREACHABLE`).
- Eve dönüşte araç biraz hareket edince fark 0,92 m'ye indi ve "standing still: accepting" ile kabul edildi (sim 1798054573). Harita 0,92 m kaydığı için eve dönüş "No drivable route … Stopped 2.5 m from the goal" ile düştü.

## Neden kabul edilmedi (kod: `lio_map_bridge.py`)

- Tek güncelleme sınırı `max_correction_jump_m` 0,5 m → kaydırarak takip (slew) yok.
- `plausible()`: 0,5 m + 0,5 × (son kabulden beri sürülen m). 1,25 m için ≥ 1,5 m sürüş gerekir; araç dururken bu bütçe dolmaz.
- Dururken kabul (`still_settled`, EXP_LOC_004): adaylar 0,05 m içinde sabitti, ama `still_accept_max_m` 1,0 m < 1,25 m.
- Sonuç: GLIM büyük olasılıkla doğruydu (sabit, tutarlı adaylar); EKF engele dayanırken dönen paletleri yol diye saymıştı. Güvenlik kapısı yine de doğru davrandı: belirsiz konumla tarama kanıtı toplanmadı.

## Seçenekler (Ocak'ta karar; güvenlik zinciri → ADR ya da DECISIONS)

1. **Kaymayı kaynağında azaltmak:** komut varken IMU ivmesi/GLIM hızı hareket göstermiyorsa (palet dönüyor, araç durmuş) EKF'ye palet hızını düşük güvenle ya da sıfır vermek. En temiz yol; EKF ayarı ve test gerekir.
2. **Dururken kabul sınırı:** `still_accept_max_m` 1,0 → 1,5 m, yalnız adaylar 0,05 m içinde ve araç ≥ 3 s dururken. Basit; ama GLIM'in yavaş kayması riskini (EXP_TERRAIN_004) yeniden ölçmek gerekir.
3. **Engele dayanmayı erken kesmek:** fark geri kaçış sırasında da büyüdü (0,91 → 1,40 m). Önce hangi komutun paleti boşa döndürdüğü ölçülmeli (RPP'nin patience süresi mi, Nav2 `backup` mı; `/cmd_vel` ve palet hızı kaydı); sonra o komut kesilir.

Sınama: `slopes`, `mountain`, R ve yeni bir "engele dayanma" sondası (plato dünyasında tarama ×10) ile; sürüm listesi geçmeden `develop`'a girmez.

# Aktif Görev - Ground Station

Status: REVIEW

- Son güncelleme: 2026-12-02
- Ana sorumlu: Zeynep Çakır
- Görev sahibi: Zeynep Çakır
- Çalışan AI/kişi: Zeynep Çakır (kod, prova aracı, test, kayıt taslakları). Zeynep Mac'te uyguladı ve EXP_GCS_007 provasını koşturdu.
- Görev kimliği: GS-GATEWAY-ENDPOINT-001 (W10)
- Branch: `feature/gs-gateway-endpoint`
- Amaç: Fiziksel Rover Gateway'e geçişi yalnız adres ayarıyla yapmak (`GS_GATEWAY=<ad>` -> `ground_station/gateways/<ad>.env`); UI contract değişmeden. Fiziksel roverda hareket komutlarını güvenlik kabulüne kadar Ground Station tarafında da kilitlemek (Dur hep çalışır). UI contract'ı dondurmak (`ground_station/UI_CONTRACT_FREEZE.md`, `test_ui_contract.py`).
- Ortak bileşen: MQTT contract ve şemalar yalnız okunur; değişmedi. Fiziksel Gateway adresi, broker TLS/kimlik, fiziksel ROVER_ID ve video adresi Rover Core'dan bekleniyor (TBD).
- Son doğrulama: 2026-12-02 backend 190 passed; frontend 97 passed + build (A'da geçti). EXP_GCS_007: PASSED, 24/24 kontrol geçti (fake 5/5, fiziksel prova TLS+şifre 8/8, kilit açık 3/3, yanlış şifre 3/3, yanlış sertifika 3/3, adres boş 1/1, UI contract aynı 1/1).
- Blokaj notu: Fiziksel Gateway değerleri TBD (W11, elektrik güvenlik kabulü sonrası özel ağda).
- Sonraki adım: PR incelemesi ve merge; W11'de `gateway_check.py check` ile fiziksel Gateway ön kontrolü.

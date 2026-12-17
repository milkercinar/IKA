# EXP_GCS_009 — Rover komut yanıt süresi ve "yanıt yok" süresinin seçimi (TESLIM H2)

## Deney Başlığı

TESLIM.md H2: ekran, bir komuta `GS_NO_ANSWER_S` saniye (varsayılan 10, GS-SMALL-FIXES-001) içinde `mission_status` gelmezse "yanıt yok" der. Bu süre roverın gerçek yanıt süresinden uzun olmalı. `ground_station/tools/answer_time.py` süreyi ekranın gördüğü gibi ölçer: HTTP POST (düğme gibi) -> o görevin WebSocket'teki ilk `mission_status`'u. Gazebo tekrarı `ground_station/tools/turan_day.py` ile tek komuttur (EXP_GCS_007 denetimi, EXP_GCS_009, EXP_GCS_005, EXP_GCS_006 demo + errors).

## Hipotez

Koşudan önce sabitlendi (2026-12-17; geçici, ekip hedefi değil):

1. Her komut 60 sn içinde yanıt alır (yanıtsız 0).
2. Önerilen değer = en yavaş yanıtın 2 katı, yukarı yuvarlanır; en az 10 (bugünkü varsayılan), en çok 120 (izin verilen aralık).

## Ortam

- Experiment ID: EXP_GCS_009
- Tarih: 2026-12-17
- Araştırmacı: Zeynep Çakır (araç), insan sahibi Zeynep Çakır
- Bulut koşusu: Linux, mosquitto, Fake Rover (`rover-mock --home 0,0 --scenario repeated_anomaly --time-scale 4`), backend `turan_day.py`'nin açtığı ayrı backend (port 8010, `GS_DB=off`, `GS_NO_ANSWER_S=120`)
- Gazebo koşusu: TBD (TURAN uyanınca, Mac -> Tailscale -> TURAN `rover_gateway`)

## Yöntem

`answer_time.py`: 10 navigate (0,5 m ileri/geri) ve 3 survey_area (roverın yanında 2×2 m), her biri yanıt gelir gelmez durdurulur; rover yerinde kalır. Bekleme sınırı 60 sn. Yalnız bu bilgisayarın saati kullanılır (rover saati farkı etkilemez).

## Sonuçlar

| Koşu | navigate p50 / en yavaş | survey_area p50 / en yavaş | Yanıtsız | Önerilen `GS_NO_ANSWER_S` |
| --- | --- | --- | --- | --- |
| Fake Rover, bulut (2026-12-17) | 0,011 / 0,013 sn | 0,010 / 0,014 sn | 0 | 10 |
| Gazebo (TURAN) | TBD | TBD | TBD | TBD |

Ham veri: `raw/EXP_GCS_009_fake_bulut.jsonl`.

## Bulgular

- Fake Rover milisaniyeler içinde yanıt veriyor; 10 sn fazlasıyla yeterli. Asıl soru Gazebo (planlayıcı yavaş olabilir; TURAN'ın CPU'su model + Nav2'yi birlikte zor kaldırıyor).
- Araç denenirken bulundu: aynı rover için iki backend aynı anda açılırsa ikisi de aynı MQTT istemci kimliğini (`ground-station-<ROVER_ID>`) kullanır ve broker birini sürekli düşürür (komutlar `503 BROKER_DISCONNECTED`). `turan_day.py` bu yüzden 8000'de backend açıkken durur. Tek Ground Station için davranış değiştirilmedi; TESLIM'e bilinen davranış olarak yazıldı.
- Aynı bulut koşusunda EXP_GCS_005 "7 rover mesajı WebSocket'e ulaşmadı" dedi; bu bulut ortamının bilinen durumu (GS-MISSION-DB-001'de DB açık ve kapalı aynıydı), Mac koşuları geçiyor.

## Sonraki adım

TURAN uyanınca: `ground_station/gateways/gazebo.env` doldurulur, 8000'deki backend kapatılır, `uv run --project ground_station/backend python ground_station/tools/turan_day.py`. Çıkan değer `.env`'e `GS_NO_ANSWER_S=<değer>` olarak yazılır ve bu tablo doldurulur.

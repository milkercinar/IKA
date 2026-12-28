# TURAN günü (gazebo), 20261228_0956 UTC

Ground Station'ın Gazebo tekrarları (TESLIM H2, H11). TURAN'da hiçbir şey durdurulmadı;
yalnız küçük simülasyon komutları gönderildi. EXP_GCS_008 Gazebo'da bilerek tekrarlanmadı
(rover sürecini öldürmeyi gerektirir). Simülasyon kanıtıdır, güvenlik iddiası değildir.

| Adım | Sonuç | Ayrıntı |
| --- | --- | --- |
| 1 EXP_GCS_007 bağlantı denetimi | GEÇTİ | 5/5 geçti |
| 2 Ayrı backend (port 8010) | GEÇTİ | broker bağlı, rover konumu geliyor |
| 3 EXP_GCS_009 yanıt süresi (H2) | GEÇTİ | en yavaş 0.156 sn, önerilen GS_NO_ANSWER_S=10 |
| 4 EXP_GCS_005 eşitlik + gecikme (H11) | GEÇTİ | Commands: 10/10 answered, command -> answer p50 98.3 ms p95 101.2 ms; stop -> cancelled p95 98.0 ms |
| 5 EXP_GCS_006 demo (H11) | KALDI | 10/13 geçti; kalan: D5 Tarama rotası ve şüpheli nokta ekranda; D7 Tespit mesajları geliyor (kamera kutuları); D11 Olay kaydı demo adımlarını yazdı |
| 5 EXP_GCS_006 errors (H11) | GEÇTİ | 12/12 geçti |

Önerilen ayar: `.env` içine `GS_NO_ANSWER_S=10` (en yavaş yanıtın 2 katı, en az 10).

# EXP_NAV_026: Teşhis — 30° etek sıkışması da Nav2 dolgu kilidi mi?

## Deney Başlığı

`test_sim_terrain_slopes`'ta 30° tepe hedefinden gerekçeli vazgeçtikten sonra `d_30deg_teleop` etek hedefi zaman zaman `status 6` ile düşüyordu ("30° etek sıkışması"). Bu kayıt, düşüşlerin EXP_NAV_025'te bulunan dolgu kilidiyle aynı olup olmadığını inceler.

Dolgu kilidi: araç yerinde dönerken burnunu Nav2'nin 0.1 m dolgusunun içine sokuyor. Nav2 duran aracı çarpışmada sayıyor; `spin` ve `backup` "Collision Ahead" ile hemen düşüyor.

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-08.
- Dayanak: iş sırası (çukur payı → 15° tepe kilidi → 30° etek sıkışması) ve "tamamdır devam et" (~12:31).
- Mod: `SIMULATION_ONLY`. Yeni koşu yok; var olan günlükler.

## Geriye dönük çözümleme (2026-12-08 12:32)

`~/ika_r18_runs` altındaki eğim günlükleri. 30° tepe vazgeçişinden sonraki "Collision Ahead" ve "backup failed" satırları sayıldı.

| Seri | Etek düşüşü | Düşüşlerde "backup failed" |
|---|---|---|
| `loc002/reg`, `loc003/reg`, `loc004/slopes`, `nav024/reg` (dolgusuz kapı) | 6 | 6'sında da 3 kez |
| `loc005/reg`, `nav020/runs` (dolgusuz kapı, başarılı koşular) | 0 / 10 | başarılılarda 0–1 |
| `nav025/reg` (dolgulu kapı) | 0 / 5 | 0 (5 koşunun hiçbirinde) |

- Düşüşlerin ikisinde (`loc002` 1, `loc003` 2) yaklaşma 24 m. Araç 30° bölgesine hiç varmamıştı; bunlar ayrıca tepe kilidi ya da erken takılma olabilir.
- Örnek, `nav024/reg` koşu 4: vazgeçişten sonra `backup` üç kez anında düştü, `spin` "Collision Ahead" verdi. Kapı "turning sweep at (9.2, 14.8)" yazdı.

**Yorum (doğrulanmadı):** 30° etek düşüşleri büyük olasılıkla aynı dolgu kilidi. EXP_NAV_025 ile `develop`'a giren dolgulu dönüş taraması (`b175a2d`) bunu da gidermiş olabilir. 5 koşu kanıt değildir.

## Doğrulama ölçütü (koşulardan önce sabit, 2026-12-08 12:32)

- **Veri:** `develop` `b175a2d` ya da sonrası, dolgulu kapıyla yapılan sonraki eğim koşuları. EXP_LOC_006 dahil, en az 15 koşu.
- **Ölçüt:** "backup failed" izli etek düşüşü 0.
- Başka sebepli etek düşüşleri (yaklaşma > 4.5 m, tepe kilidi) ayrıca sayılır ve raporlanır.
- 15 koşuda 0 ise "30° etek sıkışması giderildi" denir. Değilse yeni teşhis açılır.

# Kişi Bazlı AI Faaliyet Hafızası

Bu klasör, teknik alan günlüklerinden ayrı olarak **hangi insan adına hangi AI işinin yapıldığını** kaydeder. Amaç, herhangi bir AI sohbetinin “İlker en son ne yaptı?”, “Zeynep için hangi işler tamamlandı?” veya “Oğuzhan’ın açık AI işi neydi?” sorularına dosyalardan doğrudan ve kanıtlı cevap verebilmesidir.

Global current-state warning: 2026-10-25 itibarıyla kısmi tank/drive/battery/compute/RC platformu `reported_present_unverified`, major sensors/detector/network absent ve mod simulation-primary physical pre-integration'dır. Kişi geçmişi veya target date selection/receipt/verification kanıtı değildir. Her AI önce `docs/03_hardware/CURRENT_HARDWARE_STATE.md` dosyasını okur.

## İki Hafıza Katmanı

- `workspaces/<alan>/`: Teknik alanın ortak durumu, active task, worklog ve handoff kayıtlarıdır.
- `people/<person_id>/AI_WORKLOG.md`: Belirli insan adına AI tarafından yapılan işlerin kişi-merkezli, ayrıntılı ve newest-first indeksidir.

Birbirlerinin yerine geçmezler. Bir görev hem teknik workspace kayıtlarını hem de gerçek insan sahibinin kişisel AI günlüğünü günceller.

## Zorunlu AI Akışı

1. Kullanıcının/görev sahibinin kimliğini `people/registry.yaml` içinden çöz.
2. İlgili `PROFILE.md` ve `AI_WORKLOG.md` dosyasını işe başlamadan oku.
3. İnsan sahibi belli değilse kişiye iş uydurma; `people/_unassigned/` kullan ve workspace görevini de `workspaces/_unassigned/` altında kaydet.
4. Görev bitmeden önce `AI_WORKLOG.md` içindeki `AI_WORKLOG_ENTRIES_START` işaretinin hemen altına yeni kaydı ekle. En yeni kayıt her zaman üstte olur.
5. Aynı görev birden fazla gerçek insan adına yapıldıysa her kişinin günlüğüne ayrı kayıt ekle; her kayıtta o kişinin katkı/sahiplik rolünü açıkla.
6. Teknik workspace `WORKLOG.md` ve kişi `AI_WORKLOG.md` aynı task ID ile birbirine bağlanır.
7. Kayıt; kullanılan AI'yı, yapılan işi, değişen dosyaları, kararları, testleri, branch/commit'i, çalıştırılmayan testleri, açık riskleri ve sonraki adımı içermeden görev kapanmaz.
8. AI tarafından yapılan işi insan bizzat yapmış gibi yazma. `İşi yapan` ve `İnsan sahibi` alanları ayrıdır.
9. Eski kayıtları sessizce silme veya yeniden yazma. Maddi hata varsa yeni bir `CORRECTION` kaydı ekle.
10. Kişisel günlük değişikliği aynı feature branch/PR içinde `origin/develop`a ulaşır; yalnız yerel kayıt paylaşılmış sayılmaz.

## Kişi MVP Planı

Bir kişinin işleri sıralı MVP'lere bölündüyse plan `people/<person_id>/MVP_PLAN.md` dosyasında durur ve `registry.yaml` içinde `mvp_plan` alanıyla kaydedilir. Planda tek bir `Current MVP:` satırı, durum tablosu ve her MVP için kabul kriterli bir bölüm bulunur. AI oturum başında `python3 scripts/show_person_history.py <kişi>` ile o anki MVP'yi ve son günlük kaydını görür, yalnız o MVP üzerinde çalışır ve oturum sonunda planı günceller. `validate_person_history.py` tablo, bölüm ve işaretçi tutarlılığını CI'da denetler. Planlar: [Oğuzhan](oguzhan_elmas/MVP_PLAN.md), [İlker](mustafa_ilker_cinar/MVP_PLAN.md).

## “En Son Ne Yaptı?” Sorgusu

AI önce `registry.yaml` ile kişiyi bulur, sonra o kişinin `AI_WORKLOG.md` dosyasında işaretin altındaki ilk gerçek `##` kaydını okur. Gerekirse aynı task ID ile teknik workspace `WORKLOG.md` ve Git commit'i çapraz kontrol eder. `NO_ACTIVITY_RECORDED` varsa kişinin kendisine atanmış tamamlanmış AI işi henüz yoktur; ortak alan dokümantasyonu kişiye mal edilmez.

## Klasörler

| Kişi ID | İnsan | Kişisel AI günlüğü |
| --- | --- | --- |
| `oguzhan_elmas` | Oğuzhan Elmas | [AI_WORKLOG.md](oguzhan_elmas/AI_WORKLOG.md) |
| `mustafa_ilker_cinar` | Mustafa İlker Çınar | [AI_WORKLOG.md](mustafa_ilker_cinar/AI_WORKLOG.md) |
| `baran_azabagaoglu` | Baran Azabağaoğlu | [AI_WORKLOG.md](baran_azabagaoglu/AI_WORKLOG.md) |
| `zeynep_cakir` | Zeynep Çakır | [AI_WORKLOG.md](zeynep_cakir/AI_WORKLOG.md) |
| `nisa_koyak` | Nisa Koyak | [AI_WORKLOG.md](nisa_koyak/AI_WORKLOG.md) |
| `ahmet_bagci` | Ahmet Bağcı | [AI_WORKLOG.md](ahmet_bagci/AI_WORKLOG.md) |
| `sumeyye` | Sümeyye Sultan Çetinkaya | [AI_WORKLOG.md](sumeyye/AI_WORKLOG.md) |
| `tuna_cakar` | Tuna Çakar | [AI_WORKLOG.md](tuna_cakar/AI_WORKLOG.md) |
| `_unassigned` | İnsan sahibi henüz bilinmeyen iş | [AI_WORKLOG.md](_unassigned/AI_WORKLOG.md) |

Yeni ekip üyesi eklenirken `registry.yaml`, kişi klasörü, `PROFILE.md`, `AI_WORKLOG.md`, ekip tablosu ve validator birlikte güncellenir.

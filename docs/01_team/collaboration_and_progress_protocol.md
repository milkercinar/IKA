# Collaboration and Progress Protocol

Bu protokol, ekip üyelerinin ve onlar adına çalışan AI araçlarının ilerlemeyi kaybetmeden ve aynı dosyalarda gereksiz çakışma oluşturmadan çalışmasını sağlar.

Rutin rol işi ve yeşil CI sonrası `develop` teslimi için Oğuzhan'ın kişisel onayı aranmaz; çapraz arayüz/safety ve release kapıları [DECISION_AUTHORITY.md](DECISION_AUTHORITY.md) içindedir. Handoff bir koordinasyon kaydıdır, otomatik izin isteme veya işi durdurma gerekçesi değildir.

## Tek Gerçek Kaynaklar

Proje geneli için:

- Güncel üst seviye durum: [../../PROJECT_STATUS.md](../../PROJECT_STATUS.md)
- Mimari kararlar: [../../DECISIONS.md](../../DECISIONS.md)
- Haberleşme sözleşmesi: [../10_interfaces_protocols/ROVER_COMMUNICATION_INTERFACE_V1.md](../10_interfaces_protocols/ROVER_COMMUNICATION_INTERFACE_V1.md)

Teknik bölüm bazında:

- Güncel seviye: `workspaces/<alan>/STATUS.md`
- O anda yapılan iş ve insan görev sahibi: `workspaces/<alan>/ACTIVE_TASK.md`
- Tarihçe: `workspaces/<alan>/WORKLOG.md`
- Başka bölüme/kişiye aktarım: `workspaces/<alan>/HANDOFF.md`

Kişi bazında:

- Kimlik/alias kaynağı: `people/registry.yaml`
- Sabit rol ve sınır: `people/<person_id>/PROFILE.md`
- O kişi adına AI tarafından yapılan ayrıntılı işler: `people/<person_id>/AI_WORKLOG.md`

Teknik workspace hafızası ile kişi hafızası farklı soruları cevaplar ve ikisi de zorunludur. Workspace “sistemin bu alanında ne oldu?”, kişi günlüğü “bu insan adına hangi AI işi yapıldı?” sorusunu cevaplar.

## Görev Başlangıcı

AI veya ekip üyesi düzenleme yapmadan önce:

1. Dirty/aktif işi koruyarak `git status` kontrol eder; temiz yeni görevde `bash scripts/sync_develop.sh` ile `origin/develop` baseline'ını yükler.
2. [GIT_WORKFLOW.md](../04_software/GIT_WORKFLOW.md), proje bağlamı ve ilgili alan dokümanlarını okur.
3. Görevin teknik bölümünü ve insan görev sahibini belirler; `people/registry.yaml` ile kişi ID'sini çözüp o kişinin `PROFILE.md` ve en yeni `AI_WORKLOG.md` kaydını okur.
4. Güncel `develop`tan görev feature branch'ini açar.
5. Sorumlu bölümün `ACTIVE_TASK.md` dosyasını `ACTIVE` yapar.
6. Amaç, kapsam, görev sahibi, planlanan dosyalar, AI aracı ve ilk sonraki adımı yazar.
7. Diğer bütün `ACTIVE_TASK.md` dosyalarında aynı dosya veya bileşenin sahiplenilmediğini kontrol eder.

Sorumlu bölüm veya kişi belli değilse görev uydurularak atanmaz; `workspaces/_unassigned/` ve `people/_unassigned/` altında kaydedilir.

## Çalışma Sırasında

Her küçük dosya kaydı ayrı günlük maddesi olmak zorunda değildir. Aşağıdakiler anlamlı kontrol noktasıdır ve kaydedilmelidir:

- Tasarım veya yaklaşım kararı verildi.
- Yeni dosya, node, ekran, model, dünya veya test senaryosu tamamlandı.
- Interface veya bağımlılık değişti.
- Test çalıştırıldı ve sonuç alındı.
- Engel ortaya çıktı.
- Başka ekip üyesinden girdi gerekli hale geldi.

Her kontrol noktasında `ACTIVE_TASK.md` içindeki mevcut durum, son doğrulama ve sonraki adım güncellenir. Kalıcı sonuç oluştuysa `WORKLOG.md` kaydı da eklenir.

## Görev Sonu

Görev bitince:

1. `STATUS.md` içindeki tamamlanan, devam eden, sıradaki ve engel alanlarını güncelle.
2. `WORKLOG.md` içine tarihli sonuç kaydı ekle.
3. Başka bir kişiye teslim, bağımlılık veya soru varsa `HANDOFF.md` içine yaz.
4. Proje genelini etkiliyorsa `PROJECT_STATUS.md` dosyasını güncelle.
5. Karar oluştuysa `DECISIONS.md` içine kaydet.
6. Interface değiştiyse interface belgesi ve örnek mesajları birlikte güncelle.
7. `people/<person_id>/AI_WORKLOG.md` dosyasına `AI_WORKLOG_ENTRIES_START` işaretinin hemen altına, `people/_template/AI_WORKLOG_ENTRY_TEMPLATE.md` alanlarını dolduran newest-first kayıt ekle. Birden fazla gerçek sahip varsa her kişiye ayrı kayıt; ortak rol var diye otomatik çoğaltma yoktur.
8. Feature branch'i review/test sonrası `develop`a entegre et, `origin/develop`a push et ve integrated commit'i hem teknik hem kişisel kayıtta belirt. Ağ/auth yoksa `LOCAL_ONLY_NOT_SHARED` yaz.
9. `ACTIVE_TASK.md` durumunu gerçek paylaşım durumuna göre `DONE`, `BLOCKED` veya `IDLE` yap.

## Durum Değerleri

- `IDLE`: Aktif görev yok.
- `ACTIVE`: Çalışma sürüyor.
- `BLOCKED`: Engel açıkça yazılmış ve ilerleme için dış girdi gerekiyor.
- `DONE`: Son görev tamamlandı; ayrıntı iş günlüğüne işlendi.
- `PAUSED`: Bilinçli olarak beklemeye alındı; yeniden başlatma şartı yazılmalı.

## Kayıt Doğruluğu

- AI'nın ürettiği değişiklik `AI aracı` alanında açıkça belirtilir.
- İnsan tarafından doğrulanmayan sonuç `insan tarafından doğrulandı` şeklinde yazılmaz.
- Planlanan iş tamamlanmış gibi gösterilmez.
- Test çalıştırılmadıysa `çalıştırılmadı` yazılır.
- Bilinmeyen kişi, tarih veya teknik değer `TBD` kalır.
- Kişisel kayıt AI'nın yaptığı işi insan yapmış gibi göstermeyecek şekilde `İnsan sahibi` ile `İşi yapan` alanlarını ayırır.
- Kişisel günlükler newest-first ve append-only kabul edilir; maddi hata sessizce değiştirilmez, yeni `CORRECTION` kaydı eklenir.

## Devir Kaydı

Bir devir kaydı şu bilgileri içermelidir:

- Gönderen ve beklenen alıcı.
- İstenen karar veya eylem.
- İlgili dosya/interface.
- Mevcut durum ve doğrulama.
- Kabul ölçütü.
- Engel veya son tarih; yalnızca gerçekten biliniyorsa.

Devir tamamlanınca alıcı bölüm sonucu kendi günlüğüne yazar; gönderen de kaydı `CLOSED` yapar.

## Tamamlanma Tanımı

Bir görev ancak çıktı oluşturulduğunda, uygun ölçüde doğrulandığında, teknik bölüm alanındaki kayıtlar ve gerçek insan sahibinin kişisel AI günlüğü güncellendiğinde ve paylaşılması gereken commit `origin/develop` üzerinde doğrulandığında ekipçe tamamlanmış kabul edilir. AI sohbeti bu kayıtlar yazılmadan final cevap vermez. `main` promotion bu görev kapanışından ayrı, yetkili ve daha güçlü kabul kriterli bir release işlemidir.

Her kapanış kaydında zorunlu alanlar:

- Değiştirilen/oluşturulan dosyalar.
- Gerçekte çalıştırılan test/doğrulamalar ve ortamı (host/container, Fake/Gazebo/real).
- Çalıştırılmayan önemli testler.
- Açık hata, risk ve `TBD` konuları.
- Tek ve uygulanabilir sonraki adım.
- Handoff gerekiyorsa hedef kişi/alan ve kabul ölçütü.

Interface değiştiyse görev, ADR + canonical docs + machine-readable registry + JSON Schema/examples + contract tests birlikte güncellenmeden kapatılamaz.

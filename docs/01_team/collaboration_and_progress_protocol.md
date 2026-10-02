# Collaboration and Progress Protocol

Bu protokol, ekip üyelerinin ve onlar adına çalışan AI araçlarının ilerlemeyi kaybetmeden ve aynı dosyalarda gereksiz çakışma oluşturmadan çalışmasını sağlar.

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

## Görev Başlangıcı

AI veya ekip üyesi düzenleme yapmadan önce:

1. Proje bağlamını ve ilgili alan dokümanlarını okur.
2. Görevin teknik bölümünü ve insan görev sahibini belirler.
3. Sorumlu bölümün `ACTIVE_TASK.md` dosyasını `ACTIVE` yapar.
4. Amaç, kapsam, görev sahibi, planlanan dosyalar, AI aracı ve ilk sonraki adımı yazar.
5. Diğer bütün `ACTIVE_TASK.md` dosyalarında aynı dosya veya bileşenin sahiplenilmediğini kontrol eder.

Sorumlu bölüm veya kişi belli değilse görev uydurularak atanmaz; `workspaces/_unassigned/` altında kaydedilir.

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
7. `ACTIVE_TASK.md` durumunu `DONE`, `BLOCKED` veya `IDLE` yap.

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

Bir görev ancak çıktı oluşturulduğunda, uygun ölçüde doğrulandığında ve teknik bölüm alanındaki kayıtlar güncellendiğinde tamamlanmış kabul edilir. AI sohbeti bu kayıtlar yazılmadan final cevap vermez.

Her kapanış kaydında zorunlu alanlar:

- Değiştirilen/oluşturulan dosyalar.
- Gerçekte çalıştırılan test/doğrulamalar ve ortamı (host/container, Fake/Gazebo/real).
- Çalıştırılmayan önemli testler.
- Açık hata, risk ve `TBD` konuları.
- Tek ve uygulanabilir sonraki adım.
- Handoff gerekiyorsa hedef kişi/alan ve kabul ölçütü.

Interface değiştiyse görev, ADR + canonical docs + machine-readable registry + JSON Schema/examples + contract tests birlikte güncellenmeden kapatılamaz.

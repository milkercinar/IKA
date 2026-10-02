# Ortak Entegrasyon Alanı

Önce [CONTRACT_USAGE.md](CONTRACT_USAGE.md) okunur.

Bu klasör yalnızca birden fazla alt sistemin aynı senaryoda birlikte doğrulandığı planlı entegrasyon çalışmaları içindir. Günlük kişisel geliştirme burada yapılmaz.

Kurallar:

- `ACTIVE_TASK.md` içinde tek bir entegrasyon koordinatörü yazılı olmalıdır.
- Katılımcılar ve dokunulacak ortak dosyalar önceden listelenmelidir.
- Gazebo `integration` profili kullanılmalıdır.
- Tek world, tek `/clock` ve tek ortak rover entity'si bulunmalıdır.
- Test sonucu bu alanın `WORKLOG.md` dosyasına ve katılımcıların kendi günlüklerine yazılmalıdır.
- Kalıcı interface değişikliği varsa interface belgesi, örnek mesajlar ve karar kaydı birlikte güncellenmelidir.

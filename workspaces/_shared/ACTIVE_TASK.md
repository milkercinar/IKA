# Aktif Görev - Ortak Entegrasyon

Status: DONE

- Son güncelleme: 2026-10-25
- İnsan sorumlu: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas
- Görev kimliği: `DEADLINES-PDF-015`
- Amaç: 26 Ekim 2026 - 31 Ocak 2027 dönemine ait, her rol alanı ayrı ve alanlar arası teslim haftaları eşleşen işaretlenebilir `deadlines.pdf` oluşturmak.
- Ortak bileşen: Takvim artefaktı ve ortak entegrasyon kapıları; frozen ROS/MQTT/TF sözleşmeleri değişmez.
- Planlanan dosyalar: root `deadlines.pdf`, shared teknik kayıtlar ve Oğuzhan kişisel AI günlüğü.
- Mevcut kontrol noktası: 11 sayfalık alan bazlı PDF üretildi; 14 hafta, 5 rol alanı ve 12 ortak kapı içerir. R2 implementation yapılmadı.
- Son doğrulama: PDF 11 sayfa, 152 boş interaktif checkbox/form alanı ve 152 widget; 11 sayfa render edildi, seçili sayfalar görsel incelendi. Statik validatorlar, beş runtime profili, Compose base+override ve diff check geçti; implementation commit `54681e9` feature/develop CI `40226548310`/`40226596425` başarılı.
- Sonraki adım: Ayrı gerçek sahipli R2 ve alan görevleri kendi workspace'lerinde açılır; bu PDF görevleri yapılmış saymaz.
- Engel: Resmi okul teslim tarihi ve büyük donanımın gerçek teslim kanıtı TBD; takvim hedef varsayımları PDF'de açık yazılır.
- Çakışma kontrolü: AI-BASELINE-001 AI workspace'te aktiftir; bu görev onun dosyalarını değiştirmez. Rover Core R2 sıradadır, uygulamasına dokunulmaz.

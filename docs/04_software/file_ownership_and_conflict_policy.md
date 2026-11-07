# File Ownership and Conflict Policy

Amaç, herkesin kendi alanında hızlı ilerlemesini sağlarken ortak interface ve entegrasyon dosyalarında sessiz çakışmaları önlemektir.

Alan sahiplerinin rutin karar ve `develop` teslimi için kaptan onayı gerekmez; paylaşılan interface kararı ilgili producer/consumer sahiplerinin ADR/uyumluluk çalışmasıdır. [Yetki matrisi](../01_team/DECISION_AUTHORITY.md) geçerlidir.

## Alan Sahipliği

| Alan | Varsayılan çalışma klasörü | İnsan sorumlu |
| --- | --- | --- |
| Otonomi, ROS2, Gazebo ana entegrasyonu, sürücüler | `workspaces/rover_core/` | Oğuzhan |
| AI/perception çalışmaları | `workspaces/ai_perception/` | İlker + Baran; görev sahibi her işte yazılır |
| Elektrik/elektronik çalışmaları | `workspaces/electrical_electronics/` | Nisa Koyak |
| Ground Station, backend, IoT | `workspaces/ground_station/` | Zeynep |
| Mekanik, CAD, mount, üretim ve as-built kaydı | `workspaces/mechanical/` | Ahmet Bağcı (Mechanical Lead); Sümeyye Sultan Çetinkaya Ahmet'in ekibinde |
| Akademik inceleme ve geri bildirim | Şimdilik ayrı workspace yok | Tuna Çakar Hoca |
| Sahibi netleşmemiş işler | `workspaces/_unassigned/` | TBD |
| Koordineli uçtan uca entegrasyon | `workspaces/_shared/` | Oturum için atanacak tek koordinatör |

## Paylaşılan Kritik Alanlar

Aşağıdaki alanlar bölüm klasörü değildir ve değişiklikleri koordinasyon gerektirir:

- `interfaces/`
- `docs/10_interfaces_protocols/`
- Ortak `ros2_ws/`, `ground_station/` ve `ai/` ürün klasörleri.
- Kabul edilmiş BOM, canonical CAD handoff, URDF/Xacro ve Gazebo model dosyaları.
- Kök proje durumu ve karar dosyaları.

Bu dosyalarda kalıcı değişiklik yapmadan önce bütün `workspaces/*/ACTIVE_TASK.md` dosyaları kontrol edilir. Aynı dosya veya aynı sözleşme başka bir `ACTIVE` görevde listelenmişse ikinci bölüm doğrudan düzenleme yapmaz; kendi alanında öneri hazırlar ve `HANDOFF.md` kaydı açar.

Önerilen hızlı kontrol:

```bash
rg -n "^(Status: ACTIVE|- Planlanan dosyalar:|- Ortak bileşen:)" workspaces/*/ACTIVE_TASK.md
```

## Dosya Sınırları

- Bölüm deneyleri yalnızca ilgili teknik bölüm klasöründe tutulur.
- Ortak dosyaya kopyalanan çıktının hangi bölüm kaynağından geldiği iş günlüğünde belirtilir.
- Aynı işin iki bağımsız kopyası kalıcı doğru kaynak olarak tutulmaz.
- Başka bölümün `STATUS.md`, `WORKLOG.md` veya `ACTIVE_TASK.md` dosyası sessizce değiştirilmez; yapılan koordinasyon açıkça yazılır.
- `sources/` mevcutsa dış referans alanıdır; görev açıkça gerektirmedikçe değiştirilmez.

## Git Kullanımı

- Her görev ayrı branch veya worktree üzerinde yürütülmelidir.
- Branch adı teknik bölümü ve görevi ifade etmelidir: `feature/autonomy-*`, `feature/ai-*`, `feature/ground-station-*`, `feature/simulation-*`, `feature/mechanical-*` veya `feature/electrical-*`.
- Yeni görev temiz/güncel `origin/develop`tan açılır; `scripts/sync_develop.sh` dirty worktree'de çalışmayı reddeder.
- Yeni feature geliştirmesi doğrudan `main` veya `develop` üzerinde yapılmaz. İlgili test ve hafıza kayıtları tamamlanınca feature branch review edilerek `develop`a merge edilir ve `origin/develop`a push edilir.
- Yalnız yerel commit veya yalnız feature branch push'u ortak baseline değildir. Başka insanların/AI sohbetlerinin işi normal başlangıç akışında görmesi için commit `origin/develop` üzerinde bulunmalıdır.
- `main` yalnız `develop`tan, atanmış release coordinator tarafından ve release-scope acceptance tamamlanınca güncellenir. Günlük çalışma, yarım entegrasyon, direct feature push ve force-push `main`e gitmez.
- Ortak branch üzerinde birden fazla AI'nın doğrudan eşzamanlı değişiklik yapması engellenmelidir.
- Entegrasyon öncesi ilgili alan testleri ve dokümantasyon kayıtları tamamlanmalıdır.

Tam komut, hata ve release kriterleri için [GIT_WORKFLOW.md](GIT_WORKFLOW.md) canonical kaynaktır.

## Binary ve Üretilen Dosyalar

CAD, mesh, model ağırlığı ve benzeri binary dosyalarda satır bazlı birleştirme mümkün değildir. Canonical mekanik kaynak için tek aktif sahip Ahmet Bağcı veya onun açıkça atadığı ekip üyesidir; kaynak sürüm, dışa aktarılan format, BOM revizyonu ve tarih `workspaces/mechanical/WORKLOG.md` içinde kayıtlı olmalıdır. Oğuzhan'ın ekibi CAD geometrisini doğrudan değiştirmez; simülasyon için gerekli sadeleştirme/mesh dönüşümlerini ayrı türetilmiş dosya olarak ve kaynak revizyonunu belirterek yapar. Log, build, rosbag, model ağırlığı ve veri seti çıktıları kaynak kontrolüne alınmadan önce saklama politikası ayrıca kararlaştırılmalıdır.

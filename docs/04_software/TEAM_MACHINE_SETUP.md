# Ekip Bilgisayarı Kurulumu ve Günlük Git Akışı

Status: Canonical. Her ekip üyesi ve onun adına çalışan her AI bu dosyayı uygular. Branch rolleri ve release kuralları [GIT_WORKFLOW.md](GIT_WORKFLOW.md) içindedir; bu dosya aynı akışın bilgisayar başındaki adımlarıdır.

Kısa özet:

```text
develop'tan feature branch aç -> çalış/test et -> feature branch'i push et
-> CI (validate) yeşil -> develop'a PR -> merge -> feature branch silinir
main'e yalnız Oğuzhan veya yazılı atanmış release coordinator, release kabulünden sonra terfi ettirir
```

Her alan sahibi yeşil CI sonrası kendi feature PR'ını `develop`a onay beklemeden entegre edebilir. Bu, `main` release yetkisi değildir. Ayrıntı: [DECISION_AUTHORITY.md](../01_team/DECISION_AUTHORITY.md).

## 1. İlk Kurulum (her bilgisayarda bir kez)

### 1.1 GitHub erişimi

- Repo private'dır. Oğuzhan'ın gönderdiği collaborator davetini e-postadan veya <https://github.com/oguzhanelmas0/IKA/invitations> adresinden **kabul et**. Kabul edilmeyen davet erişim vermez.
- Bilgisayarın GitHub'a bağlanabilmeli. İki yoldan biri yeterlidir:
  - **SSH (önerilen):** `ssh-keygen -t ed25519`, sonra `~/.ssh/id_ed25519.pub` içeriğini GitHub → Settings → SSH and GPG keys → New SSH key olarak ekle. Test: `ssh -T git@github.com`
  - **HTTPS:** `gh auth login` çalıştır, HTTPS seç ve tarayıcıdan onayla. Git parolası olarak hesap şifresi kullanılmaz.

### 1.2 Git kimliği

```bash
git config --global user.name "Ad Soyad"
git config --global user.email "<github-id>+<kullanici>@users.noreply.github.com"
```

Noreply adresini GitHub → Settings → Emails sayfasından al.

### 1.3 Repo'yu al

Hiç klonlamadıysan:

```bash
git clone git@github.com:oguzhanelmas0/IKA.git
cd IKA
```

Varsayılan branch `develop` olduğu için klon doğrudan `develop`ta açılır. Zip olarak indirilen kopya güncellenmez; mutlaka `git clone` kullan.

Daha önce klonladıysan (eski kopyada yalnız `main` görünüyorsa):

```bash
cd IKA
git status                 # commit edilmemiş değişiklik var mı?
# varsa önce kaybetmemek için:  git switch -c feature/<alan>-eski-calisma && git add -A && git commit -m "wip: eski yerel çalışma"
git fetch --prune origin
git switch develop         # yerel develop'u origin/develop'u takip edecek şekilde oluşturur
git pull --ff-only
```

### 1.4 Kişisel runtime profili

ROS/Gazebo/Fake Rover ile çalışan herkes kendi profilini kopyalar; başkasınınkini kullanmaz:

```bash
cp compatibility/env/<ilker|baran|zeynep|oguzhan>.env.example .env
bash compatibility/validate_runtime_env.sh .env
```

`.env` Git tarafından yok sayılır ve asla commit edilmez. Mekanik ekip ve advisor ROS çalıştırmıyorsa bu adımı atlayabilir.

### 1.5 VS Code

- Settings → `git.autofetch` → açık. Böylece başkalarının push ettiği branch'ler otomatik görünür.
- (İsteğe bağlı) `gh auth login`: AI'nın CI sonucunu okuyabilmesi ve PR açabilmesi için. Bir kez yapılır; kalıcıdır.

### 1.6 Kurulumu doğrula

```bash
bash scripts/check_dev_setup.sh
```

Bu script hiçbir şeyi değiştirmez; yalnız okur ve `git fetch` yapar. `FAIL` satırı kalmayana kadar düzelt. `WARN` satırları öneridir.

## 2. Her Çalışma Oturumunun Başı (insan ve AI)

```bash
bash scripts/check_dev_setup.sh     # kurulum ve senkron durumu
bash scripts/sync_develop.sh        # temizse develop'a geçer ve origin/develop'u çeker
git switch -c feature/<alan>-<gorev>
```

Alan önekleri: `feature/autonomy-*`, `feature/simulation-*`, `feature/ai-*`, `feature/ground-station-*`, `feature/mechanical-*`, `feature/electrical-*`, `feature/shared-*`.

Yarım kalmış bir feature branch'inde devam ediyorsan `sync_develop.sh` çalıştırma; bunun yerine `git fetch origin && git merge origin/develop` ile güncel ol. Script kirli çalışma ağacında zaten çalışmayı reddeder.

Ardından rolün `workspaces/<alan>/ACTIVE_TASK.md` kaydını aç ([AGENTS.md](../../AGENTS.md)).

## 3. İşi Teslim Etmek

```bash
# 1. kontroller (ilgili olanlar) ve kayıtlar güncel
python3 interfaces/tests/validate_examples.py
python3 interfaces/tests/validate_repository.py
python3 interfaces/tests/validate_ros_contract.py
python3 interfaces/tests/validate_team_workflow.py

# 2. develop'taki yeniliklerle güncel ol
git fetch origin && git merge origin/develop

# 3. commit + feature branch push
git add <dosyalar>
git commit -m "<tür>: <kısa açıklama>"
git push -u origin feature/<alan>-<gorev>

# 4. develop'a pull request
gh pr create --base develop --fill      # veya GitHub web arayüzünden
gh pr checks --watch                    # validate yeşil olmalı
gh pr merge --merge --delete-branch     # yeşilse merge et ve branch'i sil
```

Merge sonrası:

```bash
bash scripts/sync_develop.sh     # yerel develop'u güncelle
git branch -d feature/<alan>-<gorev>
```

Worklog'a entegre olan `develop` commit ID'sini yaz. İş ancak commit `origin/develop` üzerinde görünüyorsa paylaşılmış sayılır. Ağ veya yetki sorunu varsa `ACTIVE_TASK.md` içinde `LOCAL_ONLY_NOT_SHARED` ve bekleyen branch/commit yazılır.

## 4. Yapılmayacaklar

- `main`'e push etme ve `main`'e PR açma. `main`'i yalnız Oğuzhan `develop`tan terfi ettirir.
- `develop` veya `main` üzerinde doğrudan çalışma; her iş bir feature branch'tedir.
- `git push --force`, `git reset --hard`, başkasının branch'ini silme veya yeniden yazma.
- Başkasının `.env` profilini kullanma; `.env`, token veya anahtar commit etme.
- CI kırmızıyken merge etme.

## 5. AI Kontrol Listesi

Bir AI oturumu, kullanıcıdan istemesini beklemeden şunları yapar ve sonucu kullanıcıya bildirir:

1. `bash scripts/check_dev_setup.sh` çalıştırır. `FAIL` varsa iş başlatmaz; kullanıcıya bu dosyadaki ilgili adımı gösterir.
2. Çalışma ağacı temizse `bash scripts/sync_develop.sh` çalıştırır ve `develop` commit ID'sini not eder. Kirliyse branch değiştirmez; önce `git status` ve `ACTIVE_TASK.md` ile durumu kullanıcıya sorar.
3. `main` veya `develop` üzerindeyse düzenlemeden önce `feature/<alan>-<gorev>` açar.
4. Teslimde Bölüm 3'ü uygular. `gh` oturumu yoksa PR'ı kullanıcıya bırakır ve gereken komutu verir.
5. Görevi kapatmadan önce `people/registry.yaml` içindeki gerçek insan sahibinin `people/<person_id>/AI_WORKLOG.md` dosyasına ayrıntılı kayıt ekler. İlker/Baran veya Ahmet/Sümeyye ortak teknik workspace kullansa bile kişi günlüklerini birleştirmez; Zeynep ve Nisa kendi alanlarının tek aktif sahipleridir.
6. Aşağıdakini doğrular ve teknik + kişisel worklog'a yazar:

   ```bash
   git fetch origin
   git branch -r --contains <commit>     # origin/develop listede olmalı
   ```

7. Kurallarla çelişen bir istek gelirse (örneğin "main'e push et") Oğuzhan'ın release yetkisini hatırlatır ve uygulamaz.

## 6. Sık Sorunlar

| Belirti | Çözüm |
| --- | --- |
| VS Code'da yalnız `main` ve eski commit'ler görünüyor | `git fetch --prune origin` sonra `git switch develop` ve `git pull --ff-only` |
| `Repository not found` / 404 | Collaborator daveti kabul edilmemiş veya yanlış GitHub hesabı |
| `Permission denied (publickey)` | SSH anahtarı GitHub'a eklenmemiş; Bölüm 1.1 |
| `protected branch` / `required status check` hatası | `develop`/`main`'e doğrudan push edilmiş. Feature branch'i push et ve PR aç |
| `sync_develop.sh` "worktree is not clean" diyor | Değişiklikleri bir feature branch'e commit et; script hiçbir şeyi silmez |
| PR'da `validate` kırmızı | Actions sekmesindeki hatayı düzelt, aynı branch'e tekrar push et |
| `.env` profili geçersiz | `cp compatibility/env/<kisi>.env.example .env` ile yeniden kopyala; tek alanı elle değiştirme |

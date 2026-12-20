# EXP_NAV_040: Başlangıç kilidi düzeltmesi v2 (`6bbe200`), ikinci ve son deneme

## Deney Başlığı

**Neden ikinci kez:**
- EXP_NAV_039 çukur koşu 2'de düştü. Düşüş adayın dokunmadığı yerden geldi: rampa inişinden sonra 0.45 m konum hatası, `c_below_cliff` hedefe 0.64 m (sınır 0.6). 129 koşuda ilk kez.
- Aynı gerekçeyle EXP_LOC_008 de bir kez yeniden koşulmuştu (kapanışta köprü çökmesi). Bu deney o kuralı izler.

**Yanlılık riski ve önlem:**
- Bir adayı geçene kadar yeniden koşmak sonucu yanıltır. Bu yüzden bu ikinci ve **son** deneme.
- Aday ve ölçütler EXP_NAV_039 ile birebir aynı; hiçbiri gevşetilmedi.
- 040 de düşerse aday alınmaz, karar sahibe kalır.

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-09.
- Dayanak: "başlangıç kilidinden başla ve hiç durma. bu işleri bitirdiğinden emin olmak için defalarca test yap." (~19:23)
- Mod: `SIMULATION_ONLY`. Kontrat değişmez.

## Değişiklik

`feature/start-lock-view-v2` (`6bbe200`), değişmeden. Ayrıntı EXP_NAV_039.

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

EXP_NAV_039 ile aynı:
- **Regresyon** (sıra: çukur, dağ, eğim, gerisi): çukur ×5 5/5, çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz 0, `c_below_cliff` ≥ 2/5; dağ ×5 ≥ 4/5; eğim ×5 ≥ 4/5; tarama ×3 ≥ 2/3; konum ×3 3/3; tekler geçer (hendek sapma kuralıyla).
- **K1:** 30 başlangıçta (çukur ×5, eğim ×5, ölçüm ×20) başlangıcın 1.5 m yakınında dönüş reddi 0.
- **K2:** aynı 30 başlangıçta ilk 90 s'de başlangıcın 1.3 m yakınında ölümcül hücre 0.
- **K3:** ölçüm koşularında araç 60 s'de ≥ 5 m (20/20).
- **Erken durdurma:** bir ölçütün tutması artık imkânsızsa kalan liste koşulmaz.
- EXP_NAV_039'un iki koşusu bu deneye sayılmaz; 30 başlangıç bu deneyde yeniden toplanır.

**Karar:**
- Hepsi geçerse aday `develop`'a alınır: dosyalar `6bbe200` ile aynı.
- Biri düşerse alınmaz ve yeniden koşulmaz. Sahip seçeneği yazılır (ör. GNSS adayıyla birlikte tek aday).

## Ortam

- Zincir `~/ika_r18_runs/nav040/chain.sh 6bbe200`, `IKA-wt-lock`; değerlendirme `eval_nav040.py` (039'unkiyle aynı).
- EXP_NAV_038 (koridor ara noktaları) zinciri bittikten sonra başlar. Bir anda tek Gazebo.

## Sonuç (2026-12-09 23:13 – 2026-12-10 00:36, erken durduruldu) — **alınmadı**

Kayıtlar `~/ika_r18_runs/nav040` (`eval.txt`, katman kayıtları `layers/`). Aday `6bbe200`.

| Ölçüt | Sonuç |
|---|---|
| Çukur ×5 | 5/5 geçti; çukur ≥ 1.05 m. **Hendek koşu 3'te 0.76 m** (eşik 0.81). `c_below_cliff` 3/5 |
| Dağ ×5 | 5/5 |
| Eğim ×5 | **3/5** (koşu 1 ve 5: 30° etek hedefi `status 6`) — erken durdurma |
| K1 / K2 (10 başlangıç) | başlangıçta dönüş reddi 0, başlangıç yakınında ölümcül hücre 0 |

**Üç düşüşün hiçbiri adayın değiştirdiği bölgede değil.** Kural yalnız başlangıcın 1.5 m yakınındaki gölge hesabını değiştirir. Katman kayıtlarıyla bakıldı:
- **Hendek 0.76 m (koşu 3):**
  - Araç hendeğin güney ucunu dönerken map (10.69, −5.26) noktasında 0.73 m'ye indi; başlangıçtan ~11 m uzakta.
  - LiDAR hendek ucunu sığ açıyla görüyor. Uçtaki hücrelerde en alçak nokta −0.21 … −0.43 m; hücreden hücreye ~0.07 m derinleşiyor. Basamak (> 0.2 m) oluşmuyor, bu yüzden uçtaki ~0.4–0.6 m geçilebilir görünüyor.
  - Geçmişte 64 koşuda hendek < 0.81 m: 3 kez (0.74, 0.76, 0.80). `develop`'ta da var olan bir kuyruk.
- **30° etek (eğim koşu 1, 5):**
  - Yamaca bakan araç dururken etekteki düz hücreler (en alçak nokta −0.20 m, aracın zemini) eğim penceresinin yumuşatması yüzünden "çok dik" (13–26°) işaretlendi. Gecikme payı yüzünden öyle kaldı.
  - Dönüş taraması bu hücrelere değdi. Nav2'nin `backup`/`spin` davranışları ayak izi zaten ölümcül hücreye değdiği için başlamadı.
  - Başlangıçtan ~18 m uzakta. Geçmiş sıklık: dolgulu kapıdan sonra 35 koşuda 4 (~%11).
- **`c_below_cliff` (koşu 2, 3):**
  - "Çukurun içi" hedefi reddedildikten sonra araç çukur kenarında sıkıştı. Kenar hücreleri, eğimle sınırlı zemin tahmini çukur duvarına doğru çekildiği için (−0.45 m) sonradan engel oldu; araç üzerlerinden geçmiş olsa da.
  - Başlangıçtan ~5 m uzakta. Ölçüt (≥ 2/5) tuttu.

**Karar:**
- Ön kayıt gereği aday alınmadı. İkinci ve son deneme olduğu için yeniden koşulmayacak. Karar sahibin.

**Sahip seçenekleri:**
- **(a)** Adayı bu kanıtla almak. Birim testler mekanizmayı gösteriyor. İki denemede 12 başlangıçta kilit 0. Dağ 5/5. Düşüşlerin hepsi adayın dokunmadığı yerlerde.
- **(b)** Önce `develop`'taki kuyrukları kapatmak (hendek ucu, etek ve çukur kenarı sıkışması), sonra yeniden sınamak.
  - Bugünkü tabanla tam regresyon kabaca her üç denemeden birinde adaydan bağımsız düşüyor. Bu, her adayın sınanmasını belirsizleştiriyor.

**Sonraki iş (Oğuzhan Elmas, onay beklemeden):** (b)'nin ilk adımı.
- Önce sahibin istediği hendek köşesi / çukur ortası senaryo testi `develop` üzerinde ölçülür.
- Sonra hendek ucu için güvenliği **sıkılaştıran** bir aday hazırlanır. Güvenlik zinciri gevşetilmez.

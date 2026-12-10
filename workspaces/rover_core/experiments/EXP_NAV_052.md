# EXP_NAV_052: Dağ yamacında ağaç-kaya aralığı takılması (TANI, aday koşusu yok)

- Durum: TANI. Hiçbir kod/ayar değişmedi, sayılan koşu yok. Çözüm seçenekleri aşağıda; seçim yapılmadı.
- Kim: İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-10. Mod `SIMULATION_ONLY`. Kontrat değişmez.

## Gözlem

- `test_sim_terrain_mountain` `a_summit` hedefinin ara sıra `status 6` (ABORTED) ile bittiği yer hep aynı.
  - Araç dünya (−37.7, −36.7…−36.9) noktasında, yani harita (14.3, 3.0) civarında kalıyor.
  - Bu nokta, iki ağaç ile bir kayanın oluşturduğu aralığın batı ağzı:
    - ağaç (−38.0, −38.5), r 0.16 m;
    - ağaç (−36.5, −38.0), r 0.20 m;
    - kaya (−36.0, −36.0), r 0.44 m.
- Sıklık:
  - geçmişte 87 dağ koşusunun 5'inde (color017, loc003, nav024, nav028, nav037);
  - EXP_NAV_051 deneme 1'de 7 koşunun 2'sinde (koşu 3 ve 7).
- Günlük (nav051 dağ 3):
  - RPP her denemede "detected collision ahead" verdi, ardından "Controller patience exceeded".
  - Araç kapısı da "map gate: forward zeroed (mapped hazard ahead at (15.6, 3.4))" verdi.
  - Kurtarma turu (temizle, dön, bekle, geri git) aynı yola döndü. 89 s sonra görev iptal oldu; dönüş hedefi `b_back` başarılı.
- Rota farkı (nav051, harita x ≈ 13.7'deki y):
  - Başarılı koşu 1, 2, 4, 5, 6: y ≈ −1.4…−1.5. Araç birinci ağacın güneyinden dolanıyor.
  - Takılan koşu 3 ve 7: y ≈ 2.9. Araç ikinci ağaç ile kaya arasındaki aralığa giriyor.

## Neden

**Fiziksel ve harita açıklığı:**
- İkinci ağaç ile kaya arasındaki fiziksel açıklık ≈ 1.36 m.
- 0.2 m hücreli traversability haritasında bu açıklık 1.0–1.2 m kalıyor; her engel kenarı en çok bir hücre genişliyor.
  - Döküm 0055/0067'de: ağaç üst hücresi y 2.3, kaya alt hücresi y 3.5. Arada 5 boş hücre var, yani 1.0 m.

**Denetleyicinin gördüğü:**
- Dolgulu ayak izinin genişliği 0.972 m (0.386 + 0.1 payı, her iki yanda).
- Bu izin 1.0 m'lik açıklıktan geçebilmesi için yön hatası ≈ 2°'nin altında olmalı.
- Araç o sırada 20° yan eğimde duruyor. RPP'nin ayak izi denetimi bu yüzden haklı olarak çarpışma görüyor.
- Bu, EXP_NAV_009–013'teki dar geçit bulgusuyla aynı. Sahip kararı (2026-12-06): 1.5 m "en iyi çaba", güvenilir zarf 1.8 m. Buradaki aralık bu zarfın altında.

**Planlayıcının gördüğü:**
- NavFn aracı iç yarıçaplı (0.486 m) bir daire sayıyor.
- Aralığın orta hücresi en yakın ölümcül hücreden 0.6 m uzakta. Bu hücreler "geçilebilir ama pahalı" (≈ 179); çevredeki yamaç hücreleri de zaten pahalı (`x`, 50–99).
- Sonuç: kuzey ve güney rotalarının maliyeti birbirine yakın. Harita büyüdükçe planlayıcı ara sıra kuzeydeki aralığı seçiyor.

## Çevrimdışı planlayıcı oynatma (`~/ika_r18_runs/replay/planreplay.py`)

**Araç:**
- Dökümün `traversability` katmanından global maliyet haritasını kuruyor:
  - StaticLayer, trinary değil;
  - InflationLayer: iç yarıçap 0.386 + dolgu, ölçek 3.0, yarıçap 1.0;
  - NavFn maliyeti: 50 + 0.8·c; ≥ 253 engel; bilinmeyen 253.
- 8 komşulu Dijkstra ile yol çiziyor. Tarama katmanı dışarıda; yaklaşık bir sonuç verir.

**Sonuç:**
- Global `footprint_padding` 0.22'ye çıkarılsa da aralık açık kalıyor. Koşu 3 ve 7'nin karar dökümlerinde yol hâlâ y ≈ 2.7–2.9'dan geçiyor.
- Nedeni: ağaç ve kaya hücreleri çapraz kaymış. Orta hücre iki engelden ≈ 0.61–0.71 m uzakta.
- Aralığı her dökümde kapatmak için iç yarıçap ≥ 0.72 m, yani dolgu ≥ 0.34 m gerekiyor.
- Bu dolgu, planlayıcıyı her engelden (çukur kenarı, hendek, tarama şeritleri) 0.24 m daha uzak tutar. Ayrıca `rover_hazard` maske dolgusu birim testle global dolguya bağlı.
- Bu yüzden önerilmez.

## Çözüm seçenekleri (koşulmadı)

1. **Haritanın gereksiz daralmasını gidermek** (P17, `obstacle_refine_ratio`, alt hücre oylaması; EXP_NAV_013).
   - 1.36 m'lik aralık haritada ≈ 1.3 m görünür, denetleyici geçebilir.
   - Alt hücre engel kuralını gevşetir, yani güvenlik zinciri. Sahip onayı ve ADR gerekir.
2. **Yalnız kurtarma adımında ayak izine duyarlı yedek planlayıcı** (Smac Hybrid-A*).
   - Denetleyici "çarpışma" ile düştükten sonra devreye girer. BT ve Nav2 ayarı değişir, kontrat değişmez.
   - Smac genel planlayıcıyken hendek kenarına 0.5 m sokulmuştu (EXP_NAV_035). Yalnız kurtarmada kullanmak riski azaltır ama ortadan kaldırmaz. Ayrıca uzun bir regresyon gerektirir.
3. **Bilinen sınır olarak bırakmak.**
   - Aralık güvenilir zarfın (1.8 m) altında. Takılma görev iptali ile ve neden koduyla bitiyor; araç güvenli biçimde geri dönüyor.
   - Dağ ölçütünde ≈ %6 bağımsız başarısızlık payı demek.

**Öneri:** Önce 3 (bugünkü davranış). Ardından 2'yi ayrı, ön kayıtlı bir deneyle denemek. 1 ise sahibin dar geçit kararına bağlı.

## Ek (2026-12-10 16:39): `develop` neden takılmıyor; seçilen yol

- `develop`'un son 20 dağ koşusunda aralık takılması 0.
  - Çevrimdışı planlayıcı oynatmaya göre `develop` akış kuralı ağaç ve kayanın yamaç tarafında sahte ölümcül hücreler büyütüyor; aralığın ağzında rota güneye dönüyor.
  - EXP_NAV_051 adayı bu hücreleri kaldırdığı için takılma açığa çıktı (EXP_NAV_051 düzeltmesi).
- Seçenek 1–3'e ek bir dördüncü seçenek denendi ve seçildi: kapatmayı açık bir kurala bağlamak (EXP_NAV_053).
  - Dolgulu gövdenin geçemeyeceği (≤ 1.2 m) ve iki dikili engel kümesi arasındaki geçitler kapatılır.
  - Bu kural güvenlik zinciri sıkılaştırmasıdır. Benimseme için Oğuzhan onayı ve ADR gerekir.
- Global dolgu ve şişirme ayarlarının hiçbiri işe yaramaz. Yamaç hücreleri zaten 200–250 maliyetinde, şişirme bunun üstüne çıkamıyor; oynatmada 5 ayarın hepsi aynı rotayı verdi.

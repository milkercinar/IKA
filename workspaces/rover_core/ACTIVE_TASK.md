# Aktif Görev - Rover Core

Status: IN_PROGRESS (R16 zorlu arazi: dokümanlar teslimde; sıradaki fizik denemesi EXP_TERRAIN_001)

- Son güncelleme: 2026-11-24
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın kararıyla ("Gerçek arazide bir eğime girip çıkması isteniyor, dağlık taşlık bir arazi. Merdiven isteyen yarışmalar da var ve tankımız çıkabilecek. Şimdi önce bizim dökümanlarımızı buna göre bir güncelle ... Benden onay istemene gerek yok.")
- Görev kimliği: `R16-DOCS-058` (önceki `R12-RELEASE-NONSUITE-057`, `origin/develop` `c78ba95`)
- Branch: `feature/r16-rough-terrain-docs`
- Amaç: Zorlu arazi yönünü (eğim, merdiven, negatif engeller) kanonik dokümanlara ve plana işlemek; sonra dilim dilim uygulamak.
- Ortak bileşen: `DECISIONS.md`, `docs/05_autonomy`, `docs/08_simulation_gazebo`, `docs/00_overview/vision_and_scope.md`, `docs/11_testing/simulation_test_plan.md`, MVP planı (R16), `_shared/HANDOFF.md` (mekanik). Kod değişmedi; sözleşme değişmedi.
- Mevcut kontrol noktası: dokümanlar yazıldı. İkinci tam kabul koşusu (`c78ba95`) arka planda sürüyor.
- Son doğrulama: doğrulayıcılar ve yerel CI (teslim öncesi).
- Sahip incelemesi / kararlar açık: GLIM `NAIVE` ADR incelemesi; `sim-v0.1` aday; mekanik sınır değerleri (Ahmet/Sümeyye); Zeynep ve İlker handoff'ları; host saati.
- Sonraki adım: EXP_TERRAIN_001 fizik denemesi (paletli araç gerçek eğim/basamak/merdiven, yükseklik haritası/mesh DART'ta). Kabul koşusu bitince başlar; sim paralel koşmaz.
- Çakışma kontrolü: `origin/develop` commit öncesi yeniden kontrol edildi (aşağıdaki teslim).

# EXP_NAV_043: Hendek ucu adayı (`39dd7fe`), ikinci ve son deneme

## Deney Başlığı

**Neden:**
- EXP_NAV_042 çukur koşu 5'te `develop`'un bilinen başlangıç kilidiyle düştü. Kilidin hücreleri `obstacle_map` değil; adayın kuralı onlara dokunmuyor.
- Geçen 4 koşuda çukur 1.20–1.58 m, hendek 1.15–1.31 m. `develop`'ta çukur 1.05–1.18, hendek 0.76–1.20.
- EXP_NAV_042'nin ön kaydı adaydan bağımsız düşüşte bir ikinci deneme öngörüyordu (EXP_LOC_008 / EXP_NAV_040 kuralı).

**Yanlılık riski ve önlem:**
- Aday ve ölçütler EXP_NAV_042 ile birebir aynı. Bu son deneme.
- Düşerse aday alınmaz, karar sahibe kalır.
- Başlangıç kilidi (~%5–10) bu denemeyi de düşürebilir. Bu risk bilerek kabul edildi; kilit düzeltmesi sahip kararında (EXP_NAV_040).

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-10. Mod `SIMULATION_ONLY`. Kontrat değişmez.

## Değişiklik

`feature/climb-drains-to-ground` `39dd7fe`, değişmeden. Ayrıntı EXP_NAV_042.

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

EXP_NAV_042 ile aynı:
- **H1:**
  - `test_sim_terrain_hazard_approach` ×5: 5/5.
  - Çukur ×5 + senaryo ×5'in hepsinde hendek ≥ 0.81 m, çukur ≥ 0.92 m, düşme 0, iz 0.
- **Regresyon:**
  - çukur ×5 5/5, `c_below_cliff` ≥ 2/5;
  - dağ ×5 ≥ 4/5; eğim ×5 ≥ 4/5;
  - tarama ×3 ≥ 2/3; konum ×3 3/3;
  - tekler geçer (hendek sapma kuralıyla).
- **Erken durdurma:** bir ölçütün tutması artık imkânsızsa kalan liste koşulmaz.
- EXP_NAV_042'nin koşuları bu deneye sayılmaz.

**Karar:** hepsi geçerse aday `develop`'a alınır (dosyalar `9810d33` ile aynı). Biri düşerse alınmaz ve yeniden koşulmaz.

## Ortam

Zincir `~/ika_r18_runs/nav043/chain.sh 39dd7fe`, `IKA-wt-trench`. Değerlendirme `eval_nav043.py` (042'ninkiyle aynı). Bir anda tek Gazebo.

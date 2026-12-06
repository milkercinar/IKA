# 11 - Testing

Start with [TEST_AND_EXPERIMENT_STANDARD.md](TEST_AND_EXPERIMENT_STANDARD.md), then use simulation, integration and field plans. All evidence uses an experiment ID and records commit/config/environment.

Elle Gazebo kontrolü (R1-R5 teleop, RViz, EKF hatası, dedektör): [SIM_MANUAL_CHECKLIST.md](SIM_MANUAL_CHECKLIST.md).

Yeni TURAN ürün hedefi için simülasyon kanıt/eksik matrisi: [TURAN_PRODUCT_VALIDATION.md](TURAN_PRODUCT_VALIDATION.md). Airy 96, çift GNSS heading, çoklu kamera, modül tak/çıkar ve 3B map transferi mevcut R1-R5 testleriyle doğrulanmış sayılmaz.

Simülasyon sürüm adayı (`sim-v0.1`, R12): [SIM_V0_1_RELEASE_CHECKLIST.md](SIM_V0_1_RELEASE_CHECKLIST.md); Gazebo senaryo kabulü tek komutla `bash scripts/run_sim_acceptance.sh all` (sim konteynerinde).

Sürümler: `sim-v0.2` [SIM_V0_2_RELEASE_CHECKLIST.md](SIM_V0_2_RELEASE_CHECKLIST.md), `sim-v0.3` (dağ) [SIM_V0_3_RELEASE_CHECKLIST.md](SIM_V0_3_RELEASE_CHECKLIST.md), `sim-v0.4` (sağlamlık, gerçekçi zemin, 25° eğim) [SIM_V0_4_RELEASE_CHECKLIST.md](SIM_V0_4_RELEASE_CHECKLIST.md).

Sağlamlık kampanyası ve gerçekçi zemin (R18, renkli LiDAR R17'den önce): [ROBUSTNESS_AND_REALISTIC_GROUND.md](ROBUSTNESS_AND_REALISTIC_GROUND.md). Çok koşulu ölçüm (≥10 koşu, geçme oranı, p95, en kötü), çakıl/ot/pürüz/kaygan zemin parkurları, GLIM dejenerasyon bekçisi.

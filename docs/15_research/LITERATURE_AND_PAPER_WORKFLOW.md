# Literature and Paper Workflow

Current primary research track includes 3D mapping + coverage planning + ground-detector indications + uncertainty-aware suspected-hazard mapping/routing. Use [MINE_AWARE_SURVEY_RESEARCH.md](MINE_AWARE_SURVEY_RESEARCH.md) for the scoped question and experiment families. Literature terminology must distinguish indication, suspected hazard, confirmed hazard and authority-confirmed clear land.

## Research Loop

Question -> search strategy -> related-work matrix -> method comparison -> testable hypothesis -> experiment -> results -> discussion -> limitations -> conclusion.

## Source Record

For every source record full citation, DOI/URL, access date, source type, problem, platform/sensors, dataset/environment, method, metrics, main result, limitation and relevance. Preserve citation keys in a shared bibliography when created. Do not cite a paper that was not read sufficiently to support the claim.

## Review Themes

Tracked rover navigation in difficult terrain; LiDAR SLAM/localization; GNSS/RTK+IMU+odometry fusion; simulation-to-real interface design; edge detection/segmentation on Jetson; rover Ground Station/gateway patterns; optional camera–LiDAR calibration/colorization.

## Paper Evidence

Every table/figure links to experiment ID and immutable artifacts. Report negative results and threats to validity. Separate simulation claims from physical-rover claims. Method changes after seeing results are documented.

## Suggested Structure

Introduction/problem; related work; system/method; experimental design; results; discussion/limitations; conclusion/future work. Minimum front-camera RGB–LiDAR colorization is core. Multi-camera coverage/panorama is a new TURAN product target that requires its own measured study and ADR before becoming a wire/interface commitment; semantic enrichment remains later research. Concept renderings and candidate datasheets do not replace experiment evidence.


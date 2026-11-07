# dataset_v0.2 — Licenses and Attribution

## Images and boxes

All images are rendered by the İKA team in Gazebo Fortress from the canonical simulation world (`ros2_ws/src/rover_simulation`, project-owned) with third-party 3D models placed in it. Bounding boxes are produced by Gazebo's `boundingbox_camera` sensor; no manual labelling and no photograph of a real person is involved. Image files are stored outside Git under `${IKA_DATA_ROOT}/datasets/dataset_v0.2/raw/images`; only definitions, provenance and checksums are committed.

Each `provenance.csv` row carries the most restrictive license among the Fuel models placed in that scene (`license_id` 2 if any CC-BY-4.0 model was placed, otherwise 1).

| ID | License | Use |
| --- | --- | --- |
| 1 | Creative Commons Zero v1.0 Universal | No conditions |
| 2 | Creative Commons Attribution 4.0 International | Credit the model author (table below) when images are shown or redistributed |

## 3D models (Gazebo Fuel, pinned versions)

| Model | Owner | Version | License | Pool |
| --- | --- | --- | --- | --- |
| Standing person | OpenRobotics | 3 | CC0 1.0 | train/val |
| Walking person | OpenRobotics | 3 | CC0 1.0 | train/val |
| FemaleVisitor | OpenRobotics | 2 | CC BY 4.0 | train/val |
| Scrubs | OpenRobotics | 2 | CC BY 4.0 | train/val |
| Casual female | OpenRobotics | 4 | CC0 1.0 | test |
| Nurse | OpenRobotics | 2 | CC BY 4.0 | test |
| SUV | OpenRobotics | 4 | CC0 1.0 | train/val |
| Hatchback | OpenRobotics | 3 | CC0 1.0 | train/val |
| Prius Hybrid | OpenRobotics | 3 | CC0 1.0 | test |
| Pickup | OpenRobotics | 4 | CC0 1.0 | train/val |
| TruckBox | OpenRobotics | 2 | CC BY 4.0 | train/val |
| Fire truck | OpenRobotics | 3 | CC0 1.0 | test |
| TruckDelivery | OpenRobotics | 2 | CC BY 4.0 | test |
| Backpack | OpenRobotics | 3 | CC0 1.0 | train/val |
| Jansport_School_Backpack_Blue_Streak | GoogleResearch | 1 | CC BY 4.0 | train/val |
| JanSport Backpack Red | OpenRobotics | 6 | CC0 1.0 | test |
| Olive_Kids_Trains_Planes_Trucks_Bogo_Backpack | GoogleResearch | 1 | CC BY 4.0 | test |

Source URL pattern: `https://fuel.gazebosim.org/1.0/<owner>/models/<name>/<version>`. Licenses were read from the Fuel API on 2026-11-04. Attribution for CC BY 4.0 models: "<model name>" by <owner>, Gazebo Fuel, CC BY 4.0. GoogleResearch models are from the Google Scanned Objects collection. Product/brand names in model names (e.g. Prius, JanSport) are the model authors' titles; the dataset makes no claim about these brands.

## Consequences

- Rendered images can be shown in project reports with the CC BY 4.0 credits above.
- No personal data: the "person" class consists of synthetic human models.
- This is a records/compliance summary written by the team, not legal advice.

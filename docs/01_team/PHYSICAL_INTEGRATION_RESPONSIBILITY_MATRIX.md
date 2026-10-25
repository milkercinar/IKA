# Physical Integration Responsibility Matrix

Status: Current role/interface handoff. This file intentionally contains no calendar; deadlines are managed outside the repository.

## Ownership

| Area | Accountable role | Required collaborators | Owned outputs |
| --- | --- | --- | --- |
| Overall physical/digital integration | Otonom — Oğuzhan Elmas | all teams | interface freeze, physical adapter boundary, bring-up order, acceptance evidence, digital-twin correlation |
| Power and electrical safety | Elektrik — Nisa Koyak | Oğuzhan, Ahmet/Sümeyye Sultan Çetinkaya | power budget, schematic, key/contactor/E-stop chain, fuse coordination, charge port/interlock, harness, grounding/EMI, electrical acceptance |
| Structure and packaging | Mekanik — Ahmet Bağcı; Sümeyye Sultan Çetinkaya | Nisa, Oğuzhan, AI | as-is measurements, canonical CAD, enclosure, service panel, sensor/communication/detector mounts, cable routes, fabrication/as-built |
| Visual and ground-anomaly requirements | AI — Mustafa İlker Çınar; Baran Azabağaoğlu | Oğuzhan, Mechanical, Electrical | camera FOV/resolution/compute requirements, colorization/perception needs, Jetson measurements, detector evidence pipeline |
| Operator application | Ground — Zeynep Çakır | Oğuzhan/Gateway, AI | 2D/3D views, mission/health presentation, provider-independent Fake/Gazebo/Physical UI |
| Academic/safety claim review | Advisor — Tuna Çakar | Oğuzhan and role owners | method/claim/review notes; no implementation ownership |

## Critical Crossings

### Key switch, contactor, fuse and charging

- Nisa defines and reviews the electrical functions, ratings methodology, schematic and test plan.
- Ahmet/Sümeyye Sultan Çetinkaya package the devices, external panel/cutouts, covers, retention and service access.
- Oğuzhan defines desired software-visible diagnostics within existing `/vehicle/status`; software never becomes the only safety path.
- Zeynep displays only states actually supplied by the Gateway; she does not infer contactor/charge state from connectivity.

### LiDAR–camera mast and colored 3D map

- AI supplies camera/FOV/resolution and colorization/perception requirements.
- Oğuzhan supplies REP-103 frame, timestamp, calibration-file and LiDAR visibility requirements; owns calibration integration.
- Ahmet/Sümeyye Sultan Çetinkaya own rigid/repeatable mast CAD, datums, occlusion study, vibration and cable retention.
- Nisa owns camera/LiDAR power, grounding, shielding and harness review.
- Zeynep owns display behavior, not raw sensor transport or calibration.

### Two GNSS/RTK antenna masts

- Oğuzhan selects/validates receiver architecture, driver, correction path, localization mode and canonical solution frame after hardware evidence.
- Ahmet/Sümeyye Sultan Çetinkaya own the two rigid mount positions, sky-view/occlusion study and measured as-built baseline.
- Nisa owns power/coax protection, grounding and EMI/RF routing review.
- Zeynep keeps WGS84 and local `map` coordinates explicitly separate.

### Communication mast/feed-through

- Oğuzhan owns Gateway/network system requirements and private remote boundary.
- Nisa reviews radio power, grounding, shielding and interference.
- Ahmet/Sümeyye Sultan Çetinkaya package antenna/feed-through and cable routes without occluding sensors.
- Zeynep consumes Gateway/API/MQTT and never makes raw DDS the remote architecture.

### Ground detector

- Mechanical owns height/footprint/protection/mount.
- Electrical owns power/isolation/EMI/harness.
- AI owns normalized-evidence filtering/clustering.
- Oğuzhan owns adapter/TF/localization/coverage/keep-out/replan.
- Ground owns evidence/route/status display with no safe/cleared claim.

## Handoff Rule

Every handoff identifies exact input revision, unknowns, output artifact, acceptance test and next owner. Existing physical presence is not verified identity; CAD is not calibration; simulation is not electrical certification; a UI indication is not hardware feedback unless the corresponding telemetry source is validated.

Personal AI logs are written only for the actual human task owner. This architecture task is owned by Oğuzhan and performed by ekip; it does not claim that Nisa, Ahmet, Sümeyye Sultan Çetinkaya, Zeynep, İlker or Baran completed implementation.

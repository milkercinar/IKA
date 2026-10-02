# Linux Host Machine Standard

Status: Architecture Freeze v0.1 extension; ADR required to change the team Linux OS baseline.

## Frozen Host / Container Separation

| Layer | Standard | Purpose |
| --- | --- | --- |
| Linux host | Ubuntu 24.04.4 LTS, 64-bit, amd64 | Docker, VS Code, Git, display/GPU access |
| Project container | Ubuntu 22.04 Jammy | ROS 2 Humble supported runtime |
| ROS / simulation | Humble + CycloneDDS + Gazebo Fortress | Shared reproducible project environment |

ROS 2 Humble is not installed/validated natively on Ubuntu 24.04 as the project standard. Linux members open the repository in the Jammy Dev Container or use the relevant Compose profile. A host-installed Jazzy or another ROS distribution must not leak into builds, tests or generated artifacts.

## Reference Development Machine

The 2026-10-02 screenshot records an HP Victus 15-fa2xxx with 13th Gen Intel Core i7-13620H, 16 GiB RAM, Intel integrated graphics, NVIDIA GeForce RTX 5060 Laptop GPU, 1 TB storage, GNOME 46, X11 and an observed 7.0.0-31-generic kernel.

Only Ubuntu 24.04.4 LTS/amd64 is the shared host baseline. Laptop model, RAM, GPU, firmware and kernel build are reference observations; they are not mandatory for every member and may change with updates.

## GUI and GPU

The simulation container may use X11 through a developer-local Compose override. NVIDIA acceleration is optional and requires a compatible host driver plus NVIDIA Container Toolkit. Do not commit host-specific device paths, driver versions, display authorization or GPU assumptions to the common Compose file.

The generic AI laptop container is separate from the Jetson ARM64 deployment image. RTX laptop results do not prove Jetson performance.

## Validation Rule

Every technical result records both layers:

```text
Host: Ubuntu 24.04.4 LTS amd64
Container: Ubuntu 22.04 Jammy
ROS: Humble
Gazebo: Fortress
RMW: CycloneDDS
```

A test executed from a host ROS installation must be labeled host-only and cannot close a Humble-container acceptance criterion.


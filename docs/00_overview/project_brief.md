# Project Brief

İKA is a Senior Design autonomous tracked rover for hazardous or difficult-area reconnaissance, mapping and AI-assisted situational awareness. The primary result is a physical rover; the same interfaces power a Gazebo-based contingency if procurement/sponsorship prevents full hardware completion.

Core subsystems are Rover Core (ROS 2, localization, SLAM, Nav2, vehicle integration), AI/Perception (front-camera detection/segmentation and Jetson deployment), Ground Station (mission/telemetry/video/detections) and Common Platform (contracts, digital twin, Gateway, testing).

The frozen development stack is ROS 2 Humble in Ubuntu 22.04 containers, Gazebo Fortress and CycloneDDS. Fake, Gazebo and physical implementations keep the same external logical contract.

BÖRÜ is optional team branding. Drone Dock/autonomous drone is future vision. Other previously discussed task modules are outside current scope.


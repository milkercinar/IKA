# AI Agent Guide

The authoritative agent rules are [AGENTS.md](AGENTS.md). Start with [AI_CONTEXT.md](AI_CONTEXT.md), then read Project Status, System Architecture, Interface v1, the role onboarding file and relevant workspace state.

Mandatory loop: identify person/role -> check all active tasks -> open the correct workspace task -> obey frozen versions/contracts -> implement and test -> update status/worklog/handoff/ADR.

Never invent topic/frame/schema names, hardware values or calibration. Keep Fake/Gazebo/Physical parity. Humble/Jammy/Fortress/CycloneDDS changes require an accepted ADR. Ground Station uses Gateway, not raw DDS; secrets are never committed.

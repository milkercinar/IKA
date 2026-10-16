# Runtime Environment Templates

Choose the file matching the human who owns the session and copy it to the repository root as the ignored `.env`:

```bash
cp compatibility/env/oguzhan.env.example .env
```

Use `ilker`, `baran` or `zeynep` instead when appropriate. İlker and Baran share AI/Perception but retain separate identity tuples; Zeynep solely owns Ground Station. Nisa's electrical role does not require a ROS/Gazebo runtime profile until a scoped simulation/integration need is accepted. `integration.env.example` is allowed only for a named, coordinated shared test. Never reuse another person's tuple and never change only one of `ROS_DOMAIN_ID`, `GZ_PARTITION` or `ROVER_ID`; the three values are one identity tuple governed by `compatibility/runtime_profiles.yaml`.

These files contain no credentials. Put broker/API secrets only in the ignored local `.env` or an approved secret store.

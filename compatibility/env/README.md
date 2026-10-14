# Runtime Environment Templates

Choose the file matching the human who owns the session and copy it to the repository root as the ignored `.env`:

```bash
cp compatibility/env/oguzhan.env.example .env
```

Use `ilker`, `muhammed_ali`, `baran` or `zeynep` instead when appropriate. Baran and Zeynep share the Ground Station role but retain separate identity tuples; İlker and Muhammed Ali share AI/Perception but also retain separate tuples. `integration.env.example` is allowed only for a named, coordinated shared test. Never reuse another person's tuple and never change only one of `ROS_DOMAIN_ID`, `GZ_PARTITION` or `ROVER_ID`; the three values are one identity tuple governed by `compatibility/runtime_profiles.yaml`.

These files contain no credentials. Put broker/API secrets only in the ignored local `.env` or an approved secret store.

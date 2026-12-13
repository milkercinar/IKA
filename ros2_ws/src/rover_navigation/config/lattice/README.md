# State Lattice control sets

`diff_0.2m_2m_turning_radius.json` is Nav2's sample control set
`nav2_smac_planner/sample_primitives/5cm_resolution/0.5m_turning_radius/diff/output.json`
(navigation2, Apache-2.0) with every length scaled by 4 to the 0.2 m global costmap
(`scripts/scale_lattice_primitives.py`). The scaled set has the same 16 headings and keeps
the rotate-in-place primitives. Its turning radius is 2 m.

This is a simulation placeholder (EXP_TERRAIN_NAT_009). Regenerate the set from the real
track geometry once the vehicle data exists.

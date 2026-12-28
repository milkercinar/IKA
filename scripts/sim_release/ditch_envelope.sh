#!/usr/bin/env bash
# Ditch criterion (EXP_LOC_003 envelope rule): a_lane_end ends with 7.2 <= x-137 <= 8.1 and |y-44| <= 0.45.
# The test exit code is FAILED on develop too; never judge ditch by it. usage: ditch_envelope.sh STAGE_DIR (e.g. OUT/s3)
for f in $1/test_sim_terrain_ditch/*.log $1/b/test_sim_terrain_ditch/*.log; do [ -e "$f" ] || continue
  l=$(grep -h "EXP_TERRAIN_012 a_lane_end: status" $f | head -1); xy=$(echo "$l" | grep -oE "end \([0-9.-]+, [0-9.-]+" | sed 's/end (//')
  python3 -c "
x,y=[float(v) for v in '$xy'.split(',')]; dx=x-137
print('$(basename $f)', 'x-137=%.2f |y-44|=%.2f'%(dx,abs(y-44)), 'PASS' if 7.2<=dx<=8.1 and abs(y-44)<=0.45 else 'FAIL')"
done

# Evidence state, not OccupancyGrid probability and not land-clearance certification.
int8 UNKNOWN=0
int8 SCANNED_NO_INDICATION=1
int8 SUSPECTED_HAZARD=2
int8 DEGRADED_SCAN=3
int8 AUTHORITY_CONFIRMED_CLEAR=4
int8 AUTHORITY_CONFIRMED_HAZARD=5

std_msgs/Header header
nav_msgs/MapMetaData info
int8[] cells
string policy_version

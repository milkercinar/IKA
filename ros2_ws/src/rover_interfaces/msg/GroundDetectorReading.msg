# Hardware-independent detector reading. Vendor/raw protocol stays inside adapter.
uint8 HEALTH_UNKNOWN=0
uint8 HEALTH_OK=1
uint8 HEALTH_DEGRADED=2
uint8 HEALTH_FAULT=3

std_msgs/Header header
string detector_id
float32 normalized_signal
float32 signal_quality
uint8 health
string source_mode
string normalization_version

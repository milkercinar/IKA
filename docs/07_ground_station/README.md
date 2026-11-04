# 07 - Ground Station

Güncel TURAN Ground ürün hedefi ve mevcut uygulama matrisi: [TURAN_GROUND_REQUIREMENTS.md](TURAN_GROUND_REQUIREMENTS.md). Aşağıdaki API/Fake belgeleri bugünkü frozen sınırı tanımlar; yeni ekran veya komut mevcut wire contract sayılmaz.

Start with [GROUND_STATION_API.md](GROUND_STATION_API.md), [GROUND_SURVEY_UI.md](GROUND_SURVEY_UI.md) and [FAKE_ROVER_ARCHITECTURE.md](FAKE_ROVER_ARCHITECTURE.md). Zeynep solely owns one Ground Station and works daily on macOS against the contract-identical Fake Rover/Gateway schemas. She may connect through Tailscale to the Gateway on Ubuntu/Gazebo. Ground Station never requires raw ROS 2/DDS.

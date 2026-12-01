# Live front-camera video (GS-LIVE-CAMERA-001, W08)

```text
camera --RTSP :8554--> MediaMTX --WebRTC (WHEP) :8889--> browser (Ground Station panel)
                          ^
backend: GET /api/video only says the WebRTC address; it never carries video.
```

Repository rule (DECISIONS.md, data_flow.md): front-camera video travels over WebRTC/RTSP, never inside MQTT, and the Ground Station never talks ROS/DDS. A browser cannot play RTSP, so MediaMTX (one program, macOS and Linux) takes the camera's RTSP stream and offers it to the browser over WebRTC. The team-wide `VIDEO_TRANSPORT` in `.env.example` stays `TBD` until Rover Core accepts this path; a developer turns video on in their own `.env`.

| Setting (`.env`) | Meaning |
| --- | --- |
| `VIDEO_TRANSPORT=webrtc` | Ground Station plays the camera from MediaMTX. `TBD` (default) = panel says video is off |
| `GS_VIDEO_URL` | WHEP address, default `http://127.0.0.1:8889/front/whep`. For the sim machine: `http://<Tailscale IP>:8889/front/whep` |

## Mac test without Gazebo (Fake Rover camera)

1. `brew install mediamtx ffmpeg` (once).
2. From the repository root: `mediamtx ground_station/video/mediamtx.yml`
3. From `ros2_ws/src/rover_mock/standalone`: `uv run --locked --python 3.10 rover-mock-camera`
4. Backend with `VIDEO_TRANSPORT=webrtc` in `.env`, then the frontend (`npm run dev`). The panel shows the moving test picture and `Video canlı · 1280×720 · 15 fps · WebRTC`.

Stopping MediaMTX shows "Kamera yayını yok, 2 sn'de bir yeniden deneniyor"; starting it again brings the picture back by itself (the fake camera also reconnects).

## Gazebo / physical camera (open, Rover Core)

The ROS camera topic `/sensors/camera/front/image_raw` (`sensor_msgs/Image`, 1280×720, 15 fps in sim) must be encoded to H.264 and published to `rtsp://<rover>:8554/front` on the rover side (e.g. a small ROS node piping frames to ffmpeg, or GStreamer). MediaMTX then runs next to it with this same file. That publisher is Gateway/Rover Core work and is not part of this folder. Ports to reach over Tailscale: 8889/tcp (WHEP) and 8189/udp (WebRTC media).

## Ports

| Port | Use |
| --- | --- |
| 8554/tcp | RTSP in (camera publishes) |
| 8889/tcp | WebRTC signalling (WHEP), browser |
| 8189/udp | WebRTC media |

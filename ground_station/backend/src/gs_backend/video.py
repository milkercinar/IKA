"""Where the browser finds the live front-camera video (W08).

The repository's rule: video goes over WebRTC/RTSP, never inside MQTT, and the
Ground Station never talks ROS. So the backend does not carry a single video
byte. It only answers "is there video, and at which address?":

    camera --RTSP--> MediaMTX --WebRTC (WHEP)--> browser

- VIDEO_TRANSPORT=TBD (the shared default until the team decides): no video,
  the panel says so.
- VIDEO_TRANSPORT=webrtc: the browser plays GS_VIDEO_URL, a MediaMTX WHEP
  address such as http://127.0.0.1:8889/front/whep (Mac test picture) or the
  sim machine's Tailscale address later. Changing provider = changing this URL.
- VIDEO_TRANSPORT=rtsp: browsers cannot play RTSP, so this is refused with a
  clear reason instead of showing a black box.
"""

from __future__ import annotations

from urllib.parse import urlparse


def video_info(transport: str | None, url: str | None) -> dict:
    value = (transport or "").strip()
    kind = value.lower()
    if kind == "webrtc":
        parsed = urlparse(url or "")
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            return {"available": False, "transport": value, "reason": "VIDEO_URL_INVALID"}
        return {
            "available": True,
            "transport": "webrtc",
            "protocol": "whep",
            "url": url,
            # The browser connects directly; the backend only gives the address.
            "relay": "mediamtx",
        }
    if kind == "rtsp":
        return {"available": False, "transport": value, "reason": "RTSP_NOT_PLAYABLE_IN_BROWSER"}
    if kind in ("", "tbd"):
        return {"available": False, "transport": value or "TBD", "reason": "VIDEO_TRANSPORT_TBD"}
    return {"available": False, "transport": value, "reason": "VIDEO_TRANSPORT_UNKNOWN"}

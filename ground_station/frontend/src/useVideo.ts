// React side of the live camera (W08): asks the backend where the video is,
// keeps one WebRTC connection open while the page is open (video.ts does the
// work) and measures the frame rate once a second.
import { useEffect, useRef, useState } from "react";
import * as api from "./api";
import { fps, startWhep, type VideoInfo, type VideoPhase } from "./video";

export interface LiveVideo {
  info: VideoInfo | null; // null = backend not reachable
  phase: VideoPhase;
  stream: MediaStream | null;
  fps: number | null;
  size: { width: number; height: number } | null;
  videoRef: React.RefObject<HTMLVideoElement | null>;
}

// online: the backend WebSocket is up. When it comes back, the setting is asked again
// (e.g. VIDEO_TRANSPORT was changed and the backend restarted).
export function useVideo(online: boolean): LiveVideo {
  const [info, setInfo] = useState<VideoInfo | null>(null);
  const [phase, setPhase] = useState<VideoPhase>("off");
  const [stream, setStream] = useState<MediaStream | null>(null);
  const [rate, setRate] = useState<number | null>(null);
  const [size, setSize] = useState<{ width: number; height: number } | null>(null);
  const videoRef = useRef<HTMLVideoElement | null>(null);

  useEffect(() => {
    if (!online) return;
    api.getVideo().then(setInfo).catch(() => setInfo(null));
  }, [online]);

  const url = info?.available ? info.url ?? null : null;
  useEffect(() => {
    if (!url) {
      setPhase("off");
      return;
    }
    return startWhep(url, setStream, setPhase);
  }, [url]);

  // Hand the stream to the <video> element.
  useEffect(() => {
    const video = videoRef.current;
    if (video) video.srcObject = stream;
  }, [stream]);

  // Once a second: decoded frames -> fps, and the real picture size.
  useEffect(() => {
    if (phase !== "live") {
      setRate(null);
      setSize(null);
      return;
    }
    let prev: { frames: number; at: number } | null = null;
    const timer = window.setInterval(() => {
      const video = videoRef.current;
      if (!video) return;
      const frames = video.getVideoPlaybackQuality().totalVideoFrames;
      const at = performance.now();
      if (prev) setRate(fps(prev.frames, frames, at - prev.at));
      prev = { frames, at };
      setSize(video.videoWidth ? { width: video.videoWidth, height: video.videoHeight } : null);
    }, 1000);
    return () => window.clearInterval(timer);
  }, [phase]);

  return { info, phase, stream, fps: rate, size, videoRef };
}

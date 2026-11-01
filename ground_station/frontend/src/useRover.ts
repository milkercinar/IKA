// Keeps one WebSocket to the backend open, turns every event into new state,
// and reconnects after a short wait if the connection drops.
import { useEffect, useState } from "react";
import { applyEvent, emptyView, type RoverView } from "./roverState";
import type { WsEvent } from "./types";

const RECONNECT_MS = 2000;

export function useRover(onMissionEvent: () => void) {
  const [view, setView] = useState<RoverView>(emptyView);
  const [online, setOnline] = useState(false); // browser <-> backend link

  useEffect(() => {
    let socket: WebSocket | null = null;
    let retry: number | undefined;
    let closed = false;

    function connect() {
      const scheme = location.protocol === "https:" ? "wss" : "ws";
      socket = new WebSocket(`${scheme}://${location.host}/ws`);
      socket.onopen = () => setOnline(true);
      socket.onmessage = (msg) => {
        const event = JSON.parse(msg.data) as WsEvent;
        setView((old) => applyEvent(old, event, new Date().toISOString()));
        if (event.type === "command_sent" || event.type === "snapshot" ||
            (event.type === "rover_message" && event.topic === "mission_status")) {
          onMissionEvent();
        }
      };
      socket.onclose = () => {
        setOnline(false);
        if (!closed) retry = window.setTimeout(connect, RECONNECT_MS);
      };
    }

    connect();
    return () => {
      closed = true;
      window.clearTimeout(retry);
      socket?.close();
    };
  }, [onMissionEvent]);

  return { view, online };
}

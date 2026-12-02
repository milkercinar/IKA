// Keeps one WebSocket to the backend open, turns every event into new state,
// and reconnects after a short wait if the connection drops.
// It also writes the screen's own event-log lines for that connection
// (connected / lost / back), since the backend cannot report its own absence.
import { useEffect, useState } from "react";
import { addEvent, linkEvent } from "./events";
import { applyEvent, emptyView, type RoverView } from "./roverState";
import type { GsEvent, WsEvent } from "./types";

const RECONNECT_MS = 2000;

export function useRover(onMissionEvent: () => void) {
  const [view, setView] = useState<RoverView>(emptyView);
  const [online, setOnline] = useState(false); // browser <-> backend link
  const [localEvents, setLocalEvents] = useState<GsEvent[]>([]);

  useEffect(() => {
    let socket: WebSocket | null = null;
    let retry: number | undefined;
    let closed = false;
    let wasOpen = false; // has this page ever reached the backend?
    let lostAt: number | null = null; // when the link dropped

    const note = (e: GsEvent) => setLocalEvents((old) => addEvent(old, e));

    function connect() {
      const scheme = location.protocol === "https:" ? "wss" : "ws";
      socket = new WebSocket(`${scheme}://${location.host}/ws`);
      socket.onopen = () => {
        setOnline(true);
        const now = new Date();
        note(wasOpen ? linkEvent("backend_back", now, lostAt ? now.getTime() - lostAt : 0)
                     : linkEvent("backend_connected", now));
        wasOpen = true;
        lostAt = null;
      };
      socket.onmessage = (msg) => {
        const event = JSON.parse(msg.data) as WsEvent;
        setView((old) => applyEvent(old, event, new Date().toISOString()));
        if (event.type === "command_sent" || event.type === "snapshot" ||
            (event.type === "rover_message" && event.topic === "mission_status") ||
            (event.type === "event" && (event.event.kind === "command_no_answer" || event.event.kind === "mission_orphaned"))) {
          onMissionEvent();
        }
      };
      socket.onclose = () => {
        setOnline(false);
        if (wasOpen && lostAt === null && !closed) {
          lostAt = Date.now();
          note(linkEvent("backend_lost", new Date()));
        }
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

  return { view, online, localEvents };
}

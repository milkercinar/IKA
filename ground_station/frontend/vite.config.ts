import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// The browser only talks to this dev server (5173). Requests to /api and /ws
// are forwarded to the backend (8000), so the backend needs no CORS setting.
// GS_BACKEND=host:port points it at another backend (W14 screen recording tool,
// which runs its own backend on a free port next to yours).
const BACKEND = process.env.GS_BACKEND || "127.0.0.1:8000";

export default defineConfig({
  plugins: [react()],
  // Three.js alone is ~700 kB; it is in its own file, loaded only when the 3D view opens.
  build: { chunkSizeWarningLimit: 800 },
  server: {
    host: "127.0.0.1",
    port: 5173,
    proxy: {
      "/api": `http://${BACKEND}`,
      "/ws": { target: `ws://${BACKEND}`, ws: true },
    },
  },
});

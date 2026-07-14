import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      // During `npm run dev`, any request to /api/* gets forwarded to
      // the FastAPI backend running on localhost:8000. This avoids
      // CORS entirely in local dev — the browser only ever talks to
      // Vite's own dev server.
      "/api": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, ""),
      },
    },
  },
});
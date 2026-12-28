import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// Vite's own default is port 5173. Opik's local UI also uses 5173, so whichever program
// starts second either moves quietly to another port or fails outright, and the class
// spends ten minutes wondering why nothing loads. We move Vite to 5174 instead.
// The backend allows exactly this origin in api.py, so change both or neither.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5174,
    strictPort: true, // fail loudly if 5174 is taken, rather than moving somewhere unexpected
  },
});

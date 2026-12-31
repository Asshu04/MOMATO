import { fileURLToPath } from "node:url";
import tailwindcss from "@tailwindcss/vite";
const proxy = {
  "/api": { target: "http://127.0.0.1:8000", rewrite: (p) => p.slice(4) },
};
export default {
  esbuild: { jsx: "automatic" },
  resolve: { alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) } },
  plugins: [tailwindcss()],
  server: { proxy },
  preview: { proxy },
};

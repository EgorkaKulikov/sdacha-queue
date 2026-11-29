/// <reference types="vitest/config" />
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

const backend = process.env.SDACHA_BACKEND ?? "http://127.0.0.1:8000";

export default defineConfig({
  plugins: [react()],
  // vitest — только юнит-тесты карты состояний; e2e/ запускает Playwright.
  test: { include: ["src/**/*.test.ts"] },
  server: {
    port: 5173,
    strictPort: true,
    // design/ лежит уровнем выше frontend/: стили берём оттуда без копирования.
    fs: { allow: [".."] },
    proxy: { "/api": { target: backend, changeOrigin: false } },
  },
  preview: {
    port: 5173,
    strictPort: true,
    proxy: { "/api": { target: backend, changeOrigin: false } },
  },
});

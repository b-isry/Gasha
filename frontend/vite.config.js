import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// The production CSP (connect-src 'self') is sent by FastAPI when it serves dist/.
export default defineConfig({
  plugins: [react()],
  // Read VITE_* vars from the repo-root .env (only VITE_-prefixed vars reach the browser).
  envDir: '..',
  build: { sourcemap: false },
  server: { proxy: { '/api': 'http://localhost:8000' } },
});

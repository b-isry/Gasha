import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, join } from 'node:path';
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

const require = createRequire(import.meta.url);
const pkgDir = (name) => dirname(require.resolve(`${name}/package.json`));

// OCR files served from this site (/ocr/...), never from a CDN. Only one core variant is
// downloaded at run time (the worker picks by SIMD support), but all three must exist.
const OCR_FILES = {
  'ocr/worker.min.js': join(pkgDir('tesseract.js'), 'dist/worker.min.js'),
  ...Object.fromEntries(
    ['lstm', 'simd-lstm', 'relaxedsimd-lstm'].map((v) => [
      `ocr/core/tesseract-core-${v}.wasm.js`,
      join(pkgDir('tesseract.js-core'), `tesseract-core-${v}.wasm.js`),
    ]),
  ),
  ...Object.fromEntries(
    ['amh', 'eng'].map((l) => [
      `ocr/lang/${l}.traineddata.gz`,
      join(pkgDir(`@tesseract.js-data/${l}`), `4.0.0_best_int/${l}.traineddata.gz`),
    ]),
  ),
};

function gashaMiniApp() {
  return {
    name: 'gasha-miniapp',
    // Dev: serve /ocr/* from node_modules and /miniapp from miniapp.html.
    configureServer(server) {
      server.middlewares.use((req, res, next) => {
        const path = (req.url || '').split('?')[0].replace(/^\//, '');
        if (OCR_FILES[path]) {
          res.setHeader('Content-Type', path.endsWith('.js') ? 'text/javascript' : 'application/gzip');
          res.end(readFileSync(OCR_FILES[path]));
          return;
        }
        if (path === 'miniapp') req.url = '/miniapp.html';
        next();
      });
    },
    // Build: copy the files into dist/ocr.
    generateBundle() {
      for (const [fileName, src] of Object.entries(OCR_FILES)) {
        this.emitFile({ type: 'asset', fileName, source: readFileSync(src) });
      }
    },
  };
}

// The production CSP is sent by FastAPI (app/main.py): connect-src 'self' everywhere.
export default defineConfig({
  plugins: [react(), gashaMiniApp()],
  // Read VITE_* vars from the repo-root .env (only VITE_-prefixed vars reach the browser).
  envDir: '..',
  build: {
    sourcemap: false,
    chunkSizeWarningLimit: 4096, // lazy model/OCR chunks are large by nature
    rollupOptions: {
      input: { main: 'index.html', miniapp: 'miniapp.html' },
    },
  },
  server: { proxy: { '/api': 'http://localhost:8000' } },
});

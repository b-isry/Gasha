// On-device OCR (Amharic + English). tesseract.js is loaded only when she taps "Read text".
// Worker, engine and language files are served from this site (/ocr/), never a CDN.
// cacheMethod 'none' keeps language data out of IndexedDB; the worker is ended after use.

const base = (path) => new URL(path, window.location.origin).href;

export async function readText(image, onProgress) {
  const { createWorker } = await import('tesseract.js');
  const worker = await createWorker('amh+eng', 1 /* LSTM only */, {
    workerPath: base('/ocr/worker.min.js'),
    corePath: base('/ocr/core/'),
    langPath: base('/ocr/lang'),
    workerBlobURL: false,
    cacheMethod: 'none',
    gzip: true,
    logger: (m) => onProgress?.(m.progress || 0),
  });
  try {
    const { data } = await worker.recognize(image);
    return (data.text || '').replace(/[ \t]+\n/g, '\n').trim();
  } finally {
    await worker.terminate();
  }
}

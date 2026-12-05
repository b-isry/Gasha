// On-device nudity check (NSFWJS MobileNetV2). The model is bundled into this site's
// JS chunks and loaded only on the first check; the photo stays in RAM.

let modelPromise = null;

async function loadModel() {
  const tf = await import('@tensorflow/tfjs');
  tf.enableProdMode();
  try {
    await tf.setBackend('webgl');
  } catch {
    await tf.setBackend('cpu');
  }
  await tf.ready();
  const [{ load }, { MobileNetV2Model }] = await Promise.all([
    import('nsfwjs/core'),
    import('nsfwjs/models/mobilenet_v2'),
  ]);
  return load('MobileNetV2', { modelDefinitions: [MobileNetV2Model] });
}

// Returns 'red' (likely intimate), 'yellow' (suggestive) or 'green'.
export async function nudityBadge(imgElement) {
  modelPromise ||= loadModel().catch((err) => {
    modelPromise = null;
    throw err;
  });
  const model = await modelPromise;
  const preds = await model.classify(imgElement);
  const p = Object.fromEntries(preds.map((x) => [x.className, x.probability]));
  if ((p.Porn || 0) + (p.Hentai || 0) >= 0.6) return 'red';
  if ((p.Sexy || 0) + (p.Porn || 0) + (p.Hentai || 0) >= 0.5) return 'yellow';
  return 'green';
}

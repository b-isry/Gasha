// Proof Box API calls. Auth = Telegram initData header + PIN (from React state only).
// Responses are never cached (cache: 'no-store'; the server also sends no-store).
import { initData } from './telegram.js';

export class ApiError extends Error {
  constructor(status, lockedUntil) {
    super(`HTTP ${status}`);
    this.status = status;
    this.lockedUntil = lockedUntil || '';
  }
}

async function call(method, path, { pin, body } = {}) {
  const headers = { 'X-Telegram-Init-Data': initData() };
  if (pin && method === 'GET') headers['X-Gasha-Pin'] = pin;
  if (body) headers['Content-Type'] = 'application/json';
  let res;
  try {
    res = await fetch(`/api/v1${path}`, {
      method,
      headers,
      body: body ? JSON.stringify(body) : undefined,
      cache: 'no-store',
      credentials: 'same-origin',
    });
  } catch {
    throw new ApiError(0);
  }
  if (!res.ok) throw new ApiError(res.status, res.headers.get('X-Locked-Until'));
  return res;
}

export async function listItems(pin) {
  const data = await (await call('GET', '/proof', { pin })).json();
  return data.items || [];
}

// payload: { evidence_hash, category, source, size, details } - never the text or photo.
export async function addItem(pin, payload) {
  const data = await (await call('POST', '/proof', { body: { pin, ...payload } })).json();
  return data.item;
}

export async function exportPdf(pin) {
  const res = await call('GET', '/proof/export.pdf', { pin });
  return { blob: await res.blob(), sha256: res.headers.get('X-PDF-SHA256') || '' };
}

export async function wipeAll(pin) {
  await call('POST', '/user/wipe', { body: { pin } });
}

export async function sha256Hex(data) {
  const bytes = typeof data === 'string' ? new TextEncoder().encode(data) : data;
  const digest = await crypto.subtle.digest('SHA-256', bytes);
  return [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, '0')).join('');
}

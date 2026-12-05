// Telegram WebApp glue. Works outside Telegram too (every call is optional).

export const webApp = () => window.Telegram?.WebApp;

// Telegram theme key -> our CSS variable (see styles.css :root).
const THEME_VARS = {
  bg_color: '--bg',
  text_color: '--ink',
  hint_color: '--muted',
  link_color: '--brand',
  button_color: '--brand',
  button_text_color: '--brand-ink',
  section_bg_color: '--card',
  section_separator_color: '--line',
};

export function applyTheme() {
  const params = webApp()?.themeParams || {};
  const root = document.documentElement.style;
  for (const [key, cssVar] of Object.entries(THEME_VARS)) {
    if (params[key]) root.setProperty(cssVar, params[key]);
  }
  // Older clients have no section colours: fall back to secondary_bg_color.
  if (!params.section_bg_color && params.secondary_bg_color) {
    root.setProperty('--card', params.secondary_bg_color);
  }
}

export function initTelegram() {
  const app = webApp();
  if (!app) return;
  app.ready();
  app.expand();
  applyTheme();
  app.onEvent('themeChanged', applyTheme);
}

export function telegramLang() {
  return webApp()?.initDataUnsafe?.user?.language_code?.slice(0, 2) || '';
}

// sendData works only when the Mini App was opened from the bot's reply-keyboard button.
// Menu-button and link launches carry a query_id (or nothing at all) instead.
export function canSendData() {
  const app = webApp();
  return Boolean(inTelegram() && !app.initDataUnsafe?.query_id);
}

export function inTelegram() {
  const app = webApp();
  return Boolean(app && app.platform && app.platform !== 'unknown');
}

// Signed launch data for our API (validated by the server). Never stored by us.
export const initData = () => webApp()?.initData || '';

export const SEND_LIMIT_BYTES = 4096;

// Cut to at most `limit` UTF-8 bytes without splitting a character.
export function clipUtf8(text, limit = SEND_LIMIT_BYTES) {
  const enc = new TextEncoder();
  if (enc.encode(text).length <= limit) return text;
  let out = '';
  let used = 0;
  for (const ch of text) {
    const n = enc.encode(ch).length;
    if (used + n > limit) break;
    out += ch;
    used += n;
  }
  return out;
}

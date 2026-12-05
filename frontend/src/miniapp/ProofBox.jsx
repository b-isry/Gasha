import { useCallback, useEffect, useRef, useState } from 'react';
import { ApiError, addItem, exportPdf, listItems, sha256Hex, wipeAll } from './proofApi.js';
import { initData, webApp } from './telegram.js';
import { t } from '../i18n.js';

// Proof Box in the Mini App. The PIN and items live in React state only and are cleared
// on lock (button, 5 minutes without activity, or leaving this screen). Text and photos
// never leave the phone: only a SHA-256 made here plus category/size codes are sent.
// A decoy PIN is handled by the server (it shows an empty box and stores nothing).

const IDLE_MS = 5 * 60 * 1000;
const CATEGORIES = [
  'other',
  'rude',
  'sexual_harassment',
  'blackmail',
  'stalking',
  'physical_danger',
  'scam',
  'phishing',
  'telebirr_extortion',
];
const PIN_RE = /^\d{4,8}$/;

function errorText(lang, err) {
  const status = err instanceof ApiError ? err.status : 0;
  if (status === 423) {
    const until = err.lockedUntil ? new Date(err.lockedUntil) : null;
    const time = until && !Number.isNaN(until.getTime()) ? until.toLocaleTimeString() : '';
    return t(lang, 'pb_err_locked', { time });
  }
  const key = { 401: 'pb_err_auth', 429: 'pb_err_rate', 503: 'pb_err_pdf', 422: 'pb_err_invalid' }[status];
  return t(lang, key || 'pb_err_network');
}

export default function ProofBox({ lang, draft, clearDraft }) {
  const [pin, setPin] = useState('');
  const [pinInput, setPinInput] = useState('');
  const [items, setItems] = useState(null); // null = locked
  const [screen, setScreen] = useState('pin'); // pin | list | add | wipe | wiped
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [addText, setAddText] = useState('');
  const [category, setCategory] = useState('other');
  const [pdf, setPdf] = useState(null); // { url, sha256 }
  const lastActive = useRef(Date.now());
  const unlocked = items !== null;

  const lock = useCallback((reason = '') => {
    setPin('');
    setPinInput('');
    setItems(null);
    setAddText('');
    setCategory('other');
    setPdf((old) => {
      if (old) URL.revokeObjectURL(old.url);
      return null;
    });
    setScreen('pin');
    setError('');
    setNotice(reason);
  }, []);

  // Leaving the Proof Box screen locks it.
  useEffect(() => () => lock(), [lock]);

  // 5-minute inactivity auto-lock.
  useEffect(() => {
    if (!unlocked) return undefined;
    lastActive.current = Date.now();
    const touch = () => {
      lastActive.current = Date.now();
    };
    const events = ['pointerdown', 'keydown', 'input', 'touchstart', 'scroll'];
    events.forEach((e) => window.addEventListener(e, touch, { passive: true }));
    const timer = setInterval(() => {
      if (Date.now() - lastActive.current > IDLE_MS) lock(t(lang, 'pb_auto_locked'));
    }, 10000);
    return () => {
      events.forEach((e) => window.removeEventListener(e, touch));
      clearInterval(timer);
    };
  }, [unlocked, lock, lang]);

  // A photo-check result waiting to be saved opens the add screen after unlocking.
  useEffect(() => {
    if (unlocked && draft && screen === 'list') setScreen('add');
  }, [unlocked, draft, screen]);

  // Telegram BackButton: sub-screen -> list, list/pin -> photo check.
  useEffect(() => {
    const back = webApp()?.BackButton;
    if (!back) return undefined;
    const onBack = () => {
      if (screen === 'add' || screen === 'wipe') setScreen('list');
      else window.location.hash = '';
    };
    back.show();
    back.onClick(onBack);
    return () => {
      back.offClick(onBack);
      back.hide();
    };
  }, [screen]);

  async function run(fn) {
    setBusy(true);
    setError('');
    setNotice('');
    try {
      await fn();
    } catch (err) {
      setError(errorText(lang, err));
      if (err instanceof ApiError && (err.status === 401 || err.status === 423) && unlocked) lock();
    } finally {
      setBusy(false);
    }
  }

  function unlock(e) {
    e.preventDefault();
    const entered = pinInput;
    setPinInput('');
    if (!PIN_RE.test(entered)) {
      setError(t(lang, 'pb_pin_format'));
      return;
    }
    run(async () => {
      const list = await listItems(entered);
      setPin(entered);
      setItems(list);
      setScreen('list');
    });
  }

  function save() {
    run(async () => {
      let payload;
      if (draft) {
        payload = { ...draft, category };
      } else {
        const text = addText;
        if (!text.trim()) return;
        payload = { evidence_hash: await sha256Hex(text), category, source: 'text', size: text.length };
      }
      const item = await addItem(pin, payload);
      setAddText('');
      setCategory('other');
      if (draft) clearDraft();
      setItems((old) => [...(old || []), item]);
      setScreen('list');
      setNotice(t(lang, 'pb_saved'));
    });
  }

  function makePdf() {
    run(async () => {
      const { blob, sha256 } = await exportPdf(pin);
      setPdf((old) => {
        if (old) URL.revokeObjectURL(old.url);
        return { url: URL.createObjectURL(blob), sha256 };
      });
    });
  }

  function wipe() {
    run(async () => {
      await wipeAll(pin);
      lock();
      if (draft) clearDraft();
      setScreen('wiped');
    });
  }

  if (!initData()) {
    return (
      <main className="page miniapp">
        <h1>{t(lang, 'pb_title')}</h1>
        <p className="alert yellow">{t(lang, 'pb_need_telegram')}</p>
      </main>
    );
  }

  return (
    <main className="page miniapp">
      <h1>{t(lang, 'pb_title')}</h1>
      <p className="muted">🔒 {t(lang, 'pb_privacy')}</p>
      {notice && <p className="alert green">{notice}</p>}
      {error && (
        <p className="alert red" role="alert">
          {error}
        </p>
      )}

      {screen === 'wiped' && <p className="alert green">{t(lang, 'pb_wiped')}</p>}

      {(screen === 'pin' || screen === 'wiped') && (
        <form onSubmit={unlock}>
          <label className="field">
            <span>{t(lang, 'pb_pin')}</span>
            <input
              type="password"
              inputMode="numeric"
              autoComplete="off"
              maxLength={8}
              value={pinInput}
              onChange={(e) => setPinInput(e.target.value.replace(/\D/g, ''))}
            />
          </label>
          <button type="submit" className="btn primary" disabled={busy || pinInput.length < 4}>
            {busy ? t(lang, 'pb_working') : t(lang, 'pb_open')}
          </button>
          <p className="hint">{t(lang, 'pb_pin_hint')}</p>
        </form>
      )}

      {unlocked && screen === 'list' && (
        <>
          <div className="row">
            <button type="button" className="btn primary" onClick={() => setScreen('add')}>
              {t(lang, 'pb_add')}
            </button>
            <button type="button" className="btn" disabled={busy || !items.length} onClick={makePdf}>
              {t(lang, 'pb_export')}
            </button>
            <button type="button" className="btn" onClick={() => lock()}>
              {t(lang, 'pb_lock')}
            </button>
          </div>
          {pdf && (
            <section className="result">
              <a className="btn primary" href={pdf.url} download="record.pdf">
                {t(lang, 'pb_pdf_save')}
              </a>
              {pdf.sha256 && (
                <p className="hint">
                  {t(lang, 'pb_pdf_hash')} <code className="hash">{pdf.sha256}</code>
                </p>
              )}
              <p className="hint">{t(lang, 'pb_pdf_fallback')}</p>
            </section>
          )}
          <h2>{t(lang, 'pb_items', { n: items.length })}</h2>
          {items.length === 0 ? (
            <p>{t(lang, 'pb_empty')}</p>
          ) : (
            <ul className="proof-list">
              {items.map((it) => (
                <li key={`${it.evidence_hash}-${it.created_at}`}>
                  <strong>{t(lang, `pb_cat_${it.category}`)}</strong>{' '}
                  <span className="muted">{formatDate(it.created_at)}</span>
                  <div className="hint">{it.redacted_summary}</div>
                  <code className="hash" title={it.evidence_hash}>
                    {it.evidence_hash.slice(0, 16)}…
                  </code>
                </li>
              ))}
            </ul>
          )}
          <p className="hint">{t(lang, 'pb_keep_original')}</p>
          <button type="button" className="btn danger" onClick={() => setScreen('wipe')}>
            {t(lang, 'pb_wipe')}
          </button>
        </>
      )}

      {unlocked && screen === 'add' && (
        <section className="result">
          <h2>{t(lang, 'pb_add')}</h2>
          {draft ? (
            <p>
              {t(lang, 'pb_from_photo')} <code className="hash">{draft.evidence_hash.slice(0, 16)}…</code>
            </p>
          ) : (
            <label className="field">
              <span>{t(lang, 'pb_paste')}</span>
              <textarea
                rows={5}
                maxLength={20000}
                value={addText}
                onChange={(e) => setAddText(e.target.value)}
              />
              <span className="hint">{t(lang, 'pb_paste_hint')}</span>
            </label>
          )}
          <label className="field">
            <span>{t(lang, 'pb_category')}</span>
            <select value={category} onChange={(e) => setCategory(e.target.value)}>
              {CATEGORIES.map((c) => (
                <option key={c} value={c}>
                  {t(lang, `pb_cat_${c}`)}
                </option>
              ))}
            </select>
          </label>
          <div className="row">
            <button
              type="button"
              className="btn primary"
              disabled={busy || (!draft && !addText.trim())}
              onClick={save}
            >
              {busy ? t(lang, 'pb_working') : t(lang, 'pb_save')}
            </button>
            <button
              type="button"
              className="btn"
              onClick={() => {
                if (draft) clearDraft();
                setAddText('');
                setScreen('list');
              }}
            >
              {t(lang, 'pb_cancel')}
            </button>
          </div>
        </section>
      )}

      {unlocked && screen === 'wipe' && (
        <section className="result">
          <p className="alert red">{t(lang, 'pb_wipe_confirm')}</p>
          <div className="row">
            <button type="button" className="btn danger" disabled={busy} onClick={wipe}>
              {t(lang, 'pb_wipe_yes')}
            </button>
            <button type="button" className="btn" onClick={() => setScreen('list')}>
              {t(lang, 'pb_cancel')}
            </button>
          </div>
        </section>
      )}
    </main>
  );
}

function formatDate(iso) {
  const d = new Date(iso);
  return Number.isNaN(d.getTime()) ? iso : d.toLocaleString();
}

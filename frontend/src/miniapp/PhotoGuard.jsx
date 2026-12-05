import { useEffect, useMemo, useRef, useState } from 'react';
import { readExif, stripMetadata } from './exif.js';
import { captionRisk } from './captionRules.js';
import { canSendData, clipUtf8, inTelegram, webApp } from './telegram.js';
import { sha256Hex } from './proofApi.js';
import { t } from '../i18n.js';

// Everything here runs in browser RAM: no image upload, no localStorage, no IndexedDB.
// OCR (tesseract.js) and the nudity model (NSFWJS) are lazy-loaded from this site only.
// The only thing that can leave the phone is screenshot text, and only when she taps
// "Send" (Telegram sendData puts it in her chat with the bot).
// Object URLs are revoked on clear/unmount so the image does not linger.

const RANK = { green: 0, yellow: 1, red: 2 };
const EMOJI = { green: '🟢', yellow: '🟡', red: '🔴' };

function worst(...badges) {
  return badges.filter((b) => b in RANK).reduce((a, b) => (RANK[b] > RANK[a] ? b : a), 'green');
}

export default function PhotoGuard({ lang, onSaveProof }) {
  const [file, setFile] = useState(null);
  const [caption, setCaption] = useState('');
  const [busy, setBusy] = useState('');
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [previewUrl, setPreviewUrl] = useState('');
  const [cleanUrl, setCleanUrl] = useState('');
  const [ocrText, setOcrText] = useState(null);
  const [ocrProgress, setOcrProgress] = useState(0);
  const cleanBlob = useRef(null);
  const inputRef = useRef(null);
  const imgRef = useRef(null);
  const sendable = canSendData();
  const inTg = inTelegram();

  // Revoke object URLs when they change or the component unmounts.
  useEffect(() => () => previewUrl && URL.revokeObjectURL(previewUrl), [previewUrl]);
  useEffect(() => () => cleanUrl && URL.revokeObjectURL(cleanUrl), [cleanUrl]);

  // Telegram BackButton: visible while a photo is open; it clears the screen.
  useEffect(() => {
    const back = webApp()?.BackButton;
    if (!back) return undefined;
    if (!file) {
      back.hide();
      return undefined;
    }
    back.show();
    back.onClick(clear);
    return () => {
      back.offClick(clear);
      back.hide();
    };
  }, [file]);

  // Proof Box gets the SHA-256 of the ORIGINAL file (made here) and codes, never the photo.
  async function saveToProof() {
    if (!file || !result) return;
    try {
      const details = [];
      if (result.meta?.gps) details.push('gps');
      if (result.meta?.make || result.meta?.model) details.push('device');
      if (result.meta?.dateTime) details.push('time');
      if (result.nsfw === 'red' || result.nsfw === 'yellow') details.push('nudity');
      if (result.cap.reasons.length) details.push('caption_personal');
      const hash = await sha256Hex(new Uint8Array(await file.arrayBuffer()));
      onSaveProof?.({ evidence_hash: hash, source: 'photo', size: file.size, details });
    } catch {
      setError(t(lang, 'pg_error'));
    }
  }

  const ocrRisk = useMemo(() => (ocrText ? captionRisk(ocrText) : null), [ocrText]);

  function clear() {
    setFile(null);
    setCaption('');
    setResult(null);
    setError('');
    setPreviewUrl('');
    setCleanUrl('');
    setOcrText(null);
    cleanBlob.current = null;
    if (inputRef.current) inputRef.current.value = '';
  }

  function onPick(e) {
    const picked = e.target.files && e.target.files[0];
    setResult(null);
    setError('');
    setCleanUrl('');
    setOcrText(null);
    cleanBlob.current = null;
    setFile(picked || null);
    setPreviewUrl(picked ? URL.createObjectURL(picked) : '');
  }

  async function nudity() {
    try {
      const img = imgRef.current;
      await img.decode();
      const { nudityBadge } = await import('./nsfw.js');
      return await nudityBadge(img);
    } catch {
      return 'unavailable';
    }
  }

  async function check() {
    if (!file) return;
    setBusy('check');
    setError('');
    try {
      const meta = await readExif(file);
      const clean = await stripMetadata(file);
      const after = await readExif(clean);
      const cap = captionRisk(caption);
      const nsfw = await nudity();

      const metaBadge = meta?.gps ? 'red' : meta && (meta.make || meta.model || meta.dateTime) ? 'yellow' : 'green';
      cleanBlob.current = clean;
      setCleanUrl(URL.createObjectURL(clean));
      setResult({
        meta,
        cap,
        nsfw,
        originalBadge: worst(metaBadge, cap.badge, nsfw),
        // Posting the clean copy: the caption and the picture itself can still be risky.
        cleanBadge: worst(cap.badge, nsfw),
        cleanVerified: !after || (!after.gps && !after.make && !after.model && !after.dateTime),
      });
    } catch {
      setError(t(lang, 'pg_error'));
    } finally {
      setBusy('');
    }
  }

  async function readScreenshot() {
    if (!file) return;
    setBusy('ocr');
    setError('');
    setOcrProgress(0);
    try {
      const { readText } = await import('./ocr.js');
      setOcrText(clipUtf8(await readText(file, setOcrProgress)));
    } catch {
      setError(t(lang, 'pg_ocr_error'));
    } finally {
      setBusy('');
    }
  }

  function sendText() {
    const data = clipUtf8((ocrText || '').trim());
    if (data && sendable) webApp().sendData(data); // Telegram closes the Mini App
  }

  async function share() {
    const blob = cleanBlob.current;
    if (!blob) return;
    const f = new File([blob], 'photo-clean.jpg', { type: 'image/jpeg' });
    try {
      await navigator.share({ files: [f] });
    } catch {
      /* user cancelled */
    }
  }

  const canShare =
    typeof navigator !== 'undefined' &&
    navigator.canShare &&
    navigator.canShare({ files: [new File([new Blob()], 'x.jpg', { type: 'image/jpeg' })] });

  return (
    <main className="page miniapp">
      <h1>{t(lang, 'pg_title')}</h1>
      <p className="muted">🔒 {t(lang, 'pg_privacy')}</p>

      <label className="file-pick">
        <span>{t(lang, 'pg_pick')}</span>
        <input ref={inputRef} type="file" accept="image/*" onChange={onPick} />
      </label>

      {previewUrl && <img ref={imgRef} className="preview" src={previewUrl} alt="" />}

      <label className="field">
        <span>{t(lang, 'pg_caption')}</span>
        <textarea
          value={caption}
          maxLength={2000}
          rows={3}
          placeholder={t(lang, 'pg_caption_ph')}
          onChange={(e) => setCaption(e.target.value)}
        />
      </label>

      <div className="row">
        <button type="button" className="btn primary" disabled={!file || !!busy} onClick={check}>
          {busy === 'check' ? t(lang, 'pg_working') : t(lang, 'pg_check')}
        </button>
        <button type="button" className="btn" disabled={!file || !!busy} onClick={readScreenshot}>
          {busy === 'ocr'
            ? t(lang, 'pg_ocr_working', { pct: Math.round(ocrProgress * 100) })
            : t(lang, 'pg_ocr_btn')}
        </button>
        <button type="button" className="btn" onClick={clear}>
          {t(lang, 'pg_clear')}
        </button>
      </div>
      {busy && <p className="hint">{t(lang, 'pg_first_load')}</p>}

      {error && <p className="alert red">{error}</p>}

      {result && (
        <section className="result" aria-live="polite">
          <div className={`badge ${result.originalBadge}`}>
            {EMOJI[result.originalBadge]} {t(lang, `pg_${result.originalBadge}`)}
          </div>

          <h2>{t(lang, 'pg_found')}</h2>
          <MetaList meta={result.meta} lang={lang} />

          {result.nsfw === 'red' && <p className="alert red">{t(lang, 'pg_nsfw_red')}</p>}
          {result.nsfw === 'yellow' && <p className="alert yellow">{t(lang, 'pg_nsfw_yellow')}</p>}
          {result.nsfw === 'unavailable' && <p className="hint">{t(lang, 'pg_nsfw_unavailable')}</p>}

          {result.cap.reasons.length > 0 && (
            <>
              <h2>{t(lang, 'pg_caption_found')}</h2>
              <ReasonList reasons={result.cap.reasons} lang={lang} />
            </>
          )}

          <div className={`badge ${result.cleanBadge}`}>
            {EMOJI[result.cleanBadge]} {t(lang, 'pg_cleaned')}
          </div>
          {result.cleanVerified && <p className="muted">{t(lang, 'pg_cleaned_check')}</p>}

          <div className="row">
            <a className="btn primary" href={cleanUrl} download="photo-clean.jpg">
              {t(lang, 'pg_download')}
            </a>
            {canShare && (
              <button type="button" className="btn" onClick={share}>
                {t(lang, 'pg_share')}
              </button>
            )}
            {onSaveProof && (
              <button type="button" className="btn" onClick={saveToProof}>
                {t(lang, 'pg_save_proof')}
              </button>
            )}
          </div>
          <p className="muted">💡 {t(lang, 'pg_tip')}</p>
        </section>
      )}

      {ocrText !== null && (
        <section className="result" aria-live="polite">
          <h2>{t(lang, 'pg_ocr_title')}</h2>
          {ocrText ? (
            <>
              <textarea
                className="ocr-text"
                value={ocrText}
                rows={6}
                aria-label={t(lang, 'pg_ocr_title')}
                onChange={(e) => setOcrText(clipUtf8(e.target.value))}
              />
              <p className="hint">{t(lang, 'pg_ocr_edit')}</p>
              {ocrRisk && (
                <div className={`badge ${ocrRisk.badge}`}>
                  {EMOJI[ocrRisk.badge]} {t(lang, `pg_ocr_${ocrRisk.badge}`)}
                </div>
              )}
              {ocrRisk?.reasons.length > 0 && <ReasonList reasons={ocrRisk.reasons} lang={lang} />}
              {sendable ? (
                <>
                  <button type="button" className="btn primary" onClick={sendText}>
                    {t(lang, 'pg_send')}
                  </button>
                  <p className="hint">{t(lang, 'pg_send_note')}</p>
                </>
              ) : (
                inTg && <p className="hint">{t(lang, 'pg_send_how')}</p>
              )}
            </>
          ) : (
            <p>{t(lang, 'pg_ocr_none')}</p>
          )}
        </section>
      )}
    </main>
  );
}

function ReasonList({ reasons, lang }) {
  return (
    <ul>
      {reasons.map((r) => (
        <li key={r}>{t(lang, `r_${r}`)}</li>
      ))}
    </ul>
  );
}

function MetaList({ meta, lang }) {
  if (meta?.unreadable) return <p>{t(lang, 'pg_unknown')}</p>;
  const items = [];
  if (meta?.gps) {
    items.push(t(lang, 'pg_gps', { lat: meta.gps.lat.toFixed(3), lon: meta.gps.lon.toFixed(3) }));
  }
  const device = [meta?.make, meta?.model].filter(Boolean).join(' ');
  if (device) items.push(t(lang, 'pg_device', { device }));
  if (meta?.dateTime) items.push(t(lang, 'pg_time', { time: meta.dateTime }));
  if (!items.length) return <p>{t(lang, 'pg_none')}</p>;
  return (
    <ul>
      {items.map((x) => (
        <li key={x}>{x}</li>
      ))}
    </ul>
  );
}

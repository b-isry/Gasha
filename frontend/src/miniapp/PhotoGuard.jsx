import { useEffect, useRef, useState } from 'react';
import { readExif, stripMetadata } from './exif.js';
import { captionRisk } from './captionRules.js';
import { t } from '../i18n.js';

// Everything here runs in browser RAM. No fetch, no localStorage, no IndexedDB.
// Object URLs are revoked on clear/unmount so the image does not linger.

const RANK = { green: 0, yellow: 1, red: 2 };
const EMOJI = { green: '🟢', yellow: '🟡', red: '🔴' };

function worst(...badges) {
  return badges.reduce((a, b) => (RANK[b] > RANK[a] ? b : a), 'green');
}

export default function PhotoGuard({ lang }) {
  const [file, setFile] = useState(null);
  const [caption, setCaption] = useState('');
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [previewUrl, setPreviewUrl] = useState('');
  const [cleanUrl, setCleanUrl] = useState('');
  const cleanBlob = useRef(null);
  const inputRef = useRef(null);

  useEffect(() => {
    window.Telegram?.WebApp?.ready?.();
  }, []);

  // Revoke object URLs when they change or the component unmounts.
  useEffect(() => () => previewUrl && URL.revokeObjectURL(previewUrl), [previewUrl]);
  useEffect(() => () => cleanUrl && URL.revokeObjectURL(cleanUrl), [cleanUrl]);

  function clear() {
    setFile(null);
    setCaption('');
    setResult(null);
    setError('');
    setPreviewUrl('');
    setCleanUrl('');
    cleanBlob.current = null;
    if (inputRef.current) inputRef.current.value = '';
  }

  function onPick(e) {
    const picked = e.target.files && e.target.files[0];
    setResult(null);
    setError('');
    setCleanUrl('');
    cleanBlob.current = null;
    setFile(picked || null);
    setPreviewUrl(picked ? URL.createObjectURL(picked) : '');
  }

  async function check() {
    if (!file) return;
    setBusy(true);
    setError('');
    try {
      const meta = await readExif(file);
      const clean = await stripMetadata(file);
      const after = await readExif(clean);
      const cap = captionRisk(caption);

      const metaBadge = meta?.gps ? 'red' : meta && (meta.make || meta.model || meta.dateTime) ? 'yellow' : 'green';
      cleanBlob.current = clean;
      setCleanUrl(URL.createObjectURL(clean));
      setResult({
        meta,
        cap,
        originalBadge: worst(metaBadge, cap.badge),
        // Posting the clean copy: only the caption can still leak details.
        cleanBadge: cap.badge,
        cleanVerified: !after || (!after.gps && !after.make && !after.model && !after.dateTime),
      });
    } catch {
      setError(t(lang, 'pg_error'));
    } finally {
      setBusy(false);
    }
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

      {previewUrl && <img className="preview" src={previewUrl} alt="" />}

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
        <button type="button" className="btn primary" disabled={!file || busy} onClick={check}>
          {busy ? t(lang, 'pg_working') : t(lang, 'pg_check')}
        </button>
        <button type="button" className="btn" onClick={clear}>
          {t(lang, 'pg_clear')}
        </button>
      </div>

      {error && <p className="alert red">{error}</p>}

      {result && (
        <section className="result" aria-live="polite">
          <div className={`badge ${result.originalBadge}`}>
            {EMOJI[result.originalBadge]} {t(lang, `pg_${result.originalBadge}`)}
          </div>

          <h2>{t(lang, 'pg_found')}</h2>
          <MetaList meta={result.meta} lang={lang} />

          {result.cap.reasons.length > 0 && (
            <>
              <h2>{t(lang, 'pg_caption_found')}</h2>
              <ul>
                {result.cap.reasons.map((r) => (
                  <li key={r}>{t(lang, `r_${r}`)}</li>
                ))}
              </ul>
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
          </div>
          <p className="muted">💡 {t(lang, 'pg_tip')}</p>
        </section>
      )}
    </main>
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

import { useState } from 'react';
import './hubStrings.js';
import { t } from '../i18n.js';

// Zero-storage message helper + policy brief. The text is sent once to our own rule-based
// endpoint (never logged, never stored) and kept only in React state until "Clear".
// No localStorage, no IndexedDB, no analytics. Donate links out; no payment data here.

const EMOJI = { green: '🟢', yellow: '🟡', red: '🔴' };
// Set VITE_DONATE_URL at build time to the team's official donation page.
const DONATE_URL = import.meta.env.VITE_DONATE_URL || '';

export default function PublicHub({ lang }) {
  const [text, setText] = useState('');
  const [result, setResult] = useState(null);
  const [state, setState] = useState('idle'); // idle | busy | err | rate

  async function check(e) {
    e.preventDefault();
    if (!text.trim()) return;
    setState('busy');
    try {
      const res = await fetch('/api/v1/analyze/message', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text }),
      });
      if (res.ok) {
        setResult(await res.json());
        setState('idle');
      } else {
        setState(res.status === 429 ? 'rate' : 'err');
      }
    } catch {
      setState('err');
    }
  }

  function clear() {
    setText('');
    setResult(null);
    setState('idle');
  }

  return (
    <main className="page">
      <p><a href="/">{t(lang, 'hub_back')}</a></p>
      <h1>{t(lang, 'hub_title')}</h1>
      <p className="muted">🔒 {t(lang, 'hub_intro')}</p>

      <form onSubmit={check}>
        <label className="field">
          <span>{t(lang, 'hub_label')}</span>
          <textarea rows={5} maxLength={4000} value={text} autoComplete="off"
            onChange={(e) => setText(e.target.value)} />
        </label>
        <div className="row">
          <button className="btn primary" disabled={state === 'busy' || !text.trim()}>
            {state === 'busy' ? t(lang, 'hub_checking') : t(lang, 'hub_check')}
          </button>
          <button type="button" className="btn" onClick={clear}>{t(lang, 'hub_clear')}</button>
        </div>
      </form>

      {state === 'err' && <p className="alert red" role="alert">{t(lang, 'hub_error')}</p>}
      {state === 'rate' && <p className="alert red" role="alert">{t(lang, 'hub_rate')}</p>}
      {result && <Result result={result} lang={lang} />}

      <p className="muted">{t(lang, 'hub_bot')}</p>

      <section>
        <h2>{t(lang, 'hub_policy_title')}</h2>
        <p>{t(lang, 'hub_policy_text')}</p>
        <a className="btn" href="/api/v1/policy/brief.pdf" target="_blank" rel="noopener noreferrer">
          {t(lang, 'hub_policy_btn')}
        </a>
      </section>

      <section id="donate">
        <h2>{t(lang, 'don_title')}</h2>
        <p>{t(lang, 'don_text')}</p>
        <ul>
          <li>{t(lang, 'don_use1')}</li>
          <li>{t(lang, 'don_use2')}</li>
          <li>{t(lang, 'don_use3')}</li>
        </ul>
        {DONATE_URL ? (
          <a className="btn gold" href={DONATE_URL} rel="noopener noreferrer">{t(lang, 'don_btn')}</a>
        ) : (
          <p className="muted">{t(lang, 'don_soon')}</p>
        )}
      </section>
    </main>
  );
}

function Result({ result, lang }) {
  const { level, label, flags, badge } = result;
  const header = level ? t(lang, `lv_${label}`) : t(lang, flags.length ? 'lv_caution' : 'lv_none');
  const advice = [];
  if (level) advice.push(t(lang, `ad_${label}`));
  flags.forEach((f) => advice.push(t(lang, `ad_${f}`)));
  if (!level && !flags.length) advice.push(t(lang, 'ad_none'));
  else advice.push(t(lang, 'ad_dont_reply'));
  if (badge === 'red') advice.push(t(lang, 'ad_help'));

  return (
    <section className="result" aria-live="polite">
      <div className={`badge ${badge}`}>{EMOJI[badge]} {header}</div>
      <ul>
        {advice.map((a) => <li key={a}>{a}</li>)}
      </ul>
    </section>
  );
}

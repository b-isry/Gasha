import { useState } from 'react';
import { t } from '../i18n.js';

const EMPTY = { full_name: '', institution: '', email: '', message: '', website: '' };

// Public researcher application. Honeypot field `website`; limits mirror the API.
// The server reply is never rendered; only our own fixed strings are shown.
export default function ResearchApply({ lang }) {
  const [form, setForm] = useState(EMPTY);
  const [state, setState] = useState('idle'); // idle | sending | ok | err | rate

  const set = (key) => (e) => setForm({ ...form, [key]: e.target.value });

  async function submit(e) {
    e.preventDefault();
    setState('sending');
    try {
      const res = await fetch('/api/v1/research/apply', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(form),
      });
      if (res.status === 201) {
        setForm(EMPTY);
        setState('ok');
      } else {
        setState(res.status === 429 ? 'rate' : 'err');
      }
    } catch {
      setState('err');
    }
  }

  if (state === 'ok') return <p className="alert green" role="status">{t(lang, 'f_ok')}</p>;

  return (
    <form className="apply" onSubmit={submit} noValidate={false}>
      <label className="field">
        <span>{t(lang, 'f_name')}</span>
        <input required minLength={2} maxLength={100} autoComplete="name"
          value={form.full_name} onChange={set('full_name')} />
      </label>
      <label className="field">
        <span>{t(lang, 'f_inst')}</span>
        <input required minLength={2} maxLength={150} autoComplete="organization"
          value={form.institution} onChange={set('institution')} />
      </label>
      <label className="field">
        <span>{t(lang, 'f_email')}</span>
        <input required type="email" minLength={5} maxLength={254} autoComplete="email"
          value={form.email} onChange={set('email')} />
      </label>
      <label className="field">
        <span>{t(lang, 'f_msg')}</span>
        <textarea required minLength={20} maxLength={2000} rows={6}
          value={form.message} onChange={set('message')} />
        <small className="hint">{t(lang, 'f_msg_hint')} ({form.message.length}/2000)</small>
      </label>

      {/* Honeypot: hidden from people and screen readers; bots tend to fill it. */}
      <div className="hp" aria-hidden="true">
        <label>
          Website
          <input tabIndex={-1} autoComplete="off" value={form.website} onChange={set('website')} />
        </label>
      </div>

      {state === 'err' && <p className="alert red" role="alert">{t(lang, 'f_err')}</p>}
      {state === 'rate' && <p className="alert red" role="alert">{t(lang, 'f_rate')}</p>}

      <button type="submit" className="btn primary" disabled={state === 'sending'}>
        {state === 'sending' ? t(lang, 'f_sending') : t(lang, 'f_submit')}
      </button>
    </form>
  );
}

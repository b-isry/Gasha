import './landingStrings.js';
import './hubStrings.js';
import { t } from '../i18n.js';
import ResearchApply from './ResearchApply.jsx';

// Set VITE_BOT_USERNAME at build time (e.g. VITE_BOT_USERNAME=my_bot npm run build).
const BOT = import.meta.env.VITE_BOT_USERNAME || '';

const FEATURES = [
  ['🔍', 'f1'],
  ['🗂', 'f2'],
  ['👭', 'f3'],
  ['📷', 'f4'],
  ['🛡', 'f5'],
];

export default function Landing({ lang }) {
  return (
    <main className="landing">
      <header className="hero">
        <div className="page">
          <p className="logo" aria-hidden="true">🛡</p>
          <h1>Gasha · ጋሻ</h1>
          <p className="tag">{t(lang, 'hero_tag')}</p>
          <p>{t(lang, 'hero_sub')}</p>
          {BOT ? (
            <a className="btn gold" href={`https://t.me/${BOT}`} rel="noopener noreferrer">
              {t(lang, 'cta_open')}
            </a>
          ) : (
            <button type="button" className="btn gold" disabled title={t(lang, 'cta_unset')}>
              {t(lang, 'cta_open')}
            </button>
          )}
        </div>
      </header>

      <section className="page">
        <h2>{t(lang, 'what_title')}</h2>
        <div className="cards">
          {FEATURES.map(([icon, key]) => (
            <article className="card" key={key}>
              <h3>
                <span aria-hidden="true">{icon}</span> {t(lang, `${key}_t`)}
              </h3>
              <p>{t(lang, `${key}_d`)}</p>
            </article>
          ))}
        </div>
      </section>

      <section className="page">
        <h2>{t(lang, 'privacy_title')}</h2>
        <ul className="promises">
          {['p1', 'p2', 'p3', 'p4', 'p5', 'p6'].map((k) => (
            <li key={k}>{t(lang, k)}</li>
          ))}
        </ul>
      </section>

      <section className="page help" aria-labelledby="help-title">
        <h2 id="help-title">{t(lang, 'help_title')}</h2>
        <p className="alert red">{t(lang, 'h_danger')}</p>
        <ul>
          <li><a href="tel:7711">{t(lang, 'h_7711')}</a></li>
          <li><a href="tel:991">{t(lang, 'h_991')}</a></li>
          <li>{t(lang, 'h_ewla')}</li>
        </ul>
        <p>
          <a href="/hub">{t(lang, 'hub_title')}</a> · <a href="/api/v1/policy/brief.pdf">{t(lang, 'hub_policy_title')} (PDF)</a>
        </p>
      </section>

      <section className="page" id="researchers">
        <h2>{t(lang, 'res_title')}</h2>
        <p>{t(lang, 'res_intro')}</p>
        <ul>
          {['r1', 'r2', 'r3', 'r4'].map((k) => (
            <li key={k}>{t(lang, k)}</li>
          ))}
        </ul>
        <ResearchApply lang={lang} />
      </section>

      <footer className="page muted">
        <small>{t(lang, 'footer')}</small>
      </footer>
    </main>
  );
}

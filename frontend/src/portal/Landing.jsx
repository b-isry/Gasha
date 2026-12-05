import { useEffect, useLayoutEffect, useRef, useState } from 'react';
import './landingStrings.js';
import { t } from '../i18n.js';
import ResearchApply from './ResearchApply.jsx';

// Set VITE_BOT_USERNAME at build time (e.g. VITE_BOT_USERNAME=my_bot npm run build).
const BOT = import.meta.env.VITE_BOT_USERNAME || '';
const BOT_URL = BOT ? `https://t.me/${BOT}` : '';

// Set VITE_DONATE_URL to the official donation page; otherwise point to the hub's Donate section.
const DONATE_URL = import.meta.env.VITE_DONATE_URL || '/hub#donate';

// [code, short label in the button, full name in the menu]
const LANGS = [
  ['en', 'EN', 'English'],
  ['am', 'አማ', 'አማርኛ'],
  ['om', 'Oro', 'Afaan Oromoo'],
];

function LangMenu({ lang, setLang }) {
  const [open, setOpen] = useState(false);
  const root = useRef(null);
  const current = LANGS.find(([code]) => code === lang) || LANGS[0];

  useEffect(() => {
    if (!open) return undefined;
    const onDown = (e) => {
      if (root.current && !root.current.contains(e.target)) setOpen(false);
    };
    const onKey = (e) => {
      if (e.key === 'Escape') {
        setOpen(false);
        root.current?.querySelector('button')?.focus();
      }
    };
    document.addEventListener('pointerdown', onDown);
    document.addEventListener('keydown', onKey);
    return () => {
      document.removeEventListener('pointerdown', onDown);
      document.removeEventListener('keydown', onKey);
    };
  }, [open]);

  return (
    <div className={`lp-lang${open ? ' open' : ''}`} ref={root}>
      <button
        type="button"
        className="lp-lang-btn"
        aria-haspopup="true"
        aria-expanded={open}
        aria-label={`Language: ${current[2]}`}
        onClick={() => setOpen((o) => !o)}
      >
        <svg viewBox="0 0 20 20" aria-hidden="true" className="lp-lang-globe">
          <circle cx="10" cy="10" r="7.5" fill="none" stroke="currentColor" strokeWidth="1.5" />
          <path d="M2.5 10h15M10 2.5c2.2 2.2 2.2 12.8 0 15M10 2.5c-2.2 2.2-2.2 12.8 0 15" fill="none" stroke="currentColor" strokeWidth="1.5" />
        </svg>
        {current[1]}
        <svg viewBox="0 0 12 12" aria-hidden="true" className="lp-lang-caret">
          <path d="M3 4.5 6 7.5 9 4.5" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      </button>
      <ul className="lp-lang-menu" role="list">
        {LANGS.map(([code, , name]) => (
          <li key={code}>
            <button
              type="button"
              lang={code}
              tabIndex={open ? 0 : -1}
              aria-current={code === lang ? 'true' : undefined}
              onClick={() => {
                setLang(code);
                setOpen(false);
              }}
            >
              {name}
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}

const HELPLINES = [
  ['hl_7711', '7711', 'tel:7711'],
  ['hl_ewla', '+251 11 550 8394', 'tel:+251115508394'],
  ['hl_991', '991', 'tel:991'],
];

function TelegramLink({ className, children, lang }) {
  if (BOT_URL) {
    return (
      <a className={className} href={BOT_URL} rel="noopener noreferrer">
        {children}
      </a>
    );
  }
  return (
    <button type="button" className={`${className} unset`} aria-disabled="true" title={t(lang, 'cta_unset')}>
      {children}
    </button>
  );
}

function ShieldLogo() {
  return (
    <svg className="lp-logo-mark" viewBox="0 0 32 36" aria-hidden="true">
      <path d="M16 1 30 6v10.5C30 25.6 23.9 32.4 16 35 8.1 32.4 2 25.6 2 16.5V6Z" fill="#5b2a86" />
      <path d="M16 8.5 23.5 11v6.2c0 4.9-3.1 8.6-7.5 10.3-4.4-1.7-7.5-5.4-7.5-10.3V11Z" fill="#f2b84b" />
    </svg>
  );
}

// Fade sections in as they scroll into view. Skipped when the user prefers reduced motion.
function useReveal() {
  useLayoutEffect(() => {
    const els = document.querySelectorAll('.lp-reveal');
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (reduce || !('IntersectionObserver' in window)) {
      els.forEach((el) => el.classList.add('in'));
      return undefined;
    }
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => {
          if (e.isIntersecting) {
            e.target.classList.add('in');
            io.unobserve(e.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: '0px 0px -40px 0px' },
    );
    els.forEach((el) => {
      el.classList.add('pending');
      io.observe(el);
    });
    return () => io.disconnect();
  }, []);
}

export default function Landing({ lang, setLang }) {
  useReveal();

  useEffect(() => {
    document.documentElement.lang = lang;
  }, [lang]);

  return (
    <div className="lp">
      <header className="lp-header">
        <div className="lp-wrap lp-header-row">
          <a className="lp-brand" href="#top">
            <ShieldLogo />
            <span>Gasha ጋሻ</span>
          </a>
          <nav className="lp-nav" aria-label="Main">
            <a href="#how">{t(lang, 'nav_how')}</a>
            <a href="#privacy">{t(lang, 'nav_privacy')}</a>
            <a href="#researchers">{t(lang, 'nav_res')}</a>
            <a href="#help">{t(lang, 'nav_help')}</a>
            <a href={DONATE_URL} rel="noopener noreferrer">{t(lang, 'nav_donate')}</a>
            <LangMenu lang={lang} setLang={setLang} />
            <TelegramLink className="lp-btn dark pill" lang={lang}>
              {t(lang, 'nav_open')}
            </TelegramLink>
          </nav>
        </div>
      </header>

      <main id="top">
        <section className="lp-hero lp-wrap">
          <div className="lp-hero-copy lp-reveal">
            <p className="lp-eyebrow">{t(lang, 'eyebrow')}</p>
            <h1>{t(lang, 'hero_title')}</h1>
            <p className="lp-hero-am" lang="am">ጋሻ — ደህንነትሽን እንጠብቃለን</p>
            <p className="lp-hero-sub">{t(lang, 'hero_sub')}</p>
            <div className="lp-cta-row">
              <TelegramLink className="lp-btn primary" lang={lang}>
                {t(lang, 'cta_open')}
              </TelegramLink>
              <a className="lp-btn outline" href="#how">
                {t(lang, 'cta_how')}
              </a>
            </div>
            <p className="lp-hero-note">{t(lang, 'hero_note')}</p>
          </div>

          <div className="lp-phone lp-reveal" aria-hidden="true">
            <p className="lp-phone-title">Gasha</p>
            <p className="lp-bubble">{t(lang, 'demo_msg')}</p>
            <div className="lp-result">
              <p className="lp-result-title">{t(lang, 'demo_risk')}</p>
              <p className="lp-result-text">{t(lang, 'demo_advice')}</p>
              <div className="lp-chips">
                <span className="lp-chip dark">{t(lang, 'demo_save')}</span>
                <span className="lp-chip">{t(lang, 'demo_call')}</span>
                <span className="lp-chip">{t(lang, 'demo_friend')}</span>
              </div>
            </div>
          </div>
        </section>

        <div className="lp-band">
          <ul className="lp-wrap">
            {['band1', 'band2', 'band3', 'band4'].map((k) => (
              <li key={k}>{t(lang, k)}</li>
            ))}
          </ul>
        </div>

        <section id="how" className="lp-section lp-wrap">
          <h2 className="lp-reveal">{t(lang, 'how_title')}</h2>
          <div className="lp-ways">
            {['w1', 'w2', 'w3'].map((k, i) => (
              <article className="lp-way lp-reveal" key={k}>
                <span className="lp-way-num">{i + 1}</span>
                <h3>{t(lang, `${k}_t`)}</h3>
                <p>{t(lang, `${k}_d`)}</p>
              </article>
            ))}
          </div>

          <div id="privacy" className="lp-privacy lp-reveal">
            <div>
              <h2>{t(lang, 'priv_title')}</h2>
              <p>{t(lang, 'priv_sub')}</p>
            </div>
            <ul>
              {['pv1', 'pv2', 'pv3', 'pv4'].map((k) => (
                <li key={k}>{t(lang, k)}</li>
              ))}
            </ul>
          </div>
        </section>

        <section id="researchers" className="lp-research">
          <div className="lp-wrap lp-research-grid">
            <div className="lp-reveal">
              <h2>{t(lang, 'res_title')}</h2>
              <p className="lp-research-lead">{t(lang, 'res_lead')}</p>
              <p className="lp-research-note">{t(lang, 'res_note')}</p>
            </div>
            <div className="lp-reveal">
              <ResearchApply lang={lang} />
            </div>
          </div>
        </section>

        <section id="help" className="lp-section lp-wrap" aria-labelledby="help-title">
          <h2 id="help-title" className="lp-reveal">{t(lang, 'help_title')}</h2>
          <div className="lp-lines">
            {HELPLINES.map(([key, num, href]) => (
              <a className="lp-line lp-reveal" href={href} key={key}>
                <span className="lp-line-label">{t(lang, key)}</span>
                <span className="lp-line-num">{num}</span>
              </a>
            ))}
          </div>
        </section>
      </main>

      <footer className="lp-footer">
        <div className="lp-wrap lp-footer-row">
          <span>{t(lang, 'footer_left')}</span>
        </div>
      </footer>
    </div>
  );
}

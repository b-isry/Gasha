import { LANGS } from './i18n.js';

export default function LangSwitch({ lang, setLang }) {
  return (
    <nav className="lang-switch" aria-label="Language">
      {LANGS.map(([code, name]) => (
        <button
          key={code}
          type="button"
          className={code === lang ? 'active' : ''}
          aria-pressed={code === lang}
          onClick={() => setLang(code)}
        >
          {name}
        </button>
      ))}
    </nav>
  );
}

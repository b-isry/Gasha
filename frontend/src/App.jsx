import { useState } from 'react';
import PhotoGuard from './miniapp/PhotoGuard.jsx';
import Landing from './portal/Landing.jsx';
import ResearcherHub from './portal/ResearcherHub.jsx';
import PublicHub from './portal/PublicHub.jsx';
import ResponderPortal from './portal/ResponderPortal.jsx';
import { LANGS, pickLang } from './i18n.js';

// Language lives in memory only (no localStorage / IndexedDB).
export default function App() {
  const [lang, setLang] = useState(pickLang());
  const path = window.location.pathname;
  const isLanding = !/^\/(miniapp|research|responder|hub)/.test(path);

  // The landing page carries its own language switch in its header.
  if (isLanding) return <Landing lang={lang} setLang={setLang} />;

  return (
    <>
      <LangSwitch lang={lang} setLang={setLang} />
      {path.startsWith('/miniapp') ? (
        <PhotoGuard lang={lang} />
      ) : path.startsWith('/research') ? (
        <ResearcherHub />
      ) : path.startsWith('/responder') ? (
        <ResponderPortal />
      ) : (
        <PublicHub lang={lang} />
      )}
    </>
  );
}

export function LangSwitch({ lang, setLang }) {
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

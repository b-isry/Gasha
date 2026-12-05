import { useEffect, useState } from 'react';
import PhotoGuard from './miniapp/PhotoGuard.jsx';
import Landing from './portal/Landing.jsx';
import ResearcherHub from './portal/ResearcherHub.jsx';
import PublicHub from './portal/PublicHub.jsx';
import ServiceDashboard from './portal/ServiceDashboard.jsx';
import { LANGS, pickLang } from './i18n.js';

const SERVICE_HASH = '#/service';

// Language lives in memory only (no localStorage / IndexedDB).
export default function App() {
  const [lang, setLang] = useState(pickLang());
  const [serviceOpen, setServiceOpen] = useState(
    () => window.location.hash === SERVICE_HASH,
  );
  const path = window.location.pathname;
  const isLanding = !/^\/(miniapp|research|hub)/.test(path);

  // Hidden service dashboard: no public link. Ctrl+Shift+X anywhere opens it;
  // on a phone, typing #/service in the address does the same.
  useEffect(() => {
    const onKey = (e) => {
      if (e.ctrlKey && e.shiftKey && (e.key === 'X' || e.key === 'x')) {
        window.location.hash = SERVICE_HASH;
      }
    };
    const onHash = () => setServiceOpen(window.location.hash === SERVICE_HASH);
    document.addEventListener('keydown', onKey);
    window.addEventListener('hashchange', onHash);
    return () => {
      document.removeEventListener('keydown', onKey);
      window.removeEventListener('hashchange', onHash);
    };
  }, []);

  if (serviceOpen) return <ServiceDashboard />;

  // The landing page carries its own language switch in its header.
  if (isLanding) return <Landing lang={lang} setLang={setLang} />;

  return (
    <>
      <LangSwitch lang={lang} setLang={setLang} />
      {path.startsWith('/miniapp') ? (
        <PhotoGuard lang={lang} />
      ) : path.startsWith('/research') ? (
        <ResearcherHub />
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

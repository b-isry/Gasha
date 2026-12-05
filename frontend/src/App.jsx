import { useState } from 'react';
import Landing from './portal/Landing.jsx';
import ResearcherHub from './portal/ResearcherHub.jsx';
import PublicHub from './portal/PublicHub.jsx';
import ResponderPortal from './portal/ResponderPortal.jsx';
import LangSwitch from './LangSwitch.jsx';
import { pickLang } from './i18n.js';

// The Mini App (/miniapp) has its own entry: miniapp.html -> src/miniapp/main.jsx.
// Language lives in memory only (no localStorage / IndexedDB).
export default function App() {
  const [lang, setLang] = useState(pickLang());
  const path = window.location.pathname;
  const isLanding = !/^\/(research|responder|hub)/.test(path);

  // The landing page carries its own language switch in its header.
  if (isLanding) return <Landing lang={lang} setLang={setLang} />;

  return (
    <>
      <LangSwitch lang={lang} setLang={setLang} />
      {path.startsWith('/research') ? (
        <ResearcherHub />
      ) : path.startsWith('/responder') ? (
        <ResponderPortal />
      ) : (
        <PublicHub lang={lang} />
      )}
    </>
  );
}

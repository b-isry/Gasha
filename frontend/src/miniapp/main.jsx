import React, { useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';
import PhotoGuard from './PhotoGuard.jsx';
import ProofBox from './ProofBox.jsx';
import LangSwitch from '../LangSwitch.jsx';
import { LANGS, pickLang, t } from '../i18n.js';
import { initTelegram, telegramLang } from './telegram.js';
import '../styles.css';

initTelegram();

// Hash routing: /miniapp (photo check) and /miniapp#proof (Proof Box). Telegram may add its
// launch data to the hash (#proof&tgWebAppData=...), so look for a "proof" token. The bot
// button also sets ?view=proof in case a client replaces the hash on launch.
const hashSaysProof = () =>
  window.location.hash.replace(/^#/, '').split(/[&?]/).includes('proof');
const initialRoute = () =>
  hashSaysProof() || new URLSearchParams(window.location.search).get('view') === 'proof'
    ? 'proof'
    : 'photo';
const routeFromHash = () => (hashSaysProof() ? 'proof' : 'photo');

function MiniApp() {
  const tg = telegramLang();
  const [lang, setLang] = useState(LANGS.some(([c]) => c === tg) ? tg : pickLang());
  const [route, setRoute] = useState(initialRoute);
  // A photo-check result she chose to save: hash + codes only, kept in RAM.
  const [draft, setDraft] = useState(null);

  useEffect(() => {
    const onHash = () => setRoute(routeFromHash());
    window.addEventListener('hashchange', onHash);
    return () => window.removeEventListener('hashchange', onHash);
  }, []);

  function saveToProof(item) {
    setDraft(item);
    window.location.hash = 'proof';
  }

  return (
    <>
      <LangSwitch lang={lang} setLang={setLang} />
      <nav className="tabs" aria-label="Gasha">
        <a href="#" className={route === 'photo' ? 'active' : ''}>
          {t(lang, 'tab_photo')}
        </a>
        <a href="#proof" className={route === 'proof' ? 'active' : ''}>
          {t(lang, 'tab_proof')}
        </a>
      </nav>
      {route === 'proof' ? (
        <ProofBox lang={lang} draft={draft} clearDraft={() => setDraft(null)} />
      ) : (
        <PhotoGuard lang={lang} onSaveProof={saveToProof} />
      )}
    </>
  );
}

createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <MiniApp />
  </React.StrictMode>,
);

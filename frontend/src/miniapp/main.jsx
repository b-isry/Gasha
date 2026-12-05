import React, { useState } from 'react';
import { createRoot } from 'react-dom/client';
import PhotoGuard from './PhotoGuard.jsx';
import LangSwitch from '../LangSwitch.jsx';
import { LANGS, pickLang } from '../i18n.js';
import { initTelegram, telegramLang } from './telegram.js';
import '../styles.css';

initTelegram();

function MiniApp() {
  const tg = telegramLang();
  const [lang, setLang] = useState(LANGS.some(([c]) => c === tg) ? tg : pickLang());
  return (
    <>
      <LangSwitch lang={lang} setLang={setLang} />
      <PhotoGuard lang={lang} />
    </>
  );
}

createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <MiniApp />
  </React.StrictMode>,
);

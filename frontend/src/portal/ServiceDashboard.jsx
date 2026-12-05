import { useCallback, useEffect, useRef, useState } from 'react';

// Support-service dashboard (English only). The session token and case data live in
// React state only: never localStorage/sessionStorage, no analytics.
// Staff see a case code (GS-XXXX) only — never her name, number or username.

async function api(path, token, options = {}) {
  const res = await fetch(`/api/v1${path}`, {
    ...options,
    headers: {
      ...(options.body ? { 'Content-Type': 'application/json' } : {}),
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
  });
  let data = null;
  try {
    data = await res.json();
  } catch {
    /* empty body */
  }
  return { status: res.status, data };
}

function fileToB64(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(String(reader.result).split(',')[1] || '');
    reader.onerror = reject;
    reader.readAsDataURL(file);
  });
}

function ago(iso) {
  const then = new Date(iso).getTime();
  if (Number.isNaN(then)) return '';
  const mins = Math.max(0, Math.round((Date.now() - then) / 60000));
  if (mins < 1) return 'just now';
  if (mins < 60) return `${mins} min ago`;
  const hours = Math.round(mins / 60);
  if (hours < 24) return `${hours} h ago`;
  const days = Math.round(hours / 24);
  if (days < 30) return `${days} d ago`;
  return new Date(iso).slice(0, 10);
}

function clock(iso) {
  const d = new Date(iso);
  return Number.isNaN(d.getTime())
    ? ''
    : d.toLocaleString(undefined, { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
}

export default function ServiceDashboard() {
  const [session, setSession] = useState(null);
  const [view, setView] = useState('login'); // 'login' | 'apply' | 'dashboard'
  return (
    <main className="svc">
      {view === 'login' && !session && (
        <Login
          onLogin={(s) => {
            setSession(s);
            setView('dashboard');
          }}
          onApply={() => setView('apply')}
        />
      )}
      {view === 'apply' && !session && <Apply onBack={() => setView('login')} />}
      {session && <Dashboard session={session} onLogout={() => setSession(null)} />}
    </main>
  );
}

function Login({ onLogin, onApply }) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    setError('');
    const { status, data } = await api('/service/login', null, {
      method: 'POST',
      body: JSON.stringify({ email: email.trim(), password }),
    });
    setBusy(false);
    setPassword('');
    if (status === 200) onLogin(data);
    else if (status === 423) setError('Too many failed attempts. The account is locked for 15 minutes.');
    else if (status === 429) setError('Too many requests. Please wait a few minutes.');
    else setError('Wrong email or password, or this organization is not approved yet.');
  }

  return (
    <div className="svc-auth">
      <h1>Support services</h1>
      <p className="svc-demo" role="note">
        This is a demo. In the real service, every organization is verified by Gasha before it
        can sign in. Reviewers: use the test account you were given.
      </p>
      <p className="muted">
        For verified shelters, child-protection offices and legal aid. New services{' '}
        <button type="button" className="linklike" onClick={onApply}>
          apply here
        </button>
        .
      </p>
      <form className="apply" onSubmit={submit}>
        <label className="field">
          <span>Work email</span>
          <input required type="email" value={email} onChange={(e) => setEmail(e.target.value)}
            autoComplete="username" />
        </label>
        <label className="field">
          <span>Password</span>
          <input required type="password" minLength={8} value={password}
            onChange={(e) => setPassword(e.target.value)} autoComplete="current-password" />
        </label>
        {error && <p className="alert red" role="alert">{error}</p>}
        <button className="btn primary svc-btn" disabled={busy}>
          {busy ? 'Signing in…' : 'Sign in'}
        </button>
      </form>
    </div>
  );
}

function Apply({ onBack }) {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [files, setFiles] = useState([]);
  const [website, setWebsite] = useState(''); // honeypot
  const [done, setDone] = useState(false);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const fileRef = useRef(null);

  async function submit(e) {
    e.preventDefault();
    if (files.length === 0) {
      setError('Please attach at least one verification document (PDF, JPG or PNG).');
      return;
    }
    setBusy(true);
    setError('');
    try {
      const documents = await Promise.all(
        files.slice(0, 3).map(async (f) => ({
          filename: f.name,
          mime: f.type || 'application/octet-stream',
          data_b64: await fileToB64(f),
        })),
      );
      const { status } = await api('/service/apply', null, {
        method: 'POST',
        body: JSON.stringify({ org_name: name.trim(), email: email.trim(), documents, website }),
      });
      setBusy(false);
      if (status === 201 || status === 200) setDone(true);
      else if (status === 429) setError('Too many requests. Please try again later.');
      else setError('The application could not be sent. Please check the details and try again.');
    } catch {
      setBusy(false);
      setError('The application could not be sent. Please try again.');
    }
  }

  if (done) {
    return (
      <div className="svc-auth">
        <h1>Application received</h1>
        <p>
          Thank you. Gasha reviews every organization by hand before it can sign in. If your
          application is approved, we will share sign-in details with you directly.
        </p>
        <button className="btn" onClick={onBack}>Back to sign in</button>
      </div>
    );
  }

  return (
    <div className="svc-auth">
      <h1>Apply as a support service</h1>
      <p className="muted">
        Shelters, child-protection offices and legal aid. Gasha verifies every organization by
        hand before it can receive reports. This is a demo.
      </p>
      <form className="apply" onSubmit={submit}>
        <label className="field">
          <span>Organization name</span>
          <input required minLength={2} maxLength={150} value={name}
            onChange={(e) => setName(e.target.value)} />
        </label>
        <label className="field">
          <span>Work email</span>
          <input required type="email" maxLength={254} value={email}
            onChange={(e) => setEmail(e.target.value)} autoComplete="email" />
        </label>
        <label className="field">
          <span>Verification documents</span>
          <input
            ref={fileRef}
            type="file"
            accept="application/pdf,image/jpeg,image/png"
            multiple
            onChange={(e) => setFiles(Array.from(e.target.files || []))}
          />
          <span className="hint">
            Up to 3 files, PDF, JPG or PNG, 4 MB each. For example a registration letter or
            proof of mandate.
          </span>
        </label>
        {files.length > 0 && (
          <ul className="svc-files">
            {files.map((f) => (
              <li key={f.name}>{f.name} ({Math.max(1, Math.round(f.size / 1024))} KB)</li>
            ))}
          </ul>
        )}
        <div className="hp" aria-hidden="true">
          <label>
            Website
            <input type="text" tabIndex={-1} autoComplete="off" value={website}
              onChange={(e) => setWebsite(e.target.value)} />
          </label>
        </div>
        {error && <p className="alert red" role="alert">{error}</p>}
        <div className="row">
          <button className="btn primary svc-btn" disabled={busy}>
            {busy ? 'Sending…' : 'Send application'}
          </button>
          <button type="button" className="btn" onClick={onBack}>Back</button>
        </div>
      </form>
    </div>
  );
}

const TABS = [
  ['new', 'New'],
  ['open', 'Open'],
  ['closed', 'Closed'],
];

function Dashboard({ session, onLogout }) {
  const [tab, setTab] = useState('new');
  const [cases, setCases] = useState({ counts: { new: 0, open: 0, closed: 0 }, cases: [] });
  const [selected, setSelected] = useState(null);
  const [error, setError] = useState('');

  const loadList = useCallback(async (status) => {
    const { status: code, data } = await api(`/service/cases?status=${status}`, session.token);
    if (code === 401) {
      onLogout();
      return;
    }
    if (code === 200) setCases(data);
  }, [session.token, onLogout]);

  useEffect(() => {
    loadList(tab);
    const id = setInterval(() => loadList(tab), 30000);
    return () => clearInterval(id);
  }, [tab, loadList]);

  async function openCase(code) {
    setError('');
    const { status: code2, data } = await api(
      `/service/cases/${encodeURIComponent(code)}?view=true`,
      session.token,
    );
    if (code2 === 401) return onLogout();
    if (code2 === 200) setSelected(data);
    else setError('The case could not be opened.');
  }

  async function onChanged() {
    setSelected(null);
    await loadList(tab);
  }

  return (
    <div className="svc-shell">
      <header className="svc-top">
        <div>
          <h1>Support services</h1>
          <p className="muted">{session.organization}</p>
        </div>
        <button className="btn" onClick={onLogout}>Sign out</button>
      </header>

      <div className="svc-panes">
        <section className="svc-list" aria-label="Cases">
          <div className="svc-tabs" role="tablist">
            {TABS.map(([key, label]) => (
              <button
                key={key}
                type="button"
                role="tab"
                aria-selected={tab === key}
                className={tab === key ? 'active' : ''}
                onClick={() => setTab(key)}
              >
                {label} <span className="svc-count">{cases.counts[key] ?? 0}</span>
              </button>
            ))}
          </div>
          {error && <p className="alert red" role="alert">{error}</p>}
          {cases.cases.length === 0 ? (
            <p className="muted svc-empty">No {tab} cases.</p>
          ) : (
            <ul className="svc-cases">
              {cases.cases.map((c) => (
                <li key={c.case_code}>
                  <button
                    type="button"
                    className={`svc-case${selected?.case_code === c.case_code ? ' active' : ''}`}
                    onClick={() => openCase(c.case_code)}
                  >
                    <span className="svc-case-head">
                      <strong>{c.case_code}</strong>
                      <span className={`svc-sev sev-${c.level}`} aria-hidden="true" />
                    </span>
                    <span className="svc-case-level">
                      Level {c.level} · {c.level_words}
                    </span>
                    <span className="svc-case-meta">
                      {c.category}
                      {c.about_child && <span className="svc-tag">About a child</span>}
                      {c.is_demo && <span className="svc-tag">Demo</span>}
                    </span>
                    <span className="svc-case-meta muted">
                      {c.state} · {ago(c.created_at)}
                    </span>
                    <span className="svc-case-summary">{c.summary}</span>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </section>

        <section className="svc-detail" aria-label="Case">
          {selected ? (
            <CaseDetail
              key={selected.case_code}
              session={session}
              caseData={selected}
              onChanged={onChanged}
              onLogout={onLogout}
            />
          ) : (
            <p className="muted svc-empty-detail">Choose a case to read and reply.</p>
          )}
        </section>
      </div>
    </div>
  );
}

function CaseDetail({ session, caseData, onChanged, onLogout }) {
  const [data, setData] = useState(caseData);
  const [text, setText] = useState('');
  const [busy, setBusy] = useState('');
  const [confirmClose, setConfirmClose] = useState(false);
  const [note, setNote] = useState('');
  const threadRef = useRef(null);

  const closed = data.status === 'closed';

  const refresh = useCallback(async () => {
    const { status, data: body } = await api(
      `/service/cases/${encodeURIComponent(data.case_code)}`,
      session.token,
    );
    if (status === 200) setData(body);
    else if (status === 401) onLogout();
  }, [data.case_code, session.token, onLogout]);

  useEffect(() => {
    if (closed) return undefined;
    const id = setInterval(refresh, 15000);
    return () => clearInterval(id);
  }, [closed, refresh]);

  useEffect(() => {
    threadRef.current?.scrollTo({ top: threadRef.current.scrollHeight });
  }, [data.messages.length]);

  async function act(kind) {
    setBusy(kind);
    setNote('');
    const path = `/service/cases/${encodeURIComponent(data.case_code)}/${kind}`;
    const options =
      kind === 'reply'
        ? { method: 'POST', body: JSON.stringify({ text: text.trim() }) }
        : { method: 'POST' };
    const { status, data: body } = await api(path, session.token, options);
    setBusy('');
    if (status === 401) return onLogout();
    if (status === 409) {
      setNote('This case is now closed.');
      await refresh();
      return;
    }
    if (status === 200 || status === 201) {
      setText('');
      setConfirmClose(false);
      if (body?.delivered === false) {
        setNote('Saved, but it could not be delivered to Telegram right now.');
      }
      await refresh();
      if (kind === 'close') onChanged();
    } else {
      setNote('That did not work. Please try again.');
    }
  }

  return (
    <article>
      <header className="svc-case-head-detail">
        <h2>{data.case_code}</h2>
        <p className="svc-tags">
          <span className="svc-tag solid">Level {data.level} · {data.level_words}</span>
          <span className="svc-tag">{data.category}</span>
          {data.flags.map((f) => (
            <span key={f} className="svc-tag">{f}</span>
          ))}
          {data.about_child && <span className="svc-tag">About a child</span>}
          {data.is_demo && <span className="svc-tag">Demo</span>}
        </p>
      </header>

      <p className="svc-banner" role="note">
        She is anonymous. You cannot see her name, number or username. Don&apos;t ask for them
        here.
      </p>

      <section className="svc-box">
        <h3>What she chose to send</h3>
        <p className="svc-sent">{data.what_she_sent || '—'}</p>
        {data.evidence_hash && (
          <p className="muted svc-hash">
            Evidence fingerprint: <code>{data.evidence_hash}</code>
            <br />
            This only proves a file is unchanged if she keeps the original. Gasha has not
            verified the content.
          </p>
        )}
        {data.contact && (
          <p className="svc-contact">
            <strong>She shared how to reach her:</strong> {data.contact}
          </p>
        )}
      </section>

      <section className="svc-thread" ref={threadRef} aria-label="Conversation">
        {data.messages.map((m) => (
          <div key={m.id} className={`svc-msg ${m.sender}`}>
            <p className="svc-msg-text">{m.text}</p>
            <p className="svc-msg-time muted">
              {m.sender === 'her' ? 'Her' : m.sender === 'service' ? 'Your service' : 'Gasha'}
              {' · '}
              {clock(m.at)}
              {m.sender === 'service' && !m.delivered && ' · not delivered'}
            </p>
          </div>
        ))}
      </section>

      {note && <p className="alert" role="status">{note}</p>}

      {closed ? (
        <p className="svc-closed muted">
          This case is closed{data.closed_by === 'her' ? ' by her' : ''}. The thread no longer
          accepts replies.
        </p>
      ) : (
        <section className="svc-reply">
          <label className="field">
            <span>Your reply</span>
            <textarea
              rows={3}
              maxLength={2000}
              value={text}
              onChange={(e) => setText(e.target.value)}
              placeholder="Write to her in plain, calm words."
            />
          </label>
          <div className="svc-actions">
            <button
              type="button"
              className="btn primary svc-btn"
              disabled={busy !== '' || !text.trim()}
              onClick={() => act('reply')}
            >
              {busy === 'reply' ? 'Sending…' : 'Send reply'}
            </button>
            <button
              type="button"
              className="btn"
              disabled={busy !== ''}
              onClick={() => act('offer-contact')}
            >
              {busy === 'offer-contact' ? 'Sending…' : 'Offer to receive her contact'}
            </button>
            {confirmClose ? (
              <>
                <button
                  type="button"
                  className="btn svc-btn-danger"
                  disabled={busy !== ''}
                  onClick={() => act('close')}
                >
                  {busy === 'close' ? 'Closing…' : 'Yes, close the case'}
                </button>
                <button type="button" className="btn" onClick={() => setConfirmClose(false)}>
                  Keep it open
                </button>
              </>
            ) : (
              <button
                type="button"
                className="btn svc-btn-quiet"
                disabled={busy !== ''}
                onClick={() => setConfirmClose(true)}
              >
                Close case
              </button>
            )}
          </div>
          <p className="hint">
            Offering contact is always her choice. Closing tells her calmly in Telegram.
          </p>
        </section>
      )}

      <footer className="svc-foot muted">
        Every view and reply is logged without message text. Thread messages are kept encrypted
        and deleted {data.purge_days ?? 30} days after the case closes.
      </footer>
    </article>
  );
}

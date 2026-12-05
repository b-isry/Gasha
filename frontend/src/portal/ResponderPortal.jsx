import { useState } from 'react';

// Anonymous-first responder portal (P2, English only). The session token and case data
// live in React state only and disappear on sign-out or reload. No storage, no analytics.

async function post(path, body, token) {
  const res = await fetch(`/api/v1${path}`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    body: JSON.stringify(body),
  });
  let data = null;
  try {
    data = await res.json();
  } catch {
    /* empty */
  }
  return { status: res.status, data };
}

export default function ResponderPortal() {
  const [session, setSession] = useState(null);
  return session ? (
    <CaseViewer session={session} onLogout={() => setSession(null)} />
  ) : (
    <Login onLogin={setSession} />
  );
}

function Login({ onLogin }) {
  const [id, setId] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');

  async function submit(e) {
    e.preventDefault();
    setError('');
    const { status, data } = await post('/responder/login', { researcher_id: id.trim(), password });
    setPassword('');
    if (status === 200) onLogin(data);
    else if (status === 423) setError('Too many failed attempts. Locked for 15 minutes.');
    else if (status === 429) setError('Too many requests. Please wait.');
    else setError('Wrong ID or password.');
  }

  return (
    <main className="page">
      <h1>Responder portal</h1>
      <p className="muted">
        For verified helpers only (accounts are created by the Gasha team). You see a case only
        when a survivor gives you its case code and access code.
      </p>
      <form className="apply" onSubmit={submit}>
        <label className="field"><span>Responder ID</span>
          <input required value={id} onChange={(e) => setId(e.target.value)} autoComplete="username" />
        </label>
        <label className="field"><span>Password</span>
          <input required type="password" minLength={8} value={password}
            onChange={(e) => setPassword(e.target.value)} autoComplete="current-password" />
        </label>
        {error && <p className="alert red" role="alert">{error}</p>}
        <button className="btn primary">Sign in</button>
      </form>
    </main>
  );
}

function CaseViewer({ session, onLogout }) {
  const [caseCode, setCaseCode] = useState('');
  const [accessCode, setAccessCode] = useState('');
  const [data, setData] = useState(null);
  const [error, setError] = useState('');

  async function open(e) {
    e.preventDefault();
    setError('');
    setData(null);
    const { status, data: body } = await post(
      '/responder/cases/open',
      { case_code: caseCode.trim(), access_code: accessCode.trim() },
      session.token,
    );
    setAccessCode('');
    if (status === 200) setData(body);
    else if (status === 401) onLogout();
    else if (status === 404) setError('Case not found, expired or withdrawn by the survivor.');
    else if (status === 429) setError('Too many attempts. Please wait a few minutes.');
    else setError('This case cannot be opened with these codes.');
  }

  return (
    <main className="page hub">
      <div className="row spread">
        <h1>Responder portal</h1>
        <button className="btn" onClick={onLogout}>Sign out</button>
      </div>
      <p className="muted">{session.organization} · {session.responder_id}</p>

      <form className="apply" onSubmit={open}>
        <div className="row">
          <label className="field"><span>Case code</span>
            <input required placeholder="GSH-…" value={caseCode} onChange={(e) => setCaseCode(e.target.value)} />
          </label>
          <label className="field"><span>Access code</span>
            <input required value={accessCode} autoComplete="off" onChange={(e) => setAccessCode(e.target.value)} />
          </label>
        </div>
        <button className="btn primary">Open case</button>
      </form>
      {error && <p className="alert red" role="alert">{error}</p>}

      {data && (
        <section className="result">
          <h2>Case {data.case_code}</h2>
          <p className="muted">Shared until {data.expires}. {data.notice}</p>
          <p>
            <strong>Contact:</strong>{' '}
            {data.contact ? data.contact : 'Not shared. The survivor decides if and when to share it.'}
          </p>
          {data.timeline.length === 0 ? (
            <p>No saved items.</p>
          ) : (
            <table className="timeline">
              <thead>
                <tr><th>Date</th><th>Category</th><th>Summary</th><th>SHA-256</th></tr>
              </thead>
              <tbody>
                {data.timeline.map((item) => (
                  <tr key={item.sha256 + item.date}>
                    <td>{item.date}</td>
                    <td>{item.category} (L{item.level})</td>
                    <td>{item.summary}</td>
                    <td><code>{item.sha256}</code></td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </section>
      )}
    </main>
  );
}

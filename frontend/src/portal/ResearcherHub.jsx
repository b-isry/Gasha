import { useEffect, useState } from 'react';

// Verified-researcher hub (English only). The session token lives in React state only:
// never localStorage/sessionStorage. Results are owner-only and locked below the threshold.

async function api(path, token, options = {}) {
  const res = await fetch(`/api/v1${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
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

export default function ResearcherHub() {
  const [session, setSession] = useState(null);
  if (!session) return <Login onLogin={setSession} />;
  return <Hub session={session} onLogout={() => setSession(null)} />;
}

function Login({ onLogin }) {
  const [id, setId] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    setError('');
    const { status, data } = await api('/research/login', null, {
      method: 'POST',
      body: JSON.stringify({ researcher_id: id.trim(), password }),
    });
    setBusy(false);
    setPassword('');
    if (status === 200) onLogin(data);
    else if (status === 423) setError('Too many failed attempts. The account is locked for 15 minutes.');
    else if (status === 429) setError('Too many requests. Please wait a few minutes.');
    else setError('Wrong ID or password.');
  }

  return (
    <main className="page">
      <h1>Researcher hub</h1>
      <p className="muted">
        For verified researchers only. Accounts are created by the Gasha team after a manual
        review. <a href="/#researchers">Apply here</a>.
      </p>
      <form className="apply" onSubmit={submit}>
        <label className="field">
          <span>Researcher ID</span>
          <input required value={id} onChange={(e) => setId(e.target.value)} autoComplete="username" />
        </label>
        <label className="field">
          <span>Password</span>
          <input required type="password" minLength={8} value={password}
            onChange={(e) => setPassword(e.target.value)} autoComplete="current-password" />
        </label>
        {error && <p className="alert red" role="alert">{error}</p>}
        <button className="btn primary" disabled={busy}>{busy ? 'Signing in…' : 'Sign in'}</button>
      </form>
    </main>
  );
}

function Hub({ session, onLogout }) {
  const [surveys, setSurveys] = useState([]);
  const [view, setView] = useState({ name: 'list' });
  const [error, setError] = useState('');

  async function load() {
    const { status, data } = await api('/research/surveys/mine', session.token);
    if (status === 401) return onLogout();
    if (status === 200) setSurveys(data.surveys);
    else setError('Could not load your surveys.');
  }

  useEffect(() => {
    load();
  }, []);

  return (
    <main className="page hub">
      <div className="row spread">
        <h1>Researcher hub</h1>
        <button className="btn" onClick={onLogout}>Sign out</button>
      </div>
      <p className="muted">{session.organization} · {session.researcher_id}</p>
      {error && <p className="alert red">{error}</p>}

      {view.name === 'list' && (
        <>
          <div className="row">
            <button className="btn primary" onClick={() => setView({ name: 'create' })}>
              New survey
            </button>
          </div>
          <SurveyList surveys={surveys} onOpen={(s) => setView({ name: 'results', survey: s })} />
        </>
      )}
      {view.name === 'create' && (
        <CreateSurvey
          token={session.token}
          onDone={() => {
            setView({ name: 'list' });
            load();
          }}
        />
      )}
      {view.name === 'results' && (
        <Results token={session.token} survey={view.survey} onBack={() => setView({ name: 'list' })} />
      )}
    </main>
  );
}

const STATUS = {
  pending_review: 'Waiting for Gasha review',
  approved: 'Live in the bot menu (pull-only)',
  rejected: 'Not approved',
  closed: 'Closed',
};

function SurveyList({ surveys, onOpen }) {
  if (!surveys.length) return <p>No surveys yet.</p>;
  return (
    <div className="cards">
      {surveys.map((s) => (
        <article key={s.id} className="card">
          <h3>{s.title}</h3>
          <p>{STATUS[s.status] || s.status}</p>
          <p>
            Responses: {s.responses} (results unlock at {s.min_results_threshold})
          </p>
          <button className="btn" onClick={() => onOpen(s)}>View results</button>
        </article>
      ))}
    </div>
  );
}

const EMPTY_Q = { text: '', type: 'choice', optionsText: '' };

function CreateSurvey({ token, onDone }) {
  const [form, setForm] = useState({
    title: '', purpose_summary: '', consent_text: '', estimated_minutes: 5, ethics_ref: '',
  });
  const [questions, setQuestions] = useState([{ ...EMPTY_Q }]);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });
  const setQ = (i, k) => (e) =>
    setQuestions(questions.map((q, j) => (j === i ? { ...q, [k]: e.target.value } : q)));

  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    setError('');
    const body = {
      ...form,
      estimated_minutes: Number(form.estimated_minutes),
      ethics_ref: form.ethics_ref.trim() || null,
      questions: questions.map((q) => ({
        text: q.text.trim(),
        type: q.type,
        options: q.type === 'choice'
          ? q.optionsText.split('\n').map((o) => o.trim()).filter(Boolean)
          : [],
      })),
    };
    const { status } = await api('/research/surveys', token, {
      method: 'POST',
      body: JSON.stringify(body),
    });
    setBusy(false);
    if (status === 201) onDone();
    else setError('Please check the fields: choice questions need 2–8 options, one per line.');
  }

  return (
    <form className="apply" onSubmit={submit}>
      <h2>New survey</h2>
      <p className="muted">
        Gasha reviews every survey before it appears in the bot. Do not ask for names, phone
        numbers, exact locations or detailed descriptions of abuse. Every question can be skipped.
      </p>
      <label className="field"><span>Title</span>
        <input required minLength={5} maxLength={120} value={form.title} onChange={set('title')} />
      </label>
      <label className="field"><span>Purpose (shown to users)</span>
        <textarea required minLength={20} maxLength={1000} rows={3}
          value={form.purpose_summary} onChange={set('purpose_summary')} />
      </label>
      <label className="field"><span>Consent text: who is asking, why, how long, how answers are used</span>
        <textarea required minLength={20} maxLength={2000} rows={4}
          value={form.consent_text} onChange={set('consent_text')} />
      </label>
      <div className="row">
        <label className="field"><span>Minutes</span>
          <input type="number" min={1} max={30} value={form.estimated_minutes}
            onChange={set('estimated_minutes')} />
        </label>
        <label className="field"><span>Ethics approval ref (optional)</span>
          <input maxLength={120} value={form.ethics_ref} onChange={set('ethics_ref')} />
        </label>
      </div>

      <h3>Questions</h3>
      {questions.map((q, i) => (
        <fieldset key={i} className="question">
          <legend>Question {i + 1}</legend>
          <label className="field"><span>Text</span>
            <input required minLength={3} maxLength={300} value={q.text} onChange={setQ(i, 'text')} />
          </label>
          <label className="field"><span>Type</span>
            <select value={q.type} onChange={setQ(i, 'type')}>
              <option value="choice">Multiple choice</option>
              <option value="scale">Scale 1–5</option>
              <option value="text">Short text (discouraged)</option>
            </select>
          </label>
          {q.type === 'choice' && (
            <label className="field"><span>Options (one per line, 2–8)</span>
              <textarea rows={3} value={q.optionsText} onChange={setQ(i, 'optionsText')} />
            </label>
          )}
          {questions.length > 1 && (
            <button type="button" className="btn"
              onClick={() => setQuestions(questions.filter((_, j) => j !== i))}>
              Remove
            </button>
          )}
        </fieldset>
      ))}
      <div className="row">
        {questions.length < 15 && (
          <button type="button" className="btn" onClick={() => setQuestions([...questions, { ...EMPTY_Q }])}>
            Add question
          </button>
        )}
      </div>
      {error && <p className="alert red" role="alert">{error}</p>}
      <div className="row">
        <button className="btn primary" disabled={busy}>{busy ? 'Sending…' : 'Submit for review'}</button>
        <button type="button" className="btn" onClick={onDone}>Cancel</button>
      </div>
    </form>
  );
}

function Results({ token, survey, onBack }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    api(`/research/surveys/${encodeURIComponent(survey.id)}/responses`, token).then(({ status, data }) => {
      if (status === 200) setData(data);
      else if (status === 403) setError('You can only see results for your own surveys.');
      else setError('Could not load results.');
    });
  }, [survey.id]);

  return (
    <section>
      <button className="btn" onClick={onBack}>← Back</button>
      <h2>{survey.title}</h2>
      {error && <p className="alert red">{error}</p>}
      {data && data.locked && (
        <p className="alert">
          🔒 Results are locked to protect respondents: {data.count} of {data.threshold} responses
          so far.
        </p>
      )}
      {data && !data.locked && (
        <>
          <p className="muted">{data.count} anonymous responses. Answers are shown per question only.</p>
          {data.questions.map((q, i) => (
            <article key={i} className="card result-q">
              <h3>Q{i + 1}. {q.text}</h3>
              <p className="muted">Answered {q.answered} · skipped {q.skipped}</p>
              {q.counts && (
                <ul className="bars">
                  {Object.entries(q.counts).map(([label, n]) => (
                    <li key={label}>
                      <span className="bar-label">{label}</span>
                      <span className="bar" style={{ width: `${q.answered ? (n / q.answered) * 100 : 0}%` }} />
                      <span className="bar-n">{n}</span>
                    </li>
                  ))}
                </ul>
              )}
              {q.answers && (
                <ul>
                  {q.answers.map((a, j) => <li key={j}>{a}</li>)}
                </ul>
              )}
            </article>
          ))}
        </>
      )}
    </section>
  );
}

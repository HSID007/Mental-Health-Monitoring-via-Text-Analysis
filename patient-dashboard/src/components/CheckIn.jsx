import { useState } from 'react';
import { Sparkles } from 'lucide-react';
import { CLASSES, CLASS_INFO, MOODS, SUGGESTIONS, analyzeText } from '../lib';

const PROMPTS = [
  'What took most of your energy today?',
  'Something that made me smile was…',
  'Right now my body feels…',
  'What is worrying me is…',
];

export default function CheckIn({ name, onSaved, go }) {
  const [mood, setMood] = useState('okay');
  const [sleep, setSleep] = useState(7);
  const [energy, setEnergy] = useState(5);
  const [text, setText] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);

  const submit = async () => {
    if (text.trim().length < 3) return setError('Write at least a few words so the AI can understand how you feel.');
    setBusy(true);
    setError('');
    try {
      const res = await analyzeText(text.trim(), name);
      setResult(res);
      onSaved({ id: crypto.randomUUID(), date: new Date().toISOString(), mood, sleep, energy, text: text.trim(), result: res });
    } catch (e) {
      setError(`Could not reach the AI service (${e.message}). Make sure the API server is running on port 8000.`);
    }
    setBusy(false);
  };

  const reset = () => {
    setResult(null);
    setText('');
    setMood('okay');
  };

  if (result) {
    const info = CLASS_INFO[result.prediction];
    return (
      <>
        <div className="page-head">
          <div><h1>Your check-in insight</h1><p>Saved to your journal. Here is what the AI noticed.</p></div>
          <button className="btn ghost" onClick={reset}>New check-in</button>
        </div>
        {result.prediction === 'Suicidal' && (
          <div className="crisis" style={{ marginBottom: 18 }}>
            <b>You don't have to go through this alone.</b>
            <div style={{ marginTop: 6 }}>Please call or text <b>988</b> (Suicide &amp; Crisis Lifeline, US) or your local emergency number now. If you are outside the US, contact your nearest emergency service or a local crisis line. Talking to someone can help right away.</div>
          </div>
        )}
        <div className="grid g-main">
          <div className="card">
            <div style={{ display: 'flex', alignItems: 'center', gap: 16, marginBottom: 18 }}>
              <div className="stat-icon" style={{ background: info.soft, width: 58, height: 58, fontSize: 30, borderRadius: 16 }}>{MOODS.find((m) => m.id === mood)?.emoji}</div>
              <div>
                <div style={{ fontSize: 25, fontWeight: 750, color: info.color }}>{info.label}</div>
                <div className="muted">{info.blurb} ({(result.confidence * 100).toFixed(0)}% confidence)</div>
              </div>
            </div>
            <div className="card-title" style={{ marginBottom: 4 }}>What the AI picked up</div>
            {CLASSES.map((c) => (
              <div className="prob" key={c}>
                <span>{CLASS_INFO[c].short}</span>
                <div className="track"><i style={{ width: `${result.probabilities[c] * 100}%`, background: CLASS_INFO[c].color }} /></div>
                <span className="muted" style={{ textAlign: 'right' }}>{(result.probabilities[c] * 100).toFixed(0)}%</span>
              </div>
            ))}
            <div className="card-title" style={{ marginTop: 18, marginBottom: 4 }}>Emotional tone</div>
            <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
              {Object.entries(result.emotions).sort((a, b) => b[1] - a[1]).map(([k, v]) => (
                <span key={k} className="tag" style={{ background: 'var(--surface-2)', color: 'var(--text)', border: '1px solid var(--border)' }}>{k} · {(v * 100).toFixed(0)}%</span>
              ))}
            </div>
          </div>
          <div className="card">
            <div className="card-title">Try this next</div>
            <div style={{ display: 'grid', gap: 10 }}>
              {SUGGESTIONS[result.prediction].map((s) => (
                <div className="suggest" key={s.title} style={s.action ? { cursor: 'pointer' } : undefined} onClick={s.action ? () => go(s.action) : undefined}>
                  <div className="ic">{s.icon}</div>
                  <div><b>{s.title}</b><p>{s.text}</p></div>
                </div>
              ))}
            </div>
            <p className="muted" style={{ fontSize: 14, marginTop: 14 }}>This is an AI screening aid, not a diagnosis. Your care team can see check-ins to support you.</p>
          </div>
        </div>
      </>
    );
  }

  return (
    <>
      <div className="page-head">
        <div><h1>Daily check-in</h1><p>Two minutes, three questions. Be as honest as you like — this is your space.</p></div>
      </div>
      <div className="grid g-main">
        <div className="card">
          <div className="card-title">How are you feeling right now?</div>
          <div className="mood-row">
            {MOODS.map((m) => (
              <button key={m.id} className={`mood-btn ${mood === m.id ? 'active' : ''}`} onClick={() => setMood(m.id)}>
                <span>{m.emoji}</span>{m.label}
              </button>
            ))}
          </div>
          <div className="card-title" style={{ marginTop: 24 }}>What's on your mind?</div>
          <textarea className="journal-box" value={text} onChange={(e) => setText(e.target.value)} placeholder="Write freely about your day, your thoughts or how your body feels…" />
          <div className="prompts">
            {PROMPTS.map((p) => (
              <button key={p} className="prompt" onClick={() => setText((t) => (t ? t + ' ' : '') + p + ' ')}>+ {p}</button>
            ))}
          </div>
          {error && <div className="error">{error}</div>}
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 18 }}>
            <span className="muted" style={{ fontSize: 14 }}>{text.trim() ? text.trim().split(/\s+/).length : 0} words</span>
            <button className="btn" onClick={submit} disabled={busy}>
              {busy ? <><span className="spinner" /> Analyzing…</> : <><Sparkles size={17} /> Analyze &amp; save</>}
            </button>
          </div>
        </div>
        <div className="card">
          <div className="card-title">Body check</div>
          <div className="slider"><span>🌙 Sleep</span><input type="range" min="0" max="12" value={sleep} onChange={(e) => setSleep(+e.target.value)} /><b>{sleep}h</b></div>
          <div className="slider"><span>⚡ Energy</span><input type="range" min="0" max="10" value={energy} onChange={(e) => setEnergy(+e.target.value)} /><b>{energy}</b></div>
          <div className="suggest" style={{ marginTop: 20 }}>
            <div className="ic">🔒</div>
            <div><b>Private by design</b><p>Your journal stays on this device. Only the AI result and text are shared with your care team.</p></div>
          </div>
        </div>
      </div>
    </>
  );
}

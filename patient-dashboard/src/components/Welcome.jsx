import { useState } from 'react';
import { ArrowRight } from 'lucide-react';

export default function Welcome({ onStart }) {
  const [name, setName] = useState('');
  const [samples, setSamples] = useState(true);
  const submit = (e) => {
    e.preventDefault();
    if (name.trim()) onStart(name.trim(), samples);
  };

  return (
    <div className="welcome">
      <div className="welcome-art">
        <div className="blob" style={{ width: 420, height: 420, top: -120, left: -100 }} />
        <div className="blob" style={{ width: 260, height: 260, top: 180, right: -80 }} />
        <div className="float-card" style={{ top: '16%', left: '12%' }}><span style={{ fontSize: 30 }}>🙂</span><div><b>Feeling balanced</b>Wellbeing 82 · up 12 this week</div></div>
        <div className="float-card" style={{ top: '36%', right: '10%' }}><span style={{ fontSize: 30 }}>🌬️</span><div><b>Box breathing</b>4 rounds completed</div></div>
        <div className="quote">“You don't have to control your thoughts. You just have to stop letting them control you.”<small>— Dan Millman</small></div>
      </div>
      <form className="welcome-form fade" onSubmit={submit}>
        <div className="brand" style={{ padding: 0 }}>
          <div className="logo">✦</div>
          Mentalysis
        </div>
        <h1>
          A calmer mind,
          <br />
          <span className="grad">one check-in at a time.</span>
        </h1>
        <p className="muted" style={{ margin: 0, fontSize: 18, maxWidth: 440 }}>
          Write how you feel. Our AI reads between the lines and suggests small, practical steps to feel better.
        </p>
        <div className="features">
          <div><span>🧠</span>AI analysis of your journal, trained on 60,000+ real posts</div>
          <div><span>📈</span>Track mood, sleep and energy over time</div>
          <div><span>🌬️</span>Guided breathing when you need a pause</div>
        </div>
        <input autoFocus placeholder="What should we call you?" value={name} onChange={(e) => setName(e.target.value)} />
        <label className="muted" style={{ display: 'flex', gap: 8, alignItems: 'center', fontSize: 16 }}>
          <input type="checkbox" checked={samples} onChange={(e) => setSamples(e.target.checked)} style={{ accentColor: 'var(--primary)' }} />
          Start with a week of sample history (demo)
        </label>
        <button className="btn" type="submit" disabled={!name.trim()} style={{ alignSelf: 'flex-start' }}>
          Get started <ArrowRight size={18} />
        </button>
        <p className="disclaimer">Mentalysis is a screening aid, not a diagnosis. If you are in crisis, call or text 988 (US) or your local emergency number.</p>
      </form>
    </div>
  );
}

import { Area, AreaChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { ArrowRight } from 'lucide-react';
import { CLASS_INFO, MOODS, SUGGESTIONS, fmtDate, overallScore, wellbeingOf } from '../lib';

function greeting() {
  const h = new Date().getHours();
  return h < 12 ? 'Good morning' : h < 18 ? 'Good afternoon' : 'Good evening';
}

function Ring({ value }) {
  const C = 2 * Math.PI * 54;
  return (
    <div style={{ position: 'relative', width: 140, height: 140, flex: 'none' }}>
      <svg viewBox="0 0 130 130" width="140" height="140">
        <circle cx="65" cy="65" r="54" fill="none" stroke="rgba(255,255,255,.22)" strokeWidth="12" />
        <circle cx="65" cy="65" r="54" fill="none" stroke="#fff" strokeWidth="12" strokeLinecap="round"
          strokeDasharray={`${(C * (value ?? 0)) / 100} ${C}`} transform="rotate(-90 65 65)" style={{ transition: 'stroke-dasharray .8s' }} />
      </svg>
      <div style={{ position: 'absolute', inset: 0, display: 'grid', placeItems: 'center', textAlign: 'center' }}>
        <div>
          <div style={{ fontSize: 39, fontWeight: 800, lineHeight: 1 }}>{value ?? '–'}</div>
          <div style={{ fontSize: 14, opacity: 0.85 }}>wellbeing</div>
        </div>
      </div>
    </div>
  );
}

export default function Home({ state, go }) {
  const { name, entries } = state;
  const score = overallScore(entries);
  const latest = entries[0];
  const today = latest && new Date(latest.date).toDateString() === new Date().toDateString();
  const chart = [...entries].slice(0, 10).reverse().map((e) => ({ day: fmtDate(e.date, { weekday: 'short' }), score: wellbeingOf(e) }));
  const avgSleep = entries.length ? (entries.slice(0, 7).reduce((a, e) => a + e.sleep, 0) / Math.min(7, entries.length)).toFixed(1) : '–';
  const streak = (() => {
    let n = 0;
    const days = new Set(entries.map((e) => new Date(e.date).toDateString()));
    const d = new Date();
    if (!days.has(d.toDateString())) d.setDate(d.getDate() - 1);
    while (days.has(d.toDateString())) { n++; d.setDate(d.getDate() - 1); }
    return n;
  })();
  const cls = latest?.result?.prediction || 'Normal';

  return (
    <>
      <div className="hero">
        <div style={{ position: 'relative', zIndex: 1 }}>
          <h1>{greeting()}, {name} 👋</h1>
          <p>{today ? 'Thanks for checking in today. Here is how your week is looking.' : "How are you feeling today? A two-minute check-in helps you notice patterns."}</p>
          <button className="btn" onClick={() => go('checkin')}>
            {today ? 'Add another check-in' : "Start today's check-in"} <ArrowRight size={17} />
          </button>
        </div>
        <Ring value={score} />
      </div>

      <div className="grid g3" style={{ marginTop: 18 }}>
        <div className="card stat"><div className="stat-icon" style={{ background: '#eef0ff' }}>🔥</div><div><b>{streak} day{streak === 1 ? '' : 's'}</b><span>check-in streak</span></div></div>
        <div className="card stat"><div className="stat-icon" style={{ background: '#e0f2fe' }}>🌙</div><div><b>{avgSleep} h</b><span>average sleep (7 entries)</span></div></div>
        <div className="card stat"><div className="stat-icon" style={{ background: '#dcfce7' }}>🌬️</div><div><b>{state.breaths || 0}</b><span>breathing sessions</span></div></div>
      </div>

      <div className="grid g-main" style={{ marginTop: 18 }}>
        <div className="card">
          <div className="card-title">Wellbeing this week <small>higher is better</small></div>
          {chart.length ? (
            <ResponsiveContainer width="100%" height={230}>
              <AreaChart data={chart} margin={{ left: -20, right: 6, top: 6 }}>
                <defs>
                  <linearGradient id="g1" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#6366f1" stopOpacity={0.35} />
                    <stop offset="100%" stopColor="#6366f1" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <XAxis dataKey="day" tickLine={false} axisLine={false} fontSize={14} stroke="var(--faint)" />
                <YAxis domain={[0, 100]} tickLine={false} axisLine={false} fontSize={14} stroke="var(--faint)" />
                <Tooltip contentStyle={{ borderRadius: 12, border: '1px solid var(--border)', background: 'var(--surface)' }} />
                <Area type="monotone" dataKey="score" name="Wellbeing" stroke="#6366f1" strokeWidth={3} fill="url(#g1)" dot={{ r: 4, fill: '#6366f1' }} />
              </AreaChart>
            </ResponsiveContainer>
          ) : (
            <div className="empty">Your chart appears after your first check-in.</div>
          )}
        </div>

        <div className="card">
          <div className="card-title">Latest insight</div>
          {latest ? (
            <>
              <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 10 }}>
                <span style={{ fontSize: 32 }}>{MOODS.find((m) => m.id === latest.mood)?.emoji}</span>
                <span className="tag" style={{ background: CLASS_INFO[cls].soft, color: CLASS_INFO[cls].color }}>{CLASS_INFO[cls].label}</span>
                <span className="muted" style={{ marginLeft: 'auto', fontSize: 14 }}>{fmtDate(latest.date)}</span>
              </div>
              <p className="muted" style={{ margin: '0 0 14px', fontSize: 16, lineHeight: 1.55 }}>"{latest.text.length > 140 ? latest.text.slice(0, 140) + '…' : latest.text}"</p>
              <div className="suggest">
                <div className="ic">{SUGGESTIONS[cls][0].icon}</div>
                <div><b>{SUGGESTIONS[cls][0].title}</b><p>{SUGGESTIONS[cls][0].text}</p></div>
              </div>
            </>
          ) : (
            <div className="empty">No entries yet.</div>
          )}
        </div>
      </div>
    </>
  );
}

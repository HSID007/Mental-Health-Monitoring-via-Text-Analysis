import { Bar, BarChart, CartesianGrid, Cell, Legend, Line, LineChart, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { CLASSES, CLASS_INFO, MOODS, fmtDate, wellbeingOf } from '../lib';

const tip = { borderRadius: 12, border: '1px solid var(--border)', background: 'var(--surface)', color: 'var(--text)' };

export default function Insights({ entries }) {
  if (!entries.length) {
    return (
      <>
        <div className="page-head"><div><h1>Insights</h1><p>Patterns from your check-ins.</p></div></div>
        <div className="card empty">Complete a few check-ins to unlock your insights.</div>
      </>
    );
  }

  const series = [...entries].slice(0, 14).reverse().map((e) => ({
    day: fmtDate(e.date),
    Wellbeing: wellbeingOf(e),
    Sleep: e.sleep,
    Energy: e.energy,
  }));
  const dist = CLASSES.map((c) => ({ name: CLASS_INFO[c].label, key: c, value: entries.filter((e) => e.result?.prediction === c).length })).filter((d) => d.value);
  const moods = MOODS.map((m) => ({ name: `${m.emoji} ${m.label}`, count: entries.filter((e) => e.mood === m.id).length }));
  const avg = (k) => (entries.reduce((a, e) => a + e[k], 0) / entries.length).toFixed(1);
  const avgWell = Math.round(entries.reduce((a, e) => a + wellbeingOf(e), 0) / entries.length);
  const good = entries.filter((e) => wellbeingOf(e) >= 60);
  const goodSleep = good.length ? (good.reduce((a, e) => a + e.sleep, 0) / good.length).toFixed(1) : null;

  return (
    <>
      <div className="page-head"><div><h1>Insights</h1><p>Patterns from your last {entries.length} check-ins.</p></div></div>

      <div className="grid g3">
        <div className="card stat"><div className="stat-icon" style={{ background: '#eef0ff' }}>💜</div><div><b>{avgWell}</b><span>average wellbeing</span></div></div>
        <div className="card stat"><div className="stat-icon" style={{ background: '#e0f2fe' }}>🌙</div><div><b>{avg('sleep')} h</b><span>average sleep</span></div></div>
        <div className="card stat"><div className="stat-icon" style={{ background: '#fef3c7' }}>⚡</div><div><b>{avg('energy')}/10</b><span>average energy</span></div></div>
      </div>

      {goodSleep && (
        <div className="suggest" style={{ marginTop: 18, background: 'var(--primary-soft)' }}>
          <div className="ic">💡</div>
          <div><b>Pattern spotted</b><p>On your better days you slept about {goodSleep} hours on average. Sleep looks like one of your strongest levers.</p></div>
        </div>
      )}

      <div className="grid g-main" style={{ marginTop: 18 }}>
        <div className="card">
          <div className="card-title">Wellbeing, sleep &amp; energy</div>
          <ResponsiveContainer width="100%" height={260}>
            <LineChart data={series} margin={{ left: -20, right: 8, top: 6 }}>
              <CartesianGrid stroke="var(--border)" vertical={false} />
              <XAxis dataKey="day" tickLine={false} axisLine={false} fontSize={14} stroke="var(--faint)" />
              <YAxis yAxisId="l" domain={[0, 100]} tickLine={false} axisLine={false} fontSize={14} stroke="var(--faint)" />
              <YAxis yAxisId="r" orientation="right" domain={[0, 12]} tickLine={false} axisLine={false} fontSize={14} stroke="var(--faint)" />
              <Tooltip contentStyle={tip} />
              <Legend iconType="circle" wrapperStyle={{ fontSize: 14 }} />
              <Line yAxisId="l" type="monotone" dataKey="Wellbeing" stroke="#6366f1" strokeWidth={3} dot={{ r: 3 }} />
              <Line yAxisId="r" type="monotone" dataKey="Sleep" stroke="#0ea5e9" strokeWidth={2} dot={false} />
              <Line yAxisId="r" type="monotone" dataKey="Energy" stroke="#f59e0b" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
        <div className="card">
          <div className="card-title">What the AI noticed</div>
          <ResponsiveContainer width="100%" height={260}>
            <PieChart>
              <Pie data={dist} dataKey="value" nameKey="name" innerRadius={60} outerRadius={92} paddingAngle={3}>
                {dist.map((d) => <Cell key={d.key} fill={CLASS_INFO[d.key].color} />)}
              </Pie>
              <Tooltip contentStyle={tip} />
              <Legend iconType="circle" wrapperStyle={{ fontSize: 14 }} />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="card" style={{ marginTop: 18 }}>
        <div className="card-title">Mood frequency</div>
        <ResponsiveContainer width="100%" height={220}>
          <BarChart data={moods} margin={{ left: -20, right: 8 }}>
            <CartesianGrid stroke="var(--border)" vertical={false} />
            <XAxis dataKey="name" tickLine={false} axisLine={false} fontSize={14} stroke="var(--faint)" />
            <YAxis allowDecimals={false} tickLine={false} axisLine={false} fontSize={14} stroke="var(--faint)" />
            <Tooltip contentStyle={tip} cursor={{ fill: 'var(--surface-2)' }} />
            <Bar dataKey="count" name="Check-ins" radius={[8, 8, 0, 0]}>
              {moods.map((m, i) => <Cell key={m.name} fill={['#22c55e', '#84cc16', '#a5b4fc', '#f59e0b', '#ef4444'][i]} />)}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </>
  );
}

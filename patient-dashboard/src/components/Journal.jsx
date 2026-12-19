import { useState } from 'react';
import { Plus, Trash2 } from 'lucide-react';
import { CLASSES, CLASS_INFO, MOODS } from '../lib';

export default function Journal({ entries, go, onDelete }) {
  const [q, setQ] = useState('');
  const [filter, setFilter] = useState('All');
  const shown = entries.filter(
    (e) => (filter === 'All' || e.result?.prediction === filter) && e.text.toLowerCase().includes(q.toLowerCase())
  );

  return (
    <>
      <div className="page-head">
        <div><h1>Journal</h1><p>{entries.length} entr{entries.length === 1 ? 'y' : 'ies'} · each one analyzed by the AI</p></div>
        <button className="btn" onClick={() => go('checkin')}><Plus size={17} /> New entry</button>
      </div>
      <div className="card">
        <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap', alignItems: 'center', marginBottom: 8 }}>
          <input className="search" placeholder="Search your entries…" value={q} onChange={(e) => setQ(e.target.value)} />
          {['All', ...CLASSES].map((c) => (
            <button key={c} className={`filter-btn ${filter === c ? 'active' : ''}`} onClick={() => setFilter(c)}>
              {c === 'All' ? 'All' : CLASS_INFO[c].short}
            </button>
          ))}
        </div>
        {shown.length ? (
          shown.map((e) => {
            const d = new Date(e.date);
            const cls = e.result?.prediction || 'Normal';
            return (
              <div className="entry" key={e.id}>
                <div className="date-box">
                  <b>{d.getDate()}</b>
                  <span>{d.toLocaleDateString(undefined, { month: 'short' })}</span>
                </div>
                <div>
                  <div style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap' }}>
                    <span style={{ fontSize: 23 }}>{MOODS.find((m) => m.id === e.mood)?.emoji}</span>
                    <span className="tag" style={{ background: CLASS_INFO[cls].soft, color: CLASS_INFO[cls].color }}>{CLASS_INFO[cls].label}</span>
                    <span className="muted" style={{ fontSize: 14 }}>
                      {d.toLocaleTimeString(undefined, { hour: '2-digit', minute: '2-digit' })} · 🌙 {e.sleep}h · ⚡ {e.energy}/10
                      {e.sample && ' · sample'}
                    </span>
                  </div>
                  <p>{e.text}</p>
                </div>
                <button className="btn ghost small" onClick={() => onDelete(e.id)} aria-label="Delete entry" title="Delete entry"><Trash2 size={15} /></button>
              </div>
            );
          })
        ) : (
          <div className="empty">{entries.length ? 'No entries match your search.' : 'Your journal is empty — start with a check-in.'}</div>
        )}
      </div>
    </>
  );
}

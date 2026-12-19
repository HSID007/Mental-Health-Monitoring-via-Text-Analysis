import { BarChart3, BookOpen, Home, LogOut, Moon, PenLine, Sun, Trash2, Wind, X } from 'lucide-react';

const NAV = [
  { id: 'home', label: 'Home', icon: Home },
  { id: 'checkin', label: 'Daily Check-in', icon: PenLine },
  { id: 'journal', label: 'Journal', icon: BookOpen },
  { id: 'insights', label: 'Insights', icon: BarChart3 },
  { id: 'breathe', label: 'Breathe', icon: Wind },
];

export default function Sidebar({ tab, go, open, name, dark, api, toggleDark, onClearSamples, onSignOut }) {
  return (
    <aside className={`sidebar ${open ? 'open' : ''}`}>
      <div className="brand">
        <div className="logo">✦</div>
        Mentalysis
        {open && (
          <button className="btn ghost small" style={{ marginLeft: 'auto' }} onClick={() => go(tab)} aria-label="Close menu">
            <X size={16} />
          </button>
        )}
      </div>
      {NAV.map(({ id, label, icon: Icon }) => (
        <button key={id} className={`nav-btn ${tab === id ? 'active' : ''}`} onClick={() => go(id)}>
          <Icon size={19} />
          {label}
        </button>
      ))}
      <div className="side-foot">
        <button className="nav-btn" onClick={toggleDark}>
          {dark ? <Sun size={18} /> : <Moon size={18} />} {dark ? 'Light mode' : 'Dark mode'}
        </button>
        <button className="nav-btn" onClick={onClearSamples}>
          <Trash2 size={18} /> Clear sample data
        </button>
        <button className="nav-btn" onClick={onSignOut}>
          <LogOut size={18} /> Sign out
        </button>
        <div className="user-chip" style={{ marginTop: 8 }}>
          <div className="avatar">{name.slice(0, 1).toUpperCase()}</div>
          <div style={{ minWidth: 0 }}>
            <div style={{ fontWeight: 650, fontSize: 16 }}>{name}</div>
            <div className="api-status">
              <span className={`dot ${api?.ready ? 'ok' : ''}`} />
              {api ? (api.ready ? 'AI assistant online' : 'AI warming up…') : 'AI offline'}
            </div>
          </div>
        </div>
      </div>
    </aside>
  );
}

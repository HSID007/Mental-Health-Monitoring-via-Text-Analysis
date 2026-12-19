import { useEffect, useState } from 'react';
import { Menu } from 'lucide-react';
import Welcome from './components/Welcome';
import Sidebar from './components/Sidebar';
import Home from './components/Home';
import CheckIn from './components/CheckIn';
import Journal from './components/Journal';
import Insights from './components/Insights';
import Breathe from './components/Breathe';
import { checkHealth, clearState, loadState, saveState, sampleEntries } from './lib';

export default function App() {
  const [state, setState] = useState(() => loadState() || { name: '', entries: [], dark: false, breaths: 0 });
  const [tab, setTab] = useState('home');
  const [menuOpen, setMenuOpen] = useState(false);
  const [api, setApi] = useState(null);

  useEffect(() => {
    saveState(state);
  }, [state]);
  useEffect(() => {
    document.body.classList.toggle('dark', !!state.dark);
  }, [state.dark]);
  useEffect(() => {
    const ping = () => checkHealth().then(setApi);
    ping();
    const t = setInterval(ping, 10000);
    return () => clearInterval(t);
  }, []);

  const update = (patch) => setState((s) => ({ ...s, ...patch }));
  const addEntry = (entry) => setState((s) => ({ ...s, entries: [entry, ...s.entries] }));
  const go = (t) => {
    setTab(t);
    setMenuOpen(false);
    window.scrollTo(0, 0);
  };

  if (!state.name) {
    return <Welcome onStart={(name, withSamples) => update({ name, entries: withSamples ? sampleEntries() : [] })} />;
  }

  const pages = {
    home: <Home state={state} go={go} />,
    checkin: <CheckIn name={state.name} onSaved={addEntry} go={go} />,
    journal: <Journal entries={state.entries} go={go} onDelete={(id) => update({ entries: state.entries.filter((e) => e.id !== id) })} />,
    insights: <Insights entries={state.entries} />,
    breathe: <Breathe onComplete={() => update({ breaths: (state.breaths || 0) + 1 })} sessions={state.breaths || 0} />,
  };

  return (
    <div className="shell">
      <Sidebar
        tab={tab}
        go={go}
        open={menuOpen}
        name={state.name}
        dark={state.dark}
        api={api}
        toggleDark={() => update({ dark: !state.dark })}
        onClearSamples={() => update({ entries: state.entries.filter((e) => !e.sample) })}
        onSignOut={() => {
          clearState();
          setState({ name: '', entries: [], dark: state.dark, breaths: 0 });
          setTab('home');
        }}
      />
      <div>
        <div className="mobile-bar">
          <b>Mentalysis</b>
          <button className="btn ghost small" onClick={() => setMenuOpen(true)} aria-label="Open menu">
            <Menu size={18} />
          </button>
        </div>
        <main className="main">
          <div className="fade" key={tab}>
            {pages[tab]}
          </div>
        </main>
      </div>
    </div>
  );
}

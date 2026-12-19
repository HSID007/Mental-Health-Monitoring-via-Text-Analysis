import { useEffect, useRef, useState } from 'react';
import { Pause, Play } from 'lucide-react';

const PATTERNS = {
  box: { name: 'Box 4-4-4-4', steps: [['Breathe in', 4, 1.6], ['Hold', 4, 1.6], ['Breathe out', 4, 1], ['Hold', 4, 1]] },
  calm: { name: '4-7-8 Relax', steps: [['Breathe in', 4, 1.6], ['Hold', 7, 1.6], ['Breathe out', 8, 1]] },
  quick: { name: 'Quick reset', steps: [['Breathe in', 3, 1.6], ['Breathe out', 5, 1]] },
};
const ROUNDS = 4;

export default function Breathe({ onComplete, sessions }) {
  const [pattern, setPattern] = useState('box');
  const [running, setRunning] = useState(false);
  const [t, setT] = useState(0);
  const [done, setDone] = useState(false);
  const timer = useRef(null);
  const steps = PATTERNS[pattern].steps;
  const cycle = steps.reduce((a, s) => a + s[1], 0);

  useEffect(() => {
    if (!running) return undefined;
    timer.current = setInterval(() => setT((x) => x + 1), 1000);
    return () => clearInterval(timer.current);
  }, [running]);

  useEffect(() => {
    if (running && t >= cycle * ROUNDS) {
      setRunning(false);
      setDone(true);
      onComplete();
    }
  }, [t, running, cycle, onComplete]);

  const round = Math.floor(t / cycle);
  let within = t % cycle;
  let step = 0;
  while (within >= steps[step][1]) {
    within -= steps[step][1];
    step += 1;
  }
  const left = steps[step][1] - within;

  const start = () => {
    setDone(false);
    setT(0);
    setRunning(true);
  };
  const pick = (k) => {
    setPattern(k);
    setRunning(false);
    setT(0);
    setDone(false);
  };

  const [label, secs, scale] = steps[step];

  return (
    <>
      <div className="page-head">
        <div><h1>Breathe</h1><p>Slow breathing calms the nervous system in minutes. {sessions} session{sessions === 1 ? '' : 's'} completed.</p></div>
        <div className="seg">
          {Object.entries(PATTERNS).map(([k, p]) => (
            <button key={k} className={pattern === k ? 'active' : ''} onClick={() => pick(k)}>{p.name}</button>
          ))}
        </div>
      </div>
      <div className="card">
        <div className="breathe-stage">
          <div className="ring" />
          <div className="orb" style={{ transform: `scale(${running ? scale : 1})`, transitionDuration: `${running ? secs : 0.6}s` }}>
            {running ? left : done ? '✓' : 'Ready'}
          </div>
        </div>
        <div style={{ textAlign: 'center' }}>
          <h2 style={{ fontSize: 28 }}>{running ? label : done ? 'Nicely done. Notice how you feel.' : 'Find a comfortable position'}</h2>
          <p className="muted">{running ? `Round ${Math.min(round + 1, ROUNDS)} of ${ROUNDS}` : `${ROUNDS} rounds · about ${Math.round((steps.reduce((a, s) => a + s[1], 0) * ROUNDS) / 6) / 10} min`}</p>
          <button className="btn" onClick={running ? () => setRunning(false) : start} style={{ marginTop: 8 }}>
            {running ? <><Pause size={17} /> Pause</> : <><Play size={17} /> {done ? 'Go again' : 'Start'}</>}
          </button>
        </div>
      </div>
    </>
  );
}

export const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const CLASSES = ['Normal', 'Anxiety', 'Depression', 'Suicidal'];

export const CLASS_INFO = {
  Normal: { short: 'Balanced', color: '#16a34a', soft: '#dcfce7', label: 'Balanced', blurb: 'Your words read as calm and steady.' },
  Anxiety: { short: 'Anxiety', color: '#d97706', soft: '#fef3c7', label: 'Signs of anxiety', blurb: 'Your words show some worry or tension.' },
  Depression: { short: 'Low mood', color: '#ea580c', soft: '#ffedd5', label: 'Signs of low mood', blurb: 'Your words suggest you may be feeling low.' },
  Suicidal: { short: 'Crisis', color: '#dc2626', soft: '#fee2e2', label: 'You may be in crisis', blurb: 'Your words suggest you are going through something very hard.' },
};

export const MOODS = [
  { id: 'great', emoji: '😄', label: 'Great', score: 5 },
  { id: 'good', emoji: '🙂', label: 'Good', score: 4 },
  { id: 'okay', emoji: '😐', label: 'Okay', score: 3 },
  { id: 'low', emoji: '😔', label: 'Low', score: 2 },
  { id: 'awful', emoji: '😣', label: 'Awful', score: 1 },
];

export const SUGGESTIONS = {
  Normal: [
    { icon: '🚶', title: 'Keep moving', text: 'A 20-minute walk keeps the good momentum going.' },
    { icon: '🙏', title: 'Gratitude note', text: 'Write down three things that went well today.' },
    { icon: '😴', title: 'Protect your sleep', text: 'Aim for a consistent bedtime tonight.' },
  ],
  Anxiety: [
    { icon: '🌬️', title: 'Box breathing', text: 'Breathe in 4s, hold 4s, out 4s, hold 4s. Try 4 rounds.', action: 'breathe' },
    { icon: '🖐️', title: '5-4-3-2-1 grounding', text: 'Name 5 things you see, 4 you feel, 3 you hear, 2 you smell, 1 you taste.' },
    { icon: '📝', title: 'Worry window', text: 'Write your worries down and set them aside until a set time.' },
  ],
  Depression: [
    { icon: '☀️', title: 'One small step', text: 'Pick one tiny task — open a window, drink water, step outside.' },
    { icon: '📞', title: 'Reach out', text: 'Message one person you trust, even just to say hello.' },
    { icon: '🩺', title: 'Talk to a professional', text: 'If this feeling has lasted two weeks or more, book a check-up.' },
  ],
  Suicidal: [
    { icon: '📞', title: 'Call or text 988', text: 'Free, confidential support 24/7 (US). Elsewhere, call local emergency services.' },
    { icon: '🤝', title: 'Stay with someone', text: 'Tell someone you trust how you feel and ask them to stay with you.' },
    { icon: '🏥', title: 'Get urgent help', text: 'If you are in immediate danger, go to the nearest emergency department.' },
  ],
};

const KEY = 'mentalysis_state_v2';

export function loadState() {
  try {
    return JSON.parse(localStorage.getItem(KEY)) || null;
  } catch {
    return null;
  }
}

export function saveState(state) {
  localStorage.setItem(KEY, JSON.stringify(state));
}

export function clearState() {
  localStorage.removeItem(KEY);
}

export async function analyzeText(text, patient) {
  const res = await fetch(`${API_URL}/predict`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text, patient, source: 'patient' }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `Server error (${res.status})`);
  }
  return res.json();
}

export async function checkHealth() {
  try {
    const res = await fetch(`${API_URL}/health`);
    return res.ok ? res.json() : null;
  } catch {
    return null;
  }
}

/** Wellbeing 0-100: inverse of model risk, nudged by self-reported mood, sleep and energy. */
export function wellbeingOf(entry) {
  const risk = entry.result?.risk_score ?? 30;
  const mood = MOODS.find((m) => m.id === entry.mood)?.score ?? 3;
  const base = 100 - risk;
  const self = ((mood - 1) / 4) * 100 * 0.5 + (entry.sleep / 10) * 100 * 0.25 + (entry.energy / 10) * 100 * 0.25;
  return Math.round(base * 0.6 + self * 0.4);
}

export function overallScore(entries) {
  if (!entries.length) return null;
  const recent = entries.slice(0, 5);
  return Math.round(recent.reduce((a, e) => a + wellbeingOf(e), 0) / recent.length);
}

export function fmtDate(iso, opts = { month: 'short', day: 'numeric' }) {
  return new Date(iso).toLocaleDateString(undefined, opts);
}

function sample(daysAgo, mood, sleep, energy, text, prediction, risk, probs) {
  const d = new Date();
  d.setDate(d.getDate() - daysAgo);
  d.setHours(20, 15, 0, 0);
  return {
    id: `sample-${daysAgo}`,
    date: d.toISOString(),
    mood,
    sleep,
    energy,
    text,
    sample: true,
    result: {
      prediction,
      confidence: Math.max(...Object.values(probs)),
      probabilities: probs,
      risk_score: risk,
      sentiment: prediction === 'Normal' ? 'Positive' : 'Negative',
    },
  };
}

/** A week of example history so charts are meaningful on first launch (clearable in Settings). */
export function sampleEntries() {
  return [
    sample(1, 'good', 7, 7, 'Productive day at work and a nice dinner with my sister. Feeling settled.', 'Normal', 12, { Normal: 0.9, Anxiety: 0.06, Depression: 0.03, Suicidal: 0.01 }),
    sample(2, 'okay', 6, 5, 'A bit tense before the presentation but it went fine in the end.', 'Normal', 20, { Normal: 0.72, Anxiety: 0.22, Depression: 0.05, Suicidal: 0.01 }),
    sample(3, 'low', 5, 4, 'Could not sleep, kept worrying about deadlines and my chest felt tight.', 'Anxiety', 46, { Normal: 0.1, Anxiety: 0.82, Depression: 0.07, Suicidal: 0.01 }),
    sample(4, 'low', 5, 3, 'Felt drained and unmotivated, stayed in most of the day.', 'Depression', 62, { Normal: 0.12, Anxiety: 0.12, Depression: 0.71, Suicidal: 0.05 }),
    sample(5, 'okay', 6, 5, 'Normal day, went to the gym and caught up on emails.', 'Normal', 15, { Normal: 0.86, Anxiety: 0.08, Depression: 0.05, Suicidal: 0.01 }),
    sample(6, 'good', 8, 7, 'Sunny weekend, long walk in the park and called my parents.', 'Normal', 9, { Normal: 0.94, Anxiety: 0.03, Depression: 0.02, Suicidal: 0.01 }),
  ];
}

import React from 'react';
import { 
  LineChart, 
  Line, 
  ResponsiveContainer, 
  Tooltip, 
  XAxis 
} from 'recharts';
import { 
  Smile, 
  CheckCircle2, 
  Play, 
  Sparkles, 
  BookOpen, 
  Compass 
} from 'lucide-react';

const mockTrendData = [
  { day: 'Mon', score: 72 },
  { day: 'Tue', score: 75 },
  { day: 'Wed', score: 80 },
  { day: 'Thu', score: 78 },
  { day: 'Fri', score: 84 },
  { day: 'Sat', score: 82 },
  { day: 'Sun', score: 86 },
];

const Home = ({ setCurrentTab, userName = "Sarah", wellnessScore = 84 }) => {
  // Calculate dynamic SVG circle stroke offset (circumference is 2 * PI * r = 2 * 3.14159 * 75 = 471)
  const circumference = 471;
  const strokeOffset = circumference - (circumference * wellnessScore) / 100;

  const getWellnessCaption = (score) => {
    if (score >= 80) return "Feeling Hopeful";
    if (score >= 60) return "Steady & Calm";
    return "Seeking Balance";
  };

  return (
    <div className="flex flex-col gap-6" style={{ padding: '24px', boxSizing: 'border-box' }}>
      
      {/* Top Banner Greeting */}
      <div className="flex justify-between items-center" style={{ display: 'flex', justifyBetween: 'space-between', alignItems: 'center' }}>
        <div>
          <h1 style={{ fontSize: '28px', fontWeight: '700', margin: '0' }}>Good Morning, {userName}</h1>
          <p style={{ color: '#888', margin: '4px 0 0 0' }}>Your mind is a sanctuary. Take it one breath at a time.</p>
        </div>
        <div className="gradient-bg-horizon text-[#2B2D42] py-2 px-5 rounded-full font-semibold text-sm flex items-center gap-2"
          style={{
            background: 'linear-gradient(135deg, #D0E8FF 0%, #E8E0F0 100%)',
            color: '#2B2D42',
            padding: '8px 16px',
            borderRadius: '20px',
            fontSize: '14px',
            fontWeight: '600',
            display: 'flex',
            alignItems: 'center',
            gap: '8px'
          }}
        >
          <Sparkles size={16} />
          <span>Calm & Focused Today</span>
        </div>
      </div>

      {/* Main Grid: Score Gauge and Weekly Sparkline */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '24px' }}>
        
        {/* Wellness Score Circular Gauge */}
        <div className="glass-card p-6 flex flex-col items-center justify-center text-center" style={{ padding: '24px', borderRadius: '24px', minHeight: '300px' }}>
          <h3 style={{ margin: '0 0 20px 0', fontSize: '18px', fontWeight: '600' }}>Today's Wellness Score</h3>
          <div style={{ position: 'relative', width: '180px', height: '180px', display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
            {/* SVG circle track */}
            <svg width="180" height="180" viewBox="0 0 180 180" style={{ transform: 'rotate(-90deg)' }}>
              <circle cx="90" cy="90" r="75" stroke="rgba(43,45,66,0.05)" strokeWidth="14" fill="transparent" />
              <circle 
                cx="90" 
                cy="90" 
                r="75" 
                stroke="url(#wellnessGrad)" 
                strokeWidth="14" 
                fill="transparent" 
                strokeDasharray={circumference} 
                strokeDashoffset={strokeOffset} 
                strokeLinecap="round" 
                style={{ transition: 'stroke-dashoffset 0.5s ease' }}
              />
              <defs>
                <linearGradient id="wellnessGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                  <stop offset="0%" stopColor="#D0E8FF" />
                  <stop offset="100%" stopColor="#E8E0F0" />
                </linearGradient>
              </defs>
            </svg>
            <div style={{ position: 'absolute', display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
              <span style={{ fontSize: '36px', fontWeight: '700', color: 'inherit' }}>{wellnessScore}%</span>
              <span style={{ fontSize: '12px', fontWeight: '500', color: '#6B7280', marginTop: '2px' }}>
                {getWellnessCaption(wellnessScore)}
              </span>
            </div>
          </div>
          <p style={{ fontSize: '13px', color: '#6B7280', margin: '20px 0 0 0' }}>Your score updates in real time based on your entries and checks.</p>
        </div>

        {/* Weekly Trend Graph Card */}
        <div className="glass-card p-6" style={{ padding: '24px', borderRadius: '24px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
            <h3 style={{ margin: '0', fontSize: '18px', fontWeight: '600' }}>Weekly Mood Timeline</h3>
            <span style={{ fontSize: '12px', color: '#888' }}>Last 7 Days</span>
          </div>
          <div style={{ width: '100%', height: '180px' }}>
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={mockTrendData}>
                <XAxis dataKey="day" axisLine={false} tickLine={false} tick={{ fill: '#888', fontSize: 11 }} />
                <Tooltip 
                  contentStyle={{ 
                    borderRadius: '12px', 
                    border: '1px solid rgba(43,45,66,0.1)', 
                    background: '#FDFBF7', 
                    color: '#2B2D42',
                    fontSize: '12px'
                  }} 
                />
                <Line 
                  type="monotone" 
                  dataKey="score" 
                  stroke="url(#moodLineGrad)" 
                  strokeWidth={4} 
                  dot={{ r: 4, strokeWidth: 2, fill: '#fff' }} 
                  activeDot={{ r: 6 }} 
                />
                <defs>
                  <linearGradient id="moodLineGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stopColor="#818cf8" />
                    <stop offset="100%" stopColor="#34d399" />
                  </linearGradient>
                </defs>
              </LineChart>
            </ResponsiveContainer>
          </div>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: '16px' }}>
            <span style={{ fontSize: '12px', color: '#888' }}>Calculated Progress</span>
            <span style={{ fontSize: '12px', color: '#10B981', fontWeight: '600' }}>Steady Improvement</span>
          </div>
        </div>

      </div>

      {/* Checklist and Recommendations */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '24px' }}>
        
        {/* Daily Goals Checklist */}
        <div className="glass-card p-6" style={{ padding: '24px', borderRadius: '24px' }}>
          <h3 style={{ margin: '0 0 16px 0', fontSize: '18px', fontWeight: '600' }}>Daily Self-Care Checkoff</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px', borderBottom: '1px solid rgba(43,45,66,0.05)', paddingBottom: '10px' }}>
              <CheckCircle2 size={18} style={{ color: '#10B981' }} fill="#d1fae5" />
              <span style={{ fontSize: '14px', textDecoration: 'line-through', color: '#888' }}>Complete daily mood check-in</span>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px', borderBottom: '1px solid rgba(43,45,66,0.05)', paddingBottom: '10px' }}>
              <CheckCircle2 size={18} style={{ color: '#888' }} />
              <span style={{ fontSize: '14px' }}>Write a 5-minute journal entry</span>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px', borderBottom: '1px solid rgba(43,45,66,0.05)', paddingBottom: '10px' }}>
              <CheckCircle2 size={18} style={{ color: '#888' }} />
              <span style={{ fontSize: '14px' }}>Perform 3 minutes of Box Breathing</span>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
              <CheckCircle2 size={18} style={{ color: '#888' }} />
              <span style={{ fontSize: '14px' }}>Drink 8 glasses of water</span>
            </div>
          </div>
        </div>

        {/* Supportive Recommendations Card */}
        <div className="glass-card p-6" style={{ padding: '24px', borderRadius: '24px' }}>
          <h3 style={{ margin: '0 0 16px 0', fontSize: '18px', fontWeight: '600' }}>Recommended for You</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            
            {/* Card Item 1 */}
            <div style={{ display: 'flex', gap: '16px', background: 'rgba(208, 232, 255, 0.25)', padding: '12px', borderRadius: '16px', alignItems: 'center' }}>
              <div className="gradient-bg-horizon p-2.5 rounded-xl" style={{ borderRadius: '12px', width: '38px', height: '38px', display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
                <Compass size={18} style={{ color: '#2B2D42' }} />
              </div>
              <div style={{ flex: '1' }}>
                <h4 style={{ margin: '0', fontSize: '14px', fontWeight: '600' }}>Mindfulness Breathing</h4>
                <p style={{ margin: '2px 0 0 0', fontSize: '12px', color: '#6B7280' }}>Calm your central nervous system</p>
              </div>
              <button 
                onClick={() => setCurrentTab('activities')}
                style={{ border: 'none', background: 'white', borderRadius: '50%', width: '30px', height: '30px', display: 'flex', justifyContent: 'center', alignItems: 'center', cursor: 'pointer' }}
              >
                <Play size={12} fill="#2B2D42" />
              </button>
            </div>

            {/* Card Item 2 */}
            <div style={{ display: 'flex', gap: '16px', background: 'rgba(232, 224, 240, 0.3)', padding: '12px', borderRadius: '16px', alignItems: 'center' }}>
              <div className="gradient-bg-primary p-2.5 rounded-xl" style={{ borderRadius: '12px', width: '38px', height: '38px', display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
                <BookOpen size={18} style={{ color: '#2B2D42' }} />
              </div>
              <div style={{ flex: '1' }}>
                <h4 style={{ margin: '0', fontSize: '14px', fontWeight: '600' }}>Expressive Journaling</h4>
                <p style={{ margin: '2px 0 0 0', fontSize: '12px', color: '#6B7280' }}>Write down three things you are grateful for</p>
              </div>
              <button 
                onClick={() => setCurrentTab('journal')}
                style={{ border: 'none', background: 'white', borderRadius: '50%', width: '30px', height: '30px', display: 'flex', justifyContent: 'center', alignItems: 'center', cursor: 'pointer' }}
              >
                <Play size={12} fill="#2B2D42" />
              </button>
            </div>

          </div>
        </div>

      </div>
    </div>
  );
};

export default Home;

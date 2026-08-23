import React, { useState, useEffect } from 'react';
import { 
  Play, 
  Pause, 
  Sparkles, 
  Volume2, 
  Compass, 
  Wind, 
  Calendar 
} from 'lucide-react';

const Activities = ({ incrementStreak, streakCount }) => {
  // Breathing States
  const [breathingActive, setBreathingActive] = useState(false);
  const [breathPhase, setBreathPhase] = useState('Ready'); // Ready, Inhale, Hold, Exhale
  const [breathSeconds, setBreathSeconds] = useState(4);
  const [breathCount, setBreathCount] = useState(0);

  // Meditation States
  const [meditationPlaying, setMeditationPlaying] = useState(false);
  const [meditationTime, setMeditationTime] = useState(600); // 10 Min in seconds
  const [meditationTimerActive, setMeditationTimerActive] = useState(false);

  // Breathing Box Timer logic
  useEffect(() => {
    let interval = null;
    if (breathingActive) {
      interval = setInterval(() => {
        setBreathSeconds(prev => {
          if (prev <= 1) {
            // Cycle phases: Inhale (4s) -> Hold (4s) -> Exhale (4s) -> Hold (4s)
            if (breathPhase === 'Ready' || breathPhase === 'Exhale') {
              setBreathPhase('Inhale');
              return 4;
            } else if (breathPhase === 'Inhale') {
              setBreathPhase('Hold');
              return 4;
            } else if (breathPhase === 'Hold') {
              setBreathPhase('Exhale');
              setBreathCount(c => c + 1);
              if (incrementStreak) incrementStreak();
              return 4;
            }
          }
          return prev - 1;
        });
      }, 1000);
    } else {
      clearInterval(interval);
      setBreathPhase('Ready');
      setBreathSeconds(4);
    }
    return () => clearInterval(interval);
  }, [breathingActive, breathPhase]);

  // Meditation Timer logic
  useEffect(() => {
    let interval = null;
    if (meditationPlaying && meditationTime > 0) {
      interval = setInterval(() => {
        setMeditationTime(t => t - 1);
      }, 1000);
    } else if (meditationTime === 0) {
      setMeditationPlaying(false);
    }
    return () => clearInterval(interval);
  }, [meditationPlaying, meditationTime]);

  const formatTime = (secs) => {
    const mins = Math.floor(secs / 60);
    const s = secs % 60;
    return `${mins}:${s < 10 ? '0' : ''}${s}`;
  };

  const getBreathCircleScale = () => {
    if (!breathingActive) return 1.0;
    if (breathPhase === 'Inhale') return 1.6;
    if (breathPhase === 'Hold') return 1.6;
    return 1.0; // Exhale
  };

  return (
    <div className="flex flex-col gap-6" style={{ padding: '24px', boxSizing: 'border-box' }}>
      
      {/* Header */}
      <div>
        <h1 style={{ fontSize: '28px', fontWeight: '700', margin: '0' }}>Mindfulness & Activities</h1>
        <p style={{ color: '#888', margin: '4px 0 0 0' }}>Guided tools designed to regulate heart rate variability and induce calmness.</p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '24px' }}>
        
        {/* 1. Guided Box Breathing */}
        <div className="glass-card p-6 flex flex-col items-center" style={{ padding: '24px', borderRadius: '24px', minHeight: '380px', justifyContent: 'space-between' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', alignSelf: 'flex-start' }}>
            <Wind size={20} style={{ color: '#818cf8' }} />
            <h3 style={{ margin: '0', fontSize: '18px', fontWeight: '600' }}>Box Breathing Guide</h3>
          </div>

          {/* Animated Circle */}
          <div style={{ position: 'relative', width: '200px', height: '200px', display: 'flex', justifyContent: 'center', alignItems: 'center', margin: '20px 0' }}>
            <div 
              style={{
                width: '100px',
                height: '100px',
                borderRadius: '50%',
                background: 'linear-gradient(135deg, #D0E8FF 0%, #E8E0F0 100%)',
                opacity: 0.8,
                transform: `scale(${getBreathCircleScale()})`,
                transition: 'transform 4s linear, background-color 0.5s',
                display: 'flex',
                justifyContent: 'center',
                alignItems: 'center',
                boxShadow: '0 8px 32px rgba(208, 232, 255, 0.4)'
              }}
            />
            <div style={{ position: 'absolute', display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center' }}>
              <span style={{ fontSize: '18px', fontWeight: '700', color: '#2B2D42' }}>{breathPhase}</span>
              <span style={{ fontSize: '12px', fontWeight: '600', color: '#6B7280', marginTop: '4px' }}>{breathSeconds}s</span>
            </div>
          </div>

          <div style={{ width: '100%', textAlign: 'center' }}>
            <span style={{ fontSize: '13px', color: '#888', display: 'block', marginBottom: '12px' }}>
              Cycles Completed: <strong>{breathCount}</strong>
            </span>
            <button
              onClick={() => setBreathingActive(!breathingActive)}
              className="pill-button pill-button-primary w-full"
              style={{ width: '100%', background: breathingActive ? '#FFE5A3' : 'linear-gradient(135deg, #D0E8FF 0%, #E8E0F0 100%)' }}
            >
              {breathingActive ? 'Pause Exercise' : 'Start Box Breathing'}
            </button>
          </div>
        </div>

        {/* 2. Guided Meditation Player */}
        <div className="glass-card p-6 flex flex-col justify-between" style={{ padding: '24px', borderRadius: '24px', minHeight: '380px' }}>
          <div style={{ display: 'flex', alignItems: 'center', justify: 'space-between' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Compass size={20} style={{ color: '#10b981' }} />
              <h3 style={{ margin: '0', fontSize: '18px', fontWeight: '600' }}>Meditation Session</h3>
            </div>
            <Volume2 size={18} style={{ color: '#888' }} />
          </div>

          {/* Album style visualizer */}
          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', margin: '20px 0' }}>
            <div className="gradient-bg-primary" style={{ width: '100px', height: '100px', borderRadius: '20px', display: 'flex', justifyContent: 'center', alignItems: 'center', boxShadow: '0 8px 24px rgba(0,0,0,0.05)' }}>
              <Compass size={40} style={{ color: '#2B2D42' }} />
            </div>
            <h4 style={{ margin: '12px 0 2px 0', fontSize: '16px', fontWeight: '600' }}>Calm Horizon Meditation</h4>
            <span style={{ fontSize: '12px', color: '#888' }}>Ambient Nature Audio Track</span>
            
            {/* Waveform Sim */}
            <div style={{ display: 'flex', gap: '4px', height: '24px', alignItems: 'center', marginTop: '16px' }}>
              {[12, 18, 14, 22, 10, 16, 20, 12, 8, 15, 24, 11].map((val, idx) => (
                <div 
                  key={idx} 
                  style={{ 
                    width: '3px', 
                    height: meditationPlaying ? `${val}px` : '4px', 
                    backgroundColor: '#818cf8', 
                    borderRadius: '2px',
                    transition: 'height 0.3s ease',
                    animation: meditationPlaying ? `wave 1s ease-in-out infinite alternate` : 'none',
                    animationDelay: `${idx * 0.1}s`
                  }} 
                />
              ))}
            </div>
          </div>

          <div>
            {/* Time Controls */}
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '14px' }}>
              <span style={{ fontSize: '14px', fontWeight: '600' }}>{formatTime(meditationTime)}</span>
              <div style={{ display: 'flex', gap: '6px' }}>
                <button onClick={() => { setMeditationPlaying(false); setMeditationTime(300); }} style={{ padding: '4px 8px', fontSize: '11px', border: '1px solid rgba(0,0,0,0.1)', borderRadius: '6px', cursor: 'pointer', background: 'transparent' }}>5M</button>
                <button onClick={() => { setMeditationPlaying(false); setMeditationTime(600); }} style={{ padding: '4px 8px', fontSize: '11px', border: '1px solid rgba(0,0,0,0.1)', borderRadius: '6px', cursor: 'pointer', background: 'transparent' }}>10M</button>
                <button onClick={() => { setMeditationPlaying(false); setMeditationTime(900); }} style={{ padding: '4px 8px', fontSize: '11px', border: '1px solid rgba(0,0,0,0.1)', borderRadius: '6px', cursor: 'pointer', background: 'transparent' }}>15M</button>
              </div>
            </div>

            <button
              onClick={() => setMeditationPlaying(!meditationPlaying)}
              className="pill-button pill-button-primary w-full"
              style={{ width: '100%', display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '8px' }}
            >
              {meditationPlaying ? <Pause size={16} fill="#2B2D42" /> : <Play size={16} fill="#2B2D42" />}
              <span>{meditationPlaying ? 'Pause Audio' : 'Start Audio Session'}</span>
            </button>
          </div>
        </div>

      </div>

      {/* 5-4-3-2-1 Grounding Sheet */}
      <div className="glass-card p-6" style={{ padding: '24px', borderRadius: '24px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '16px' }}>
          <Sparkles size={20} style={{ color: '#818cf8' }} />
          <h3 style={{ margin: '0', fontSize: '18px', fontWeight: '600' }}>5-4-3-2-1 Grounding Technique</h3>
        </div>
        <p style={{ fontSize: '13.5px', color: '#6B7280', margin: '0 0 20px 0', lineHeight: '1.5' }}>
          Use this mental checklist when feeling extremely overwhelmed or experiencing panic. It anchors you in the present environment.
        </p>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '16px' }}>
          <div style={{ padding: '12px', borderLeft: '3px solid #818cf8', background: 'rgba(43,45,66,0.02)', borderRadius: '0 12px 12px 0' }}>
            <span style={{ fontSize: '18px', fontWeight: '700', color: '#818cf8' }}>5</span>
            <h4 style={{ margin: '2px 0', fontSize: '14px', fontWeight: '600' }}>Things you can see</h4>
            <p style={{ margin: '0', fontSize: '12px', color: '#6B7280' }}>Look around for physical details.</p>
          </div>
          <div style={{ padding: '12px', borderLeft: '3px solid #D0E8FF', background: 'rgba(43,45,66,0.02)', borderRadius: '0 12px 12px 0' }}>
            <span style={{ fontSize: '18px', fontWeight: '700', color: '#D0E8FF' }}>4</span>
            <h4 style={{ margin: '2px 0', fontSize: '14px', fontWeight: '600' }}>Things you can touch</h4>
            <p style={{ margin: '0', fontSize: '12px', color: '#6B7280' }}>Feel the texture of your shirt or desk.</p>
          </div>
          <div style={{ padding: '12px', borderLeft: '3px solid #D4F1E4', background: 'rgba(43,45,66,0.02)', borderRadius: '0 12px 12px 0' }}>
            <span style={{ fontSize: '18px', fontWeight: '700', color: '#D4F1E4' }}>3</span>
            <h4 style={{ margin: '2px 0', fontSize: '14px', fontWeight: '600' }}>Things you can hear</h4>
            <p style={{ margin: '0', fontSize: '12px', color: '#6B7280' }}>Listen for distant traffic or bird chirps.</p>
          </div>
          <div style={{ padding: '12px', borderLeft: '3px solid #FFE5A3', background: 'rgba(43,45,66,0.02)', borderRadius: '0 12px 12px 0' }}>
            <span style={{ fontSize: '18px', fontWeight: '700', color: '#FFE5A3' }}>2</span>
            <h4 style={{ margin: '2px 0', fontSize: '14px', fontWeight: '600' }}>Things you can smell</h4>
            <p style={{ margin: '0', fontSize: '12px', color: '#6B7280' }}>Detect a scent of coffee or clean air.</p>
          </div>
          <div style={{ padding: '12px', borderLeft: '3px solid #E8E0F0', background: 'rgba(43,45,66,0.02)', borderRadius: '0 12px 12px 0' }}>
            <span style={{ fontSize: '18px', fontWeight: '700', color: '#E8E0F0' }}>1</span>
            <h4 style={{ margin: '2px 0', fontSize: '14px', fontWeight: '600' }}>Thing you can taste</h4>
            <p style={{ margin: '0', fontSize: '12px', color: '#6B7280' }}>Notice any lingering flavor or drink water.</p>
          </div>
        </div>
      </div>

      <style>{`
        @keyframes wave {
          0% { height: 4px; }
          100% { height: 24px; }
        }
      `}</style>
    </div>
  );
};

export default Activities;

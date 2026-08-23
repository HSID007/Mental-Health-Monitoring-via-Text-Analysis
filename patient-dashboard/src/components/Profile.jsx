import React, { useState } from 'react';
import { 
  Trophy, 
  Flame, 
  Heart, 
  Edit3, 
  Compass, 
  Check, 
  ChevronRight, 
  User, 
  Lock, 
  Download 
} from 'lucide-react';

const Profile = ({ 
  userName = "Sarah", 
  wellnessScore = 75,
  mindfulnessProgress = 80,
  sleepProgress = 60,
  moodProgress = 90,
  streakCount = 24
}) => {
  
  // Weekly Goal Mock States (Monday to Sunday)
  const weekDays = ['M', 'T', 'W', 'T', 'F', 'S', 'S'];
  const dailyMeditationRecord = [true, true, true, true, true, true, false]; // MTWTFSS
  const sleepBefore11Record = [true, true, false, true, true, false, false];
  const gratitudeRecord = [true, true, true, true, true, true, true];

  const badges = [
    { name: 'First Steps', emoji: '🌸', color: '#E8E0F0' },
    { name: '7 Day Streak', emoji: '🧘', color: '#D0E8FF' },
    { name: '10 Sessions', emoji: '⭐', color: '#FFE5A3' },
    { name: 'Stress Less', emoji: '💚', color: '#D4F1E4' },
    { name: '30 Day Path', emoji: '🏔️', color: '#F9C7C7' }
  ];

  const circumference = 314;
  const strokeOffset = circumference - (circumference * wellnessScore) / 100;

  return (
    <div className="flex flex-col gap-6" style={{ padding: '24px', boxSizing: 'border-box', maxWidth: '900px', margin: '0 auto' }}>
      
      {/* 1. Header Profile Info Card */}
      <div className="glass-card p-6 relative" style={{ padding: '24px', borderRadius: '24px', position: 'relative' }}>
        <button 
          style={{
            position: 'absolute',
            top: '20px',
            right: '20px',
            border: 'none',
            background: 'rgba(43,45,66,0.05)',
            borderRadius: '50%',
            width: '36px',
            height: '36px',
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'center',
            cursor: 'pointer'
          }}
          className="hover:scale-105"
        >
          <Edit3 size={16} />
        </button>

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '20px', alignItems: 'center' }}>
          {/* Glowing Avatar */}
          <div style={{
            width: '90px',
            height: '90px',
            borderRadius: '50%',
            background: 'linear-gradient(135deg, #a7f3d0 0%, #818cf8 100%)',
            padding: '4px',
            boxShadow: '0 0 20px rgba(129, 140, 248, 0.4)'
          }}>
            <div style={{
              width: '100%',
              height: '100%',
              borderRadius: '50%',
              background: '#FDFBF7',
              backgroundImage: 'url("https://images.unsplash.com/photo-1544005313-94ddf0286df2?q=80&w=200&auto=format&fit=crop")',
              backgroundSize: 'cover',
              backgroundPosition: 'center'
            }} />
          </div>

          <div>
            <h2 style={{ margin: '0', fontSize: '22px', fontWeight: '700', color: 'inherit' }}>
              {userName} <span style={{ fontSize: '16px' }}>👑</span>
            </h2>
            <span style={{ fontSize: '13px', color: '#818cf8', fontWeight: '600', display: 'block', marginTop: '2px' }}>
              Mindful Explorer
            </span>
            <p style={{ margin: '8px 0 0 0', fontSize: '13px', color: '#6B7280', maxWidth: '380px', lineHeight: '1.4' }}>
              On a journey to better mental well-being and self-discovery.
            </p>
          </div>
        </div>

        {/* Quick Stats Grid Row */}
        <div 
          style={{ 
            display: 'grid', 
            gridTemplateColumns: 'repeat(3, 1fr)', 
            gap: '12px', 
            marginTop: '24px',
            borderTop: '1px solid rgba(43,45,66,0.05)',
            paddingTop: '20px'
          }}
        >
          {/* Stat 1 */}
          <div style={{ textAlign: 'center', background: 'rgba(232, 224, 240, 0.25)', padding: '12px', borderRadius: '16px' }}>
            <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '6px', marginBottom: '4px' }}>
              <Compass size={16} style={{ color: '#818cf8' }} fill="#e8e0f0" />
              <span style={{ fontSize: '18px', fontWeight: '700' }}>{87 + streakCount}</span>
            </div>
            <span style={{ fontSize: '11px', color: '#6B7280', fontWeight: '500' }}>Sessions</span>
          </div>
          {/* Stat 2 */}
          <div style={{ textAlign: 'center', background: 'rgba(208, 232, 255, 0.25)', padding: '12px', borderRadius: '16px' }}>
            <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '6px', marginBottom: '4px' }}>
              <Flame size={16} style={{ color: '#60a5fa' }} fill="#d0e8ff" />
              <span style={{ fontSize: '18px', fontWeight: '700' }}>{streakCount}</span>
            </div>
            <span style={{ fontSize: '11px', color: '#6B7280', fontWeight: '500' }}>Day Streak</span>
          </div>
          {/* Stat 3 */}
          <div style={{ textAlign: 'center', background: 'rgba(249, 199, 199, 0.25)', padding: '12px', borderRadius: '16px' }}>
            <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '6px', marginBottom: '4px' }}>
              <Heart size={16} style={{ color: '#f43f5e' }} fill="#fecdd3" />
              <span style={{ fontSize: '18px', fontWeight: '700' }}>{1250 + streakCount * 10}</span>
            </div>
            <span style={{ fontSize: '11px', color: '#6B7280', fontWeight: '500' }}>Mindful Points</span>
          </div>
        </div>
      </div>

      {/* 2. Achievements badges list */}
      <div className="glass-card p-6" style={{ padding: '24px', borderRadius: '24px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
          <h3 style={{ margin: '0', fontSize: '16px', fontWeight: '600' }}>Achievements</h3>
          <button style={{ border: 'none', background: 'transparent', color: '#818cf8', fontSize: '12px', fontWeight: '600', cursor: 'pointer' }}>View All</button>
        </div>

        <div style={{ display: 'flex', gap: '16px', overflowX: 'auto', paddingBottom: '8px', justifyContent: 'space-between' }}>
          {badges.map((badge, idx) => (
            <div key={idx} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', minWidth: '70px', gap: '6px' }}>
              <div 
                style={{
                  width: '50px',
                  height: '50px',
                  borderRadius: '16px',
                  background: badge.color,
                  display: 'flex',
                  justifyContent: 'center',
                  alignItems: 'center',
                  fontSize: '22px',
                  boxShadow: '0 4px 10px rgba(0,0,0,0.05)'
                }}
              >
                {badge.emoji}
              </div>
              <span style={{ fontSize: '11px', fontWeight: '600', textAlign: 'center', color: '#4B5563' }}>{badge.name}</span>
            </div>
          ))}
        </div>
      </div>

      {/* 3. Progress layout (split circle and bars) */}
      <div className="glass-card p-6" style={{ padding: '24px', borderRadius: '24px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
          <h3 style={{ margin: '0', fontSize: '16px', fontWeight: '600' }}>Your Progress</h3>
          <span style={{ fontSize: '12px', color: '#818cf8', fontWeight: '600', cursor: 'pointer' }}>This Month ▾</span>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '24px', alignItems: 'center' }}>
          {/* Circular Score display */}
          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justify: 'center' }}>
            <div style={{ position: 'relative', width: '130px', height: '130px', display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
              <svg width="130" height="130" viewBox="0 0 130 130" style={{ transform: 'rotate(-90deg)' }}>
                <circle cx="65" cy="65" r="50" stroke="rgba(43,45,66,0.05)" strokeWidth="10" fill="transparent" />
                <circle 
                  cx="65" 
                  cy="65" 
                  r="50" 
                  stroke="#818cf8" 
                  strokeWidth="10" 
                  fill="transparent" 
                  strokeDasharray={circumference} 
                  strokeDashoffset={strokeOffset} 
                  strokeLinecap="round" 
                  style={{ transition: 'stroke-dashoffset 0.5s ease' }}
                />
              </svg>
              <div style={{ position: 'absolute', display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
                <span style={{ fontSize: '26px', fontWeight: '700' }}>{wellnessScore}%</span>
                <span style={{ fontSize: '10px', color: '#888', fontWeight: '500' }}>Wellness Score</span>
              </div>
            </div>
            <span style={{ fontSize: '11px', color: '#888', marginTop: '8px' }}>Wellness Index</span>
          </div>

          {/* Linear progress bars */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
            <span style={{ fontSize: '13px', color: '#6B7280', fontWeight: '500', marginBottom: '4px' }}>
              Great progress! You're building meaningful habits.
            </span>
            
            {/* Bar 1 */}
            <div>
              <div style={{ display: 'flex', justify: 'space-between', fontSize: '12px', fontWeight: '600', marginBottom: '4px' }}>
                <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>🔮 Mindfulness</span>
                <span>{mindfulnessProgress}%</span>
              </div>
              <div style={{ height: '8px', background: 'rgba(43,45,66,0.05)', borderRadius: '4px', overflow: 'hidden' }}>
                <div style={{ width: `${mindfulnessProgress}%`, height: '100%', background: '#818cf8', borderRadius: '4px', transition: 'width 0.5s ease' }} />
              </div>
            </div>

            {/* Bar 2 */}
            <div>
              <div style={{ display: 'flex', justify: 'space-between', fontSize: '12px', fontWeight: '600', marginBottom: '4px' }}>
                <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>🌙 Sleep Quality</span>
                <span>{sleepProgress}%</span>
              </div>
              <div style={{ height: '8px', background: 'rgba(43,45,66,0.05)', borderRadius: '4px', overflow: 'hidden' }}>
                <div style={{ width: `${sleepProgress}%`, height: '100%', background: '#60a5fa', borderRadius: '4px', transition: 'width 0.5s ease' }} />
              </div>
            </div>

            {/* Bar 3 */}
            <div>
              <div style={{ display: 'flex', justify: 'space-between', fontSize: '12px', fontWeight: '600', marginBottom: '4px' }}>
                <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>🌸 Mood Tracking</span>
                <span>{moodProgress}%</span>
              </div>
              <div style={{ height: '8px', background: 'rgba(43,45,66,0.05)', borderRadius: '4px', overflow: 'hidden' }}>
                <div style={{ width: `${moodProgress}%`, height: '100%', background: '#f43f5e', borderRadius: '4px', transition: 'width 0.5s ease' }} />
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* 4. Weekly Goals checkers */}
      <div>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '14px' }}>
          <h3 style={{ margin: '0', fontSize: '16px', fontWeight: '600' }}>Goals</h3>
          <button style={{ border: 'none', background: 'transparent', color: '#818cf8', fontSize: '12px', fontWeight: '600', cursor: 'pointer' }}>Manage Goals</button>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '16px' }}>
          {/* Goal 1 */}
          <div className="glass-card p-4" style={{ padding: '16px', borderRadius: '20px' }}>
            <div style={{ display: 'flex', gap: '10px', alignItems: 'flex-start', marginBottom: '12px' }}>
              <div style={{ background: '#d1fae5', width: '24px', height: '24px', borderRadius: '50%', display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
                <Check size={14} style={{ color: '#10b981' }} />
              </div>
              <div>
                <h4 style={{ margin: '0', fontSize: '13.5px', fontWeight: '600' }}>Daily Meditation</h4>
                <span style={{ fontSize: '11px', color: '#888' }}>10 minutes a day</span>
              </div>
            </div>
            {/* Days bubble map */}
            <div style={{ display: 'flex', gap: '6px', justifyContent: 'space-between' }}>
              {weekDays.map((day, idx) => (
                <div 
                  key={idx} 
                  style={{
                    width: '24px',
                    height: '24px',
                    borderRadius: '50%',
                    background: dailyMeditationRecord[idx] ? '#818cf8' : 'rgba(43,45,66,0.05)',
                    color: dailyMeditationRecord[idx] ? '#fff' : '#888',
                    fontSize: '10px',
                    fontWeight: '700',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center'
                  }}
                >
                  {day}
                </div>
              ))}
            </div>
          </div>

          {/* Goal 2 */}
          <div className="glass-card p-4" style={{ padding: '16px', borderRadius: '20px' }}>
            <div style={{ display: 'flex', gap: '10px', alignItems: 'flex-start', marginBottom: '12px' }}>
              <div style={{ background: '#d1fae5', width: '24px', height: '24px', borderRadius: '50%', display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
                <Check size={14} style={{ color: '#10b981' }} />
              </div>
              <div>
                <h4 style={{ margin: '0', fontSize: '13.5px', fontWeight: '600' }}>Sleep Before 11PM</h4>
                <span style={{ fontSize: '11px', color: '#888' }}>Improve sleep quality</span>
              </div>
            </div>
            <div style={{ display: 'flex', gap: '6px', justifyContent: 'space-between' }}>
              {weekDays.map((day, idx) => (
                <div 
                  key={idx} 
                  style={{
                    width: '24px',
                    height: '24px',
                    borderRadius: '50%',
                    background: sleepBefore11Record[idx] ? '#60a5fa' : 'rgba(43,45,66,0.05)',
                    color: sleepBefore11Record[idx] ? '#fff' : '#888',
                    fontSize: '10px',
                    fontWeight: '700',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center'
                  }}
                >
                  {day}
                </div>
              ))}
            </div>
          </div>

          {/* Goal 3 */}
          <div className="glass-card p-4" style={{ padding: '16px', borderRadius: '20px' }}>
            <div style={{ display: 'flex', gap: '10px', alignItems: 'flex-start', marginBottom: '12px' }}>
              <div style={{ background: '#d1fae5', width: '24px', height: '24px', borderRadius: '50%', display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
                <Check size={14} style={{ color: '#10b981' }} />
              </div>
              <div>
                <h4 style={{ margin: '0', fontSize: '13.5px', fontWeight: '600' }}>Gratitude Journal</h4>
                <span style={{ fontSize: '11px', color: '#888' }}>Write daily gratitude</span>
              </div>
            </div>
            <div style={{ display: 'flex', gap: '6px', justifyContent: 'space-between' }}>
              {weekDays.map((day, idx) => (
                <div 
                  key={idx} 
                  style={{
                    width: '24px',
                    height: '24px',
                    borderRadius: '50%',
                    background: gratitudeRecord[idx] ? '#f43f5e' : 'rgba(43,45,66,0.05)',
                    color: gratitudeRecord[idx] ? '#fff' : '#888',
                    fontSize: '10px',
                    fontWeight: '700',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center'
                  }}
                >
                  {day}
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* 5. Settings navigation list */}
      <div className="glass-card p-4" style={{ padding: '8px 16px', borderRadius: '24px' }}>
        <div style={{ display: 'flex', flexDirection: 'column' }}>
          
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '14px 0', borderBottom: '1px solid rgba(43,45,66,0.05)' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
              <User size={16} style={{ color: '#6B7280' }} />
              <span style={{ fontSize: '14px', fontWeight: '500' }}>Account Settings</span>
            </div>
            <ChevronRight size={16} style={{ color: '#9CA3AF' }} />
          </div>

          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '14px 0', borderBottom: '1px solid rgba(43,45,66,0.05)' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
              <Lock size={16} style={{ color: '#6B7280' }} />
              <span style={{ fontSize: '14px', fontWeight: '500' }}>Privacy</span>
            </div>
            <ChevronRight size={16} style={{ color: '#9CA3AF' }} />
          </div>

          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '14px 0' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
              <Download size={16} style={{ color: '#6B7280' }} />
              <span style={{ fontSize: '14px', fontWeight: '500' }}>Export Data</span>
            </div>
            <ChevronRight size={16} style={{ color: '#9CA3AF' }} />
          </div>

        </div>
      </div>

    </div>
  );
};

export default Profile;

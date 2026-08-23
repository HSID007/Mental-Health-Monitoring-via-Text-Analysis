import React, { useState } from 'react';
import { 
  AreaChart, 
  Area, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer,
  BarChart,
  Bar,
  Legend
} from 'recharts';
import { Sparkles, Calendar } from 'lucide-react';

const mockMonthlyData = [
  { day: '1', mood: 7, sleep: 6, stress: 5 },
  { day: '2', mood: 8, sleep: 7, stress: 4 },
  { day: '3', mood: 6, sleep: 5, stress: 6 },
  { day: '4', mood: 8, sleep: 8, stress: 3 },
  { day: '5', mood: 9, sleep: 8, stress: 2 },
  { day: '6', mood: 7, sleep: 7, stress: 4 },
  { day: '7', mood: 8, sleep: 9, stress: 3 },
  { day: '8', mood: 9, sleep: 8, stress: 2 },
  { day: '9', mood: 8, sleep: 7, stress: 4 },
  { day: '10', mood: 7, sleep: 6, stress: 5 },
  { day: '11', mood: 6, sleep: 5, stress: 6 },
  { day: '12', mood: 8, sleep: 8, stress: 3 },
  { day: '13', mood: 9, sleep: 8, stress: 2 },
  { day: '14', mood: 8, sleep: 8, stress: 3 },
  { day: '15', mood: 8, sleep: 7, stress: 4 },
];

const MoodTracker = () => {
  const [selectedMonth, setSelectedMonth] = useState('July 2026');

  // Generate calendar days for heat map representation
  const calendarDays = Array.from({ length: 31 }, (_, i) => {
    const day = i + 1;
    // Mock color mapping: 0=normal/calm, 1=joyful, 2=anxious/stressed, 3=sad
    let type = 0;
    if ([3, 10, 17, 24].includes(day)) type = 2; // anxious
    else if ([5, 12, 19, 26].includes(day)) type = 3; // sad
    else if ([1, 2, 7, 8, 9, 14, 15, 21, 22, 29, 30].includes(day)) type = 1; // joyful
    return { day, type };
  });

  const getMoodColor = (type) => {
    switch(type) {
      case 1: return '#D4F1E4'; // mint/joyful
      case 2: return '#FFE5A3'; // yellow/anxious
      case 3: return '#D0E8FF'; // blue/sad
      default: return '#E8E0F0'; // lavender/calm
    }
  };

  const getMoodLabel = (type) => {
    switch(type) {
      case 1: return 'Joyful';
      case 2: return 'Anxious';
      case 3: return 'Sad';
      default: return 'Calm';
    }
  };

  return (
    <div className="flex flex-col gap-6" style={{ padding: '24px', boxSizing: 'border-box' }}>
      
      {/* Page Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <h1 style={{ fontSize: '28px', fontWeight: '700', margin: '0' }}>Mood & Well-being Tracker</h1>
          <p style={{ color: '#888', margin: '4px 0 0 0' }}>Explore historical correlations between your sleep patterns, stress, and mood scores.</p>
        </div>
        <select 
          value={selectedMonth} 
          onChange={(e) => setSelectedMonth(e.target.value)}
          style={{ padding: '8px 16px', borderRadius: '12px', border: '1px solid rgba(43,45,66,0.1)', background: '#FDFBF7' }}
        >
          <option>July 2026</option>
          <option>June 2026</option>
          <option>May 2026</option>
        </select>
      </div>

      {/* Main Grid: Calendar Heatmap and Monthly Curve */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '24px' }}>
        
        {/* Calendar View Card */}
        <div className="glass-card p-6" style={{ padding: '24px', borderRadius: '24px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '20px' }}>
            <Calendar size={20} />
            <h3 style={{ margin: '0', fontSize: '18px', fontWeight: '600' }}>{selectedMonth} Heatmap</h3>
          </div>
          
          {/* Day of Week headers */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(7, 1fr)', gap: '8px', textAlign: 'center', fontWeight: '600', fontSize: '12px', color: '#6B7280', marginBottom: '12px' }}>
            <span>S</span><span>M</span><span>T</span><span>W</span><span>T</span><span>F</span><span>S</span>
          </div>

          {/* Days Grid */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(7, 1fr)', gap: '8px' }}>
            {calendarDays.map((dayObj) => (
              <div 
                key={dayObj.day}
                style={{
                  height: '42px',
                  borderRadius: '10px',
                  backgroundColor: getMoodColor(dayObj.type),
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontWeight: '600',
                  fontSize: '13px',
                  color: '#2B2D42',
                  cursor: 'pointer',
                  position: 'relative'
                }}
                title={`Day ${dayObj.day}: ${getMoodLabel(dayObj.type)}`}
              >
                {dayObj.day}
              </div>
            ))}
          </div>

          {/* Color Legend */}
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '16px', marginTop: '24px', justifyContent: 'center' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '12px' }}>
              <span style={{ width: '12px', height: '12px', borderRadius: '4px', background: '#D4F1E4' }}></span>
              <span>Joyful</span>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '12px' }}>
              <span style={{ width: '12px', height: '12px', borderRadius: '4px', background: '#E8E0F0' }}></span>
              <span>Calm</span>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '12px' }}>
              <span style={{ width: '12px', height: '12px', borderRadius: '4px', background: '#FFE5A3' }}></span>
              <span>Anxious</span>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '12px' }}>
              <span style={{ width: '12px', height: '12px', borderRadius: '4px', background: '#D0E8FF' }}></span>
              <span>Sad</span>
            </div>
          </div>
        </div>

        {/* Monthly Curve Details */}
        <div className="glass-card p-6" style={{ padding: '24px', borderRadius: '24px' }}>
          <h3 style={{ margin: '0 0 20px 0', fontSize: '18px', fontWeight: '600' }}>Daily Mood vs Stress Levels</h3>
          <div style={{ width: '100%', height: '240px' }}>
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={mockMonthlyData}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="rgba(43,45,66,0.05)" />
                <XAxis dataKey="day" axisLine={false} tickLine={false} tick={{ fill: '#888', fontSize: 11 }} />
                <YAxis axisLine={false} tickLine={false} tick={{ fill: '#888', fontSize: 11 }} />
                <Tooltip 
                  contentStyle={{ 
                    borderRadius: '12px', 
                    border: '1px solid rgba(43,45,66,0.1)', 
                    background: '#FDFBF7', 
                    color: '#2B2D42',
                    fontSize: '12px'
                  }} 
                />
                <Area type="monotone" dataKey="mood" stroke="#818cf8" fillOpacity={0.1} fill="rgba(129, 140, 248, 0.2)" strokeWidth={3} name="Mood score" />
                <Area type="monotone" dataKey="stress" stroke="#f43f5e" fillOpacity={0.05} fill="rgba(244, 63, 94, 0.1)" strokeWidth={3} name="Stress score" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

      </div>

      {/* Sleep Quality vs Energy Level Correlations */}
      <div className="glass-card p-6" style={{ padding: '24px', borderRadius: '24px' }}>
        <h3 style={{ margin: '0 0 20px 0', fontSize: '18px', fontWeight: '600' }}>Sleep Quality vs Physical Energy Bar Comparison</h3>
        <div style={{ width: '100%', height: '200px' }}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={mockMonthlyData.slice(0, 7)}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="rgba(43,45,66,0.05)" />
              <XAxis dataKey="day" axisLine={false} tickLine={false} tick={{ fill: '#888', fontSize: 11 }} />
              <YAxis axisLine={false} tickLine={false} tick={{ fill: '#888', fontSize: 11 }} />
              <Tooltip 
                contentStyle={{ 
                  borderRadius: '12px', 
                  border: '1px solid rgba(43,45,66,0.1)', 
                  background: '#FDFBF7', 
                  color: '#2B2D42',
                  fontSize: '12px'
                }} 
              />
              <Legend verticalAlign="top" height={36} />
              <Bar dataKey="sleep" fill="#D0E8FF" radius={[4, 4, 0, 0]} name="Sleep quality (0-10)" />
              <Bar dataKey="mood" fill="#D4F1E4" radius={[4, 4, 0, 0]} name="Mood rating (0-10)" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

    </div>
  );
};

export default MoodTracker;

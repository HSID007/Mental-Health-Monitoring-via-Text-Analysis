import React, { useState } from 'react';
import { Sparkles, Heart } from 'lucide-react';

const CheckIn = ({ addCheckIn }) => {
  const [selectedMood, setSelectedMood] = useState('');
  const [sleepValue, setSleepValue] = useState(5);
  const [energyValue, setEnergyValue] = useState(5);
  const [stressValue, setStressValue] = useState(5);
  const [selectedTags, setSelectedTags] = useState([]);
  const [journalExcerpt, setJournalExcerpt] = useState('');
  const [submitted, setSubmitted] = useState(false);

  const moods = [
    { id: 'happy', emoji: '😊', label: 'Happy' },
    { id: 'stressed', emoji: '😰', label: 'Stressed' },
    { id: 'anxious', emoji: '🥺', label: 'Anxious' },
    { id: 'calm', emoji: '😌', label: 'Calm' },
    { id: 'sad', emoji: '😢', label: 'Sad' },
    { id: 'angry', emoji: '😡', label: 'Angry' },
  ];

  const tags = [
    'Work', 'Social', 'Family', 'Sleep', 'Health', 
    'School', 'Hobbies', 'Relationship', 'Finances', 'Weather'
  ];

  const handleTagToggle = (tag) => {
    if (selectedTags.includes(tag)) {
      setSelectedTags(selectedTags.filter(t => t !== tag));
    } else {
      setSelectedTags([...selectedTags, tag]);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (addCheckIn) {
      addCheckIn({
        mood: selectedMood || 'calm',
        sleep: sleepValue,
        energy: energyValue,
        stress: stressValue,
        tags: selectedTags,
        date: 'Today'
      });
    }
    setSubmitted(true);
    setTimeout(() => {
      // Clear forms
      setSelectedMood('');
      setSleepValue(5);
      setEnergyValue(5);
      setStressValue(5);
      setSelectedTags([]);
      setJournalExcerpt('');
      setSubmitted(false);
    }, 4000);
  };

  return (
    <div className="glass-card m-4 p-8 max-w-2xl mx-auto" style={{ padding: '32px', borderRadius: '24px', maxWidth: '650px', margin: '24px auto' }}>
      <h2 style={{ fontSize: '24px', fontWeight: '700', marginBottom: '8px' }}>Daily Well-being Check-in</h2>
      <p style={{ color: '#888', marginBottom: '32px' }}>Take a moment to reflect on your physical and emotional state today.</p>

      {submitted ? (
        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', padding: '40px 20px', textAlign: 'center' }}>
          <div className="gradient-bg-primary p-4 rounded-full" style={{ borderRadius: '50%', width: '60px', height: '60px', display: 'flex', justifyContent: 'center', alignItems: 'center', marginBottom: '20px' }}>
            <Heart size={32} style={{ color: '#2B2D42' }} fill="#2B2D42" />
          </div>
          <h3 style={{ fontSize: '20px', fontWeight: '600', margin: '0 0 10px 0' }}>Thank you for checking in!</h3>
          <p style={{ color: '#6B7280', margin: '0', maxWidth: '380px' }}>
            Your responses have been securely logged. Your clinician will see your aggregated wellness score on their dashboard.
          </p>
        </div>
      ) : (
        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
          
          {/* 1. Mood Select Grid */}
          <div>
            <h3 style={{ fontSize: '15px', fontWeight: '600', margin: '0 0 12px 0' }}>How are you feeling right now?</h3>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '12px' }}>
              {moods.map((mood) => (
                <button
                  type="button"
                  key={mood.id}
                  onClick={() => setSelectedMood(mood.id)}
                  style={{
                    padding: '16px',
                    borderRadius: '16px',
                    border: selectedMood === mood.id ? '2px solid #6366f1' : '1px solid rgba(43,45,66,0.1)',
                    background: selectedMood === mood.id ? 'rgba(208, 232, 255, 0.4)' : 'transparent',
                    cursor: 'pointer',
                    fontSize: '14px',
                    fontWeight: '500',
                    color: 'inherit',
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    gap: '6px',
                    transition: 'all 0.2s'
                  }}
                >
                  <span style={{ fontSize: '28px' }}>{mood.emoji}</span>
                  <span>{mood.label}</span>
                </button>
              ))}
            </div>
          </div>

          {/* 2. Sliders Section */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            
            {/* Sleep Slider */}
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '6px' }}>
                <span style={{ fontSize: '14px', fontWeight: '500' }}>Sleep Quality</span>
                <span style={{ fontSize: '14px', fontWeight: '600' }}>{sleepValue}/10</span>
              </div>
              <input 
                type="range" 
                min="1" 
                max="10" 
                value={sleepValue} 
                onChange={(e) => setSleepValue(parseInt(e.target.value))}
                style={{ width: '100%', cursor: 'pointer' }}
              />
            </div>

            {/* Energy Slider */}
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '6px' }}>
                <span style={{ fontSize: '14px', fontWeight: '500' }}>Physical Energy</span>
                <span style={{ fontSize: '14px', fontWeight: '600' }}>{energyValue}/10</span>
              </div>
              <input 
                type="range" 
                min="1" 
                max="10" 
                value={energyValue} 
                onChange={(e) => setEnergyValue(parseInt(e.target.value))}
                style={{ width: '100%', cursor: 'pointer' }}
              />
            </div>

            {/* Stress Slider */}
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '6px' }}>
                <span style={{ fontSize: '14px', fontWeight: '500' }}>Mental Stress</span>
                <span style={{ fontSize: '14px', fontWeight: '600' }}>{stressValue}/10</span>
              </div>
              <input 
                type="range" 
                min="1" 
                max="10" 
                value={stressValue} 
                onChange={(e) => setStressValue(parseInt(e.target.value))}
                style={{ width: '100%', cursor: 'pointer' }}
              />
            </div>

          </div>

          {/* 3. Tags Selector */}
          <div>
            <h3 style={{ fontSize: '15px', fontWeight: '600', margin: '0 0 12px 0' }}>What is impacting your day?</h3>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
              {tags.map((tag) => {
                const isSelected = selectedTags.includes(tag);
                return (
                  <button
                    type="button"
                    key={tag}
                    onClick={() => handleTagToggle(tag)}
                    style={{
                      padding: '8px 16px',
                      borderRadius: '999px',
                      border: isSelected ? '1px solid #10b981' : '1px solid #c7cdd1',
                      background: isSelected ? '#D4F1E4' : 'transparent',
                      color: '#2B2D42',
                      fontSize: '13px',
                      fontWeight: '500',
                      cursor: 'pointer',
                      transition: 'transform 0.15s ease, background-color 0.2s',
                    }}
                    className="hover:scale-105"
                  >
                    {tag}
                  </button>
                );
              })}
            </div>
          </div>

          {/* 4. Optional Text Box */}
          <div>
            <h3 style={{ fontSize: '15px', fontWeight: '600', margin: '0 0 8px 0' }}>Any brief thoughts to add?</h3>
            <textarea
              rows="3"
              value={journalExcerpt}
              onChange={(e) => setJournalExcerpt(e.target.value)}
              placeholder="e.g. Just feeling a bit tired after a long shift but generally calm..."
              style={{
                width: '100%',
                padding: '12px',
                borderRadius: '12px',
                border: '1px solid rgba(43,45,66,0.1)',
                background: 'rgba(253,251,247,0.5)',
                fontFamily: 'inherit',
                fontSize: '14px',
                boxSizing: 'border-box'
              }}
            />
          </div>

          {/* Submit Button */}
          <button 
            type="submit" 
            className="pill-button pill-button-primary w-full"
            style={{ width: '100%', display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '8px' }}
          >
            <Sparkles size={18} />
            Submit Daily Check-in
          </button>
          
        </form>
      )}
    </div>
  );
};

export default CheckIn;

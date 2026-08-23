import React, { useState } from 'react';
import { 
  Sparkles, 
  Mic, 
  MicOff, 
  BookOpen, 
  Trash2 
} from 'lucide-react';

const mockPastEntries = [
  {
    id: 1,
    date: 'July 25, 2026',
    excerpt: 'Had a wonderful stroll around the block today. The garden flowers are in full bloom. I feel connected to nature.',
    sentiment: 'Positive',
    theme: 'Normal'
  },
  {
    id: 2,
    date: 'July 22, 2026',
    excerpt: 'Feeling slightly overwhelmed by the work stack. My chest felt a bit tight this morning. Practiced deep breathing.',
    sentiment: 'Negative',
    theme: 'Anxiety'
  }
];

const Journal = ({ entries, setEntries }) => {
  const [inputText, setInputText] = useState('');
  const [isRecording, setIsRecording] = useState(false);
  const [aiInsight, setAiInsight] = useState(null);
  const [analyzing, setAnalyzing] = useState(false);

  // Example Prompt Chips from Design Specifications
  const promptChips = [
    "I feel overwhelmed",
    "Work is draining",
    "Grateful for today",
    "Looking for peace",
    "Tired but hopeful"
  ];

  const handleVoiceInputToggle = () => {
    setIsRecording(!isRecording);
    if (!isRecording) {
      setTimeout(() => {
        setInputText(prev => prev + (prev ? " " : "") + "I am trying to focus on my breathing today. It has been a busy morning but I feel peaceful.");
        setIsRecording(false);
      }, 3000);
    }
  };

  const handlePromptClick = (prompt) => {
    setInputText(prev => prev + (prev ? " " : "") + prompt + " because...");
  };

  const handleSaveEntry = (e) => {
    e.preventDefault();
    if (!inputText.trim()) return;

    setAnalyzing(true);
    
    // Call the live FastAPI model server
    fetch('http://localhost:8000/predict', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ text: inputText }),
    })
    .then(res => {
      if (!res.ok) throw new Error('API server returned error');
      return res.json();
    })
    .then(data => {
      const newEntry = {
        id: Date.now(),
        date: new Date().toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' }),
        excerpt: inputText,
        sentiment: data.sentiment,
        theme: data.prediction
      };

      setEntries([newEntry, ...entries]);
      setAiInsight({
        sentiment: data.sentiment,
        theme: data.prediction,
        advice: data.recommendation,
        text: inputText
      });
      setInputText('');
      setAnalyzing(false);
    })
    .catch(err => {
      console.warn("Backend API not reachable. Using fallback heuristic simulation...", err);
      
      // Fallback heuristics if API server is not running
      setTimeout(() => {
        let sentiment = 'Neutral';
        let theme = 'Normal';
        let advice = 'Your writing displays balance. Continue prioritizing self-care and brief mindfulness breaks throughout your week.';

        const lowercaseText = inputText.toLowerCase();
        if (lowercaseText.includes('happy') || lowercaseText.includes('good') || lowercaseText.includes('peaceful') || lowercaseText.includes('wonderful') || lowercaseText.includes('grateful')) {
          sentiment = 'Positive';
          theme = 'Normal';
          advice = 'Excellent alignment! Take note of what made you feel good today and try to incorporate it into your routine.';
        } else if (lowercaseText.includes('anxious') || lowercaseText.includes('worry') || lowercaseText.includes('stressed') || lowercaseText.includes('overwhelmed') || lowercaseText.includes('draining')) {
          sentiment = 'Negative';
          theme = 'Anxiety';
          advice = 'It is completely okay to feel anxious. Try our Box Breathing exercise under the Activities tab to regulate your breathing.';
        } else if (lowercaseText.includes('sad') || lowercaseText.includes('lonely') || lowercaseText.includes('empty') || lowercaseText.includes('tired')) {
          sentiment = 'Negative';
          theme = 'Depression';
          advice = 'Be gentle with yourself today. Consider reaching out to a close friend or taking a quiet, warm bath this evening.';
        }

        const newEntry = {
          id: Date.now(),
          date: new Date().toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' }),
          excerpt: inputText,
          sentiment,
          theme
        };

        setEntries([newEntry, ...entries]);
        setAiInsight({
          sentiment,
          theme,
          advice,
          text: inputText
        });
        setInputText('');
        setAnalyzing(false);
      }, 1500);
    });
  };

  const handleDelete = (id) => {
    setEntries(entries.filter(e => e.id !== id));
  };

  return (
    <div className="flex flex-col gap-6" style={{ padding: '24px', boxSizing: 'border-box' }}>
      
      {/* Header */}
      <div>
        <h1 style={{ fontSize: '28px', fontWeight: '700', margin: '0' }}>Expressive Journaling</h1>
        <p style={{ color: '#888', margin: '4px 0 0 0' }}>Write or dictate your thoughts. Our AI companion provides supportive feedback guides.</p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '24px' }}>
        
        {/* Write Section */}
        <div className="glass-card p-6" style={{ padding: '24px', borderRadius: '24px', position: 'relative' }}>
          <h3 style={{ margin: '0 0 12px 0', fontSize: '18px', fontWeight: '600' }}>New Journal Entry</h3>
          
          {/* Example Prompt Chips Container */}
          <div style={{ marginBottom: '16px' }}>
            <span style={{ fontSize: '11px', textTransform: 'uppercase', color: '#888', fontWeight: '600', display: 'block', marginBottom: '8px' }}>
              Inspiration Prompts
            </span>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
              {promptChips.map((prompt, idx) => (
                <button
                  type="button"
                  key={idx}
                  onClick={() => handlePromptClick(prompt)}
                  style={{
                    padding: '6px 12px',
                    borderRadius: '999px',
                    border: '1px solid #c7cdd1',
                    background: '#E8E0F0',
                    color: '#2B2D42',
                    fontSize: '12px',
                    fontWeight: '500',
                    cursor: 'pointer',
                    transition: 'transform 0.15s ease, background-color 0.2s',
                  }}
                  className="hover:scale-105"
                  title="Click to insert this prompt"
                >
                  {prompt}
                </button>
              ))}
            </div>
          </div>

          <form onSubmit={handleSaveEntry} style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            <div style={{ position: 'relative' }}>
              <textarea
                rows="8"
                value={inputText}
                onChange={(e) => setInputText(e.target.value)}
                placeholder="Share what is on your mind today... How was your day? What are you feeling?"
                style={{
                  width: '100%',
                  padding: '16px',
                  paddingRight: '50px',
                  borderRadius: '16px',
                  border: '1px solid rgba(43,45,66,0.1)',
                  background: 'rgba(253,251,247,0.6)',
                  fontFamily: 'inherit',
                  fontSize: '14px',
                  lineHeight: '1.6',
                  boxSizing: 'border-box'
                }}
              />
              
              {/* Voice dictation button */}
              <button
                type="button"
                onClick={handleVoiceInputToggle}
                style={{
                  position: 'absolute',
                  right: '16px',
                  bottom: '20px',
                  background: isRecording ? '#f43f5e' : 'linear-gradient(135deg, #D0E8FF 0%, #E8E0F0 100%)',
                  border: 'none',
                  borderRadius: '50%',
                  width: '36px',
                  height: '36px',
                  display: 'flex',
                  justifyContent: 'center',
                  alignItems: 'center',
                  cursor: 'pointer',
                  color: isRecording ? '#fff' : '#2B2D42',
                  boxShadow: '0 4px 10px rgba(0,0,0,0.1)',
                  transition: 'all 0.3s'
                }}
                title={isRecording ? "Listening... Click to stop" : "Use Voice Dictation"}
              >
                {isRecording ? <MicOff size={16} /> : <Mic size={16} />}
              </button>
            </div>

            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span style={{ fontSize: '12px', color: '#888' }}>
                Characters: {inputText.length}
              </span>
              <button
                type="submit"
                disabled={analyzing || !inputText.trim()}
                className="pill-button pill-button-primary"
                style={{ opacity: (!inputText.trim() || analyzing) ? 0.6 : 1 }}
              >
                {analyzing ? 'Analyzing sentiments...' : 'Save & Get Feedback'}
              </button>
            </div>
          </form>
        </div>

        {/* AI Insight Card (Right Side) */}
        <div>
          {aiInsight ? (
            <div className="glass-card p-6" style={{ padding: '24px', borderRadius: '24px', borderLeft: '5px solid #818cf8', background: '#fff' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '16px' }}>
                <Sparkles size={20} style={{ color: '#818cf8' }} />
                <h3 style={{ margin: '0', fontSize: '18px', fontWeight: '600' }}>AI Support Insights</h3>
              </div>
              
              <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
                <div>
                  <span style={{ fontSize: '11px', textTransform: 'uppercase', color: '#888', fontWeight: '600' }}>Primary Sentiment Tone</span>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginTop: '4px' }}>
                    <span 
                      style={{ 
                        padding: '4px 12px', 
                        borderRadius: '99px', 
                        fontSize: '13px', 
                        fontWeight: '600',
                        background: aiInsight.sentiment === 'Positive' ? '#D4F1E4' : '#D0E8FF',
                        color: '#2B2D42'
                      }}
                    >
                      {aiInsight.sentiment}
                    </span>
                    <span style={{ fontSize: '13px', color: '#6B7280' }}>Category: <strong>{aiInsight.theme}</strong></span>
                  </div>
                </div>

                <div style={{ borderTop: '1px solid rgba(43,45,66,0.05)', paddingTop: '12px' }}>
                  <span style={{ fontSize: '11px', textTransform: 'uppercase', color: '#888', fontWeight: '600' }}>Your Entry Summary</span>
                  <p style={{ margin: '4px 0 0 0', fontSize: '13.5px', color: '#4B5563', fontStyle: 'italic', lineHeight: '1.5' }}>
                    "{aiInsight.text.substring(0, 150)}..."
                  </p>
                </div>

                <div style={{ borderTop: '1px solid rgba(43,45,66,0.05)', paddingTop: '12px', background: 'rgba(232, 224, 240, 0.25)', padding: '12px', borderRadius: '12px' }}>
                  <span style={{ fontSize: '11px', textTransform: 'uppercase', color: '#888', fontWeight: '600' }}>Supportive Recommendations</span>
                  <p style={{ margin: '4px 0 0 0', fontSize: '13.5px', color: '#4B5563', lineHeight: '1.5' }}>
                    {aiInsight.advice}
                  </p>
                </div>
              </div>
            </div>
          ) : (
            <div className="glass-card p-6 flex flex-col items-center justify-center text-center" style={{ padding: '40px 24px', borderRadius: '24px', minHeight: '260px' }}>
              <BookOpen size={48} style={{ color: '#818cf8', opacity: 0.3, marginBottom: '16px' }} />
              <h3 style={{ margin: '0 0 8px 0', fontSize: '18px', fontWeight: '600' }}>Awaiting Entry</h3>
              <p style={{ color: '#888', fontSize: '13px', margin: '0', maxWidth: '280px' }}>
                Write and save a journal entry on the left to receive customized supportive feedback.
              </p>
            </div>
          )}
        </div>

      </div>

      {/* Past Entries Timeline */}
      <div className="glass-card p-6" style={{ padding: '24px', borderRadius: '24px' }}>
        <h3 style={{ margin: '0 0 16px 0', fontSize: '18px', fontWeight: '600' }}>Journal History</h3>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          {entries.map((entry) => (
            <div 
              key={entry.id} 
              style={{ 
                display: 'flex', 
                justifyContent: 'space-between', 
                alignItems: 'flex-start',
                borderBottom: '1px solid rgba(43,45,66,0.05)',
                paddingBottom: '16px'
              }}
            >
              <div style={{ flex: '1', paddingRight: '20px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '6px' }}>
                  <span style={{ fontSize: '13px', fontWeight: '600', color: '#6B7280' }}>{entry.date}</span>
                  <span style={{ fontSize: '11px', padding: '2px 8px', borderRadius: '99px', background: 'rgba(43,45,66,0.05)', fontWeight: '500' }}>
                    {entry.theme}
                  </span>
                </div>
                <p style={{ margin: '0', fontSize: '14px', color: '#4B5563', lineHeight: '1.5' }}>{entry.excerpt}</p>
              </div>
              <button
                onClick={() => handleDelete(entry.id)}
                style={{ border: 'none', background: 'transparent', cursor: 'pointer', color: '#9CA3AF', padding: '4px' }}
                className="hover:text-red-500 transition-colors"
                title="Delete Entry"
              >
                <Trash2 size={16} />
              </button>
            </div>
          ))}
        </div>
      </div>

    </div>
  );
};

export default Journal;

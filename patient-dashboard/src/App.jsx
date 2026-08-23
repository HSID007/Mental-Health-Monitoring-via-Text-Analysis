import React, { useState, useEffect } from 'react';
import Welcome from './components/Welcome';
import Sidebar from './components/Sidebar';
import Home from './components/Home';
import CheckIn from './components/CheckIn';
import MoodTracker from './components/MoodTracker';
import Journal from './components/Journal';
import Activities from './components/Activities';
import Profile from './components/Profile';
import Settings from './components/Settings';
import { Menu, Heart } from 'lucide-react';

function App() {
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [currentTab, setCurrentTab] = useState('home');
  const [darkMode, setDarkMode] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  // --- Unified Global States for Dashboard Sync ---
  const [journalEntries, setJournalEntries] = useState([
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
  ]);

  const [checkIns, setCheckIns] = useState([
    { mood: 'calm', sleep: 7, energy: 6, stress: 4, tags: ['Sleep', 'Health'], date: 'Today' }
  ]);

  const [mindfulnessStreak, setMindfulnessStreak] = useState(5); // Breathing cycles completed

  // Dynamic calculations based on patient inputs
  const [wellnessScore, setWellnessScore] = useState(75);
  const [mindfulnessProgress, setMindfulnessProgress] = useState(80);
  const [sleepProgress, setSleepProgress] = useState(60);
  const [moodProgress, setMoodProgress] = useState(90);

  useEffect(() => {
    // 1. Calculate Sleep Progress: Average sleep value * 10
    if (checkIns.length > 0) {
      const avgSleep = checkIns.reduce((acc, curr) => acc + curr.sleep, 0) / checkIns.length;
      setSleepProgress(Math.round(avgSleep * 10));
    }

    // 2. Calculate Mood Progress: Based on latest mood input
    if (checkIns.length > 0) {
      const latestMood = checkIns[0].mood;
      if (latestMood === 'happy') setMoodProgress(95);
      else if (latestMood === 'calm') setMoodProgress(90);
      else if (latestMood === 'stressed') setMoodProgress(55);
      else if (latestMood === 'anxious') setMoodProgress(50);
      else if (latestMood === 'sad') setMoodProgress(40);
      else if (latestMood === 'angry') setMoodProgress(30);
    }

    // 3. Calculate Mindfulness Progress: Increments with streak
    const baseMindfulness = 70 + (mindfulnessStreak * 2);
    setMindfulnessProgress(Math.min(baseMindfulness, 99));

    // 4. Calculate Overall Wellness Score
    // Formula: (SleepProgress + MoodProgress + MindfulnessProgress) / 3 adjusted by sentiment entries
    let rawScore = (sleepProgress + moodProgress + mindfulnessProgress) / 3;
    
    // Adjust by journal entry sentiments
    const positiveCount = journalEntries.filter(e => e.sentiment === 'Positive').length;
    const negativeCount = journalEntries.filter(e => e.sentiment === 'Negative').length;
    rawScore += (positiveCount * 3) - (negativeCount * 4);

    const finalScore = Math.max(10, Math.min(99, Math.round(rawScore)));
    setWellnessScore(finalScore);

  }, [journalEntries, checkIns, mindfulnessStreak, sleepProgress, moodProgress, mindfulnessProgress]);

  // Apply dark mode class to body tag
  useEffect(() => {
    if (darkMode) {
      document.body.classList.add('dark');
    } else {
      document.body.classList.remove('dark');
    }
  }, [darkMode]);

  const renderActiveTab = () => {
    switch (currentTab) {
      case 'home':
        return (
          <Home 
            setCurrentTab={setCurrentTab} 
            userName="Sarah" 
            wellnessScore={wellnessScore}
            sleepProgress={sleepProgress}
          />
        );
      case 'checkin':
        return (
          <CheckIn 
            addCheckIn={(newCheck) => setCheckIns([newCheck, ...checkIns])} 
          />
        );
      case 'tracker':
        return (
          <MoodTracker 
            checkIns={checkIns} 
            journalEntries={journalEntries}
          />
        );
      case 'journal':
        return (
          <Journal 
            entries={journalEntries}
            setEntries={setJournalEntries}
          />
        );
      case 'activities':
        return (
          <Activities 
            incrementStreak={() => setMindfulnessStreak(prev => prev + 1)}
            streakCount={mindfulnessStreak}
          />
        );
      case 'profile':
        return (
          <Profile 
            userName="Sarah" 
            wellnessScore={wellnessScore}
            mindfulnessProgress={mindfulnessProgress}
            sleepProgress={sleepProgress}
            moodProgress={moodProgress}
            streakCount={mindfulnessStreak}
          />
        );
      case 'settings':
        return <Settings darkMode={darkMode} setDarkMode={setDarkMode} />;
      default:
        return (
          <Home 
            setCurrentTab={setCurrentTab} 
            userName="Sarah" 
            wellnessScore={wellnessScore}
            sleepProgress={sleepProgress}
          />
        );
    }
  };

  // If not logged in, show the Welcome Landing page
  if (!isLoggedIn) {
    return <Welcome onLogin={() => setIsLoggedIn(true)} />;
  }

  return (
    <div className={`min-h-screen ${darkMode ? 'bg-[#1A1A24] text-white' : 'bg-[#FDFBF7] text-[#2B2D42]'}`} style={{ display: 'flex', minHeight: '100vh', flexDirection: 'column' }}>
      
      {/* Mobile Top Header */}
      <header className="md:hidden flex justify-between items-center p-4 bg-white/70 dark:bg-black/50 backdrop-blur-md border-b border-gray-200 dark:border-gray-800 z-30 sticky top-0"
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          padding: '12px 20px',
          borderBottom: '1px solid rgba(43,45,66,0.1)'
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <div className="gradient-bg-horizon p-1.5 rounded-full" style={{ borderRadius: '50%', width: '28px', height: '28px', display: 'flex', justify: 'center', alignItems: 'center' }}>
            <Heart size={14} fill="#2B2D42" style={{ color: '#2b2d42' }} />
          </div>
          <span style={{ fontFamily: 'Poppins', fontWeight: '700', fontSize: '16px' }}>Mentalysis</span>
        </div>
        <button 
          onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
          style={{ background: 'transparent', border: 'none', cursor: 'pointer', padding: '4px', color: 'inherit' }}
        >
          <Menu size={24} />
        </button>
      </header>

      {/* Main Layout Grid */}
      <div className="flex-1 flex" style={{ display: 'flex', flex: '1', position: 'relative' }}>
        
        {/* Sidebar Container */}
        <div 
          className={`${mobileMenuOpen ? 'flex' : 'hidden'} md:flex`} 
          style={{ 
            width: '280px',
            position: mobileMenuOpen ? 'fixed' : 'sticky',
            top: '0',
            left: '0',
            height: '100vh',
            zIndex: '40',
            backgroundColor: mobileMenuOpen ? (darkMode ? '#1A1A24' : '#FDFBF7') : 'transparent'
          }}
        >
          <Sidebar 
            currentTab={currentTab} 
            setCurrentTab={(tab) => {
              setCurrentTab(tab);
              setMobileMenuOpen(false);
            }} 
            darkMode={darkMode} 
            setDarkMode={setDarkMode} 
          />
        </div>

        {/* Content Box */}
        <main className="flex-1 overflow-y-auto" style={{ flex: '1', padding: '16px', maxWidth: '1200px', margin: '0 auto', width: '100%' }}>
          <div className="fade-in-content">
            {renderActiveTab()}
          </div>
        </main>

      </div>

      <style>{`
        .fade-in-content {
          animation: fadeIn 0.4s ease-out;
        }
        @keyframes fadeIn {
          from { opacity: 0; transform: translateY(8px); }
          to { opacity: 1; transform: translateY(0); }
        }
      `}</style>
    </div>
  );
}

export default App;

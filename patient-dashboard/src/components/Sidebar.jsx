import React from 'react';
import { 
  Heart, 
  Home as HomeIcon, 
  Calendar, 
  BookOpen, 
  Activity, 
  Smile, 
  User, 
  Settings as SettingsIcon,
  Bell,
  Sun,
  Moon
} from 'lucide-react';

const Sidebar = ({ currentTab, setCurrentTab, darkMode, setDarkMode }) => {
  const navItems = [
    { id: 'home', label: 'Home', icon: HomeIcon },
    { id: 'checkin', label: 'Daily Check-in', icon: Smile },
    { id: 'tracker', label: 'Mood Tracker', icon: Calendar },
    { id: 'journal', label: 'My Journal', icon: BookOpen },
    { id: 'activities', label: 'Mindfulness & Activities', icon: Activity },
    { id: 'profile', label: 'My Progress & Profile', icon: User },
    { id: 'settings', label: 'Settings', icon: SettingsIcon },
  ];

  return (
    <aside className="glass-card m-4 p-6 flex flex-col justify-between sticky top-4 h-[calc(100vh-2rem)] z-20 border-r"
      style={{
        borderRadius: '24px',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'space-between',
        height: '92vh',
        boxSizing: 'border-box'
      }}
    >
      <div>
        {/* Logo and Brand */}
        <div className="flex items-center gap-3 mb-8 px-2" style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '32px' }}>
          <div className="gradient-bg-horizon p-2.5 rounded-full flex items-center justify-center shadow-sm" 
            style={{ 
              borderRadius: '50%', 
              width: '42px', 
              height: '42px', 
              display: 'flex', 
              justifyContent: 'center', 
              alignItems: 'center' 
            }}
          >
            <Heart size={22} className="text-[#2B2D42]" style={{ color: '#2b2d42' }} fill="#2B2D42" />
          </div>
          <div className="hidden lg:block">
            <span className="font-logo font-bold text-xl tracking-tight" style={{ fontSize: '20px', fontWeight: '700', letterSpacing: '-0.5px' }}>
              Mentalysis
            </span>
            <p className="text-[10px] text-gray-500 m-0" style={{ fontSize: '10px', color: '#888', margin: '0' }}>
              Calm. Safe. Hopeful.
            </p>
          </div>
        </div>

        {/* Navigation List */}
        <nav className="flex flex-col gap-1.5" style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
          {navItems.map((item) => {
            const IconComponent = item.icon;
            const isActive = currentTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setCurrentTab(item.id)}
                className={`w-full flex items-center gap-3.5 px-4 py-3 rounded-xl font-medium text-sm transition-all duration-200 ${
                  isActive
                    ? 'gradient-bg-horizon shadow-sm text-[#2B2D42] scale-[1.02]'
                    : 'hover:bg-[#2B2D42]/5 dark:hover:bg-white/5 text-gray-600 dark:text-gray-400'
                }`}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '14px',
                  padding: '12px 16px',
                  borderRadius: '12px',
                  border: 'none',
                  fontSize: '14px',
                  fontWeight: isActive ? '600' : '500',
                  cursor: 'pointer',
                  textAlign: 'left',
                  background: isActive ? 'linear-gradient(135deg, #D0E8FF 0%, #E8E0F0 100%)' : 'transparent',
                  color: isActive ? '#2B2D42' : 'inherit',
                  width: '100%'
                }}
              >
                <IconComponent size={18} />
                <span className="hidden lg:inline">{item.label}</span>
              </button>
            );
          })}
        </nav>
      </div>

      {/* Bottom Controls (Dark Mode / Alerts) */}
      <div className="flex flex-col gap-3 pt-4 border-t border-gray-200 dark:border-gray-800" 
        style={{ 
          display: 'flex', 
          flexDirection: 'column', 
          gap: '12px', 
          borderTop: '1px solid rgba(43,45,66,0.1)', 
          paddingTop: '16px' 
        }}
      >
        <button
          onClick={() => setDarkMode(!darkMode)}
          className="w-full flex items-center gap-3.5 px-4 py-3 rounded-xl text-sm font-medium hover:bg-gray-100 dark:hover:bg-gray-800 transition-all"
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '14px',
            padding: '12px 16px',
            borderRadius: '12px',
            border: 'none',
            fontSize: '14px',
            fontWeight: '500',
            cursor: 'pointer',
            textAlign: 'left',
            background: 'transparent',
            color: 'inherit',
            width: '100%'
          }}
        >
          {darkMode ? <Sun size={18} /> : <Moon size={18} />}
          <span className="hidden lg:inline">{darkMode ? 'Light Theme' : 'Dark Theme'}</span>
        </button>
      </div>
    </aside>
  );
};

export default Sidebar;

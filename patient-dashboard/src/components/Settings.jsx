import React, { useState } from 'react';
import { 
  Bell, 
  Eye, 
  ShieldAlert, 
  User, 
  Settings as SettingsIcon,
  Sun,
  Moon
} from 'lucide-react';

const Settings = ({ darkMode, setDarkMode }) => {
  const [notifyDailyCheckin, setNotifyDailyCheckin] = useState(true);
  const [notifyMeditation, setNotifyMeditation] = useState(false);
  const [textSize, setTextSize] = useState('medium');
  const [shareDataWithClinician, setShareDataWithClinician] = useState(true);

  return (
    <div className="glass-card m-4 p-8 max-w-2xl mx-auto" style={{ padding: '32px', borderRadius: '24px', maxWidth: '650px', margin: '24px auto' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
        <SettingsIcon size={24} style={{ color: '#818cf8' }} />
        <h2 style={{ fontSize: '24px', fontWeight: '700', margin: '0' }}>Settings & Configurations</h2>
      </div>
      <p style={{ color: '#888', marginBottom: '32px' }}>Customize your well-being dashboard features and account configurations.</p>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '28px' }}>
        
        {/* Theme Settings */}
        <div>
          <h3 style={{ fontSize: '16px', fontWeight: '600', margin: '0 0 12px 0', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Sun size={18} /> Theme Mode
          </h3>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '16px' }}>
            {/* Light Mode Preview */}
            <div 
              onClick={() => setDarkMode(false)}
              style={{
                border: !darkMode ? '2px solid #6366f1' : '1px solid rgba(43,45,66,0.1)',
                background: '#FDFBF7',
                color: '#2B2D42',
                padding: '16px',
                borderRadius: '16px',
                cursor: 'pointer',
                textAlign: 'center',
                transition: 'all 0.2s'
              }}
            >
              <Sun size={20} style={{ margin: '0 auto 8px auto', display: 'block' }} />
              <span style={{ fontSize: '13px', fontWeight: '600' }}>Light Horizon</span>
            </div>

            {/* Dark Mode Preview */}
            <div 
              onClick={() => setDarkMode(true)}
              style={{
                border: darkMode ? '2px solid #6366f1' : '1px solid rgba(43,45,66,0.1)',
                background: '#1A1A24',
                color: '#FDFBF7',
                padding: '16px',
                borderRadius: '16px',
                cursor: 'pointer',
                textAlign: 'center',
                transition: 'all 0.2s'
              }}
            >
              <Moon size={20} style={{ margin: '0 auto 8px auto', display: 'block' }} />
              <span style={{ fontSize: '13px', fontWeight: '600' }}>Dark Navy</span>
            </div>
          </div>
        </div>

        {/* Notifications */}
        <div>
          <h3 style={{ fontSize: '16px', fontWeight: '600', margin: '0 0 12px 0', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Bell size={18} /> Notifications
          </h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
            <div style={{ display: 'flex', justify: 'space-between', alignItems: 'center' }}>
              <div>
                <h4 style={{ margin: '0', fontSize: '14px', fontWeight: '600' }}>Daily Check-in Reminder</h4>
                <p style={{ margin: '2px 0 0 0', fontSize: '12px', color: '#6B7280' }}>Notify me to log my mood at 9:00 AM</p>
              </div>
              <input 
                type="checkbox" 
                checked={notifyDailyCheckin} 
                onChange={(e) => setNotifyDailyCheckin(e.target.checked)}
                style={{ width: '18px', height: '18px', cursor: 'pointer' }}
              />
            </div>
            <div style={{ display: 'flex', justify: 'space-between', alignItems: 'center' }}>
              <div>
                <h4 style={{ margin: '0', fontSize: '14px', fontWeight: '600' }}>Meditation Tips</h4>
                <p style={{ margin: '2px 0 0 0', fontSize: '12px', color: '#6B7280' }}>Receive weekly breathing guidance notifications</p>
              </div>
              <input 
                type="checkbox" 
                checked={notifyMeditation} 
                onChange={(e) => setNotifyMeditation(e.target.checked)}
                style={{ width: '18px', height: '18px', cursor: 'pointer' }}
              />
            </div>
          </div>
        </div>

        {/* Accessibility */}
        <div>
          <h3 style={{ fontSize: '16px', fontWeight: '600', margin: '0 0 12px 0', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Eye size={18} /> Accessibility options
          </h3>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <h4 style={{ margin: '0', fontSize: '14px', fontWeight: '600' }}>Text Scale</h4>
              <p style={{ margin: '2px 0 0 0', fontSize: '12px', color: '#6B7280' }}>Increase readability text sizes</p>
            </div>
            <select
              value={textSize}
              onChange={(e) => setTextSize(e.target.value)}
              style={{
                padding: '6px 12px',
                borderRadius: '8px',
                border: '1px solid rgba(43,45,66,0.1)',
                background: '#FDFBF7',
                fontSize: '13px'
              }}
            >
              <option value="small">Small text</option>
              <option value="medium">Medium text</option>
              <option value="large">Large text</option>
            </select>
          </div>
        </div>

        {/* Privacy & Sharing */}
        <div>
          <h3 style={{ fontSize: '16px', fontWeight: '600', margin: '0 0 12px 0', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <ShieldAlert size={18} /> HIPAA Privacy & Sharing
          </h3>
          <div style={{ display: 'flex', justify: 'space-between', alignItems: 'center' }}>
            <div>
              <h4 style={{ margin: '0', fontSize: '14px', fontWeight: '600' }}>Share Insights with Clinician</h4>
              <p style={{ margin: '2px 0 0 0', fontSize: '12px', color: '#6B7280' }}>Permit Dr. Carter to view mood score averages</p>
            </div>
            <input 
              type="checkbox" 
              checked={shareDataWithClinician} 
              onChange={(e) => setShareDataWithClinician(e.target.checked)}
              style={{ width: '18px', height: '18px', cursor: 'pointer' }}
            />
          </div>
        </div>

      </div>
    </div>
  );
};

export default Settings;

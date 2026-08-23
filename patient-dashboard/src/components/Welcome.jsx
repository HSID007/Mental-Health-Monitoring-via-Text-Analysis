import React from 'react';

const Welcome = ({ onLogin }) => {
  return (
    <div 
      style={{
        backgroundImage: 'url("/welcome_bg.jpg")',
        backgroundSize: 'cover',
        backgroundPosition: 'center',
        backgroundRepeat: 'no-repeat',
        minHeight: '100vh',
        width: '100vw',
        position: 'fixed',
        top: 0,
        left: 0,
        zIndex: 50,
        boxSizing: 'border-box',
        fontFamily: "'Inter', sans-serif",
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'space-between',
        alignItems: 'center',
        textAlign: 'center',
        padding: '32px 24px',
      }}
    >
      {/* Semi-transparent overlay for text contrast */}
      <div 
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          width: '100%',
          height: '100%',
          backgroundColor: 'rgba(253, 251, 247, 0.15)',
          zIndex: 1
        }}
      />

      {/* Top Header/Tagline */}
      <div 
        style={{ 
          position: 'relative', 
          zIndex: 10, 
          paddingTop: '64px',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          textAlign: 'center',
          width: '100%'
        }}
      >
        <h1 
          style={{ 
            fontFamily: "'Poppins', sans-serif", 
            fontSize: '38px', 
            fontWeight: '700', 
            margin: '0', 
            color: '#2B2D42',
            lineHeight: '1.2'
          }}
        >
          Welcome to <br />
          <span style={{ color: '#818cf8' }}>Inner Peace</span>
        </h1>
        <p 
          style={{ 
            fontSize: '15px', 
            color: '#4B5563', 
            marginTop: '12px', 
            fontWeight: '500',
            maxWidth: '280px',
            lineHeight: '1.4',
            marginRight: 'auto',
            marginLeft: 'auto'
          }}
        >
          Your journey to mental well-being starts here
        </p>
      </div>

      {/* Interactive Controls Overlay Panel */}
      <div 
        style={{ 
          position: 'relative', 
          zIndex: 10,
          width: '100%',
          maxWidth: '380px',
          background: 'rgba(253, 251, 247, 0.65)',
          backdropFilter: 'blur(30px)',
          WebkitBackdropFilter: 'blur(30px)',
          borderRadius: '30px',
          border: '1px solid rgba(255, 255, 255, 0.5)',
          padding: '24px',
          boxSizing: 'border-box',
          boxShadow: '0 8px 32px rgba(43, 45, 66, 0.08)',
          marginBottom: '24px'
        }}
      >
        {/* Log In & Sign Up buttons row */}
        <div style={{ display: 'flex', gap: '12px', marginBottom: '16px' }}>
          <button
            onClick={onLogin}
            style={{
              flex: 1,
              padding: '12px',
              borderRadius: '16px',
              border: 'none',
              background: '#FDFBF7',
              color: '#2B2D42',
              fontWeight: '600',
              fontSize: '14px',
              cursor: 'pointer',
              boxShadow: '0 2px 8px rgba(0,0,0,0.05)',
              transition: 'transform 0.1s'
            }}
          >
            Log In
          </button>
          
          <button
            onClick={onLogin}
            style={{
              flex: 1,
              padding: '12px',
              borderRadius: '16px',
              border: 'none',
              background: 'linear-gradient(135deg, #D4F1E4 0%, #A7F3D0 100%)',
              color: '#155724',
              fontWeight: '600',
              fontSize: '14px',
              cursor: 'pointer',
              boxShadow: '0 2px 8px rgba(0,0,0,0.05)',
              transition: 'transform 0.1s'
            }}
          >
            Sign Up
          </button>
        </div>

        {/* Social Tunnels */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
          {/* Continue with Google */}
          <button
            onClick={onLogin}
            style={{
              width: '100%',
              padding: '11px 16px',
              borderRadius: '16px',
              border: '1px solid rgba(255, 255, 255, 0.4)',
              background: 'rgba(255, 255, 255, 0.5)',
              color: '#2B2D42',
              fontWeight: '500',
              fontSize: '13.5px',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '10px'
            }}
          >
            {/* Google SVG G-logo */}
            <svg width="16" height="16" viewBox="0 0 48 48">
              <path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/>
              <path fill="#4285F4" d="M46.5 24c0-1.61-.15-3.16-.42-4.69H24v8.89h12.66c-.55 2.92-2.2 5.39-4.69 7.05l7.3 5.66C43.5 35.84 46.5 30.34 46.5 24z"/>
              <path fill="#FBBC05" d="M10.54 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24s.92 7.54 2.56 10.78l7.98-6.19z"/>
              <path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.3-5.66c-2.03 1.36-4.63 2.17-8.59 2.17-6.26 0-11.57-4.22-13.46-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/>
            </svg>
            Continue with Google
          </button>

          {/* Continue with Apple */}
          <button
            onClick={onLogin}
            style={{
              width: '100%',
              padding: '11px 16px',
              borderRadius: '16px',
              border: '1px solid rgba(255, 255, 255, 0.4)',
              background: 'rgba(255, 255, 255, 0.5)',
              color: '#2B2D42',
              fontWeight: '500',
              fontSize: '13.5px',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '10px'
            }}
          >
            {/* Apple SVG Logo */}
            <svg width="15" height="15" viewBox="0 0 170 170" fill="currentColor">
              <path d="M150.37 130.25c-2.45 5.66-5.35 10.87-8.71 15.66-4.58 6.53-8.33 11.05-11.22 13.56-4.48 4.12-9.28 6.23-14.42 6.35-3.69 0-8.14-1.05-13.32-3.18-5.19-2.12-9.97-3.17-14.34-3.17-4.58 0-9.49 1.05-14.75 3.17-5.26 2.13-9.5 3.24-12.74 3.35-4.38.13-9.13-1.92-14.24-6.15-3.58-3.04-7.46-7.85-11.64-14.42-7.55-11.83-13.06-25.29-16.53-40.38-3.48-15.1-5.22-29.24-5.22-42.43 0-16.09 3.6-29.47 10.8-40.16 7.2-10.68 16.32-16.03 27.35-16.03 5.48 0 11.28 1.54 17.41 4.62 6.13 3.09 10.36 4.63 12.69 4.63 2.09 0 6.07-1.49 11.95-4.47 5.88-2.98 11.45-4.42 16.71-4.32 17.41 1.54 30.68 8.19 39.81 19.94-15.02 9.09-22.38 21.66-22.09 37.7 0.28 12.83 5.17 23.51 14.66 32.06 9.5 8.54 20.65 13.04 33.45 13.51-2.45 7.15-5.91 14.48-10.37 21.99zm-26.65-108.5c0-10.74 3.73-20.25 11.19-28.53 7.82-8.73 17.27-13.25 28.36-13.55 0.1 1.25 0.15 2.31 0.15 3.17 0 10.36-3.84 19.86-11.52 28.53-3.69 4.14-8.08 7.37-13.16 9.68-5.08 2.31-9.97 3.51-14.66 3.6-0.28-1.07-0.36-1.92-0.36-2.9z"/>
            </svg>
            Continue with Apple
          </button>

          {/* Continue as Guest */}
          <button
            onClick={onLogin}
            style={{
              width: '100%',
              padding: '11px 16px',
              borderRadius: '16px',
              border: '1px solid rgba(255, 255, 255, 0.4)',
              background: 'rgba(255, 255, 255, 0.5)',
              color: '#2B2D42',
              fontWeight: '500',
              fontSize: '13.5px',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '10px'
            }}
          >
            {/* User Icon */}
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
              <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
              <circle cx="12" cy="7" r="4"/>
            </svg>
            Continue as Guest
          </button>
        </div>
      </div>
    </div>
  );
};

export default Welcome;

import React from 'react';
import { useLocation } from '../LocationContext';
import { useAuth } from '../AuthContext';

function Navbar() {
  const { locations, currentLocation, setCurrentLocation } = useLocation();
  const { user, logout } = useAuth();

  return (
    <nav className="navbar">
      <div style={{ display: 'flex', alignItems: 'center', gap: '2rem' }}>
        <a href="/" className="nav-brand">
          HealthSchedule AI
        </a>
      </div>

      <div className="nav-links" style={{ display: 'flex', alignItems: 'center', gap: '1.5rem' }}>
        {user ? (
          <>
            <span style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
              Logged in as: <strong style={{ color: 'var(--text-main)' }}>{user.name || user.username}</strong> ({user.role})
            </span>
            <button 
              onClick={logout} 
              className="btn" 
              style={{ padding: '0.4rem 1rem', background: 'transparent', border: '1px solid var(--danger)', color: 'var(--danger)' }}
            >
              Logout
            </button>
          </>
        ) : (
          <span style={{ color: 'var(--text-muted)' }}>Sign in to access portals</span>
        )}
      </div>
    </nav>
  );
}

export default Navbar;

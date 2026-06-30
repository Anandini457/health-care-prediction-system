import React from 'react';
import { useNavigate } from 'react-router-dom';

function Home() {
  const navigate = useNavigate();

  return (
    <div className="hero">
      <h1>Smart Hospital Scheduling</h1>
      <p>
        Intelligent No-Show Risk Management tailored for Doctors, Patients, and Administrators.
      </p>
      <div style={{ display: 'flex', gap: '1rem', justifyContent: 'center', marginTop: '2rem' }}>
        <button className="btn" onClick={() => navigate('/doctor')} style={{padding: '1rem 2rem'}}>
          Doctor Portal
        </button>
        <button className="btn" onClick={() => navigate('/patient')} style={{padding: '1rem 2rem', background: 'transparent', border: '1px solid var(--primary)'}}>
          Patient Portal
        </button>
        <button className="btn" onClick={() => navigate('/admin')} style={{padding: '1rem 2rem', background: 'rgba(255,255,255,0.1)'}}>
          Admin Portal
        </button>
      </div>

      <div style={{marginTop: '4rem', display: 'flex', gap: '2rem', justifyContent: 'center', flexWrap: 'wrap'}}>
        <div className="glass-panel" style={{flex: '1', minWidth: '250px'}}>
          <h3 style={{color: 'var(--primary)', marginBottom: '1rem'}}>AI Predictions</h3>
          <p style={{color: 'var(--text-muted)', fontSize: '0.9rem'}}>Analyze patient history to calculate accurate no-show probabilities.</p>
        </div>
        <div className="glass-panel" style={{flex: '1', minWidth: '250px'}}>
          <h3 style={{color: 'var(--success)', marginBottom: '1rem'}}>Smart Scheduling</h3>
          <p style={{color: 'var(--text-muted)', fontSize: '0.9rem'}}>Automatically decide when to overbook, send reminders, or maintain slots.</p>
        </div>
      </div>
    </div>
  );
}

export default Home;

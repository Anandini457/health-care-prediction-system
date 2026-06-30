import React, { useState } from 'react';
import { useAuth } from '../AuthContext';
import { useNavigate } from 'react-router-dom';
import { LogIn, UserPlus, Shield, Activity, User, Mail, Lock, ChevronRight, Stethoscope } from 'lucide-react';
import '../styles/styles.css';

import { loginApi } from '../services/api';

const ROLES = ['admin', 'doctor', 'patient'];

const DEMO = [
  { id: 'admin', password: '123456', label: 'Admin', role: 'admin', color: '#6366F1' },
  { id: 'd1001', password: '123456', label: 'Doctor', role: 'doctor', color: '#10B981' },
  { id: 'p1001', password: '123456', label: 'Patient', role: 'patient', color: '#8B5CF6' },
];

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();

  const [tab, setTab] = useState('login');
  const [form, setForm] = useState({ email: '', password: '', name: '', role: 'patient' });
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [regSuccess, setRegSuccess] = useState(false);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setForm(f => ({ ...f, [name]: value }));
  };

  const handleLogin = async (e) => {
    if (e) e.preventDefault();
    setError('');
    setSubmitting(true);

    try {
      const res = await login(form.email, form.password);
      if (res.role === "admin") navigate("/admin");
      else if (res.role === "doctor") navigate("/doctor");
      else if (res.role === "patient") navigate("/patient");
    } catch (err) {
      setError(err.message || "Invalid credentials. Try demo logins below.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleRegister = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);

    try {
      const res = await fetch(`http://127.0.0.1:5000/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(form),
      });

      const d = await res.json();
      if (!res.ok || d.success === false) {
        throw new Error(d.message || 'Registration failed');
      }

      setRegSuccess(true);
      setTab('login');
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  const fillDemoAndLogin = async (cred) => {
    setForm({ email: cred.id, password: cred.password, role: cred.role, name: '' });
    setError('');
    setSubmitting(true);
    try {
      const res = await login(cred.id, cred.password);
      if (res.role === "admin") navigate("/admin");
      else if (res.role === "doctor") navigate("/doctor");
      else if (res.role === "patient") navigate("/patient");
    } catch (err) {
      setError("Demo login failed.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div style={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '1.5rem' }}>
      <div style={{ width: '100%', maxWidth: 460 }}>

        {/* BRAND */}
        <div style={{ textAlign: 'center', marginBottom: '2.5rem' }}>
          <div style={{ display: 'inline-flex', padding: '1.2rem', borderRadius: '24px', background: 'var(--primary-glow)', color: 'var(--primary)', marginBottom: '1.5rem', boxShadow: '0 8px 16px rgba(99, 102, 241, 0.2)' }}>
            <Activity size={40} />
          </div>
          <h1 style={{ fontSize: '2.4rem', fontWeight: 800, margin: 0, letterSpacing: '-0.02em', background: 'linear-gradient(135deg, #fff 0%, #6366F1 100%)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
            HealthSchedule AI
          </h1>
          <p style={{ color: 'var(--text-muted)', fontSize: '1rem', marginTop: '0.5rem' }}>Synchronized Clinical Prediction System</p>
        </div>

        <div className="glass-panel" style={{ padding: '2.5rem', border: '1px solid rgba(255,255,255,0.1)' }}>

          {/* TABS */}
          <div style={{ display: 'flex', marginBottom: '2.2rem', background: 'rgba(0,0,0,0.2)', padding: '0.4rem', borderRadius: '14px' }}>
            {['login', 'register'].map(t => (
              <button
                key={t}
                onClick={() => { setTab(t); setError(''); setRegSuccess(false); }}
                style={{
                  flex: 1, padding: '0.8rem', border: 'none', borderRadius: '10px',
                  background: tab === t ? '#1e293b' : 'transparent',
                  color: tab === t ? '#fff' : 'var(--text-muted)',
                  fontSize: '0.9rem', fontWeight: 700, cursor: 'pointer',
                  transition: 'all 0.2s', textTransform: 'uppercase', letterSpacing: '0.05em'
                }}
              >
                {t}
              </button>
            ))}
          </div>

          {regSuccess && (
            <div style={{ background: 'rgba(16, 185, 129, 0.1)', color: 'var(--success)', padding: '1rem', borderRadius: '12px', marginBottom: '1.5rem', fontSize: '0.9rem', textAlign: 'center', border: '1px solid rgba(16, 185, 129, 0.3)' }}>
              Registration successful! Please sign in.
            </div>
          )}

          {error && (
            <div style={{ background: 'rgba(239, 68, 68, 0.1)', color: 'var(--danger)', padding: '1rem', borderRadius: '12px', marginBottom: '1.5rem', fontSize: '0.85rem', display: 'flex', alignItems: 'center', gap: '0.7rem', border: '1px solid rgba(239, 68, 68, 0.3)' }}>
              <Shield size={18} /> {error}
            </div>
          )}

          {/* FORM */}
          <form onSubmit={tab === 'login' ? handleLogin : handleRegister} style={{ display: 'flex', flexDirection: 'column', gap: '1.4rem' }}>
            
            {tab === 'register' && (
              <div className="form-group">
                <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}><User size={14} /> Full Name</label>
                <input name="name" placeholder="John Doe" value={form.name} onChange={handleChange} required />
              </div>
            )}

            <div className="form-group">
              <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}><Mail size={14} /> Email / Identifier</label>
              <input name="email" placeholder="name@clinic.com" value={form.email} onChange={handleChange} required />
            </div>

            <div className="form-group">
              <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}><Lock size={14} /> Password</label>
              <input name="password" type="password" placeholder="••••••••" value={form.password} onChange={handleChange} required />
            </div>

            {tab === 'register' && (
              <div className="form-group">
                <label>Identify As</label>
                <select name="role" value={form.role} onChange={handleChange} style={{ background: 'rgba(15, 23, 42, 0.8)' }}>
                  {ROLES.map(r => <option key={r} value={r} style={{ background: '#1E293B' }}>{r.charAt(0).toUpperCase() + r.slice(1)}</option>)}
                </select>
              </div>
            )}

            <button type="submit" className="btn" style={{ padding: '1.1rem', marginTop: '0.5rem', width: '100%', justifyContent: 'center', fontSize: '1rem' }} disabled={submitting}>
              {submitting ? 'Processing Pulse...' : tab === 'login' ? 'Sign In' : 'Create Account'}
              {!submitting && <ChevronRight size={20} />}
            </button>
          </form>

          {/* DEMO LOGINS */}
          <div style={{ marginTop: '2.5rem', paddingTop: '1.5rem', borderTop: '1px solid rgba(255,255,255,0.06)' }}>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.8rem', textAlign: 'center', marginBottom: '0.5rem', fontWeight: 600, letterSpacing: '0.05em' }}>RAPID DEMO ACCESS</p>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.75rem', textAlign: 'center', marginBottom: '1.2rem' }}>Demo IDs: p1001 / d1001 / admin · Password: 123456</p>
            <div style={{ display: 'flex', gap: '0.75rem' }}>
              {DEMO.map(d => (
                <button
                  key={d.id}
                  onClick={() => fillDemoAndLogin(d)}
                  style={{
                    flex: 1, padding: '0.6rem', borderRadius: '10px', border: '1px solid rgba(255,255,255,0.05)',
                    background: 'rgba(255,255,255,0.03)', color: d.color, fontSize: '0.75rem', fontWeight: 800,
                    cursor: 'pointer', transition: 'all 0.2s', textTransform: 'uppercase'
                  }}
                  onMouseEnter={(e) => { e.currentTarget.style.background = `${d.color}15`; e.currentTarget.style.borderColor = d.color; }}
                  onMouseLeave={(e) => { e.currentTarget.style.background = 'rgba(255,255,255,0.03)'; e.currentTarget.style.borderColor = 'rgba(255,255,255,0.05)'; }}
                >
                  {d.label}
                </button>
              ))}
            </div>
          </div>

        </div>
      </div>
    </div>
  );
}
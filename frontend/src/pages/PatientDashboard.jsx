import React, { useEffect, useState } from 'react';
import { User, Calendar, Shield, Activity, Edit2, Save, X, RefreshCw } from 'lucide-react';
import { getPatientPortalData, getPatientAppointments } from '../services/api';
import { useAuth } from '../AuthContext';
import axios from 'axios';
import '../styles/styles.css';

const BASE = import.meta.env.VITE_API_URL || 'http://127.0.0.1:5000';
const RC   = { HIGH:'#EF4444', MEDIUM:'#F59E0B', LOW:'#10B981' };

export default function PatientDashboard() {
  const { user, logout } = useAuth();
  const [data, setData]       = useState(null);
  const [loading, setLoading] = useState(true);
  const [editing, setEditing] = useState(false);
  const [form, setForm]       = useState({});
  const [tab, setTab]         = useState('profile');
  const [apptForm, setApptForm] = useState({ department:'', date:'', time:'', doctor_name:'' });
  const [apptMsg, setApptMsg]   = useState('');
  const [appointments, setAppointments] = useState({ upcoming: [], history: [] });

  const fetchData = async () => {
    if (!user?.patient_id) { setLoading(false); return; }
    try {
      const [result, appts] = await Promise.all([
        getPatientPortalData(user.patient_id),
        getPatientAppointments(user.patient_id),
      ]);
      setData(result);
      setForm(result);
      setAppointments(appts);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchData(); }, [user]);

  const saveProfile = async () => {
    try {
      await axios.put(`${BASE}/patient-portal/${user.patient_id}`, form);
      setData(form);
      setEditing(false);
    } catch (err) {
      console.error(err);
    }
  };

  const bookAppointment = async (e) => {
    e.preventDefault();
    setApptMsg('Appointment booked successfully!');
    setApptForm({ department:'', date:'', time:'', doctor_name:'' });
    setTimeout(() => setApptMsg(''), 3000);
  };

  if (loading) return <div className="loading-screen"><div className="spinner"/><p>Loading Patient Portal...</p></div>;
  if (!data)   return <div className="loading-screen"><p style={{color:'var(--danger)'}}>Patient record not found.</p></div>;

  const rc = RC[data.risk_level] || '#94a3b8';

  return (
    <div className="fade-in" style={{ paddingBottom:'3rem' }}>

      <div style={{ display:'flex', justifyContent:'space-between', alignItems:'flex-start', marginBottom:'2rem' }}>
        <div>
          <h1 className="hero-text">Patient Portal</h1>
          <p style={{ color:'var(--text-muted)', marginTop:'0.3rem' }}>Logged in as: {user?.name} ({user?.role})</p>
        </div>
        <div style={{ display:'flex', gap:'0.75rem' }}>
          <button className="btn btn-outline" onClick={fetchData} style={{ background:'transparent', border:'1px solid var(--glass-border)', color:'var(--text-main)' }}>
            <RefreshCw size={16}/> Sync
          </button>
          <button className="btn" onClick={logout} style={{ background:'transparent', border:'1px solid var(--danger)', color:'var(--danger)', boxShadow:'none' }}>
            Logout
          </button>
        </div>
      </div>

      {/* Tabs */}
      <div style={{ display:'flex', gap:'0.5rem', marginBottom:'2rem', background:'rgba(0,0,0,0.2)', padding:'0.4rem', borderRadius:'12px', width:'fit-content' }}>
        {['profile','appointments','history'].map(t => (
          <button key={t} onClick={() => setTab(t)}
            style={{ padding:'0.6rem 1.2rem', borderRadius:'8px', border:'none', cursor:'pointer', fontWeight:700, fontSize:'0.85rem', textTransform:'capitalize',
              background: tab===t ? '#1e293b' : 'transparent', color: tab===t ? '#fff' : 'var(--text-muted)' }}>
            {t}
          </button>
        ))}
      </div>

      {/* Profile Tab */}
      {tab === 'profile' && (
        <div style={{ display:'grid', gridTemplateColumns:'1fr 2fr', gap:'1.5rem' }}>
          {/* Sidebar */}
          <div>
            <div className="glass-panel" style={{ padding:'2rem', textAlign:'center' }}>
              <div style={{ width:80, height:80, borderRadius:'50%', background:'var(--primary-glow)', color:'var(--primary)', display:'flex', alignItems:'center', justifyContent:'center', margin:'0 auto 1rem' }}>
                <User size={40}/>
              </div>
              <h2 style={{ margin:'0 0 0.3rem' }}>{data.name}</h2>
              <p style={{ color:'var(--text-muted)', fontSize:'0.85rem' }}>ID: {data.patient_id}</p>
            </div>

            <div className="glass-panel" style={{ marginTop:'1rem', borderLeft:`5px solid ${rc}`, background:`${rc}08` }}>
              <div style={{ display:'flex', justifyContent:'space-between', alignItems:'center' }}>
                <div>
                  <p style={{ margin:0, fontSize:'0.8rem', color:rc, fontWeight:700 }}>RISK STATUS</p>
                  <p style={{ margin:'0.2rem 0 0', fontSize:'1.5rem', fontWeight:800 }}>{data.risk_level || 'N/A'}</p>
                </div>
                <Shield size={28} style={{ color:rc }}/>
              </div>
              <p style={{ fontSize:'0.8rem', color:'var(--text-muted)', marginTop:'0.5rem' }}>
                Score: <strong style={{ color:rc }}>{data.risk_score ?? '—'}</strong>
              </p>
            </div>

            <div className="glass-panel" style={{ marginTop:'1rem' }}>
              <h4 style={{ marginBottom:'1rem', fontSize:'0.9rem', color:'var(--text-muted)' }}>CLINICAL METRICS</h4>
              {[
                ['Wait Days',    data.wait_days ?? '—'],
                ['Distance',     data.distance_km ? `${data.distance_km} km` : '—'],
                ['Prev No-Shows',data.previous_no_shows ?? '—'],
              ].map(([l,v]) => (
                <div key={l} style={{ display:'flex', justifyContent:'space-between', padding:'0.6rem 0', borderBottom:'1px solid var(--glass-border)' }}>
                  <span style={{ color:'var(--text-muted)', fontSize:'0.85rem' }}>{l}</span>
                  <span style={{ fontWeight:700 }}>{v}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Edit Profile */}
          <div className="glass-panel" style={{ padding:'2rem' }}>
            <div style={{ display:'flex', justifyContent:'space-between', alignItems:'center', marginBottom:'1.5rem' }}>
              <h3 style={{ margin:0 }}>Profile Information</h3>
              {!editing
                ? <button className="btn" onClick={() => setEditing(true)} style={{ padding:'0.4rem 1rem' }}><Edit2 size={14}/> Edit</button>
                : <div style={{ display:'flex', gap:'0.5rem' }}>
                    <button className="btn" onClick={saveProfile} style={{ padding:'0.4rem 1rem' }}><Save size={14}/> Save</button>
                    <button onClick={() => { setEditing(false); setForm(data); }} style={{ padding:'0.4rem 1rem', borderRadius:'8px', border:'1px solid var(--glass-border)', background:'transparent', color:'var(--text-muted)', cursor:'pointer' }}><X size={14}/></button>
                  </div>
              }
            </div>
            <div style={{ display:'grid', gridTemplateColumns:'1fr 1fr', gap:'1.2rem' }}>
              {[
                ['name','Name','text'],['age','Age','number'],['gender','Gender','text'],
                ['height','Height (cm)','number'],['weight','Weight (kg)','number'],
                ['blood_group','Blood Group','text'],['address','Address','text'],
              ].map(([key, label, type]) => (
                <div key={key} className="form-group">
                  <label>{label}</label>
                  {editing
                    ? <input type={type} value={form[key] || ''} onChange={e => setForm(f => ({...f, [key]: e.target.value}))} />
                    : <div style={{ padding:'0.7rem 0.9rem', background:'rgba(15,23,42,0.3)', borderRadius:'10px', border:'1px solid var(--glass-border)', fontWeight:600 }}>{data[key] || '—'}</div>
                  }
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Appointments Tab */}
      {tab === 'appointments' && (
        <div style={{ display:'grid', gridTemplateColumns:'1fr 1fr', gap:'1.5rem' }}>
          {/* Upcoming */}
          <div className="glass-panel" style={{ padding:'2rem' }}>
            <h3 style={{ marginBottom:'1.5rem', display:'flex', alignItems:'center', gap:'0.5rem' }}><Calendar size={18}/> Upcoming Appointments</h3>
            {appointments.upcoming.length > 0 ? appointments.upcoming.map((a, i) => (
              <div key={i} style={{ padding:'1rem', background:'rgba(99,102,241,0.08)', border:'1px solid rgba(99,102,241,0.2)', borderRadius:'10px', marginBottom:'0.75rem' }}>
                <div style={{ display:'flex', justifyContent:'space-between', alignItems:'flex-start' }}>
                  <div>
                    <p style={{ fontWeight:700, margin:0 }}>{a.doctor_name}</p>
                    <p style={{ color:'var(--text-muted)', fontSize:'0.82rem', margin:'0.2rem 0 0' }}>{a.date} · {a.time}</p>
                  </div>
                  <span style={{ background:'rgba(99,102,241,0.15)', color:'#6366F1', padding:'0.2rem 0.6rem', borderRadius:'12px', fontSize:'0.75rem', fontWeight:700 }}>
                    {a.status}
                  </span>
                </div>
              </div>
            )) : <p style={{ color:'var(--text-muted)' }}>No upcoming appointments.</p>}

            <div style={{ marginTop:'1.5rem', borderTop:'1px solid var(--glass-border)', paddingTop:'1.5rem' }}>
              <h4 style={{ marginBottom:'1rem', fontSize:'0.95rem' }}>Book New Appointment</h4>
              {apptMsg && <div style={{ background:'rgba(16,185,129,0.1)', color:'#10B981', padding:'0.75rem', borderRadius:'8px', marginBottom:'1rem', fontSize:'0.9rem' }}>{apptMsg}</div>}
              <form onSubmit={bookAppointment} style={{ display:'flex', flexDirection:'column', gap:'0.75rem' }}>
                {[['department','Department','text'],['date','Date','date'],['time','Time','time'],['doctor_name','Preferred Doctor','text']].map(([k,l,t]) => (
                  <div key={k} className="form-group">
                    <label>{l}</label>
                    <input type={t} value={apptForm[k]} onChange={e => setApptForm(f=>({...f,[k]:e.target.value}))} required={k!=='doctor_name'} />
                  </div>
                ))}
                <button type="submit" className="btn">Book Appointment</button>
              </form>
            </div>
          </div>

          {/* Actions */}
          <div style={{ display:'flex', flexDirection:'column', gap:'1rem' }}>
            <div className="glass-panel" style={{ padding:'2rem' }}>
              <h3 style={{ marginBottom:'1rem' }}>Reschedule</h3>
              <p style={{ color:'var(--text-muted)', fontSize:'0.9rem' }}>Select an existing appointment to reschedule.</p>
              <button className="btn" style={{ marginTop:'1rem', width:'100%', justifyContent:'center' }} onClick={() => alert('Select appointment from history tab')}>
                <Calendar size={16}/> Reschedule Appointment
              </button>
            </div>
            <div className="glass-panel" style={{ padding:'2rem' }}>
              <h3 style={{ marginBottom:'1rem' }}>Cancel</h3>
              <p style={{ color:'var(--text-muted)', fontSize:'0.9rem' }}>Cancel an upcoming appointment.</p>
              <button style={{ marginTop:'1rem', width:'100%', padding:'0.7rem', borderRadius:'10px', border:'1px solid var(--danger)', background:'transparent', color:'var(--danger)', fontWeight:700, cursor:'pointer' }}
                onClick={() => alert('Select appointment from history tab')}>
                Cancel Appointment
              </button>
            </div>
          </div>
        </div>
      )}

      {/* History Tab */}
      {tab === 'history' && (
        <div className="glass-panel" style={{ padding:'2rem' }}>
          <h3 style={{ marginBottom:'1.5rem', display:'flex', alignItems:'center', gap:'0.5rem' }}><Activity size={18}/> Appointment History</h3>
          {appointments.history.length > 0 ? appointments.history.map((a, i) => (
            <div key={i} style={{ display:'flex', justifyContent:'space-between', alignItems:'center', padding:'1rem', background:'rgba(255,255,255,0.02)', border:'1px solid var(--glass-border)', borderRadius:'10px', marginBottom:'0.75rem' }}>
              <div>
                <p style={{ fontWeight:700, margin:0 }}>{a.doctor_name}</p>
                <p style={{ color:'var(--text-muted)', fontSize:'0.82rem', marginTop:'0.2rem' }}>{a.date} · {a.time}</p>
              </div>
              <span style={{ padding:'0.25rem 0.75rem', borderRadius:'12px', fontSize:'0.78rem', fontWeight:800,
                background: a.status==='completed' ? 'rgba(16,185,129,0.15)' : 'rgba(239,68,68,0.15)',
                color:       a.status==='completed' ? '#10B981'               : '#EF4444' }}>
                {a.status}
              </span>
            </div>
          )) : <p style={{ color:'var(--text-muted)' }}>No appointment history found.</p>}
        </div>
      )}
    </div>
  );
}

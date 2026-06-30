import React, { useEffect, useState } from 'react';
import { Users, AlertTriangle, Clock, RefreshCw, MapPin, CheckCircle, Bell, User } from 'lucide-react';
import { getDoctorPatients } from '../services/api';
import { useAuth } from '../AuthContext';
import '../styles/styles.css';

const RC = { HIGH: '#EF4444', MEDIUM: '#F59E0B', LOW: '#10B981' };

export default function DoctorDashboard() {
  const { user, logout } = useAuth();
  const [patients, setPatients] = useState([]);
  const [loading, setLoading]   = useState(true);
  const [filter, setFilter]     = useState('ALL');
  const [reviewed, setReviewed] = useState(new Set());

  const fetchData = async () => {
    setLoading(true);
    try {
      const doctor_id = user?.doctor_id;
      if (!doctor_id) {
        console.warn('No doctor_id on user session');
        setPatients([]);
        setLoading(false);
        return;
      }
      const result = await getDoctorPatients(doctor_id);
      // Normalise field names — patients collection uses `name`, dashboard used `patient_name`
      setPatients(Array.from(new Map(result.map(p => [p.patient_id, p])).values()).map(p => ({
        ...p,
        patient_name: p.name || p.patient_name || 'Unknown',
      })));
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { if (user) fetchData(); }, [user]);

  if (loading) return <div className="loading-screen"><div className="spinner"/><p>Loading Patient Rounds...</p></div>;

  const high   = patients.filter(p => p.risk_level === 'HIGH').length;
  const medium = patients.filter(p => p.risk_level === 'MEDIUM').length;
  const low    = patients.filter(p => p.risk_level === 'LOW').length;
  const shown  = filter === 'ALL' ? patients : patients.filter(p => p.risk_level === filter);

  return (
    <div className="fade-in" style={{ paddingBottom:'3rem' }}>

      <div style={{ display:'flex', justifyContent:'space-between', alignItems:'flex-start', marginBottom:'2rem' }}>
        <div>
          <h1 className="hero-text">Doctor Dashboard</h1>
          <p style={{ color:'var(--text-muted)', marginTop:'0.3rem' }}>
            Logged in as: {user?.name} ({user?.role})
          </p>
        </div>
        <div style={{ display:'flex', gap:'0.75rem' }}>
          <button className="btn btn-outline" onClick={fetchData} style={{ background:'transparent', border:'1px solid var(--glass-border)', color:'var(--text-main)' }}>
            <RefreshCw size={16}/> Refresh
          </button>
          <button className="btn" onClick={logout} style={{ background:'transparent', border:'1px solid var(--danger)', color:'var(--danger)', boxShadow:'none' }}>
            Logout
          </button>
        </div>
      </div>

      {/* Risk Alert Banner */}
      {high > 0 && (
        <div style={{ background:'rgba(239,68,68,0.1)', border:'1px solid rgba(239,68,68,0.3)', borderRadius:'12px', padding:'1rem 1.5rem', marginBottom:'2rem', display:'flex', alignItems:'center', gap:'1rem' }}>
          <AlertTriangle size={20} style={{ color:'#EF4444', flexShrink:0 }} />
          <p style={{ margin:0, color:'#EF4444', fontWeight:600 }}>
            {high} high-risk patient{high>1?'s':''} require immediate attention. Consider overbooking or sending reminders.
          </p>
        </div>
      )}

      {/* Stats */}
      <div className="stats-grid" style={{ marginBottom:'2rem' }}>
        {[
          { label:'Total Patients', value:patients.length, color:'#6366F1' },
          { label:'High Risk',      value:high,            color:'#EF4444' },
          { label:'Medium Risk',    value:medium,          color:'#F59E0B' },
          { label:'Low Risk',       value:low,             color:'#10B981' },
        ].map(s => (
          <div key={s.label} className="glass-panel stat-card" style={{ borderLeft:`4px solid ${s.color}` }}>
            <div>
              <p className="stat-label">{s.label}</p>
              <h2 className="stat-value" style={{ color:s.color }}>{s.value}</h2>
            </div>
          </div>
        ))}
      </div>

      {/* Filter */}
      <div style={{ display:'flex', gap:'0.5rem', marginBottom:'1.5rem' }}>
        {['ALL','HIGH','MEDIUM','LOW'].map(f => (
          <button key={f} onClick={() => setFilter(f)}
            style={{
              padding:'0.4rem 1rem', borderRadius:'8px', border:'none', cursor:'pointer', fontSize:'0.82rem', fontWeight:700,
              background: filter===f ? (RC[f]||'#6366F1') : 'rgba(255,255,255,0.05)',
              color: filter===f ? '#fff' : 'var(--text-muted)',
            }}>
            {f}
          </button>
        ))}
      </div>

      {/* Patient Cards */}
      <div style={{ display:'flex', flexDirection:'column', gap:'1rem' }}>
        {shown.map((p, i) => {
          const rc = RC[p.risk_level] || '#94a3b8';
          const isReviewed = reviewed.has(p.patient_id);
          return (
            <div key={i} className="glass-panel" style={{ borderLeft:`5px solid ${rc}`, padding:'1.5rem', display:'flex', justifyContent:'space-between', alignItems:'center', flexWrap:'wrap', gap:'1rem' }}>
              <div style={{ display:'flex', gap:'1.2rem', alignItems:'center' }}>
                <div className="avatar-circle"><User size={22}/></div>
                <div>
                  <h4 style={{ margin:0, fontSize:'1.1rem', fontWeight:700 }}>{p.patient_name}</h4>
                  <p style={{ margin:'0.15rem 0', color:'var(--text-muted)', fontSize:'0.82rem' }}>ID: {p.patient_id} · Doctor: {p.doctor_name}</p>
                  <div style={{ display:'flex', gap:'0.75rem', marginTop:'0.5rem', flexWrap:'wrap' }}>
                    <span className="info-chip"><Clock size={12}/> {p.appointment_time}</span>
                    <span className="info-chip"><MapPin size={12}/> {p.distance_km} km</span>
                    <span className="info-chip">No-shows: {p.previous_no_shows}</span>
                    <span className="info-chip">Wait: {p.wait_days ?? p.waiting_days}d</span>
                  </div>
                </div>
              </div>

              <div style={{ display:'flex', flexDirection:'column', alignItems:'flex-end', gap:'0.75rem' }}>
                <span style={{ background:`${rc}20`, color:rc, border:`1px solid ${rc}40`, padding:'0.25rem 0.75rem', borderRadius:'12px', fontSize:'0.78rem', fontWeight:800 }}>
                  {p.risk_level} RISK · {p.risk_score}
                </span>
                <div style={{ display:'flex', gap:'0.5rem' }}>
                  <button onClick={() => alert(`Reminder sent to ${p.patient_name}`)}
                    style={{ padding:'0.35rem 0.8rem', borderRadius:'8px', border:'1px solid #6366F1', background:'transparent', color:'#6366F1', fontSize:'0.78rem', fontWeight:700, cursor:'pointer', display:'flex', alignItems:'center', gap:'0.3rem' }}>
                    <Bell size={12}/> Remind
                  </button>
                  {p.risk_level === 'HIGH' && (
                    <button onClick={() => alert(`Overbooking suggested for ${p.patient_name}`)}
                      style={{ padding:'0.35rem 0.8rem', borderRadius:'8px', border:'1px solid #EF4444', background:'transparent', color:'#EF4444', fontSize:'0.78rem', fontWeight:700, cursor:'pointer' }}>
                      Overbook
                    </button>
                  )}
                  <button onClick={() => setReviewed(prev => new Set([...prev, p.patient_id]))}
                    style={{ padding:'0.35rem 0.8rem', borderRadius:'8px', border:`1px solid ${isReviewed?'#10B981':'var(--glass-border)'}`, background: isReviewed?'rgba(16,185,129,0.1)':'transparent', color: isReviewed?'#10B981':'var(--text-muted)', fontSize:'0.78rem', fontWeight:700, cursor:'pointer', display:'flex', alignItems:'center', gap:'0.3rem' }}>
                    <CheckCircle size={12}/> {isReviewed ? 'Reviewed' : 'Review'}
                  </button>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

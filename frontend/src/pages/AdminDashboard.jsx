import React, { useEffect, useState } from 'react';
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend,
  ResponsiveContainer, LineChart, Line, PieChart, Pie, Cell
} from 'recharts';
import { Users, UserCheck, AlertTriangle, Activity, RefreshCw, TrendingUp } from 'lucide-react';
import { getAdminDashboard, triggerRiskPrediction, getAdminDoctors } from '../services/api';
import { useAuth } from '../AuthContext';
import '../styles/styles.css';

const RISK_COLORS = { HIGH: '#EF4444', MEDIUM: '#F59E0B', LOW: '#10B981' };
const PIE_COLORS  = ['#EF4444', '#F59E0B', '#10B981'];

const RISK_META = {
  LOW:    { color:'#10B981', bg:'rgba(16,185,129,0.12)',  border:'rgba(16,185,129,0.35)',  label:'Low Risk',    desc:'Low risk – standard scheduling',       action:'Normal scheduling' },
  MEDIUM: { color:'#F59E0B', bg:'rgba(245,158,11,0.12)',  border:'rgba(245,158,11,0.35)',  label:'Medium Risk', desc:'Medium risk – send reminders',          action:'Send reminder' },
  HIGH:   { color:'#EF4444', bg:'rgba(239,68,68,0.12)',   border:'rgba(239,68,68,0.35)',   label:'High Risk',   desc:'High risk – consider overbooking',      action:'Suggest overbooking' },
};

export default function AdminDashboard() {
  const { user, logout } = useAuth();
  const [data, setData]       = useState(null);
  const [loading, setLoading] = useState(true);
  const [updating, setUpdating] = useState(false);
  const [error, setError]     = useState(null);
  const [filter, setFilter]   = useState('ALL');
  const [doctors, setDoctors] = useState([]);

  // Risk card state
  const [selectedPatientId, setSelectedPatientId] = useState('');
  const [riskResult, setRiskResult]               = useState(null);
  const [generating, setGenerating]               = useState(false);

  const fetchData = async () => {
    try {
      setError(null);
      const [dashResult, doctorResult] = await Promise.all([getAdminDashboard(), getAdminDoctors()]);
      setData(dashResult);
      setDoctors(doctorResult);
    } catch (err) {
      setError('Failed to load dashboard. Is the backend running?');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchData(); }, []);

  const handleGenerateRisk = async () => {
    setUpdating(true);
    try {
      await triggerRiskPrediction();
      await fetchData();
      setRiskResult(null);
    } catch (err) {
      console.error(err);
    } finally {
      setUpdating(false);
    }
  };

  const generateSingleRisk = () => {
    if (!selectedPatientId || !data) return;
    const p = data.patients.find(x => x.patient_id === selectedPatientId);
    if (!p) return;
    setGenerating(true);
    setTimeout(() => {
      const prev = p.previous_no_shows ?? 0;
      const dist = p.distance_km ?? 5;
      const wait = p.wait_days ?? 3;
      const raw  = (prev * 2) + (dist * 0.3) + (wait * 0.5);
      // Map to 0-100 scale
      const score = Math.min(100, Math.round((raw / 20) * 100));
      const level = score <= 39 ? 'LOW' : score <= 69 ? 'MEDIUM' : 'HIGH';
      setRiskResult({ ...p, score, level });
      setGenerating(false);
    }, 600);
  };

  if (loading) return (
    <div className="loading-screen">
      <div className="spinner"></div>
      <p>Loading Admin Dashboard...</p>
    </div>
  );

  if (error) return (
    <div className="loading-screen">
      <p style={{ color: 'var(--danger)' }}>{error}</p>
      <button className="btn" onClick={fetchData} style={{ marginTop: '1rem' }}>Retry</button>
    </div>
  );

  const { stats, risk_distribution, department_performance, no_show_trend, patients = [] } = data;
  const filtered = filter === 'ALL' ? patients : patients.filter(p => p.risk_level === filter);

  return (
    <div className="fade-in" style={{ paddingBottom: '3rem' }}>

      {/* Header */}
      <div className="dashboard-header" style={{ display:'flex', justifyContent:'space-between', alignItems:'flex-start', marginBottom:'2rem' }}>
        <div>
          <h1 className="hero-text">Admin Control Panel</h1>
          <p style={{ color:'var(--text-muted)', marginTop:'0.3rem' }}>
            MongoDB-connected · Real-time data · Logged in as: <strong style={{color:'#fff'}}>{user?.name || 'System Admin'}</strong>
          </p>
        </div>
        <div style={{ display:'flex', gap:'0.75rem' }}>
          <button className="btn" onClick={handleGenerateRisk} disabled={updating}>
            {updating ? <RefreshCw size={16} className="spin" /> : <Activity size={16} />}
            {updating ? 'Generating...' : 'Generate Patient Risk Score'}
          </button>
          <button className="btn" onClick={logout}
            style={{ background:'transparent', border:'1px solid var(--danger)', color:'var(--danger)', boxShadow:'none' }}>
            Logout
          </button>
        </div>
      </div>

      {/* Stat Cards */}
      <div className="stats-grid">
        {[
          { label:'Total Patients',     value: stats.total_patients, icon:<Users size={22}/>,         color:'#6366F1' },
          { label:'Avg No-Show Rate',   value: `${stats.no_show_rate}%`, icon:<TrendingUp size={22}/>, color:'#F59E0B' },
          { label:'Resource Utilization', value:`${stats.utilization}%`, icon:<Activity size={22}/>,  color:'#10B981' },
          { label:'High Risk Cases',    value: stats.high_risk,      icon:<AlertTriangle size={22}/>,  color:'#EF4444' },
        ].map(s => (
          <div key={s.label} className="glass-panel stat-card">
            <div className="stat-icon" style={{ background:`${s.color}20`, color:s.color }}>{s.icon}</div>
            <div>
              <p className="stat-label">{s.label}</p>
              <h2 className="stat-value">{s.value}</h2>
            </div>
          </div>
        ))}
      </div>

      {/* Charts */}
      <div className="charts-grid" style={{ marginBottom:'2.5rem' }}>

        <div className="glass-panel chart-container">
          <div className="chart-header"><h3>Weekly No-Show Trend</h3><p>Mon–Sun missed appointments</p></div>
          <ResponsiveContainer width="100%" height={260}>
            <LineChart data={no_show_trend}>
              <CartesianGrid strokeDasharray="3 3" opacity={0.1} />
              <XAxis dataKey="name" stroke="#94a3b8" />
              <YAxis stroke="#94a3b8" />
              <Tooltip contentStyle={{ background:'#1e293b', border:'none', borderRadius:'8px' }} itemStyle={{ color:'#fff' }} />
              <Line type="monotone" dataKey="value" stroke="#6366F1" strokeWidth={3} dot={{ fill:'#6366F1' }} />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div className="glass-panel chart-container">
          <div className="chart-header"><h3>No-Show Distribution</h3><p>Risk level breakdown</p></div>
          <ResponsiveContainer width="100%" height={260}>
            <PieChart>
              <Pie data={risk_distribution} cx="50%" cy="50%" innerRadius={55} outerRadius={95} paddingAngle={4} dataKey="value" label={({name,value})=>`${name}: ${value}`}>
                {risk_distribution.map((_, i) => <Cell key={i} fill={PIE_COLORS[i]} />)}
              </Pie>
              <Tooltip contentStyle={{ background:'#1e293b', border:'none', borderRadius:'8px' }} />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>

        <div className="glass-panel chart-container" style={{ gridColumn:'span 2' }}>
          <div className="chart-header"><h3>Department Performance</h3><p>Efficiency score by specialization</p></div>
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={department_performance}>
              <CartesianGrid strokeDasharray="3 3" opacity={0.1} />
              <XAxis dataKey="name" stroke="#94a3b8" tick={{ fontSize:11 }} />
              <YAxis stroke="#94a3b8" />
              <Tooltip contentStyle={{ background:'#1e293b', border:'none', borderRadius:'8px' }} itemStyle={{ color:'#fff' }} />
              <Bar dataKey="value" fill="#10B981" radius={[4,4,0,0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

      </div>

      {/* Risk Score Generator Card */}
      <div className="glass-panel" style={{ padding:'2rem', marginBottom:'2rem' }}>
        <h3 style={{ margin:'0 0 1.5rem', fontSize:'1.2rem' }}>Generate Patient Risk Score</h3>
        <div style={{ display:'grid', gridTemplateColumns:'1fr auto 1fr', gap:'2rem', alignItems:'center' }}>

          {/* Left – Patient selector */}
          <div style={{ display:'flex', flexDirection:'column', gap:'1rem' }}>
            <div className="form-group">
              <label>Select Patient</label>
              <select value={selectedPatientId} onChange={e => { setSelectedPatientId(e.target.value); setRiskResult(null); }}
                style={{ background:'rgba(15,23,42,0.6)', color:'#fff', padding:'0.7rem', borderRadius:'10px', border:'1px solid var(--glass-border)', fontSize:'0.9rem' }}>
                <option value="">— Choose a patient —</option>
                {(data?.patients || []).map(p => (
                  <option key={p.patient_id} value={p.patient_id}>{p.name} ({p.patient_id})</option>
                ))}
              </select>
            </div>
            {selectedPatientId && data && (() => {
              const p = data.patients.find(x => x.patient_id === selectedPatientId);
              if (!p) return null;
              return (
                <div style={{ display:'grid', gridTemplateColumns:'1fr 1fr', gap:'0.75rem' }}>
                  {[['Age', p.age],['Gender', p.gender],['No-Shows', p.previous_no_shows ?? '—'],['Distance', p.distance_km ? `${p.distance_km} km` : '—'],['Wait Days', p.wait_days ?? '—'],['Blood Group', p.blood_group]].map(([l,v]) => (
                    <div key={l} style={{ background:'rgba(0,0,0,0.2)', padding:'0.6rem 0.8rem', borderRadius:'8px' }}>
                      <p style={{ margin:0, fontSize:'0.72rem', color:'var(--text-muted)', textTransform:'uppercase', letterSpacing:'0.05em' }}>{l}</p>
                      <p style={{ margin:'0.2rem 0 0', fontWeight:700, fontSize:'0.95rem' }}>{v}</p>
                    </div>
                  ))}
                </div>
              );
            })()}
          </div>

          {/* Center – Button */}
          <div style={{ display:'flex', flexDirection:'column', alignItems:'center', gap:'0.75rem' }}>
            <button className="btn" onClick={generateSingleRisk} disabled={!selectedPatientId || generating}
              style={{ padding:'0.9rem 1.6rem', fontSize:'1rem', flexDirection:'column', gap:'0.4rem', minWidth:160 }}>
              {generating ? <RefreshCw size={20} className="spin"/> : <Activity size={20}/>}
              {generating ? 'Analyzing...' : 'Generate Risk'}
            </button>
            <p style={{ color:'var(--text-muted)', fontSize:'0.75rem', textAlign:'center', maxWidth:140 }}>
              Select a patient then click to compute risk
            </p>
          </div>

          {/* Right – Result Card */}
          <div>
            {riskResult ? (() => {
              const m = RISK_META[riskResult.level];
              return (
                <div style={{ background:m.bg, border:`2px solid ${m.border}`, borderRadius:'16px', padding:'1.8rem', animation:'slideUp 0.35s ease-out' }}>
                  <p style={{ margin:'0 0 0.3rem', fontSize:'0.78rem', color:m.color, fontWeight:700, textTransform:'uppercase', letterSpacing:'0.08em' }}>Result</p>
                  <h3 style={{ margin:'0 0 0.8rem', fontSize:'1.4rem', fontWeight:800 }}>{riskResult.name}</h3>
                  <div style={{ display:'flex', alignItems:'center', gap:'0.75rem', marginBottom:'1rem' }}>
                    <span style={{ background:m.color, color:'#fff', padding:'0.3rem 0.9rem', borderRadius:'20px', fontSize:'0.85rem', fontWeight:800 }}>
                      {m.label}
                    </span>
                    <span style={{ fontSize:'1.8rem', fontWeight:900, color:m.color }}>{riskResult.score}<span style={{ fontSize:'1rem', fontWeight:500, color:'var(--text-muted)' }}>/100</span></span>
                  </div>
                  <p style={{ margin:'0 0 0.75rem', color:'var(--text-muted)', fontSize:'0.88rem' }}>{m.desc}</p>
                  <div style={{ background:'rgba(0,0,0,0.2)', borderRadius:'8px', padding:'0.6rem 1rem', display:'flex', alignItems:'center', gap:'0.5rem' }}>
                    <span style={{ fontSize:'0.8rem', color:m.color }}>→</span>
                    <span style={{ fontSize:'0.85rem', fontWeight:600 }}>{m.action}</span>
                  </div>
                </div>
              );
            })() : (
              <div style={{ border:'2px dashed var(--glass-border)', borderRadius:'16px', padding:'2.5rem', textAlign:'center', color:'var(--text-muted)' }}>
                <Activity size={32} style={{ marginBottom:'0.75rem', opacity:0.4 }}/>
                <p style={{ margin:0, fontSize:'0.9rem' }}>Risk result will appear here</p>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Patient Risk Table */}
      <div className="glass-panel" style={{ padding:'2rem' }}>
        <div style={{ display:'flex', justifyContent:'space-between', alignItems:'center', marginBottom:'1.5rem' }}>
          <div>
            <h3 style={{ margin:0, fontSize:'1.3rem' }}>Patient Risk Registry</h3>
            <p style={{ color:'var(--text-muted)', fontSize:'0.85rem', marginTop:'0.2rem' }}>
              Showing {filtered.length} of {patients.length} patients
            </p>
          </div>
          <div style={{ display:'flex', gap:'0.5rem' }}>
            {['ALL','HIGH','MEDIUM','LOW'].map(f => (
              <button key={f} onClick={() => setFilter(f)}
                style={{
                  padding:'0.4rem 0.9rem', borderRadius:'8px', border:'none', cursor:'pointer', fontSize:'0.8rem', fontWeight:700,
                  background: filter===f ? (f==='HIGH'?'#EF4444':f==='MEDIUM'?'#F59E0B':f==='LOW'?'#10B981':'#6366F1') : 'rgba(255,255,255,0.05)',
                  color: filter===f ? '#fff' : 'var(--text-muted)',
                }}>
                {f}
              </button>
            ))}
          </div>
        </div>

        <div style={{ overflowX:'auto' }}>
          <table style={{ width:'100%', borderCollapse:'collapse', fontSize:'0.88rem' }}>
            <thead>
              <tr style={{ borderBottom:'1px solid var(--glass-border)' }}>
                {['Patient ID','Name','Age','Gender','Risk Level','Risk Score','No-Shows','Distance','Wait Days'].map(h => (
                  <th key={h} style={{ padding:'0.75rem 1rem', textAlign:'left', color:'var(--text-muted)', fontWeight:600, whiteSpace:'nowrap' }}>{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {filtered.map((p, i) => {
                const rc = RISK_COLORS[p.risk_level] || '#94a3b8';
                return (
                  <tr key={p.patient_id || i} className="hover-row" style={{ borderBottom:'1px solid rgba(255,255,255,0.03)' }}>
                    <td style={{ padding:'0.75rem 1rem', color:'var(--text-muted)', fontFamily:'monospace' }}>{p.patient_id}</td>
                    <td style={{ padding:'0.75rem 1rem', fontWeight:600 }}>{p.name}</td>
                    <td style={{ padding:'0.75rem 1rem' }}>{p.age}</td>
                    <td style={{ padding:'0.75rem 1rem' }}>{p.gender}</td>
                    <td style={{ padding:'0.75rem 1rem' }}>
                      <span style={{ background:`${rc}20`, color:rc, border:`1px solid ${rc}40`, padding:'0.2rem 0.6rem', borderRadius:'12px', fontSize:'0.75rem', fontWeight:700 }}>
                        {p.risk_level || 'N/A'}
                      </span>
                    </td>
                    <td style={{ padding:'0.75rem 1rem', fontWeight:700, color:rc }}>{p.risk_score ?? '—'}</td>
                    <td style={{ padding:'0.75rem 1rem' }}>{p.previous_no_shows ?? '—'}</td>
                    <td style={{ padding:'0.75rem 1rem' }}>{p.distance_km ? `${p.distance_km} km` : '—'}</td>
                    <td style={{ padding:'0.75rem 1rem' }}>{p.wait_days ?? '—'}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
      {/* Doctors List */}
      <div className="glass-panel" style={{ padding:'2rem', marginTop:'2rem' }}>
        <div style={{ marginBottom:'1.5rem' }}>
          <h3 style={{ margin:0, fontSize:'1.3rem' }}>Doctors List</h3>
          <p style={{ color:'var(--text-muted)', fontSize:'0.85rem', marginTop:'0.2rem' }}>
            All {doctors.length} doctors
          </p>
        </div>
        <div style={{ overflowX:'auto' }}>
          <table style={{ width:'100%', borderCollapse:'collapse', fontSize:'0.88rem' }}>
            <thead>
              <tr style={{ borderBottom:'1px solid var(--glass-border)' }}>
                {['Doctor ID','Name','Profession'].map(h => (
                  <th key={h} style={{ padding:'0.75rem 1rem', textAlign:'left', color:'var(--text-muted)', fontWeight:600 }}>{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {doctors.map((d, i) => (
                <tr key={d.doctor_id || i} className="hover-row" style={{ borderBottom:'1px solid rgba(255,255,255,0.03)' }}>
                  <td style={{ padding:'0.75rem 1rem', color:'var(--text-muted)', fontFamily:'monospace' }}>{d.doctor_id}</td>
                  <td style={{ padding:'0.75rem 1rem', fontWeight:600 }}>{d.doctor_name}</td>
                  <td style={{ padding:'0.75rem 1rem' }}>
                    <span style={{ background:'rgba(99,102,241,0.15)', color:'#6366F1', padding:'0.2rem 0.6rem', borderRadius:'12px', fontSize:'0.78rem', fontWeight:600 }}>
                      {d.profession}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

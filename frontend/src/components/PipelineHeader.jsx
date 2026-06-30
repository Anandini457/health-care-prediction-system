import React from 'react';
import { Database, Settings, ActivitySquare, Target, CalendarDays, ArrowRight } from 'lucide-react';

export default function PipelineHeader() {
  const steps = [
    { label: "Data Collection", icon: <Database size={20} /> },
    { label: "Preprocessing", icon: <Settings size={20} /> },
    { label: "Prediction", icon: <ActivitySquare size={20} /> },
    { label: "Optimization", icon: <Target size={20} /> },
    { label: "Scheduling", icon: <CalendarDays size={20} /> }
  ];

  return (
    <div style={{
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      gap: '0.8rem',
      backgroundColor: 'var(--glass-bg)',
      padding: '1.2rem',
      borderRadius: '12px',
      border: '1px solid var(--glass-border)',
      marginBottom: '2rem',
      overflowX: 'auto',
      flexWrap: 'wrap'
    }}>
      {steps.map((step, index) => (
        <React.Fragment key={index}>
          <div style={{ 
            display: 'flex', 
            alignItems: 'center', 
            gap: '0.6rem',
            padding: '0.6rem 1rem',
            background: 'rgba(56, 189, 248, 0.08)',
            border: '1px solid rgba(56, 189, 248, 0.2)',
            borderRadius: '20px',
            color: 'var(--text-main)',
            whiteSpace: 'nowrap'
          }}>
            <span style={{ color: 'var(--primary)' }}>{step.icon}</span>
            <span style={{ fontSize: '0.95rem', fontWeight: '500' }}>{step.label}</span>
          </div>
          {index < steps.length - 1 && (
            <ArrowRight size={20} color="var(--text-muted)" style={{ flexShrink: 0 }} />
          )}
        </React.Fragment>
      ))}
    </div>
  );
}

import React from 'react';

function ResultCard({ data }) {
  if (!data) return null;

  const { prediction, scheduling } = data;
  const riskClass = `risk-${prediction.risk_level}`;

  return (
    <div className="glass-panel result-card">
      <h2 style={{marginBottom: '1rem'}}>Analysis Result</h2>
      
      <div style={{marginBottom: '1.5rem'}}>
        <div style={{fontSize: '0.9rem', color: 'var(--text-muted)'}}>No-Show Probability</div>
        <div style={{fontSize: '2.5rem', fontWeight: '700', fontFamily: 'Outfit'}}>
          {(prediction.probability_of_no_show * 100).toFixed(1)}%
        </div>
      </div>

      <div>
        <div style={{fontSize: '0.9rem', color: 'var(--text-muted)', marginBottom: '0.5rem'}}>Risk Category</div>
        <span className={`risk-badge ${riskClass}`}>
          {prediction.risk_level} Risk
        </span>
      </div>

      <div className="schedule-action" style={{borderLeftColor: scheduling.color}}>
        <h3 style={{marginBottom: '0.5rem', color: scheduling.color}}>{scheduling.action}</h3>
        <p style={{fontSize: '0.95rem'}}>{scheduling.details}</p>
      </div>
    </div>
  );
}

export default ResultCard;

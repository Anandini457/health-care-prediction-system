import React, { useState } from 'react';
import Form from '../components/Form';
import ResultCard from '../components/ResultCard';
import { predictNoShow } from '../services/api';

function Dashboard() {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handlePredict = async (patientData) => {
    setLoading(true);
    setError(null);
    try {
      const data = await predictNoShow(patientData);
      setResult(data);
    } catch (err) {
      setError(err.message || 'An error occurred during prediction.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h1 style={{marginBottom: '2rem'}}>Prediction Dashboard</h1>
      
      {error && (
        <div style={{background: 'rgba(239,68,68,0.2)', border: '1px solid var(--danger)', padding: '1rem', borderRadius: '8px', marginBottom: '2rem', color: 'var(--danger)'}}>
          {error}
        </div>
      )}

      <div className="dashboard-grid">
        <div className="left-panel">
          <Form onSubmit={handlePredict} loading={loading} />
        </div>
        <div className="right-panel">
          {result ? (
            <ResultCard data={result} />
          ) : (
            <div className="glass-panel" style={{display: 'flex', alignItems: 'center', justifyContent: 'center', minHeight: '300px', color: 'var(--text-muted)', textAlign: 'center'}}>
              Fill out the patient details and click predict to see the analysis.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default Dashboard;

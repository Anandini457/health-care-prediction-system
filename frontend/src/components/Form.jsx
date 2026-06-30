import React, { useState } from 'react';

function Form({ onSubmit, loading }) {
  const [formData, setFormData] = useState({
    age: '',
    gender: '0',
    scholarship: '0',
    hypertension: '0',
    diabetes: '0',
    alcoholism: '0',
    handicap: '0',
    sms_received: '0',
    days_in_advance: ''
  });

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    
    const parsedData = {
      age: parseInt(formData.age),
      gender: parseInt(formData.gender),
      scholarship: parseInt(formData.scholarship),
      hypertension: parseInt(formData.hypertension),
      diabetes: parseInt(formData.diabetes),
      alcoholism: parseInt(formData.alcoholism),
      handicap: parseInt(formData.handicap),
      sms_received: parseInt(formData.sms_received),
      days_in_advance: parseInt(formData.days_in_advance)
    };
    
    onSubmit(parsedData);
  };

  return (
    <div className="glass-panel">
      <h2 style={{marginBottom: '1.5rem'}}>Patient Details</h2>
      <form onSubmit={handleSubmit}>
        <div className="form-grid">
          <div className="form-group">
            <label>Age</label>
            <input type="number" name="age" required min="0" max="120" value={formData.age} onChange={handleChange} placeholder="e.g. 45" />
          </div>
          <div className="form-group">
            <label>Days in Advance</label>
            <input type="number" name="days_in_advance" required min="0" value={formData.days_in_advance} onChange={handleChange} placeholder="e.g. 14" />
          </div>
          <div className="form-group">
            <label>Gender</label>
            <select name="gender" value={formData.gender} onChange={handleChange}>
              <option value="0">Male</option>
              <option value="1">Female</option>
            </select>
          </div>
          <div className="form-group">
            <label>Scholarship Status</label>
            <select name="scholarship" value={formData.scholarship} onChange={handleChange}>
              <option value="0">No</option>
              <option value="1">Yes</option>
            </select>
          </div>
          <div className="form-group">
            <label>Hypertension</label>
            <select name="hypertension" value={formData.hypertension} onChange={handleChange}>
              <option value="0">No</option>
              <option value="1">Yes</option>
            </select>
          </div>
          <div className="form-group">
            <label>Diabetes</label>
            <select name="diabetes" value={formData.diabetes} onChange={handleChange}>
              <option value="0">No</option>
              <option value="1">Yes</option>
            </select>
          </div>
          <div className="form-group">
            <label>Alcoholism</label>
            <select name="alcoholism" value={formData.alcoholism} onChange={handleChange}>
              <option value="0">No</option>
              <option value="1">Yes</option>
            </select>
          </div>
          <div className="form-group">
            <label>Handicap</label>
            <select name="handicap" value={formData.handicap} onChange={handleChange}>
              <option value="0">No</option>
              <option value="1">Level 1</option>
              <option value="2">Level 2</option>
              <option value="3">Level 3</option>
              <option value="4">Level 4</option>
            </select>
          </div>
          <div className="form-group">
            <label>SMS Received</label>
            <select name="sms_received" value={formData.sms_received} onChange={handleChange}>
              <option value="0">No</option>
              <option value="1">Yes</option>
            </select>
          </div>
        </div>
        <button type="submit" className="btn" style={{marginTop: '2rem', width: '100%', justifyContent: 'center'}} disabled={loading}>
          {loading ? 'Predicting...' : 'Predict No-Show Probability'}
        </button>
      </form>
    </div>
  );
}

export default Form;

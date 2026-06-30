# Machine Learning Model - No-Show Prediction

## Overview

This system uses a **Gradient Boosting Classifier** to predict patient no-show probability with **74.7% test accuracy**.

## Model Architecture

- **Algorithm**: GradientBoostingClassifier (scikit-learn)
- **Training Samples**: 5,000 synthetic healthcare records
- **Features**: 16 engineered features
- **Target**: Binary classification (0=attend, 1=no-show)

## Features Used

### Raw Features (13)
1. `age` - Patient age (18-85)
2. `gender` - Male/Female (encoded as 1/0)
3. `scholarship` - Has financial aid (0/1)
4. `hypertension` - Has hypertension (0/1)
5. `diabetes` - Has diabetes (0/1)
6. `alcoholism` - Has alcoholism (0/1)
7. `handicap` - Disability level (0-4)
8. `sms_received` - Received SMS reminder (0/1)
9. `days_in_advance` - Days between booking and appointment
10. `previous_appointments` - Total past appointments
11. `previous_no_shows` - Past no-show count
12. `distance_km` - Distance from clinic (km)
13. `waiting_days` - Days waiting for appointment

### Engineered Features (3)
14. `no_show_rate` - previous_no_shows / (previous_appointments + 1)
15. `distance_category` - Binned distance (0-5km, 5-10km, 10-15km, 15+km)
16. `age_group` - Binned age (0-25, 25-40, 40-60, 60+)

## Feature Importance (Top 5)

1. **previous_no_shows** (18.5%) - Strongest predictor
2. **days_in_advance** (16.8%) - Far future appointments riskier
3. **distance_km** (15.8%) - Distance matters
4. **no_show_rate** (14.9%) - Historical pattern
5. **waiting_days** (13.1%) - Long waits increase risk

## Model Performance

```
Training Accuracy: 88.12%
Test Accuracy:     74.70%

Confusion Matrix:
  True Negatives:  135  |  False Positives: 156
  False Negatives:  97  |  True Positives:  612
```

## Risk Mapping

The model outputs probability (0-1), mapped to risk levels:

- **LOW**: probability < 0.35 (score 0-35)
- **MEDIUM**: probability 0.35-0.70 (score 35-70)
- **HIGH**: probability > 0.70 (score 70-100)

## Training the Model

```bash
cd backend/ml
python train_model.py
```

This generates `backend/model.pkl` containing:
- Trained GradientBoostingClassifier
- Feature column names
- Model metadata

## API Integration

The model is loaded once at backend startup and cached in memory.

### Legacy Functions (Backward Compatible)
```python
# Old signature still works
score, level = calculate_risk(previous_no_shows, distance_km, wait_days)
```

### New ML Functions
```python
# Full ML prediction with all features
result = calculate_risk_ml(patient_data)
# Returns: {"risk_level": "HIGH", "risk_score": 82.4, "factors": {...}}

prediction = predict_no_show_ml(patient_data)
# Returns: {"will_show": False, "no_show_probability": 0.824, ...}
```

## Fallback Behavior

If `model.pkl` is missing or prediction fails:
- System automatically falls back to rule-based scoring
- No API disruption
- Warning logged to console

## Production Deployment

1. Train model: `python ml/train_model.py`
2. Verify `model.pkl` exists in `backend/`
3. Start backend: `uvicorn app:app --reload`
4. Model loads automatically on first prediction

## Future Improvements

- [ ] Retrain with real hospital data
- [ ] Add SHAP explainability
- [ ] Implement online learning
- [ ] A/B test against rule-based system
- [ ] Add model versioning
- [ ] Monitor prediction drift

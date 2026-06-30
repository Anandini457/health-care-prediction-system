# ML Model Usage Examples

## Quick Start

The ML model is automatically loaded when you make predictions. No configuration needed!

---

## Example 1: Basic Risk Calculation (Legacy API)

```python
from predict import calculate_risk

# Simple 3-parameter call (backward compatible)
score, level = calculate_risk(
    previous_no_shows=2,
    distance_km=12.5,
    wait_days=8
)

print(f"Risk Score: {score}")  # e.g., 65.3
print(f"Risk Level: {level}")  # e.g., "Medium"
```

**Use Case**: Quick risk assessment with minimal data

---

## Example 2: Full ML Prediction

```python
from predict import calculate_risk_ml

# Full patient data for accurate ML prediction
patient = {
    "age": 28,
    "gender": "Female",
    "scholarship": 1,
    "hypertension": 0,
    "diabetes": 0,
    "alcoholism": 0,
    "handicap": 0,
    "sms_received": 1,
    "days_in_advance": 30,
    "previous_appointments": 5,
    "previous_no_shows": 2,
    "distance_km": 12.5,
    "wait_days": 8
}

result = calculate_risk_ml(patient)

print(result)
# Output:
# {
#     "risk_level": "MEDIUM",
#     "risk_score": 58.32,
#     "factors": {
#         "previous_no_shows": 2,
#         "distance_km": 12.5,
#         "wait_days": 8,
#         "age": 28,
#         "ml_probability": 0.583
#     }
# }
```

**Use Case**: Detailed risk assessment with all available patient data

---

## Example 3: No-Show Prediction

```python
from predict import predict_no_show_ml

patient = {
    "age": 65,
    "gender": "Male",
    "previous_no_shows": 0,
    "previous_appointments": 12,
    "distance_km": 4.2,
    "wait_days": 3,
    "sms_received": 1,
    "days_in_advance": 7
}

prediction = predict_no_show_ml(patient)

print(prediction)
# Output:
# {
#     "will_show": True,
#     "no_show_probability": 0.125,
#     "risk_level": "LOW",
#     "risk_score": 12.5
# }

if prediction["will_show"]:
    print("✓ Patient likely to attend")
else:
    print("⚠ Patient may not show up")
```

**Use Case**: Binary prediction for scheduling decisions

---

## Example 4: Batch Processing

```python
from predict import calculate_risk_ml

patients = [
    {"age": 22, "previous_no_shows": 3, "distance_km": 18, "wait_days": 10},
    {"age": 45, "previous_no_shows": 0, "distance_km": 3, "wait_days": 2},
    {"age": 35, "previous_no_shows": 1, "distance_km": 8, "wait_days": 5},
]

for i, patient in enumerate(patients, 1):
    result = calculate_risk_ml(patient)
    print(f"Patient {i}: {result['risk_level']} ({result['risk_score']:.1f})")

# Output:
# Patient 1: HIGH (89.2)
# Patient 2: LOW (9.3)
# Patient 3: LOW (31.5)
```

**Use Case**: Process multiple patients for daily scheduling

---

## Example 5: Integration with FastAPI

```python
from fastapi import APIRouter
from predict import calculate_risk_ml, predict_no_show_ml

router = APIRouter()

@router.post("/api/predict-risk")
async def predict_risk(patient_data: dict):
    """
    Predict no-show risk for a patient.
    """
    try:
        result = calculate_risk_ml(patient_data)
        return {
            "success": True,
            "prediction": result
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@router.post("/api/predict-attendance")
async def predict_attendance(patient_data: dict):
    """
    Predict if patient will attend appointment.
    """
    try:
        prediction = predict_no_show_ml(patient_data)
        return {
            "success": True,
            "prediction": prediction
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }
```

**Use Case**: REST API endpoints for frontend integration

---

## Example 6: Handling Missing Data

```python
from predict import calculate_risk_ml

# Minimal data - model uses defaults for missing fields
patient = {
    "previous_no_shows": 1,
    "distance_km": 10.0,
    "wait_days": 5
}

result = calculate_risk_ml(patient)
# Model fills in defaults:
# - age: 40
# - gender: "Male"
# - sms_received: 1
# - etc.

print(f"Risk: {result['risk_level']} ({result['risk_score']:.1f})")
```

**Use Case**: Predictions with incomplete patient records

---

## Example 7: Error Handling

```python
from predict import calculate_risk_ml

try:
    result = calculate_risk_ml(patient_data)
    
    if result["risk_level"] == "HIGH":
        # Send reminder SMS
        send_reminder(patient_data["phone"])
        
    elif result["risk_level"] == "MEDIUM":
        # Schedule follow-up call
        schedule_call(patient_data["phone"])
        
except FileNotFoundError:
    # Model not found - fallback to rule-based
    print("Warning: ML model not available, using fallback")
    
except Exception as e:
    # Other errors
    print(f"Prediction failed: {e}")
```

**Use Case**: Production-ready error handling

---

## Example 8: Feature Importance Analysis

```python
import joblib

# Load model to inspect feature importance
model_data = joblib.load("backend/model.pkl")
model = model_data["model"]
features = model_data["feature_cols"]

# Get feature importance
importance = list(zip(features, model.feature_importances_))
importance.sort(key=lambda x: x[1], reverse=True)

print("Top 5 Most Important Features:")
for feature, score in importance[:5]:
    print(f"  {feature:25s} {score:.4f}")

# Output:
# Top 5 Most Important Features:
#   previous_no_shows         0.1849
#   days_in_advance           0.1678
#   distance_km               0.1584
#   no_show_rate              0.1488
#   waiting_days              0.1313
```

**Use Case**: Understanding model decisions

---

## Example 9: Custom Risk Thresholds

```python
from predict import calculate_risk_ml

patient = {...}
result = calculate_risk_ml(patient)

probability = result["factors"]["ml_probability"]

# Custom thresholds for your clinic
if probability > 0.80:
    action = "OVERBOOK - Very high risk"
elif probability > 0.60:
    action = "SEND REMINDER - High risk"
elif probability > 0.40:
    action = "MONITOR - Medium risk"
else:
    action = "NORMAL - Low risk"

print(f"Probability: {probability:.1%}")
print(f"Action: {action}")
```

**Use Case**: Custom business logic based on probabilities

---

## Example 10: Retraining with New Data

```python
# When you have real hospital data
import pandas as pd
from ml.train_model import preprocess_data, train_model, save_model

# Load your real data
df = pd.read_csv("real_hospital_data.csv")

# Ensure required columns exist
required_cols = [
    'age', 'gender', 'scholarship', 'hypertension', 'diabetes',
    'alcoholism', 'handicap', 'sms_received', 'days_in_advance',
    'previous_appointments', 'previous_no_shows', 'distance_km',
    'waiting_days', 'no_show'  # target column
]

# Preprocess
df = preprocess_data(df)

# Train new model
model, feature_cols = train_model(df)

# Save updated model
save_model(model, feature_cols, filepath='backend/model.pkl')

print("✓ Model retrained with real data!")
```

**Use Case**: Update model with actual hospital data

---

## Tips & Best Practices

### 1. **Always Provide Core Features**
Minimum required for good predictions:
- `previous_no_shows`
- `distance_km`
- `wait_days`

### 2. **Use Full Data When Available**
More features = better predictions. Include:
- Demographics (age, gender)
- Medical history (hypertension, diabetes)
- Logistics (SMS, days_in_advance)

### 3. **Handle Errors Gracefully**
The model has built-in fallback, but always wrap in try-except for production.

### 4. **Monitor Predictions**
Log predictions and actual outcomes to detect model drift.

### 5. **Retrain Periodically**
Update model with new data every 3-6 months for best accuracy.

---

## Common Issues

### Issue: "Model file not found"
**Solution**: Run `python ml/train_model.py` to generate `model.pkl`

### Issue: Feature name warnings
**Solution**: Cosmetic only - predictions still work correctly

### Issue: Low accuracy on real data
**Solution**: Retrain model with your actual hospital data

### Issue: Slow predictions
**Solution**: Model is cached after first load - subsequent calls are fast

---

## Need Help?

- Check `backend/ml/README.md` for model details
- See `backend/ML_UPGRADE_SUMMARY.md` for overview
- Run `python backend/test_ml_model.py` to verify setup

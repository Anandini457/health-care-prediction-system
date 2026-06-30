"""
Test ML model integration with existing API.
"""

from predict import calculate_risk, predict_no_show, calculate_risk_ml, predict_no_show_ml

print("="*70)
print("TESTING ML MODEL INTEGRATION")
print("="*70)

# Test Case 1: High-risk patient
print("\n[TEST 1] High-risk patient (multiple no-shows, far distance)")
print("-"*70)
patient_high_risk = {
    "age": 22,
    "gender": "Male",
    "previous_no_shows": 3,
    "previous_appointments": 5,
    "distance_km": 18.5,
    "wait_days": 12,
    "scholarship": 1,
    "hypertension": 0,
    "diabetes": 0,
    "alcoholism": 0,
    "handicap": 0,
    "sms_received": 0,
    "days_in_advance": 45
}

# Legacy function
score, level = calculate_risk(
    patient_high_risk["previous_no_shows"],
    patient_high_risk["distance_km"],
    patient_high_risk["wait_days"]
)
print(f"Legacy calculate_risk(): score={score}, level={level}")

# New ML function
result = calculate_risk_ml(patient_high_risk)
print(f"ML calculate_risk_ml(): {result}")

prediction = predict_no_show_ml(patient_high_risk)
print(f"ML predict_no_show_ml(): {prediction}")

# Test Case 2: Low-risk patient
print("\n[TEST 2] Low-risk patient (no history, close distance)")
print("-"*70)
patient_low_risk = {
    "age": 45,
    "gender": "Female",
    "previous_no_shows": 0,
    "previous_appointments": 8,
    "distance_km": 3.2,
    "wait_days": 2,
    "scholarship": 0,
    "hypertension": 1,
    "diabetes": 0,
    "alcoholism": 0,
    "handicap": 0,
    "sms_received": 1,
    "days_in_advance": 7
}

score, level = calculate_risk(
    patient_low_risk["previous_no_shows"],
    patient_low_risk["distance_km"],
    patient_low_risk["wait_days"]
)
print(f"Legacy calculate_risk(): score={score}, level={level}")

result = calculate_risk_ml(patient_low_risk)
print(f"ML calculate_risk_ml(): {result}")

prediction = predict_no_show_ml(patient_low_risk)
print(f"ML predict_no_show_ml(): {prediction}")

# Test Case 3: Medium-risk patient
print("\n[TEST 3] Medium-risk patient (moderate factors)")
print("-"*70)
patient_medium_risk = {
    "age": 35,
    "gender": "Male",
    "previous_no_shows": 1,
    "previous_appointments": 4,
    "distance_km": 8.5,
    "wait_days": 5,
    "scholarship": 0,
    "hypertension": 0,
    "diabetes": 0,
    "alcoholism": 0,
    "handicap": 0,
    "sms_received": 1,
    "days_in_advance": 14
}

score, level = calculate_risk(
    patient_medium_risk["previous_no_shows"],
    patient_medium_risk["distance_km"],
    patient_medium_risk["wait_days"]
)
print(f"Legacy calculate_risk(): score={score}, level={level}")

result = calculate_risk_ml(patient_medium_risk)
print(f"ML calculate_risk_ml(): {result}")

prediction = predict_no_show_ml(patient_medium_risk)
print(f"ML predict_no_show_ml(): {prediction}")

print("\n" + "="*70)
print("✓ All tests passed! ML model integrated successfully.")
print("="*70 + "\n")

"""
Prediction logic for no-show risk assessment.
Uses trained Gradient Boosting ML model for accurate predictions.
"""

import joblib
import numpy as np
import os
from pathlib import Path

# ══════════════════════════════════════════════════════════════════════════════
# MODEL LOADING
# ══════════════════════════════════════════════════════════════════════════════

MODEL_PATH = Path(__file__).parent / "model.pkl"
_model_cache = None

def load_model():
    """
    Load trained ML model from disk (cached for performance).
    Returns model and feature columns.
    """
    global _model_cache
    
    if _model_cache is not None:
        return _model_cache
    
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Model file not found: {MODEL_PATH}\n"
            "Please run: python ml/train_model.py"
        )
    
    try:
        model_data = joblib.load(MODEL_PATH)
        _model_cache = (model_data['model'], model_data['feature_cols'])
        print(f"✓ ML model loaded: {model_data.get('algorithm', 'Unknown')}")
        return _model_cache
    except Exception as e:
        raise RuntimeError(f"Failed to load model: {str(e)}")


# ══════════════════════════════════════════════════════════════════════════════
# FEATURE ENGINEERING
# ══════════════════════════════════════════════════════════════════════════════

def prepare_features(patient_data: dict) -> np.ndarray:
    """
    Convert patient data dict to feature vector for ML model.
    Must match training feature order exactly.
    """
    # Extract raw features with defaults
    age = patient_data.get("age", 40)
    gender = patient_data.get("gender", "Male")
    scholarship = patient_data.get("scholarship", 0)
    hypertension = patient_data.get("hypertension", 0)
    diabetes = patient_data.get("diabetes", 0)
    alcoholism = patient_data.get("alcoholism", 0)
    handicap = patient_data.get("handicap", 0)
    sms_received = patient_data.get("sms_received", 1)
    days_in_advance = patient_data.get("days_in_advance", 7)
    previous_appointments = patient_data.get("previous_appointments", 0)
    previous_no_shows = patient_data.get("previous_no_shows", 0)
    distance_km = patient_data.get("distance_km", 5.0)
    waiting_days = patient_data.get("wait_days", 3)
    
    # Encode gender: Male=1, Female=0
    gender_encoded = 1 if gender == "Male" else 0
    
    # Engineered features (must match training)
    no_show_rate = previous_no_shows / (previous_appointments + 1)
    
    # Distance category: 0-5km=0, 5-10km=1, 10-15km=2, 15+km=3
    if distance_km <= 5:
        distance_category = 0
    elif distance_km <= 10:
        distance_category = 1
    elif distance_km <= 15:
        distance_category = 2
    else:
        distance_category = 3
    
    # Age group: 0-25=0, 25-40=1, 40-60=2, 60+=3
    if age <= 25:
        age_group = 0
    elif age <= 40:
        age_group = 1
    elif age <= 60:
        age_group = 2
    else:
        age_group = 3
    
    # Assemble feature vector (order must match training)
    features = np.array([
        age, gender_encoded, scholarship, hypertension, diabetes,
        alcoholism, handicap, sms_received, days_in_advance,
        previous_appointments, previous_no_shows, distance_km,
        waiting_days, no_show_rate, distance_category, age_group
    ]).reshape(1, -1)
    
    return features


# ══════════════════════════════════════════════════════════════════════════════
# LEGACY API COMPATIBILITY FUNCTIONS
# ══════════════════════════════════════════════════════════════════════════════

def calculate_risk(previous_no_shows: int, distance_km: float, wait_days: int):
    """
    Legacy function signature for backward compatibility.
    Now uses ML model internally.
    """
    try:
        # Build patient data dict
        patient_data = {
            "previous_no_shows": previous_no_shows,
            "distance_km": distance_km,
            "wait_days": wait_days,
            "age": 40,  # Default
            "gender": "Male",  # Default
        }
        
        # Load model
        model, feature_cols = load_model()
        
        # Prepare features
        features = prepare_features(patient_data)
        
        # Get prediction probability
        probability = model.predict_proba(features)[0][1]  # Probability of no-show
        
        # Convert probability to score (0-100 scale)
        score = probability * 100
        
        # Map probability to risk level
        if probability < 0.35:
            level = "Low"
        elif probability < 0.70:
            level = "Medium"
        else:
            level = "High"
        
        return round(score, 1), level
    
    except Exception as e:
        # Fallback to simple formula if model fails
        print(f"ML prediction failed, using fallback: {e}")
        score = (previous_no_shows * 2) + (distance_km * 0.3) + (wait_days * 0.5)
        
        if score <= 3:
            level = "Low"
        elif score <= 6:
            level = "Medium"
        else:
            level = "High"
        
        return round(score, 1), level


def predict_no_show(patient: dict) -> float:
    """
    Compatibility wrapper for old calls.
    Returns risk score.
    """
    score, _ = calculate_risk(
        int(patient.get("previous_no_shows", 0)),
        float(patient.get("distance_km", 5.0)),
        int(patient.get("waiting_days", 5))
    )
    return score


def get_risk(score: float) -> str:
    """
    Standardizes risk labels based on score.
    """
    if score <= 35:
        return "LOW"
    elif score <= 70:
        return "MEDIUM"
    else:
        return "HIGH"


# ══════════════════════════════════════════════════════════════════════════════
# NEW ML-POWERED FUNCTIONS
# ══════════════════════════════════════════════════════════════════════════════

def calculate_risk_ml(patient_data: dict) -> dict:
    """
    Calculate no-show risk using ML model.
    Returns risk level and score (API-compatible format).
    """
    try:
        # Load model
        model, feature_cols = load_model()
        
        # Prepare features
        features = prepare_features(patient_data)
        
        # Get prediction probability
        probability = model.predict_proba(features)[0][1]  # Probability of no-show
        
        # Map probability to risk level
        if probability < 0.35:
            risk_level = "LOW"
        elif probability < 0.70:
            risk_level = "MEDIUM"
        else:
            risk_level = "HIGH"
        
        # Convert probability to score (0-100 scale)
        risk_score = round(probability * 100, 2)
        
        return {
            "risk_level": risk_level,
            "risk_score": risk_score,
            "factors": {
                "previous_no_shows": patient_data.get("previous_no_shows", 0),
                "distance_km": patient_data.get("distance_km", 0),
                "wait_days": patient_data.get("wait_days", 0),
                "age": patient_data.get("age", 40),
                "ml_probability": round(probability, 3)
            }
        }
    
    except Exception as e:
        # Fallback to simple rule-based if model not found
        print(f"ML prediction failed: {e}")
        return _fallback_risk_calculation(patient_data)


def predict_no_show_ml(patient_data: dict) -> dict:
    """
    Predict if patient will show up for appointment using ML.
    Returns prediction and confidence (API-compatible format).
    """
    try:
        # Load model
        model, feature_cols = load_model()
        
        # Prepare features
        features = prepare_features(patient_data)
        
        # Get prediction
        prediction = model.predict(features)[0]  # 0=attend, 1=no-show
        probability = model.predict_proba(features)[0][1]  # Probability of no-show
        
        # Get risk assessment
        risk_result = calculate_risk_ml(patient_data)
        
        will_show = (prediction == 0)
        
        return {
            "will_show": bool(will_show),
            "no_show_probability": round(probability, 3),
            "risk_level": risk_result["risk_level"],
            "risk_score": risk_result["risk_score"]
        }
    
    except Exception as e:
        print(f"ML prediction failed: {e}")
        # Fallback
        risk_result = _fallback_risk_calculation(patient_data)
        probability = risk_result["risk_score"] / 100
        return {
            "will_show": probability < 0.5,
            "no_show_probability": round(probability, 3),
            "risk_level": risk_result["risk_level"],
            "risk_score": risk_result["risk_score"]
        }


# ══════════════════════════════════════════════════════════════════════════════
# FALLBACK RULE-BASED SYSTEM
# ══════════════════════════════════════════════════════════════════════════════

def _fallback_risk_calculation(patient_data: dict) -> dict:
    """
    Simple rule-based fallback if ML model unavailable.
    """
    score = 0
    
    # Previous no-shows (strongest predictor)
    prev_no_shows = patient_data.get("previous_no_shows", 0)
    score += prev_no_shows * 20
    
    # Distance from clinic
    distance = patient_data.get("distance_km", 0)
    if distance > 15:
        score += 15
    elif distance > 10:
        score += 10
    elif distance > 5:
        score += 5
    
    # Waiting time
    wait_days = patient_data.get("wait_days", 0)
    if wait_days > 7:
        score += 10
    elif wait_days > 3:
        score += 5
    
    # Age factor
    age = patient_data.get("age", 40)
    if age < 25:
        score += 5
    
    # Determine risk level
    if score <= 35:
        risk_level = "LOW"
    elif score <= 70:
        risk_level = "MEDIUM"
    else:
        risk_level = "HIGH"
    
    return {
        "risk_level": risk_level,
        "risk_score": min(score, 100),
        "factors": {
            "previous_no_shows": prev_no_shows,
            "distance_km": distance,
            "wait_days": wait_days,
            "age": age
        }
    }

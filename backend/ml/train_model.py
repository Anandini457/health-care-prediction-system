"""
Healthcare No-Show Prediction - ML Training Pipeline
Uses GradientBoostingClassifier to predict patient no-show probability
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import joblib
import os

# ══════════════════════════════════════════════════════════════════════════════
# STEP 1: Generate Synthetic Healthcare Dataset
# ══════════════════════════════════════════════════════════════════════════════

def generate_training_data(n_samples=5000):
    """
    Generate synthetic healthcare appointment data for training.
    Features match real-world no-show prediction scenarios.
    """
    np.random.seed(42)
    
    data = {
        # Demographics
        'age': np.random.randint(18, 85, n_samples),
        'gender': np.random.choice(['Male', 'Female'], n_samples),
        
        # Medical conditions (binary)
        'scholarship': np.random.choice([0, 1], n_samples, p=[0.7, 0.3]),
        'hypertension': np.random.choice([0, 1], n_samples, p=[0.75, 0.25]),
        'diabetes': np.random.choice([0, 1], n_samples, p=[0.8, 0.2]),
        'alcoholism': np.random.choice([0, 1], n_samples, p=[0.85, 0.15]),
        'handicap': np.random.choice([0, 1, 2, 3, 4], n_samples, p=[0.85, 0.08, 0.04, 0.02, 0.01]),
        
        # Appointment logistics
        'sms_received': np.random.choice([0, 1], n_samples, p=[0.3, 0.7]),
        'days_in_advance': np.random.randint(0, 180, n_samples),
        'previous_appointments': np.random.randint(0, 20, n_samples),
        'previous_no_shows': np.random.randint(0, 8, n_samples),
        'distance_km': np.random.uniform(0.5, 25, n_samples).round(1),
        'waiting_days': np.random.randint(1, 30, n_samples),
    }
    
    df = pd.DataFrame(data)
    
    # ──────────────────────────────────────────────────────────────────────────
    # Generate realistic no_show target based on feature correlations
    # ──────────────────────────────────────────────────────────────────────────
    
    no_show_prob = (
        0.15  # Base probability
        + (df['previous_no_shows'] * 0.08)  # Strong predictor
        + (df['distance_km'] / 100)  # Distance matters
        + (df['waiting_days'] / 100)  # Long waits increase no-shows
        + (df['days_in_advance'] / 500)  # Far future appointments
        - (df['sms_received'] * 0.12)  # SMS reminders help
        - (df['previous_appointments'] * 0.01)  # Loyal patients show up
        + ((df['age'] < 25).astype(int) * 0.08)  # Young patients less reliable
        + (df['scholarship'] * 0.05)  # Socioeconomic factor
    )
    
    # Clip probabilities to [0, 1] and generate binary outcome
    no_show_prob = np.clip(no_show_prob, 0, 1)
    df['no_show'] = (np.random.random(n_samples) < no_show_prob).astype(int)
    
    print(f"✓ Generated {n_samples} training samples")
    print(f"  No-show rate: {df['no_show'].mean():.1%}")
    
    return df


# ══════════════════════════════════════════════════════════════════════════════
# STEP 2: Preprocessing Pipeline
# ══════════════════════════════════════════════════════════════════════════════

def preprocess_data(df):
    """
    Prepare data for ML model training.
    - Encode categorical variables
    - Handle missing values
    - Feature engineering
    """
    df = df.copy()
    
    # Encode gender: Male=1, Female=0
    df['gender_encoded'] = (df['gender'] == 'Male').astype(int)
    
    # Feature engineering: no-show rate
    df['no_show_rate'] = df['previous_no_shows'] / (df['previous_appointments'] + 1)
    
    # Feature engineering: distance category
    df['distance_category'] = pd.cut(df['distance_km'], 
                                      bins=[0, 5, 10, 15, 100], 
                                      labels=[0, 1, 2, 3]).astype(int)
    
    # Feature engineering: age group
    df['age_group'] = pd.cut(df['age'], 
                              bins=[0, 25, 40, 60, 100], 
                              labels=[0, 1, 2, 3]).astype(int)
    
    print("✓ Preprocessing complete")
    return df


# ══════════════════════════════════════════════════════════════════════════════
# STEP 3: Model Training
# ══════════════════════════════════════════════════════════════════════════════

def train_model(df):
    """
    Train GradientBoostingClassifier for no-show prediction.
    Returns trained model and feature names.
    """
    # Define feature columns (must match prediction input)
    feature_cols = [
        'age', 'gender_encoded', 'scholarship', 'hypertension', 'diabetes',
        'alcoholism', 'handicap', 'sms_received', 'days_in_advance',
        'previous_appointments', 'previous_no_shows', 'distance_km',
        'waiting_days', 'no_show_rate', 'distance_category', 'age_group'
    ]
    
    X = df[feature_cols]
    y = df['no_show']
    
    # Train/test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"\n{'='*70}")
    print("TRAINING GRADIENT BOOSTING CLASSIFIER")
    print(f"{'='*70}")
    print(f"Training samples: {len(X_train)}")
    print(f"Test samples: {len(X_test)}")
    print(f"Features: {len(feature_cols)}")
    
    # Initialize and train model
    model = GradientBoostingClassifier(
        n_estimators=100,
        learning_rate=0.1,
        max_depth=5,
        min_samples_split=20,
        min_samples_leaf=10,
        subsample=0.8,
        random_state=42,
        verbose=0
    )
    
    model.fit(X_train, y_train)
    
    # ──────────────────────────────────────────────────────────────────────────
    # Evaluation
    # ──────────────────────────────────────────────────────────────────────────
    
    y_pred_train = model.predict(X_train)
    y_pred_test = model.predict(X_test)
    
    train_acc = accuracy_score(y_train, y_pred_train)
    test_acc = accuracy_score(y_test, y_pred_test)
    
    print(f"\n{'─'*70}")
    print("MODEL PERFORMANCE")
    print(f"{'─'*70}")
    print(f"Training Accuracy: {train_acc:.2%}")
    print(f"Test Accuracy:     {test_acc:.2%}")
    
    print(f"\n{'─'*70}")
    print("CLASSIFICATION REPORT (Test Set)")
    print(f"{'─'*70}")
    print(classification_report(y_test, y_pred_test, 
                                target_names=['Will Attend', 'Will No-Show']))
    
    print(f"\n{'─'*70}")
    print("CONFUSION MATRIX")
    print(f"{'─'*70}")
    cm = confusion_matrix(y_test, y_pred_test)
    print(f"True Negatives:  {cm[0,0]:4d}  |  False Positives: {cm[0,1]:4d}")
    print(f"False Negatives: {cm[1,0]:4d}  |  True Positives:  {cm[1,1]:4d}")
    
    # Feature importance
    print(f"\n{'─'*70}")
    print("TOP 10 FEATURE IMPORTANCE")
    print(f"{'─'*70}")
    feature_importance = pd.DataFrame({
        'feature': feature_cols,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    for idx, row in feature_importance.head(10).iterrows():
        print(f"{row['feature']:25s} {row['importance']:.4f}")
    
    return model, feature_cols


# ══════════════════════════════════════════════════════════════════════════════
# STEP 4: Save Model
# ══════════════════════════════════════════════════════════════════════════════

def save_model(model, feature_cols, filepath='../model.pkl'):
    """
    Save trained model and metadata using joblib.
    """
    model_data = {
        'model': model,
        'feature_cols': feature_cols,
        'version': '1.0',
        'algorithm': 'GradientBoostingClassifier'
    }
    
    joblib.dump(model_data, filepath)
    print(f"\n{'='*70}")
    print(f"✓ Model saved to: {filepath}")
    print(f"{'='*70}\n")


# ══════════════════════════════════════════════════════════════════════════════
# MAIN EXECUTION
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("\n" + "="*70)
    print("HEALTHCARE NO-SHOW PREDICTION - ML TRAINING PIPELINE")
    print("="*70 + "\n")
    
    # Step 1: Generate data
    df = generate_training_data(n_samples=5000)
    
    # Step 2: Preprocess
    df = preprocess_data(df)
    
    # Step 3: Train model
    model, feature_cols = train_model(df)
    
    # Step 4: Save model
    save_model(model, feature_cols, filepath='../model.pkl')
    
    print("✓ Training pipeline complete!")
    print("  Model ready for production use in predict.py\n")

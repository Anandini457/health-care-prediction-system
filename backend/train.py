import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import train_test_split, cross_val_score
import joblib
import os

def train_model():
    """Upgraded training script: uses Gradient Boosting with validation."""
    current_dir = os.path.dirname(__file__)
    data_path = os.path.join(current_dir, 'data.csv')
    
    if not os.path.exists(data_path):
        print("data.csv not found.")
        return
    
    print("Loading data...")
    df = pd.read_csv(data_path)
    
    # Features and Target
    X = df[['age', 'gender', 'scholarship', 'hypertension', 'diabetes', 
            'alcoholism', 'handicap', 'sms_received', 'days_in_advance']]
    y = df['no_show']
    
    # Model: Upgrade from Random Forest to Gradient Boosting for potentially better precision
    print("Training Upgraded Gradient Boosting model...")
    model = GradientBoostingClassifier(
        n_estimators=200, 
        learning_rate=0.1,
        max_depth=4, 
        random_state=42
    )
    
    # Quick cross-validation to show improved process
    scores = cross_val_score(model, X, y, cv=3)
    print(f"Cross-validation accuracy: {scores.mean():.2f} (+/- {scores.std():.2f})")
    
    model.fit(X, y)
    
    model_path = os.path.join(current_dir, 'model.pkl')
    joblib.dump(model, model_path)
    print(f"Upgraded model saved to {model_path}")

if __name__ == "__main__":
    train_model()

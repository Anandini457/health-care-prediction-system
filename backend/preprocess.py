import pandas as pd

def preprocess_data(data_dict: dict) -> pd.DataFrame:
    """
    Converts raw dictionary into a format suitable for the model.
    In a real scenario, more complex transformations would happen here.
    """
    df = pd.DataFrame([data_dict])
    # Ensure order of columns matches training data
    cols = ['age', 'gender', 'scholarship', 'hypertension', 'diabetes', 
            'alcoholism', 'handicap', 'sms_received', 'days_in_advance']
    return df[cols]

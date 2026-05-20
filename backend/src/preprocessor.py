import os
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import joblib

BLOOD_FEATURES = [
    'WBC_Count', 'Lymphocyte_Percent', 'Monocyte_Percent', 'Neutrophil_Percent',
    'Eosinophil_Percent', 'Basophil_Percent', 'Lymphocyte_Count', 'Monocyte_Count',
    'Neutrophil_Count', 'Eosinophil_Count', 'Basophil_Count', 'RBC_Count',
    'Hemoglobin', 'Hematocrit', 'Mean_Cell_Volume', 'Mean_Cell_Hgb_Conc',
    'Mean_Cell_Hemoglobin', 'RBC_Distribution_Width', 'Platelet_Count',
    'Mean_Platelet_Volume', 'Nucleated_RBC',
]

FEATURE_MEDIANS = {
    'WBC_Count': 6.8, 'Lymphocyte_Percent': 28.0, 'Monocyte_Percent': 6.0,
    'Neutrophil_Percent': 60.0, 'Eosinophil_Percent': 2.5, 'Basophil_Percent': 0.5,
    'Lymphocyte_Count': 1.9, 'Monocyte_Count': 0.4, 'Neutrophil_Count': 4.0,
    'Eosinophil_Count': 0.17, 'Basophil_Count': 0.04, 'RBC_Count': 4.7,
    'Hemoglobin': 14.0, 'Hematocrit': 42.0, 'Mean_Cell_Volume': 89.0,
    'Mean_Cell_Hgb_Conc': 34.0, 'Mean_Cell_Hemoglobin': 30.0,
    'RBC_Distribution_Width': 12.8, 'Platelet_Count': 230.0,
    'Mean_Platelet_Volume': 10.0, 'Nucleated_RBC': 0.0,
}


def preprocess_training_data(df: pd.DataFrame, scaler_path: str):
    """Prepare training data: impute, scale, split."""
    X = df[[c for c in BLOOD_FEATURES if c in df.columns]].copy()

    # Compute and fill medians from training data
    for col in X.columns:
        X[col] = X[col].fillna(X[col].median())

    y = df['Is_Healthy']

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    X_df = pd.DataFrame(X_scaled, columns=X.columns)

    os.makedirs(os.path.dirname(scaler_path), exist_ok=True)
    joblib.dump(scaler, scaler_path)

    return train_test_split(X_df, y, test_size=0.2, random_state=42, stratify=y)


def preprocess_single_input(blood_data: dict, scaler_or_path) -> pd.DataFrame:
    """Prepare a single patient row for prediction."""
    row = {col: blood_data.get(col, FEATURE_MEDIANS.get(col, 0.0))
           for col in BLOOD_FEATURES}

    # Replace None values
    row = {k: (FEATURE_MEDIANS.get(k, 0.0) if v is None else v)
           for k, v in row.items()}

    df = pd.DataFrame([row])[BLOOD_FEATURES]
    
    if isinstance(scaler_or_path, str):
        scaler = joblib.load(scaler_or_path)
    else:
        scaler = scaler_or_path
        
    if scaler is None:
        # Fallback if no scaler provided and path invalid
        return df

    X_scaled = scaler.transform(df)
    return pd.DataFrame(X_scaled, columns=BLOOD_FEATURES)

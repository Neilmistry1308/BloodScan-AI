"""
Train XGBoost model on NHANES CBC data.
Run from the backend/ directory:  python src/train_model.py
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import joblib
from xgboost import XGBClassifier
from sklearn.metrics import (accuracy_score, f1_score,
                             roc_auc_score, classification_report)

from data_loader   import load_and_clean_xpt
from label_generator import generate_labels
from preprocessor  import preprocess_training_data, BLOOD_FEATURES

BASE    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XPT     = os.path.join(BASE, 'data', 'raw',       'CBC_L.xpt')
CSV     = os.path.join(BASE, 'data', 'processed', 'cbc_clean.csv')
MODEL   = os.path.join(BASE, 'models', 'xgb_model.pkl')
SCALER  = os.path.join(BASE, 'models', 'scaler.pkl')
IMP_OUT = os.path.join(BASE, 'models', 'feature_importances.json')


def train():
    print("=" * 55)
    print(" Blood Health Predictor - Model Training")
    print("=" * 55)

    print("\n[1/5] Loading XPT data ...")
    df = load_and_clean_xpt(XPT, CSV)

    print("[2/5] Generating labels ...")
    df = generate_labels(df)
    vc = df['Is_Healthy'].value_counts()
    print(f"      Healthy: {vc.get(1,0)}  |  Unhealthy: {vc.get(0,0)}")

    print("[3/5] Preprocessing ...")
    X_train, X_test, y_train, y_test = preprocess_training_data(df, SCALER)
    print(f"      Train: {len(X_train)}  |  Test: {len(X_test)}")

    print("[4/5] Training XGBoost ...")
    os.makedirs(os.path.join(BASE, 'models'), exist_ok=True)
    model = XGBClassifier(
        n_estimators=300,
        max_depth=6,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        n_jobs=-1,
        eval_metric='logloss',
        random_state=42,
    )
    model.fit(X_train, y_train,
              eval_set=[(X_test, y_test)],
              verbose=50)

    print("\n[5/5] Evaluating & saving ...")
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]
    acc  = accuracy_score(y_test, y_pred)
    f1   = f1_score(y_test, y_pred)
    auc  = roc_auc_score(y_test, y_prob)

    print(f"\n  Accuracy : {acc:.4f}")
    print(f"  F1-Score : {f1:.4f}")
    print(f"  ROC-AUC  : {auc:.4f}")
    print("\n" + classification_report(y_test, y_pred,
                                       target_names=['Unhealthy', 'Healthy']))

    joblib.dump(model, MODEL)

    importances = dict(zip(BLOOD_FEATURES,
                           model.feature_importances_.tolist()))
    importances = dict(sorted(importances.items(),
                               key=lambda x: x[1], reverse=True))
    with open(IMP_OUT, 'w') as f:
        json.dump(importances, f, indent=2)

    print(f"\n  Model saved    -> {MODEL}")
    print(f"  Importances    -> {IMP_OUT}")
    print("\n  Top 5 features:")
    for feat, imp in list(importances.items())[:5]:
        print(f"    {feat:<30} {imp:.4f}")
    print("\n Training complete!")


if __name__ == '__main__':
    train()

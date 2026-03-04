"""
SmartTrackAI - Model Training Script

This script trains the ML models for:
1. HR Attrition prediction (Random Forest)
2. Sprint Velocity prediction (Random Forest)

It also creates and saves SHAP explainers for each model.
"""

import pandas as pd
import numpy as np
from pathlib import Path
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report, mean_squared_error, r2_score
import shap
import warnings

warnings.filterwarnings('ignore')

# Paths
BASE_DIR = Path(__file__).parent.parent.parent
DATASETS_DIR = BASE_DIR / "datasets"
MODELS_DIR = Path(__file__).parent.parent / "ml_models"

# Ensure models directory exists
MODELS_DIR.mkdir(parents=True, exist_ok=True)


def train_attrition_model():
    """Train HR Attrition prediction model"""
    print("\n" + "=" * 50)
    print("Training HR Attrition Model")
    print("=" * 50)
    
    # Load data
    hr_path = DATASETS_DIR / "hr" / "WA_Fn-UseC_-HR-Employee-Attrition.csv"
    if not hr_path.exists():
        print(f"❌ HR dataset not found at {hr_path}")
        return None
    
    df = pd.read_csv(hr_path)
    print(f"✅ Loaded {len(df)} records from HR dataset")
    
    # Prepare features
    # Drop non-predictive columns
    drop_cols = ['EmployeeCount', 'EmployeeNumber', 'Over18', 'StandardHours']
    df = df.drop(columns=[c for c in drop_cols if c in df.columns], errors='ignore')
    
    # Encode target
    df['Attrition'] = df['Attrition'].map({'Yes': 1, 'No': 0})
    
    # Separate features and target
    X = df.drop('Attrition', axis=1)
    y = df['Attrition']
    
    # Encode categorical columns
    label_encoders = {}
    categorical_cols = X.select_dtypes(include=['object']).columns
    
    for col in categorical_cols:
        le = LabelEncoder()
        X[col] = le.fit_transform(X[col].astype(str))
        label_encoders[col] = le
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"📊 Training set: {len(X_train)}, Test set: {len(X_test)}")
    
    # Train model
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        min_samples_split=5,
        random_state=42,
        n_jobs=-1
    )
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"\n📈 Model Accuracy: {accuracy:.2%}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['No Attrition', 'Attrition']))
    
    # Create SHAP explainer
    print("\n🔍 Creating SHAP explainer...")
    explainer = shap.TreeExplainer(model)
    
    # Save model and explainer
    model_path = MODELS_DIR / "attrition_model.joblib"
    explainer_path = MODELS_DIR / "attrition_explainer.joblib"
    encoders_path = MODELS_DIR / "attrition_encoders.joblib"
    
    joblib.dump(model, model_path)
    joblib.dump(explainer, explainer_path)
    joblib.dump({'encoders': label_encoders, 'features': list(X.columns)}, encoders_path)
    
    print(f"\n✅ Model saved to {model_path}")
    print(f"✅ Explainer saved to {explainer_path}")
    
    return model


def train_velocity_model():
    """Train Sprint Velocity prediction model"""
    print("\n" + "=" * 50)
    print("Training Sprint Velocity Model")
    print("=" * 50)
    
    # Load sprint data
    sprint_path = DATASETS_DIR / "agile" / "Usergrid Sprints 36.csv"
    if not sprint_path.exists():
        print(f"❌ Sprint dataset not found at {sprint_path}")
        return None
    
    df = pd.read_csv(sprint_path)
    print(f"✅ Loaded {len(df)} sprint records")
    
    # Clean column names
    df.columns = df.columns.str.strip()
    
    # Select features for velocity prediction
    feature_cols = [
        'totalNumberOfIssues', 'completedIssuesCount', 'puntedIssues',
        'issuesNotCompletedInCurrentSprint', 'NoOfDevelopers', 'SprintLength'
    ]
    
    # Target: completed velocity
    target_cols = ['completedIssuesEstimateSum', 'completedIssuesInitialEstimateSum']
    
    # Find available columns
    available_features = [c for c in feature_cols if c in df.columns]
    available_target = None
    for t in target_cols:
        if t in df.columns:
            available_target = t
            break
    
    if not available_features or not available_target:
        print(f"❌ Required columns not found. Available: {df.columns.tolist()}")
        return None
    
    print(f"📊 Using features: {available_features}")
    print(f"📊 Target: {available_target}")
    
    # Prepare data
    X = df[available_features].fillna(0)
    y = df[available_target].fillna(0)
    
    # Remove rows with zero target
    mask = y > 0
    X = X[mask]
    y = y[mask]
    
    if len(X) < 10:
        print("⚠️ Not enough data for training. Need at least 10 samples.")
        return None
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    print(f"📊 Training set: {len(X_train)}, Test set: {len(X_test)}")
    
    # Train model
    model = RandomForestRegressor(
        n_estimators=50,
        max_depth=5,
        random_state=42,
        n_jobs=-1
    )
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test)
    mse = mean_squared_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    print(f"\n📈 Model Performance:")
    print(f"   MSE: {mse:.2f}")
    print(f"   R² Score: {r2:.2%}")
    
    # Create SHAP explainer
    print("\n🔍 Creating SHAP explainer...")
    explainer = shap.TreeExplainer(model)
    
    # Save model and explainer
    model_path = MODELS_DIR / "velocity_model.joblib"
    explainer_path = MODELS_DIR / "velocity_explainer.joblib"
    
    joblib.dump(model, model_path)
    joblib.dump(explainer, explainer_path)
    joblib.dump({'features': list(X.columns)}, MODELS_DIR / "velocity_features.joblib")
    
    print(f"\n✅ Model saved to {model_path}")
    print(f"✅ Explainer saved to {explainer_path}")
    
    return model


def main():
    print("\n🚀 SmartTrackAI Model Training")
    print("================================\n")
    
    # Train attrition model
    attrition_model = train_attrition_model()
    
    # Train velocity model
    velocity_model = train_velocity_model()
    
    print("\n" + "=" * 50)
    print("Training Complete!")
    print("=" * 50)
    
    if attrition_model:
        print("✅ Attrition model trained and saved")
    else:
        print("❌ Attrition model training failed")
    
    if velocity_model:
        print("✅ Velocity model trained and saved")
    else:
        print("❌ Velocity model training failed")
    
    print(f"\nModels saved to: {MODELS_DIR}")


if __name__ == "__main__":
    main()

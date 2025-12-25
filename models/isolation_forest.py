import json
import pandas as pd
from sklearn.ensemble import IsolationForest
import joblib
import os

# Paths
FEATURES_PATH = "data/processed/features.json"
MODEL_PATH = "models/isolation_forest_model.pkl"

def train_isolation_forest():
    # Load features
    with open(FEATURES_PATH, "r") as f:
        features = json.load(f)

    df = pd.DataFrame(features)

    # Initialize Isolation Forest
    model = IsolationForest(
        n_estimators=200,
        contamination=0.15,   # expected anomaly proportion
        random_state=42
    )

    # Train model
    model.fit(df)

    # Save model
    os.makedirs("models", exist_ok=True)
    joblib.dump(model, MODEL_PATH)

    print("Isolation Forest model trained and saved.")
    return model, df

def detect_anomalies(model, df):
    # -1 = anomaly, 1 = normal
    predictions = model.predict(df)
    scores = model.decision_function(df)

    df["anomaly"] = predictions
    df["anomaly_score"] = scores

    return df

if __name__ == "__main__":
    model, df = train_isolation_forest()
    results = detect_anomalies(model, df)

    # Save results
    results.to_csv("data/processed/iforest_results.csv", index=False)
    print("Anomaly detection complete. Results saved.")

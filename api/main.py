from fastapi import FastAPI
import pandas as pd
import joblib
import torch

from features.extract_features import extract_features
from explainability.shap_utils import explain_instance
from rule_engine.rule_generator import generate_rule
from models.autoencoder import AutoEncoder

app = FastAPI(
    title="ML-WAF Anomaly Detection API",
    version="0.1.0"
)

# -----------------------------
# Load Models at Startup
# -----------------------------

# Isolation Forest (Tier-1)
iforest = joblib.load("models/isolation_forest_model.pkl")

# Autoencoder (Tier-2)
device = "cuda" if torch.cuda.is_available() else "cpu"
autoencoder = AutoEncoder(input_dim=6).to(device)
autoencoder.load_state_dict(
    torch.load("models/autoencoder_model.pt", map_location=device)
)
autoencoder.eval()

# Known high-risk keywords (WAF-style heuristic)
SQL_KEYWORDS = ["select", "union", "drop", "or", "and"]

# -----------------------------
# API Endpoint
# -----------------------------

@app.post("/analyze")
def analyze_request(request: dict):
    """
    Expected request format:
    {
      "method": "POST",
      "endpoint": "/login",
      "payload": "username=admin' OR 1=1 --"
    }
    """

    # -----------------------------
    # 1. Feature Extraction
    # -----------------------------
    features = extract_features(request)
    df = pd.DataFrame([features])

    # -----------------------------
    # 2. Tier-1: Isolation Forest
    # -----------------------------
    anomaly_pred = iforest.predict(df)[0]           # -1 = anomaly, 1 = normal
    anomaly_score = iforest.decision_function(df)[0]

    # -----------------------------
    # 3. Heuristic Backup (Known Attacks)
    # -----------------------------
    payload_lower = request.get("payload", "").lower()
    known_attack = any(keyword in payload_lower for keyword in SQL_KEYWORDS)

    # Final anomaly decision (Hybrid)
    is_anomalous = (anomaly_pred == -1) or known_attack

    # -----------------------------
    # 4. Tier-2: Autoencoder (only if suspicious)
    # -----------------------------
    reconstruction_error = 0.0
    if is_anomalous:
        X = torch.tensor(df.values, dtype=torch.float32).to(device)
        with torch.no_grad():
            recon = autoencoder(X)
            reconstruction_error = torch.mean((X - recon) ** 2).item()

    # -----------------------------
    # 5. Explainability (SHAP)
    # -----------------------------
    explanation = explain_instance(df, 0)

    # -----------------------------
    # 6. Rule Recommendation
    # -----------------------------
    rule_output = generate_rule(
        features=features,
        anomaly_score=anomaly_score,
        reconstruction_error=reconstruction_error
    )

    # -----------------------------
    # 7. Final Response
    # -----------------------------
    return {
        "anomaly": "YES" if is_anomalous else "NO",
        "anomaly_score": round(anomaly_score, 4),
        "reconstruction_error": round(reconstruction_error, 4),
        "known_attack_pattern": known_attack,
        "explanation": explanation,
        "rule_recommendation": rule_output
    }

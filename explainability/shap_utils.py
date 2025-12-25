import shap
import pandas as pd
import joblib

MODEL_PATH = "models/isolation_forest_model.pkl"

def load_model():
    return joblib.load(MODEL_PATH)

def explain_instance(feature_df, instance_index=0):
    """
    feature_df: pandas DataFrame of features
    instance_index: index of the request to explain
    """
    model = load_model()

    # SHAP explainer for tree-based models
    explainer = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(feature_df)

    # Return SHAP values for a single instance
    instance_shap = shap_values[instance_index]
    instance_features = feature_df.iloc[instance_index]

    explanation = {
        feature: float(value)
        for feature, value in zip(feature_df.columns, instance_shap)
    }

    return explanation

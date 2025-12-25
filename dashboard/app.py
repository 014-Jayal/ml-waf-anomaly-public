import streamlit as st
import requests

st.set_page_config(page_title="ML-WAF Dashboard", layout="wide")

st.title("🛡️ ML-Enabled WAF Anomaly Detection")

st.sidebar.header("Test HTTP Request")

endpoint = st.sidebar.text_input("Endpoint", "/login")
payload = st.sidebar.text_area(
    "Payload",
    "username=admin' OR 1=1 --"
)

if st.sidebar.button("Analyze Request"):
    response = requests.post(
        "http://127.0.0.1:8000/analyze",
        json={
            "method": "POST",
            "endpoint": endpoint,
            "payload": payload
        }
    )

    result = response.json()

    st.subheader("🚨 Detection Result")
    st.json(result)

    st.subheader("📊 Feature Contribution (Explainability)")
    st.bar_chart(result["explanation"])

    st.subheader("🧾 Recommended WAF Rules")
    for rule in result["rule_recommendation"]["recommended_rules"]:
        st.code(rule)

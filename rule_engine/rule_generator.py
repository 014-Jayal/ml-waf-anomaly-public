def generate_rule(features, anomaly_score, reconstruction_error):
    rules = []
    explanation = []

    # SQL Injection Rule (more demo-friendly)
    if features.get("sql_keyword_count", 0) >= 1:
        rules.append(
            "SecRule ARGS \"@rx (?i)(select|union|drop|or|and)\" "
            "\"id:1001,phase:2,deny,msg:'SQL Injection Detected'\""
        )
        explanation.append("SQL injection pattern detected in request payload")

    # High entropy payload
    if features.get("entropy", 0) > 3.5:
        rules.append(
            "SecRule REQUEST_BODY \"@rx .\" "
            "\"id:1002,phase:2,deny,msg:'High entropy payload detected'\""
        )
        explanation.append("Payload entropy exceeds normal baseline")

    # ML-based anomaly confirmation
    if anomaly_score < -0.05 or reconstruction_error > 1.0:
        explanation.append("ML models indicate anomalous behavior")

    return {
        "recommended_rules": rules,
        "explanation": explanation,
        "confidence": round(abs(anomaly_score) + reconstruction_error, 2)
    }

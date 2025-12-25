def generate_rule(features, anomaly_score, reconstruction_error):
    rules = []
    explanation = []

    if features.get("sql_keyword_count", 0) > 2:
        rules.append(
            "SecRule ARGS \"@rx (?i)(select|union|drop|or|and)\" "
            "\"id:1001,phase:2,deny,msg:'SQL Injection Detected'\""
        )
        explanation.append("High SQL keyword frequency detected")

    if features.get("entropy", 0) > 4.0:
        rules.append(
            "SecRule REQUEST_BODY \"@rx .\" "
            "\"id:1002,phase:2,deny,msg:'High entropy payload detected'\""
        )
        explanation.append("Payload entropy unusually high")

    if anomaly_score < -0.2 or reconstruction_error > 0.05:
        explanation.append("ML models indicate anomalous behavior")

    return {
        "recommended_rules": rules,
        "explanation": explanation,
        "confidence": round(abs(anomaly_score) + reconstruction_error, 2)
    }

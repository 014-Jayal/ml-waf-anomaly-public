import json
import math
from collections import Counter

SQL_KEYWORDS = ["select", "union", "drop", "or", "and"]

def entropy(s):
    counts = Counter(s)
    total = len(s)
    return -sum((count/total) * math.log2(count/total) for count in counts.values())

def extract_features(log):
    payload = log["payload"].lower()

    features = {
        "url_length": len(log["endpoint"]),
        "payload_length": len(payload),
        "num_params": payload.count("&") + 1,
        "special_char_count": sum(not c.isalnum() for c in payload),
        "sql_keyword_count": sum(payload.count(k) for k in SQL_KEYWORDS),
        "entropy": entropy(payload)
    }

    return features

with open("data/raw/synthetic/http_logs.json") as f:
    logs = json.load(f)

feature_vectors = [extract_features(log) for log in logs]

with open("data/processed/features.json", "w") as f:
    json.dump(feature_vectors, f, indent=2)

print("Features extracted and saved.")

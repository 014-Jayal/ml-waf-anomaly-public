import random
import time
import json

SQL_PAYLOADS = [
    "' OR 1=1 --",
    "' UNION SELECT * FROM users --",
    "'; DROP TABLE users; --"
]

NORMAL_ENDPOINTS = ["/login", "/home", "/products", "/api/items"]

def generate_request(normal=True):
    if normal:
        payload = "username=john&password=doe"
        endpoint = random.choice(NORMAL_ENDPOINTS)
    else:
        payload = random.choice(SQL_PAYLOADS)
        endpoint = "/login"

    return {
        "method": "POST",
        "endpoint": endpoint,
        "payload": payload,
        "timestamp": time.time(),
        "ip": f"192.168.1.{random.randint(1,50)}"
    }

logs = []

# Normal traffic
for _ in range(100):
    logs.append(generate_request(normal=True))

# Anomalous traffic
for _ in range(20):
    logs.append(generate_request(normal=False))

with open("data/raw/synthetic/http_logs.json", "w") as f:
    json.dump(logs, f, indent=2)

print("Synthetic traffic generated.")

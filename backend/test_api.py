import requests
import json

api_url = "http://localhost:5000/predict"

test_messages = [
    "I love this product",
    "Worst experience ever",
    "This is very bad",
]

print("=== TESTING API DIRECTLY ===\n")
for msg in test_messages:
    print(f"Input: '{msg}'")
    try:
        resp = requests.post(api_url, json={"message": msg})
        result = resp.json()
        print(f"  Response: {json.dumps(result, indent=2)}")
    except Exception as e:
        print(f"  Error: {e}")
    print()

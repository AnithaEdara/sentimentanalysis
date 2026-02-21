#!/usr/bin/env python3
import json
import urllib.request
import jwt

BASE = 'http://localhost:5000'

def post(path, payload, token=None):
    data = json.dumps(payload).encode('utf-8')
    headers = {"Content-Type": "application/json"}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    req = urllib.request.Request(BASE + path, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req) as res:
            return json.loads(res.read().decode('utf-8'))
    except Exception as e:
        print(f"ERROR on {path}: {e}")
        return None

# Step 1: Login
print("=== Step 1: Login as demo_customer ===")
login_res = post('/login', {'username': 'demo_customer', 'password': 'custpass'})
if not login_res:
    exit(1)
print(f"Login response: {json.dumps(login_res, indent=2)}")
token = login_res['token']
print(f"Token: {token}")

# Decode locally to inspect
try:
    payload = jwt.decode(token, 'dev-secret-key', algorithms=['HS256'])
    print(f"Decoded payload: {payload}")
except Exception as e:
    print(f"Decode error: {e}")
    payload = {}

# Step 2: Call /predict with JWT
print("\n=== Step 2: Call /predict with JWT token ===")
predict_res = post('/predict', {'message': 'This is a test sentiment.'}, token=token)
if predict_res:
    print(f"Predict response: {json.dumps(predict_res, indent=2)}")
    if 'saved' in predict_res:
        print(f"Saved message user_id: {predict_res['saved'].get('user_id')}")

# Step 3: Call /my-history to fetch user's messages
print("\n=== Step 3: Call /my-history ===")
my_hist_req = urllib.request.Request(BASE + '/my-history', headers={'Authorization': f'Bearer {token}'})
try:
    with urllib.request.urlopen(my_hist_req) as res:
        my_hist = json.loads(res.read().decode('utf-8'))
        print(f"My history: {json.dumps(my_hist, indent=2)}")
except Exception as e:
    print(f"ERROR on /my-history: {e}")

# Step 4: Call /admin-dashboard as admin
print("\n=== Step 4: Login as demo_admin ===")
admin_login = post('/login', {'username': 'demo_admin', 'password': 'adminpass'})
if admin_login:
    admin_token = admin_login['token']
    print(f"Admin token obtained")
    
    print("\n=== Step 5: Call /admin-dashboard ===")
    admin_req = urllib.request.Request(BASE + '/admin-dashboard', headers={'Authorization': f'Bearer {admin_token}'})
    try:
        with urllib.request.urlopen(admin_req) as res:
            admin_dash = json.loads(res.read().decode('utf-8'))
            print(f"Admin dashboard: {json.dumps(admin_dash, indent=2)}")
    except Exception as e:
        print(f"ERROR on /admin-dashboard: {e}")

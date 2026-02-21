import json
import urllib.request

BASE = 'http://localhost:5000'

def post(path, payload):
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(BASE+path, data=data, headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req) as res:
        return res.read().decode('utf-8')

users = [
    {'username':'demo_admin','password':'adminpass','role':'admin'},
    {'username':'demo_customer','password':'custpass','role':'customer'}
]

for u in users:
    try:
        print(f"Registering {u['username']}...")
        r = post('/register', u)
        print('Register response:', r)
    except Exception as e:
        print('Register error:', e)

for u in users:
    try:
        print(f"Logging in {u['username']}...")
        r = post('/login', {'username':u['username'],'password':u['password']})
        print('Login response:', r)
    except Exception as e:
        print('Login error:', e)

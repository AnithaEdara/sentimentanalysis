import json
import urllib.request

BASE = 'http://localhost:5000'

def post(path, payload, token=None):
    data = json.dumps(payload).encode('utf-8')
    headers={"Content-Type":"application/json"}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    req = urllib.request.Request(BASE+path, data=data, headers=headers)
    with urllib.request.urlopen(req) as res:
        return res.read().decode('utf-8')

print('Logging in demo_customer...')
login = post('/login', {'username':'demo_customer','password':'custpass'})
print('Login:', login)
js = json.loads(login)
token = js['token']
print('Posting /predict...')
res = post('/predict', {'message':'This is a test message for saving.'}, token=token)
print('Predict response:', res)
print('Fetching /my-history...')
req = urllib.request.Request(BASE+'/my-history', headers={'Authorization':f'Bearer {token}'})
with urllib.request.urlopen(req) as r:
    print('My history:', r.read().decode('utf-8'))
